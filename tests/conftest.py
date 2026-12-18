import logging
from typing import Generator

import pytest
from fastapi.testclient import TestClient

from ai_lld_lab.core.config import get_settings
from ai_lld_lab.core.logging import get_request_id, set_request_id
from ai_lld_lab.llm.chat_interface import FakeChat, ChatInterface
from ai_lld_lab.web.app import app
from ai_lld_lab.web.dependencies import get_chat_client


@pytest.fixture(autouse=True)
def _reset_state() -> Generator[None, None, None]:
    """Reset global state before and after each test."""
    get_settings.cache_clear()
    set_request_id("-")
    root = logging.getLogger()
    original_handlers = root.handlers[:]
    original_level = root.level
    yield
    app.dependency_overrides.clear()
    get_settings.cache_clear()
    set_request_id("-")
    root.handlers = original_handlers
    root.setLevel(original_level)


@pytest.fixture
def fake_chat() -> FakeChat:
    """A FakeChat instance that records all requests."""
    return FakeChat(response="fake response")


@pytest.fixture
def chat_client(fake_chat: FakeChat) -> ChatInterface:
    """A ChatInterface-backed client (defaults to FakeChat for safe tests)."""
    return fake_chat


@pytest.fixture
def client(fake_chat: FakeChat) -> TestClient:
    """FastAPI TestClient with the chat dependency overridden to FakeChat."""
    app.dependency_overrides[get_chat_client] = lambda: fake_chat
    return TestClient(app)


@pytest.fixture
def settings() -> object:
    """Typed application settings (cache cleared for test isolation)."""
    return get_settings()
