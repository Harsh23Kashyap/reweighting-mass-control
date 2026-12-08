"""Copy of scripts/run.py limited to chosen evaluation trials, for a partial clean rerun.
Only change: a --trials argument filters the plan. Original docstring follows.

Run a cohort: for each trial, the reweighted model, the plain baseline, then the
mass-matched static control at the ratio the reweighted model of that trial assigned.

--cohort dev   development slice (trials 100, 101), usable before the seal; baseline and
               reweighted model only.
--cohort eval  evaluation cohort (trials 0 to 6); refuses to start unless the seal holds.
Every call keeps a gzip receipt; progress goes to progress.jsonl; nothing is overwritten.
"""
import argparse
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # validate/ is one level down, same as scripts/
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
COHORTS = {
    "dev": {"trials": [100, 101], "methods": ["ours", "baseline"]},
    "eval": {"trials": list(range(7)), "methods": ["ours", "baseline", "massmatch"]},
}


def plan(cohort):
    c = COHORTS[cohort]
    return [(t, m) for t in c["trials"] for m in c["methods"]]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort", required=True, choices=sorted(COHORTS))
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--trials", type=int, nargs="+", required=True)
    a = ap.parse_args(argv)
    if a.cohort == "eval":
        problems = integrity.check_seal(PKG)
        if problems:
            raise SystemExit(f"seal check failed: {problems}")
    run_dir = a.run_dir or os.path.join(PKG, "results", f"{a.cohort}-run")
    os.makedirs(os.path.join(run_dir, "receipts"), exist_ok=True)
    progress = os.path.join(run_dir, "progress.jsonl")
    for trial, method in [p for p in plan(a.cohort) if p[0] in a.trials]:
        out = os.path.join(run_dir, f"{method}-trial{trial}.json")
        if os.path.exists(out):
            raise SystemExit(f"refusing to overwrite {out}")
        cmd = [PY, os.path.join(PKG, "scripts", "train_one.py"), "--method", method, "--trial", str(trial), "--out", out]
        if method == "massmatch":
            with open(os.path.join(run_dir, f"ours-trial{trial}.json")) as f:
                cmd += ["--ratio", str(json.load(f)["minority_to_majority_weight_ratio"])]
        rec = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipts", f"{method}-trial{trial}.json.gz"),
                                         cwd=PKG, timeout=6 * 3600)
        integrity.append_progress(progress, {"trial": trial, "method": method, "returncode": rec["returncode"],
                                             "seconds": rec["seconds"], "stdout": rec["stdout"].strip()})
        if rec["returncode"] != 0:
            raise SystemExit(f"{method} trial {trial} failed; receipt kept")


if __name__ == "__main__":
    main()
