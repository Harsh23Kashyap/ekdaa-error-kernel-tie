"""Separate validator for the sealed extension run.

Reads only raw outputs (results/extension/*.json and receipts), the Fashion-MNIST test labels and the
summary the runner wrote. Recomputes per-run accuracy from eval_correct, the primary endpoint and both
secondaries from PROTOCOL.md (paired by seed, mean, 95% t interval, 1.0 point margin), and the
mechanism check (mean cosine over the 4 lower weighted layers, final epoch). Does not import src/.
Writes results/extension-validation.json.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import re

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results")
RUNS = os.path.join(RES, "extension")
DATA = os.path.join(os.path.dirname(os.path.dirname(PKG)), "cache", "datasets", "fashion-mnist")
SEEDS = list(range(100, 114))
ARMS = {"bp": ("bp", None), "ekdaa-tied": ("ekdaa", "tied"), "ekdaa-independent": ("ekdaa", "independent")}
PROTOCOL_FIELDS = {"epochs": 5, "split": "test", "lr": 5e-4, "momentum": 0.9, "batch": 50,
                   "train_n": 10000, "eval_n": 10000}
MARGIN = 1.0
T13 = 2.160368656461013  # two-sided 95% t quantile, 13 degrees of freedom
LABEL_SHA = "67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5"  # FEASIBILITY.md
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]
    n = len(d)
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    h = T13 * sd / math.sqrt(n)
    return {"n": n, "diffs": d, "mean": m, "sd": sd, "ci95": [m - h, m + h]}


def verdict(ci):
    lo, hi = ci
    if lo > MARGIN:
        return "tied better"
    if hi < -MARGIN:
        return "independent better"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie"
    return "inconclusive"


def close(a, b, tol=TOL):
    return abs(a - b) <= tol


def check(runs, summary, n_labels):
    """runs: {name: parsed run json}; returns (checks, recomputed)."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    expected = {f"{arm}-seed{s}" for arm in ARMS for s in SEEDS}
    add("membership: exactly 42 runs, 3 arms x seeds 100 to 113", set(runs) == expected,
        f"{len(runs)} runs; missing {sorted(expected - set(runs))[:3]}; extra {sorted(set(runs) - expected)[:3]}")

    acc = {}
    bad_ident, bad_fields, bad_len, bad_acc, bad_hist = [], [], [], [], []
    for name, d in runs.items():
        m = re.fullmatch(r"(bp|ekdaa-tied|ekdaa-independent)-seed(\d+)", name)
        if not m:
            bad_ident.append(name)
            continue
        arm, seed = m.group(1), int(m.group(2))
        rule, e_init = ARMS[arm]
        if d.get("rule") != rule or d.get("seed") != seed or (e_init and d.get("e_init") != e_init):
            bad_ident.append(name)
        for k, v in PROTOCOL_FIELDS.items():
            if d.get(k) != v:
                bad_fields.append(f"{name}.{k}={d.get(k)}")
        ec = d.get("eval_correct", [])
        if len(ec) != n_labels or any(x not in (0, 1) for x in ec):
            bad_len.append(name)
        a = 100.0 * sum(ec) / max(len(ec), 1)
        acc[name] = a
        if not close(a, d.get("eval_acc", float("nan")), 1e-6):
            bad_acc.append(f"{name}: recomputed {a:.4f} vs stored {d.get('eval_acc')}")
        h = d.get("history", [])
        if len(h) != 5 or not close(h[-1]["eval_acc"], d.get("eval_acc", float("nan")), 1e-6):
            bad_hist.append(name)
    add("identity: file name matches rule, e_init and seed inside", not bad_ident, str(bad_ident[:3]))
    add("split and budget fields match PROTOCOL.md (test, 10,000 train, 10,000 eval, 5 epochs, lr 5e-4, batch 50)",
        not bad_fields, str(bad_fields[:3]))
    add(f"eval_correct has {n_labels} binary entries (one per test label)", not bad_len, str(bad_len[:3]))
    add("eval_acc equals 100 x mean(eval_correct)", not bad_acc, "; ".join(bad_acc[:3]))
    add("final history epoch is 5 and matches eval_acc", not bad_hist, str(bad_hist[:3]))

    dup = []
    for s in SEEDS:
        vecs = [tuple(runs.get(f"{arm}-seed{s}", {}).get("eval_correct", ())) for arm in ARMS]
        if len(set(vecs)) < 3:
            dup.append(s)
    add("the three arms of each seed have distinct per-image outputs", not dup, str(dup))

    rec = {}
    if set(runs) == expected:
        per_arm = {arm: [acc[f"{arm}-seed{s}"] for s in SEEDS] for arm in ARMS}
        prim = paired(per_arm["ekdaa-tied"], per_arm["ekdaa-independent"])
        prim["verdict"] = verdict(prim["ci95"])
        sec_t = paired(per_arm["bp"], per_arm["ekdaa-tied"])
        sec_i = paired(per_arm["bp"], per_arm["ekdaa-independent"])
        low4 = {arm: [sum(runs[f"{arm}-seed{s}"]["history"][-1]["alignment"][:4]) / 4 for s in SEEDS]
                for arm in ("ekdaa-tied", "ekdaa-independent")}
        mech = {arm: sum(v) / len(v) for arm, v in low4.items()}
        mech_ok = mech["ekdaa-tied"] > 0.8 and mech["ekdaa-independent"] < 0.2
        rec = {"primary_endpoint": prim["mean"], "primary_ci95": prim["ci95"], "primary_sd": prim["sd"],
               "primary_verdict": prim["verdict"], "n_seeds": prim["n"],
               "mean_test_accuracy": {arm: sum(v) / len(v) for arm, v in per_arm.items()},
               "bp_minus_tied": {"mean": sec_t["mean"], "ci95": sec_t["ci95"]},
               "bp_minus_independent": {"mean": sec_i["mean"], "ci95": sec_i["ci95"]},
               "mechanism_lower4_mean_cosine": mech, "mechanism_check_passed": mech_ok,
               "correct_counts": {arm: [sum(runs[f"{arm}-seed{s}"]["eval_correct"]) for s in SEEDS] for arm in ARMS}}

        sa = summary.get("accuracy", {})
        add("summary seed order is 100 to 113", summary.get("seeds") == SEEDS, str(summary.get("seeds")))
        add("summary per-seed accuracies equal recomputed values, in seed order",
            all(len(sa.get(arm, [])) == 14 and all(close(x, y, 1e-6) for x, y in zip(sa[arm], per_arm[arm])) for arm in ARMS))
        sp = summary.get("primary_tied_minus_independent", {})
        add("primary: mean, sd, 95% CI and n match recomputation",
            sp.get("n") == 14 and close(sp.get("mean", 1e9), prim["mean"], 1e-6) and close(sp.get("sd", 1e9), prim["sd"], 1e-6)
            and all(close(x, y, 1e-4) for x, y in zip(sp.get("ci95", [1e9, 1e9]), prim["ci95"])),
            f"recomputed mean {prim['mean']:.4f}, CI [{prim['ci95'][0]:.4f}, {prim['ci95'][1]:.4f}]")
        add("primary verdict matches PROTOCOL.md rule", sp.get("verdict") == prim["verdict"],
            f"stored {sp.get('verdict')}, recomputed {prim['verdict']}")
        for key, sec in (("secondary_bp_minus_tied", sec_t), ("secondary_bp_minus_independent", sec_i)):
            ss = summary.get(key, {})
            add(f"{key}: mean and CI match", close(ss.get("mean", 1e9), sec["mean"], 1e-6)
                and all(close(x, y, 1e-4) for x, y in zip(ss.get("ci95", [1e9, 1e9]), sec["ci95"])))
        sm = summary.get("mechanism_final_mean_cosine", {})
        add("mechanism check: per-seed lower-4 cosine and pass flag match",
            all(all(close(x, y, 1e-6) for x, y in zip(sm.get(arm, {}).get("lower4_mean", []), low4[arm]))
                and len(sm.get(arm, {}).get("lower4_mean", [])) == 14 for arm in low4)
            and sm.get("check_passed") is mech_ok,
            f"tied {mech['ekdaa-tied']:.3f}, independent {mech['ekdaa-independent']:.4f}")
    return checks, rec


