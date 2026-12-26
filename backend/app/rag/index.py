"""Deterministic page-preserving chunks and a real persistent Chroma index."""

import hashlib
import threading
from pathlib import Path
from .schemas import Evidence


class IndexUnavailable(RuntimeError):
    pass


def chunks(paper, pages, user_id, settings):
    rows = []
    for page in pages:
        for start in range(0, len(page.text), settings.chunk_size - settings.chunk_overlap):
            text = page.text[start : start + settings.chunk_size].strip()
            if not text:
                continue
            key = f"{user_id}:{paper.project_id}:{paper.id}:{paper.sha256}:{page.number}:{start}:{settings.chunk_size}:{settings.chunk_overlap}"
            rows.append(
                {
                    "id": "src-" + hashlib.sha256(key.encode()).hexdigest()[:24],
                    "text": text,
                    "metadata": {
                        "user_id": user_id,
                        "project_id": paper.project_id,
                        "paper_id": paper.id,
                        "page": page.number,
                        "title": paper.title,
                        "location": f"/papers/{paper.id}/file#page={page.number}",
                        "offset": start,
                        "document_sha256": paper.sha256,
                        "embedding_model": settings.embedding_model,
                        "embedding_revision": settings.embedding_revision,
                    },
                }
            )
            if start + settings.chunk_size >= len(page.text):
                break
    return rows


class Embeddings:
    def __init__(self, settings):
        self.settings = settings
        self.model = None
        self.lock = threading.Lock()

    def encode(self, texts):
        try:
            with self.lock:
                if self.model is None:
                    import os

                    os.environ.setdefault("USE_TF", "0")
                    from sentence_transformers import SentenceTransformer

                    self.model = SentenceTransformer(
                        self.settings.embedding_model,
                        revision=self.settings.embedding_revision,
                        device=self.settings.embedding_device,
                        trust_remote_code=False,
                    )
                return self.model.encode(
                    texts,
                    batch_size=self.settings.embedding_batch_size,
                    normalize_embeddings=True,
                    show_progress_bar=False,
                ).tolist()
        except Exception as exc:
            raise IndexUnavailable(
                "Embedding model unavailable; install dependencies and download the configured model"
            ) from exc


class VectorStore:
    def __init__(self, settings, embeddings=None):
        self.settings = settings
        self.embeddings = embeddings or Embeddings(settings)
        self._collection = None

    def collection(self):
        if self._collection is None:
            try:
                import chromadb
                from chromadb.config import Settings as ChromaSettings

                client = chromadb.PersistentClient(
                    path=str(Path(self.settings.chroma_persist_directory).resolve()),
                    settings=ChromaSettings(anonymized_telemetry=False),
                )
                fingerprint = hashlib.sha256(
                    (
                        self.settings.embedding_model + "@" + self.settings.embedding_revision
                    ).encode()
                ).hexdigest()[:16]
                self._collection = client.get_or_create_collection(
                    "papers-" + fingerprint,
                    metadata={"hnsw:space": "cosine"},
                    embedding_function=None,
                )
            except Exception as exc:
                raise IndexUnavailable("Chroma storage unavailable") from exc
        return self._collection

    @staticmethod
    def where(user_id, project_id, paper_ids=None):
        filters = [{"user_id": user_id}, {"project_id": project_id}]
        if paper_ids:
            filters.append({"paper_id": {"$in": paper_ids}})
        return {"$and": filters}

    def upsert(self, rows, user_id, project_id, paper_id):
        collection = self.collection()
        # Compute before mutating so unavailable models preserve the prior index.
        vectors = self.embeddings.encode([row["text"] for row in rows]) if rows else []
        old = collection.get(where=self.where(user_id, project_id, [paper_id]))["ids"]
        for start in range(0, len(rows), 64):
            batch = rows[start : start + 64]
            collection.upsert(
                ids=[r["id"] for r in batch],
                embeddings=vectors[start : start + 64],
                documents=[r["text"] for r in batch],
                metadatas=[r["metadata"] for r in batch],
            )
        stale = set(old) - {r["id"] for r in rows}
        if stale:
            collection.delete(ids=sorted(stale))
        return len(rows)

    def delete(self, user_id, project_id, paper_ids=None):
        # Every model collection must be cleaned, including previous revisions.
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        client = chromadb.PersistentClient(
            path=str(Path(self.settings.chroma_persist_directory).resolve()),
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        from ..intelligence.vectors import prefix

        for collection in client.list_collections():
            if collection.name.startswith("research-") and not collection.name.startswith(
                prefix(self.settings)
            ):
                continue
            client.get_collection(collection.name, embedding_function=None).delete(
                where=self.where(user_id, project_id, paper_ids)
            )

    def query(self, text, user_id, project_id, paper_ids, top_k):
        collection = self.collection()
        if not collection.get(where=self.where(user_id, project_id, paper_ids), limit=1)["ids"]:
            raise IndexUnavailable("No semantic index for this selection; index the papers first")
        result = collection.query(
            query_embeddings=self.embeddings.encode([text]),
            n_results=top_k,
            where=self.where(user_id, project_id, paper_ids),
            include=["documents", "metadatas", "distances"],
        )
        return [
            Evidence(
                id=key,
                paper_id=meta["paper_id"],
                page=meta["page"],
                text=doc,
                title=meta["title"],
                location=meta["location"],
                score=1 - distance,
            )
            for key, doc, meta, distance in zip(
                result["ids"][0],
                result["documents"][0],
                result["metadatas"][0],
                result["distances"][0],
            )
        ]
