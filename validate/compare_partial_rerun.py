"""Compare a partial clean rerun (a subset of evaluation trials) with results/eval-run.

Rules from PROTOCOL.md, Rerun tolerance: each rerun per-trial test error within 1 point
of the original, and the same sign of the per-trial paired difference (massmatch minus
ours). The cohort mean cannot be recomputed from a subset, so the mean rule is listed as
not checked. Timings and receipts are excluded. Does not import src/ or scripts/.

Usage: python3 validate/compare_partial_rerun.py results/rerun-1 0 [1 ...]
RERUN_OUT sets the output file (default results/rerun.json, never overwritten).
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("ours", "baseline", "massmatch")
ALL_TRIALS = range(7)


def err(run_dir, m, t):
    p = os.path.join(run_dir, f"{m}-trial{t}.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return 100.0 * json.load(f)["test_error"]


def main():
    new_dir = sys.argv[1]
    trials = [int(x) for x in sys.argv[2:]]
    orig_dir = os.path.join(PKG, "results", "eval-run")
    rows, diffs = [], []
    for t in trials:
        for m in METHODS:
            a, b = err(orig_dir, m, t), err(new_dir, m, t)
            ok = b is not None and abs(a - b) <= 1.0
            rows.append({"run": f"{m}-trial{t}", "original_pp": a, "rerun_pp": b,
                         "abs_diff_pp": None if b is None else round(abs(a - b), 4), "within_1pp": ok})
            if not ok:
                diffs.append({"field": f"{m}-trial{t}.test_error", "original": a, "rerun": b})
        da = err(orig_dir, "massmatch", t) - err(orig_dir, "ours", t)
        mm, oo = err(new_dir, "massmatch", t), err(new_dir, "ours", t)
        db = None if mm is None or oo is None else mm - oo
        if db is None or (da > 0) != (db > 0):
            diffs.append({"field": f"trial{t}.paired_diff_sign", "original": da, "rerun": db})
    unrun = [t for t in ALL_TRIALS if t not in trials]
    cmd_unrun = ("cd ../../toolkit && PYTHONDONTWRITEBYTECODE=1 "
                 "XDG_CACHE_HOME=" + os.path.join(PKG, "results", "rerun-cache") + " TORCH_HOME="
                 + os.path.join(PKG, "results", "rerun-cache") + " python3 -m prt heavy -- "
                 + os.path.join(PKG, "environment", ".venv", "bin", "python") + " -B "
                 + os.path.join(PKG, "validate", "rerun_trials.py") + " --cohort eval --trials "
                 + " ".join(map(str, unrun)) + " --run-dir " + os.path.join(PKG, "results", "rerun-2"))
    rec = {"label": "clean rerun", "partial": True,
           "scope": f"{len(trials) * 3} of 21 evaluation runs rerun (trials {trials}, 3 methods each)",
           "environment": "same locked environment/.venv (no rebuild), python -B, PYTHONDONTWRITEBYTECODE=1, "
                          "TORCH_HOME and XDG_CACHE_HOME pointed at an empty directory",
           "commands": [f"validate/rerun_trials.py --cohort eval --trials {' '.join(map(str, trials))} "
                        f"--run-dir {os.path.relpath(new_dir, PKG)}",
                        "validate/rerun_trials.py is scripts/run.py plus a --trials filter, nothing else changed"],
           "compared": rows,
           "excluded_fields": ["seconds", "receipts", "progress.jsonl timings"],
           "tolerances": {"per_trial_test_error_pp": 1.0, "per_trial_paired_diff_sign": "same",
                          "mean_diff_pp": "not checked, needs all 7 trials"},
           "matched": not diffs, "differences": diffs,
           "unrun_trials": unrun, "unrun_command": cmd_unrun}
    out = os.environ.get("RERUN_OUT") or os.path.join(PKG, "results", "rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps(rec, indent=1))


if __name__ == "__main__":
    main()
