"""Measured page relevance on the explicitly synthetic Iris fixture.

Citation validity is syntactic source membership, NOT semantic faithfulness.
"""
from .schemas import RetrievalRequest
from .llm import ProviderError
from .index import IndexUnavailable
from .graph import GraphUnavailable

QUESTIONS = [
    'What accuracy is reported for Logistic Regression on Iris?',
    'Which dataset is used?',
    'What train test split and random seed are specified?',
]


def evaluate(rows, user_id, project_id, retrieval, answers, fixture_ids):
    if not fixture_ids:
        raise ValueError('Add the synthetic Iris fixture before evaluation')
    expected = {(paper_id,1) for paper_id in fixture_ids}
    results = []
    modes=[('bm25','bm25',False,False),('vector','vector',False,False),('hybrid','hybrid',False,False),('hybrid_reranked','hybrid',True,False),('corrective','hybrid',True,True)]
    if retrieval.settings.enable_graphrag:
        modes.append(('graphrag','graphrag',False,False))
    for label, mode, rerank, corrective in modes:
        cases = []
        for question in QUESTIONS:
            request = RetrievalRequest(query=question, mode=mode, top_k=5, rerank=rerank, corrective=corrective)
            try:
                if corrective:
                    answer = answers.answer(request,rows,user_id,project_id)
                    evidence = answer['evidence']; latency = answer['retrieval_latency_ms']
                    cites = [c for statement in answer['answer'].statements for c in statement.citations]
                    validity = sum(c in {e.id for e in evidence} for c in cites)/len(cites) if cites else None
                    answer_latency = answer['answer_latency_ms']
                else:
                    found = retrieval.search(request,rows,user_id,project_id)
                    evidence, latency = found.evidence, found.latency_ms
                    validity, answer_latency = None, None
                # Page-level labels: deduplicate overlapping chunks from the same page.
                ranked = list(dict.fromkeys((e.paper_id,e.page) for e in evidence))
                relevant = set(ranked) & expected
                cases.append({'question':question,'recall_at_k':len(relevant)/len(expected),
                              'precision_at_k':len(relevant)/len(ranked) if ranked else 0,
                              'mrr':next((1/(i+1) for i,key in enumerate(ranked) if key in expected),0),
                              'citation_validity':validity,'faithfulness':None,
                              'graph_path_coverage':sum(bool(e.relationship_path) for e in evidence)/len(evidence) if mode=='graphrag' and evidence else None,
                              'evidence_path_correctness':None,
                              'retrieval_latency_ms':latency,'answer_latency_ms':answer_latency})
            except (IndexUnavailable,ProviderError,GraphUnavailable) as exc:
                cases.append({'question':question,'blocked':str(exc)})
        completed = [case for case in cases if 'blocked' not in case]
        results.append({'mode':label,'cases':cases,'measured_cases':len(completed),
                        'means':{metric:sum(case[metric] for case in completed)/len(completed) if completed else None for metric in ('recall_at_k','precision_at_k','mrr','retrieval_latency_ms')}})
    return {'dataset':'synthetic Iris, three questions, page-level relevance; small smoke evaluation, not a general benchmark',
            'precision_definition':'relevant unique returned pages / all unique returned pages (up to K chunks)',
            'faithfulness_method':None,'results':results}
