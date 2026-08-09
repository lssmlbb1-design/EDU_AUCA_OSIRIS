from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field
class NoteIndexEntry(BaseModel):
    slug: str; title: str; subject: str
    tags: list[str] = Field(default_factory=list)
    source: str
    source_pages: list[int] = Field(default_factory=list)
    created: date = Field(default_factory=date.today)
    version: int = 1
    related: list[str] = Field(default_factory=list)
    quiz_score: Optional[float] = None
    last_reviewed: Optional[datetime] = None
class NoteIndex(BaseModel):
    notes: list[NoteIndexEntry] = Field(default_factory=list)
