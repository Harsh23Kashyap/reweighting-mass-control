import json
import os
import subprocess
import sys

import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import l2rw  # noqa: E402
import run  # noqa: E402

from prt import integrity  # noqa: E402


def test_mnist_sha256():
    for name, digest in l2rw.MNIST_SHA256.items():
        assert integrity.sha256_file(os.path.join(l2rw.MNIST_DIR, name)) == digest


def test_split_counts_at_995():
    s = l2rw.imbalance_split(l2rw.load_mnist(), 0.995, l2rw.upstream_seed(0))
    ytr = s["train"][1]
    assert len(ytr) == 4990 and int((ytr == 0).sum()) == 20
    assert int(s["val"][1].sum()) == 5 and len(s["val"][1]) == 10
    assert len(s["test"][1]) == 500 and int(s["test"][1].sum()) == 250


def test_massmatch_ratio():
    y = torch.tensor([0.0, 1.0, 1.0, 1.0])
    w = l2rw.massmatch_weights(y, 6.0)
    assert torch.isclose(w.sum(), torch.tensor(1.0))
    assert torch.isclose(w[0] / w[1], torch.tensor(6.0))


def test_l2rw_weights_normalised_and_nonnegative():
    torch.manual_seed(0)
    m = l2rw.LeNet()
    x, y = torch.rand(8, 784), torch.tensor([0.0, 1, 1, 1, 1, 1, 1, 1])
    w = l2rw.l2rw_weights(m, x, y, torch.rand(4, 784), torch.tensor([0.0, 1, 0, 1]))
    assert (w >= 0).all()
    assert torch.isclose(w.sum(), torch.tensor(1.0)) or w.sum() == 0


def test_eval_plan_order():
    p = run.plan("eval")
    assert len(p) == 21 and p[:3] == [(0, "ours"), (0, "baseline"), (0, "massmatch")]


def test_train_one_refuses_overwrite(tmp_path):
    out = tmp_path / "r.json"
    out.write_text("{}")
    proc = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "train_one.py"), "--method", "baseline",
                           "--trial", "0", "--out", str(out), "--steps", "1"], capture_output=True, text=True)
    assert proc.returncode != 0 and "refusing to overwrite" in proc.stderr
    assert json.loads(out.read_text()) == {}


def test_eval_refuses_when_seal_broken(monkeypatch):
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit, match="seal check failed"):
        run.main(["--cohort", "eval"])
