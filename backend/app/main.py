from __future__ import annotations

import hashlib
import json
import secrets
import shutil
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from langgraph.types import Command

from fastapi import BackgroundTasks, Depends, FastAPI, File, Request, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr, Field, field_validator
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session as DBSession

from . import db
from . import intelligence
from .intelligence import security, parser, library
from .intelligence.models import Figure,Job
from .intelligence.workspaces import FINISHED
from .intelligence.config import Config
from .execution import podman_ready, check_engine
from .reporting import create_report
from .science import claim_candidates, search_pages
from .workflow import build_workflow, config as workflow_config


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=200)


class ProjectInput(BaseModel):
    name: str = Field(min_length=1, max_length=200)

    @field_validator("name")
    @classmethod
    def nonblank_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Project name cannot be blank")
        return value.strip()


class ClaimInput(BaseModel):
    text: str = Field(min_length=5, max_length=1000)
    reported_value: float = Field(ge=0, le=1)
    dataset: str | None = Field(default=None, max_length=160)
    model: str | None = Field(default=None, max_length=160)


class CodeInput(BaseModel):
    code: str = Field(min_length=1, max_length=100_000)


def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1)
    return salt.hex() + ":" + digest.hex()


def verify_password(password: str, encoded: str) -> bool:
    try:
        salt, digest = encoded.split(":", 1)
        return secrets.compare_digest(hash_password(password, bytes.fromhex(salt)).split(":", 1)[1], digest)
    except (ValueError, TypeError):
        return False


def object_dict(obj, *fields):
    return {name: getattr(obj, name) for name in fields}


