from .openai_compatible import OpenAICompatibleProvider
class KimiLLM(OpenAICompatibleProvider):
    def __init__(self, api_key: str, model: str, **kwargs):
        super().__init__(api_key=api_key, base_url="https://api.moonshot.ai/v1", model=model, **kwargs)
