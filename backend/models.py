from pydantic import BaseModel
from typing import List, Optional

class Option(BaseModel):
    id: str
    text: str

class Question(BaseModel):
    id: str
    text: str
    options: List[Option]
    correct_option_id: str
    explanation: str

class TestGenerationResponse(BaseModel):
    exam: str
    topic: str
    questions: List[Question]

class UserAnswer(BaseModel):
    question_id: str
    selected_option_id: str

class TestSubmission(BaseModel):
    exam: str
    topic: str
    questions: List[Question]
    answers: List[UserAnswer]

class PerformanceAnalysis(BaseModel):
    score: int
    total: int
    weak_topics: List[str]
    strong_topics: List[str]
    improvement_suggestions: str
