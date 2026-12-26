from typing import Literal
from urllib.parse import urlsplit
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)
    llm_provider: Literal["none", "openai-compatible", "ollama", "groq", "gemini"] = "none"
    llm_model: str = ""
    llm_base_url: str = "http://127.0.0.1:11434"
    llm_api_key: str = ""
    llm_compact: bool = False
    llm_temperature: float = Field(default=0, ge=0, le=2)
    llm_max_tokens: int = Field(default=2048, ge=64, le=16000)
    llm_timeout: float = Field(default=90, gt=0, le=300)
    llm_retries: int = Field(default=2, ge=0, le=4)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_revision: str = "main"
    chroma_persist_directory: str = "./data/chroma"
    chunk_size: int = Field(default=900, ge=100, le=2000)
    chunk_overlap: int = Field(default=150, ge=0)
    retrieval_top_k: int = Field(default=5, ge=1, le=20)
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    enable_reranking: bool = False
    corrective_rag_max_retries: int = Field(default=2, ge=0, le=3)
    relevance_min_overlap: float = Field(default=0.15, ge=0, le=1)
    neo4j_uri: str = "bolt://127.0.0.1:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = ""
    neo4j_database: str = "neo4j"
    enable_graphrag: bool = False
    graph_extraction_model: str = ""
    graph_retrieval_top_k: int = Field(default=5, ge=1, le=20)
    graph_max_traversal_depth: int = Field(default=2, ge=1, le=3)
    graph_namespace: str = ""

    embedding_batch_size: int = Field(32, ge=1, le=128)
    embedding_device: Literal["cpu", "cuda", "mps"] = "cpu"
    research_vectors: bool = True
    research_chunk_words: int = Field(175, ge=32, le=600)
    research_overlap_words: int = Field(24, ge=0, le=100)
    vector_candidates: int = Field(25, ge=1, le=100)
    keyword_candidates: int = Field(25, ge=1, le=100)
    rrf_constant: int = Field(60, ge=1, le=200)
    rerank_limit: int = Field(20, ge=1, le=80)
    context_chars: int = Field(12000, ge=500, le=50000)
    vision_model: str = ""
    scholarly_providers: str = "crossref,arxiv,openalex"
    openalex_api_key: str = ""
    discovery_timeout: float = Field(8, ge=1, le=30)
    discovery_limit: int = Field(10, ge=1, le=25)
    discovery_retries: int = Field(1, ge=0, le=2)

    @model_validator(mode="after")
    def validate_overlap(self):
        if self.research_overlap_words >= self.research_chunk_words:
            raise ValueError("Research overlap must be smaller than chunk length")
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
        if self.llm_provider != "none" and not self.llm_model.strip():
            raise ValueError("Set LLM_MODEL for the configured LLM_PROVIDER")
        if self.llm_provider in ("groq", "gemini"):
            if not self.llm_api_key:
                raise ValueError("Set LLM_API_KEY for the configured cloud provider")
            self.llm_base_url = {
                "groq": "https://api.groq.com/openai/v1",
                "gemini": "https://generativelanguage.googleapis.com/v1beta/openai",
            }[self.llm_provider]
        if self.llm_provider != "none":
            url = urlsplit(self.llm_base_url)
            if (
                not url.hostname
                or url.username
                or url.password
                or url.query
                or url.fragment
                or url.scheme not in ("http", "https")
            ):
                raise ValueError(
                    "Set LLM_BASE_URL to an HTTP(S) provider endpoint without credentials or query parameters"
                )
            if (
                self.llm_api_key
                and url.scheme != "https"
                and url.hostname not in ("localhost", "127.0.0.1", "::1")
            ):
                raise ValueError("API keys require HTTPS outside loopback")
        return self
