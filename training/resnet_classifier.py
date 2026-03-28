"""
resnet_classifier.py — ResNet50-based classifier for multi-class lung disease detection.

Loads a pretrained ResNet50 backbone and replaces the final fully-connected head
with a custom classification head tailored for chest X-ray categories.
"""

import torch.nn as nn
from torchvision import models


def _build_classification_head(input_features: int, num_categories: int) -> nn.Sequential:
    """
    Construct a two-layer classification head with dropout regularisation.

    Architecture:  Linear → ReLU → Dropout(0.3) → Linear(num_categories)

    This replaces the default single-linear-layer head of ResNet, adding
    non-linearity and dropout to improve generalisation on small medical datasets.
    """
    return nn.Sequential(
        nn.Linear(input_features, 512),
        nn.ReLU(inplace=True),
        nn.Dropout(p=0.3),
        nn.Linear(512, num_categories),
    )


def construct_lung_classifier(
    num_categories: int = 4,
    freeze_backbone: bool = True,
) -> nn.Module:
    """
    Build a lung disease classifier on top of a pretrained ResNet50.

    Args:
        num_categories:  Number of output classes (default 4:
                         Pneumonia, Tuberculosis, COVID-19, Normal).
        freeze_backbone: If True, freeze all convolutional layers so only the
                         classification head is trained. Useful for small datasets.

    Returns:
        nn.Module — Modified ResNet50 ready for fine-tuning.
    """
    # Load ResNet50 with pretrained ImageNet weights
    backbone = models.resnet50(weights=models.ResNet50_Weights.IMAGENET1K_V2)

    # Optionally freeze every layer in the feature extractor
    if freeze_backbone:
        for param in backbone.parameters():
            param.requires_grad = False
        print("[Model] Backbone layers frozen — only classification head will train.")

    # Capture the dimensionality of the original FC input
    original_fc_input_dim = backbone.fc.in_features

    # Swap the default head with our custom classification head
    backbone.fc = _build_classification_head(original_fc_input_dim, num_categories)

    # The new head's parameters are unfrozen by default (requires_grad=True),
    # so they will always be trainable regardless of freeze_backbone setting.

    total_params = sum(p.numel() for p in backbone.parameters())
    trainable_params = sum(p.numel() for p in backbone.parameters() if p.requires_grad)
    print(f"[Model] Total parameters: {total_params:,}")
    print(f"[Model] Trainable parameters: {trainable_params:,}")

    return backbone
