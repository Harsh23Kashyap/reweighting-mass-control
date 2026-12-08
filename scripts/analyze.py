"""Primary endpoint of PROTOCOL.md from the per-run result files of one run directory.

Usage: analyze.py <run_dir> <out_json>. Refuses to overwrite out_json.
Paired difference massmatch minus ours in test error (percentage points) per trial, mean,
t interval with n - 1 degrees of freedom, two-sided exact sign test, discordant pairs,
median weight ratio r, and the outcome label the protocol defines.
"""
import json
import math
import os
import statistics
import sys

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447}
MARGIN = 2.0
DISCORDANT_FLOOR = 20


def load(run_dir, method, trial):
    p = os.path.join(run_dir, f"{method}-trial{trial}.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def sign_test(diffs):
    pos = sum(d > 0 for d in diffs)
    neg = sum(d < 0 for d in diffs)
    n = pos + neg
    if n == 0:
        return 1.0
    k = min(pos, neg)
    p = 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def main(run_dir, out_path):
    rows, missing, ratios, discordant = [], [], [], 0
    for t in range(7):
        ours, mm, base = (load(run_dir, m, t) for m in ("ours", "massmatch", "baseline"))
        if ours is not None and ours.get("minority_to_majority_weight_ratio") is not None:
            ratios.append(ours["minority_to_majority_weight_ratio"])
        if ours is None or mm is None:
            missing.append(t)
            continue
        d = 100 * (mm["test_error"] - ours["test_error"])
        disc = sum(a != b for a, b in zip(ours["test_pred_correct"], mm["test_pred_correct"]))
        discordant += disc
        rows.append({"trial": t, "ours_error_pct": round(100 * ours["test_error"], 2),
                     "massmatch_error_pct": round(100 * mm["test_error"], 2),
                     "baseline_error_pct": round(100 * base["test_error"], 2) if base else None,
                     "diff_massmatch_minus_ours_pp": round(d, 2), "discordant": disc,
                     "ratio_r": ours["minority_to_majority_weight_ratio"]})
    diffs = [r["diff_massmatch_minus_ours_pp"] for r in rows]
    n = len(diffs)
    res = {"run_dir": os.path.relpath(run_dir, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
           "trials_used": n, "trials_planned": 7, "missing_trials": missing, "per_trial": rows,
           "discordant_total": discordant, "median_ratio_r": statistics.median(ratios) if ratios else None}
    if n >= 2:
        mean = statistics.mean(diffs)
        half = T975[n - 1] * statistics.stdev(diffs) / math.sqrt(n)
        lo, hi = mean - half, mean + half
        res.update({"mean_diff_pp": round(mean, 3), "ci95": [round(lo, 3), round(hi, 3)],
                    "sign_test_p": round(sign_test(diffs), 4)})
        if discordant < DISCORDANT_FLOOR:
            label = "not resolved (discordant-pair floor not met)"
        elif mean > MARGIN and lo > 0:
            label = "H1 target met"
        elif -MARGIN <= lo and hi <= MARGIN:
            label = "tie within 2 points (H0)"
        elif mean < -MARGIN and hi < 0:
            label = "control better by more than 2 points"
        else:
            label = "inconclusive"
    else:
        label = "not computable (fewer than 2 complete trials)"
    res["outcome"] = label
    res["mechanism_tested"] = res["median_ratio_r"] is not None and res["median_ratio_r"] > 2
    with open(out_path, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res.get(k) for k in ("trials_used", "mean_diff_pp", "ci95", "outcome", "median_ratio_r")}))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
