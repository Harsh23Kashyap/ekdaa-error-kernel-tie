"""Development-slice baseline: BP and EKDAA (released tied init), seeds 0 to 2, 5 epochs, one receipt per run."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUNNER = os.path.join(PKG, "src", "fmnist_run.py")
OUT = os.path.join(PKG, "results", "baseline")

os.makedirs(OUT, exist_ok=True)
for seed in (0, 1, 2):
    for rule in ("bp", "ekdaa"):
        name = f"{rule}-seed{seed}"
        cmd = [PY, RUNNER, "--rule", rule, "--seed", str(seed), "--epochs", "5", "--split", "dev",
               "--out", os.path.join(OUT, name + ".json")]
        r = integrity.run_with_receipt(cmd, os.path.join(OUT, name + ".receipt.json.gz"), timeout=900, inputs=[RUNNER])
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"),
                                  {"run": name, "returncode": r["returncode"], "seconds": r["seconds"]})
