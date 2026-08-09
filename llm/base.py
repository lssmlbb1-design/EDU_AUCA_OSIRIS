from __future__ import annotations
import asyncio, json, logging, re
from abc import ABC, abstractmethod
from typing import TypeVar
from pydantic import BaseModel, TypeAdapter, ValidationError

T = TypeVar("T")
log = logging.getLogger(__name__)

class LLMError(RuntimeError): pass
class LLMResponseError(LLMError): pass

class LLMProvider(ABC):
    def __init__(self, model: str, timeout: float = 60, retries: int = 2):
        self.model, self.timeout, self.retries = model, timeout, retries

    @abstractmethod
    async def _complete(self, prompt: str, system: str | None = None) -> str: ...

    @staticmethod
    def estimate_tokens(text: str) -> int:
        return max(1, len(text) // 4)

    async def complete(self, prompt: str, system: str | None = None) -> str:
        for attempt in range(self.retries + 1):
            try:
                log.info("llm_call provider=%s model=%s tokens~%d", type(self).__name__, self.model, self.estimate_tokens(prompt))
                result = await asyncio.wait_for(self._complete(prompt, system), timeout=self.timeout)
                if not result.strip(): raise LLMResponseError("empty LLM response")
                return result
            except (TimeoutError, OSError, LLMError) as exc:
                if attempt >= self.retries: raise
                await asyncio.sleep(min(2 ** attempt, 5))
        raise AssertionError("unreachable")

    async def generate_json(self, prompt: str, schema: type[T], system: str | None = None) -> T:
        raw = await self.complete(prompt, system)
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
        try:
            data = json.loads(cleaned)
            return TypeAdapter(schema).validate_python(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise LLMResponseError(f"invalid structured response: {exc}") from exc
