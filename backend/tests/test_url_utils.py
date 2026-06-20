import pytest

from app.utils.url_utils import extract_domain, normalize_url, url_priority_score


def test_normalize_url_adds_https() -> None:
    assert normalize_url("example.com") == "https://example.com"


def test_extract_domain() -> None:
    assert extract_domain("https://www.example.com/about") == "example.com"


def test_url_priority_score() -> None:
    about_score = url_priority_score("https://example.com/about")
    random_score = url_priority_score("https://example.com/random-page")
    assert about_score > random_score
