from pydantic import BaseModel, Field
class ExtractedTopic(BaseModel):
    topic: str = Field(min_length=1)
    summary: str = Field(min_length=1)
    keywords: list[str] = Field(default_factory=list)
    formulas: list[str] = Field(default_factory=list)
    definitions: list[str] = Field(default_factory=list)
    source_pages: list[int] = Field(default_factory=list)
