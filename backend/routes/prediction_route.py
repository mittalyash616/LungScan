"""
prediction_route.py — FastAPI router orchestrator for the /predict endpoint.

Handles:
  1. API request validation
  2. Orchestrating prediction, grad-cam, explanation, and report generation
  3. Dispatching audit logging securely
  4. Packaging and formatting the standard response contract
"""

import os
import csv
from typing import List, Dict, Any

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from backend.utils.auth_utils import decode_access_token

from backend.services.prediction_service import classify_xray
from backend.models.model_loader import load_classifier
from backend.services.gradcam_service import build_gradcam_extractor
from backend.services.explanation_service import generate_medical_explanation
from backend.services.report_service import generate_medical_report

from backend.utils.image_processing import InvalidImageError
from backend.utils.logger import record_prediction

# Max upload size (10 MB)
_MAX_UPLOAD_BYTES = 10 * 1024 * 1024

_ACCEPTED_CONTENT_TYPES = {
    "image/jpeg", "image/png", "image/bmp",
    "image/tiff", "image/webp",
}

# ─── Singleton Grad-CAM Cache ─── #
_gradcam_instance = None

def _get_gradcam_extractor():
    global _gradcam_instance
    if _gradcam_instance is None:
        classifier, _ = load_classifier()
        _gradcam_instance = build_gradcam_extractor(classifier)
    return _gradcam_instance


# ─── Pydantic Schemas ─── #

class PredictionResponse(BaseModel):
    disease: str
    confidence: float
    status: str
    heatmap: str
    explanation: str
    symptoms: List[str]
    precautions: List[str]
    next_steps: List[str]
    disclaimer: str
    report: str

class ErrorResponse(BaseModel):
    error: str
    detail: str

class ReportRequest(BaseModel):
    disease: str
    confidence: float
    status: str
    heatmap_path: str
    explanation: str
    symptoms: List[str]
    precautions: List[str]
    next_steps: List[str]
    disclaimer: str
    clinical_notes: str


# ─── Security Dependency ─── #
security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return payload

# ─── Router ─── #

prediction_router = APIRouter(tags=["Prediction"])

@prediction_router.post(
    "/predict",
    response_model=PredictionResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def handle_prediction(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    Process an uploaded chest X-ray and orchestrate the diagnosis workflow.
    """
    # ── 1. Validate Input ──
    if file.content_type and file.content_type not in _ACCEPTED_CONTENT_TYPES:
        raise HTTPException(status_code=400, detail={"error": "INVALID_FILE_TYPE", "detail": f"Received '{file.content_type}'."})

    raw_bytes = await file.read()
    if not len(raw_bytes) or len(raw_bytes) > _MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail={"error": "INVALID_SIZE", "detail": "Empty or oversized file."})

    # ── 2. Run Classification ──
    try:
        pred_result = classify_xray(raw_bytes)
    except InvalidImageError as e:
        raise HTTPException(status_code=400, detail={"error": "INVALID_IMAGE", "detail": str(e)})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": "MODEL_FAILURE", "detail": str(e)})

    disease = pred_result["disease"]
    confidence = pred_result["confidence"]

    # ── 3. Evaluate Confidence Status ──
    status = "CONFIDENT" if confidence >= 0.70 else "UNCERTAIN"

    # ── 4. Generate Grad-CAM Heatmap ──
    try:
        _, device = load_classifier()
        gradcam = _get_gradcam_extractor()
        heatmap_data = gradcam.generate(raw_bytes, device)
        heatmap_url = f"/heatmaps/{heatmap_data['heatmap_path'].replace(chr(92), '/').split('/')[-1]}"
    except Exception as e:
        print(f"Error generating Grad-CAM: {e}")
        heatmap_url = "/heatmaps/fallback.png"

    # ── 5. AI Explanation Service ──
    try:
        explanation_data = generate_medical_explanation(disease, confidence)
    except Exception as e:
        print(f"Error generating explanations: {e}")
        explanation_data = {
            "explanation": "Explanation service unavailable.",
            "symptoms": [],
            "precautions": [],
            "next_steps": [],
            "disclaimer": "This is an AI generated placeholder."
        }

    # ── 6. PDF Report Generator ──
    try:
        agg_data = {
            "disease": disease,
            "confidence": confidence,
            "status": status,
            "heatmap_path": heatmap_data['heatmap_path'] if 'heatmap_data' in locals() else "",
            **explanation_data
        }
        report_path = generate_medical_report(agg_data)
        report_url = f"/reports/{report_path.replace(chr(92), '/').split('/')[-1]}"
    except Exception as e:
        print(f"Error generating PDF report: {e}")
        report_url = "/reports/fallback.pdf"

    # ─── 7. Audit Logging ───
    record_prediction(
        user_id=current_user["sub"], 
        disease=disease, 
        confidence=confidence, 
        status=status,
        heatmap=heatmap_url,
        report=report_url
    )

    # ── 8. Return Contract ──
    return PredictionResponse(
        disease=disease,
        confidence=confidence,
        status=status,
        heatmap=heatmap_url,
        explanation=explanation_data["explanation"],
        symptoms=explanation_data["symptoms"],
        precautions=explanation_data["precautions"],
        next_steps=explanation_data["next_steps"],
        disclaimer=explanation_data["disclaimer"],
        report=report_url
    )

@prediction_router.get("/history", response_model=List[Dict[str, str]])
async def get_history(current_user: dict = Depends(get_current_user)):
    try:
        user_email = current_user["sub"]
        user_history = []
        with open("prediction_audit_log.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("user_id") == user_email:
                    user_history.append(row)
        return list(reversed(user_history))
    except Exception:
        return []

@prediction_router.get("/analytics")
async def get_analytics(current_user: dict = Depends(get_current_user)):
    try:
        user_email = current_user["sub"]
        stats: Dict[str, Any] = {
            "total_scans": 0,
            "confident": 0,
            "uncertain": 0,
            "disease_distribution": {}
        }
        with open("prediction_audit_log.csv", "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("user_id") != user_email:
                    continue
                
                stats["total_scans"] += 1
                
                # Confidence
                if row.get("status") == "CONFIDENT":
                    stats["confident"] += 1
                else:
                    stats["uncertain"] += 1
                
                # Disease Distribution
                disease = row.get("disease", "Unknown")
                stats["disease_distribution"][disease] = stats["disease_distribution"].get(disease, 0) + 1
                
        return stats
    except Exception as e:
        return {"error": str(e)}

@prediction_router.post("/report/custom")
async def generate_custom_report(req: ReportRequest):
    data = req.model_dump()
    # Map frontend URL /heatmaps/foo.png back to local path heatmaps/foo.png
    if data["heatmap_path"].startswith("/heatmaps/"):
        filename = data["heatmap_path"].split("/")[-1]
        data["heatmap_path"] = os.path.join("heatmaps", filename)
    else:
        data["heatmap_path"] = ""
        
    try:
        report_path = generate_medical_report(data)
        report_url = f"/reports/{report_path.replace(chr(92), '/').split('/')[-1]}"
        return {"report_url": report_url}
    except Exception as e:
        raise HTTPException(status_code=500, detail={"error": "PDF Generation Failed", "detail": str(e)})
