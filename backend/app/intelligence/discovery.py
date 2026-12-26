"""Server-only scholarly metadata. Provider links never grant import authorization."""

import html
import json
import re
import time
import threading
import xml.etree.ElementTree as ET
from collections import OrderedDict, Counter
from typing import Literal
import httpx
from fastapi import Depends, HTTPException, Query
from sqlalchemy import select
from .. import db
from ..rag.retrieval import terms
from . import imports, library
from .chunking import digest, normalized
from .models import Metadata
from .research_models import External, Chunk, IndexJob
from .workspaces import Limit, Offset, many

SOURCES = {
    "crossref": "https://api.crossref.org/works",
    "arxiv": "https://export.arxiv.org/api/query",
    "openalex": "https://api.openalex.org/works",
}
Field = Literal["keyword", "title", "author", "doi", "topic", "entity"]


def clean(value, n=300):
    return normalized(html.unescape(re.sub("<[^>]{1,300}>", " ", str(value or ""))))[:n]


def url(v):
    try:
        if v and imports.parse_url(v).scheme == "https":
            return v
    except (HTTPException, ValueError):
        pass


def record(
    provider,
    ident,
    title,
    authors,
    abstract,
    year,
    doi,
    source,
    oa=None,
    pdf=None,
    count=None,
    refs=(),
):
    try:
        doi = imports.normalize(doi)
    except ValueError:
        doi = None
    return dict(
        provider=provider,
        source_id=clean(ident),
        title=clean(title),
        authors=[clean(a) for a in authors[:80] if a],
        abstract=clean(abstract, 12000) or None,
        year=year if type(year) == int and 1000 <= year <= 2200 else None,
        doi=doi,
        source_url=url(source) or ("https://doi.org/" + doi if doi else None),
        open_access=oa if type(oa) == bool else None,
        pdf_url=url(pdf) if oa is True else None,
        citation_count=count if type(count) == int and count >= 0 else None,
        references=[clean(v).lower() for v in refs[:100] if v],
        retrieved_at=db.now().isoformat(),
    )


def decode(provider, raw):
    if provider == "arxiv":
        if b"<!" in raw.upper():
            raise ValueError()
        for entry in ET.fromstring(raw).findall("{*}entry"):
            ident = entry.findtext("{*}id", "").split("/abs/")[-1]
            if not re.fullmatch(r"[\w./-]+", ident):
                continue
            yield record(
                provider,
                ident,
                entry.findtext("{*}title"),
                [a.findtext("{*}name") for a in entry.findall("{*}author")],
                entry.findtext("{*}summary"),
                int(entry.findtext("{*}published")[:4]),
                entry.findtext("{*}doi"),
                "https://arxiv.org/abs/" + ident,
                True,
                "https://arxiv.org/pdf/" + ident,
            )
    elif provider == "crossref":
        for item in json.loads(raw)["message"]["items"]:
            authors = [
                a.get("name") or " ".join([a.get("given", ""), a.get("family", "")])
                for a in item.get("author", [])
            ]
            year = (item.get("published") or item.get("issued") or {}).get("date-parts", [[None]])[
                0
            ][0]
            yield record(
                provider,
                item.get("DOI"),
                (item.get("title") or [""])[0],
                authors,
                item.get("abstract"),
                year,
                item.get("DOI"),
                item.get("URL"),
                count=item.get("is-referenced-by-count"),
                refs=[x.get("DOI") for x in item.get("reference", [])],
            )
    else:
        for item in json.loads(raw)["results"]:
            words = sorted(
                (i, t)
                for t, positions in (item.get("abstract_inverted_index") or {}).items()
                for i in positions
            )
            loc = item.get("best_oa_location") or item.get("primary_location") or {}
            yield record(
                provider,
                item.get("id"),
                item.get("title"),
                [(x.get("author") or {}).get("display_name") for x in item.get("authorships", [])],
                " ".join(t for i, t in words),
                item.get("publication_year"),
                item.get("doi"),
                loc.get("landing_page_url") or item.get("id"),
                (item.get("open_access") or {}).get("is_oa"),
                loc.get("pdf_url"),
                item.get("cited_by_count"),
                item.get("referenced_works", []),
            )


