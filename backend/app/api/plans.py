from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.agents.farm_planning_agent import create_plan
from app.api.crops import owned_analysis
from app.api.deps import current_user
from app.database.models import AgriculturalAdvisory, FarmCarePlan, FarmCareTask, User
from app.database.session import get_db
from app.schemas import AdvisoryOut, GeneratePlanInput, ImageFinding, PlanOut, TaskOut, TaskPatch

router = APIRouter(prefix="/api", tags=["plans"])


@router.get("/advisory/{analysis_id}", response_model=AdvisoryOut)
def advisory(analysis_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    analysis = owned_analysis(db, analysis_id, user.id)
    if not analysis.advisory:
        raise HTTPException(404, "Advisory not available")
    return analysis.advisory


@router.post("/plans/generate", response_model=PlanOut)
async def generate_plan(data: GeneratePlanInput, user: User = Depends(current_user), db: Session = Depends(get_db)):
    analysis = owned_analysis(db, data.analysis_id, user.id)
    if analysis.plan:
        return analysis.plan
    if not analysis.advisory or analysis.image_suitable is None:
        raise HTTPException(409, "Complete analysis required")
    finding = ImageFinding(image_suitable=analysis.image_suitable, crop_type=analysis.crop_name, visible_symptoms=analysis.symptoms, possible_disease=analysis.predicted_disease, confidence=analysis.confidence_score or 0, uncertainty=analysis.uncertainty or "")
    advice = AdvisoryOut.model_validate(analysis.advisory)
    from app.schemas import AdvisoryFinding
    try:
        result = await create_plan(finding, AdvisoryFinding.model_validate(advice.model_dump()), analysis.crop_name, analysis.growth_stage, analysis.location)
    except Exception as exc:
        raise HTTPException(503, "Planning service unavailable") from exc
    plan = FarmCarePlan(user_id=user.id, analysis_id=analysis.id, plan_title=result.plan_title, plan_description=result.plan_description, start_date=result.start_date, end_date=result.end_date)
    plan.tasks = [FarmCareTask(**task.model_dump()) for task in result.tasks]
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/plans", response_model=list[PlanOut])
def plans(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(FarmCarePlan).options(selectinload(FarmCarePlan.tasks)).where(FarmCarePlan.user_id == user.id).order_by(FarmCarePlan.created_at.desc())).all()


@router.get("/plans/{plan_id}", response_model=PlanOut)
def get_plan(plan_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    plan = db.scalar(select(FarmCarePlan).options(selectinload(FarmCarePlan.tasks)).where(FarmCarePlan.id == plan_id, FarmCarePlan.user_id == user.id))
    if not plan:
        raise HTTPException(404, "Plan not found")
    return plan


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def update_task(task_id: int, patch: TaskPatch, user: User = Depends(current_user), db: Session = Depends(get_db)):
    task = db.scalar(select(FarmCareTask).join(FarmCarePlan).where(FarmCareTask.id == task_id, FarmCarePlan.user_id == user.id))
    if not task:
        raise HTTPException(404, "Task not found")
    task.status = patch.status
    db.commit()
    db.refresh(task)
    return task

