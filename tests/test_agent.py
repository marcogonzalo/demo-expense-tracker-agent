"""Tests for the base Agent conversational loop and execution guardrails."""

from __future__ import annotations

import json
import unittest
from unittest.mock import MagicMock

from src.agent import Agent, MaxIterationsExceeded, MaxToolCallsExceeded


class TestAgentLoop(unittest.TestCase):
    def test_run_appends_messages_and_returns_final_content(self) -> None:
        llm = MagicMock()
        llm.chat.return_value = {
            "role": "assistant",
            "content": "listo",
            "tool_calls": None,
        }
        agent = Agent(llm=llm, system_prompt="eres un agente")

        answer = agent.run("hola")

        self.assertEqual(answer, "listo")
        self.assertEqual(agent.messages[0]["role"], "system")
        self.assertEqual(agent.messages[1]["content"], "hola")
        self.assertEqual(agent.messages[-1]["content"], "listo")

    def test_run_executes_tool_calls_then_finishes(self) -> None:
        llm = MagicMock()
        llm.chat.side_effect = [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "echo",
                            "arguments": json.dumps({"text": "abc"}),
                        },
                    }
                ],
            },
            {
                "role": "assistant",
                "content": "abc",
                "tool_calls": None,
            },
        ]

        def echo(text: str) -> str:
            return text

        agent = Agent(
            llm=llm,
            tools={"echo": echo},
            tool_specs=[
                {
                    "type": "function",
                    "function": {
                        "name": "echo",
                        "description": "Echo text",
                        "parameters": {
                            "type": "object",
                            "properties": {"text": {"type": "string"}},
                            "required": ["text"],
                        },
                    },
                }
            ],
        )

        answer = agent.run("haz echo")
        self.assertEqual(answer, "abc")
        tool_messages = [m for m in agent.messages if m.get("role") == "tool"]
        self.assertEqual(len(tool_messages), 1)
        self.assertEqual(tool_messages[0]["content"], "abc")

    def test_max_iterations_stops_loop(self) -> None:
        llm = MagicMock()
        llm.chat.return_value = {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_loop",
                    "type": "function",
                    "function": {"name": "noop", "arguments": "{}"},
                }
            ],
        }
        agent = Agent(
            llm=llm,
            tools={"noop": lambda: "ok"},
            tool_specs=[
                {
                    "type": "function",
                    "function": {
                        "name": "noop",
                        "description": "Noop",
                        "parameters": {"type": "object", "properties": {}},
                    },
                }
            ],
            max_iterations=2,
            max_tool_calls=50,
        )
        with self.assertRaises(MaxIterationsExceeded):
            agent.run("loop")

    def test_max_tool_calls_stops_loop(self) -> None:
        llm = MagicMock()
        llm.chat.return_value = {
            "role": "assistant",
            "content": None,
            "tool_calls": [
                {
                    "id": "call_a",
                    "type": "function",
                    "function": {"name": "noop", "arguments": "{}"},
                },
                {
                    "id": "call_b",
                    "type": "function",
                    "function": {"name": "noop", "arguments": "{}"},
                },
            ],
        }
        agent = Agent(
            llm=llm,
            tools={"noop": lambda: "ok"},
            tool_specs=[
                {
                    "type": "function",
                    "function": {
                        "name": "noop",
                        "description": "Noop",
                        "parameters": {"type": "object", "properties": {}},
                    },
                }
            ],
            max_iterations=10,
            max_tool_calls=1,
        )
        with self.assertRaises(MaxToolCallsExceeded):
            agent.run("too many tools")


if __name__ == "__main__":
    unittest.main()
