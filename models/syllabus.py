from datetime import date as _date
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, Field, model_validator

class ScheduleItem(BaseModel):
    name: str = Field(min_length=1)
    date: _date
    kind: str = "class"
    notes: str = ""

class GradingItem(BaseModel):
    name: str = Field(min_length=1)
    weight: Optional[float] = Field(default=None, ge=0, le=100)
    date: Optional[_date] = None
    notes: str = ""
    kind: str = "assignment"

class Syllabus(BaseModel):
    course: str = Field(min_length=1)
    teacher: str = ""
    summary: str = ""
    grading: list[GradingItem] = Field(default_factory=list)
    schedule: list[ScheduleItem] = Field(default_factory=list)
    raw_excerpt: str = ""
    source_path: Path

    @model_validator(mode="after")
    def weights_are_sane(self):
        total=sum(x.weight or 0 for x in self.grading)
        if total > 101: raise ValueError(f"grading weights exceed 100%: {total}")
        return self
