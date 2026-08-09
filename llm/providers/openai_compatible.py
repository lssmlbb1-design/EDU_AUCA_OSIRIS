import asyncio, json
from urllib.request import Request, urlopen
from llm.base import LLMProvider, LLMError

class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, *, api_key: str, base_url: str, model: str, **kwargs):
        super().__init__(model=model, **kwargs)
        self.api_key, self.base_url = api_key, base_url.rstrip("/")
    async def _complete(self, prompt: str, system: str | None = None) -> str:
        def request():
            messages=[]
            if system: messages.append({"role":"system","content":system})
            messages.append({"role":"user","content":prompt})
            body=json.dumps({"model":self.model,"messages":messages}).encode()
            req=Request(self.base_url+"/chat/completions", data=body, headers={"Authorization":f"Bearer {self.api_key}","Content-Type":"application/json"})
            try:
                with urlopen(req, timeout=self.timeout) as r: payload=json.load(r)
                return payload["choices"][0]["message"]["content"]
            except Exception as exc: raise LLMError(str(exc)) from exc
        return await asyncio.to_thread(request)
