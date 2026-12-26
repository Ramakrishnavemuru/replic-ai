"""Workspace datasets, explicit acquisitions and versioned diagnostics."""

import json
import os
import re
import subprocess
import sys
from difflib import SequenceMatcher
from pathlib import Path
from threading import BoundedSemaphore
from typing import Literal
from fastapi import Depends, Form, HTTPException, Response, UploadFile
from pydantic import Field
from sqlalchemy import select
from sklearn import datasets
from .lab_models import Dataset, Version, Plan
from .models import ScientificClaim, Metadata
from .imports import fetch
from .protocol import Input, Task, Partition, partition, frame, packed, sha, require
from .studies import export, Format
from .security import audit
from .workspaces import many, Limit, Offset, iso, Search

SLOTS = BoundedSemaphore(2)
BUILTIN = {
    "iris": datasets.load_iris,
    "wine": datasets.load_wine,
    "breast_cancer": datasets.load_breast_cancer,
    "diabetes": datasets.load_diabetes,
    "digits": datasets.load_digits,
}
UCI = "https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/winequality-red.csv"


def catalog():
    return [
        dict(
            key=k,
            provider="scikit-learn",
            name=k.replace("_", " ").title(),
            version="1.5.2",
            url="https://scikit-learn.org/1.5/modules/generated/sklearn.datasets.load_"
            + k
            + ".html",
            task_type="regression" if k == "diabetes" else "classification",
            target_column="target",
            license="Check original dataset terms",
            description=fn().DESCR[:300],
        )
        for k, fn in BUILTIN.items()
    ] + [
        dict(
            key="wine_quality_red",
            provider="UCI",
            name="Wine Quality Red",
            version="red",
            url=UCI,
            task_type="regression",
            target_column="quality",
            license="CC BY 4.0",
            description="Portuguese red wine physicochemical properties and quality rating",
        )
    ]


def acquire(item, limit):
    if item["provider"] == "scikit-learn":
        return BUILTIN[item["key"]](as_frame=True).frame.to_csv(index=False).encode()
    return fetch(UCI, limit).replace(b";", b",")


def get(s, cls, key):
    obj = s.get(cls, key)
    require(obj is not None, "Record unavailable", 404)
    return obj


def version(s, d, n=None):
    v = s.scalar(
        select(Version).where(
            Version.dataset_id == d.id, Version.number == (n if n is not None else d.latest)
        )
    )
    require(v is not None, "Version unavailable", 404)
    return v


def summary(d, v, uid):
    return dict(
        id=d.id,
        workspace_id=d.workspace_id,
        owner_id=uid,
        name=d.name,
        description=d.description,
        archived=d.archived,
        version=v.number,
        version_id=v.id,
        paper_id=v.paper_id,
        claim_id=v.claim_id,
        created_at=iso(v.created_at),
        status="analyzed",
        sha256=v.sha256,
        **v.info,
    )


def report(data, fmt, name):
    rows = [["Field", "Value"]]

    def add(key, v):
        if isinstance(v, dict) and v:
            for k, item in v.items():
                add(key + " / " + k if key else k, item)
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            for i, item in enumerate(v):
                add(f"{key} [{i + 1}]", item)
        else:
            text = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
            rows.append([key, text])

    add("", data)
    require(fmt != "pdf" or len(rows) < 6000, "Use JSON for large reports", 413)
    return export(data, rows, fmt, name)


def inspect(raw, fmt, target, task, cfg):
    require(len(raw) <= cfg.dataset_mb * 1000000, "Dataset exceeds file limit", 413)
    require(
        fmt in ("tsv", "csv", "json", "jsonl", "parquet") and raw, "Unsupported or empty dataset"
    )
    require(not target or (target.isprintable() and len(target) <= 120), "Invalid target column")
    require(target or task == "clustering", "Specify a target column")
    require(SLOTS.acquire(timeout=1), "Dataset processing busy", 429)
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                str(Path(__file__).with_name("tabular.py")),
                fmt,
                target or "",
                task,
                str(cfg.dataset_rows),
                str(cfg.dataset_columns),
                str(cfg.dataset_cells),
            ],
            input=raw,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=cfg.dataset_seconds,
            env={"PATH": os.defpath, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"},
        )
        require(
            result.returncode == 0 and len(result.stdout) < 64000000,
            "Invalid table, target or data limits. Use flat records with unique headers and consistent fields",
        )
        profile, table = json.loads(result.stdout)
        return profile, packed(table)
    except subprocess.TimeoutExpired:
        raise HTTPException(422, "Dataset analysis timed out")
    finally:
        SLOTS.release()


class Edit(Input):
    name: str = Field(default="", min_length=1, max_length=160)
    description: str = Field("", max_length=3000)
    archived: bool = False


class Acquire(Input):
    workspace_id: int
    key: str
    paper_id: int | None = None
    claim_id: str | None = None
    terms_reviewed: bool


class Derive(Input):
    drop_columns: list[str] = Field([], max_length=300)
    drop_missing: list[str] = Field([], max_length=300)
    remove_duplicates: bool = False
    target_column: str | None = None
    task_type: Task | None = None


