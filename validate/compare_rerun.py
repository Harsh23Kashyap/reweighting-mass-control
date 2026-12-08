"""Compare a clean rerun directory with results/eval-run by PROTOCOL.md, Rerun tolerance.

Rules: every per-trial test error within 1 point, same sign of the mean paired
difference (massmatch minus ours), mean paired difference moving by at most 1 point.
Timings and receipts are excluded. Does not import src/ or scripts/.

Usage: python3 validate/compare_rerun.py results/rerun-run
"""
import json
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("ours", "massmatch", "baseline")
TRIALS = range(7)


def errors(run_dir):
    out = {}
    for m in METHODS:
        for t in TRIALS:
            p = os.path.join(run_dir, f"{m}-trial{t}.json")
            if os.path.exists(p):
                with open(p) as f:
                    out[(m, t)] = 100.0 * json.load(f)["test_error"]
    return out


def mean_diff(e):
    return statistics.mean(e[("massmatch", t)] - e[("ours", t)] for t in TRIALS)


def main():
    new_dir = sys.argv[1]
    a, b = errors(os.path.join(PKG, "results", "eval-run")), errors(new_dir)
    diffs = []
    for k in sorted(a):
        if k not in b:
            diffs.append({"field": f"{k[0]}-trial{k[1]}.test_error", "original": a[k], "rerun": None})
        elif abs(a[k] - b[k]) > 1.0:
            diffs.append({"field": f"{k[0]}-trial{k[1]}.test_error", "original": a[k], "rerun": b[k]})
    if len(b) == len(a):
        ma, mb = mean_diff(a), mean_diff(b)
        if (ma > 0) != (mb > 0) or abs(ma - mb) > 1.0:
            diffs.append({"field": "mean_diff_pp", "original": ma, "rerun": mb})
    rec = {"label": "clean rerun",
           "environment": "same locked environment/.venv (no rebuild), PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX unset, TORCH_HOME and XDG_CACHE_HOME pointed at an empty directory",
           "commands": [f"scripts/run.py --cohort eval --run-dir {os.path.relpath(new_dir, PKG)}"],
           "compared": ["<method>-trial<n>.test_error for 3 methods x 7 trials", "mean_diff_pp"],
           "excluded_fields": ["seconds", "receipts", "progress.jsonl timings"],
           "tolerances": {"per_trial_test_error_pp": 1.0, "mean_diff_pp": 1.0, "sign": "same"},
           "matched": not diffs, "differences": diffs}
    out = os.path.join(PKG, "results", "rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
