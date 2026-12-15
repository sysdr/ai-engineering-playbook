"""The same network in PyTorch, for comparison. Needs `uv sync --extra torch` (a large download).

Nothing in the lab or the tests depends on this file; it shows which lines PyTorch writes for you."""

from __future__ import annotations


# --8<-- [start:torch]
def train_torch(train_xy, val_xy, epochs: int = 60, lr: float = 0.1, batch: int = 32):
    import torch
    from torch import nn

    torch.manual_seed(0)
    X, y = (torch.tensor(a) for a in train_xy)
    Xv, yv = (torch.tensor(a) for a in val_xy)
    X, Xv = X.float(), Xv.float()
    model = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 10))   # (1) init, forward
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    loss_fn = nn.CrossEntropyLoss()                                            # softmax + log loss
    for _ in range(epochs):
        for idx in torch.randperm(len(X)).split(batch):
            opt.zero_grad()
            loss = loss_fn(model(X[idx]), y[idx])
            loss.backward()                                                    # (2) backward, automatic
            opt.step()                                                         # the update step
    with torch.no_grad():
        return float((model(Xv).argmax(1) == yv).float().mean())
# --8<-- [end:torch]