def parameters(provider, q, field, page, limit, year, oa):
    if provider == "arxiv":
        key = {"title": "ti", "author": "au", "doi": "doi"}.get(field, "all")
        return {
            "search_query": key + ':"' + re.sub(r"[^\w ./-]", " ", q) + '"',
            "start": (page - 1) * limit,
            "max_results": limit,
        }
    filters = []
    if provider == "crossref":
        params = {"rows": limit, "offset": (page - 1) * limit}
        if field == "doi":
            filters.append("doi:" + q)
        else:
            params[
                {"title": "query.title", "author": "query.author"}.get(field, "query.bibliographic")
            ] = q
        if year:
            filters.extend([f"from-pub-date:{year}", f"until-pub-date:{year}"])
    else:
        params = {"page": page, "per_page": limit}
        if field == "doi":
            filters.append("doi:" + q)
        elif field == "author":
            filters.append("raw_author_name.search:" + re.sub(r"[^\w .-]", " ", q))
        else:
            params["search"] = q
        if year:
            filters.append(f"publication_year:{year}")
        if oa:
            filters.append("is_oa:true")
    if filters:
        params["filter"] = ",".join(filters)
    return params


class Discovery:
    def __init__(self, cfg):
        self.cfg = cfg
        self.providers = [
            p for p in SOURCES if p in cfg.scholarly_providers.lower().replace(" ", "").split(",")
        ]
        self.cache = OrderedDict()
        self.lock = threading.Lock()
        self.next = {}
        self.errors = Counter()
        self.transport = None

    def fetch(self, provider, params):
        key = (provider, json.dumps(params, sort_keys=True))
        with self.lock:
            if key in self.cache and self.cache[key][0] > time.monotonic():
                return self.cache[key][1]
            if self.next.get(provider, 0) > time.monotonic():
                raise ValueError("Rate limited")
            self.next[provider] = time.monotonic() + (3 if provider == "arxiv" else 0.3)
        if provider == "openalex" and self.cfg.openalex_api_key:
            params = {**params, "api_key": self.cfg.openalex_api_key}
        with httpx.Client(
            transport=self.transport,
            timeout=self.cfg.discovery_timeout,
            follow_redirects=False,
            headers={"User-Agent": "ReplicAI-Lab/2 (scholarly metadata search)"},
        ) as client:
            for attempt in range(self.cfg.discovery_retries + 1):
                try:
                    with client.stream("GET", SOURCES[provider], params=params) as res:
                        if res.status_code == 429:
                            retry = min(300, max(3, int(res.headers.get("Retry-After", "5"))))
                            self.next[provider] = time.monotonic() + retry
                            raise ValueError("Rate limited")
                        if res.status_code >= 500:
                            raise httpx.ReadError("Provider unavailable")
                        res.raise_for_status()
                        raw = bytearray()
                        start = time.monotonic()
                        for chunk in res.iter_bytes():
                            if (
                                len(raw) + len(chunk) > 4_000_000
                                or time.monotonic() - start > self.cfg.discovery_timeout
                            ):
                                raise ValueError()
                            raw.extend(chunk)
                    rows = [r for r in decode(provider, bytes(raw)) if r["title"]][
                        : self.cfg.discovery_limit
                    ]
                    with self.lock:
                        self.cache[key] = (time.monotonic() + 900, rows)
                        if len(self.cache) > 100:
                            self.cache.popitem(last=False)
                    return rows
                except httpx.TransportError:
                    if attempt == self.cfg.discovery_retries:
                        raise
                    time.sleep(3 if provider == "arxiv" else 0.5 * (2**attempt))


def show(item):
    return dict(
        **item.data,
        id=item.id,
        saved=item.saved,
        excluded=item.excluded,
        workspace_id=item.workspace_id,
    )


