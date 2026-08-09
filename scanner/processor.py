import asyncio
from pathlib import Path
from scanner.classifier import SubjectClassifier
class LectureProcessor:
    def __init__(self,services,settings): self.services=services; self.settings=settings
    async def scan_and_process(self):
        upload_dir=self.settings.upload_dir
        if not upload_dir.exists(): return {"processed":0,"errors":[]}
        files=[f for f in sorted(upload_dir.iterdir()) if f.is_file() and f.suffix.lower() in {".pdf",".docx",".md",".txt"}]
        if not files: return {"processed":0,"errors":[]}
        results={"processed":0,"errors":[]}
        for f in files:
            try:
                subject=await self._classify(f)
                await self._process_file(f,subject)
                results["processed"]+=1
            except Exception as e:
                results["errors"].append({"file":f.name,"error":str(e)})
        return results
    async def process_single(self,file_path:Path,subject:str=None):
        if not subject:
            subject=await self._classify(file_path)
        await self._process_file(file_path,subject)
        return subject
    async def _classify(self,file_path:Path)->str:
        text=""
        try:
            for parser in [self.services.pipeline().stages[0].parsers[0]]:
                if parser.supports(file_path):
                    doc=await parser.parse(file_path)
                    text=doc.raw_text[:3000]
                    break
        except Exception:
            pass
        return await SubjectClassifier(self.services.llm).classify(file_path.name,text)
    async def _process_file(self,file_path:Path,subject:str):
        from uuid import uuid4
        from models import PipelineState,Task
        from pipeline.context import PipelineContext
        task=Task(source_path=file_path,requested_subject=subject)
        state=PipelineState(task_id=task.id)
        ctx=PipelineContext(task=task,state=state,llm=self.services.llm,nbllm=self.services.nbllm)
        await self.services.pipeline().run(ctx)
