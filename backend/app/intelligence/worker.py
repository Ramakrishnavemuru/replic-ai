"""Run separately with python -m backend.app.intelligence.worker. One local consumer."""

import argparse
import fcntl
import os
import time
import subprocess
from fastapi import HTTPException
from sqlalchemy import select, update
from .. import db
from . import sandbox, indexing
from .config import Config
from .lab_models import Execution, Plan, Decision, Snapshot
from .collection import collect, artifact
from .protocol import packed, sha
from .security import audit

from .execution_state import transition, approved, ACTIVE


def worker_once(factory, cfg):
    with factory() as s:
        key = s.scalar(
            select(Execution.id)
            .where(Execution.status == "queued")
            .order_by(Execution.created_at)
            .limit(1)
        )
        if not key:
            return False
        if (
            s.execute(
                update(Execution)
                .where(Execution.id == key, Execution.status == "queued")
                .values(status="preparing_sandbox", started_at=db.now())
            ).rowcount
            != 1
        ):
            return False
        r = s.get(Execution, key)
        transition(s, r, "preparing_sandbox", "Checking approval and input hashes")
        s.commit()

        def cancelled():
            with factory() as reader:
                return reader.scalar(select(Execution.status).where(Execution.id == key)) in (
                    "cancelling",
                    None,
                )

        def notify(status, message):
            s.execute(update(Execution).where(Execution.id == key).values(status=Execution.status))
            s.refresh(r)
            if r.status == "cancelling":
                s.commit()
                return
            if "\n" in message or "partition" in message:
                if message == r.logs:
                    s.commit()
                    return
                r.logs = message
            transition(s, r, status, message)
            s.commit()

        status, message, files = "failed", "Sandbox failed. Inspect the worker and image.", []
        try:
            p = s.get(Plan, r.plan_id)
            dec = s.get(Decision, r.decision_id)
            x = s.get(Snapshot, dec.snapshot_id)
            uid = s.get(db.Project, p.workspace_id).user_id
            v, split = approved(s, p, x, dec, uid, cfg, run_id=r.id)
            limits = x.config["resources"]
            for attempt in range(2):
                try:
                    image = sandbox.engine(limits)
                    break
                except (sandbox.Unavailable, OSError, subprocess.TimeoutExpired):
                    if attempt:
                        raise
                    notify("preparing_sandbox", "Retrying Podman preflight once")
                    time.sleep(0.5)
            r.manifest = dict(
                image_id=image,
                review=dict(
                    decision=dec.decision,
                    reviewed_by=dec.user_id,
                    reviewed_at=db.utc(dec.created_at).isoformat(),
                    note=dec.note,
                    warning_review="acknowledged",
                    findings=x.config["leakage"],
                ),
                limits=limits,
                approval_id=dec.id,
                fingerprint=x.fingerprint,
                config_version=x.number,
                code_hash=x.validation["code_hash"],
                dataset_sha256=v.sha256,
                mounted_table_sha256=sha(v.table),
                split_hash=split.sha256,
                preflight_attempts=attempt + 1,
            )
            s.commit()
            s.expire_all()
            v, split = approved(s, p, x, dec, uid, cfg, run_id=r.id)
            inputs = {
                "config.json": packed(x.config),
                "indices.json": packed(split.indices),
                "table.json": v.table,
                "experiment.py": x.code.encode(),
            }
            files = [
                artifact(r, "experiment_config.json", inputs["config.json"]),
                artifact(r, "experiment.py", inputs["experiment.py"]),
            ]
            status, exit_code, raw, logs = sandbox.run(
                "replicai-lab-" + r.id, inputs, limits, cancelled, notify
            )
            r.exit_code = exit_code
            r.logs = logs
            s.commit()
            if status == "completed" and not cancelled():
                notify("evaluating", "Validating prediction rows, metrics and environment")
                metrics, details, outputs = collect(r, x, v, split, raw)
                r.metrics = metrics
                r.manifest = {**r.manifest, **details}
                files.extend(outputs)
                message = "Validated measurements available for verification"
            else:
                message = {
                    "timed_out": "Wall time limit reached",
                    "cancelled": "Cancelled by reviewer",
                }.get(status, "Sandbox execution failed. Inspect exit code and safe logs.")
        except HTTPException as exc:
            status, message = "failed", str(exc.detail)
        except sandbox.Unavailable as exc:
            status, message = "failed", str(exc)
        except (OSError, subprocess.TimeoutExpired):
            status, message = (
                "failed",
                "Podman or scratch unavailable. Inspect isolated worker and cleanup.",
            )
        except (ValueError, KeyError, TypeError, IndexError, OverflowError):
            status, message = "failed", "Sandbox output missing, unsafe or inconsistent"
        except Exception:
            s.rollback()
            status, message = "failed", "Worker error. Inspect deployment and retry with a new run."
        if not s.get(Execution, key):
            return True
        # Serialize the terminal write with cancellation (including on SQLite).
        s.execute(update(Execution).where(Execution.id == key).values(status=Execution.status))
        if s.scalar(select(Execution.status).where(Execution.id == key)) == "cancelling":
            status, message = "cancelled", "Cancelled by reviewer"
            r.metrics = {}
            r.manifest = {
                k: v
                for k, v in r.manifest.items()
                if k
                not in (
                    "classes",
                    "confusion",
                    "classification_report",
                    "roc",
                    "pr",
                    "scatter",
                    "history",
                )
            }
            files = []
        transition(s, r, status, message)
        if status == "completed" and x.config.get("automation", {}).get("role", "baseline") in (
            "baseline",
            "repair",
        ):
            indexing.queue(s, s.get(db.Paper, x.config["paper_id"]))
        files.extend(
            [
                artifact(r, "execution.log", (r.logs + "\n" + message).encode()),
                artifact(
                    r,
                    "execution_manifest.json",
                    dict(
                        **r.manifest,
                        status=status,
                        exit_code=r.exit_code,
                        duration=(r.ended_at - db.utc(r.started_at)).total_seconds(),
                    ),
                ),
            ]
        )
        s.add_all(files)
        audit(s, s.get(db.Project, p.workspace_id).user_id, "lab." + status, r.id)
        s.commit()
        return True


