# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop (arm64, CPU only).

## Tools

| Tool | Version | Install command used |
|---|---|---|
| Python | 3.11.15 (Homebrew) | preinstalled |
| uv | 0.11.31 | preinstalled |
| TensorFlow | 2.15.1 | `uv lock --python /opt/homebrew/bin/python3.11 && uv sync --python /opt/homebrew/bin/python3.11` in `environment/` |
| numpy, scipy, pillow, pytest | 1.26.4, 1.13.1, 10.4.0, 8.3.3 | same |

Lockfile: `environment/uv.lock` (sha256 74f9b860dcbc1ab4c4419a7c409c5676ed1dfc6b0b18e57be7a2dd87d40de097), from `environment/pyproject.toml`.

opencv-python and imutils, imported by the upstream `library/data_preprocessor.py`, are not installed: the driver does not import that module and shuffles with numpy instead.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| EKDAA-Release (MIT) | commit 9d02211a97f111920983290bba756b8084988ed7 | git commit hash |
| Fashion-MNIST train-images-idx3-ubyte.gz | tf-keras-datasets mirror | 3aede38d61863908ad78613f6a32ed271626dd12800ba2636569512369268a84 |
| train-labels-idx1-ubyte.gz | same | a04f17134ac03560a47e3764e11b92fc97de4d1bfaf8ba1a3aa29af54cc90845 |
| t10k-images-idx3-ubyte.gz | same | 346e55b948d973a97e58d2351dde16a484bd415d4595297633bb08f03db6a073 |
| t10k-labels-idx1-ubyte.gz | same | 67da17c76eaffca5446c3361aaab5c3cd6d1c2608764d35dfb1850b086bf8dd5 |

## Preflight

1. TensorFlow 2.16.2 (Keras 3): the one-epoch EKDAA smoke run failed in `update()` with "This optimizer can only be called for the variables it was originally built with" (log kept at `results/preflight/smoke-ekdaa-tf2.16-failed.log`).
2. TensorFlow 2.15.1 with `tf.keras.optimizers.legacy.SGD`: one epoch of EKDAA on 10,000 images took 5.0 seconds of training (11.7 seconds wall time including start-up), 78.70% accuracy on the 5,000-image development slice, no upstream error message (`results/preflight/smoke-ekdaa.json` and `.log`).
3. Disk: the package is 1.3 GB, almost all of it the TensorFlow environment in `environment/.venv` (under the 3 GB package cap), plus a 31 MB dataset in the shared cache.

## Fit

At about 5 seconds per epoch on 10,000 images, a 5-epoch model takes under 40 seconds, so the 6-model baseline and a 3-arm extension at the cohort size in PROTOCOL.md fit in the package budget.
