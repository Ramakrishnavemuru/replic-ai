"""Authenticated API adapters; service logic lives in separate modules."""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from .. import db
from . import documents
from .config import Settings
from .schemas import ChatRequest, ChatResponse, RetrievalRequest, RetrievalResult, ExtractionReview
from .llm import LLM, ProviderError
from .index import VectorStore, IndexUnavailable, chunks
from .retrieval import Retrieval
from .answers import Answers
from .evaluation import evaluate
from .graph import Graph, GraphUnavailable


def install(app, user, session, owned_project, owned_paper):
    router = APIRouter()
    settings = Settings()
    if not settings.graph_namespace:
        settings.graph_namespace = app.state.graph_namespace
    # Per-app defaults keep test databases and indexes separate.
    if settings.chroma_persist_directory == './data/chroma':
        settings.chroma_persist_directory = str(app.state.storage / 'chroma')
    store = VectorStore(settings)
    llm = LLM(settings)
    graph = Graph(settings)
    retrieval = Retrieval(settings, store, graph=graph)
    answers = Answers(settings, retrieval, llm)
    app.state.rag = {'settings':settings,'store':store,'llm':llm,'retrieval':retrieval,'answers':answers,'graph':graph}

    def rows_for(project_id, paper_ids, u, s):
        owned_project(project_id,u,s)
        selected = list(s.scalars(select(db.Paper).where(db.Paper.project_id == project_id)))
        if paper_ids:
            if not set(paper_ids) <= {p.id for p in selected}: raise HTTPException(404,'Paper not found in project')
            selected = [p for p in selected if p.id in paper_ids]
        rows = []
        for paper in selected:
            pages = list(s.scalars(select(db.Page).where(db.Page.paper_id == paper.id).order_by(db.Page.number)))
            rows.extend(chunks(paper,pages,u.id,settings))
        return rows

    @router.get('/ai/status')
    def status(probe: bool = False, u=Depends(user)):
        return {'llm':llm.status(probe),'embedding_model':settings.embedding_model,'embedding_revision':settings.embedding_revision,
                'reranker_model':settings.reranker_model,'reranking_enabled':settings.enable_reranking,'default_top_k':settings.retrieval_top_k}

    @router.get('/graph/health')
    def graph_health(u=Depends(user)):
        return graph.health()

    @router.post('/papers/{paper_id}/graph-index')
    def graph_index(paper_id:int,u=Depends(user),s=Depends(session)):
        paper=owned_paper(paper_id,u,s)
        pages=list(s.scalars(select(db.Page).where(db.Page.paper_id==paper.id)))
        claims=list(s.scalars(select(db.Claim).where(db.Claim.paper_id==paper.id)))
        try:
            result=graph.index(paper,pages,claims,u.id,settings)
            reviewed=s.scalar(select(db.DocumentExtraction).where(db.DocumentExtraction.paper_id==paper.id,db.DocumentExtraction.reviewed.is_(True)).order_by(db.DocumentExtraction.id.desc()))
            if reviewed:
                from .schemas import Extraction
                result['reviewed_extraction']=graph.index_extraction(paper,pages,Extraction.model_validate_json(reviewed.content_json),u.id,settings)
            return result
        except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc

    @router.get('/projects/{project_id}/knowledge-graph')
    def knowledge_graph(project_id:int,limit:int=200,u=Depends(user),s=Depends(session)):
        owned_project(project_id,u,s)
        try: return graph.project_graph(u.id,project_id,limit)
        except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc

    @router.get('/papers/{paper_id}/knowledge-graph')
    def paper_knowledge_graph(paper_id:int,limit:int=200,u=Depends(user),s=Depends(session)):
        paper=owned_paper(paper_id,u,s)
        try: return graph.paper_graph(u.id,paper.project_id,paper.id,limit)
        except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc

    @router.get('/projects/{project_id}/graph-entities/{key:path}')
    def graph_entity(project_id:int,key:str,u=Depends(user),s=Depends(session)):
        owned_project(project_id,u,s)
        if len(key)>300: raise HTTPException(422,'Entity key is too long')
        try: result=graph.entity(u.id,project_id,key)
        except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc
        if result is None: raise HTTPException(404,'Entity not found')
        return result

    @router.get('/projects/{project_id}/graph-search')
    def graph_search(project_id:int,q:str,u=Depends(user),s=Depends(session)):
        owned_project(project_id,u,s)
        try: return [{'evidence':item['evidence'].model_dump(),'entities':item['entities'],'path':item['path']} for item in graph.retrieve(q,u.id,project_id,[],settings.graph_retrieval_top_k)]
        except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc

    @router.post('/papers/{paper_id}/index')
    def index(paper_id:int,u=Depends(user),s=Depends(session)):
        paper = owned_paper(paper_id,u,s)
        rows = rows_for(paper.project_id,[paper_id],u,s)
        try: count = store.upsert(rows,u.id,paper.project_id,paper_id)
        except (IndexUnavailable,GraphUnavailable) as exc: raise HTTPException(503,str(exc)) from exc
        return {'paper_id':paper_id,'chunks':count,'embedding_model':settings.embedding_model,'revision':settings.embedding_revision}

    @router.delete('/papers/{paper_id}',status_code=204)
    def delete_paper(paper_id:int,u=Depends(user),s=Depends(session)):
        paper = owned_paper(paper_id,u,s)
        from ..intelligence import security,pipeline
        from ..intelligence.models import Figure
        from ..intelligence.workspaces import touch
        pipeline.idle(s,paper.id)
        from ..intelligence.lab_models import Execution,Plan
        from ..intelligence.models import ScientificClaim
        if s.scalar(select(Execution.id).join(Plan).join(ScientificClaim).where(ScientificClaim.paper_id==paper.id,Execution.active_plan.is_not(None))):
            raise HTTPException(409,"Finish or cancel active laboratory runs before deletion")
        from ..intelligence.agents.records import Source
        from ..intelligence.research_models import Member
        from ..intelligence.lab_models import Version
        if (s.scalar(select(Plan.id).join(ScientificClaim).where(ScientificClaim.paper_id==paper.id))
            or s.scalar(select(Source.flow_id).where(Source.paper_id==paper.id))
            or s.scalar(select(Member.study_id).where(Member.paper_id==paper.id))
            or s.scalar(select(Version.id).where(Version.paper_id==paper.id))):
            raise HTTPException(409,"This paper supports a dataset, study, workflow or experiment. Keep it to preserve the research record.")
        figures=[security.confined(app.state.storage,f) for f in s.scalars(select(Figure.path).where(Figure.paper_id==paper.id))]
        running = s.scalar(select(db.Experiment).where(db.Experiment.project_id==paper.project_id,db.Experiment.status=='running'))
        if running: raise HTTPException(409,'Wait for running experiments before deleting papers')
        cleanup_paper = [p for p in s.scalars(select(db.Experiment).join(db.Claim,db.Experiment.claim_id==db.Claim.id).where(db.Claim.paper_id==paper.id))]
        for experiment in cleanup_paper:
            from ..workflow import config
            app.state.workflow.checkpointer.delete_thread(config(u.id,experiment.id,experiment.created_at.isoformat())['configurable']['thread_id'])
        with app.state.index_lock:
            if settings.enable_graphrag:
                try: graph.delete_paper(u.id,paper.project_id,paper.id)
                except GraphUnavailable as exc: raise HTTPException(503,str(exc)) from exc
            from ..intelligence.indexing import cleanup
            cleanup(app,s,u.id,paper.project_id,paper.id)
            path=security.confined(app.state.storage,paper.storage_path)
            security.audit(s,u.id,"paper.deleted",paper.id)
            touch(s,paper.project_id)
            s.delete(paper); s.commit(); path.unlink(missing_ok=True)
        for file in figures: file.unlink(missing_ok=True)
        # History may contain deleted source excerpts; remove project conversations.
        from sqlalchemy import delete
        s.execute(delete(db.Conversation).where(db.Conversation.project_id==paper.project_id)); s.commit()

    @router.post('/papers/{paper_id}/extract')
    def extraction(paper_id:int,u=Depends(user),s=Depends(session)):
        paper = owned_paper(paper_id,u,s)
        pages = list(s.scalars(select(db.Page).where(db.Page.paper_id==paper.id).order_by(db.Page.number)))
        try: result, usage = documents.extract(llm,paper,pages)
        except ProviderError as exc: raise HTTPException(503,str(exc)) from exc
        record = db.DocumentExtraction(paper_id=paper.id,content_json=result.model_dump_json(),provenance=json.dumps({'provider':settings.llm_provider,'model':settings.llm_model,'document_sha256':paper.sha256,'usage':usage,'method':'LLM candidate; human review required'}))
        s.add(record);s.commit()
        return {'id':record.id,'extraction':result,'reviewed':False,'provenance':json.loads(record.provenance)}

    @router.get('/papers/{paper_id}/extractions')
    def extractions(paper_id:int,u=Depends(user),s=Depends(session)):
        owned_paper(paper_id,u,s)
        return [{'id':r.id,'extraction':json.loads(r.content_json),'reviewed':r.reviewed,'provenance':json.loads(r.provenance)} for r in s.scalars(select(db.DocumentExtraction).where(db.DocumentExtraction.paper_id==paper_id).order_by(db.DocumentExtraction.id.desc()))]

    @router.put('/extractions/{extraction_id}')
    def review(extraction_id:int,body:ExtractionReview,u=Depends(user),s=Depends(session)):
        record = s.get(db.DocumentExtraction,extraction_id)
        if not record: raise HTTPException(404,'Extraction not found')
        paper = owned_paper(record.paper_id,u,s)
        pages = list(s.scalars(select(db.Page).where(db.Page.paper_id==paper.id)))
        try: documents.validate_extraction(body.extraction,pages)
        except ValueError as exc: raise HTTPException(422,str(exc)) from exc
        record.content_json = body.extraction.model_dump_json();record.reviewed = True
        record.provenance = json.dumps({**json.loads(record.provenance),'reviewed_by':u.id,'reviewed_at':db.now().isoformat()})
        s.commit()
        graph_status='disabled'
        if settings.enable_graphrag:
            try:
                graph.index(paper,pages,list(s.scalars(select(db.Claim).where(db.Claim.paper_id==paper.id))),u.id,settings)
                graph.index_extraction(paper,pages,body.extraction,u.id,settings)
                graph_status='indexed'
            except GraphUnavailable:
                graph_status='unavailable; use graph-index to retry'
        return {'id':record.id,'reviewed':True,'graph_status':graph_status}

    @router.post('/projects/{project_id}/retrieve',response_model=RetrievalResult)
    def retrieve(project_id:int,body:RetrievalRequest,u=Depends(user),s=Depends(session)):
        rows = rows_for(project_id,body.paper_ids,u,s)
        try: return retrieval.search(body,rows,u.id,project_id)
        except (IndexUnavailable,GraphUnavailable) as exc: raise HTTPException(503,str(exc)) from exc

    @router.post('/projects/{project_id}/chat',response_model=ChatResponse)
    def chat(project_id:int,body:ChatRequest,u=Depends(user),s=Depends(session)):
        rows = rows_for(project_id,body.paper_ids,u,s)
        conversation = s.get(db.Conversation,body.conversation_id) if body.conversation_id else None
        if body.conversation_id and (not conversation or conversation.user_id!=u.id or conversation.project_id!=project_id):
            raise HTTPException(404,'Conversation not found')
        if conversation and s.scalar(select(SearchRun.id).where(SearchRun.conversation_id==conversation.id)):raise HTTPException(409,"Open this conversation in the research workspace")
        history = []
        if conversation:
            records = list(s.scalars(select(db.ChatMessage).where(db.ChatMessage.conversation_id==conversation.id).order_by(db.ChatMessage.id.desc()).limit(6)))
            history = [{'question':m.question,'answer':json.loads(m.response_json)['answer']} for m in reversed(records)]
        try: result = answers.answer(body,rows,u.id,project_id,history)
        except (ProviderError,IndexUnavailable,GraphUnavailable) as exc: raise HTTPException(503,str(exc)) from exc
        if not conversation:
            conversation = db.Conversation(user_id=u.id,project_id=project_id,title=body.query[:200]);s.add(conversation);s.flush()
        response = ChatResponse(conversation_id=conversation.id,**result)
        s.add(db.ChatMessage(conversation_id=conversation.id,question=body.query,response_json=response.model_dump_json()));s.commit()
        return response

    from ..intelligence.research_models import SearchRun
    @router.get('/projects/{project_id}/conversations')
    def conversations(project_id:int,u=Depends(user),s=Depends(session)):
        owned_project(project_id,u,s)
        return [{'id':c.id,'title':c.title} for c in s.scalars(select(db.Conversation).where(db.Conversation.project_id==project_id,db.Conversation.user_id==u.id,~db.Conversation.id.in_(select(SearchRun.conversation_id).where(SearchRun.conversation_id.is_not(None)))).order_by(db.Conversation.id.desc()))]

    @router.get('/conversations/{conversation_id}')
    def history(conversation_id:int,u=Depends(user),s=Depends(session)):
        conversation = s.get(db.Conversation,conversation_id)
        if not conversation or conversation.user_id!=u.id: raise HTTPException(404,'Conversation not found')
        return [{'question':m.question,'response':json.loads(m.response_json)} for m in s.scalars(select(db.ChatMessage).where(db.ChatMessage.conversation_id==conversation_id).order_by(db.ChatMessage.id))]

    @router.post('/projects/{project_id}/evaluations')
    def evaluation(project_id:int,u=Depends(user),s=Depends(session)):
        rows = rows_for(project_id,[],u,s)
        fixture_ids = list(s.scalars(select(db.Paper.id).where(db.Paper.project_id==project_id,db.Paper.fixture.is_(True))))
        try: result = evaluate(rows,u.id,project_id,retrieval,answers,fixture_ids)
        except ValueError as exc: raise HTTPException(422,str(exc)) from exc
        record = db.Evaluation(project_id=project_id,results_json=json.dumps(result));s.add(record);s.commit()
        return {'id':record.id,**result}

    @router.get('/projects/{project_id}/evaluations')
    def evaluations(project_id:int,u=Depends(user),s=Depends(session)):
        owned_project(project_id,u,s)
        return [{'id':r.id,**json.loads(r.results_json)} for r in s.scalars(select(db.Evaluation).where(db.Evaluation.project_id==project_id).order_by(db.Evaluation.id.desc()))]

    app.include_router(router)

    return delete_paper
