"""Tests for the lightweight OpenRouter chat client."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from src.llm import OpenRouterClient


class TestOpenRouterClient(unittest.TestCase):
    def test_chat_posts_openai_compatible_payload(self) -> None:
        mock_response = MagicMock()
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


if __name__ == "__main__":
    unittest.main()
