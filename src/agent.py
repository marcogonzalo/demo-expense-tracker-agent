"""Base Agent with conversational memory, tool loop, and execution guardrails."""

from __future__ import annotations

import json
from typing import Any, Callable

from src.llm import OpenRouterClient


class MaxIterationsExceeded(RuntimeError):
    """Raised when the agent loop exceeds max_iterations."""


class MaxToolCallsExceeded(RuntimeError):
    """Raised when tool calls in one run exceed max_tool_calls."""


class Agent:
    """Minimal agent loop: LLM -> optional tools -> repeat until final answer."""

    def __init__(
        self,
        llm: OpenRouterClient | Any,
        tools: dict[str, Callable[..., Any]] | None = None,
        tool_specs: list[dict[str, Any]] | None = None,
        system_prompt: str | None = None,
        max_iterations: int = 8,
        max_tool_calls: int = 20,
        max_tokens: int | None = None,
    ) -> None:
        self.llm = llm
        self.tools = tools or {}
        self.tool_specs = tool_specs or []
        self.max_iterations = max_iterations
        self.max_tool_calls = max_tool_calls
        self.max_tokens = max_tokens
        self.messages: list[dict[str, Any]] = []
        if system_prompt:
            self.messages.append({"role": "system", "content": system_prompt})

    def run(self, user_message: str) -> str:
        """Append a user turn and drive the tool-calling loop to a final answer."""
        self.messages.append({"role": "user", "content": user_message})
        tool_calls_used = 0

        for iteration in range(1, self.max_iterations + 1):
            print("agent_iteration", iteration)
            tools_arg = self.tool_specs if self.tool_specs else None
            assistant = self.llm.chat(
                self.messages,
                tools=tools_arg,
                max_tokens=self.max_tokens,
            )
            self.messages.append(self._assistant_message(assistant))

            tool_calls = assistant.get("tool_calls") or []
            if not tool_calls:
                return assistant.get("content") or ""

            if tool_calls_used + len(tool_calls) > self.max_tool_calls:
                raise MaxToolCallsExceeded(
                    f"Tool call limit exceeded: max_tool_calls={self.max_tool_calls}"
                )

            for call in tool_calls:
                tool_calls_used += 1
                result = self._execute_tool(call)
                self.messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": call["id"],
                        "content": result,
                    }
                )

        raise MaxIterationsExceeded(
            f"Agent loop exceeded max_iterations={self.max_iterations}"
        )

    def _assistant_message(self, assistant: dict[str, Any]) -> dict[str, Any]:
        message: dict[str, Any] = {
            "role": "assistant",
            "content": assistant.get("content"),
        }
        if assistant.get("tool_calls"):
            message["tool_calls"] = assistant["tool_calls"]
        return message

    def _execute_tool(self, call: dict[str, Any]) -> str:
        name = call["function"]["name"]
        raw_args = call["function"].get("arguments") or "{}"
        print("tool_name", name)
        print("tool_arguments", raw_args)
        if name not in self.tools:
            return json.dumps({"error": f"Unknown tool: {name}"})
        try:
            arguments = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            result = self.tools[name](**arguments)
        except Exception as exc:  # noqa: BLE001 - surface tool errors to the model
            return json.dumps({"error": str(exc)})
        if isinstance(result, (dict, list)):
            return json.dumps(result, ensure_ascii=False)
        return str(result)
