"""Centralised LLM client for Qwen-compatible (OpenAI-style) providers.

This is the only module that talks to the model provider. Services receive an
LLMClient instance (dependency injection) so tests can substitute a fake.
"""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from app.config import Settings, get_settings


class LLMError(RuntimeError):
    """Provider-level failure (network, auth, rate limit, server error)."""


class LLMNotConfiguredError(LLMError):
    """Raised when no API key is configured."""


class LLMResponseError(LLMError):
    """Raised when the model returns unusable content after one retry."""


class LLMClient:
    def __init__(
        self,
        settings: Settings | None = None,
        transport: httpx.BaseTransport | None = None,
    ):
        self._settings = settings or get_settings()
        self._http = httpx.Client(
            timeout=self._settings.llm_timeout_seconds,
            transport=transport,
        )

    @property
    def configured(self) -> bool:
        return self._settings.llm_configured

    def complete(self, system_prompt: str, user_prompt: str) -> str:
        """Send a chat completion request and return the assistant message."""
        if not self._settings.llm_configured:
            raise LLMNotConfiguredError(
                "LLM API key is not configured. Set LLM_API_KEY in backend/.env "
                "(see .env.example)."
            )

        payload = {
            "model": self._settings.llm_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": self._settings.llm_max_tokens,
            "temperature": 0.2,
        }

        try:
            response = self._http.post(
                f"{self._settings.llm_base_url.rstrip('/')}/chat/completions",
                json=payload,
                headers={"Authorization": f"Bearer {self._settings.llm_api_key}"},
            )
        except httpx.HTTPError as exc:
            raise LLMError(f"LLM provider request failed: {type(exc).__name__}") from exc

        if response.status_code == 429:
            raise LLMError("LLM provider rate limit reached. Please wait and retry.")
        if response.status_code in (401, 403):
            raise LLMError("LLM provider rejected the API key. Check LLM_API_KEY.")
        if response.status_code >= 400:
            raise LLMError(f"LLM provider returned HTTP {response.status_code}.")

        try:
            body = response.json()
            content = body["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise LLMError("LLM provider returned an unexpected response shape.") from exc

        if not isinstance(content, str) or not content.strip():
            raise LLMError("LLM provider returned empty content.")
        return content

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """Complete and parse JSON output. Retries once on malformed JSON."""
        last_error: str = ""
        for attempt in range(2):
            prompt = user_prompt
            if attempt == 1:
                prompt = (
                    f"{user_prompt}\n\nIMPORTANT: Your previous response was not "
                    "valid JSON. Respond with ONLY a single valid JSON object, "
                    "no markdown fences and no extra text."
                )
            content = self.complete(system_prompt, prompt)
            parsed = _extract_json(content)
            if parsed is not None:
                return parsed
            last_error = content[:200]
        raise LLMResponseError(
            "Model did not return valid JSON after one retry. "
            f"Last output started with: {last_error!r}"
        )


_FENCE_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def _extract_json(content: str) -> dict[str, Any] | None:
    """Parse a JSON object from model output, tolerating markdown fences."""
    candidates = [content]
    fenced = _FENCE_RE.search(content)
    if fenced:
        candidates.append(fenced.group(1))
    # Also try the outermost brace span.
    start, end = content.find("{"), content.rfind("}")
    if start != -1 and end > start:
        candidates.append(content[start : end + 1])

    for candidate in candidates:
        try:
            parsed = json.loads(candidate)
        except (json.JSONDecodeError, ValueError):
            continue
        if isinstance(parsed, dict):
            return parsed
    return None