# Tied vs independent error kernels in EKDAA

A small study of "A Robust Backpropagation-Free Framework for Images" (EKDAA; Zee, Ororbia, Mali and Nwogu, TMLR 2023, arXiv 2206.01820v2), using its released code (github.com/tzee/EKDAA-Release at commit 9d02211, MIT) on Fashion-MNIST.

## Question
The released code sets each error kernel E to the transpose of the forward weights W when a layer is built (`library/EKDAA_model.py`, `add_weights`). Section 4.1 of the paper describes E as Glorot-random. Does the tie change test accuracy?

## Finding
Inconclusive. Over 14 seeds, test accuracy with tied E minus test accuracy with independent E averaged -2.12 points (sd 2.52), 95% interval [-3.58, -0.67]. Independent E scored higher on 10 of 14 seeds. The sealed hypothesis (tied E better, lower bound above +1.0) was not supported.

Control beside it, mean test accuracy over the same 14 seeds (10,000 test images each): backpropagation 83.75%, tied E 77.77%, independent E 79.89%.

The main limit is that the clean rerun did not match. It stopped after 34 of 42 runs, and all 34 differ from the sealed run by more than 0.1 points (largest 13.15). No number here is labelled fresh reproduced. The setup is also reduced (10,000 training images, 5 epochs, no dropout, TensorFlow 2.15.1 on CPU), so the BP lead of 3.86 to 5.98 points is a setup difference and does not test the paper's Table 2 (EKDAA 90.01, BP 89.97).

## What was done
- Reproduced (reduced scale): BP and EKDAA with the released code, unmodified. The development baseline was outside its stated tolerance; see BASELINE_FIDELITY.md.
- Extended and measured: tied E against independent E, 3 arms x 14 seeds, under the protocol sealed in results/freeze.json before the run. See PROTOCOL.md and FINDINGS.md.
- Validated: validate/validate_extension.py recomputes every number from the raw run files (17 of 17 checks, 10 of 10 planted corruptions rejected).
- Application: the website's seed bench lets you pick a seed, compare it with a second seed, step through the per-seed results and export them as JSON; `website/tools/check_export.py` checks an export against the site data.

## Install and run
1. Environment: follow environment/README.md (Python 3.11, `uv sync --python python3.11` in environment/, upstream clone at the pinned commit, Fashion-MNIST files with sha256 checks).
2. Tests: `environment/.venv/bin/python -m pytest -q tests`
3. Seal check: `PYTHONPATH=../../toolkit python3 -B -m prt check-seal .`
4. Validator: `python3 validate/validate_extension.py` (writes results/extension-validation.json and refuses to overwrite it; run it on a copy).
5. Rerun: `environment/.venv/bin/python -B validate/rerun_clean.py run`, then `python3 validate/rerun_clean.py compare`. A new rerun goes into a new directory under an amendment, never into results/rerun.
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (serves on 127.0.0.1).

## Evidence labels
actual local execution, locally frozen, separately implemented local validation, clean rerun (did not match), released-output replay (the paper's Table 2), authored diagnostic (the code reading), locally QA checked (the site). Per-claim labels are in CLAIMS.md and claims.json.

## Limits
- Reduced scale: 1,000 updates per model, one sixth of the training data.
- Run-to-run variation within one seed is large (up to 13.15 points in the rerun).
- One dataset, one network, one learning rate (5e-4).
- The paper-scale baseline, frozen E and a BP learning-rate grid were not run.

## Licenses and credits
Our code is MIT (LICENSE). EKDAA-Release and Fashion-MNIST are MIT. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

AI tools assisted with the code and the writing; every number comes from the run files in results/. This project is independent and is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
