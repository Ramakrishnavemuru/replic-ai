import time
from .schemas import Answer, Reformulation
from .llm import ProviderError
from .retrieval import terms


def validate_citations(answer, evidence):
    allowed = {item.id for item in evidence}
    if not answer.insufficient_evidence and not answer.statements:
        raise ValueError('Answer has no supported statements')
    if any(not set(statement.citations) <= allowed for statement in answer.statements):
        raise ValueError('Answer contains citations outside retrieved evidence')
    return answer


class Answers:
    def __init__(self, settings, retrieval, llm):
        self.settings, self.retrieval, self.llm = settings,retrieval,llm

    def answer(self, request, rows, user_id, project_id, history=None):
        attempts, usage, total_ms = [], [], 0.0
        query = request.query
        # Follow-up context is data, never a privileged instruction.
        if history:
            rewritten, used = self.llm.generate(Reformulation,'Resolve the current question against conversation history into a standalone search query.',{'question':query,'history':history[-6:]})
            query = rewritten.query; usage.append(used)
        evidence = []
        for attempt in range((self.settings.corrective_rag_max_retries if request.corrective else 0)+1):
            result = self.retrieval.search(request.model_copy(update={'query':query}),rows,user_id,project_id)
            total_ms += result.latency_ms
            evidence = result.evidence
            query_terms = set(terms(query))
            coverage = max((len(query_terms & set(terms(e.text)))/max(1,len(query_terms)) for e in evidence),default=0)
            sufficient = bool(evidence) and coverage >= self.settings.relevance_min_overlap
            attempts.append({'query':query,'evidence':[e.model_dump() for e in evidence],'coverage':coverage,'decision':'generate' if sufficient else 'weak_evidence','methods':result.methods})
            if sufficient: break
            if attempt == (self.settings.corrective_rag_max_retries if request.corrective else 0):
                return {'answer':Answer(insufficient_evidence=True,missing_information='No sufficiently relevant evidence found in the selected papers.'),'evidence':evidence,'attempts':attempts,'usage':{'calls':usage},'retrieval_latency_ms':total_ms,'answer_latency_ms':0.0}
            rewritten, used = self.llm.generate(Reformulation,'Reformulate this search query to improve retrieval. Do not answer it.',{'question':request.query,'previous_query':query,'evidence':[e.model_dump() for e in evidence]})
            query = rewritten.query; usage.append(used)
        started = time.perf_counter()
        aliases = {f'C{i}': item.id for i, item in enumerate(evidence, 1)}
        model_evidence = [dict(e.model_dump(), citation_id=f'C{i}') for i, e in enumerate(evidence, 1)]
        for retry in range(2):
            answer, used = self.llm.generate(Answer,'Answer only from evidence. Every statement must cite only an allowed citation ID (C1, C2, etc.) from allowed_citation_ids; never invent a citation. Separate facts from interpretation; say insufficient if evidence does not support the answer.',{'question':request.query,'history':history or [],'evidence':model_evidence, 'allowed_citation_ids':list(aliases), 'citation_retry':bool(retry)})
            usage.append(used)
            try:
                normalized = []
                for statement in answer.statements:
                    normalized.append(statement.model_copy(update={'citations':[aliases.get(c,c) for c in statement.citations]}))
                answer = answer.model_copy(update={'statements':normalized, 'missing_information':'' if normalized and not answer.insufficient_evidence else answer.missing_information})
                validate_citations(answer,evidence)
                return {'answer':answer,'evidence':evidence,'attempts':attempts,'usage':{'calls':usage},'retrieval_latency_ms':total_ms,'answer_latency_ms':(time.perf_counter()-started)*1000}
            except ValueError:
                if retry: raise ProviderError('Model returned invalid citations twice; answer withheld')
