import asyncio
from pathlib import Path
from pypdf import PdfReader
from models import Document,DocumentPage,SourceMetadata
from .base import DocumentParser
class PDFParser(DocumentParser):
    def __init__(self,ocr_threshold:int=50): self.ocr_threshold=ocr_threshold
    def supports(self,path:Path)->bool: return path.suffix.lower()==".pdf"
    async def parse(self,path:Path)->Document:
        def read():
            reader=PdfReader(str(path)); pages=[DocumentPage(number=i,text=p.extract_text() or "") for i,p in enumerate(reader.pages,1)]
            marked="\n\n".join(f"[PAGE {p.number}]\n{p.text}" for p in pages)
            return pages,marked
        pages,text=await asyncio.to_thread(read)
        return Document(title=path.stem,source_path=path,source_type="pdf",pages=pages,raw_text=text,metadata=SourceMetadata(page_count=len(pages),extra={"ocr_required":sum(len(p.text.strip()) for p in pages)<self.ocr_threshold}))
