"""Scoped Chroma collections. SQL is authoritative for content and current source IDs."""

import math
from pathlib import Path
from ..rag.index import VectorStore, IndexUnavailable
from .chunking import digest, model_name


def client(cfg):
    import chromadb
    from chromadb.config import Settings

    return chromadb.PersistentClient(
        path=str(Path(cfg.chroma_persist_directory).resolve()),
        settings=Settings(anonymized_telemetry=False),
    )


def prefix(cfg):
    return "research-" + digest(cfg.graph_namespace)[:16] + "-"


class ResearchStore(VectorStore):
    def collection(self):
        if self._collection is None:
            sig = digest(model_name(self.settings))[:24]
            self._collection = client(self.settings).get_or_create_collection(
                prefix(self.settings) + sig,
                metadata={"hnsw:space": "cosine"},
                embedding_function=None,
            )
        return self._collection

    def index(self, rows):
        c = self.collection()
        first = rows[0]
        where = self.where(first.owner_id, first.workspace_id, [first.paper_id])
        old = c.get(where=where, include=["metadatas"])
        existing = {k: m for k, m in zip(old["ids"], old["metadatas"])}
        stale = set(existing) - {r.id for r in rows}
        cached = {}
        wanted = {r.content_hash for r in rows}
        # A newly inserted paragraph may move all following chunk IDs.
        reusable = {v["hash"]: key for key, v in existing.items() if v.get("hash") in wanted}
        keys = list(reusable.values())
        for start in range(0, len(keys), 64):
            saved = c.get(ids=keys[start : start + 64], include=["embeddings"])
            for key, v in zip(saved["ids"], saved["embeddings"]):
                cached[existing[key]["hash"]] = v.tolist()
        dim = None
        encoded = 0
        for i in range(0, len(rows), 64):
            batch = rows[i : i + 64]
            missing = {r.content_hash: r.content for r in batch if r.content_hash not in cached}
            if missing:
                new = self.embeddings.encode(list(missing.values()))
                if len(new) != len(missing):
                    raise IndexUnavailable("Incomplete embeddings")
                cached.update(zip(missing, new))
                encoded += len(new)
            values = [cached[r.content_hash] for r in batch]
            dim = dim or len(values[0])
            if any(not v or len(v) != dim or not all(map(math.isfinite, v)) for v in values):
                raise IndexUnavailable("Embedding dimension or value mismatch")
            c.upsert(
                ids=[r.id for r in batch],
                embeddings=values,
                metadatas=[
                    dict(
                        user_id=r.owner_id,
                        project_id=r.workspace_id,
                        paper_id=r.paper_id,
                        kind=r.content_type,
                        claim=r.attributes.get("claim_id", "-"),
                        hash=r.content_hash,
                        version=r.source_version,
                    )
                    for r in batch
                ],
            )
        if stale:
            c.delete(ids=list(stale))
        if len(c.get(where=where, include=[])["ids"]) != len(rows):
            raise IndexUnavailable("Index count mismatch")
        return dim, encoded

    def ranked(self, q, uid, wid, pids, k, types, claim):
        where = self.where(uid, wid, pids)
        if types:
            where["$and"].append({"kind": {"$in": types}})
        if claim:
            where["$and"].append({"claim": claim})
        result = self.collection().query(
            query_embeddings=self.embeddings.encode([q]),
            where=where,
            n_results=k,
            include=["distances", "metadatas"],
        )
        return zip(result["ids"][0], result["distances"][0], result["metadatas"][0])
