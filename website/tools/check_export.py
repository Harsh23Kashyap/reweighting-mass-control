"""Check an exported trial against the site's data.json: hash, claim ids and every count recomputed from the predictions."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(path):
    exp = json.load(open(path))
    data_path = next(p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    trial = next((t for t in data["trials"] if t["trial"] == exp.get("trial")), None)
    if trial is None:
        problems.append("trial not in the data")
    else:
        if exp["correct"] != {m: trial["correct"][m] for m in ("ours", "massmatch")}:
            problems.append("predictions differ from the saved run")
        if exp["error_pct"] != trial["error_pct"]:
            problems.append("error_pct differs from the saved run")
        o, m = trial["correct"]["ours"], trial["correct"]["massmatch"]
        want = {
            "only_ours_right": sum(a == "1" and b == "0" for a, b in zip(o, m)),
            "only_control_right": sum(a == "0" and b == "1" for a, b in zip(o, m)),
            "both_wrong": sum(a == "0" and b == "0" for a, b in zip(o, m)),
        }
        for k, v in want.items():
            if exp.get(k) != v:
                problems.append(f"{k} is {exp.get(k)}, predictions give {v}")
        if want["only_ours_right"] + want["only_control_right"] != trial["discordant"]:
            problems.append("discordant count differs from the primary result")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
