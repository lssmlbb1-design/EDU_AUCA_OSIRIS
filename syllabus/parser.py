from pathlib import Path
from llm.base import LLMProvider
from models import Syllabus
SYSTEM="""Return only JSON matching: {course:string,teacher:string,summary:string,grading:[{name,weight,date,notes,kind}],schedule:[{name,date,kind,notes}]}. Dates must be YYYY-MM-DD or null. Never invent unknown facts."""
class SyllabusParser:
    def __init__(self,llm:LLMProvider,max_chars:int=40000): self.llm,self.max_chars=llm,max_chars
    async def parse(self,document):
        fallback=document.source_path.stem.split(" - ",1)
        data=await self.llm.generate_json(f"Filename: {document.source_path.name}\nSyllabus:\n{document.raw_text[:self.max_chars]}",dict,SYSTEM)
        data.setdefault("course",fallback[0]); data.setdefault("teacher",fallback[1] if len(fallback)>1 else "")
        data["source_path"]=document.source_path; data.setdefault("raw_excerpt",document.raw_text[:12000])
        return Syllabus.model_validate(data)
