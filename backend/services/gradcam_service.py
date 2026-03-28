"""
gradcam_service.py — Grad-CAM explainability for ResNet50 lung classifier.

Implements Gradient-weighted Class Activation Mapping to visualise which
spatial regions of a chest X-ray most influenced the model's prediction.

Pipeline:
    1. Register forward/backward hooks on the target conv layer
    2. Run a forward pass to capture feature activations
    3. Run a backward pass (on the predicted class) to capture gradients
    4. Compute per-channel importance weights via global average pooling of gradients
    5. Produce a weighted combination of activation channels → raw heatmap
    6. Apply ReLU (keep only positive influence) and normalise to [0, 1]
"""

import os
import uuid
import numpy as np
import torch
import torch.nn.functional as activation_funcs
from PIL import Image
import cv2

from backend.utils.image_processing import decode_and_prepare, get_original_image


# Directory where generated heatmap images are stored
HEATMAP_OUTPUT_DIR = "heatmaps"


class GradCAMExtractor:
    """
    Hooks into a specific convolutional layer and extracts Grad-CAM heatmaps.

    Usage:
        extractor = GradCAMExtractor(model, target_layer)
        heatmap_path = extractor.generate(raw_image_bytes)
    """

    def __init__(self, model: torch.nn.Module, target_layer: torch.nn.Module):
        """
        Args:
            model:        The full classifier network.
            target_layer: The specific conv layer to hook (e.g. model.layer4[-1]).
        """
        self._model = model
        self._target_layer = target_layer

        # Storage for hooked tensors (populated during forward/backward)
        self._captured_activations = None
        self._captured_gradients = None

        # Register hooks on the target layer
        self._fwd_hook = target_layer.register_forward_hook(self._store_activations)
        self._bwd_hook = target_layer.register_full_backward_hook(self._store_gradients)

    def _store_activations(self, module, input_tensor, output_tensor):
        """Forward hook — captures the feature map output of the target layer."""
        self._captured_activations = output_tensor.detach()

    def _store_gradients(self, module, grad_input, grad_output):
        """Backward hook — captures the gradient flowing back through the target layer."""
        self._captured_gradients = grad_output[0].detach()

    def _compute_raw_heatmap(self, input_tensor: torch.Tensor, device: torch.device) -> np.ndarray:
        """
        Run forward + backward pass and compute the raw Grad-CAM heatmap.

        Returns:
            2D numpy array (H, W) normalised to [0, 1].
        """
        self._model.eval()

        # Enable gradient computation on the input path
        input_tensor = input_tensor.to(device)
        input_tensor.requires_grad_(True)

        # Forward pass — hooks capture activations
        logits = self._model(input_tensor)

        # Identify the predicted class (highest logit)
        predicted_class_idx = logits.argmax(dim=1).item()

        # Backward pass on the predicted class score — hooks capture gradients
        self._model.zero_grad()
        class_score = logits[0, predicted_class_idx]
        class_score.backward()

        # ── Grad-CAM computation ──
        # Global average pool the gradients to get per-channel importance weights
        # Shape: gradients [1, C, H, W] → weights [C]
        channel_weights = self._captured_gradients.mean(dim=[2, 3]).squeeze(0)

        # Weighted combination of activation channels
        # activations shape: [1, C, H, W] → squeeze to [C, H, W]
        activations = self._captured_activations.squeeze(0)

        # Multiply each channel by its weight and sum across channels
        # Result shape: [H, W]
        weighted_sum = torch.zeros(activations.shape[1:], device=device)
        for ch_idx in range(activations.shape[0]):
            weighted_sum += channel_weights[ch_idx] * activations[ch_idx]

        # ReLU — only keep regions with positive influence on the prediction
        raw_cam = torch.relu(weighted_sum)

        # Normalise to [0, 1] range
        cam_min, cam_max = raw_cam.min(), raw_cam.max()
        if cam_max - cam_min > 1e-8:
            normalised_cam = (raw_cam - cam_min) / (cam_max - cam_min)
        else:
            normalised_cam = torch.zeros_like(raw_cam)

        return normalised_cam.cpu().numpy()

    def generate(
        self,
        raw_image_bytes: bytes,
        device: torch.device,
        overlay_intensity: float = 0.45,
    ) -> dict:
        """
        Generate a Grad-CAM heatmap overlay for the given image.

        Steps:
            1. Preprocess the image into a model-ready tensor
            2. Compute the raw Grad-CAM heatmap
            3. Upscale the heatmap to match the original image dimensions
            4. Apply a colourmap (JET) for visual contrast
            5. Blend the coloured heatmap with the original image
            6. Save the overlay to disk

        Args:
            raw_image_bytes:   Raw bytes of the uploaded image.
            device:            Compute device (cpu/cuda).
            overlay_intensity: Blending weight for the heatmap (0=invisible, 1=opaque).

        Returns:
            dict with:
                "heatmap_path"   — relative path to the saved overlay image
                "heatmap_id"     — unique identifier for this heatmap
        """
        # Prepare model input tensor
        input_tensor = decode_and_prepare(raw_image_bytes)

        # Compute raw heatmap (small resolution, e.g. 7×7 for ResNet layer4)
        raw_cam = self._compute_raw_heatmap(input_tensor, device)

        # Load the original image for overlay
        original_pil = get_original_image(raw_image_bytes)
        original_np = np.array(original_pil)
        img_height, img_width = original_np.shape[:2]

        # Upscale heatmap to match original image dimensions
        cam_resized = cv2.resize(raw_cam, (img_width, img_height), interpolation=cv2.INTER_CUBIC)

        # Convert to uint8 range for colourmap application
        cam_uint8 = np.uint8(255 * cam_resized)

        # Apply JET colourmap — produces high-contrast red/yellow/blue visualisation
        coloured_heatmap = cv2.applyColorMap(cam_uint8, cv2.COLORMAP_JET)
        # OpenCV uses BGR; convert to RGB for PIL compatibility
        coloured_heatmap_rgb = cv2.cvtColor(coloured_heatmap, cv2.COLOR_BGR2RGB)

        # Blend the heatmap overlay with the original image
        blended = np.uint8(
            (1.0 - overlay_intensity) * original_np + overlay_intensity * coloured_heatmap_rgb
        )

        # Save the overlay image
        os.makedirs(HEATMAP_OUTPUT_DIR, exist_ok=True)
        heatmap_id = uuid.uuid4().hex[:12]
        filename = f"gradcam_{heatmap_id}.png"
        save_path = os.path.join(HEATMAP_OUTPUT_DIR, filename)

        overlay_image = Image.fromarray(blended)
        overlay_image.save(save_path, format="PNG")

        return {
            "heatmap_path": save_path,
            "heatmap_id": heatmap_id,
        }

    def detach_hooks(self):
        """Remove the forward/backward hooks to free memory."""
        self._fwd_hook.remove()
        self._bwd_hook.remove()


def build_gradcam_extractor(model: torch.nn.Module) -> GradCAMExtractor:
    """
    Factory function that creates a GradCAMExtractor targeting
    the last convolutional block of a ResNet50 (layer4[-1]).

    This is the highest-resolution feature map before the global
    average pool, giving the best spatial localisation.

    Args:
        model: The ResNet50-based lung classifier.

    Returns:
        GradCAMExtractor instance ready to generate heatmaps.
    """
    # ResNet50 architecture: layer4 is the final residual block group,
    # and its last sub-block (index -1) contains the deepest conv features.
    last_conv_block = model.layer4[-1]
    return GradCAMExtractor(model, last_conv_block)
