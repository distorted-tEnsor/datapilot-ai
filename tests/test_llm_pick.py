"""Checks that only free LLM providers (Groq free tier, local Ollama) are used."""

import pytest
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama

from Models.schema import RouterSchema
from utils import llm_pick


@pytest.mark.parametrize("level, model", [
    ("low", "openai/gpt-oss-20b"),
    ("medium", "openai/gpt-oss-120b"),
    ("high", "openai/gpt-oss-120b"),
    ("agent", "openai/gpt-oss-120b"),
])
def test_groq_models_per_level(monkeypatch, level, model):
    monkeypatch.setattr(llm_pick, "LLM_PROVIDER", "groq")
    llm = llm_pick.pick_llm(level)
    assert isinstance(llm, ChatGroq)
    assert llm.model_name == model
    assert llm.temperature < 0.01  # ChatGroq stores 0 as 1e-8


def test_groq_supports_structured_output_and_tools(monkeypatch):
    monkeypatch.setattr(llm_pick, "LLM_PROVIDER", "groq")
    llm = llm_pick.pick_llm("agent")
    llm.with_structured_output(RouterSchema)
    llm.bind_tools([RouterSchema])


def test_ollama_runs_locally(monkeypatch):
    monkeypatch.setattr(llm_pick, "LLM_PROVIDER", "ollama")
    llm = llm_pick.pick_llm("medium")
    assert isinstance(llm, ChatOllama)
    assert llm.model == "llama3.1:8b"


def test_unknown_level_or_provider(monkeypatch):
    with pytest.raises(ValueError):
        llm_pick.pick_llm("claude")
    monkeypatch.setattr(llm_pick, "LLM_PROVIDER", "openai")
    with pytest.raises(ValueError):
        llm_pick.pick_llm("low")
