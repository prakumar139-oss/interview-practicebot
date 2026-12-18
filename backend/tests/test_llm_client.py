"""Tests for the centralised LLMClient with a mocked HTTP transport."""

import json

import httpx
import pytest

from app.config import Settings
from app.llm import LLMClient, LLMError, LLMNotConfiguredError, LLMResponseError


def _settings(**overrides) -> Settings:
    base = dict(
        llm_api_key="test-key",
        llm_base_url="https://mock.provider/v1",
        llm_model="qwen-test",
        llm_timeout_seconds=5,
        llm_max_tokens=512,
        _env_file=None,
    )
    base.update(overrides)
    return Settings(**base)


def _mock_transport(responses: list[httpx.Response]):
    """Return a transport that yields the given responses in order."""
    calls = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        index = min(calls["count"], len(responses) - 1)
        calls["count"] += 1
        return responses[index]

    return httpx.MockTransport(handler), calls


def _chat_response(content: str) -> httpx.Response:
    return httpx.Response(
        200,
        json={
            "choices": [{"message": {"role": "assistant", "content": content}}],
            "usage": {"total_tokens": 100},
        },
    )


def test_missing_api_key_raises_not_configured():
    client = LLMClient(_settings(llm_api_key=""))
    with pytest.raises(LLMNotConfiguredError):
        client.complete("system", "user")


def test_successful_completion_returns_content():
    transport, calls = _mock_transport([_chat_response('{"ok": true}')])
    client = LLMClient(_settings(), transport=transport)
    result = client.complete("You are a test.", "answer text")
    assert json.loads(result) == {"ok": True}
    assert calls["count"] == 1


def test_request_includes_model_and_messages():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["body"] = json.loads(request.content)
        captured["auth"] = request.headers.get("Authorization")
        return _chat_response("{}")

    client = LLMClient(_settings(), transport=httpx.MockTransport(handler))
    client.complete("sys", "usr")
    assert captured["auth"] == "Bearer test-key"
    assert captured["body"]["model"] == "qwen-test"
    assert captured["body"]["messages"] == [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "usr"},
    ]
    assert captured["body"]["max_tokens"] == 512


def test_provider_error_raises_llm_error():
    transport, _ = _mock_transport([httpx.Response(500, json={"error": "boom"})])
    client = LLMClient(_settings(), transport=transport)
    with pytest.raises(LLMError):
        client.complete("sys", "usr")


def test_rate_limit_raises_llm_error():
    transport, _ = _mock_transport([httpx.Response(429, json={"error": "slow down"})])
    client = LLMClient(_settings(), transport=transport)
    with pytest.raises(LLMError) as exc_info:
        client.complete("sys", "usr")
    assert "rate" in str(exc_info.value).lower() or "429" in str(exc_info.value)


def test_timeout_raises_llm_error():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("too slow")

    client = LLMClient(_settings(), transport=httpx.MockTransport(handler))
    with pytest.raises(LLMError):
        client.complete("sys", "usr")


def test_malformed_payload_retried_once_then_succeeds():
    transport, calls = _mock_transport(
        [_chat_response("not json at all"), _chat_response('{"retried": true}')]
    )
    client = LLMClient(_settings(), transport=transport)
    result = client.complete_json("sys", "usr")
    assert result == {"retried": True}
    assert calls["count"] == 2  # one retry


def test_malformed_payload_retried_once_then_raises():
    transport, calls = _mock_transport([_chat_response("still not json")])
    client = LLMClient(_settings(), transport=transport)
    with pytest.raises(LLMResponseError):
        client.complete_json("sys", "usr")
    assert calls["count"] == 2  # exactly one retry, no more


def test_json_with_markdown_fences_is_parsed():
    transport, _ = _mock_transport([_chat_response('```json\n{"a": 1}\n```')])
    client = LLMClient(_settings(), transport=transport)
    assert client.complete_json("sys", "usr") == {"a": 1}


def test_api_key_never_appears_in_error_messages():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": "unauthorized"})

    client = LLMClient(_settings(), transport=httpx.MockTransport(handler))
    with pytest.raises(LLMError) as exc_info:
        client.complete("sys", "usr")
    assert "test-key" not in str(exc_info.value)