def identity(data):
    return digest(data["doi"] or re.sub(r"\W+", "", data["title"].casefold()) + str(data["year"]))


def install(app, r, user, session, owned, owned_paper):
    service = app.state.discovery = Discovery(app.state.rag["settings"])

    def get(s, u, id):
        item = s.get(External, id)
        if not item:
            raise HTTPException(404, "Discovery record unavailable")
        owned(item.workspace_id, u, s)
        return item

    @r.get("/discovery/search")
    def search(
        workspace_id: int,
        q: str = Query(min_length=2, max_length=300),
        provider: str = "all",
        field: Field = "keyword",
        year: int | None = Query(None, ge=1000, le=2200),
        open_access: bool = False,
        page: int = Query(1, ge=1, le=100),
        u=Depends(user),
        s=Depends(session),
    ):
        owned(workspace_id, u, s)
        q = normalized(q)
        if len(q) < 2:
            raise HTTPException(422, "Enter a search term")
        if field == "doi":
            try:
                q = imports.normalize(q)
            except ValueError:
                raise HTTPException(422, "Invalid DOI")
            if "," in q or "|" in q:
                raise HTTPException(422, "Unsupported DOI filter")
        providers = service.providers if provider == "all" else [provider]
        if not providers or any(p not in service.providers for p in providers):
            raise HTTPException(422, "Provider disabled or unknown")
        warnings = []
        found = {}
        more = False
        for p in providers:
            try:
                limit = service.cfg.discovery_limit
                result = service.fetch(p, parameters(p, q, field, page, limit, year, open_access))
                more |= len(result) == limit
            except Exception as e:
                service.errors[p] += 1
                warnings.append(
                    p
                    + (
                        " rate limit reached. Retry later."
                        if str(e) == "Rate limited"
                        else " unavailable. Check provider configuration or retry."
                    )
                )
                continue
            for row in result:
                if year and year != row["year"] or open_access and not row["open_access"]:
                    continue
                if field == "title" and q.casefold() != row["title"].casefold():
                    continue
                if field == "doi" and q != row["doi"]:
                    continue
                if field == "author" and not any(
                    q.casefold() in a.casefold() for a in row["authors"]
                ):
                    continue
                key = identity(row)
                if key not in found or row["pdf_url"]:
                    found[key] = row
        items = []
        for key, row in found.items():
            obj = s.scalar(
                select(External).where(
                    External.workspace_id == workspace_id, External.identity == key
                )
            )
            if not obj:
                obj = External(workspace_id=workspace_id, identity=key, data=row)
                s.add(obj)
                s.flush()
            elif row["pdf_url"] or not obj.data.get("pdf_url"):
                obj.data = row
            if not obj.excluded:
                items.append(show(obj))
        s.commit()
        return dict(items=items, warnings=warnings, page=page, has_more=more)

    @r.get("/discovery/saved")
    def saved(
        workspace_id: int,
        limit: Limit = 25,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        owned(workspace_id, u, s)
        return many(
            s,
            select(External)
            .where(
                External.workspace_id == workspace_id,
                External.saved.is_(True),
                External.excluded.is_(False),
            )
            .order_by(External.created_at.desc()),
            limit,
            offset,
            show,
        )

    @r.get("/discovery/papers/{id}")
    def record_detail(id: str, u=Depends(user), s=Depends(session)):
        return show(get(s, u, id))

    @r.post("/discovery/papers/{id}/save")
    def save(
        id: str,
        action: Literal["save", "remove", "exclude"] = "save",
        u=Depends(user),
        s=Depends(session),
    ):
        obj = get(s, u, id)
        obj.saved = action == "save"
        obj.excluded = action == "exclude"
        s.commit()
        return show(obj)

    @r.post("/discovery/papers/{id}/import", status_code=202)
    def ingest(id: str, u=Depends(user), s=Depends(session)):
        obj = get(s, u, id)
        d = obj.data
        if not d.get("open_access") or not d.get("pdf_url"):
            raise HTTPException(422, "No open PDF reported. Upload an authorized local copy.")
        content, source, _ = imports.download(d["pdf_url"], app.state.config.limit)
        return library.save(
            app,
            s,
            u,
            obj.workspace_id,
            content,
            "discovery.pdf",
            source,
            {"title": d["title"], "authors": d["authors"], "abstract": d["abstract"] or ""}
            | {"doi": d["doi"], "year": d["year"]},
        )

    def recommend(s, w, title, abstract, doi, features, exclude=None):
        rows = list(
            s.scalars(
                select(External)
                .where(External.workspace_id == w, External.excluded.is_(False))
                .order_by(External.created_at.desc())
                .limit(100)
            )
        )
        rows = [
            x
            for x in rows
            if x.id != exclude
            and not (doi and x.data["doi"] == doi)
            and x.data["title"].casefold() != title.casefold()
        ]
        texts = [title + " " + (abstract or "")] + [
            x.data["title"] + " " + (x.data["abstract"] or "") for x in rows
        ]
        scores = [0.0] * len(rows)
        if getattr(app.state.vectors.embeddings, "model", None) is not None and rows:
            try:
                vectors = app.state.vectors.embeddings.encode(texts)
                scores = [sum(a * b for a, b in zip(vectors[0], vector)) for vector in vectors[1:]]
            except Exception:
                pass
        out = []
        for x, text, score in zip(rows, texts[1:], scores):
            reasons = []
            common = set(terms(texts[0])) & set(terms(text))
            if common:
                reasons.append(
                    "Shared terms · " + ", ".join(sorted(common, key=lambda t: (-len(t), t))[:5])
                )
            for k, v in features:
                if v.casefold() in text.casefold():
                    reasons.append("Shared " + k + " mention · " + v)
            if doi and doi in x.data["references"]:
                reasons.append("References the source DOI")
            if score > 0.45:
                reasons.append("Similar title and abstract embeddings")
            if reasons:
                out.append(
                    dict(
                        **show(x),
                        reasons=list(dict.fromkeys(reasons))[:8],
                        score=score + len(set(reasons)),
                    )
                )
        return sorted(out, key=lambda x: -x["score"])[:10]

    @r.get("/discovery/papers/{id}/related")
    def external(id: str, u=Depends(user), s=Depends(session)):
        x = get(s, u, id)
        return recommend(
            s, x.workspace_id, x.data["title"], x.data["abstract"], x.data["doi"], [], id
        )

    @r.get("/papers/{paper_id}/related")
    def related(paper_id: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        m = s.get(Metadata, p.id)
        features = {
            (f["field"], f["value"])
            for row in s.scalars(
                select(Chunk)
                .join(IndexJob, IndexJob.paper_id == Chunk.paper_id)
                .where(
                    Chunk.paper_id == p.id, IndexJob.status.in_(("completed", "partially_indexed"))
                )
                .limit(500)
            )
            for f in row.attributes["features"]
            if f["field"] in ("dataset", "algorithm", "domain", "metric", "limitation")
        }
        return recommend(
            s, p.project_id, p.title, m and m.abstract, m and m.doi, sorted(features)[:50]
        )

    @r.get("/papers/{paper_id}/search-terms")
    def search_terms(paper_id: int, u=Depends(user), s=Depends(session)):
        p = owned_paper(paper_id, u, s)
        rows = s.scalars(
            select(Chunk)
            .join(IndexJob, IndexJob.paper_id == Chunk.paper_id)
            .where(Chunk.paper_id == p.id, IndexJob.status.in_(("completed", "partially_indexed")))
            .limit(500)
        )
        suggestions = {p.title}
        for row in rows:
            for f in row.attributes["features"]:
                if (
                    f["field"]
                    in (
                        "domain",
                        "algorithm",
                        "dataset",
                        "architecture",
                        "methodology",
                        "proposed_algorithm",
                    )
                    and 2 <= len(f["value"]) <= 160
                ):
                    suggestions.add(f["value"])
        return sorted(suggestions)[:25]
