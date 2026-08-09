from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from .source_metadata import SourceMetadata
class DocumentPage(BaseModel):
    number: int = Field(ge=1)
    text: str
class Document(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    title: str = Field(min_length=1,max_length=300)
    source_path: Path
    source_type: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=lambda:datetime.now(timezone.utc))
    metadata: SourceMetadata = Field(default_factory=SourceMetadata)
    pages: list[DocumentPage] = Field(default_factory=list)
    raw_text: str = ""
    normalized_text: str = ""
