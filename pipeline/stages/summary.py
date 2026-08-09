from llm.schemas.prompts import SUMMARY_SYSTEM
from llm.schemas.responses import SummaryResponse
from pipeline.stage import PipelineStage
class SummaryStage(PipelineStage):
    name="summarize"
    def __init__(self,max_context_chars): self.max_context_chars=max_context_chars
    async def execute(self,context):
        topic_text="\n".join(f"## {x.topic}\n{x.summary}" for x in context.extracted_topics)
        syllabus=context.syllabus.model_dump_json() if context.syllabus else "none"
        prompt=f"Topic extracts:\n{topic_text}\nSyllabus context:\n{syllabus}\nSource:\n{context.document.normalized_text[:self.max_context_chars]}"
        r=await context.llm.generate_json(prompt,SummaryResponse,SUMMARY_SYSTEM); context.summary_title=r.title; context.summary=r.summary; context.topics=r.topics; return context
