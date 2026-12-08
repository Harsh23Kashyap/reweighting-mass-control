"""Train one (method, trial) at the 99.5% majority setting and write its result JSON.

Refuses to overwrite: the output path is opened in exclusive mode.
"""
import argparse
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import l2rw  # noqa: E402
import torch  # noqa: E402

POS_RATIO = 0.995


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--method", required=True, choices=l2rw.METHODS)
    ap.add_argument("--trial", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--steps", type=int, default=None)
    ap.add_argument("--ratio", type=float, default=None)
    ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(argv)
    torch.set_num_threads(a.threads)
    if os.path.exists(a.out):
        raise SystemExit(f"refusing to overwrite {a.out}")
    seed = l2rw.upstream_seed(a.trial)
    split = l2rw.imbalance_split(l2rw.load_mnist(), POS_RATIO, seed)
    t0 = time.time()
    res = l2rw.train(split, a.method, seed, steps=a.steps, ratio=a.ratio)
    res.update({"trial": a.trial, "pos_ratio": POS_RATIO, "seconds": round(time.time() - t0, 1)})
    with open(a.out, "x") as f:
        json.dump(res, f)
    print(json.dumps({k: res[k] for k in ("method", "trial", "test_error", "seconds")}))


if __name__ == "__main__":
    main()
