from .openai_compatible import OpenAICompatibleProvider
class OpenRouterLLM(OpenAICompatibleProvider):
    def __init__(self, api_key: str, model: str, **kwargs):
        super().__init__(api_key=api_key, base_url="https://openrouter.ai/api/v1", model=model, **kwargs)