def recover(factory):
    with factory() as s:
        for r in s.scalars(select(Execution).where(Execution.status.in_(ACTIVE))):
            sandbox.remove("replicai-lab-" + r.id)
            transition(
                s,
                r,
                "cancelled" if r.status == "cancelling" else "failed",
                "Worker interrupted. Check logs before rerunning.",
            )
        s.commit()


def heartbeat(factory, cfg):
    from .models import WorkerPulse
    from .planning import runtime

    ready = False
    if cfg.lab_image_id:
        try:
            ready = sandbox.engine(runtime(cfg)) == runtime(cfg)["image_id"]
        except (
            OSError,
            subprocess.SubprocessError,
            sandbox.Unavailable,
            KeyError,
            TypeError,
            ValueError,
            IndexError,
            HTTPException,
        ):
            ready = False
    with factory() as s:
        s.merge(
            WorkerPulse(
                role="laboratory", at=db.now(), image=runtime(cfg)["image_id"][:64], ready=ready
            )
        )
        s.commit()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args()
    cfg = Config()
    root = cfg.podman_scratch_directory.resolve()
    os.environ["PODMAN_SCRATCH_DIRECTORY"] = str(root)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (root / "worker.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        factory = db.make_session_factory(db.make_engine(cfg.database_url))
        recover(factory)
        due = 0
        while True:
            if not args.once and time.monotonic() >= due:
                heartbeat(factory, cfg)
                due = time.monotonic() + 30
            worked = worker_once(factory, cfg)
            if args.once:
                break
            if not worked:
                time.sleep(1)


if __name__ == "__main__":
    main()
