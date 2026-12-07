"""Sealed extension run (PROTOCOL.md): BP, EKDAA tied E, EKDAA independent E on the Fashion-MNIST test set.

Refuses to start if the seal is broken or results/extension already exists.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
sys.path.insert(0, os.path.join(PKG, "src"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "src", "fmnist_run.py")
OUT = os.path.join(PKG, "results", "extension")
SEEDS = list(range(100, 114))
EPOCHS = 5
ARMS = {
    "bp": ["--rule", "bp"],
    "ekdaa-tied": ["--rule", "ekdaa", "--e-init", "tied"],
    "ekdaa-independent": ["--rule", "ekdaa", "--e-init", "independent"],
}


def preflight(pkg=PKG, out=OUT):
    problems = integrity.check_seal(pkg)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    if os.path.exists(out):
        raise SystemExit(f"refusing to overwrite {out}")


def main():
    preflight()
    os.makedirs(OUT)
    progress = os.path.join(OUT, "progress.jsonl")
    codes = []
    for seed in SEEDS:
        for arm, flags in ARMS.items():
            name = f"{arm}-seed{seed}"
            cmd = [PY, RUNNER, *flags, "--seed", str(seed), "--epochs", str(EPOCHS), "--split", "test",
                   "--out", os.path.join(OUT, name + ".json")]
            r = integrity.run_with_receipt(cmd, os.path.join(OUT, name + ".receipt.json.gz"), timeout=1200, inputs=[RUNNER])
            codes.append(r["returncode"])
            integrity.append_progress(progress, {"run": name, "returncode": r["returncode"], "seconds": r["seconds"]})
    import analyze
    summary = analyze.summarize(OUT, SEEDS)
    with integrity.open_new(os.path.join(PKG, "results", "extension-summary.json")) as f:
        json.dump(summary, f, indent=1)
    outputs = sorted(os.path.relpath(os.path.join(OUT, n), PKG) for n in os.listdir(OUT))
    with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0 if all(c == 0 for c in codes) else 1,
                   "outputs": outputs + ["results/extension-summary.json"]}, f, indent=1)


if __name__ == "__main__":
    main()
