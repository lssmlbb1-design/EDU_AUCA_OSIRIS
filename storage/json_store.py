import asyncio,json,os
from pathlib import Path
class AtomicJSONStore:
    def __init__(self,path:Path,default): self.path,self.default=path,default; self._lock=asyncio.Lock()
    async def read(self):
        async with self._lock:
            if not self.path.exists(): return json.loads(json.dumps(self.default))
            return json.loads(await asyncio.to_thread(self.path.read_text,encoding="utf-8"))
    async def write(self,data):
        async with self._lock:
            self.path.parent.mkdir(parents=True,exist_ok=True); tmp=self.path.with_suffix(".tmp")
            await asyncio.to_thread(tmp.write_text,json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8"); await asyncio.to_thread(os.replace,tmp,self.path)
