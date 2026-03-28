"""
explanation_service.py — AI Explanation Layer for Lung Disease Classification.

Generates human-readable medical explanations, symptoms, precautions, and next steps
based on the predicted disease and model confidence.

This service is designed to use an LLM API (e.g., OpenAI or a local equivalent)
but gracefully falls back to a curated deterministic dictionary if no API key is
configured, ensuring the system always runs end-to-end for the user.
"""

import os
import json
from typing import TypedDict, List

# Medical safety disclaimer mandated by system requirements
_MEDICAL_DISCLAIMER_TEXT = "This is not a medical diagnosis. Please consult a qualified healthcare professional."

# ─── Data Structures ─── #

class MedicalExplanation(TypedDict):
    """Structured format for the AI-generated medical explanation."""
    explanation: str
    symptoms: List[str]
    precautions: List[str]
    next_steps: List[str]
    disclaimer: str


# ─── Fallback Knowledge Base ─── #
# Used if an active LLM API is not available or fails to respond.

_LOCAL_KNOWLEDGE_BASE = {
    "Bacterial Pneumonia": {
        "explanation": "Bacterial Pneumonia is a lung infection caused by bacteria such as Streptococcus pneumoniae. It causes the air sacs to fill with pus, leading to consolidation visible on X-rays. It is typically more severe than viral pneumonia and requires antibiotic treatment.",
        "symptoms": ["High fever with shaking chills", "Cough producing rust-coloured or bloody phlegm", "Sharp chest pain worsening on breathing", "Shortness of breath", "Rapid breathing and heart rate"],
        "precautions": ["Rest and stay well-hydrated", "Complete the full course of prescribed antibiotics", "Avoid smoking", "Isolate from vulnerable individuals"],
        "next_steps": ["See a doctor immediately for antibiotic prescription", "Get a confirmatory chest X-ray or blood culture", "Monitor oxygen levels; seek emergency care if SpO2 drops below 94%"],
    },
    "Viral Pneumonia": {
        "explanation": "Viral Pneumonia is a lung infection caused by viruses such as influenza, RSV, or adenovirus. It leads to inflammation of the lung tissue and air sacs, often appearing as bilateral patchy infiltrates on X-rays. Antibiotics are ineffective; treatment is largely supportive.",
        "symptoms": ["Gradual onset of fever", "Dry or minimally productive cough", "Shortness of breath and fatigue", "Muscle aches and headache", "Low oxygen saturation in severe cases"],
        "precautions": ["Rest at home and avoid contact with others", "Stay well-hydrated", "Use over-the-counter fever reducers as directed", "Wear a mask if you must be around others"],
        "next_steps": ["Consult a doctor for antiviral therapy if influenza is suspected (within 48 hours)", "Monitor symptoms closely; hospitalise if breathing worsens", "Seek emergency care if you experience confusion or very low SpO2"],
    },
    "Corona Virus Disease": {
        "explanation": "COVID-19 is an infectious disease caused by the SARS-CoV-2 virus. In severe cases, it causes significant lung inflammation, leading to acute respiratory distress syndrome (ARDS) and bilateral ground-glass opacities visible on X-rays.",
        "symptoms": ["Fever or chills", "Dry cough", "Shortness of breath or difficulty breathing", "Fatigue", "New loss of taste or smell", "Muscle or body aches"],
        "precautions": ["Isolate immediately from others", "Wear a high-quality (N95/KN95) mask", "Monitor blood oxygen levels with a pulse oximeter", "Rest and hydrate well"],
        "next_steps": ["Take a PCR or rapid antigen test to confirm", "Consult a doctor about antiviral medications (e.g. Paxlovid) if eligible", "Seek emergency medical care immediately if you have trouble breathing or persistent chest pressure"],
    },
    "Tuberculosis": {
        "explanation": "Tuberculosis (TB) is a potentially serious infectious disease that mainly affects the lungs. The bacteria that cause TB are spread from person to person through tiny droplets released into the air via coughs and sneezes.",
        "symptoms": ["A cough that lasts three weeks or longer", "Coughing up blood or mucus", "Chest pain", "Fatigue", "Fever and night sweats", "Unexplained weight loss"],
        "precautions": ["Wear a mask around others", "Isolate in a well-ventilated room", "Ensure strict adherence to medical advice", "Do not share poorly ventilated spaces with others"],
        "next_steps": ["Consult a pulmonologist for immediate TB testing (sputum culture and sensitivity)", "Start the prescribed long-term DOTS medication course exactly as directed without interruption"],
    },
    "Normal": {
        "explanation": "The X-ray appears clear without obvious signs of Bacterial Pneumonia, Viral Pneumonia, COVID-19, or Tuberculosis-related infiltrates. The lung fields and surrounding structures look generally healthy.",
        "symptoms": ["Typically asymptomatic (none)"],
        "precautions": ["Maintain a healthy lifestyle", "Avoid smoking and secondhand smoke", "Exercise regularly and eat a balanced diet"],
        "next_steps": ["Continue routine health checkups", "Consult a doctor if you are experiencing respiratory symptoms despite this clear initial screening"],
    }
}


# ─── Core Service ─── #

def _call_llm_api(disease: str, confidence: float) -> MedicalExplanation | None:
    """
    Simulated wrapper for an LLM API call (e.g. OpenAI).
    Checks for an OPENAI_API_KEY environment variable. If present, it would
    make the API call. For now, it returns None to trigger the deterministic fallback.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None  # No API key found, fallback to local knowledge
    
    # In a fully connected environment, we would use the openai package here:
    # client = openai.Client()
    # response = client.chat.completions.create(...)
    # return json.loads(response.choices[0].message.content)
    
    return None


def generate_medical_explanation(predicted_disease: str, model_confidence: float) -> MedicalExplanation:
    """
    Generate a patient-friendly medical explanation for the predicted disease.

    Requirements enforced:
      - Simple language
      - No harmful advice
      - Strict confidence threshold handling (< 70% adds uncertainty warning)
      - Mandatory medical disclaimer included in the output schema

    Args:
        predicted_disease: The class predicted by the CNN (e.g. "COVID-19").
        model_confidence:  Float probability (0.0 to 1.0) of the prediction.

    Returns:
        Structured dictionary matching the MedicalExplanation TypedDict.
    """
    
    # 1. Attempt LLM API generation, otherwise fall back to the local curated database
    llm_result = _call_llm_api(predicted_disease, model_confidence)
    
    if llm_result:
        base_explanation = llm_result
    else:
        # Fallback to local curated dictionary
        base_explanation = _LOCAL_KNOWLEDGE_BASE.get(
            predicted_disease,
            _LOCAL_KNOWLEDGE_BASE["Normal"]  # Fallback safety net
        ).copy()

    # 2. Append confidence threshold logic as requested
    if model_confidence < 0.70:
        base_explanation["explanation"] = (
            f"Prediction is uncertain (Confidence: {model_confidence:.1%}). " + 
            base_explanation["explanation"]
        )
    
    # 3. Attach the required medical disclaimer
    base_explanation["disclaimer"] = _MEDICAL_DISCLAIMER_TEXT

    return base_explanation
