"""Check a seed-comparison export from the site against the bundled data.json. Exit 0 if it matches, 1 if not.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ("seed", "bp", "tied", "independent", "tied_minus_independent", "cos_tied", "cos_independent", "run_sha256")


def main(argv):
    if len(argv) < 2:
        print("usage: check_export.py <export.json> [data.json]")
        return 1
    data_path = argv[2] if len(argv) > 2 else next(
        (p for p in (os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data.json found next to the site")
        return 1
    exp = json.load(open(argv[1]))
    data = json.load(open(data_path))
    problems = []
    if exp.get("schema") != 1 or exp.get("kind") != "seed-comparison":
        problems.append("not a seed-comparison export")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the site data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version does not match")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or unknown")
    by_seed = {r["seed"]: r for r in data["seeds"]}
    seeds = exp.get("seeds") or []
    if len(seeds) != 2:
        problems.append("expected two seed records")
    for rec in seeds:
        ref = by_seed.get(rec.get("seed"))
        if ref is None:
            problems.append(f"seed {rec.get('seed')} is not in the data")
            continue
        for k in FIELDS:
            if rec.get(k) != ref[k]:
                problems.append(f"seed {rec['seed']} field {k} differs from the data")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(seeds)} seed records)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
