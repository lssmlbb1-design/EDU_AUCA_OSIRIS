from pipeline.stage import PipelineStage
class DedupStage(PipelineStage):
    name="dedup_check"
    def __init__(self,index,threshold=.7): self.index,self.threshold=index,threshold
    async def execute(self,context):
        match=await self.index.duplicate(context.note.title,context.note.tags,self.threshold)
        if match: context.duplicate_score,entry=match; context.duplicate_slug=entry.slug; context.note.slug=entry.slug; context.note.version=entry.version+1
        return context
