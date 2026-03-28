"""
prediction_service.py — Core prediction logic for the lung classifier API.

Responsibilities:
  - Takes raw bytes
  - Processes image into tensor
  - Runs CNN inference
  - Returns disease and raw confidence probability
"""

import torch
import torch.nn.functional as activation_funcs

from backend.utils.image_processing import decode_and_prepare, InvalidImageError
from backend.models.model_loader import load_classifier, get_disease_labels

def classify_xray(raw_image_bytes: bytes) -> dict:
    """
    Run the prediction pipeline on an uploaded chest X-ray.
    
    Args:
        raw_image_bytes: Raw bytes from the uploaded image file.
        
    Returns:
        dict with keys:
            "disease"      — str, predicted class name
            "confidence"   — float, softmax probability (0.0 – 1.0)
    """
    # 1. Prepare tensor
    input_tensor = decode_and_prepare(raw_image_bytes)

    # 2. Load cached model and infer
    classifier, device = load_classifier()
    input_tensor = input_tensor.to(device)

    with torch.no_grad():
        raw_logits = classifier(input_tensor)

    # 3. Softmax activation
    probabilities = activation_funcs.softmax(raw_logits, dim=1)
    peak_confidence, predicted_index = torch.max(probabilities, dim=1)

    # 4. Extract standard strings
    disease_labels = get_disease_labels()
    predicted_disease = disease_labels[predicted_index.item()]
    confidence_score = round(peak_confidence.item(), 4)

    return {
        "disease": predicted_disease,
        "confidence": confidence_score
    }
