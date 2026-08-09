import asyncio,hashlib,json,os
from pathlib import Path
from models import Syllabus
class SyllabusCache:
    def __init__(self,path:Path): self.path=path
    @staticmethod
    def signature(path:Path):
        stat=path.stat(); return hashlib.sha256(f"{path.resolve()}:{stat.st_mtime_ns}:{stat.st_size}".encode()).hexdigest()
    async def load_all(self):
        if not self.path.exists(): return {}
        data=json.loads(await asyncio.to_thread(self.path.read_text,encoding="utf-8"))
        return {k:{"signature":v["signature"],"syllabus":Syllabus.model_validate(v["syllabus"])} for k,v in data.items()}
    async def save_all(self,items):
        self.path.parent.mkdir(parents=True,exist_ok=True); tmp=self.path.with_suffix(".tmp")
        data={k:{"signature":v["signature"],"syllabus":v["syllabus"].model_dump(mode="json")} for k,v in items.items()}
        await asyncio.to_thread(tmp.write_text,json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8"); await asyncio.to_thread(os.replace,tmp,self.path)
