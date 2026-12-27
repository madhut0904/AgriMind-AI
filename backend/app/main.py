import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.api.crops import router as crops_router
from app.api.plans import router as plans_router
from app.core.config import get_settings

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="AgriMind AI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=[get_settings().frontend_origin], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth_router)
app.include_router(crops_router)
app.include_router(plans_router)


@app.get("/api/health")
def health():
    return {"status": "ok", "gemini_configured": bool(get_settings().gemini_api_key)}

