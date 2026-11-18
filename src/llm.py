"""Lightweight OpenRouter chat client (OpenAI-compatible)."""

from __future__ import annotations

from typing import Any

import httpx

from src.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_CHAT_MODEL


class OpenRouterError(RuntimeError):
    """Raised when OpenRouter returns a non-success chat completion response."""

    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"OpenRouter {status_code}: {message}")


class OpenRouterClient:
    """Thin HTTP client for OpenRouter chat completions."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        key = api_key if api_key is not None else OPENROUTER_API_KEY
        if not key:
            raise ValueError("OPENROUTER_API_KEY is required")
        self.api_key = key
        self.model = model or OPENROUTER_CHAT_MODEL
        self.base_url = (base_url or OPENROUTER_BASE_URL).rstrip("/")
        self.timeout = timeout

    def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        model: str | None = None,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        """Call chat completions and return a normalized assistant message."""
        payload: dict[str, Any] = {
            "model": model or self.model,
            "messages": messages,
        }
        if tools:
            payload["tools"] = tools
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/4Geeks/demo-expense-tracker-agent",
            "X-Title": "Demo Expense Tracker Agent",
        }

        url = f"{self.base_url}/chat/completions"
        print("openrouter_url", url)
        print("openrouter_model", payload["model"])
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            if response.is_error:
                detail = _extract_error_message(response)
                print("openrouter_error", detail)
                raise OpenRouterError(response.status_code, detail)
            body = response.json()

        message = body["choices"][0]["message"]
        content = message.get("content")
        # Some reasoning models may briefly return empty content; keep reasoning
        # only as a last-resort fallback for debugging empty finals.
        if not content and not message.get("tool_calls"):
            content = message.get("reasoning")
        return {
            "role": message.get("role", "assistant"),
            "content": content,
            "tool_calls": message.get("tool_calls"),
        }


def _extract_error_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return response.text.strip() or response.reason_phrase
    error = payload.get("error") if isinstance(payload, dict) else None
    if isinstance(error, dict):
        return str(error.get("message") or error)
    if isinstance(error, str):
        return error
    return response.text.strip() or response.reason_phrase
