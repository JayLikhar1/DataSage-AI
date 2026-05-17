"""LLM-powered agents (Gemini 2.5 Flash via Emergent universal key)."""
import os
import json
import logging
from typing import Any, Dict, List, AsyncIterator
from emergentintegrations.llm.chat import LlmChat, UserMessage

logger = logging.getLogger(__name__)

EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "")
MODEL_PROVIDER = "gemini"
MODEL_NAME = "gemini-2.5-flash"


def _new_chat(session_id: str, system: str) -> LlmChat:
    return LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=session_id,
        system_message=system,
    ).with_model(MODEL_PROVIDER, MODEL_NAME)


async def _ask(session_id: str, system: str, prompt: str) -> str:
    chat = _new_chat(session_id, system)
    try:
        resp = await chat.send_message(UserMessage(text=prompt))
        return str(resp)
    except Exception as e:
        logger.exception("LLM call failed")
        return f"[LLM unavailable: {e}]"


async def generate_insights(
    dataset_id: str,
    context: str,
    correlations: List[Dict[str, Any]],
    numeric_stats: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    system = (
        "You are DataSage, an autonomous senior data analyst. "
        "Given a dataset summary, produce 5 concise, business-grade insights. "
        "Each insight must be a short, decisive observation a CEO would care about. "
        "Output strictly as a JSON array of objects: "
        '[{"title": str, "detail": str, "severity": "info|warn|critical"}]. '
        "No markdown, no preamble."
    )
    prompt = (
        f"DATASET CONTEXT:\n{context}\n\n"
        f"NUMERIC STATS: {json.dumps(numeric_stats)[:1200]}\n\n"
        f"TOP CORRELATIONS: {json.dumps(correlations)[:600]}\n\n"
        "Return JSON array only."
    )
    text = await _ask(f"insights-{dataset_id}", system, prompt)
    return _parse_json_array(text, fallback_field="detail")


async def generate_chart_explanations(
    dataset_id: str, context: str, charts: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    """Add an LLM-generated `explanation` field to each chart spec."""
    if not charts:
        return charts
    titles = [{"i": i, "type": c["type"], "title": c["title"]} for i, c in enumerate(charts)]
    system = (
        "You are a senior analyst. For each chart, write a single-sentence business "
        "explanation (max 22 words). Output JSON array of "
        '[{"i": int, "explanation": str}]. JSON only.'
    )
    prompt = f"CONTEXT:\n{context}\n\nCHARTS:{json.dumps(titles)}\n\nReturn JSON."
    text = await _ask(f"charts-{dataset_id}", system, prompt)
    arr = _parse_json_array(text)
    mapping = {item.get("i"): item.get("explanation", "") for item in arr if isinstance(item, dict)}
    for i, c in enumerate(charts):
        c["explanation"] = mapping.get(i, "")
    return charts


async def generate_executive_summary(
    dataset_id: str,
    context: str,
    insights: List[Dict[str, Any]],
    anomalies: Dict[str, Any],
    forecast: Dict[str, Any] | None,
) -> str:
    system = (
        "You are DataSage, writing a sharp executive summary for the C-suite. "
        "3 short paragraphs: (1) what the data shows, (2) risks & anomalies, "
        "(3) recommendations & forecast. Plain prose. No markdown headers, "
        "no bullet lists, max 220 words total."
    )
    payload = {
        "context": context[:1800],
        "insights": insights[:6],
        "anomalies": {
            "available": anomalies.get("available"),
            "total": anomalies.get("total"),
            "pct": anomalies.get("pct"),
        },
        "forecast": (
            {
                "target": forecast.get("target"),
                "trend": forecast.get("trend"),
                "slope": forecast.get("slope"),
                "horizon_days": forecast.get("horizon_days"),
            }
            if forecast and forecast.get("available")
            else None
        ),
    }
    return await _ask(
        f"exec-{dataset_id}", system, json.dumps(payload)
    )


async def chat_stream(
    dataset_id: str, context: str, history: List[Dict[str, str]], message: str
) -> AsyncIterator[str]:
    """Stream a chat response by chunking the final reply (Gemini SDK here is not
    natively async-streaming via emergentintegrations). We emit progressive
    chunks for a streaming-like UX over SSE."""
    system = (
        "You are DataSage, an AI data analyst chatting about a specific dataset. "
        "Always ground answers in the provided dataset summary. If unsure, say so. "
        "Be concise, business-grade. Use plain text. When asked for numbers, give "
        "your best estimate from the summary and note assumptions."
    )
    convo_str = "\n".join(
        f"{m['role'].upper()}: {m['content']}" for m in history[-8:]
    )
    prompt = (
        f"DATASET CONTEXT:\n{context}\n\n"
        f"CONVERSATION SO FAR:\n{convo_str}\n\n"
        f"USER: {message}\n\nASSISTANT:"
    )
    full = await _ask(f"chat-{dataset_id}", system, prompt)
    # chunk the response for SSE streaming feel
    words = full.split(" ")
    buf = []
    for i, w in enumerate(words):
        buf.append(w)
        if (i + 1) % 6 == 0:
            yield " ".join(buf) + " "
            buf = []
    if buf:
        yield " ".join(buf)


def _parse_json_array(text: str, fallback_field: str = "detail") -> List[Dict[str, Any]]:
    """Extract a JSON array from a possibly noisy LLM response."""
    if not text:
        return []
    # strip code fences
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`")
        # drop possible language tag
        if t.lower().startswith("json"):
            t = t[4:]
        t = t.strip()
    # try direct
    try:
        v = json.loads(t)
        if isinstance(v, list):
            return v
        if isinstance(v, dict):
            return [v]
    except Exception:
        pass
    # find first [ ... ]
    start = t.find("[")
    end = t.rfind("]")
    if start != -1 and end != -1 and end > start:
        try:
            v = json.loads(t[start : end + 1])
            if isinstance(v, list):
                return v
        except Exception:
            pass
    # final fallback: wrap as single insight
    return [{"title": "Insight", fallback_field: text[:280], "severity": "info"}]
