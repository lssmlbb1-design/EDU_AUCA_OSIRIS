from datetime import date
from llm.schemas.prompts import ANKI_SYSTEM
from llm.schemas.responses import AnkiResponse
from pipeline.stage import PipelineStage
class AnkiStage(PipelineStage):
    name="generate_anki"
    def __init__(self,threshold=30,max_multiplier=4): self.threshold,self.max_multiplier=threshold,max_multiplier
    def priority(self,syllabus):
        if not syllabus:return 1.0
        exams=[x.date for x in syllabus.grading if x.date and x.kind.casefold() in {"exam","final","экзамен","финал"} and x.date>=date.today()]
        if not exams:return 1.0
        days=max(1,(min(exams)-date.today()).days); return min(self.max_multiplier,max(1.0,1+self.threshold/days))
    async def execute(self,context):
        mult=self.priority(context.syllabus); target=max(5,min(40,round(10*mult)))
        prompt=f"Create about {target} cards. Source={context.document.source_path.name}. Preserve [PAGE N] provenance. Note:\n{context.note.markdown}"
        r=await context.llm.generate_json(prompt,AnkiResponse,ANKI_SYSTEM)
        for card in r.root:
            if not card.source: card.source=context.document.source_path.name
            if not card.lecture_ref: card.lecture_ref=context.document.title
        context.cards=r.root; return context
