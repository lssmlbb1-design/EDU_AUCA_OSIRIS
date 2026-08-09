from datetime import date
from .cache import SyllabusCache
class SyllabusService:
    def __init__(self,loader,parser,cache:SyllabusCache): self.loader,self.parser,self.cache=loader,parser,cache; self._items={}
    async def refresh(self):
        cached=await self.cache.load_all(); current={}
        for path in self.loader.files():
            key=str(path.resolve()); sig=self.cache.signature(path)
            if key in cached and cached[key]["signature"]==sig: current[key]=cached[key]
            else: current[key]={"signature":sig,"syllabus":await self.parser.parse(await self.loader.load(path))}
        await self.cache.save_all(current); self._items={k:v["syllabus"] for k,v in current.items()}; return list(self._items.values())
    async def all(self):
        if not self._items: await self.refresh()
        return list(self._items.values())
    async def get_syllabus(self,course):
        q=course.casefold(); return next((s for s in await self.all() if q in s.course.casefold() or s.course.casefold() in q),None)
    async def get_next_deadline(self,course,now=None):
        now=now or date.today(); s=await self.get_syllabus(course)
        return min((x for x in (s.grading if s else []) if x.date and x.date>=now),key=lambda x:x.date,default=None)
    async def get_schedule(self,day): return [(s,x) for s in await self.all() for x in s.schedule if x.date==day]
