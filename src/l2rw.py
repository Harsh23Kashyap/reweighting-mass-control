"""PyTorch reimplementation of the MNIST 4-vs-9 class-imbalance experiment from
Ren et al., "Learning to Reweight Examples for Robust Deep Learning" (ICML 2018).

Written fresh from the paper (Section 3, Algorithm 1, Section 4.1); settings follow
the authors' released configuration where it differs from the paper text, as listed
in BASELINE_FIDELITY.md.
"""
import gzip
import os

import numpy as np
import torch
import torch.nn.functional as F
from torch.func import functional_call

MNIST_DIR = os.environ.get(
    "L2RW_MNIST_DIR", "../../cache/datasets/mnist")
MNIST_SHA256 = {
    "train-images-idx3-ubyte.gz": "440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609",
    "train-labels-idx1-ubyte.gz": "3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c",
    "t10k-images-idx3-ubyte.gz": "8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6",
    "t10k-labels-idx1-ubyte.gz": "f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6",
}
METHODS = ("baseline", "ours", "massmatch")


def _idx(path, offset):
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), dtype=np.uint8, offset=offset)


def load_mnist(root=MNIST_DIR):
    xtr = _idx(os.path.join(root, "train-images-idx3-ubyte.gz"), 16).reshape(-1, 784)
    ytr = _idx(os.path.join(root, "train-labels-idx1-ubyte.gz"), 8)
    xte = _idx(os.path.join(root, "t10k-images-idx3-ubyte.gz"), 16).reshape(-1, 784)
    yte = _idx(os.path.join(root, "t10k-labels-idx1-ubyte.gz"), 8)
    return xtr.astype(np.float32) / 255.0, ytr, xte.astype(np.float32) / 255.0, yte


def upstream_seed(trial):
    return (trial * 123456789) % 100000


def imbalance_split(mnist, pos_ratio, seed, ntrain=5000, nval=10, ntest=500, c0=4, c1=9):
    """Same draw order and counts as get_imbalance_dataset in the released code.

    The released code takes the first 250 test images of class 4 without shuffling;
    that is kept so the test cohort matches theirs.
    """
    xtr, ytr, xte, yte = mnist
    rnd = np.random.RandomState(seed)
    ratio = 1 - pos_ratio
    x0, xt0 = xtr[ytr == c0], xte[yte == c0]
    idx = np.arange(len(x0)); rnd.shuffle(idx); x0 = x0[idx]
    nv0 = int(np.floor(nval * 0.5)); nt0 = int(np.floor(ntrain * ratio)) - nv0
    xv0, x0 = x0[:nv0], x0[nv0:nv0 + nt0]
    idx = np.arange(len(xt0)); rnd.shuffle(idx)
    xt0 = xt0[:int(np.floor(ntest * 0.5))]
    x1, xt1 = xtr[ytr == c1], xte[yte == c1]
    idx = np.arange(len(x1)); rnd.shuffle(idx); x1 = x1[idx]
    nv1 = int(np.floor(nval * 0.5)); nt1 = int(np.floor(ntrain * (1 - ratio))) - nv1
    xv1, x1 = x1[:nv1], x1[nv1:nv1 + nt1]
    idx = np.arange(len(xt1)); rnd.shuffle(idx); xt1 = xt1[idx][:int(np.floor(ntest * 0.5))]
    out = {}
    for name, a, b in (("train", x0, x1), ("val", xv0, xv1), ("test", xt0, xt1)):
        x = np.concatenate([a, b]); y = np.concatenate([np.zeros(len(a)), np.ones(len(b))]).astype(np.float32)
        idx = np.arange(len(x)); rnd.shuffle(idx)
        out[name] = (torch.from_numpy(x[idx].copy()), torch.from_numpy(y[idx].copy()))
    return out


class LeNet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.c1 = torch.nn.Conv2d(1, 16, 5, padding=2)
        self.c2 = torch.nn.Conv2d(16, 32, 5, padding=2)
        self.c3 = torch.nn.Conv2d(32, 64, 5, padding=2)
        self.f4 = torch.nn.Linear(1024, 100)
        self.f5 = torch.nn.Linear(100, 1)
        for m in self.modules():
            if isinstance(m, (torch.nn.Conv2d, torch.nn.Linear)):
                torch.nn.init.trunc_normal_(m.weight, std=0.1, a=-0.2, b=0.2)
                torch.nn.init.zeros_(m.bias)

    def forward(self, x):
        h = x.view(-1, 1, 28, 28)
        for c in (self.c1, self.c2, self.c3):
            h = F.relu(F.max_pool2d(c(h), 3, 2, padding=1))
        return self.f5(F.relu(self.f4(h.flatten(1)))).squeeze(-1)


