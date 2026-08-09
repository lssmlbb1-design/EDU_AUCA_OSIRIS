from pathlib import Path
from parser.base import DocumentParser
from pipeline.stage import PipelineStage
class ExtractStage(PipelineStage):
    name="extract"
    def __init__(self,parsers:list[DocumentParser],max_bytes:int): self.parsers,self.max_bytes=parsers,max_bytes
    async def execute(self,context):
        path=context.task.source_path.expanduser().resolve()
        if not path.is_file(): raise FileNotFoundError(path)
        if path.stat().st_size>self.max_bytes: raise ValueError("source exceeds configured size limit")
        parser=next((p for p in self.parsers if p.supports(path)),None)
        if not parser: raise ValueError(f"unsupported source type: {path.suffix}")
        context.document=await parser.parse(path); return context
