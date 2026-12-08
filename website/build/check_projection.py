"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import build  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    shown = json.load(open(DIST))
    fresh = build()
    problems = [f"field {k} differs from results" for k in sorted(set(shown) | set(fresh)) if shown.get(k) != fresh.get(k)]
    for t in shown.get("trials", []):
        for m, bits in t["correct"].items():
            if len(bits) != 500:
                problems.append(f"trial {t['trial']} {m}: {len(bits)} predictions, expected 500")
            err = round(100 * (1 - bits.count("1") / len(bits)), 1)
            if abs(err - t["error_pct"][m]) > 0.05:
                problems.append(f"trial {t['trial']} {m}: predictions give {err}%, record says {t['error_pct'][m]}%")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
