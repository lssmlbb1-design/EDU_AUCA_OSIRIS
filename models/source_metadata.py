from typing import Any, Optional
from pydantic import BaseModel, ConfigDict, Field

class SourceMetadata(BaseModel):
    model_config = ConfigDict(extra="allow")
    author: Optional[str] = None
    subject: Optional[str] = None
    page_count: Optional[int] = Field(default=None, ge=0)
    language: Optional[str] = None
    checksum: Optional[str] = None
    extra: dict[str, Any] = Field(default_factory=dict)
