import asyncio
from pathlib import Path
from models.document import Document
from .base import DocumentParser
class TextParser(DocumentParser):
    def supports(self,path:Path)->bool: return path.suffix.lower() in {".txt"}
    async def parse(self,path:Path)->Document:
        text=await asyncio.to_thread(path.read_text,encoding="utf-8",errors="replace")
        return Document(title=path.stem,source_path=path,source_type="text",raw_text=text)