def load():
    runs = {}
    for f in sorted(os.listdir(RUNS)):
        if f.endswith(".json") and not f.endswith(".receipt.json.gz"):
            runs[f[:-5]] = json.load(open(os.path.join(RUNS, f)))
    return runs


def read_labels():
    p = os.path.join(DATA, "t10k-labels-idx1-ubyte.gz")
    with gzip.open(p, "rb") as f:
        raw = f.read()
    return p, list(raw[8:])


def receipt_checks(runs):
    out = []
    src_sha = sha256(os.path.join(PKG, "src", "fmnist_run.py"))
    freeze = json.load(open(os.path.join(RES, "freeze.json")))
    frozen_txt = json.dumps(freeze)
    bad = []
    for name, d in runs.items():
        r = json.load(gzip.open(os.path.join(RUNS, name + ".receipt.json.gz")))
        lines = [json.loads(x) for x in r.get("stdout", "").splitlines() if x.startswith("{")]
        shas = list(r.get("input_sha256", {}).values())
        if (r.get("returncode") != 0 or r.get("timed_out") or not lines
                or not close(lines[-1].get("eval_acc", -1), d["eval_acc"], 1e-6) or shas != [src_sha]
                or f"--seed', '{d['seed']}'" not in repr(r.get("cmd"))):
            bad.append(name)
    out.append({"name": "receipts: return code 0, command seed matches, last logged eval_acc matches file, runner sha matches current src",
                "ok": not bad, "detail": str(bad[:3])})
    out.append({"name": "runner sha256 is the sealed one in freeze.json", "ok": src_sha in frozen_txt, "detail": src_sha})
    return out


