"""Confidence scoring helpers."""

from typing import Any


def score_label(confidence: float | None) -> str:
    if confidence is None:
        return "Unverified"
    if confidence >= 0.9:
        return "High Confidence"
    if confidence >= 0.75:
        return "Medium Confidence"
    if confidence >= 0.5:
        return "Low Confidence"
    return "Unverified"


def source_priority(source_type: str | None) -> int:
    priorities = {
        "official_website": 100,
        "regulatory_filing": 95,
        "annual_report": 90,
        "investor_relations": 88,
        "news": 70,
        "business_database": 65,
        "search_result": 55,
        "blog": 30,
    }
    return priorities.get(source_type or "", 40)


def aggregate_confidence(items: list[dict[str, Any]], key: str = "confidence") -> float:
    values = [float(item[key]) for item in items if item.get(key) is not None]
    if not values:
        return 0.0
    return round(sum(values) / len(values), 2)
