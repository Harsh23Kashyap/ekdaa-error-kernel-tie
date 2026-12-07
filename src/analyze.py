"""Primary analysis for PROTOCOL.md: paired per-seed difference in test accuracy, tied minus independent error kernels."""
import json
import math
import os
import sys

from scipy import stats

MARGIN = 1.0


def load(run_dir, arm, seeds):
    return [json.load(open(os.path.join(run_dir, f"{arm}-seed{s}.json"))) for s in seeds]


def paired(a, b):
    diffs = [x - y for x, y in zip(a, b)]
    n = len(diffs)
    mean = sum(diffs) / n
    sd = math.sqrt(sum((d - mean) ** 2 for d in diffs) / (n - 1)) if n > 1 else float("nan")
    half = stats.t.ppf(0.975, n - 1) * sd / math.sqrt(n) if n > 1 else float("nan")
    return {"n": n, "diffs": diffs, "mean": mean, "sd": sd, "ci95": [mean - half, mean + half]}


def verdict(ci, margin=MARGIN):
    lo, hi = ci
    if lo > margin:
        return "tied better than independent by more than the margin"
    if hi < -margin:
        return "independent better than tied by more than the margin"
    if lo >= -margin and hi <= margin:
        return "tie within the margin"
    return "inconclusive"


def summarize(run_dir, seeds):
    arms = {arm: load(run_dir, arm, seeds) for arm in ("bp", "ekdaa-tied", "ekdaa-independent")}
    acc = {arm: [r["eval_acc"] for r in rows] for arm, rows in arms.items()}
    primary = paired(acc["ekdaa-tied"], acc["ekdaa-independent"])
    primary["verdict"] = verdict(primary["ci95"])
    final_cos = {}
    for arm in ("ekdaa-tied", "ekdaa-independent"):
        per_seed = [r["history"][-1]["alignment"] for r in arms[arm]]
        final_cos[arm] = {"lower4_mean": [sum(c[:4]) / 4 for c in per_seed], "top": [c[4] for c in per_seed]}
    lower = {arm: sum(v["lower4_mean"]) / len(v["lower4_mean"]) for arm, v in final_cos.items()}
    final_cos["check_passed"] = lower["ekdaa-tied"] > 0.8 and lower["ekdaa-independent"] < 0.2
    return {"seeds": list(seeds), "accuracy": acc, "primary_tied_minus_independent": primary,
            "secondary_bp_minus_tied": paired(acc["bp"], acc["ekdaa-tied"]),
            "secondary_bp_minus_independent": paired(acc["bp"], acc["ekdaa-independent"]),
            "mechanism_final_mean_cosine": final_cos, "margin_points": MARGIN}


if __name__ == "__main__":
    run_dir, seeds = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
    print(json.dumps(summarize(run_dir, seeds), indent=1))
