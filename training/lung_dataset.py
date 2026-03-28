"""
lung_dataset.py — Data loading and augmentation utilities for chest X-ray classification.

Handles:
  - Building separate transform pipelines for training vs. inference
  - Assembling PyTorch DataLoaders from an ImageFolder-structured dataset
  - Exposing discovered class labels for downstream use
"""

import os
from torchvision import datasets, transforms
from torch.utils.data import DataLoader


# ImageNet channel-wise statistics used to normalize pretrained backbone inputs
_IMAGENET_CHANNEL_MEANS = [0.485, 0.456, 0.406]
_IMAGENET_CHANNEL_STDS = [0.229, 0.224, 0.225]

# Standard spatial resolution expected by ResNet family models
_SPATIAL_DIM = 224


def build_image_transforms(augment: bool = False) -> transforms.Compose:
    """
    Construct a torchvision transform pipeline.

    When `augment=True` (training), applies random flips, slight rotation,
    and colour jitter to reduce overfitting on small medical datasets.
    When `augment=False` (val/test), applies only deterministic resize + norm.

    Returns:
        transforms.Compose — ready-to-use transform pipeline
    """
    shared_tail = [
        transforms.Resize((_SPATIAL_DIM, _SPATIAL_DIM)),
        transforms.ToTensor(),
        transforms.Normalize(mean=_IMAGENET_CHANNEL_MEANS, std=_IMAGENET_CHANNEL_STDS),
    ]

    if augment:
        augmentation_head = [
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(degrees=12),
            transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.1),
        ]
        return transforms.Compose(augmentation_head + shared_tail)

    return transforms.Compose(shared_tail)


def assemble_dataloaders(
    dataset_root: str,
    batch_size: int = 32,
    num_workers: int = 2,
) -> dict:
    """
    Build DataLoaders for train, val, and test splits from an ImageFolder directory.

    Expected structure:
        dataset_root/
            train/  (pneumonia/ tuberculosis/ covid/ normal/)
            val/    (same subfolders)
            test/   (same subfolders)

    Args:
        dataset_root: Path to the top-level dataset directory.
        batch_size:   Batch size for all loaders.
        num_workers:  Parallel workers for data prefetching.

    Returns:
        dict with keys:
            "loaders"     — {"train": DataLoader, "val": DataLoader, "test": DataLoader}
            "class_names" — list of class label strings in index order
            "split_sizes" — {"train": int, "val": int, "test": int}
    """

    split_configs = {
        "train": {"augment": True, "shuffle": True},
        "val":   {"augment": False, "shuffle": False},
        "test":  {"augment": False, "shuffle": False},
    }

    loaders = {}
    split_sizes = {}
    discovered_classes = None

    for split_name, cfg in split_configs.items():
        split_dir = os.path.join(dataset_root, split_name)
        if not os.path.isdir(split_dir):
            raise FileNotFoundError(
                f"Expected split directory not found: {split_dir}. "
                f"Make sure your dataset has train/, val/, and test/ folders."
            )

        tfm = build_image_transforms(augment=cfg["augment"])
        folder_dataset = datasets.ImageFolder(root=split_dir, transform=tfm)

        # Verify that all splits share the same class ordering
        if discovered_classes is None:
            discovered_classes = folder_dataset.classes
        elif folder_dataset.classes != discovered_classes:
            raise ValueError(
                f"Class mismatch between splits. "
                f"Train classes: {discovered_classes}, {split_name} classes: {folder_dataset.classes}"
            )

        loaders[split_name] = DataLoader(
            folder_dataset,
            batch_size=batch_size,
            shuffle=cfg["shuffle"],
            num_workers=num_workers,
            pin_memory=True,
        )
        split_sizes[split_name] = len(folder_dataset)

    print(f"[Dataset] Classes discovered: {discovered_classes}")
    for split, size in split_sizes.items():
        print(f"  {split}: {size} images")

    return {
        "loaders": loaders,
        "class_names": discovered_classes,
        "split_sizes": split_sizes,
    }
