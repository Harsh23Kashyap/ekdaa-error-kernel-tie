import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analyze  # noqa: E402
import fmnist_run  # noqa: E402


def test_dev_slice_is_disjoint_from_training_images():
    train_x, train_y, dev_x, dev_y = fmnist_run.load_split("dev")
    assert train_x.shape == (10000, 28, 28, 1) and dev_x.shape == (5000, 28, 28, 1)
    assert fmnist_run.TRAIN_N <= fmnist_run.DEV_START


def test_test_split_has_10000_images():
    _, _, test_x, test_y = fmnist_run.load_split("test")
    assert test_x.shape[0] == 10000 and test_y.shape[0] == 10000


def test_runner_refuses_to_overwrite(tmp_path):
    out = tmp_path / "r.json"
    out.write_text("{}")
    with pytest.raises(SystemExit):
        fmnist_run.main(["--rule", "bp", "--seed", "0", "--out", str(out)])
    assert out.read_text() == "{}"


def test_untie_breaks_the_transpose_copy():
    code = (
        "import sys; sys.path.insert(0, %r); import fmnist_run, json;"
        "m = fmnist_run.build('ekdaa', 0.1, 'tied'); a = fmnist_run.alignment(m);"
        "fmnist_run.untie_error_kernels(m); b = fmnist_run.alignment(m); print(json.dumps([a, b]))"
    ) % os.path.join(PKG, "src")
    py = os.path.join(PKG, "environment", ".venv", "bin", "python")
    out = subprocess.run([py, "-c", code], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    tied, untied = json.loads(out)
    assert len(tied) == 5 and all(c > 0.999 for c in tied)
    assert all(abs(c) < 0.2 for c in untied)


def test_paired_verdicts():
    assert analyze.verdict([1.5, 3.0]).startswith("tied better")
    assert analyze.verdict([-3.0, -1.5]).startswith("independent better")
    assert analyze.verdict([-0.5, 0.5]) == "tie within the margin"
    assert analyze.verdict([-0.5, 1.5]) == "inconclusive"
    p = analyze.paired([90.0, 91.0, 92.0], [89.0, 89.0, 89.0])
    assert p["n"] == 3 and np.isclose(p["mean"], 2.0)


def test_extension_refuses_without_valid_seal(tmp_path):
    import run_extension
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "a.txt").write_text("x")
    (pkg / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit):
        run_extension.preflight(str(pkg), str(pkg / "results" / "extension"))
