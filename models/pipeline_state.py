from datetime import datetime, timezone
from enum import StrEnum
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

class StageStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class StageRecord(BaseModel):
    status: StageStatus = StageStatus.PENDING
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    error: Optional[str] = None

class PipelineState(BaseModel):
    task_id: UUID
    current_stage: Optional[str] = None
    stages: dict[str, StageRecord] = Field(default_factory=dict)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
