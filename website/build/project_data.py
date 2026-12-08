"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
METHODS = ("ours", "massmatch", "baseline")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = load(os.path.join("results", name))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = load("claims.json")["claims"]
    endpoint = load("results/primary-endpoint.json")
    rerun = load("results/rerun.json")
    trials = []
    for row in endpoint["per_trial"]:
        t = row["trial"]
        runs = {m: load(f"results/eval-run/{m}-trial{t}.json") for m in METHODS}
        trials.append({
            "trial": t,
            "error_pct": {"ours": row["ours_error_pct"], "massmatch": row["massmatch_error_pct"], "baseline": row["baseline_error_pct"]},
            "diff_pp": row["diff_massmatch_minus_ours_pp"],
            "discordant": row["discordant"],
            "correct": {m: "".join(str(int(v)) for v in runs[m]["test_pred_correct"]) for m in METHODS},
        })
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "trials": trials,
        "endpoint": {k: endpoint[k] for k in ("mean_diff_pp", "ci95", "sign_test_p", "discordant_total", "outcome")},
        "rerun": {"matched": rerun["matched"], "scope": rerun["scope"], "unrun_trials": rerun["unrun_trials"]},
        "sources": {"endpoint_sha256": sha256(os.path.join(PKG, "results/primary-endpoint.json"))},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
