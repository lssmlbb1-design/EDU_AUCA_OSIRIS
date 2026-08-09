from datetime import datetime, timezone
from typing import Optional
from uuid import UUID,uuid4
from pydantic import BaseModel,Field
class Note(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1,max_length=300)
    slug: str = Field(min_length=1,pattern=r"^[a-z0-9][a-z0-9-]*$")
    subject: str = "General"
    summary: str = ""
    markdown: str = ""
    tags: list[str] = Field(default_factory=list)
    related_topics: list[str] = Field(default_factory=list)
    source_id: UUID
    source_pages: list[int] = Field(default_factory=list)
    lecture_ref: str = ""
    version: int = Field(default=1,ge=1)
    prev_version: Optional[str] = None
    updated_at: datetime = Field(default_factory=lambda:datetime.now(timezone.utc))
