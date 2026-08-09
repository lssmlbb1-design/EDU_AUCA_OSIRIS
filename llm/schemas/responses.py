from pydantic import BaseModel,Field,RootModel
from models import AnkiCard,ExtractedTopic
class SummaryResponse(BaseModel):
    title: str=Field(min_length=1); summary: str=Field(min_length=1); topics:list[str]=Field(default_factory=list)
class NoteResponse(BaseModel):
    title:str=Field(min_length=1); markdown:str=Field(min_length=1); tags:list[str]=Field(default_factory=list); related_topics:list[str]=Field(default_factory=list); source_pages:list[int]=Field(default_factory=list)
class AnkiResponse(RootModel[list[AnkiCard]]): pass
class TopicResponse(RootModel[list[ExtractedTopic]]): pass
