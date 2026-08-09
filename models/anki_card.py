from typing import Optional
from pydantic import BaseModel, Field
class AnkiCard(BaseModel):
    question: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    explanation: str = ""
    difficulty: int = Field(default=1,ge=1,le=5)
    tags: list[str] = Field(default_factory=list)
    source: str = ""
    source_page: Optional[int] = Field(default=None,ge=1)
    lecture_ref: str = ""
