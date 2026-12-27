from datetime import date, datetime
from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    location: str | None = Field(default=None, max_length=255)

    @field_validator("full_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if len(value.strip()) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return value.strip()


class LoginInput(BaseModel):
    email: EmailStr
    password: str


class ProfilePatch(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    location: str | None = Field(default=None, max_length=255)

    @field_validator("full_name")
    @classmethod
    def name_not_blank(cls, value: str) -> str:
        if len(value.strip()) < 2:
            raise ValueError("Full name must be at least 2 characters")
        return value.strip()


class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    location: str | None
    created_at: datetime
    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ImageFinding(BaseModel):
    image_suitable: bool
    crop_type: str | None = None
    visible_symptoms: list[str] = Field(default_factory=list)
    possible_disease: str | None = None
    confidence: float = Field(ge=0, le=1)
    uncertainty: str


class AdvisoryFinding(BaseModel):
    disease_explanation: str
    prevention_recommendations: list[str]
    treatment_guidance: list[str]
    knowledge_sources: list[dict[str, str]]


class PlannedTask(BaseModel):
    task_name: str
    task_description: str
    scheduled_date: date
    priority: str = Field(pattern="^(low|medium|high)$")
    cadence: str = Field(pattern="^(daily|weekly|monthly)$")


class PlanFinding(BaseModel):
    plan_title: str
    plan_description: str
    start_date: date
    end_date: date
    tasks: list[PlannedTask]


class TaskOut(BaseModel):
    id: int
    task_name: str
    task_description: str
    scheduled_date: date
    status: str
    priority: str
    cadence: str
    model_config = {"from_attributes": True}


class PlanOut(BaseModel):
    id: int
    analysis_id: int
    plan_title: str
    plan_description: str
    start_date: date
    end_date: date
    tasks: list[TaskOut]
    model_config = {"from_attributes": True}


class AdvisoryOut(BaseModel):
    disease_explanation: str
    prevention_recommendations: list[str]
    treatment_guidance: list[str]
    knowledge_sources: list[dict[str, str]]
    model_config = {"from_attributes": True}


class LogOut(BaseModel):
    agent_name: str
    execution_status: str
    execution_time: float
    error_message: str | None
    model_config = {"from_attributes": True}


class AnalysisOut(BaseModel):
    id: int
    crop_name: str
    image_url: str
    growth_stage: str
    location: str | None
    notes: str | None
    predicted_disease: str | None
    confidence_score: float | None
    symptoms: list[str]
    analysis_status: str
    uncertainty: str | None
    image_suitable: bool | None
    created_at: datetime
    advisory: AdvisoryOut | None
    plan: PlanOut | None
    logs: list[LogOut]
    model_config = {"from_attributes": True}


class TaskPatch(BaseModel):
    status: str = Field(pattern="^(pending|completed)$")


class GeneratePlanInput(BaseModel):
    analysis_id: int

