"""
train_engine.py — Training and validation orchestration for the lung classifier.

Provides:
  - run_single_epoch(): Execute one pass of training or validation
  - train_model():      Full training loop with early stopping and checkpointing
"""

import time
import copy
import torch
import torch.nn as nn
import torch.optim as optim


def run_single_epoch(
    model: nn.Module,
    data_loader: torch.utils.data.DataLoader,
    loss_function: nn.Module,
    optimizer: optim.Optimizer,
    device: torch.device,
    is_training: bool,
) -> dict:
    """
    Execute a single epoch of forward (and optionally backward) passes.

    Args:
        model:         The neural network.
        data_loader:   DataLoader for the current split.
        loss_function: Loss criterion (e.g. CrossEntropyLoss).
        optimizer:     Optimizer instance (unused during validation).
        device:        Computation device (cpu / cuda).
        is_training:   If True, compute gradients and update weights.

    Returns:
        dict with "epoch_loss" (float) and "epoch_accuracy" (float, 0-100).
    """
    if is_training:
        model.train()
    else:
        model.eval()

    cumulative_loss = 0.0
    correct_predictions = 0
    total_samples = 0

    # Disable gradient tracking during evaluation for speed + memory savings
    context_manager = torch.enable_grad() if is_training else torch.no_grad()

    with context_manager:
        for batch_images, batch_labels in data_loader:
            batch_images = batch_images.to(device, non_blocking=True)
            batch_labels = batch_labels.to(device, non_blocking=True)

            # Forward pass
            logits = model(batch_images)
            batch_loss = loss_function(logits, batch_labels)

            # Backward pass — only during training
            if is_training:
                optimizer.zero_grad()
                batch_loss.backward()
                optimizer.step()

            # Accumulate metrics
            cumulative_loss += batch_loss.item() * batch_images.size(0)
            _, predicted_classes = torch.max(logits, dim=1)
            correct_predictions += (predicted_classes == batch_labels).sum().item()
            total_samples += batch_images.size(0)

    epoch_loss = cumulative_loss / total_samples
    epoch_accuracy = (correct_predictions / total_samples) * 100.0

    return {"epoch_loss": epoch_loss, "epoch_accuracy": epoch_accuracy}


def train_model(
    model: nn.Module,
    loaders: dict,
    num_epochs: int = 25,
    learning_rate: float = 1e-3,
    device: torch.device = None,
    patience: int = 5,
    checkpoint_path: str = "model.pt",
) -> dict:
    """
    Full training loop with early stopping and best-model checkpointing.

    The best model (by validation accuracy) is saved to `checkpoint_path`.
    Training halts early if validation accuracy doesn't improve for `patience`
    consecutive epochs.

    Args:
        model:           The classifier network.
        loaders:         Dict with "train" and "val" DataLoaders.
        num_epochs:      Maximum training epochs.
        learning_rate:   Initial learning rate for Adam.
        device:          Device to train on (auto-detected if None).
        patience:        Early stopping patience in epochs.
        checkpoint_path: Where to save the best model weights.

    Returns:
        dict containing training history:
            "train_losses", "val_losses", "train_accuracies", "val_accuracies"
    """
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = model.to(device)

    # Only optimise parameters that require gradients (i.e., the unfrozen head)
    trainable_parameters = filter(lambda p: p.requires_grad, model.parameters())
    optimizer = optim.Adam(trainable_parameters, lr=learning_rate)
    loss_function = nn.CrossEntropyLoss()

    # Tracking variables
    best_val_accuracy = 0.0
    best_model_snapshot = copy.deepcopy(model.state_dict())
    epochs_without_improvement = 0

    history = {
        "train_losses": [],
        "val_losses": [],
        "train_accuracies": [],
        "val_accuracies": [],
    }

    print(f"\n{'='*65}")
    print(f"  Training on: {device}")
    print(f"  Epochs: {num_epochs} | LR: {learning_rate} | Patience: {patience}")
    print(f"{'='*65}\n")

    for epoch_idx in range(1, num_epochs + 1):
        epoch_start = time.time()

        # --- Training phase ---
        train_metrics = run_single_epoch(
            model, loaders["train"], loss_function, optimizer, device, is_training=True
        )

        # --- Validation phase ---
        val_metrics = run_single_epoch(
            model, loaders["val"], loss_function, optimizer, device, is_training=False
        )

        elapsed = time.time() - epoch_start

        # Record history
        history["train_losses"].append(train_metrics["epoch_loss"])
        history["val_losses"].append(val_metrics["epoch_loss"])
        history["train_accuracies"].append(train_metrics["epoch_accuracy"])
        history["val_accuracies"].append(val_metrics["epoch_accuracy"])

        # Pretty-print epoch summary
        print(
            f"Epoch [{epoch_idx:>3}/{num_epochs}] "
            f"| Train Loss: {train_metrics['epoch_loss']:.4f}  Acc: {train_metrics['epoch_accuracy']:.2f}% "
            f"| Val Loss: {val_metrics['epoch_loss']:.4f}  Acc: {val_metrics['epoch_accuracy']:.2f}% "
            f"| Time: {elapsed:.1f}s",
            end="",
        )

        # Check if this is the best epoch so far
        if val_metrics["epoch_accuracy"] > best_val_accuracy:
            improvement = val_metrics["epoch_accuracy"] - best_val_accuracy
            best_val_accuracy = val_metrics["epoch_accuracy"]
            best_model_snapshot = copy.deepcopy(model.state_dict())
            torch.save(best_model_snapshot, checkpoint_path)
            epochs_without_improvement = 0
            print(f"  ★ Best (+{improvement:.2f}%)")
        else:
            epochs_without_improvement += 1
            print(f"  (no improvement: {epochs_without_improvement}/{patience})")

        # Early stopping trigger
        if epochs_without_improvement >= patience:
            print(f"\n[Early Stopping] No improvement for {patience} epochs. Stopping training.")
            break

    # Restore the best model weights before returning
    model.load_state_dict(best_model_snapshot)
    print(f"\n[Training Complete] Best validation accuracy: {best_val_accuracy:.2f}%")
    print(f"[Checkpoint] Best model saved to: {checkpoint_path}")

    return history
