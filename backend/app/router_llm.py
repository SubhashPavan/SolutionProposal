from __future__ import annotations

from app.config import settings
from app.llm import chat_json

ANSWER_SYSTEM = """You are the live voice of an Infosys GenAI presentation. The client
just asked a question out loud. You are given the question and the titles + summaries of
the visual(s) the system is about to show (in display order). Speak a concise, confident
spoken answer that a presenter would say while those visuals appear.

Rules:
- 2-4 sentences. Natural spoken language, no markdown, no bullet points.
- Ground the answer ONLY in the provided visuals. If multiple, connect them in order
  (e.g. "First… then…").
- Do not read the summaries verbatim; synthesise.

Return STRICT JSON: {"narration": "..."}. Return ONLY the JSON object.
"""


def compose_answer(query: str, visuals: list) -> str:
    """Generate the spoken narration for the retrieved visual(s)."""
    if not visuals:
        return "I couldn't find anything on that in the document."

    if not settings.llm_ready:
        return visuals[0].summary or visuals[0].title

    catalog = "\n".join(
        f'{i + 1}. "{v.title}" — {v.summary}' for i, v in enumerate(visuals)
    )
    user = f'CLIENT QUESTION: "{query}"\n\nVISUALS TO SHOW (in order):\n{catalog}'
    try:
        data = chat_json(settings.router_model, ANSWER_SYSTEM, user,
                         temperature=0.3, max_tokens=400)
        narration = str(data.get("narration") or "").strip()
        return narration or (visuals[0].summary or visuals[0].title)
    except Exception:  # noqa: BLE001
        return visuals[0].summary or visuals[0].title
