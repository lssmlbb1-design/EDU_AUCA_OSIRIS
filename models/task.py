from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field

class Task(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    source_path: Path
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    requested_subject: Optional[str] = None
