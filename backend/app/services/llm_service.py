"""OpenAI LLM service."""

import json
from typing import Any

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)


class LLMServiceError(Exception):
    pass


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return self.settings.has_openai

    def _client(self):
        if not self.is_configured:
            raise LLMServiceError(
                "OpenAI API key is not configured. Add OPENAI_API_KEY to backend/.env"
            )
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=self.settings.llm_model,
            api_key=self.settings.openai_api_key,
            temperature=0.1,
        )

    async def extract_json(self, prompt: str) -> dict[str, Any]:
        if not self.is_configured:
            raise LLMServiceError(
                "OpenAI API key is not configured. Add OPENAI_API_KEY to backend/.env"
            )

        client = self._client()
        messages = [
            {
                "role": "system",
                "content": "You are a company intelligence analyst. Return valid JSON only.",
            },
            {"role": "user", "content": prompt},
        ]

        for attempt in range(2):
            try:
                response = await client.ainvoke(messages)
                content = response.content if isinstance(response.content, str) else str(response.content)
                return self._parse_json(content)
            except json.JSONDecodeError:
                logger.warning("JSON parse failed on attempt %s", attempt + 1)
                if attempt == 1:
                    raise LLMServiceError("Failed to parse LLM JSON response")
            except Exception as exc:
                raise LLMServiceError(str(exc)) from exc
        raise LLMServiceError("Failed to extract JSON from LLM")

    def _parse_json(self, content: str) -> dict[str, Any]:
        cleaned = content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:]
            cleaned = cleaned.strip()
        return json.loads(cleaned)

    def format_sources_for_prompt(self, sources: list[dict]) -> str:
        blocks: list[str] = []
        for source in sources[:20]:
            blocks.append(
                "\n".join(
                    [
                        f"URL: {source.get('url', '')}",
                        f"Title: {source.get('title', '')}",
                        f"Type: {source.get('source_type', '')}",
                        f"Content: {(source.get('content') or source.get('snippet') or '')[:3000]}",
                    ]
                )
            )
        return "\n\n---\n\n".join(blocks)
