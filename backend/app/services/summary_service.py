"""Computes the end-of-interview summary from stored answers."""

from __future__ import annotations

from typing import Any

from app.schemas.evaluation import BehaviouralEvaluation, TechnicalEvaluation


def build_summary(session: dict[str, Any], answers: list[dict[str, Any]]) -> dict[str, Any]:
    evaluated = [a for a in answers if a.get("evaluation")]

    technical = [a for a in evaluated if a["category"] == "technical"]
    behavioural = [a for a in evaluated if a["category"] == "behavioural"]

    star_averages = None
    if behavioural:
        star_averages = {
            key: round(
                sum(a["evaluation"]["star_scores"][key] for a in behavioural)
                / len(behavioural),
                1,
            )
            for key in ("situation", "task", "action", "result")
        }

    question_scores = [
        {
            "question_id": a["question_id"],
            "question_text": a["question_text"],
            "category": a["category"],
            "overall_score": a["evaluation"]["overall_score"],
            "duration_seconds": a["duration_seconds"],
        }
        for a in evaluated
    ]

    strongest, improvement = _strongest_and_improvement_areas(evaluated)
    return {
        "session_id": session["id"],
        "overall_score": session.get("overall_score"),
        "technical_avg": session.get("technical_avg"),
        "behavioural_avg": session.get("behavioural_avg"),
        "star_averages": star_averages,
        "strongest_areas": strongest,
        "improvement_areas": improvement,
        "question_scores": question_scores,
        "recommended_topics": _recommended_topics(evaluated),
    }


def _strongest_and_improvement_areas(
    evaluated: list[dict[str, Any]],
) -> tuple[list[str], list[str]]:
    """Derive areas from evaluation feedback lists across answers."""
    strengths: list[str] = []
    improvements: list[str] = []
    for answer in evaluated:
        evaluation = answer["evaluation"]
        strengths.extend(evaluation.get("strengths") or [])
        improvements.extend(evaluation.get("improvements") or [])

    # Keep the most specific, non-duplicate items, capped for readability.
    def dedupe(items: list[str], limit: int = 5) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for item in items:
            key = item.strip().lower()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
            if len(result) >= limit:
                break
        return result

    return dedupe(strengths), dedupe(improvements)


def _recommended_topics(evaluated: list[dict[str, Any]]) -> list[str]:
    """Recommend topics from the weakest answers and their missing points."""
    if not evaluated:
        return []

    weakest = sorted(evaluated, key=lambda a: a["evaluation"]["overall_score"])[:3]
    topics: list[str] = []
    for answer in weakest:
        if answer["evaluation"]["overall_score"] >= 70:
            continue
        missing = answer["evaluation"].get("missing_points") or []
        if missing:
            topics.append(f"{answer['question_text']} — focus on: {missing[0]}")
        else:
            topics.append(f"Revise: {answer['question_text']}")

    # If everything scored well, recommend depth practice instead.
    if not topics:
        topics.append(
            "Strong performance — practise advanced system design and "
            "behavioural storytelling depth."
        )
    return topics[:5]