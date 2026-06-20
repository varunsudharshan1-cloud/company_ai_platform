"""Chat service."""

import json

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.prompts import CHAT_PROMPT
from app.repositories.analysis_repository import AnalysisRepository
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService, LLMServiceError
from app.services.qdrant_service import QdrantService
from app.utils.logging import get_logger

logger = get_logger(__name__)


class ChatService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = AnalysisRepository(session)
        self.llm = LLMService()
        self.embeddings = EmbeddingService()
        self.qdrant = QdrantService()

    async def ask(self, analysis_id: str, question: str) -> dict:
        analysis = await self.repo.get_analysis(analysis_id)
        if not analysis:
            raise ValueError("Analysis not found")

        report_record = await self.repo.get_latest_report(analysis_id)
        report_text = report_record.report_json if report_record else "{}"

        context = ""
        sources: list[str] = []

        if self.embeddings.is_configured:
            try:
                vectors = await self.embeddings.embed_texts([question])
                hits = await self.qdrant.search(analysis_id, vectors[0], limit=5)
                context = "\n\n".join(
                    f"URL: {hit.get('source_url')}\nContent: {hit.get('content', '')[:2000]}"
                    for hit in hits
                )
                sources = [hit.get("source_url") for hit in hits if hit.get("source_url")]
            except LLMServiceError as exc:
                logger.warning("Retrieval unavailable: %s", exc)

        if not self.llm.is_configured:
            answer = (
                "OpenAI API key is not configured. Add OPENAI_API_KEY to backend/.env to enable chat."
            )
            await self.repo.add_chat_message(analysis_id, "user", question)
            await self.repo.add_chat_message(analysis_id, "assistant", answer, [])
            return {"answer": answer, "sources": []}

        prompt = CHAT_PROMPT.format(
            question=question,
            report=report_text[:12000],
            context=context or "No retrieved context available.",
        )

        try:
            result = await self.llm.extract_json(prompt)
            answer = result.get("answer", "This information was not found in the collected sources.")
            cited_sources = result.get("sources") or sources
            if isinstance(cited_sources, str):
                cited_sources = [cited_sources]
        except LLMServiceError as exc:
            answer = str(exc)
            cited_sources = []

        await self.repo.add_chat_message(analysis_id, "user", question)
        await self.repo.add_chat_message(analysis_id, "assistant", answer, cited_sources)
        return {"answer": answer, "sources": cited_sources}

    async def get_history(self, analysis_id: str) -> list[dict]:
        messages = await self.repo.list_chat_messages(analysis_id)
        return [
            {
                "role": message.role,
                "content": message.content,
                "sources": json.loads(message.sources_json or "[]"),
            }
            for message in messages
        ]
