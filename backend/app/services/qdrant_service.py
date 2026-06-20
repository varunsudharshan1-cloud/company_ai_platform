"""Qdrant vector store with in-memory fallback."""

import hashlib
import uuid
from typing import Any

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class QdrantService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._client = None
        self._memory_store: dict[str, list[dict[str, Any]]] = {}
        self._use_memory = False

    def _connect(self) -> None:
        if self._client is not None or self._use_memory:
            return
        try:
            from qdrant_client import QdrantClient
            from qdrant_client.models import Distance, VectorParams

            self._client = QdrantClient(url=self.settings.qdrant_url)
            collections = [c.name for c in self._client.get_collections().collections]
            if self.settings.qdrant_collection not in collections:
                self._client.create_collection(
                    collection_name=self.settings.qdrant_collection,
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE),
                )
        except Exception as exc:
            logger.warning("Qdrant unavailable, using in-memory fallback: %s", exc)
            self._use_memory = True

    async def upsert_documents(
        self,
        analysis_id: str,
        documents: list[dict[str, Any]],
        vectors: list[list[float]],
    ) -> None:
        self._connect()
        if not documents:
            return

        if self._use_memory:
            self._memory_store[analysis_id] = [
                {"vector": vector, "payload": doc}
                for vector, doc in zip(vectors, documents, strict=True)
            ]
            return

        from qdrant_client.models import PointStruct

        points = []
        for doc, vector in zip(documents, vectors, strict=True):
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector,
                    payload=doc,
                )
            )
        self._client.upsert(collection_name=self.settings.qdrant_collection, points=points)

    async def search(self, analysis_id: str, query_vector: list[float], limit: int = 5) -> list[dict]:
        self._connect()

        if self._use_memory:
            entries = self._memory_store.get(analysis_id, [])
            scored = []
            for entry in entries:
                score = _cosine_similarity(query_vector, entry["vector"])
                if entry["payload"].get("analysis_id") == analysis_id:
                    scored.append({**entry["payload"], "score": score})
            scored.sort(key=lambda item: item["score"], reverse=True)
            return scored[:limit]

        from qdrant_client.models import Filter, FieldCondition, MatchValue

        results = self._client.search(
            collection_name=self.settings.qdrant_collection,
            query_vector=query_vector,
            limit=limit,
            query_filter=Filter(
                must=[FieldCondition(key="analysis_id", match=MatchValue(value=analysis_id))]
            ),
        )
        return [
            {
                **point.payload,
                "score": point.score,
            }
            for point in results
        ]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(x * x for x in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)
