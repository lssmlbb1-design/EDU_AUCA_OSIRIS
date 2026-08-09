from config.settings import Settings
from .base import LLMProvider
from .providers.gemini import GeminiLLM
from .providers.kimi import KimiLLM
from .providers.mock import MockLLM
from .providers.openrouter import OpenRouterLLM

def _create(provider,model,key,timeout,retries):
    common={"timeout":timeout,"retries":retries}; provider=provider.lower()
    if provider=="mock": return MockLLM(**common)
    secret=key.get_secret_value()
    if not secret: raise ValueError(f"API key is required for {provider}")
    classes={"gemini":GeminiLLM,"kimi":KimiLLM,"openrouter":OpenRouterLLM}
    if provider not in classes: raise ValueError(f"Unsupported LLM provider: {provider}")
    return classes[provider](secret,model,**common)
def create_llm(s:Settings)->LLMProvider: return _create(s.llm_provider,s.llm_model,s.llm_api_key,s.llm_timeout,s.llm_retries)
def create_nbllm(s:Settings)->LLMProvider: return _create(s.nbllm_provider,s.nbllm_model,s.nbllm_api_key,s.llm_timeout,s.llm_retries)
