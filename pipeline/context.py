from __future__ import annotations
from pathlib import Path
from typing import Optional
from pydantic import BaseModel,ConfigDict,Field
from models import AnkiCard,Document,ExtractedTopic,Note,PipelineState,Syllabus,Task
from llm.base import LLMProvider
class PipelineContext(BaseModel):
    model_config=ConfigDict(arbitrary_types_allowed=True)
    task:Task; state:PipelineState; llm:LLMProvider; nbllm:LLMProvider
    document:Optional[Document]=None; syllabus:Optional[Syllabus]=None
    extracted_topics:list[ExtractedTopic]=Field(default_factory=list)
    merge_paths:list[Path]=Field(default_factory=list)
    summary_title:str=""; summary:str=""; topics:list[str]=Field(default_factory=list)
    note:Optional[Note]=None; cards:list[AnkiCard]=Field(default_factory=list)
    duplicate_slug:Optional[str]=None; duplicate_score:float=0; note_path:Optional[Path]=None; deck_path:Optional[Path]=None