def create_app(database_url: str | None = None, storage_root: Path | None = None) -> FastAPI:
    app = FastAPI(title="ReplicAI Lab", version="0.1.0")
    cfg = Config()
    app.state.config=cfg
    security.protect(app,cfg)
    engine = db.make_engine(database_url or cfg.database_url)
    database_identity = (str(Path(engine.url.database).resolve()) if engine.url.get_backend_name() == 'sqlite' and engine.url.database not in (None,':memory:') else
                         secrets.token_hex(16) if engine.url.get_backend_name() == 'sqlite' else engine.url.render_as_string(hide_password=True))
    app.state.graph_namespace = hashlib.sha256(database_identity.encode()).hexdigest()[:16]
    try:
        db.upgrade(engine)
    except Exception:
        raise RuntimeError("Database startup failed. Check DATABASE_URL, permissions and Alembic revision.") from None
    app.state.SessionLocal = db.make_session_factory(engine)
    app.state.storage = Path(storage_root or cfg.storage_root).resolve()
    app.state.storage.mkdir(parents=True, exist_ok=True,mode=0o700)
    if app.state.storage.is_relative_to(Path(__file__).resolve().parents[2]/"frontend"):
        raise ValueError("STORAGE_ROOT must be outside the frontend directory")
    app.state.workflow, app.state.workflow_connection = build_workflow(app.state.SessionLocal, app.state.storage)

    def session():
        with app.state.SessionLocal() as s:
            yield s

    def user(request: Request, s: DBSession = Depends(session)) -> db.User:
        digest=security.digest(request)
        auth = s.scalar(select(db.Session).where(db.Session.token_hash == digest))
        if not auth or db.utc(auth.expires_at) <= datetime.now(timezone.utc):
            raise HTTPException(401, "Invalid or expired session")
        found = s.get(db.User, auth.user_id)
        if not found:
            raise HTTPException(401, "Invalid session")
        return found

    def owned_project(project_id: int, u: db.User, s: DBSession) -> db.Project:
        p = s.get(db.Project, project_id)
        if not p or p.user_id != u.id:
            raise HTTPException(404, "Project not found")
        return p

    def owned_paper(paper_id: int, u: db.User, s: DBSession) -> db.Paper:
        p = s.get(db.Paper, paper_id)
        if not p:
            raise HTTPException(404, "Paper not found")
        owned_project(p.project_id, u, s)
        return p

    def owned_claim(claim_id: int, u: db.User, s: DBSession) -> tuple[db.Claim, db.Paper]:
        c = s.get(db.Claim, claim_id)
        if not c:
            raise HTTPException(404, "Claim not found")
        return c, owned_paper(c.paper_id, u, s)

    def owned_experiment(experiment_id: int, u: db.User, s: DBSession) -> db.Experiment:
        e = s.get(db.Experiment, experiment_id)
        if not e:
            raise HTTPException(404, "Experiment not found")
        owned_project(e.project_id, u, s)
        return e

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/v1/system/legacy-execution")
    def legacy_health(u=Depends(user)):
        return {"podman_execution_ready": podman_ready(), "execution": check_engine()}

    security.install_auth(app,cfg,user,session,Credentials,verify_password)

    @app.get("/dashboard")
    def dashboard(u: db.User = Depends(user), s: DBSession = Depends(session)):
        project_ids = select(db.Project.id).where(db.Project.user_id == u.id)
        experiment_ids = select(db.Experiment.id).where(db.Experiment.project_id.in_(project_ids))
        return {
            "projects": s.scalar(select(func.count()).select_from(db.Project).where(db.Project.user_id == u.id)),
            "papers": s.scalar(select(func.count()).select_from(db.Paper).where(db.Paper.project_id.in_(project_ids))),
            "claims": s.scalar(select(func.count()).select_from(db.Claim).join(db.Paper, db.Claim.paper_id == db.Paper.id).where(db.Paper.project_id.in_(project_ids))),
            "experiments": s.scalar(select(func.count()).select_from(db.Experiment).where(db.Experiment.id.in_(experiment_ids))),
            "completed_runs": s.scalar(select(func.count()).select_from(db.Run).where(db.Run.experiment_id.in_(experiment_ids), db.Run.status == "completed")),
        }

    @app.post("/projects", status_code=201)
    def create_project(body: ProjectInput, u: db.User = Depends(user), s: DBSession = Depends(session)):
        p = db.Project(user_id=u.id, name=body.name.strip())
        s.add(p)
        s.commit()
        return object_dict(p, "id", "name")

    @app.get("/projects")
    def projects(u: db.User = Depends(user), s: DBSession = Depends(session)):
        return [object_dict(p, "id", "name", "created_at") for p in s.scalars(select(db.Project).where(db.Project.user_id == u.id).order_by(db.Project.id.desc()))]

    @app.delete("/projects/{project_id}", status_code=204)
    def delete_project(project_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        p = owned_project(project_id, u, s)
        # SQLite foreign key cascades require explicit PRAGMA and PostgreSQL uses
        # the declared ON DELETE rules. Remove stored files only after commit.
        paper_ids=select(db.Paper.id).where(db.Paper.project_id==p.id)
        if s.scalar(select(Job.paper_id).where(Job.paper_id.in_(paper_ids),Job.status.not_in(FINISHED))):
            raise HTTPException(409,"Wait for document processing to finish")
        from .intelligence.lab_models import Execution,Plan
        if s.scalar(select(Execution.id).join(Plan).where(Plan.workspace_id==p.id,Execution.active_plan.is_not(None))):
            raise HTTPException(409,"Finish or cancel active laboratory runs before deletion")
        paths = [Path(paper.storage_path) for paper in s.scalars(select(db.Paper).where(db.Paper.project_id == p.id))]
        paths.extend(Path(f) for f in s.scalars(select(Figure.path).where(Figure.paper_id.in_(paper_ids))))
        paths.extend(Path(report.storage_path) for report in s.scalars(select(db.Report).where(db.Report.project_id == p.id)))
        if s.scalar(select(db.Experiment).where(db.Experiment.project_id == p.id, db.Experiment.status == "running")):
            raise HTTPException(409, "Wait for running experiments before deletion")
        with app.state.index_lock:
            if app.state.rag["settings"].enable_graphrag:
                app.state.rag["graph"].delete_project(u.id,p.id)
            from .intelligence.indexing import cleanup
            cleanup(app,s,u.id,p.id)
            for e in s.scalars(select(db.Experiment).where(db.Experiment.project_id == p.id)):
                app.state.workflow.checkpointer.delete_thread(workflow_config(u.id,e.id,e.created_at.isoformat())["configurable"]["thread_id"])
            security.audit(s,u.id,"workspace.deleted",p.id)
            s.delete(p)
            s.commit()
        for path in paths:
            security.confined(app.state.storage,path).unlink(missing_ok=True)

    def ingest(path: Path, filename: str, project: db.Project, s: DBSession, fixture: bool = False):
        try:
            with app.state.parsers:
                pages = parser.run(path,"legacy",cfg)["pages"]
        except HTTPException:
            path.unlink(missing_ok=True)
            raise
        try:
            library.check_duplicate(s,project.id,hashlib.sha256(path.read_bytes()).hexdigest())
        except HTTPException:
            path.unlink(missing_ok=True)
            raise
        title = next((line.strip() for line in pages[0].splitlines() if line.strip()), filename)[:300]
        paper = db.Paper(project_id=project.id, title=title, filename=filename, storage_path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), pages=len(pages), fixture=fixture)
        s.add(paper)
        s.flush()
        for number, content in enumerate(pages, 1):
            s.add(db.Page(paper_id=paper.id, number=number, text=content))
        for c in claim_candidates(pages):
            s.add(db.Claim(paper_id=paper.id, **c))
        from .intelligence.indexing import queue
        queue(s,paper)
        s.commit()
        graph_status = 'disabled'
        vector_status = 'not indexed'
        if app.state.rag['settings'].enable_graphrag:
            indexed_pages = list(s.scalars(select(db.Page).where(db.Page.paper_id==paper.id)))
            indexed_claims = list(s.scalars(select(db.Claim).where(db.Claim.paper_id==paper.id)))
            try:
                app.state.rag['graph'].index(paper,indexed_pages,indexed_claims,project.user_id,app.state.rag['settings'])
                graph_status = 'indexed'
            except Exception:
                graph_status = 'unavailable; use graph-index after Neo4j is restored'
            try:
                from .rag.index import chunks
                indexed_rows = chunks(paper,indexed_pages,project.user_id,app.state.rag['settings'])
                app.state.rag['store'].upsert(indexed_rows,project.user_id,project.id,paper.id)
                vector_status = 'indexed'
            except Exception:
                vector_status = 'unavailable; use paper index after embeddings are restored'
        return {**object_dict(paper, "id", "project_id", "title", "filename", "pages", "sha256", "fixture"), "claim_count": len(indexed_claims) if app.state.rag['settings'].enable_graphrag else len(claim_candidates(pages)), "graph_status": graph_status, "vector_status": vector_status}

    @app.get("/projects/{project_id}/activity")
    def project_activity(project_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        """Persisted, owner-scoped history; never infer execution from a plan."""
        owned_project(project_id, u, s)
        experiments = list(s.scalars(select(db.Experiment).where(db.Experiment.project_id == project_id).order_by(db.Experiment.id.desc())))
        runs = list(s.scalars(select(db.Run).join(db.Experiment, db.Run.experiment_id == db.Experiment.id).where(db.Experiment.project_id == project_id).order_by(db.Run.id.desc())))
        latest_runs = {}
        for run in runs:
            latest_runs.setdefault(run.experiment_id, run.id)
        reports = list(s.scalars(select(db.Report).where(db.Report.project_id == project_id).order_by(db.Report.id.desc())))
        claims = s.execute(select(db.Claim, db.Paper.title).join(db.Paper, db.Claim.paper_id == db.Paper.id).where(db.Paper.project_id == project_id)).all()
        return {
            "experiments": [{**object_dict(e, "id", "claim_id", "status", "created_at"), "latest_run_id": latest_runs.get(e.id)} for e in experiments],
            "runs": [{**object_dict(r, "id", "experiment_id", "status", "started_at", "ended_at"), "metrics": json.loads(r.metrics_json) if r.metrics_json else None, "verification": json.loads(r.verification_json) if r.verification_json else None} for r in runs],
            "reports": [{**object_dict(r, "id", "experiment_id", "run_id", "created_at"), "download_url": f"/reports/{r.id}/file"} for r in reports],
            "claims": [{**object_dict(c, "id", "paper_id", "text", "reported_value", "page_number", "dataset", "model", "metric", "extraction_method"), "paper_title": title} for c, title in claims],
        }

    @app.post("/projects/{project_id}/papers", status_code=201)
    def upload(project_id: int, file: UploadFile = File(), u: db.User = Depends(user), s: DBSession = Depends(session)):
        project = owned_project(project_id, u, s)
        content = file.file.read(min(cfg.limit,20_000_000)+1)
        if len(content) > min(cfg.limit,20_000_000) or not content.startswith(b"%PDF-"):
            raise HTTPException(422, "A PDF smaller than 20 MB is required")
        folder = security.confined(app.state.storage,app.state.storage / str(u.id) / str(project_id) / "papers")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / (secrets.token_hex(16) + ".pdf")
        path.write_bytes(content)
        path.chmod(0o600)
        sample = Path(__file__).resolve().parents[2] / "sample-data" / "synthetic_iris_claim.pdf"
        fixture = sample.exists() and hashlib.sha256(content).digest() == hashlib.sha256(sample.read_bytes()).digest()
        return ingest(path, Path(file.filename or "paper.pdf").name, project, s, fixture=fixture)

    @app.post("/projects/{project_id}/sample", status_code=201)
    def add_sample(project_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        project = owned_project(project_id, u, s)
        sample = Path(__file__).resolve().parents[2] / "sample-data" / "synthetic_iris_claim.pdf"
        if not sample.exists():
            raise HTTPException(503, "Sample PDF missing; run sample-data/generate_sample.py")
        folder = security.confined(app.state.storage,app.state.storage / str(u.id) / str(project_id) / "papers")
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / (secrets.token_hex(16) + ".pdf")
        shutil.copyfile(sample, path)
        path.chmod(0o600)
        return ingest(path, sample.name, project, s, fixture=True)

    @app.get("/projects/{project_id}/papers")
    def papers(project_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        owned_project(project_id, u, s)
        return [object_dict(p, "id", "title", "filename", "pages", "fixture") for p in s.scalars(select(db.Paper).where(db.Paper.project_id == project_id))]

    @app.get("/papers/{paper_id}")
    def paper_detail(paper_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        p = owned_paper(paper_id, u, s)
        return {**object_dict(p, "id", "title", "filename", "pages", "sha256", "fixture"), "claims": [object_dict(c, "id", "page_number", "text", "metric", "reported_value", "dataset", "model", "missing_information", "extraction_method") for c in s.scalars(select(db.Claim).where(db.Claim.paper_id == p.id))]}

    @app.get("/papers/{paper_id}/file")
    def paper_file(paper_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        p = owned_paper(paper_id, u, s)
        return FileResponse(security.confined(app.state.storage,p.storage_path), media_type="application/pdf", filename=p.filename)

    @app.get("/papers/{paper_id}/pages/{number}")
    def paper_page(paper_id: int, number: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        owned_paper(paper_id,u,s)
        page=s.scalar(select(db.Page).where(db.Page.paper_id==paper_id,db.Page.number==number))
        if page is None: raise HTTPException(404,'Page not found')
        return {'paper_id':paper_id,'page':number,'text':page.text}

    @app.put("/claims/{claim_id}")
    def update_claim(claim_id: int, body: ClaimInput, u: db.User = Depends(user), s: DBSession = Depends(session)):
        c, paper = owned_claim(claim_id, u, s)
        experiments = list(s.scalars(select(db.Experiment).where(db.Experiment.claim_id == c.id)))
        if any(experiment.status == "running" for experiment in experiments):
            raise HTTPException(409, "Cannot edit a claim while its experiment is running")
        c.text, c.reported_value, c.dataset, c.model = body.text, body.reported_value, body.dataset, body.model
        c.extraction_method = "human edited"
        # Any pending approval was granted for a plan derived from the prior claim.
        for experiment in experiments:
            experiment.status = "draft"
            for approval in s.scalars(select(db.Approval).where(db.Approval.experiment_id == experiment.id, db.Approval.consumed_at.is_(None))):
                approval.consumed_at = datetime.now(timezone.utc)
        if app.state.rag["settings"].enable_graphrag:
            pages = list(s.scalars(select(db.Page).where(db.Page.paper_id == paper.id)))
            claims = list(s.scalars(select(db.Claim).where(db.Claim.paper_id == paper.id)))
            try:
                app.state.rag["graph"].index(paper, pages, claims, u.id, app.state.rag["settings"])
            except Exception as exc:
                s.rollback()
                raise HTTPException(503, "Graph indexing failed; claim edit was not saved") from exc
        s.commit()
        return object_dict(c, "id", "text", "reported_value", "dataset", "model", "extraction_method")

    @app.get("/projects/{project_id}/search")
    def search(project_id: int, q: str, u: db.User = Depends(user), s: DBSession = Depends(session)):
        owned_project(project_id, u, s)
        if len(q.strip()) < 2 or len(q) > 300:
            raise HTTPException(422, "Query must be 2 to 300 characters")
        rows = s.execute(select(db.Page, db.Paper).join(db.Paper, db.Page.paper_id == db.Paper.id).where(db.Paper.project_id == project_id)).all()
        evidence = search_pages([{"paper_id": p.id, "number": page.number, "text": page.text} for page, p in rows], q)
        return {"mode": "local_bm25", "query": q, "evidence": evidence, "answer": None, "note": "No LLM answer is generated; inspect cited source text."}

    @app.get("/projects/{project_id}/graph")
    def graph(project_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        owned_project(project_id, u, s)
        nodes, edges = [], []
        for p in s.scalars(select(db.Paper).where(db.Paper.project_id == project_id)):
            nodes.append({"id": f"paper:{p.id}", "type": "paper", "label": p.title})
            for c in s.scalars(select(db.Claim).where(db.Claim.paper_id == p.id)):
                nodes.append({"id": f"claim:{c.id}", "type": "claim", "label": c.text})
                edges.append({"from": f"paper:{p.id}", "to": f"claim:{c.id}", "type": "CONTAINS", "page": c.page_number})
                for kind, value in (("dataset", c.dataset), ("model", c.model), ("metric", c.metric)):
                    if value:
                        node_id = f"{kind}:{value}"
                        if not any(n["id"] == node_id for n in nodes):
                            nodes.append({"id": node_id, "type": kind, "label": value})
                        edges.append({"from": f"claim:{c.id}", "to": node_id, "type": f"MENTIONS_{kind.upper()}"})
        return {"nodes": nodes, "edges": edges, "storage": "derived from SQL records; Neo4j not configured"}

    @app.post("/claims/{claim_id}/experiments", status_code=201)
    def plan_experiment(claim_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        c, p = owned_claim(claim_id, u, s)
        if not p.fixture or c.dataset != "iris" or c.metric != "accuracy" or c.model != "logistic_regression":
            raise HTTPException(422, "Deterministic planning currently supports only the included synthetic Iris claim")
        e = db.Experiment(project_id=p.project_id, claim_id=c.id, plan_json="{}", code="", code_sha256="", status="planning")
        s.add(e)
        s.commit()
        source = s.scalar(select(db.Page).where(db.Page.paper_id == p.id, db.Page.number == c.page_number))
        state = {"user_id": u.id, "experiment_id": e.id, "paper_id": p.id, "source_page": c.page_number, "source_text": source.text, "claim": {"text": c.text, "reported_value": c.reported_value, "metric": c.metric, "dataset": c.dataset, "model": c.model, "page": c.page_number}, "stage": "start", "events": [], "iterations": 0}
        try:
            result = app.state.workflow.invoke(state, workflow_config(u.id, e.id, e.created_at.isoformat()))
            if not result.get("__interrupt__") or not result.get("code"):
                raise RuntimeError("Workflow did not reach the approval gate")
            plan = {**result["plan"], "dataset_assessment": result["dataset_assessment"]}
            e.plan_json, e.code, e.code_sha256, e.status = json.dumps(plan), result["code"], result["code_sha256"], "draft"
            s.commit()
            return {**object_dict(e, "id", "status", "code", "code_sha256"), "plan": plan, "workflow_events": result["events"]}
        except Exception:
            s.delete(e)
            s.commit()
            raise

    @app.get("/experiments/{experiment_id}")
    def experiment_detail(experiment_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        return {**object_dict(e, "id", "status", "code", "code_sha256"), "plan": json.loads(e.plan_json)}

    @app.get("/experiments/{experiment_id}/workflow")
    def workflow_detail(experiment_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        snapshot = app.state.workflow.get_state(workflow_config(u.id, e.id, e.created_at.isoformat()))
        values = snapshot.values or {}
        return {"events": values.get("events", []), "next": list(snapshot.next), "stage": values.get("stage"), "iterations": values.get("iterations", 0)}

    @app.put("/experiments/{experiment_id}/code")
    def edit_code(experiment_id: int, body: CodeInput, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        if e.status == "running":
            raise HTTPException(409, "Cannot edit a running experiment")
        s.execute(update(db.Approval).where(db.Approval.experiment_id == e.id, db.Approval.consumed_at.is_(None)).values(consumed_at=db.now()))
        e.code = body.code
        e.code_sha256 = hashlib.sha256(body.code.encode()).hexdigest()
        e.status = "draft"
        s.commit()
        return object_dict(e, "id", "status", "code_sha256")

    @app.post("/experiments/{experiment_id}/approve")
    def approve(experiment_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        if e.status == "running":
            raise HTTPException(409, "Experiment is running")
        if s.scalar(select(db.Run.id).where(db.Run.experiment_id == e.id)):
            raise HTTPException(409, "This checkpoint has already executed; create a new experiment for another run")
        current_claim = s.get(db.Claim, e.claim_id)
        snapshot = json.loads(e.plan_json)["claim_snapshot"]
        if any(snapshot[key] != getattr(current_claim, key) for key in ("text", "reported_value", "metric", "dataset", "model")):
            raise HTTPException(409, "Claim changed; create a new experiment plan before approval")
        s.execute(update(db.Approval).where(db.Approval.experiment_id == e.id, db.Approval.consumed_at.is_(None)).values(consumed_at=db.now()))
        approval = db.Approval(experiment_id=e.id, user_id=u.id, code_sha256=e.code_sha256)
        s.add(approval)
        e.status = "approved"
        s.commit()
        return {"approval_id": approval.id, "experiment_id": e.id, "code_sha256": approval.code_sha256}

    def run_background(run_id: int, experiment_id: int, user_id: int, approval_id: int, code_sha256: str):
        with app.state.SessionLocal() as s:
            run = s.get(db.Run, run_id)
            e = s.get(db.Experiment, experiment_id)
            try:
                state = app.state.workflow.invoke(Command(resume={"run_id": run_id, "approval_id": approval_id, "code_sha256": code_sha256}), workflow_config(user_id, experiment_id, e.created_at.isoformat()))
                outcome = state["outcome"]
                run.status, run.exit_code, run.logs = outcome["status"], outcome["exit_code"], outcome["logs"]
                if outcome["metrics"]:
                    run.metrics_json = json.dumps(outcome["metrics"])
                run.verification_json = json.dumps(state["verification"])
            except Exception as exc:
                run.status, run.logs = "failed", f"Execution service error: {type(exc).__name__}"
            run.ended_at = datetime.now(timezone.utc)
            e.status = run.status
            s.commit()
            if app.state.rag["settings"].enable_graphrag:
                try:
                    claim = s.get(db.Claim,e.claim_id)
                    app.state.rag["graph"].index_experiment(e,claim,s.get(db.Paper,claim.paper_id),[run],user_id)
                except Exception:
                    # SQL remains authoritative, but surface failed graph synchronization
                    # in the persisted run log rather than silently implying both stores agree.
                    run.logs += "\nKnowledge graph synchronization failed; measured SQL results remain saved. Retry graph indexing after restoring Neo4j."
                    s.commit()

    @app.post("/experiments/{experiment_id}/runs", status_code=202)
    def start_run(experiment_id: int, background_tasks: BackgroundTasks, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        if e.status == "running":
            raise HTTPException(409, "Experiment is already running")
        approval = s.scalar(select(db.Approval).where(db.Approval.experiment_id == e.id, db.Approval.user_id == u.id, db.Approval.code_sha256 == e.code_sha256, db.Approval.consumed_at.is_(None)).order_by(db.Approval.id.desc()))
        if not approval:
            raise HTTPException(403, "Explicit approval of this exact code version is required")
        if hashlib.sha256(e.code.encode()).hexdigest() != e.code_sha256:
            raise HTTPException(403, "Code hash mismatch; save and approve again")
        readiness = check_engine()
        if not readiness["ready"]:
            raise HTTPException(503, f"Podman execution unavailable: {readiness['reason']}")
        consumed = s.execute(update(db.Approval).where(db.Approval.id == approval.id, db.Approval.consumed_at.is_(None)).values(consumed_at=datetime.now(timezone.utc)))
        if consumed.rowcount != 1:
            s.rollback()
            raise HTTPException(403, "Approval has already been used")
        run = db.Run(experiment_id=e.id, approval_id=approval.id, code_sha256=e.code_sha256, status="running")
        s.add(run)
        e.status = "running"
        s.commit()
        background_tasks.add_task(run_background, run.id, e.id, u.id, approval.id, e.code_sha256)
        return {"run_id": run.id, "status": "running"}

    @app.get("/runs/{run_id}")
    def run_detail(run_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        run = s.get(db.Run, run_id)
        if not run:
            raise HTTPException(404, "Run not found")
        owned_experiment(run.experiment_id, u, s)
        return {**object_dict(run, "id", "status", "exit_code", "logs", "started_at", "ended_at"), "metrics": json.loads(run.metrics_json) if run.metrics_json else None, "verification": json.loads(run.verification_json) if run.verification_json else None}

    @app.post("/experiments/{experiment_id}/reports", status_code=201)
    def report(experiment_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        e = owned_experiment(experiment_id, u, s)
        c = s.get(db.Claim, e.claim_id)
        p = s.get(db.Paper, c.paper_id)
        snapshot = json.loads(e.plan_json)["claim_snapshot"]
        report_claim = SimpleNamespace(id=c.id, page_number=snapshot["page"], text=snapshot["text"], metric=snapshot["metric"], reported_value=snapshot["reported_value"])
        run = s.scalar(select(db.Run).where(db.Run.experiment_id == e.id).order_by(db.Run.id.desc()))
        folder = app.state.storage / str(u.id) / str(e.project_id) / "reports"
        path = folder / (secrets.token_hex(16) + ".pdf")
        create_report(path, p, report_claim, e, run)
        saved = db.Report(project_id=e.project_id, experiment_id=e.id, run_id=run.id if run else None, storage_path=str(path))
        s.add(saved)
        s.commit()
        return {"id": saved.id, "experiment_id": e.id, "run_id": saved.run_id, "download_url": f"/reports/{saved.id}/file"}

    @app.get("/reports/{report_id}/file")
    def report_file(report_id: int, u: db.User = Depends(user), s: DBSession = Depends(session)):
        r = s.get(db.Report, report_id)
        if not r:
            raise HTTPException(404, "Report not found")
        owned_project(r.project_id, u, s)
        return FileResponse(security.confined(app.state.storage,r.storage_path), media_type="application/pdf", filename=f"verification-{r.id}.pdf")

    from .rag.routes import install
    delete_paper=install(app, user, session, owned_project, owned_paper)
    intelligence.install(app,user,session,owned_project,owned_paper,delete_project,delete_paper)
    return app


app = create_app()
