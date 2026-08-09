from datetime import date
from difflib import SequenceMatcher
from models import NoteIndex,NoteIndexEntry
from .json_store import AtomicJSONStore
class NoteIndexRepository:
    def __init__(self,path): self.store=AtomicJSONStore(path,{"notes":[]})
    async def load(self): return NoteIndex.model_validate(await self.store.read())
    async def upsert(self,entry:NoteIndexEntry):
        idx=await self.load(); idx.notes=[x for x in idx.notes if x.slug!=entry.slug]+[entry]; await self.store.write(idx.model_dump(mode="json"))
    async def search(self,query):
        q=query.casefold(); idx=await self.load()
        return sorted((x for x in idx.notes if q in (x.title+' '+x.subject+' '+' '.join(x.tags)).casefold()),key=lambda x:SequenceMatcher(None,q,x.title.casefold()).ratio(),reverse=True)
    async def duplicate(self,title,tags,threshold=.7):
        wanted={x.casefold() for x in tags}; idx=await self.load(); best=None
        for x in idx.notes:
            union=wanted|{t.casefold() for t in x.tags}; overlap=len(wanted&{t.casefold() for t in x.tags})/max(1,len(union)); title_score=SequenceMatcher(None,title.casefold(),x.title.casefold()).ratio(); score=max(overlap,title_score)
            if score>=threshold and (not best or score>best[0]): best=(score,x)
        return best