def install(app, r, user, session, owned, owned_paper):
    cfg = app.state.config

    def own(dataset_id: str, u=Depends(user), s=Depends(session)):
        d = get(s, Dataset, dataset_id)
        owned(d.workspace_id, u, s)
        return d

    def chosen(version_number: int | None = None, d=Depends(own), s=Depends(session)):
        return version(s, d, version_number)

    def associate(wid, pid, cid, u, s):
        owned(wid, u, s)
        if cid:
            c = get(s, ScientificClaim, cid)
            pid = pid or c.paper_id
            require(c.paper_id == pid, "Claim outside selected paper", 404)
        if pid is not None:
            require(owned_paper(pid, u, s).project_id == wid, "Paper outside workspace", 404)
        return pid

    def store(
        s,
        u,
        wid,
        pid,
        cid,
        name,
        description,
        filename,
        raw,
        task,
        target,
        source,
        did=None,
        commit=True,
    ):
        pid = associate(wid, pid, cid, u, s)
        require(
            0 < len(name.strip()) <= 160
            and len(description) <= 3000
            and re.fullmatch(r"[^/\\:\x00-\x1f]{1,200}", filename),
            "Invalid name or filename",
        )
        fmt = filename.rsplit(".", 1)[-1].lower()
        profile, table = inspect(raw, fmt, target, task, cfg)
        if did:
            d = own(did, u, s)
            require(
                d.workspace_id == wid and not d.archived, "Use an active dataset in this workspace"
            )
            d.latest += 1
        else:
            d = Dataset(workspace_id=wid, name=name.strip(), description=description)
            s.add(d)
        s.flush()
        info = dict(
            filename=filename,
            format=fmt,
            bytes=len(raw),
            table_hash=sha(table),
            source=source,
            task_type=task,
            target_column=target or None,
            rows=profile["rows"],
            features=profile["features"],
            warnings=len(profile["quality"])
            + len(profile["leakage"])
            + int(profile["missing_rows"] > 0),
        )
        v = Version(
            dataset_id=d.id,
            paper_id=pid,
            claim_id=cid,
            number=d.latest,
            raw=raw,
            sha256=sha(raw),
            info=info,
            profile=profile,
            table=table,
        )
        s.add(v)
        audit(s, u.id, "dataset.version", f"{d.id}/{d.latest}")
        s.flush()
        if commit:
            s.commit()
        return summary(d, v, u.id)

    app.state.register_reviewed_data = store

    @r.post("/datasets/upload", status_code=201)
    def upload(
        file: UploadFile,
        workspace_id: int = Form(),
        task_type: Task = Form(),
        target_column: str = Form(""),
        name: str = Form(""),
        description: str = Form(""),
        paper_id: int | None = Form(None),
        claim_id: str | None = Form(None),
        dataset_id: str | None = Form(None),
        source_version: str = Form("", max_length=100),
        license: str = Form("", max_length=180),
        s=Depends(session),
        u=Depends(user),
    ):
        owned(workspace_id, u, s)
        filename = file.filename or ""
        return store(
            s,
            u,
            workspace_id,
            paper_id,
            claim_id,
            name or filename,
            description,
            filename,
            file.file.read(cfg.dataset_mb * 1000000 + 1),
            task_type,
            target_column,
            dict(provider="upload", version=source_version, license=license),
            dataset_id,
        )

    @r.get("/datasets/sources")
    def sources(
        workspace_id: int, claim_id: str | None = None, u=Depends(user), s=Depends(session)
    ):
        pid = associate(workspace_id, None, claim_id, u, s)
        claim = get(s, ScientificClaim, claim_id).current if pid else {}
        m = s.get(Metadata, pid) if pid else None
        facts = [
            f
            for f in ((m.analysis or {}).get("facts", []) if m else [])
            if f["field"] in ("dataset", "dataset_version", "dataset_source")
        ]
        name = (
            claim.get("dataset") or next((f["value"] for f in facts if f["field"] == "dataset"), "")
        ).casefold()
        items = catalog()
        for item in items:
            item["similarity"] = round(SequenceMatcher(None, name, item["name"].lower()).ratio(), 3)
            item["match"] = "name only" if item["similarity"] == 1 else "unconfirmed"
            item["version_match"] = any(
                f["value"] == item["version"] for f in facts if f["field"] == "dataset_version"
            )
            item["shared_terms"] = sorted(
                set(name.split()) & set(item["description"].lower().split())
            )
        return dict(
            reference=name, evidence=facts, items=sorted(items, key=lambda i: -i["similarity"])
        )

    @r.post("/datasets/import", status_code=201)
    def acquire_dataset(body: Acquire, s=Depends(session), u=Depends(user)):
        associate(body.workspace_id, body.paper_id, body.claim_id, u, s)
        item = next((i for i in catalog() if i["key"] == body.key), None)
        require(item and body.terms_reviewed, "Choose an approved source and review its terms")
        return store(
            s,
            u,
            body.workspace_id,
            body.paper_id,
            body.claim_id,
            item["name"],
            item["description"],
            item["key"] + ".csv",
            acquire(item, cfg.dataset_mb * 1000000),
            item["task_type"],
            item["target_column"],
            item,
        )

    @r.get("/datasets")
    def listing(
        workspace_id: int,
        q: Search = "",
        archived: bool = False,
        limit: Limit = 30,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        owned(workspace_id, u, s)
        stmt = (
            select(Dataset)
            .where(
                Dataset.workspace_id == workspace_id,
                Dataset.archived == archived,
                Dataset.name.ilike("%" + q + "%"),
            )
            .order_by(Dataset.created_at.desc())
        )
        return many(s, stmt, limit, offset, lambda d: summary(d, version(s, d), u.id))

    @r.get("/datasets/{dataset_id}")
    def details(d=Depends(own), v=Depends(chosen), u=Depends(user)):
        return summary(d, v, u.id)

    @r.get("/datasets/{dataset_id}/versions")
    def versions(d=Depends(own), s=Depends(session), u=Depends(user)):
        return [
            summary(d, v, u.id)
            for v in s.scalars(
                select(Version).where(Version.dataset_id == d.id).order_by(Version.number.desc())
            )
        ]

    @r.patch("/datasets/{dataset_id}")
    def edit(body: Edit, d=Depends(own), s=Depends(session), u=Depends(user)):
        for k, v in body.model_dump(exclude_unset=True).items():
            setattr(d, k, v)
        audit(s, u.id, "dataset.edit", d.id)
        s.commit()
        return summary(d, version(s, d), u.id)

    @r.delete("/datasets/{dataset_id}")
    def remove(d=Depends(own), s=Depends(session), u=Depends(user)):
        require(
            not s.scalar(select(Plan.id).join(Version).where(Version.dataset_id == d.id)),
            "Preserve referenced data. Archive instead",
            409,
        )
        audit(s, u.id, "dataset.delete", d.id)
        s.delete(d)
        s.commit()
        return {"deleted": True}

    @r.get("/datasets/{dataset_id}/preview")
    def preview(limit: Limit = 15, offset: Offset = 0, v=Depends(chosen)):
        table = json.loads(v.table)
        return dict(
            columns=table["columns"],
            rows=table["data"][offset : offset + limit],
            total=v.info["rows"],
        )

    @r.get("/datasets/{dataset_id}/download")
    def download(v=Depends(chosen)):
        require(sha(v.raw) == v.sha256, "Dataset checksum mismatch", 409)
        return Response(
            v.raw,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f"attachment; filename=dataset-v{v.number}."
                + v.info["format"]
            },
        )

    @r.get("/datasets/{dataset_id}/profile")
    def profile(v=Depends(chosen)):
        return v.profile

    @r.post("/datasets/{dataset_id}/analyze")
    def analyze(v=Depends(chosen)):
        p, t = inspect(v.raw, v.info["format"], v.info["target_column"], v.info["task_type"], cfg)
        require(sha(t) == v.info["table_hash"], "Parsing changed. Register a new version", 409)
        return p

    @r.get("/datasets/{dataset_id}/reports")
    def reports(format: Format = "json", d=Depends(own), v=Depends(chosen), u=Depends(user)):
        return report(
            dict(dataset=summary(d, v, u.id), profile=v.profile), format, "dataset-quality"
        )

    @r.post("/datasets/{dataset_id}/preprocess", status_code=201)
    def derive(
        body: Derive, d=Depends(own), v=Depends(chosen), s=Depends(session), u=Depends(user)
    ):
        df = frame(v)
        require(set(body.drop_columns + body.drop_missing) <= set(df), "Unknown column")
        if body.drop_missing:
            df = df.dropna(subset=body.drop_missing)
        df = df.drop(columns=body.drop_columns)
        if body.remove_duplicates:
            df = df.drop_duplicates()
        source = dict(
            provider="derived",
            parent=v.id,
            parent_sha256=v.sha256,
            operations=body.model_dump(),
            version=v.info["source"].get("version"),
            license=v.info["source"].get("license"),
        )
        return store(
            s,
            u,
            d.workspace_id,
            v.paper_id,
            v.claim_id,
            d.name,
            d.description,
            "derived.json",
            packed(df.astype(object).where(df.notna(), None).to_dict("records")),
            body.task_type or v.info["task_type"],
            body.target_column or v.info["target_column"],
            source,
            d.id,
        )

    @r.post("/datasets/{dataset_id}/split")
    def split(body: Partition, v=Depends(chosen), s=Depends(session)):
        row = partition(v, body)
        s.add(row)
        s.commit()
        return dict(
            id=row.id,
            sha256=row.sha256,
            settings=row.settings,
            indices=row.indices,
            findings=row.findings,
        )

    @r.get("/datasets/{dataset_id}/{section}")
    def diagnostics(
        section: Literal["quality", "statistics", "leakage", "correlations"], v=Depends(chosen)
    ):
        return v.profile["columns" if section == "statistics" else section]
