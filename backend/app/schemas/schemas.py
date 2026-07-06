# from pydantic import BaseModel, Field, EmailStr
# from typing import Optional, List
# from datetime import datetime

# #Auth Schemas
# class UserRegister(BaseModel):
#     email : EmailStr
#     full_name: str = Field(min_length=2, max_length=255)
#     password: str = Field(min_length=8)

# class UserLogin(BaseModel):
#     email: EmailStr
#     password: str 

# #Interview Schemas
# class TokenResponse(BaseModel):
#     access_token: str
#     token_type: str = "bearer"
#     user: dict

# class CreateSessionRequest(BaseModel):
#     job_title: str = Field(min_length=2, max_lenght=255, example="Senior Python Backend Engineer")
#     job_description: str = Field(min_length=50, example="We're looking for a backend engineer...")
#     tech_stack:List[str] = Field(default=[], example =["Python", "FastAPI", "PostgreSQL"])
#     experience_level: str = Field(default="mid", pattern="^(junior|mid|senior)$")
#     total_question: int = Field(default=5, ge=3, le=15)

# class SessionResponse(BaseModel):
#     int: int
#     job_title: str
#     job_description: str
#     tech_stack: List[str]
#     experience_level: str
#     status: str
#     total_questions: int
#     overall_score: Optional[float]
#     created_at: datetime

#     class Config:
#         from_attributes = True

# class QuestionResponse(BaseModel):
#     id: int
#     question_text: str
#     category: str
#     difficulty: str
#     order: str
    
#     class Config:
#         from_attributes = True

# class SubmitAnswerRequest(BaseModel):
#     user_answer: str = Field(min_length=10, max_length=5000)

# class AnswerFeedback(BaseModel):
#     id: int
#     question_id: int
#     user_answer: str
#     ai_feedback: str
#     score: Optional[float]
#     strengths: List[str]
#     improvements: List[str]
#     sample_answer: str
#     processing_time_ms: Optional[int]

#     class Config:
#         from_attributes = True

# class SessionReport(BaseModel):
#     session: SessionResponse
#     questions: List[QuestionResponse]
#     answers: List[AnswerFeedback]
#     overall_score: float
#     summary: str
#     top_strengths: List[str]
#     top_improvements: List[str]

# #RAG Schemas

# class IngestDocumentRequest(BaseModel):
#     title: str
#     content: str
#     category: str = Field(example="python")
#     source: Optional[str] = None

# class IngestResponse(BaseModel):
#     document_id: int
#     chunks_created: int
#     message: str
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ─── Auth Schemas ────────────────────────────────────────────────────────────

class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


# ─── Interview Schemas ────────────────────────────────────────────────────────

class CreateSessionRequest(BaseModel):
    job_title: str = Field(min_length=2, max_length=255, example="Senior Python Backend Engineer")
    job_description: str = Field(min_length=50, example="We're looking for a backend engineer...")
    tech_stack: List[str] = Field(default=[], example=["Python", "FastAPI", "PostgreSQL"])
    experience_level: str = Field(default="mid", pattern="^(junior|mid|senior)$")
    total_questions: int = Field(default=5, ge=3, le=15)


class SessionResponse(BaseModel):
    id: int
    job_title: str
    job_description: str
    tech_stack: List[str]
    experience_level: str
    status: str
    total_questions: int
    overall_score: Optional[float]
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionResponse(BaseModel):
    id: int
    question_text: str
    category: str
    difficulty: str
    order: int

    class Config:
        from_attributes = True


class SubmitAnswerRequest(BaseModel):
    user_answer: str = Field(min_length=10, max_length=5000)


class AnswerFeedback(BaseModel):
    id: int
    question_id: int
    user_answer: str
    ai_feedback: str
    score: Optional[float]
    strengths: List[str]
    improvements: List[str]
    sample_answer: str
    processing_time_ms: Optional[int]

    class Config:
        from_attributes = True


class SessionReport(BaseModel):
    session: SessionResponse
    questions: List[QuestionResponse]
    answers: List[AnswerFeedback]
    overall_score: float
    summary: str
    top_strengths: List[str]
    top_improvements: List[str]


# ─── RAG Schemas ─────────────────────────────────────────────────────────────

class IngestDocumentRequest(BaseModel):
    title: str
    content: str
    category: str = Field(example="python")
    source: Optional[str] = None


class IngestResponse(BaseModel):
    document_id: int
    chunks_created: int
    message: str