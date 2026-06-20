"""External search service (Tavily / Serper)."""

import httpx

from app.config import get_settings
from app.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

SEARCH_QUERIES = [
    "{company_name} company overview",
    "{company_name} CEO founder leadership",
    "{company_name} revenue funding financials",
    "{company_name} clients customers partners",
    "{company_name} competitors",
    "{company_name} recent news",
    "{company_name} lawsuit controversy risk",
    "{company_name} annual report investor relations",
]


class SearchService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return self.settings.has_external_search

    def build_queries(self, company_name: str) -> list[str]:
        return [template.format(company_name=company_name) for template in SEARCH_QUERIES]

    async def search(self, company_name: str) -> tuple[list[dict], str | None]:
        if not self.is_configured:
            return [], "External search is not configured. Report is based only on the company website."

        results: list[dict] = []
        seen_urls: set[str] = set()

        if self.settings.has_tavily:
            tavily_results = await self._search_tavily(company_name)
            for item in tavily_results:
                url = item.get("url", "")
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    results.append(item)
            return results, None

        serper_results = await self._search_serper(company_name)
        for item in serper_results:
            url = item.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                results.append(item)
        return results, None

    async def _search_tavily(self, company_name: str) -> list[dict]:
        try:
            from tavily import TavilyClient

            client = TavilyClient(api_key=self.settings.tavily_api_key)
            collected: list[dict] = []
            for query in self.build_queries(company_name)[:4]:
                response = client.search(query=query, max_results=3)
                for result in response.get("results", []):
                    collected.append(
                        {
                            "title": result.get("title"),
                            "url": result.get("url"),
                            "snippet": result.get("content") or result.get("snippet"),
                            "published_date": result.get("published_date"),
                            "source_type": "search_result",
                        }
                    )
            return collected
        except Exception as exc:
            logger.warning("Tavily search failed: %s", exc)
            return []

    async def _search_serper(self, company_name: str) -> list[dict]:
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                collected: list[dict] = []
                for query in self.build_queries(company_name)[:4]:
                    response = await client.post(
                        "https://google.serper.dev/search",
                        headers={
                            "X-API-KEY": self.settings.serper_api_key,
                            "Content-Type": "application/json",
                        },
                        json={"q": query, "num": 3},
                    )
                    response.raise_for_status()
                    payload = response.json()
                    for result in payload.get("organic", []):
                        collected.append(
                            {
                                "title": result.get("title"),
                                "url": result.get("link"),
                                "snippet": result.get("snippet"),
                                "published_date": result.get("date"),
                                "source_type": "search_result",
                            }
                        )
                return collected
        except Exception as exc:
            logger.warning("Serper search failed: %s", exc)
            return []
