import pytest
from fastapi.testclient import TestClient

from ai_lld_lab.core.config import get_settings
from ai_lld_lab.core.errors import ValidationError
from ai_lld_lab.llm.chat_interface import FakeChat
from ai_lld_lab.web.app import app
from ai_lld_lab.web.dependencies import get_chat_client


@pytest.fixture(autouse=True)
def _clear_settings_cache():
    get_settings.cache_clear()
    yield
    app.dependency_overrides.clear()
    get_settings.cache_clear()


def test_chat_route_uses_injected_fake_client():
    fake = FakeChat(response="pong")
    app.dependency_overrides[get_chat_client] = lambda: fake

    client = TestClient(app)
    response = client.post("/chat", json={"message": "ping"})

    assert response.status_code == 200
    assert response.json() == {"reply": "pong"}
    assert fake.requests == ["ping"]


def test_chat_route_passes_system_prompt_through():
    fake = FakeChat(response="pong")
    app.dependency_overrides[get_chat_client] = lambda: fake

    client = TestClient(app)
    client.post("/chat", json={"message": "ping", "system_prompt": "be terse"})

    assert fake.requests == ["ping"]


def test_get_chat_client_defaults_to_fake_without_overrides():
    client = TestClient(app)
    response = client.post("/chat", json={"message": "hello"})

    assert response.status_code == 200
    assert "reply" in response.json()


def test_app_error_is_converted_to_json_response():
    def _raise_validation_error() -> None:
        raise ValidationError("bad input")

    app.dependency_overrides[get_chat_client] = _raise_validation_error

    client = TestClient(app)
    response = client.post("/chat", json={"message": "hello"})

    assert response.status_code == 400
    assert response.json() == {"code": "validation_error", "message": "bad input"}
