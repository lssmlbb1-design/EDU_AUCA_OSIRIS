from pathlib import Path
from parser.docx import DocxParser
from parser.markdown import MarkdownParser
from parser.pdf import PDFParser
from parser.text import TextParser
class SyllabusLoader:
    def __init__(self,root:Path,max_bytes:int=50_000_000): self.root,self.max_bytes=root,max_bytes; self.parsers=[PDFParser(),DocxParser(),MarkdownParser(),TextParser()]
    def files(self):
        self.root.mkdir(parents=True,exist_ok=True)
        return sorted(p for p in self.root.iterdir() if p.is_file() and p.suffix.lower() in {".pdf",".docx",".md",".txt"})
    async def load(self,path:Path):
        if path.stat().st_size>self.max_bytes: raise ValueError(f"syllabus too large: {path.name}")
        parser=next((x for x in self.parsers if x.supports(path)),None)
        if not parser: raise ValueError(f"unsupported syllabus: {path.suffix}")
        return await parser.parse(path)
