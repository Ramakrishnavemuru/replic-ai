from typing import Literal
from pydantic import BaseModel, Field, ConfigDict


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid')


class Evidence(StrictModel):
    id: str
    paper_id: int
    page: int
    text: str
    score: float = 0
    title: str = ''
    location: str = ''
    graph_entities: list[dict] = Field(default_factory=list)
    relationship_path: list[dict] = Field(default_factory=list)


class RetrievalRequest(StrictModel):
    query: str = Field(min_length=2, max_length=2000)
    mode: Literal['bm25', 'vector', 'hybrid', 'graphrag'] = 'hybrid'
    paper_ids: list[int] = Field(default_factory=list, max_length=50)
    top_k: int = Field(default=5, ge=1, le=20)
    rerank: bool = False
    corrective: bool = True


class ChatRequest(RetrievalRequest):
    conversation_id: int | None = None


class RetrievalResult(StrictModel):
    evidence: list[Evidence]
    latency_ms: float
    methods: list[str]


class Statement(StrictModel):
    text: str
    citations: list[str] = Field(min_length=1)
    kind: Literal['fact', 'interpretation'] = 'fact'


class Answer(StrictModel):
    statements: list[Statement] = Field(default_factory=list)
    insufficient_evidence: bool = False
    missing_information: str = ''


class Reformulation(StrictModel):
    query: str = Field(min_length=2, max_length=2000)


Category = Literal['objective','claim','dataset','algorithm','architecture','metric','hyperparameter','methodology','limitation']

class ScientificItem(StrictModel):
    category: Category
    text: str = Field(min_length=1, max_length=2000)
    value: str | None = None
    page: int = Field(ge=1)
    quote: str = Field(min_length=5, max_length=2000)


class Extraction(StrictModel):
    items: list[ScientificItem] = Field(max_length=100)


class ExtractionReview(StrictModel):
    extraction: Extraction


class ChatResponse(StrictModel):
    conversation_id: int
    answer: Answer
    evidence: list[Evidence]
    attempts: list[dict]
    usage: dict
    answer_latency_ms: float
    retrieval_latency_ms: float
