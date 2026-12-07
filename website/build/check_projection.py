"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summ = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    acc, cos = summ["accuracy"], summ["mechanism_final_mean_cosine"]
    if [r["seed"] for r in data["seeds"]] != summ["seeds"]:
        problems.append("seed list differs from extension-summary.json")
    for i, r in enumerate(data["seeds"]):
        want = {"bp": round(acc["bp"][i], 2), "tied": round(acc["ekdaa-tied"][i], 2), "independent": round(acc["ekdaa-independent"][i], 2),
                "tied_minus_independent": round(summ["primary_tied_minus_independent"]["diffs"][i], 2),
                "cos_tied": round(cos["ekdaa-tied"]["lower4_mean"][i], 3), "cos_independent": round(cos["ekdaa-independent"]["lower4_mean"][i], 3)}
        for k, v in want.items():
            if r.get(k) != v:
                problems.append(f"seed {r['seed']} field {k}: {r.get(k)} != {v}")
        for arm, digest in r["run_sha256"].items():
            if val["inputs"].get(f"results/extension/{arm}-seed{r['seed']}.json") != digest:
                problems.append(f"seed {r['seed']} {arm} hash differs from extension-validation.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
