from datetime import date
from pydantic import BaseModel,Field
class GradeEntry(BaseModel):
    course: str; assignment: str
    earned: float = Field(ge=0)
    maximum: float = Field(gt=0)
    date: date
    source: str = "manual"
