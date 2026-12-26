import json
from time import perf_counter
from fastapi.responses import StreamingResponse
from fastapi import Depends, HTTPException, Query
from pydantic import Field
from sqlalchemy import select, func
from .. import db
from . import indexing, network, pipeline
from .research_models import IndexJob, Chunk, SearchRun, Study, Finding, External
from .research_search import (
    Question,
    Request,
    Selection,
    Mode,
    papers,
    corpus,
    retrieve,
    answer,
    elapsed,
)
from .workspaces import Input, Limit, Offset, Search, many


class Thread(Input):
    workspace_id: int
    title: str = Field(min_length=1, max_length=200)


class GraphRequest(Selection):
    query: str = Field("", max_length=300)
    entity_type: str = Field("", max_length=300)
    limit: int = Field(60, ge=2, le=100)


def install(app, r, user, session, owned, owned_paper):
    cfg = app.state.rag["settings"]

    def submit(s, p):
        pipeline.idle(s, p.id)
        if not s.scalar(select(db.Page.id).where(db.Page.paper_id == p.id)):
            raise HTTPException(409, "Process this paper first")
        j = s.get(IndexJob, p.id)
        if j and j.status in indexing.WORKING + ("queued",):
            return
        if (
            s.scalar(select(func.count()).select_from(IndexJob).where(IndexJob.status == "queued"))
            >= app.state.config.max_pending_jobs
        ):
            raise HTTPException(429, "Index queue is full")
        indexing.queue(s, p)

    @r.post("/papers/{paper_id}/index", status_code=202)
    @r.post("/papers/{paper_id}/reindex", status_code=202)
    def enqueue(paper_id: int, u=Depends(user), s=Depends(session)):
        submit(s, owned_paper(paper_id, u, s))
        s.commit()
        return indexing.status(s.get(IndexJob, paper_id), cfg)

    @r.get("/papers/{paper_id}/index-status")
    def status(paper_id: int, u=Depends(user), s=Depends(session)):
        owned_paper(paper_id, u, s)
        return indexing.status(s.get(IndexJob, paper_id), cfg)

    @r.get("/papers/{paper_id}/chunks")
    def chunks(
        paper_id: int,
        limit: Limit = 25,
        offset: Offset = 0,
        content_type: Search = "",
        u=Depends(user),
        s=Depends(session),
    ):
        owned_paper(paper_id, u, s)
        stmt = select(Chunk).where(Chunk.paper_id == paper_id, Chunk.owner_id == u.id)
        if content_type:
            stmt = stmt.where(Chunk.content_type == content_type)
        return many(
            s,
            stmt.order_by(Chunk.chunk_index),
            limit,
            offset,
            lambda row: {
                k.name: getattr(row, k.name) for k in Chunk.__table__.columns if k.name != "tokens"
            },
        )

    @r.get("/research/settings")
    def settings(u=Depends(user)):
        info = {
            k: getattr(cfg, k)
            for k in (
                "embedding_model",
                "embedding_revision",
                "embedding_device",
                "embedding_batch_size",
                "research_vectors",
                "research_chunk_words",
                "research_overlap_words",
                "vector_candidates",
                "keyword_candidates",
                "rrf_constant",
                "rerank_limit",
                "context_chars",
                "retrieval_top_k",
                "corrective_rag_max_retries",
                "enable_reranking",
                "reranker_model",
                "enable_graphrag",
                "graph_max_traversal_depth",
                "scholarly_providers",
                "discovery_limit",
                "discovery_timeout",
                "vision_model",
            )
        }
        info.update(
            graph=app.state.rag["graph"].health(),
            reranker_loaded=app.state.rag["retrieval"].reranker.model is not None,
            embedding_loaded=getattr(app.state.vectors.embeddings, "model", None) is not None,
        )
        try:
            if cfg.research_vectors:
                app.state.vectors.collection().count()
            info["chroma"] = "available" if cfg.research_vectors else "disabled"
        except Exception:
            info["chroma"] = "unavailable"
        info["provider_errors"] = dict(app.state.discovery.errors)
        return info

    def gaps(s, w):
        return s.scalars(
            select(Finding)
            .join(Study)
            .where(
                Study.workspace_id == w, Finding.kind == "gap", Finding.review_status != "rejected"
            )
            .limit(500)
        ).all()

    @r.get("/workspaces/{workspace_id}/index-stats")
    def stats(workspace_id: int, u=Depends(user), s=Depends(session)):
        w = owned(workspace_id, u, s).id
        jobs = [
            dict(**indexing.status(j, cfg), title=p.title)
            for j, p in s.execute(
                select(IndexJob, db.Paper).join(db.Paper).where(IndexJob.workspace_id == w)
            )
        ]
        ready = [j for j in jobs if j["status"] in indexing.READY]

        def count(model, *conditions):
            return s.scalar(select(func.count()).select_from(model).where(*conditions))

        def findings(kind):
            return count(
                Finding,
                Finding.kind == kind,
                Finding.study_id.in_(select(Study.id).where(Study.workspace_id == w)),
            )

        nodes, edges = network.projection(
            s.scalars(
                select(Chunk)
                .join(IndexJob, Chunk.paper_id == IndexJob.paper_id)
                .where(Chunk.workspace_id == w, IndexJob.status.in_(indexing.READY))
            ),
            gaps(s, w),
        )
        return dict(
            indexed=len(ready),
            chunks=sum(j["count"] for j in ready),
            vectors=sum(j["count"] for j in ready if j["vector_ready"]),
            conversations=count(db.Conversation, db.Conversation.project_id == w),
            entities=len(nodes),
            relationships=len(edges),
            comparisons=count(Study, Study.workspace_id == w, Study.kind == "comparison"),
            gaps=findings("gap"),
            conflicts=findings("conflict"),
            discovered=count(External, External.workspace_id == w),
            recent=[
                e.data["title"]
                for e in s.scalars(
                    select(External)
                    .where(External.workspace_id == w)
                    .order_by(External.created_at.desc())
                    .limit(3)
                )
            ],
            jobs=jobs,
        )

    def execute(s, u, w, body, mode, conversation=None):
        start = perf_counter()
        owned(w, u, s)
        result = retrieve(app, s, u.id, w, body, mode)
        return finish(s, u, w, body, result, conversation, start)

    def finish(s, u, w, body, result, conversation, start):
        answer(app, s, u.id, body.query, result)
        keys = {e["chunk_id"]: e["source_version"] for e in result["evidence"]}
        if keys:
            live = dict(
                s.execute(
                    select(Chunk.id, Chunk.source_version)
                    .join(IndexJob, Chunk.paper_id == IndexJob.paper_id)
                    .where(
                        Chunk.id.in_(keys),
                        Chunk.owner_id == u.id,
                        Chunk.workspace_id == w,
                        IndexJob.status.in_(indexing.READY),
                    )
                ).all()
            )
            if keys != live:
                raise HTTPException(409, "The sources changed. Retry this question.")
        result["trace"]["total_ms"] = elapsed(start)
        run = SearchRun(
            workspace_id=w,
            paper_ids=list(set(x["paper_id"] for x in result["evidence"])),
            question=body.query,
            trace=result["trace"],
            evidence=result["evidence"],
            citations=result["citations"],
        )
        if conversation:
            if s.scalar(
                select(db.ChatMessage.id).where(
                    db.ChatMessage.conversation_id == conversation.id,
                    ~db.ChatMessage.id.in_(
                        select(SearchRun.message_id).where(SearchRun.message_id.is_not(None))
                    ),
                )
            ):
                raise HTTPException(409, "Open this thread in the legacy assistant")
            message = db.ChatMessage(
                conversation_id=conversation.id,
                question=body.query,
                response_json=json.dumps(result),
            )
            s.add(message)
            s.flush()
            run.message_id = message.id
            run.conversation_id = conversation.id
            result["message_id"] = message.id
        s.add(run)
        s.commit()
        return dict(**result, run_id=run.id)

    def endpoint(mode: Mode):
        def search(body: Request, u=Depends(user), s=Depends(session)):
            return execute(s, u, body.workspace_id, body, mode)

        r.add_api_route("/retrieval/" + mode, search, methods=["POST"], name="Research " + mode)

    for mode in Mode.__args__:
        endpoint(mode)

    def thread(s, u, id):
        c = s.get(db.Conversation, id)
        if not c or c.user_id != u.id:
            raise HTTPException(404, "Conversation unavailable")
        owned(c.project_id, u, s)
        return c

    @r.post("/research/conversations", status_code=201)
    def create(body: Thread, u=Depends(user), s=Depends(session)):
        owned(body.workspace_id, u, s)
        c = db.Conversation(user_id=u.id, project_id=body.workspace_id, title=body.title)
        s.add(c)
        s.commit()
        return dict(id=c.id, title=c.title)

    @r.get("/research/conversations")
    def listing(
        workspace_id: int,
        limit: Limit = 50,
        offset: Offset = 0,
        u=Depends(user),
        s=Depends(session),
    ):
        owned(workspace_id, u, s)
        return many(
            s,
            select(db.Conversation)
            .where(
                db.Conversation.project_id == workspace_id,
                db.Conversation.user_id == u.id,
                ~db.Conversation.id.in_(
                    select(db.ChatMessage.conversation_id).where(
                        ~db.ChatMessage.id.in_(
                            select(SearchRun.message_id).where(SearchRun.message_id.is_not(None))
                        )
                    )
                ),
            )
            .order_by(db.Conversation.id.desc()),
            limit,
            offset,
            lambda c: dict(id=c.id, title=c.title),
        )

    @r.get("/research/conversations/{id}")
    def history(
        id: int, limit: Limit = 50, offset: Offset = 0, u=Depends(user), s=Depends(session)
    ):
        c = thread(s, u, id)
        msgs = many(
            s,
            select(db.ChatMessage)
            .where(db.ChatMessage.conversation_id == id)
            .order_by(db.ChatMessage.id.desc()),
            limit,
            offset,
            lambda m: dict(id=m.id, question=m.question, response=json.loads(m.response_json)),
        )
        return dict(title=c.title, **msgs)

    @r.delete("/research/conversations/{id}", status_code=204)
    def remove(id: int, u=Depends(user), s=Depends(session)):
        s.delete(thread(s, u, id))
        s.commit()

    @r.post("/research/conversations/{id}/messages")
    def ask(id: int, body: Question, stream: bool = False, u=Depends(user), s=Depends(session)):
        c = thread(s, u, id)
        if not stream:
            return execute(s, u, c.project_id, body, body.mode, c)
        start = perf_counter()
        uid, w = u.id, c.project_id
        result = retrieve(app, s, uid, w, body, body.mode)

        def events():
            def encode(event, data):
                return json.dumps({"event": event, "data": data}) + "\n"

            yield encode("evidence", result["evidence"])
            try:
                with app.state.SessionLocal() as dbs:
                    current = dbs.get(db.User, uid)
                    if not current:
                        raise HTTPException(401)
                    thread_record = thread(dbs, current, id)
                    if thread_record.project_id != w:
                        raise HTTPException(409)
                    saved = finish(dbs, current, w, body, result, thread_record, start)
                for item in saved["statements"]:
                    yield encode("statement", item)
                yield encode("saved", saved["message_id"])
            except Exception:
                yield encode(
                    "error", "Could not finalize the answer. Refresh history before retrying."
                )

        return StreamingResponse(
            events(), media_type="application/x-ndjson", headers={"X-Accel-Buffering": "no"}
        )

    @r.get("/research/messages/{id}/citations")
    def cites(id: int, u=Depends(user), s=Depends(session)):
        message = s.get(db.ChatMessage, id)
        if not message:
            raise HTTPException(404, "Message unavailable")
        thread(s, u, message.conversation_id)
        run = s.scalar(select(SearchRun).where(SearchRun.message_id == id))
        return run.citations if run else json.loads(message.response_json).get("evidence", [])

    def graph_view(body, s, u, focus=""):
        w = owned(body.workspace_id, u, s).id
        _, rows = corpus(s, u.id, w, body.paper_ids)
        return network.view(rows, body.query, body.entity_type, focus, body.limit, gaps(s, w))

    @r.post("/graph/search")
    def search_graph(body: GraphRequest, u=Depends(user), s=Depends(session)):
        return graph_view(body, s, u)

    @r.get("/workspaces/{workspace_id}/graph")
    def graph(
        workspace_id: int,
        q: Search = "",
        kind: Search = "",
        paper_id: int | None = None,
        limit: int = Query(60, ge=2, le=100),
        u=Depends(user),
        s=Depends(session),
    ):
        return graph_view(
            GraphRequest(
                workspace_id=workspace_id,
                paper_ids=[paper_id] if paper_id else [],
                query=q,
                entity_type=kind,
                limit=limit,
            ),
            s,
            u,
        )

    @r.get("/papers/{paper_id}/graph")
    def paper_graph(paper_id: int, u=Depends(user), s=Depends(session)):
        return graph_view(
            GraphRequest(workspace_id=owned_paper(paper_id, u, s).project_id, paper_ids=[paper_id]),
            s,
            u,
        )

    @r.get("/graph/entities/{id}")
    @r.get("/graph/entities/{id}/relationships")
    def entity(
        id: str, workspace_id: int, paper_id: int | None = None, u=Depends(user), s=Depends(session)
    ):
        result = graph_view(
            GraphRequest(workspace_id=workspace_id, paper_ids=[paper_id] if paper_id else []),
            s,
            u,
            id,
        )
        if not result["nodes"]:
            raise HTTPException(404, "Entity unavailable")
        return result

    @r.post("/graph/rebuild", status_code=202)
    def rebuild(body: Selection, u=Depends(user), s=Depends(session)):
        owned(body.workspace_id, u, s)
        records = papers(s, body.workspace_id, body.paper_ids)
        if len(records) > 20:
            raise HTTPException(422, "Rebuild at most twenty papers per request")
        for p in records:
            submit(s, p)
        s.commit()
        return {"queued": len(records)}
