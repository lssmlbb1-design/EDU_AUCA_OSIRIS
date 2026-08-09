import asyncio
from pathlib import Path
from llm.schemas.prompts import TOPIC_SYSTEM
from llm.schemas.responses import TopicResponse
from pipeline.stage import PipelineStage
from pipeline.stages.note import slugify
class ExtractTopicsStage(PipelineStage):
    name="extract_topics"
    def __init__(self,merge_root:Path,max_chars:int): self.merge_root,self.max_chars=merge_root,max_chars
    async def execute(self,context):
        r=await context.nbllm.generate_json(context.document.normalized_text[:self.max_chars],TopicResponse,TOPIC_SYSTEM); context.extracted_topics=r.root
        subject=slugify(context.task.requested_subject or context.document.title); folder=self.merge_root/subject; folder.mkdir(parents=True,exist_ok=True)
        for topic in context.extracted_topics:
            path=folder/f"{slugify(topic.topic)}.md"; body=f"---\ntopic: {topic.topic}\nsource: {context.document.source_path}\npages: {topic.source_pages}\n---\n\n# {topic.topic}\n\n{topic.summary}\n"
            await asyncio.to_thread(path.write_text,body,encoding="utf-8"); context.merge_paths.append(path)
        return context
