"""
Shared test setup.

Tests run fully offline: no LLM API keys, no PostgreSQL and no internet needed.
LLMs are replaced with a scripted fake and the database with a stub.
"""

import os
import sys

import pytest
from langchain_core.messages import AIMessage

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Dummy values so modules that build LLM clients at import time can load
os.environ.setdefault("GROQ_API_KEY", "test-key")
for key, value in {
    "host": "localhost", "port": "5432", "user": "test",
    "password": "test", "database": "test",
}.items():
    os.environ.setdefault(key, value)


class FakeLLM:
    """Minimal stand-in for a LangChain chat model."""

    def __init__(self, text="", structured=None, tool_message=None):
        self.text = text
        self.structured = structured
        self.tool_message = tool_message
        self.prompts = []

    def invoke(self, prompt):
        self.prompts.append(prompt)
        if self.structured is not None:
            return self.structured
        if self.tool_message is not None:
            return self.tool_message
        return AIMessage(content=self.text)

    def with_structured_output(self, schema, **kwargs):
        return self

    def bind_tools(self, tools):
        return self


@pytest.fixture
def fake_llm():
    return FakeLLM
