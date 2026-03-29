"""
logger.py — CSV-based audit trail for every prediction made by the API.

Each prediction is appended as a row to a CSV file with:
    timestamp, disease, confidence, status

The logger is thread-safe (uses a lock) so concurrent FastAPI requests
don't corrupt the CSV.
"""

import os
import csv
import threading
from datetime import datetime, timezone

# Default path for the audit log — sits alongside model.pt in the project root
_DEFAULT_LOG_PATH = "prediction_audit_log.csv"

# Column headers for the audit CSV
_CSV_COLUMNS = ["timestamp", "user_id", "disease", "confidence", "status", "heatmap", "report"]

# Thread lock to prevent concurrent write collisions
_write_lock = threading.Lock()


def _ensure_log_file_exists(log_path: str) -> None:
    """Create the CSV file with headers if it doesn't already exist."""
    if not os.path.isfile(log_path):
        with open(log_path, mode="w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=_CSV_COLUMNS)
            writer.writeheader()


def record_prediction(
    user_id: str,
    disease: str,
    confidence: float,
    status: str,
    heatmap: str = "",
    report: str = "",
    log_path: str = _DEFAULT_LOG_PATH,
) -> None:
    """
    Append a prediction record to the audit CSV log.

    Args:
        disease:    Predicted disease label.
        confidence: Model confidence score (0.0 – 1.0).
        status:     "CONFIDENT" or "UNCERTAIN".
        heatmap:    URL to the generated heatmap.
        report:     URL to the generated PDF report.
        log_path:   Path to the CSV file (default: prediction_audit_log.csv).
    """
    with _write_lock:
        _ensure_log_file_exists(log_path)

        # Use UTC timestamp for consistency across time zones
        utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        row = {
            "timestamp": utc_now,
            "user_id": user_id,
            "disease": disease,
            "confidence": confidence,
            "status": status,
            "heatmap": heatmap,
            "report": report,
        }

        with open(log_path, mode="a", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=_CSV_COLUMNS)
            writer.writerow(row)