def weighted_loss(logits, y, w):
    return (F.binary_cross_entropy_with_logits(logits, y, reduction="none") * w).sum()


def l2rw_weights(model, x, y, xv, yv):
    """Algorithm 1 lines 4 to 11: one lookahead step (step size 1, as released) and the
    rectified, normalised negative gradient of the clean loss with respect to eps."""
    params = dict(model.named_parameters())
    eps = torch.zeros(len(y), requires_grad=True)
    loss = weighted_loss(functional_call(model, params, (x,)), y, eps)
    grads = torch.autograd.grad(loss, list(params.values()), create_graph=True)
    new = {k: p - g for (k, p), g in zip(params.items(), grads)}
    vloss = F.binary_cross_entropy_with_logits(functional_call(model, new, (xv,)), yv)
    geps = torch.autograd.grad(vloss, eps)[0]
    w = torch.clamp(-geps, min=0.0)
    s = w.sum()
    return (w / (s + (s == 0).float())).detach()


def massmatch_weights(y, ratio):
    """Static weights: each minority example (label 0) gets `ratio` times the weight of a
    majority example, normalised to sum 1 within the batch."""
    w = torch.where(y == 0, torch.full_like(y, ratio), torch.ones_like(y))
    return w / w.sum()


class Batcher:
    """Epoch-wise shuffled mini-batches, like the TF DataSet.next_batch used upstream."""

    def __init__(self, x, y, bsize, gen):
        self.x, self.y, self.b, self.g = x, y, bsize, gen
        self.order, self.pos = torch.randperm(len(y), generator=gen), 0

    def next(self):
        if self.pos + self.b > len(self.y):
            self.order, self.pos = torch.randperm(len(self.y), generator=self.g), 0
        i = self.order[self.pos:self.pos + self.b]
        self.pos += self.b
        return self.x[i], self.y[i]


def correct(model, x, y):
    with torch.no_grad():
        return ((torch.sigmoid(model(x)) > 0.5).float() == y).int()


def accuracy(model, x, y):
    return correct(model, x, y).float().mean().item()


def train(split, method, seed, steps=None, lr=1e-3, bsize=100, ratio=None, log=None):
    if method not in METHODS:
        raise ValueError(method)
    if method == "massmatch" and ratio is None:
        raise ValueError("massmatch needs ratio")
    if steps is None:
        steps = 4000 if method == "ours" else 8000
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    model = LeNet()
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9)
    tr = Batcher(*split["train"], bsize, gen)
    xv, yv = split["val"]
    w_min, n_min, w_maj, n_maj, minority_batches = 0.0, 0, 0.0, 0, 0
    for step in range(steps):
        for g in opt.param_groups:
            g["lr"] = lr / 2.0 if step > steps // 2 else lr
        x, y = tr.next()
        if method == "ours":
            w = l2rw_weights(model, x, y, xv, yv)
        elif method == "massmatch":
            w = massmatch_weights(y, ratio)
        else:
            w = torch.full_like(y, 1.0 / len(y))
        k = int((y == 0).sum())
        minority_batches += k > 0
        w_min += float(w[y == 0].sum()); n_min += k
        w_maj += float(w[y == 1].sum()); n_maj += len(y) - k
        opt.zero_grad()
        weighted_loss(model(x), y, w).backward()
        opt.step()
        if log is not None and (step + 1) % 1000 == 0:
            log({"step": step + 1, "test_acc": accuracy(model, *split["test"])})
    return {
        "method": method, "seed": seed, "steps": steps,
        "test_error": 1.0 - accuracy(model, *split["test"]),
        "train_acc": accuracy(model, *split["train"]),
        "test_pred_correct": correct(model, *split["test"]).tolist(),
        # pooled over all steps: mean weight per minority example over mean weight per majority example
        "minority_to_majority_weight_ratio": (w_min / n_min) / (w_maj / n_maj) if n_min and w_maj > 0 else None,
        "batches_with_minority": minority_batches,
    }
