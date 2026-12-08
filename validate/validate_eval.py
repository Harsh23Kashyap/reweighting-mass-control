"""Independent validator for the evaluation cohort (results/eval-run).

Written from PROTOCOL.md, AMENDMENT-1.md and the raw run files only; it does not
import any module from src/ or scripts/. Test error is the fraction of the 500
test images predicted wrongly, as in the paper's MNIST imbalance experiment.

Usage: python3 validate/validate_eval.py [run_dir] [out_json]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
METHODS = ("ours", "massmatch", "baseline")
TRIALS = list(range(7))
STEPS = {"ours": 4000, "massmatch": 8000, "baseline": 8000}
N_TEST = 500
MARGIN = 2.0
DISCORDANT_FLOOR = 20


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def t_cdf(x, df):
    # Student t CDF by Simpson integration of the density from 0 to |x|.
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    n = 2000
    h = abs(x) / n
    s = 0.0
    for i in range(n + 1):
        u = i * h
        w = 1 if i in (0, n) else (4 if i % 2 else 2)
        s += w * c * (1 + u * u / df) ** (-(df + 1) / 2)
    half = s * h / 3
    return 0.5 + half if x >= 0 else 0.5 - half


def t_quantile(p, df):
    lo, hi = 0.0, 50.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if t_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def sign_test_p(diffs):
    pos = sum(d > 0 for d in diffs)
    neg = sum(d < 0 for d in diffs)
    n = pos + neg
    k = min(pos, neg)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def load(run_dir):
    runs = {}
    for m in METHODS:
        for t in TRIALS:
            p = os.path.join(run_dir, f"{m}-trial{t}.json")
            if os.path.exists(p):
                with open(p) as f:
                    runs[(m, t)] = json.load(f)
    receipts = {}
    for m in METHODS:
        for t in TRIALS:
            p = os.path.join(run_dir, "receipts", f"{m}-trial{t}.json.gz")
            if os.path.exists(p):
                with gzip.open(p, "rt") as f:
                    receipts[(m, t)] = json.load(f)
    with open(os.path.join(run_dir, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    return runs, receipts, progress


def recompute(runs):
    per = []
    for t in TRIALS:
        if not all((m, t) in runs for m in ("ours", "massmatch")):
            continue
        o, mm, b = runs[("ours", t)], runs[("massmatch", t)], runs.get(("baseline", t))
        err = lambda r: 100.0 * (1 - sum(r["test_pred_correct"]) / len(r["test_pred_correct"]))
        disc = sum(a != c for a, c in zip(o["test_pred_correct"], mm["test_pred_correct"]))
        per.append({"trial": t, "ours": err(o), "massmatch": err(mm), "baseline": err(b) if b else None,
                    "diff": err(mm) - err(o), "discordant": disc,
                    "r": o["minority_to_majority_weight_ratio"]})
    diffs = [p["diff"] for p in per]
    n = len(diffs)
    mean = statistics.mean(diffs)
    sd = statistics.stdev(diffs)
    half = t_quantile(0.975, n - 1) * sd / math.sqrt(n)
    lo, hi = mean - half, mean + half
    disc_total = sum(p["discordant"] for p in per)
    if disc_total < DISCORDANT_FLOOR:
        outcome = "not resolved"
    elif mean > MARGIN and lo > 0:
        outcome = "H1 target met"
    elif lo > -MARGIN and hi < MARGIN:
        outcome = "tie"
    elif mean < -MARGIN and hi < 0:
        outcome = "control better by more than 2"
    else:
        outcome = "inconclusive"
    med_r = statistics.median(p["r"] for p in per)
    return {"per_trial": per, "n": n, "mean": mean, "sd": sd, "ci95": [lo, hi],
            "sign_p": sign_test_p(diffs), "discordant_total": disc_total,
            "median_r": med_r, "mechanism_tested": med_r > 2, "outcome": outcome}


def run_checks(runs, receipts, progress, reported):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("membership: 21 run files, 7 trials x 3 methods", set(runs) == {(m, t) for m in METHODS for t in TRIALS},
        f"{len(runs)} of 21 present")
    add("receipts: 21, all exit 0, not timed out",
        len(receipts) == 21 and all(r["returncode"] == 0 and not r["timed_out"] for r in receipts.values()),
        f"{len(receipts)} receipts")
    add("progress.jsonl: 21 lines, each (trial, method) once",
        len(progress) == 21 and len({(p["trial"], p["method"]) for p in progress}) == 21, f"{len(progress)} lines")
    bad = []
    for (m, t), r in runs.items():
        seed = (t * 123456789) % 100000
        if (r.get("method"), r.get("trial"), r.get("seed"), r.get("steps"), r.get("pos_ratio")) != (m, t, seed, STEPS[m], 0.995):
            bad.append(f"{m}-{t}: identity fields")
        preds = r.get("test_pred_correct", [])
        if len(preds) != N_TEST or any(v not in (0, 1) for v in preds):
            bad.append(f"{m}-{t}: test vector not 500 binary values")
            continue
        err = 1 - sum(preds) / len(preds)
        if abs(err - r["test_error"]) > 1e-6:
            bad.append(f"{m}-{t}: test_error {r['test_error']} vs recomputed {err}")
        rc = receipts.get((m, t))
        if rc:
            out = json.loads(rc["stdout"].strip().splitlines()[-1])
            if abs(out["test_error"] - r["test_error"]) > 1e-9 or out["method"] != m or out["trial"] != t:
                bad.append(f"{m}-{t}: receipt stdout disagrees with run file")
    add("identity: method, trial, seed rule, steps, pos_ratio; error from 500 predictions; receipt agrees",
        not bad, "; ".join(bad[:5]))
    rbad = [t for t in TRIALS if ("ours", t) in runs and not (runs[("ours", t)]["minority_to_majority_weight_ratio"] > 0)]
    add("r defined and positive for every trial", not rbad, str(rbad))

    rec = recompute(runs)
    pbad = []
    rep_rows = {p["trial"]: p for p in reported["per_trial"]}
    if [p["trial"] for p in reported["per_trial"]] != TRIALS:
        pbad.append("reported trial order or membership")
    for p in rec["per_trial"]:
        q = rep_rows.get(p["trial"], {})
        for k_rec, k_rep in (("ours", "ours_error_pct"), ("massmatch", "massmatch_error_pct"),
                             ("baseline", "baseline_error_pct"), ("diff", "diff_massmatch_minus_ours_pp")):
            if q.get(k_rep) is None or abs(q[k_rep] - p[k_rec]) > 0.01:
                pbad.append(f"trial {p['trial']} {k_rep}")
        if q.get("discordant") != p["discordant"]:
            pbad.append(f"trial {p['trial']} discordant")
        if q.get("ratio_r") is None or abs(q["ratio_r"] - p["r"]) > 1e-6 * max(1, p["r"]):
            pbad.append(f"trial {p['trial']} ratio_r")
    add("per-trial counts match primary-endpoint.json", not pbad, "; ".join(pbad[:5]))
    add("trials used 7 of 7, none missing", rec["n"] == 7 and reported["trials_used"] == 7 and not reported["missing_trials"])
    add("mean paired difference matches", abs(rec["mean"] - reported["mean_diff_pp"]) < 0.01,
        f"{rec['mean']:.3f} vs {reported['mean_diff_pp']}")
    add("95% t interval matches", all(abs(a - b) < 0.01 for a, b in zip(rec["ci95"], reported["ci95"])),
        f"{[round(x, 3) for x in rec['ci95']]} vs {reported['ci95']}")
    add("sign test p matches", abs(rec["sign_p"] - reported["sign_test_p"]) < 1e-3, f"{rec['sign_p']:.4f}")
    add("discordant total matches and meets floor of 20",
        rec["discordant_total"] == reported["discordant_total"] and rec["discordant_total"] >= DISCORDANT_FLOOR,
        str(rec["discordant_total"]))
    add("median r matches; mechanism label matches",
        abs(rec["median_r"] - reported["median_ratio_r"]) < 1e-6 and rec["mechanism_tested"] == reported["mechanism_tested"],
        f"{rec['median_r']:.1f}")
    add("outcome label matches protocol rule", rec["outcome"] == reported["outcome"], rec["outcome"])
    return checks, rec


def seal_check():
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        fz = json.load(f)
    bad = [p for p, h in fz["files"].items() if sha256(os.path.join(PKG, p)) != h]
    return {"name": "seal: 8 sealed files match freeze.json hashes", "ok": not bad, "detail": str(bad)}


def corruption_tests(runs, receipts, progress, reported):
    cases = []

    def reorder(r):
        v = r[("ours", 0)]["test_pred_correct"]
        i = v.index(0)
        j = v.index(1)
        v[i], v[j] = v[j], v[i]

    def score_change(r):
        r[("massmatch", 3)]["test_error"] += 0.01

    def membership(r):
        del r[("massmatch", 5)]

    def label_flip(r):
        v = r[("baseline", 2)]["test_pred_correct"]
        v[0] = 1 - v[0]

    def trial_swap(r):
        r[("ours", 1)], r[("ours", 4)] = r[("ours", 4)], r[("ours", 1)]

    for name, fn in (("reorder two test predictions within one run", reorder),
                     ("score change of 1 point in one run file", score_change),
                     ("membership change: drop one run", membership),
                     ("label flip of one test prediction", label_flip),
                     ("swap two trials' run files", trial_swap)):
        r2 = copy.deepcopy(runs)
        fn(r2)
        try:
            checks, _ = run_checks(r2, receipts, progress, reported)
            rejected = not all(c["ok"] for c in checks)
        except (KeyError, ValueError, statistics.StatisticsError):
            rejected = True
        cases.append({"name": name, "rejected": rejected})
    rep2 = copy.deepcopy(reported)
    rep2["outcome"] = "tie"
    checks, _ = run_checks(runs, receipts, progress, rep2)
    cases.append({"name": "reported outcome label changed", "rejected": not all(c["ok"] for c in checks)})
    return cases


def main():
    run_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "eval-run")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", "eval-validation.json")
    rep_path = os.path.join(PKG, "results", "primary-endpoint.json")
    with open(rep_path) as f:
        reported = json.load(f)
    runs, receipts, progress = load(run_dir)
    checks, rec = run_checks(runs, receipts, progress, reported)
    checks.append(seal_check())
    checks.append({"name": "splits: not checked from outputs",
                   "ok": True,
                   "detail": "run files hold no split indices; only seed rule and 500-image test length are checked"})
    corr = corruption_tests(runs, receipts, progress, reported)
    inputs = {os.path.relpath(rep_path, PKG): sha256(rep_path)}
    for name in sorted(os.listdir(run_dir)):
        p = os.path.join(run_dir, name)
        if os.path.isfile(p):
            inputs[os.path.relpath(p, PKG)] = sha256(p)
    record = {"validator": "validate/validate_eval.py", "inputs": inputs,
              "passed": all(c["ok"] for c in checks) and all(c["rejected"] for c in corr),
              "checks": checks, "corruption_tests": corr,
              "recomputed": {"primary_endpoint": round(rec["mean"], 4), "ci95": [round(x, 4) for x in rec["ci95"]],
                             "sd": round(rec["sd"], 4), "sign_test_p": rec["sign_p"],
                             "discordant_total": rec["discordant_total"], "median_r": rec["median_r"],
                             "outcome": rec["outcome"],
                             "per_trial": [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()}
                                           for p in rec["per_trial"]]}}
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruption": corr, "mean": rec["mean"], "ci95": rec["ci95"]}, indent=1))


if __name__ == "__main__":
    main()
