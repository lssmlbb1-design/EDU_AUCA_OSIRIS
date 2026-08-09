import asyncio, re
from pathlib import Path
from models.document import Document
from .base import DocumentParser
class MarkdownParser(DocumentParser):
    def supports(self,path:Path)->bool: return path.suffix.lower() in {".md",".markdown"}
    async def parse(self,path:Path)->Document:
        text=await asyncio.to_thread(path.read_text,encoding="utf-8",errors="replace")
        heading=next((re.sub(r"^#+\s*","",x).strip() for x in text.splitlines() if x.startswith("#")),path.stem)
        return Document(title=heading,source_path=path,source_type="markdown",raw_text=text)