def corruptions(runs, summary, n):
    tests = []

    def rejected(r, s):
        c, _ = check(r, s, n)
        return not all(x["ok"] for x in c)

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    t = s["accuracy"]["ekdaa-tied"]
    t[0], t[1] = t[1], t[0]
    tests.append({"name": "reorder: swap two seeds' tied accuracies in the summary", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    r["ekdaa-tied-seed105"]["eval_acc"] += 0.5
    tests.append({"name": "score change: add 0.5 points to one run's eval_acc", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    s["primary_tied_minus_independent"]["mean"] += 0.01
    tests.append({"name": "score change: shift the stored primary mean by 0.01", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    del r["ekdaa-independent-seed113"]
    tests.append({"name": "membership change: drop one run", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    r["ekdaa-tied-seed107"] = copy.deepcopy(runs["ekdaa-independent-seed107"])
    tests.append({"name": "membership change: substitute the independent run for the tied run of one seed", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    r["bp-seed100"]["eval_correct"] = r["bp-seed100"]["eval_correct"][:-1]
    tests.append({"name": "membership change: drop one test image from a run", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    ec = r["ekdaa-independent-seed102"]["eval_correct"]
    i = ec.index(0)
    ec[i] = 1
    tests.append({"name": "label flip: mark one wrong test image correct", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    r["ekdaa-tied-seed110"]["e_init"] = "independent"
    tests.append({"name": "label flip: tied run relabelled independent", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    s["primary_tied_minus_independent"]["verdict"] = "independent better"
    tests.append({"name": "verdict flip in summary", "rejected": rejected(r, s)})

    r, s = copy.deepcopy(runs), copy.deepcopy(summary)
    r["bp-seed101"]["split"] = "dev"
    tests.append({"name": "split change: one run marked dev", "rejected": rejected(r, s)})
    return tests


def main():
    runs = load()
    summary_path = os.path.join(RES, "extension-summary.json")
    summary = json.load(open(summary_path))
    label_path, labels = read_labels()
    checks, rec = check(runs, summary, len(labels))
    checks.insert(0, {"name": "test labels sha256 matches FEASIBILITY.md and holds 10,000 labels",
                      "ok": sha256(label_path) == LABEL_SHA and len(labels) == 10000, "detail": sha256(label_path)})
    checks += receipt_checks(runs)
    tests = corruptions(runs, summary, len(labels))
    inputs = {os.path.relpath(summary_path, PKG): sha256(summary_path)}
    for name in sorted(runs):
        p = os.path.join(RUNS, name + ".json")
        inputs[os.path.relpath(p, PKG)] = sha256(p)
    out = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": rec}
    with open(os.path.join(RES, "extension-validation.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": out["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)}/{len(tests)}",
                      "primary": rec.get("primary_endpoint"), "ci": rec.get("primary_ci95"),
                      "verdict": rec.get("primary_verdict")}, indent=1))


if __name__ == "__main__":
    main()
