from typing import Any

from pydantic import BaseModel, Field


class EligibilityRequest(BaseModel):
    scheme_id: str
    answers: dict[str, Any] = Field(default_factory=dict)
    document_ids: list[int] = Field(default_factory=list)


class ChecklistRequest(BaseModel):
    scheme_id: str
    answers: dict[str, Any] = Field(default_factory=dict)
    document_ids: list[int] = Field(default_factory=list)


class ChecklistUpdate(BaseModel):
    completed: bool


class CategoryUpdate(BaseModel):
    category: str


class DocumentExplainRequest(BaseModel):
    consent: bool


class DocumentQuestionRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    consent: bool


class AssistantRequest(BaseModel):
    question: str = Field(min_length=2, max_length=1000)
    use_openai: bool = False


class GuidelineExplanationRequest(BaseModel):
    text: str = Field(min_length=20, max_length=8000)
    consent: bool


class PersonalizedGuidanceRequest(BaseModel):
    checklist_id: int
    consent: bool

