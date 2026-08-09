from .json_store import AtomicJSONStore
class GraphRepository:
    def __init__(self,path): self.store=AtomicJSONStore(path,{})
    async def update(self,slug,related):
        graph=await self.store.read(); links=sorted(set(x for x in related if x and x!=slug)); graph[slug]=links
        for other in links: graph[other]=sorted(set(graph.get(other,[])+[slug]))
        await self.store.write(graph); return graph
    async def get(self): return await self.store.read()
