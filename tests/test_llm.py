"""Tests for the lightweight OpenRouter chat client."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from src.llm import OpenRouterClient, OpenRouterError


class TestOpenRouterClient(unittest.TestCase):
    def test_chat_posts_openai_compatible_payload(self) -> None:
        mock_response = MagicMock()
        mock_response.is_error = False
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": "hola",
                    }
                }
            ]
        }

        with patch("src.llm.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response

            llm = OpenRouterClient(api_key="test-key", model="google/gemini-2.5-flash")
            result = llm.chat([{"role": "user", "content": "ping"}])

        self.assertEqual(result["content"], "hola")
        kwargs = client.post.call_args
        self.assertIn("/chat/completions", kwargs.args[0])
        payload = kwargs.kwargs["json"]
        self.assertEqual(payload["model"], "google/gemini-2.5-flash")
        self.assertEqual(payload["messages"][0]["content"], "ping")
        headers = kwargs.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer test-key")

    def test_chat_forwards_tools_when_provided(self) -> None:
        mock_response = MagicMock()
        mock_response.is_error = False
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [
                            {
                                "id": "call_1",
                                "type": "function",
                                "function": {
                                    "name": "read_csv",
                                    "arguments": '{"path": "expenses_log.csv"}',
                                },
                            }
                        ],
                    }
                }
            ]
        }
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "read_csv",
                    "description": "Read CSV",
                    "parameters": {"type": "object", "properties": {}},
                },
            }
        ]

        with patch("src.llm.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response
            llm = OpenRouterClient(api_key="test-key")
            result = llm.chat([{"role": "user", "content": "lee"}], tools=tools)

        self.assertIsNone(result["content"])
        self.assertEqual(result["tool_calls"][0]["function"]["name"], "read_csv")
        payload = client.post.call_args.kwargs["json"]
        self.assertEqual(payload["tools"], tools)

    def test_missing_api_key_raises(self) -> None:
        with self.assertRaises(ValueError):
            OpenRouterClient(api_key="")

    def test_chat_raises_openrouter_error_with_message(self) -> None:
        mock_response = MagicMock()
        mock_response.is_error = True
        mock_response.status_code = 404
        mock_response.reason_phrase = "Not Found"
        mock_response.text = '{"error":{"message":"model gone"}}'
        mock_response.json.return_value = {"error": {"message": "model gone"}}

        with patch("src.llm.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response
            llm = OpenRouterClient(api_key="test-key", model="deepseek/deepseek-r1")
            with self.assertRaises(OpenRouterError) as ctx:
                llm.chat([{"role": "user", "content": "ping"}])
        self.assertEqual(ctx.exception.status_code, 404)
        self.assertIn("model gone", ctx.exception.message)

    def test_chat_falls_back_to_reasoning_when_content_empty(self) -> None:
        mock_response = MagicMock()
        mock_response.is_error = False
        mock_response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": None,
                        "reasoning": "pensando... respuesta final oculta",
                    }
                }
            ]
        }
        with patch("src.llm.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response
            llm = OpenRouterClient(api_key="test-key")
            result = llm.chat([{"role": "user", "content": "hola"}])
        self.assertIn("pensando", result["content"])


if __name__ == "__main__":
    unittest.main()
