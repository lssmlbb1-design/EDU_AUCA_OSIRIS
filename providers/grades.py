from typing import Protocol
from models import GradeEntry
class GradeProvider(Protocol):
    async def get_grades(self)->list[GradeEntry]: ...
class JSONGradeProvider:
    def __init__(self,store):self.store=store
    async def get_grades(self):return [GradeEntry.model_validate(x) for x in await self.store.read()]
