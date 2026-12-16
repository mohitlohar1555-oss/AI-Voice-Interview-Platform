from pydantic import BaseModel, Field
from typing import Literal

class StartRequest(BaseModel):
    domain: str = Field(min_length=2, max_length=50)
    interview_type: Literal["Technical", "HR", "Mixed"] = "Technical"
    experience: Literal["Fresher", "Intermediate", "Experienced"] = "Fresher"
    difficulty: Literal["Easy", "Medium", "Hard"] = "Medium"
    duration_minutes: int = Field(default=15, ge=5, le=60)
    mode: Literal["voice", "text", "hybrid"] = "hybrid"

class EvaluateRequest(BaseModel):
    domain: str
    question: str
    answer: str = Field(min_length=1, max_length=8000)
    experience: str = "Fresher"
    difficulty: str = "Medium"
    question_number: int = 1
    total_questions: int = 5
    interview_type: str = "Technical"

class FinishRequest(BaseModel):
    domain: str
    experience: str
    evaluations: list[dict]
