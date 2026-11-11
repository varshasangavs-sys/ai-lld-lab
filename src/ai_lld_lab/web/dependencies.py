from ai_lld_lab.core.config import get_settings
from ai_lld_lab.llm.chat_interface import ChatInterface, ChatInterfaceFactory


def get_chat_client() -> ChatInterface:
    settings = get_settings()

    api_key = ""
    if settings.llm_provider == "anthropic":
        api_key = settings.anthropic_api_key or ""
    elif settings.llm_provider == "openai":
        api_key = settings.openai_api_key or ""

    return ChatInterfaceFactory.create_chat_interface(settings.llm_provider, api_key)
