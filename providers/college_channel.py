from typing import Protocol
class CollegeChannelProvider(Protocol):
    async def updates(self)->list[str]: ...
class NoopCollegeChannelProvider:
    async def updates(self):return []
