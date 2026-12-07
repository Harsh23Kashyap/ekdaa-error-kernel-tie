"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def seed_records():
    """One record per seed from the validated summary; rounding matches what the page shows."""
    summ = json.load(open(os.path.join(PKG, "results", "extension-summary.json")))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    assert val["passed"] is True, "extension validation did not pass"
    acc = summ["accuracy"]
    cos = summ["mechanism_final_mean_cosine"]
    out = []
    for i, seed in enumerate(summ["seeds"]):
        runs = {arm: f"results/extension/{arm}-seed{seed}.json" for arm in ("bp", "ekdaa-tied", "ekdaa-independent")}
        out.append({
            "seed": seed,
            "bp": round(acc["bp"][i], 2),
            "tied": round(acc["ekdaa-tied"][i], 2),
            "independent": round(acc["ekdaa-independent"][i], 2),
            "tied_minus_independent": round(summ["primary_tied_minus_independent"]["diffs"][i], 2),
            "cos_tied": round(cos["ekdaa-tied"]["lower4_mean"][i], 3),
            "cos_independent": round(cos["ekdaa-independent"]["lower4_mean"][i], 3),
            "run_sha256": {arm: val["inputs"][rel] for arm, rel in runs.items()},
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["seeds"] = seed_records()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
