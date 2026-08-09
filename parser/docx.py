import asyncio
from pathlib import Path
from models import Document
from .base import DocumentParser
class DocxParser(DocumentParser):
    def supports(self,path:Path)->bool: return path.suffix.lower()==".docx"
    async def parse(self,path:Path)->Document:
        def read():
            import docx
            d=docx.Document(str(path)); return "\n".join(p.text for p in d.paragraphs)
        return Document(title=path.stem,source_path=path,source_type="docx",raw_text=await asyncio.to_thread(read))
