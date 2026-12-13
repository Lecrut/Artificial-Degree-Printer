"""Provides a pure-PyTorch multi-class logistic regression model with local training and evaluation utilities for use in federated learning experiments."""
import torch
from typing import Optional

class LogisticRegressionModel:
    """A multi-class logistic regression model built with PyTorch, supporting local training on client data and accuracy evaluation."""
    model: torch.nn.Module

    def __init__(self, n_features: int, n_classes: int) -> None:
        """Initializes the logistic regression model with a PyTorch linear layer (input dimension n_features, output dimension n_classes) and stores the model as self.model. Parameters are randomly initialized using PyTorch's default initializer. The model has no hidden layers."""
        self.model: torch.nn.Module = torch.nn.Linear(n_features, n_classes)

    def train_local(self, X: torch.Tensor, y: torch.Tensor, epochs: int, lr: float, seed: int) -> dict:
        """Trains the model locally on client-provided data tensors X (shape [n_local, n_features]) and y (shape [n_local,]) for the specified number of epochs using cross-entropy loss and an optimizer (e.g., SGD or Adam) with the given learning rate. Seeds torch's RNG with the provided seed for reproducibility; two calls with the same seed, model state, X, y, epochs, and lr produce identical result. Returns a dict with keys: 'weights' (dict mapping parameter names such as 'weight' and 'bias' to their corresponding torch.Tensor values after training), and 'n_samples' (int equal to X.shape[0]). The 'weights' dict is suitable for use as client_weights in aggregation functions."""
        torch.manual_seed(seed)
        optimizer = torch.optim.SGD(self.model.parameters(), lr=lr)
        loss_fn = torch.nn.CrossEntropyLoss()
        self.model.train()
        for _ in range(epochs):
            optimizer.zero_grad()
            logits = self.model(X)
            loss = loss_fn(logits, y)
            loss.backward()
            optimizer.step()
        self.model.eval()
        weights: dict[str, torch.Tensor] = {name: param.detach().clone() for name, param in self.model.named_parameters()}
        return {'weights': weights, 'n_samples': X.shape[0]}

    def evaluate(self, X: torch.Tensor, y: torch.Tensor) -> float:
        """Evaluates the current model on the provided data by computing classification accuracy: the fraction of samples in X (shape [n_samples, n_features]) whose predicted class (argmax of model output logits) matches the true label in y (shape [n_samples,]). Returns a float in [0.0, 1.0]. Does not modify model parameters. If X is empty (n_samples == 0), returns 0.0."""
        if X.shape[0] == 0:
            return 0.0
        with torch.no_grad():
            logits = self.model(X)
            predictions = torch.argmax(logits, dim=1)
        correct = (predictions == y).sum().item()
        return float(correct / X.shape[0])
