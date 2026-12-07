# Environment setup

Tested on an Apple M4 Pro laptop (arm64, macOS, CPU only) on 2026-12-02.

1. Python 3.11 and uv (0.11.31 here).
2. From this folder: `uv sync --python python3.11`. This installs the pins in `uv.lock` (TensorFlow 2.15.1, numpy 1.26.4, scipy 1.13.1, pillow 10.4.0, pytest 8.3.3) into `.venv`.
3. Upstream code: `git clone https://github.com/tzee/EKDAA-Release` into `../../../cache/EKDAA-Release` and check out commit 9d02211a97f111920983290bba756b8084988ed7 (MIT License). The driver adds it to `sys.path`; no upstream file is edited.
4. Data: download the four Fashion-MNIST files (`train-images-idx3-ubyte.gz`, `train-labels-idx1-ubyte.gz`, `t10k-images-idx3-ubyte.gz`, `t10k-labels-idx1-ubyte.gz`) from `https://storage.googleapis.com/tensorflow/tf-keras-datasets/` into `../../../cache/datasets/fashion-mnist/`. `src/fmnist_run.py` checks each sha256 before use.
5. Smoke check: `.venv/bin/python ../src/fmnist_run.py --rule ekdaa --seed 0 --epochs 1 --out /tmp/smoke.json` (about 12 seconds here).

TensorFlow 2.16 or later (Keras 3) does not work with the upstream code: its `update()` passes three variable sets through one optimizer instance.
