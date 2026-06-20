"""Text cleaning helpers."""

import re

from bs4 import BeautifulSoup


def html_to_text(html: str) -> str:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    return re.sub(r"\n{3,}", "\n\n", cleaned)


def truncate_text(text: str, max_chars: int = 12000) -> str:
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n...[truncated]"


def guess_company_name_from_title(title: str | None, domain: str) -> str:
    if title:
        parts = re.split(r"[|\-–—]", title)
        candidate = parts[0].strip()
        if candidate and len(candidate) > 2:
            return candidate
    base = domain.split(".")[0]
    return base.replace("-", " ").title()
