from pipeline.stage import PipelineStage
from pipeline.stages.note import slugify
class GraphStage(PipelineStage):
    name="link_notes"
    def __init__(self,repo): self.repo=repo
    async def execute(self,context):
        related=[slugify(x) for x in context.note.related_topics]; await self.repo.update(context.note.slug,related)
        links="\n".join(f"- [[{x}]]" for x in context.note.related_topics)
        if links and "## Related" not in context.note.markdown: context.note.markdown+=f"\n\n## Related\n{links}"
        return context
