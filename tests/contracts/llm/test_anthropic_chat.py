# tests/contracts/llm/test_anthropic_chat.py
import pytest

from tests.contracts.test_llm_client import LLMClientContract
from ai_lld_lab.llm.chat_interface import AnthropicChat


@pytest.mark.skip(reason="requires live Anthropic API key and network access")
class TestAnthropicChatContract(LLMClientContract):
    @pytest.fixture
    def llm_client(self):
        return AnthropicChat(api_key="test-key")
