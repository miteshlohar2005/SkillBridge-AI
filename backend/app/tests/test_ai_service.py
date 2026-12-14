import httpx
import pytest
from groq import GroqError, RateLimitError

from app.services import ai_service


def test_generate_career_advice_requires_api_key(monkeypatch):
    monkeypatch.setattr(ai_service, "GROQ_API_KEY", None, raising=False)
    with pytest.raises(ai_service.AIConfigurationError):
        ai_service.generate_career_advice(["python", "fastapi"], ["python", "sql"])


def test_generate_career_advice_uses_groq_when_key_is_set(monkeypatch):
    class DummyMessage:
        def __init__(self, content: str):
            self.content = content

    class DummyChoice:
        def __init__(self, content: str):
            self.message = DummyMessage(content)

    class DummyResponse:
        def __init__(self, content: str):
            self.choices = [DummyChoice(content)]

    class DummyChat:
        def __init__(self):
            self.completions = self

        def create(self, **kwargs):
            return DummyResponse("Real Groq advice")

    class DummyGroq:
        def __init__(self, api_key):
            self.api_key = api_key
            self.chat = DummyChat()

    monkeypatch.setattr(ai_service, "GROQ_API_KEY", "test-key", raising=False)
    monkeypatch.setattr(ai_service, "Groq", DummyGroq, raising=False)

    advice = ai_service.generate_career_advice(["python"], ["python", "sql"])

    assert advice == "Real Groq advice"


def test_generate_career_advice_maps_rate_limit_and_groq_errors(monkeypatch):
    request = httpx.Request("POST", "https://api.groq.com")

    class RateLimitedGroq:
        def __init__(self, api_key):
            self.chat = type(
                "Chat",
                (),
                {
                    "completions": type(
                        "Comp",
                        (),
                        {
                            "create": staticmethod(
                                lambda **_: (_ for _ in ()).throw(
                                    RateLimitError(
                                        "limit",
                                        response=httpx.Response(429, request=request),
                                        body=None,
                                    )
                                )
                            )
                        },
                    )()
                },
            )()

    monkeypatch.setattr(ai_service, "GROQ_API_KEY", "test-key", raising=False)
    monkeypatch.setattr(ai_service, "Groq", RateLimitedGroq, raising=False)
    with pytest.raises(ai_service.AIRateLimitError):
        ai_service.generate_career_advice(["python"], ["sql"])

    class FailingGroq:
        def __init__(self, api_key):
            self.chat = type(
                "Chat",
                (),
                {
                    "completions": type(
                        "Comp",
                        (),
                        {
                            "create": staticmethod(
                                lambda **_: (_ for _ in ()).throw(GroqError("upstream failure"))
                            )
                        },
                    )()
                },
            )()

    monkeypatch.setattr(ai_service, "Groq", FailingGroq, raising=False)
    with pytest.raises(ai_service.AIServiceError):
        ai_service.generate_career_advice(["python"], ["sql"])
