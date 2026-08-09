import asyncio
import shutil
from pathlib import Path
from models import NoteIndexEntry
from pipeline.stage import PipelineStage
class WriteOutputsStage(PipelineStage):
    name="write_outputs"
    def __init__(self,note_writer,deck_builder,index,vault=None): self.note_writer,self.deck_builder,self.index,self.vault=note_writer,deck_builder,index,vault
    async def execute(self,context):
        subject=context.task.requested_subject or context.note.subject if context.note else None
        context.note_path=await self.note_writer.write(context.note,context.document,subject=subject)
        context.deck_path=await self.deck_builder.build(context.note.title,context.cards,str(context.document.source_path))
        await self.index.upsert(NoteIndexEntry(slug=context.note.slug,title=context.note.title,subject=context.note.tags[0] if context.note.tags else subject or "General",tags=context.note.tags,source=str(context.document.source_path),source_pages=context.note.source_pages,version=context.note.version,related=[__import__("pipeline.stages.note",fromlist=["slugify"]).slugify(x) for x in context.note.related_topics]))
        if self.vault: await self._copy_original(context)
        return context
    async def _copy_original(self,context):
        src=Path(context.document.source_path)
        if not src.exists(): return
        dst=self.vault.merged_path(src.name)
        if dst.exists(): return
        await asyncio.to_thread(shutil.copy2,str(src),str(dst))
