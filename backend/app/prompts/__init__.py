"""Prompt loading and user-prompt builders for answer evaluation."""

from pathlib import Path

_PROMPTS_DIR = Path(__file__).resolve().parent


def system_prompt() -> str:
    return (_PROMPTS_DIR / "system_prompt.txt").read_text(encoding="utf-8")


def behavioural_user_prompt(question: str, criteria: list[str], answer: str) -> str:
    criteria_text = "\n".join(f"- {c}" for c in criteria)
    return f"""Evaluate this BEHAVIOURAL interview answer using the STAR framework.

Question: {question}

Expected evaluation criteria:
{criteria_text}

Candidate's answer:
\"\"\"
{answer}
\"\"\"

Respond with a JSON object with exactly these fields:
- "overall_score": integer 0-100
- "category": "behavioural"
- "star_scores": {{"situation": int, "task": int, "action": int, "result": int}}
- "communication_clarity": integer 0-100
- "relevance": integer 0-100
- "strengths": array of strings
- "improvements": array of strings
- "missing_points": array of strings
- "feedback": string (2-4 sentences, specific to this answer)
- "model_answer": string (an EXAMPLE ideal answer, clearly labelled as an example)
- "recommended_duration_seconds": integer"""


def technical_user_prompt(question: str, criteria: list[str], answer: str) -> str:
    criteria_text = "\n".join(f"- {c}" for c in criteria)
    return f"""Evaluate this TECHNICAL interview answer.

Question: {question}

Expected evaluation criteria:
{criteria_text}

Candidate's answer:
\"\"\"
{answer}
\"\"\"

Respond with a JSON object with exactly these fields:
- "overall_score": integer 0-100
- "category": "technical"
- "technical_scores": {{"correctness": int, "conceptual_understanding": int, "explanation_quality": int, "practical_examples": int, "completeness": int, "best_practices": int}}
- "strengths": array of strings
- "improvements": array of strings
- "missing_points": array of strings
- "feedback": string (2-4 sentences, specific to this answer)
- "model_answer": string (an EXAMPLE ideal answer, clearly labelled as an example)
- "recommended_duration_seconds": integer"""