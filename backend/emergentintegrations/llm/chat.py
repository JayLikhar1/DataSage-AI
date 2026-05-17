"""
Shim for emergentintegrations.llm.chat
Uses local Ollama (qwen2.5:0.5b) instead of Gemini.
"""
import asyncio
import logging
import json
import urllib.request
from dataclasses import dataclass, field
from typing import List

logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5:0.5b"


@dataclass
class UserMessage:
    text: str


@dataclass
class _HistoryMessage:
    role: str   # "user" or "assistant"
    content: str


class LlmChat:
    """Minimal shim matching the emergentintegrations LlmChat interface."""

    def __init__(self, api_key: str, session_id: str, system_message: str = ""):
        self._session_id = session_id
        self._system_message = system_message
        self._model_name = DEFAULT_MODEL
        self._history: List[_HistoryMessage] = []

    def with_model(self, provider: str, model_name: str) -> "LlmChat":
        # Always use local Ollama model
        self._model_name = DEFAULT_MODEL
        return self

    async def send_message(self, message: UserMessage) -> str:
        try:
            # Build messages list for Ollama chat API
            messages = []
            if self._system_message:
                messages.append({"role": "system", "content": self._system_message})
            for h in self._history:
                messages.append({"role": h.role, "content": h.content})
            messages.append({"role": "user", "content": message.text})

            payload = json.dumps({
                "model": self._model_name,
                "messages": messages,
                "stream": False,
            }).encode("utf-8")

            loop = asyncio.get_event_loop()

            def _call():
                req = urllib.request.Request(
                    f"{OLLAMA_BASE_URL}/api/chat",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=120) as resp:
                    return json.loads(resp.read().decode("utf-8"))

            data = await loop.run_in_executor(None, _call)
            reply = data.get("message", {}).get("content", "")

            # Store history for multi-turn context
            self._history.append(_HistoryMessage(role="user", content=message.text))
            self._history.append(_HistoryMessage(role="assistant", content=reply))

            return reply

        except Exception as e:
            logger.exception("Ollama call failed: %s", e)
            return f"[LLM error: {e}]"
