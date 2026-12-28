"""Tests that need no API key. Run: pytest"""
import asyncio
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient
from mcp import Client
from openai import APIConnectionError, RateLimitError

import agent
import api
import rag
from evaluate import found, load

client = TestClient(api.app)


def test_every_quote_is_in_the_documents():
    chunks = rag.make_chunks()
    for q in load("dev") + load("final"):
        assert found(q, chunks), q["id"]


def test_search_finds_most_one_document_passages():
    questions = [q for q in load("dev") if q["type"] == "simple"][:20]
    assert sum(found(q, rag.search(q["question"])) for q in questions) >= 18


def test_api_returns_the_answer_and_its_sources(monkeypatch):
    monkeypatch.setattr(rag, "ask", lambda system, user, model: "Five days 【1†L8】.")
    reply = client.post("/ask", json={"question": "How long can an ATM refund take?"}).json()
    assert reply["answer"] == "Five days [1]."
    assert reply["sources"][0]["doc"] == "13807"


def test_search_works_when_the_small_model_reaches_its_limit(monkeypatch):
    def limit(*args):
        request = httpx.Request("POST", "http://ai")
        raise RateLimitError("limit", response=httpx.Response(429, request=request), body=None)
    monkeypatch.setattr(rag, "ask", limit)
    assert len(rag.search_parts("How long can an ATM refund take?")) == 5


def test_api_refuses_long_questions_and_reports_the_ai_limit(monkeypatch):
    assert client.post("/ask", json={"question": "x" * 501}).status_code == 422

    def fail(question, find):
        raise APIConnectionError(request=httpx.Request("POST", "http://ai"))
    monkeypatch.setattr(api, "answer", fail)
    assert client.post("/ask", json={"question": "What is UPI Lite?"}).status_code == 503


def test_mcp_tool_returns_passages():
    async def call():
        async with Client(api.mcp) as mcp:
            return await mcp.call_tool("search_rbi_rules", {"query": "UPI Lite limit"})
    assert "₹5,000" in str(asyncio.run(call()))


def test_agent_stops_after_four_searches(monkeypatch):
    call = SimpleNamespace(id="1", function=SimpleNamespace(arguments='{"query": "UPI Lite limit"}'))
    message = SimpleNamespace(tool_calls=[call], model_dump=lambda include: {})
    calls = []
    monkeypatch.setattr(agent, "chat", lambda *args, **options: calls.append(1) or message)
    assert len(agent.agent_search("What is the UPI Lite limit?")) == 3
    assert len(calls) == 4
