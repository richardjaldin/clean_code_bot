"""HTTP client for Groq Cloud chat completions (OpenAI-compatible)."""

from __future__ import annotations

import json
from typing import Any, Final

import requests

GROQ_CHAT_COMPLETIONS_URL: Final[str] = "https://api.groq.com/openai/v1/chat/completions"


class GroqClientError(RuntimeError):
    """Groq API or transport failure."""


class GroqChatClient:
    """POST chat completions; keeps request/response parsing in one place."""

    def __init__(
        self,
        api_key: str,
        *,
        endpoint: str = GROQ_CHAT_COMPLETIONS_URL,
        session: requests.Session | None = None,
    ) -> None:
        self._endpoint = endpoint
        self._headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        self._session = session or requests.Session()

    def complete_chat(
        self,
        *,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        timeout_sec: int = 120,
    ) -> str:
        body: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }
        try:
            resp = self._session.post(
                self._endpoint,
                headers=self._headers,
                data=json.dumps(body),
                timeout=timeout_sec,
            )
        except requests.RequestException as exc:
            raise GroqClientError(f"Network error calling Groq API: {exc}") from exc

        if resp.status_code >= 400:
            raise GroqClientError(
                f"Groq API error {resp.status_code}: {resp.text[:2000]}"
            )

        try:
            data = resp.json()
            choice = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, ValueError) as exc:
            raise GroqClientError(
                f"Unexpected Groq response shape: {resp.text[:500]}"
            ) from exc

        if not isinstance(choice, str) or not choice.strip():
            raise GroqClientError("Groq returned an empty completion.")
        return choice
