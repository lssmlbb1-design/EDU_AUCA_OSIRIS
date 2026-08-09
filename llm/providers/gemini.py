import asyncio, json
from urllib.request import Request, urlopen
from llm.base import LLMProvider, LLMError
class GeminiLLM(LLMProvider):
    def __init__(self, api_key: str, model: str, **kwargs):
        super().__init__(model=model, **kwargs); self.api_key=api_key
    async def _complete(self, prompt: str, system: str | None = None) -> str:
        def request():
            url=f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
            payload={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"responseMimeType":"application/json"}}
            if system: payload["systemInstruction"]={"parts":[{"text":system}]}
            req=Request(url,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
            try:
                with urlopen(req,timeout=self.timeout) as r: data=json.load(r)
                return data["candidates"][0]["content"]["parts"][0]["text"]
            except Exception as exc: raise LLMError(str(exc)) from exc
        return await asyncio.to_thread(request)
