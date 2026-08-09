from .json_store import AtomicJSONStore
class QuizHistory:
    def __init__(self,path): self.store=AtomicJSONStore(path,[])
    async def add(self,result):
        rows=await self.store.read(); rows.append(result.model_dump(mode="json")); await self.store.write(rows)
    async def weak_areas(self,topic):
        rows=await self.store.read(); return sorted({x for r in rows if r["topic"].casefold()==topic.casefold() for x in r.get("weak_areas",[])})
