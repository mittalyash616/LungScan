"""
report_service.py — Module 5: Automated Medical Report Generator.

Uses ReportLab to dynamically build a heavily formatted, professional PDF
containing the model's prediction, the AI explanation layer, and the visual
Grad-CAM heatmap evidence.
"""

import os
import uuid
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, HRFlowable

REPORT_OUTPUT_DIR = "reports"


def generate_medical_report(prediction_data: dict) -> str:
    """
    Build a PDF Medical Report outlining the lung disease prediction results.

    Args:
        prediction_data: The fully assembled API response dict containing:
                         disease, confidence, status, heatmap_path,
                         explanation, symptoms, precautions, next_steps, disclaimer.

    Returns:
        The relative file path to the generated PDF report.
    """
    os.makedirs(REPORT_OUTPUT_DIR, exist_ok=True)
    report_id = uuid.uuid4().hex[:12]
    filename = f"report_{report_id}.pdf"
    filepath = os.path.join(REPORT_OUTPUT_DIR, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=letter,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        "TitleStyle",
        parent=styles["Heading1"],
        fontSize=24,
        spaceAfter=15,
        textColor=colors.HexColor("#1A202C"),
        alignment=1,  # Center
    )
    
    h2_style = ParagraphStyle(
        "H2Style",
        parent=styles["Heading2"],
        fontSize=14,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.HexColor("#2C5282"),
    )

    body_style = styles["Normal"]
    body_style.fontSize = 11
    body_style.leading = 14

    # Timestamp
    timestamp_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    timestamp_style = ParagraphStyle(
        "Timestamp",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.gray,
        alignment=2,  # Right align
    )

    # Highlighting confidence text
    conf_color = "red" if prediction_data["status"] == "UNCERTAIN" else "green"
    status_color = "red" if prediction_data["status"] == "UNCERTAIN" else "green"

    # -- Assemble Document Elements --
    story = []

    # Header
    story.append(Paragraph(timestamp_str, timestamp_style))
    story.append(Paragraph("AI MEDICAL REPORT", title_style))
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0"), thickness=2, spaceAfter=20))

    # Summary Section
    story.append(Paragraph(f"<b>Disease Detected:</b> {prediction_data['disease']}", body_style))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        f"<b>Confidence Score:</b> <font color='{conf_color}'>{prediction_data['confidence']:.1%}</font>", 
        body_style
    ))
    story.append(Spacer(1, 5))
    story.append(Paragraph(
        f"<b>Reliability Status:</b> <font color='{status_color}'><b>{prediction_data['status']}</b></font>", 
        body_style
    ))
    story.append(Spacer(1, 20))

    # AI Explanation
    story.append(Paragraph("Clinical Explanation", h2_style))
    story.append(Paragraph(prediction_data["explanation"], body_style))
    story.append(Spacer(1, 10))

    # Symptoms
    story.append(Paragraph("Associated Symptoms", h2_style))
    for symptom in prediction_data["symptoms"]:
        story.append(Paragraph(f"• {symptom}", body_style))
    story.append(Spacer(1, 10))

    # Precautions & Next Steps
    story.append(Paragraph("Recommended Precautions & Next Steps", h2_style))
    for precaution in prediction_data["precautions"]:
        story.append(Paragraph(f"• {precaution}", body_style))
    for step in prediction_data["next_steps"]:
        story.append(Paragraph(f"• {step}", body_style))
    story.append(Spacer(1, 20))

    # Doctor's Clinical Notes
    if prediction_data.get("clinical_notes"):
        story.append(Paragraph("Physician's Clinical Notes", h2_style))
        # Handle newlines in notes by splitting into multiple paragraphs
        for note_paragraph in prediction_data["clinical_notes"].split('\n'):
            if note_paragraph.strip():
                story.append(Paragraph(note_paragraph.strip(), body_style))
        story.append(Spacer(1, 20))

    # Heatmap Image
    if "heatmap_path" in prediction_data and os.path.exists(prediction_data["heatmap_path"]):
        story.append(Paragraph("Grad-CAM Visual Evidence (Attention Map)", h2_style))
        story.append(Spacer(1, 5))
        # Add image, keeping aspect ratio while fitting into a max width of 5 inches
        img = Image(prediction_data["heatmap_path"])
        img.drawWidth = 5 * inch
        img.drawHeight = 5 * inch * (img.imageHeight / img.imageWidth)
        story.append(img)
        story.append(Spacer(1, 20))

    # Footer Disclaimer
    story.append(HRFlowable(width="100%", color=colors.HexColor("#E2E8F0"), thickness=1, spaceAfter=10))
    disclaimer_style = ParagraphStyle(
        "Disclaimer",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.red,
        alignment=1,  # Center
        fontName="Helvetica-Bold",
    )
    story.append(Paragraph(f"DISCLAIMER: {prediction_data['disclaimer']}", disclaimer_style))

    # Build the PDF
    doc.build(story)

    return filepath
