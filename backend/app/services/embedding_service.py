"""Embedding service."""

from app.config import get_settings
from app.services.llm_service import LLMServiceError
from app.utils.logging import get_logger

logger = get_logger(__name__)


class EmbeddingService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return self.settings.has_openai

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not self.is_configured:
            raise LLMServiceError("OpenAI API key is not configured for embeddings")

        if not texts:
            return []

        try:
            from openai import AsyncOpenAI

            client = AsyncOpenAI(api_key=self.settings.openai_api_key)
            response = await client.embeddings.create(
                model=self.settings.embedding_model,
                input=texts,
            )
            return [item.embedding for item in response.data]
        except Exception as exc:
            logger.warning("Embedding generation failed: %s", exc)
            raise LLMServiceError(str(exc)) from exc
