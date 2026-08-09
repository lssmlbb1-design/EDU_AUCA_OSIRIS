from abc import ABC, abstractmethod
from .context import PipelineContext
class PipelineStage(ABC):
    name: str
    @abstractmethod
    async def execute(self, context: PipelineContext) -> PipelineContext: ...
