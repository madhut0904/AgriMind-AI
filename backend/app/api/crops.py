import io
import logging
import uuid
import warnings
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from PIL import Image, UnidentifiedImageError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from app.api.deps import current_user
from app.core.config import get_settings
from app.database.models import AgentExecutionLog, AgriculturalAdvisory, CropAnalysis, CropImage, FarmCarePlan, FarmCareTask, User
from app.database.session import get_db
from app.orchestration.workflow import workflow
from app.schemas import AnalysisOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/crops", tags=["crops"])
MIMES = {"JPEG": ("image/jpeg", ".jpg"), "PNG": ("image/png", ".png"), "WEBP": ("image/webp", ".webp")}
Image.MAX_IMAGE_PIXELS = 20_000_000


def owned_analysis(db: Session, analysis_id: int, user_id: int) -> CropAnalysis:
    analysis = db.scalar(select(CropAnalysis).options(selectinload(CropAnalysis.advisory), selectinload(CropAnalysis.plan).selectinload(FarmCarePlan.tasks), selectinload(CropAnalysis.logs)).where(CropAnalysis.id == analysis_id, CropAnalysis.user_id == user_id))
    if analysis is None:
        raise HTTPException(404, "Analysis not found")
    return analysis


def validate_image(content: bytes) -> tuple[str, str]:
    if not content or len(content) > get_settings().max_image_bytes:
        raise HTTPException(413, "Image must be nonempty and at most 8 MB")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(content)) as image:
                fmt = image.format
                image.verify()
        if fmt not in MIMES:
            raise HTTPException(415, "Use JPEG, PNG or WebP")
        return MIMES[fmt]
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombWarning, Image.DecompressionBombError):
        raise HTTPException(415, "Invalid image file") from None


@router.post("/analyze", response_model=AnalysisOut, status_code=201)
async def analyze(image: UploadFile = File(...), crop_name: str = Form(..., min_length=2, max_length=100), growth_stage: str = Form(..., min_length=2, max_length=100), location: str | None = Form(default=None, max_length=255), symptoms: str | None = Form(default=None, max_length=2000), user: User = Depends(current_user), db: Session = Depends(get_db)):
    if len(crop_name.strip()) < 2 or len(growth_stage.strip()) < 2:
        raise HTTPException(422, "Crop name and growth stage must be at least 2 characters")
    content = await image.read(get_settings().max_image_bytes + 1)
    mime, ext = validate_image(content)
    filename = uuid.uuid4().hex + ext
    analysis = CropAnalysis(user_id=user.id, crop_name=crop_name.strip(), image_url=filename, growth_stage=growth_stage.strip(), location=location, notes=symptoms, analysis_status="processing")
    if get_settings().image_storage == "database":
        analysis.stored_image = CropImage(mime_type=mime, content=content)
    else:
        upload_dir = Path(get_settings().upload_dir).resolve()
        upload_dir.mkdir(parents=True, exist_ok=True)
        (upload_dir / filename).write_bytes(content)
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    result = await workflow.ainvoke({"image": content, "mime": mime, "crop_name": analysis.crop_name, "growth_stage": analysis.growth_stage, "location": location, "notes": symptoms, "logs": []})
    for entry in result.get("logs", []):
        db.add(AgentExecutionLog(analysis_id=analysis.id, **entry))
    if result.get("error"):
        analysis.analysis_status = "failed"
        db.commit()
        raise HTTPException(503, result["error"])
    finding, advice, plan = result["finding"], result["advisory"], result["plan"]
    analysis.predicted_disease = finding.possible_disease
    analysis.confidence_score = finding.confidence
    analysis.symptoms = finding.visible_symptoms
    analysis.uncertainty = finding.uncertainty
    analysis.image_suitable = finding.image_suitable
    analysis.analysis_status = "completed"
    db.add(AgriculturalAdvisory(analysis_id=analysis.id, **advice.model_dump()))
    farm_plan = FarmCarePlan(user_id=user.id, analysis_id=analysis.id, plan_title=plan.plan_title, plan_description=plan.plan_description, start_date=plan.start_date, end_date=plan.end_date)
    farm_plan.tasks = [FarmCareTask(**task.model_dump()) for task in plan.tasks]
    db.add(farm_plan)
    db.commit()
    return owned_analysis(db, analysis.id, user.id)


@router.get("/history", response_model=list[AnalysisOut])
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(CropAnalysis).options(selectinload(CropAnalysis.advisory), selectinload(CropAnalysis.plan).selectinload(FarmCarePlan.tasks), selectinload(CropAnalysis.logs)).where(CropAnalysis.user_id == user.id).order_by(CropAnalysis.created_at.desc())).all()


@router.get("/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return owned_analysis(db, analysis_id, user.id)


@router.get("/{analysis_id}/image")
def get_image(analysis_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    analysis = owned_analysis(db, analysis_id, user.id)
    stored_image = db.get(CropImage, analysis.id)
    if stored_image is not None:
        return Response(content=stored_image.content, media_type=stored_image.mime_type)
    path = Path(get_settings().upload_dir).resolve() / analysis.image_url
    if not path.is_file():
        raise HTTPException(404, "Image missing")
    return FileResponse(path)


@router.delete("/{analysis_id}", status_code=204)
def delete_analysis(analysis_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    analysis = owned_analysis(db, analysis_id, user.id)
    path = Path(get_settings().upload_dir).resolve() / analysis.image_url
    db.delete(analysis)
    db.commit()
    path.unlink(missing_ok=True)

