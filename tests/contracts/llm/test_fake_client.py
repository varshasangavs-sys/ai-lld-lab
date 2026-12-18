import pytest

from tests.contracts.test_llm_client import LLMClientContract
from ai_lld_lab.llm.chat_interface import FakeChat

class TestFakeChatClient(LLMClientContract):
    @pytest.fixture
    def llm_client(self):
        return FakeChat(response="fake response")
    