import pytest

from ai_lld_lab.llm.chat_interface import OpenAIChat

from tests.contracts.test_llm_client import LLMClientContract


@pytest.mark.skip(reason="requires live OpenAI API key and network access")
class TestOpenAIChatContract(LLMClientContract):
    @pytest.fixture
    def llm_client(self):
        return OpenAIChat(api_key="test-key")
