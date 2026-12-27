from datetime import date, datetime, timezone
from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, JSON, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.session import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    location: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    analyses = relationship("CropAnalysis", back_populates="user", cascade="all, delete-orphan")
    plans = relationship("FarmCarePlan", back_populates="user", cascade="all, delete-orphan")


class CropAnalysis(Base):
    __tablename__ = "crop_analyses"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    crop_name: Mapped[str] = mapped_column(String(100))
    image_url: Mapped[str] = mapped_column(String(500))
    growth_stage: Mapped[str] = mapped_column(String(100))
    location: Mapped[str | None] = mapped_column(String(255))
    notes: Mapped[str | None] = mapped_column(Text)
    predicted_disease: Mapped[str | None] = mapped_column(String(200))
    confidence_score: Mapped[float | None] = mapped_column(Float)
    symptoms: Mapped[list] = mapped_column(JSON, default=list)
    analysis_status: Mapped[str] = mapped_column(String(30), default="processing")
    uncertainty: Mapped[str | None] = mapped_column(Text)
    image_suitable: Mapped[bool | None] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    user = relationship("User", back_populates="analyses")
    advisory = relationship("AgriculturalAdvisory", back_populates="analysis", uselist=False, cascade="all, delete-orphan")
    plan = relationship("FarmCarePlan", back_populates="analysis", uselist=False, cascade="all, delete-orphan")
    logs = relationship("AgentExecutionLog", back_populates="analysis", cascade="all, delete-orphan")
    stored_image = relationship("CropImage", back_populates="analysis", uselist=False, cascade="all, delete-orphan")


class CropImage(Base):
    __tablename__ = "crop_images"
    analysis_id: Mapped[int] = mapped_column(ForeignKey("crop_analyses.id", ondelete="CASCADE"), primary_key=True)
    mime_type: Mapped[str] = mapped_column(String(30))
    content: Mapped[bytes] = mapped_column(LargeBinary)
    analysis = relationship("CropAnalysis", back_populates="stored_image")


class AgriculturalAdvisory(Base):
    __tablename__ = "agricultural_advisories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("crop_analyses.id", ondelete="CASCADE"), unique=True)
    disease_explanation: Mapped[str] = mapped_column(Text)
    prevention_recommendations: Mapped[list] = mapped_column(JSON, default=list)
    treatment_guidance: Mapped[list] = mapped_column(JSON, default=list)
    knowledge_sources: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    analysis = relationship("CropAnalysis", back_populates="advisory")


class FarmCarePlan(Base):
    __tablename__ = "farm_care_plans"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("crop_analyses.id", ondelete="CASCADE"), unique=True)
    plan_title: Mapped[str] = mapped_column(String(200))
    plan_description: Mapped[str] = mapped_column(Text)
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    user = relationship("User", back_populates="plans")
    analysis = relationship("CropAnalysis", back_populates="plan")
    tasks = relationship("FarmCareTask", back_populates="plan", cascade="all, delete-orphan", order_by="FarmCareTask.scheduled_date")


class FarmCareTask(Base):
    __tablename__ = "farm_care_tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_id: Mapped[int] = mapped_column(ForeignKey("farm_care_plans.id", ondelete="CASCADE"), index=True)
    task_name: Mapped[str] = mapped_column(String(200))
    task_description: Mapped[str] = mapped_column(Text)
    scheduled_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    priority: Mapped[str] = mapped_column(String(20), default="medium")
    cadence: Mapped[str] = mapped_column(String(20), default="weekly")
    plan = relationship("FarmCarePlan", back_populates="tasks")


class AgentExecutionLog(Base):
    __tablename__ = "agent_execution_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    analysis_id: Mapped[int] = mapped_column(ForeignKey("crop_analyses.id", ondelete="CASCADE"), index=True)
    agent_name: Mapped[str] = mapped_column(String(60))
    execution_status: Mapped[str] = mapped_column(String(20))
    execution_time: Mapped[float] = mapped_column(Float)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    analysis = relationship("CropAnalysis", back_populates="logs")

