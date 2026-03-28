"""
evaluation.py — Post-training evaluation utilities for the lung classifier.

Provides:
  - evaluate_model(): Run inference on a test set, print confusion matrix,
                      class-wise accuracy, precision, recall, and F1 score.
"""

import torch
import torch.nn as nn
import numpy as np
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    accuracy_score,
)


def _collect_predictions(
    model: nn.Module,
    test_loader: torch.utils.data.DataLoader,
    device: torch.device,
) -> tuple:
    """
    Run the model over the entire test set and collect ground-truth vs predicted labels.

    Returns:
        (all_true_labels, all_predicted_labels) — both as numpy arrays of ints.
    """
    model.eval()
    all_true = []
    all_pred = []

    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device, non_blocking=True)
            logits = model(images)
            _, predicted = torch.max(logits, dim=1)

            all_true.extend(labels.cpu().numpy())
            all_pred.extend(predicted.cpu().numpy())

    return np.array(all_true), np.array(all_pred)


def _render_confusion_matrix(cm: np.ndarray, class_names: list) -> None:
    """
    Print a nicely formatted confusion matrix to the console.

    Rows = actual classes, Columns = predicted classes.
    """
    # Header row with class names
    col_width = max(len(name) for name in class_names) + 2
    header = " " * (col_width + 4) + "".join(name.center(col_width) for name in class_names)
    separator = "-" * len(header)

    print("\n" + separator)
    print("  CONFUSION MATRIX  (rows=actual, cols=predicted)")
    print(separator)
    print(header)
    print(separator)

    for row_idx, row_name in enumerate(class_names):
        row_values = "".join(str(cm[row_idx, col]).center(col_width) for col in range(len(class_names)))
        print(f"  {row_name:<{col_width}}{row_values}")

    print(separator)


def _compute_classwise_accuracy(cm: np.ndarray, class_names: list) -> dict:
    """
    Compute per-class accuracy from the confusion matrix diagonal.

    Returns dict mapping class_name → accuracy percentage.
    """
    per_class = {}
    for idx, name in enumerate(class_names):
        total_in_class = cm[idx].sum()
        if total_in_class > 0:
            per_class[name] = (cm[idx, idx] / total_in_class) * 100.0
        else:
            per_class[name] = 0.0
    return per_class


def evaluate_model(
    model: nn.Module,
    test_loader: torch.utils.data.DataLoader,
    class_names: list,
    device: torch.device = None,
) -> dict:
    """
    Evaluate the trained model on the test set.

    Prints:
      - Overall test accuracy
      - Confusion matrix
      - Class-wise accuracy
      - Full classification report (precision, recall, F1 per class)

    Args:
        model:       Trained classifier network.
        test_loader: DataLoader for the test split.
        class_names: Ordered list of class label strings.
        device:      Compute device (auto-detected if None).

    Returns:
        dict with keys:
            "overall_accuracy"  — float (0-100)
            "classwise_accuracy" — dict {class_name: float}
            "confusion_matrix"  — numpy 2D array
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)

    # Gather predictions across the full test set
    true_labels, predicted_labels = _collect_predictions(model, test_loader, device)

    # Overall accuracy
    overall_acc = accuracy_score(true_labels, predicted_labels) * 100.0
    print(f"\n[Test Evaluation] Overall Accuracy: {overall_acc:.2f}%")

    # Confusion matrix
    cm = confusion_matrix(true_labels, predicted_labels)
    _render_confusion_matrix(cm, class_names)

    # Per-class accuracy
    classwise_acc = _compute_classwise_accuracy(cm, class_names)
    print("\n  Class-wise Accuracy:")
    for class_name, acc in classwise_acc.items():
        bar = "█" * int(acc // 5) + "░" * (20 - int(acc // 5))
        print(f"    {class_name:<16} {bar} {acc:.2f}%")

    # Detailed classification report (precision, recall, F1)
    print("\n  Detailed Classification Report:")
    report = classification_report(
        true_labels, predicted_labels, target_names=class_names, digits=4
    )
    print(report)

    return {
        "overall_accuracy": overall_acc,
        "classwise_accuracy": classwise_acc,
        "confusion_matrix": cm,
    }
