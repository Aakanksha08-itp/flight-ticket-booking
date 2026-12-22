import httpx
import pytest

from app.main import LLMError, OpenRouterClient


class FakeResponse:
    def __init__(self, status_code: int, body: dict | None = None):
        self.status_code = status_code
        self._body = body or {}

    def json(self):
        return self._body


def test_missing_key_raises_before_any_network_call(monkeypatch):
    def fail(*args, **kwargs):
        raise AssertionError("no network call should be made without a key")

    monkeypatch.setattr(httpx, "post", fail)

    with pytest.raises(LLMError, match="OPENROUTER_API_KEY is missing"):
        OpenRouterClient(api_key="", model="m").complete_json("sys", "Delhi")


def test_rate_limit_status_gives_busy_message(monkeypatch):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResponse(429))

    with pytest.raises(LLMError, match="busy"):
        OpenRouterClient(api_key="k", model="m").complete_json("sys", "Delhi")


def test_unreachable_provider_raises_llm_error(monkeypatch):
    def unreachable(*args, **kwargs):
        raise httpx.ConnectError("down")

    monkeypatch.setattr(httpx, "post", unreachable)

    with pytest.raises(LLMError, match="Could not reach OpenRouter"):
        OpenRouterClient(api_key="k", model="m").complete_json("sys", "Delhi")


def test_json_value_is_read_from_model_reply(monkeypatch):
    reply = {"choices": [{"message": {"content": 'Sure: {"value": "Delhi"}'}}]}
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FakeResponse(200, reply))

    assert (
        OpenRouterClient(api_key="k", model="m").complete_json("sys", "Delhi")
        == "Delhi"
    )


def test_unreadable_reply_is_retried_once(monkeypatch):
    replies = iter(
        [
            FakeResponse(200, {"choices": [{"message": {"content": "no json here"}}]}),
            FakeResponse(
                200, {"choices": [{"message": {"content": '{"value": "Mumbai"}'}}]}
            ),
        ]
    )
    calls = []

    def fake_post(*args, **kwargs):
        calls.append(1)
        return next(replies)

    monkeypatch.setattr(httpx, "post", fake_post)

    assert (
        OpenRouterClient(api_key="k", model="m").complete_json("sys", "Bombay")
        == "Mumbai"
    )
    assert len(calls) == 2


def test_system_prompt_is_loaded_from_file():
    from app.main import SYSTEM_PROMPT

    assert "JSON object" in SYSTEM_PROMPT
