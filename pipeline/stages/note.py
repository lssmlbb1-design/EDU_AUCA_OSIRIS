import re,unicodedata
from llm.schemas.prompts import NOTE_SYSTEM
from llm.schemas.responses import NoteResponse
from models import Note
from pipeline.stage import PipelineStage
def slugify(v):
    v=unicodedata.normalize("NFKD",v).encode("ascii","ignore").decode().lower(); return re.sub(r"[^a-z0-9]+","-",v).strip("-") or "note"
class NoteGenerationStage(PipelineStage):
    name="generate_note"
    async def execute(self,context):
        syllabus=context.syllabus.model_dump_json() if context.syllabus else "none"
        extracts="\n".join(f"{x.topic}: {x.summary}" for x in context.extracted_topics)
        r=await context.llm.generate_json(f"Summary:{context.summary}\nExtracts:{extracts}\nSyllabus:{syllabus}",NoteResponse,NOTE_SYSTEM)
        context.note=Note(title=r.title,slug=slugify(r.title),subject=context.task.requested_subject or "General",summary=context.summary,markdown=r.markdown,tags=r.tags,related_topics=r.related_topics,source_id=context.document.id,source_pages=r.source_pages,lecture_ref=context.document.title)
        return context
