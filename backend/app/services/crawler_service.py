"""Website crawler service."""

import asyncio
import re
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import get_settings
from app.storage.local_storage import LocalStorage
from app.utils.text_cleaning import html_to_text, truncate_text
from app.utils.url_utils import PRIORITY_KEYWORDS, extract_domain, is_same_domain, url_priority_score

settings = get_settings()


class CrawlerService:
    def __init__(self, storage: LocalStorage | None = None) -> None:
        self.storage = storage or LocalStorage()

    async def check_reachable(self, url: str) -> bool:
        try:
            async with httpx.AsyncClient(follow_redirects=True, timeout=20.0) as client:
                response = await client.get(url)
                return response.status_code < 500
        except httpx.HTTPError:
            return False

    async def fetch_page(self, url: str) -> tuple[str, str, str]:
        async with httpx.AsyncClient(follow_redirects=True, timeout=30.0) as client:
            response = await client.get(url, headers={"User-Agent": "CompanyIntelligenceBot/1.0"})
            response.raise_for_status()
            html = response.text
            soup = BeautifulSoup(html, "lxml")
            title = soup.title.string.strip() if soup.title and soup.title.string else url
            text = truncate_text(html_to_text(html))
            return html, title, text

    def extract_links(self, base_url: str, html: str, domain: str) -> list[str]:
        soup = BeautifulSoup(html, "lxml")
        links: set[str] = set()
        for anchor in soup.find_all("a", href=True):
            href = anchor["href"].strip()
            if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            absolute = urljoin(base_url, href)
            parsed = urlparse(absolute)
            if parsed.scheme not in {"http", "https"}:
                continue
            clean = absolute.split("#")[0].rstrip("/")
            if is_same_domain(clean, domain):
                links.add(clean)
        return sorted(links, key=url_priority_score, reverse=True)

    def slugify_url(self, url: str) -> str:
        path = urlparse(url).path.strip("/") or "home"
        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", path)
        return slug[:80] or "home"

    async def crawl_website(
        self,
        analysis_id: str,
        start_url: str,
        domain: str,
        max_pages: int,
        max_depth: int = 2,
    ) -> list[dict]:
        visited: set[str] = set()
        queue: list[tuple[str, int]] = [(start_url.rstrip("/"), 0)]
        pages: list[dict] = []

        while queue and len(pages) < max_pages:
            url, depth = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)

            try:
                html, title, text = await self.fetch_page(url)
            except Exception:
                continue

            slug = self.slugify_url(url)
            self.storage.save_raw_page(analysis_id, slug, html)
            self.storage.save_clean_text(analysis_id, slug, text)

            if not text or len(text) < 80:
                continue

            pages.append(
                {
                    "url": url,
                    "title": title,
                    "content": text,
                    "source_type": "official_website",
                }
            )

            if depth >= max_depth:
                continue

            for link in self.extract_links(url, html, domain):
                if link not in visited and any(k in link.lower() for k in PRIORITY_KEYWORDS):
                    queue.append((link, depth + 1))
                elif link not in visited and depth == 0:
                    queue.append((link, depth + 1))

            await asyncio.sleep(0.2)

        return pages
