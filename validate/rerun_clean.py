"""Clean rerun of the sealed extension (PROTOCOL.md, Rerun tolerance).

`run`: re-executes all 42 runs (3 arms x seeds 100 to 113) through the producer's command line into
results/rerun/, with the locked venv, bytecode writing off and an empty pycache prefix so no cached
bytecode is read. `compare`: checks each run's test accuracy against results/extension within 0.1
points and the primary verdict exactly, and writes results/rerun.json. Nothing from src/ is imported.
"""
import json
import math
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "src", "fmnist_run.py")
ORIG = os.path.join(PKG, "results", "extension")
NEW = os.path.join(PKG, "results", "rerun")
SEEDS = list(range(100, 114))
ARMS = {
    "bp": ["--rule", "bp"],
    "ekdaa-tied": ["--rule", "ekdaa", "--e-init", "tied"],
    "ekdaa-independent": ["--rule", "ekdaa", "--e-init", "independent"],
}
TOL = 0.1
MARGIN = 1.0
# two-sided 95% t quantile for 13 degrees of freedom (n = 14 seeds)
T13 = 2.160368656461013


def command(arm, seed, out_dir):
    return [PY, "-B", RUNNER, *ARMS[arm], "--seed", str(seed), "--epochs", "5", "--split", "test",
            "--out", os.path.join(out_dir, f"{arm}-seed{seed}.json")]


def run():
    if os.path.exists(NEW):
        raise SystemExit(f"refusing to overwrite {NEW}")
    os.makedirs(NEW)
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPYCACHEPREFIX"] = tempfile.mkdtemp(prefix="rerun-pycache-")
    log = os.path.join(NEW, "progress.jsonl")
    for seed in SEEDS:
        for arm in ARMS:
            t0 = time.time()
            r = subprocess.run(command(arm, seed, NEW), env=env, capture_output=True, text=True, timeout=1200)
            with open(os.path.join(NEW, f"{arm}-seed{seed}.log"), "w") as f:
                f.write(r.stdout + "\n--- stderr ---\n" + r.stderr)
            with open(log, "a") as f:
                f.write(json.dumps({"run": f"{arm}-seed{seed}", "returncode": r.returncode,
                                    "seconds": round(time.time() - t0, 1)}) + "\n")


def acc(path):
    d = json.load(open(path))
    return 100.0 * sum(d["eval_correct"]) / len(d["eval_correct"])


def verdict(diffs):
    n = len(diffs)
    m = sum(diffs) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in diffs) / (n - 1))
    h = T13 * sd / math.sqrt(n)
    lo, hi = m - h, m + h
    if lo > MARGIN:
        v = "tied better"
    elif hi < -MARGIN:
        v = "independent better"
    elif lo >= -MARGIN and hi <= MARGIN:
        v = "tie"
    else:
        v = "inconclusive"
    return {"mean": m, "ci95": [lo, hi], "verdict": v}


def compare():
    differences, per_run = [], {}
    for seed in SEEDS:
        for arm in ARMS:
            name = f"{arm}-seed{seed}"
            new_path = os.path.join(NEW, name + ".json")
            a = acc(os.path.join(ORIG, name + ".json"))
            if not os.path.exists(new_path):
                differences.append({"run": name, "problem": "rerun output missing"})
                continue
            b = acc(new_path)
            per_run[name] = {"original": a, "rerun": b, "abs_diff": abs(a - b)}
            if abs(a - b) > TOL + 1e-9:
                differences.append({"run": name, "original": a, "rerun": b, "abs_diff": abs(a - b)})
    prim = {}
    for label, d in (("original", ORIG), ("rerun", NEW)):
        try:
            diffs = [acc(os.path.join(d, f"ekdaa-tied-seed{s}.json")) - acc(os.path.join(d, f"ekdaa-independent-seed{s}.json"))
                     for s in SEEDS]
            prim[label] = verdict(diffs)
        except FileNotFoundError:
            prim[label] = {"verdict": "not computed: runs missing"}
    if prim["original"]["verdict"] != prim["rerun"]["verdict"]:
        differences.append({"field": "primary verdict", "original": prim["original"]["verdict"],
                            "rerun": prim["rerun"]["verdict"]})
    max_diff = max((v["abs_diff"] for v in per_run.values()), default=None)
    progress = os.path.join(NEW, "progress.jsonl")
    lines = [json.loads(x) for x in open(progress)] if os.path.exists(progress) else []
    expected = [f"{arm}-seed{s}" for s in SEEDS for arm in ARMS]
    run_status = {
        "expected_runs": len(expected),
        "progress_lines": len(lines),
        "nonzero_returncodes": [x["run"] for x in lines if x.get("returncode") != 0],
        "missing_runs": [n for n in expected if not os.path.exists(os.path.join(NEW, n + ".json"))],
        "outside_tolerance": sum(1 for v in per_run.values() if v["abs_diff"] > TOL + 1e-9),
    }
    rec = {
        "label": "clean rerun",
        "environment": "same locked venv (environment/uv.lock, TensorFlow 2.15.1), no new environment build; "
                       "python -B, PYTHONDONTWRITEBYTECODE=1, empty PYTHONPYCACHEPREFIX; new output directory results/rerun",
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- "
                     f"{PY} -B {os.path.abspath(__file__)} run",
                     f"python3 {os.path.abspath(__file__)} compare"],
        "runs_compared": len(per_run),
        "compared": ["<run>.eval_correct -> test accuracy (42 runs)", "primary verdict (tied minus independent, n = 14)"],
        "excluded_fields": ["seconds", "history[].seconds"],
        "tolerances": {"per_run_test_accuracy_points": TOL, "primary_verdict": "exact"},
        "max_abs_diff_points": max_diff,
        "run_status": run_status,
        "primary": prim,
        "per_run": per_run,
        "matched": not differences,
        "differences": differences,
    }
    out = os.path.join(PKG, "results", "rerun.json")
    with open(out, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "runs": len(per_run), "max_abs_diff": max_diff,
                      "verdicts": {k: v["verdict"] for k, v in prim.items()}, "differences": differences[:5]}))


if __name__ == "__main__":
    {"run": run, "compare": compare}[sys.argv[1]]()
