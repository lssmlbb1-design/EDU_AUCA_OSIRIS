from datetime import datetime, timezone
from pydantic import BaseModel, Field
class QuizQuestion(BaseModel):
    prompt: str
    choices: list[str] = Field(min_length=2)
    correct_index: int = Field(ge=0)
    explanation: str = ""
    area: str = "general"
class Quiz(BaseModel):
    topic: str
    questions: list[QuizQuestion] = Field(min_length=1, max_length=20)
class QuizResult(BaseModel):
    topic: str
    score: int = Field(ge=0)
    total: int = Field(ge=1)
    weak_areas: list[str] = Field(default_factory=list)
    answers: list[int] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
