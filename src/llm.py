"""Lightweight OpenRouter chat client (OpenAI-compatible)."""

from __future__ import annotations

from typing import Any

import httpx

from src.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_CHAT_MODEL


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
    ) -> dict[str, Any]:
        """Call chat completions and return a normalized assistant message."""
        payload: dict[str, Any] = {
            "model": model or self.model,
            "messages": messages,
        }
        if tools:
            payload["tools"] = tools

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/4Geeks/demo-expense-tracker-agent",
            "X-Title": "Demo Expense Tracker Agent",
        }

        url = f"{self.base_url}/chat/completions"
        print("openrouter_url", url)
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()

        message = body["choices"][0]["message"]
        return {
            "role": message.get("role", "assistant"),
            "content": message.get("content"),
            "tool_calls": message.get("tool_calls"),
        }
