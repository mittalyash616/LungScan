"""
image_processing.py — Transforms raw uploaded images into model-ready tensors.

Handles:
  - Validating that uploaded bytes represent a genuine image
  - Converting to RGB (handles grayscale / RGBA edge cases)
  - Applying the same normalisation pipeline used during training
"""

import io
from PIL import Image, UnidentifiedImageError
import torch
from torchvision import transforms

# Must match the training pipeline's normalisation (ImageNet statistics)
_CHANNEL_MEANS = [0.485, 0.456, 0.406]
_CHANNEL_STDS = [0.229, 0.224, 0.225]
_INPUT_RESOLUTION = 224


# Deterministic inference transform — no augmentation, just resize + normalise
_inference_pipeline = transforms.Compose([
    transforms.Resize((_INPUT_RESOLUTION, _INPUT_RESOLUTION)),
    transforms.ToTensor(),
    transforms.Normalize(mean=_CHANNEL_MEANS, std=_CHANNEL_STDS),
])


class InvalidImageError(Exception):
    """Raised when the uploaded file cannot be decoded as a valid image."""
    pass


def decode_and_prepare(raw_bytes: bytes) -> torch.Tensor:
    """
    Convert raw image bytes into a normalised 4D tensor (batch_size=1).

    Steps:
        1. Attempt to open the byte stream as a PIL Image
        2. Convert to RGB (handles grayscale X-rays and RGBA screenshots)
        3. Apply resize + ImageNet normalisation
        4. Add batch dimension → shape [1, 3, 224, 224]

    Args:
        raw_bytes: Raw file content from the upload.

    Returns:
        torch.Tensor of shape [1, 3, 224, 224], float32.

    Raises:
        InvalidImageError: If the bytes cannot be interpreted as an image.
    """
    try:
        pil_image = Image.open(io.BytesIO(raw_bytes))
        pil_image.verify()  # Check the image header is intact
        # Re-open after verify() since verify() can leave the file cursor exhausted
        pil_image = Image.open(io.BytesIO(raw_bytes))
    except (UnidentifiedImageError, OSError, SyntaxError) as exc:
        raise InvalidImageError(
            f"Uploaded file is not a valid image. Details: {exc}"
        )

    # Ensure 3-channel RGB regardless of source format
    rgb_image = pil_image.convert("RGB")

    # Apply the deterministic inference transform and insert batch dimension
    tensor = _inference_pipeline(rgb_image).unsqueeze(0)
    return tensor


def get_original_image(raw_bytes: bytes) -> Image.Image:
    """
    Return the original PIL image (RGB) for downstream use (e.g. Grad-CAM overlay).

    Args:
        raw_bytes: Raw file content.

    Returns:
        PIL.Image.Image in RGB mode.

    Raises:
        InvalidImageError: If bytes are not a valid image.
    """
    try:
        pil_image = Image.open(io.BytesIO(raw_bytes))
        return pil_image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise InvalidImageError(f"Cannot decode image: {exc}")
