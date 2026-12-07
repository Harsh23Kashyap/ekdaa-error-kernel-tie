# Data and licenses

| Item | Source | Version | License | In this package |
|---|---|---|---|---|
| Our code (src, scripts, tests, validate, website) | this package | 2026-12-05 | MIT (LICENSE) | yes |
| EKDAA-Release | https://github.com/tzee/EKDAA-Release | commit 9d02211a97f111920983290bba756b8084988ed7 | MIT | no; cloned into the shared cache by environment/README.md step 3, unmodified |
| Fashion-MNIST | https://github.com/zalandoresearch/fashion-mnist, files from https://storage.googleapis.com/tensorflow/tf-keras-datasets/ | 4 gz files, sha256 checked by src/fmnist_run.py | MIT | no; downloaded into the shared cache |
| Paper PDF (arXiv 2206.01820v2) | https://arxiv.org/abs/2206.01820v2 | v2 | arXiv distribution license | no; kept in private/ only |
| Python dependencies | PyPI, pinned in environment/uv.lock | TensorFlow 2.15.1, numpy 1.26.4, scipy 1.13.1, pillow 10.4.0, pytest 8.3.3 | Apache 2.0, BSD, BSD, HPND, MIT | lock file only |
| Website build tools | npm, pinned in website/package-lock.json | Vite 7, TypeScript 5.9 | MIT, Apache 2.0 | lock file only |

Run outputs in results/ are our own and fall under the MIT license. No personal data is used.
