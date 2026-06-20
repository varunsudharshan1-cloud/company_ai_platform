"""URL normalization and validation helpers."""

from urllib.parse import urlparse, urlunparse


def normalize_url(url: str) -> str:
    cleaned = url.strip()
    if not cleaned.startswith(("http://", "https://")):
        cleaned = f"https://{cleaned}"
    parsed = urlparse(cleaned)
    if not parsed.netloc:
        raise ValueError("Invalid URL: missing domain")
    normalized = urlunparse((parsed.scheme, parsed.netloc.lower(), parsed.path or "/", "", "", ""))
    return normalized.rstrip("/") if parsed.path in ("", "/") else normalized


def extract_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.lower().removeprefix("www.")


def is_same_domain(url: str, domain: str) -> bool:
    host = urlparse(url).netloc.lower().removeprefix("www.")
    base = domain.lower().removeprefix("www.")
    return host == base or host.endswith(f".{base}")


PRIORITY_KEYWORDS = (
    "about",
    "company",
    "team",
    "leadership",
    "product",
    "service",
    "solution",
    "customer",
    "client",
    "partner",
    "case-study",
    "case-studies",
    "investor",
    "news",
    "blog",
    "careers",
    "contact",
)


def url_priority_score(url: str) -> int:
    lower = url.lower()
    score = 0
    for index, keyword in enumerate(PRIORITY_KEYWORDS):
        if keyword in lower:
            score += len(PRIORITY_KEYWORDS) - index
    return score
