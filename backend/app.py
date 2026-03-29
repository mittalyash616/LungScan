"""
app.py — FastAPI application entry point for the Lung Disease Prediction API.

Configures:
  - CORS middleware (for frontend integration in Module 6)
  - API metadata and documentation
  - Health check endpoint
  - Prediction router mount
  - Model pre-loading on startup
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.routes.prediction_route import prediction_router
from backend.routes.auth_route import auth_router
from backend.models.model_loader import load_classifier
from backend.services.gradcam_service import HEATMAP_OUTPUT_DIR
from backend.services.report_service import REPORT_OUTPUT_DIR


@asynccontextmanager
async def lifespan_handler(application: FastAPI):
    """
    Startup/shutdown lifecycle manager.

    On startup: pre-loads the classifier into memory so the first /predict
    request doesn't incur a cold-start delay.
    """
    print("[Startup] Pre-loading lung classifier into memory...")
    load_classifier(checkpoint_path="model.pt")
    print("[Startup] Model ready. Grad-CAM enabled. API is live.\n")
    yield
    print("[Shutdown] Lung Disease Prediction API shutting down.")


# ─── App Configuration ───

lung_api = FastAPI(
    title="Lung Disease Prediction API",
    description=(
        "AI-powered chest X-ray analysis system. Upload a lung X-ray image "
        "and receive a disease classification (Pneumonia, Tuberculosis, COVID-19, "
        "or Normal) along with a confidence score and reliability status."
    ),
    version="1.0.0",
    lifespan=lifespan_handler,
    docs_url="/docs",
    redoc_url="/redoc",
)


# ─── CORS Middleware ───
# Permissive during development; lock down origins in production
lung_api.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Mount routers ───
lung_api.include_router(auth_router)
lung_api.include_router(prediction_router)

# ─── Static files: serve generated heatmap images and PDF reports ───
# Directories must exist before StaticFiles mount at import time
os.makedirs(HEATMAP_OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_OUTPUT_DIR, exist_ok=True)

lung_api.mount("/heatmaps", StaticFiles(directory=HEATMAP_OUTPUT_DIR), name="heatmaps")
lung_api.mount("/reports", StaticFiles(directory=REPORT_OUTPUT_DIR), name="reports")


# ─── Health Check ───

@lung_api.get(
    "/health",
    summary="API health check",
    tags=["System"],
)
async def health_check():
    """Returns a simple status to confirm the API is running."""
    return {
        "status": "healthy",
        "service": "Lung Disease Prediction API",
        "version": "1.0.0",
    }
