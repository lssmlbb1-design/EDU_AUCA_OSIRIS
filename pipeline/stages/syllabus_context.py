from pipeline.stage import PipelineStage
class SyllabusContextStage(PipelineStage):
    name="syllabus_context"
    def __init__(self,service): self.service=service
    async def execute(self,context): context.syllabus=await self.service.get_syllabus(context.task.requested_subject or context.document.title); return context
