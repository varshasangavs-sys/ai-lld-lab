import pytest


class LLMClientContract:
    "Every LLM adapter must pass this test"
    @pytest.fixture 

    def llm_client(self):
         raise NotImplementedError("Subclass must provide a client fixture")
    def test_invoke_returns_string(self,llm_client):
        response = llm_client.invoke("Hello, world!")
        assert isinstance(response, str)
    def test_invoke_with_system_prompt_returns_string(self,llm_client):
        response = llm_client.invoke("Hello, world!", system_prompt="Be concise.")
        assert isinstance(response, str)
    def test_invoke_handles_empty_request(self,llm_client):
        response = llm_client.invoke("")
        assert isinstance(response, str)
    def test_invoke_handles_long_request(self,llm_client):
        long_request = "Hello, world! " * 1000
        response = llm_client.invoke(long_request)
        assert isinstance(response, str)
    def test_invoke_handles_special_characters(self,llm_client):
        special_request = "Hello, world! @#$%^&*()_+"
        response = llm_client.invoke(special_request)
        assert isinstance(response, str)
    def test_never_raises_on_valid_input(self,llm_client):
        result=llm_client.invoke("any prompt")
        assert isinstance(result, str)
        

