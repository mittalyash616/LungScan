"""
model_loader.py — Singleton-style model loading service.

Loads the trained ResNet50 lung classifier from a checkpoint file exactly once,
then provides a ready-to-use inference interface. Caching the model avoids
reloading 100MB+ weights on every API request.
"""

import os
import torch
import torch.nn as nn
from training.resnet_classifier import construct_lung_classifier

# Class labels must match the order used by ImageFolder during training.
# ImageFolder sorts alphabetically: Bacterial Pneumonia → Corona Virus Disease → Normal → Tuberculosis → Viral Pneumonia
DISEASE_LABELS = [
    "Bacterial Pneumonia",
    "Corona Virus Disease",
    "Normal",
    "Tuberculosis",
    "Viral Pneumonia"
]

# Cached model reference — loaded once, reused across requests
_cached_classifier: nn.Module | None = None
_active_device: torch.device | None = None


class ModelLoadFailure(Exception):
    """Raised when the model checkpoint cannot be loaded."""
    pass


def _resolve_device() -> torch.device:
    """Pick GPU if available (CUDA or MPS), otherwise fall back to CPU."""
    if torch.cuda.is_available():
        return torch.device("cuda")
    elif torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def load_classifier(checkpoint_path: str = "model.pt") -> tuple[nn.Module, torch.device]:
    """
    Load the lung classifier from a saved checkpoint.

    Uses a module-level cache so the model is only loaded once.
    Subsequent calls return the cached instance immediately.

    Args:
        checkpoint_path: Path to the saved model.pt file.

    Returns:
        (model, device) — The classifier in eval mode and the active device.

    Raises:
        ModelLoadFailure: If the checkpoint file is missing or corrupted.
    """
    global _cached_classifier, _active_device

    if _cached_classifier is not None:
        return _cached_classifier, _active_device

    if not os.path.isfile(checkpoint_path):
        raise ModelLoadFailure(
            f"Model checkpoint not found at '{checkpoint_path}'. "
            f"Run training first or place model.pt in the project root."
        )

    _active_device = _resolve_device()

    try:
        # Reconstruct the architecture, then load trained weights
        classifier = construct_lung_classifier(
            num_categories=len(DISEASE_LABELS),
            freeze_backbone=False,  # No freezing needed at inference time
        )
        state_dict = torch.load(checkpoint_path, map_location=_active_device, weights_only=True)
        classifier.load_state_dict(state_dict)
        classifier.to(_active_device)
        classifier.eval()

        _cached_classifier = classifier
        print(f"[ModelLoader] Checkpoint loaded from '{checkpoint_path}' onto {_active_device}")

    except Exception as exc:
        raise ModelLoadFailure(f"Failed to load model checkpoint: {exc}")

    return _cached_classifier, _active_device


def get_disease_labels() -> list[str]:
    """Return the ordered list of disease class labels."""
    return DISEASE_LABELS
