from abc import ABC, abstractmethod
from pathlib import Path
from models.document import Document
class DocumentParser(ABC):
    @abstractmethod
    def supports(self, path: Path) -> bool: ...
    @abstractmethod
    async def parse(self, path: Path) -> Document: ...
