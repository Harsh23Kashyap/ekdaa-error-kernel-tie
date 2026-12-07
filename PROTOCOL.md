# Protocol: tied versus independent error-kernel initialization in EKDAA

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `prt seal`. Nothing in this file has been run on the evaluation cohort. Development-slice numbers quoted below are from the baseline and the discriminating-power check (actual local execution, development slice only).

## Question

The released EKDAA code (commit 9d02211) starts every error kernel E as the exact transpose of its forward weight W, while Section 4.1 of the paper says E is drawn by Glorot uniform. Does that tied start change EKDAA's Fashion-MNIST test accuracy at matched seeds and budget?

## Hypothesis

Directional, stated before the run: tied E scores higher than independent E, because the tied start keeps E aligned with W transpose (development slice: final mean cosine 0.94 on the 4 lower weighted layers, n = 3 seeds) while independent E stays unaligned there (0.00 to 0.03). The development slice did not support this (paired tied minus independent 0.66, -1.14, -1.08 points), so a tie is a live outcome; the four outcomes are in IDEAS.md under Chosen hypothesis.

## Data

Fashion-MNIST (MIT License), the four idx gz files with the sha256 values in FEASIBILITY.md, checked by `src/fmnist_run.py` before use. Training images: indices 0 to 9,999 of the 60,000 training images, the same for every arm and seed. Pixels scaled to [0, 1] and shifted by -0.5.

## Evaluation cohort

The 10,000 Fashion-MNIST test images, fixed now. None was scored before the seal (see `results/exposure-ledger.md`). The development slice (training images 55,000 to 59,999) and seeds 0 to 2 were used for design and are not part of the evaluation.

## Methods

- Network as in Section 4.1: conv 32, max-pool, conv 64, max-pool, conv 128, flatten, dense 128, softmax 10; tanh; Glorot uniform W; no biases; dropout 0; batch 50; 5 epochs; legacy SGD with learning rate 5e-4 and momentum 0.9; beta 0.9; gamma 0.1.
- Three arms per seed, each in its own process:
  - `ekdaa-tied`: E as the released code sets it, the transpose of W.
  - `ekdaa-independent`: after the build, each E is replaced by the transpose of a fresh Glorot uniform draw of W's shape (`untie_error_kernels` in `src/fmnist_run.py`).
  - `bp`: backpropagation on the same network, as a reference.
- Seeds 100 to 113 (14 seeds). The seed sets numpy, TensorFlow and the shuffle order, so within a seed the two EKDAA arms start from the same W and see batches in the same order; only E differs.
- Runner: `environment/.venv/bin/python scripts/run_extension.py`, run through `prt heavy`. It checks the seal and refuses to start if `results/extension` exists.

## Control

The tied arm is the control: it is the released code unchanged, with the same data, seeds, budget and hyperparameters as the independent arm. BP at the same seeds and budget is the reference for how far each EKDAA arm is from backpropagation.

## Primary endpoint

Per-seed difference in test accuracy, tied minus independent, in percentage points; the endpoint is the mean over 14 seeds with a 95% t interval. Numerical target for "tied is better": the lower bound of the interval above +1.0 point.

## Analysis plan

- Independent unit: the seed (one full training run per arm). Images within a run are not independent units, because all 10,000 share one trained model.
- Pairing: by seed; no clustering beyond that.
- Equivalence margin for a tie: 1.0 point. Verdicts (`analyze.verdict`): lower bound above +1.0, tied better; upper bound below -1.0, independent better; interval inside [-1.0, +1.0], tie; anything else, inconclusive.
- Sample size: the development check gave a paired sd of 1.02 points (n = 3). The 95% half-width is t(n-1) x 1.02 / sqrt(n): 0.85 at n = 8, 0.65 at n = 12, 0.59 at n = 14, 0.48 at n = 20. Precision floor: half-width at most 0.6 points, so a tie can be declared when the mean is within 0.4 points of 0. n = 14 is the smallest that clears it. Minimum detectable difference for "better" at that n: about 1.6 points (margin plus half-width).
- Discordant-pair floor: not used for the primary endpoint (the unit is the seed, not the image). Per-image correctness is saved for every run, so an exact McNemar count per seed can be computed later; `src/analyze.py` does not compute it.
- Method: `src/analyze.py`, `paired()` and `verdict()`.
- Inconclusive: if the interval straddles a margin bound, the result is reported as inconclusive with the interval, and no extra seeds are added.

## Secondary measures

- Mechanism check: final-epoch cosine between each E and W transpose. The arms differ as intended if the mean over the 4 lower weighted layers is above 0.8 for tied and below 0.2 for independent (development slice: 0.94 and 0.01). If this fails, the primary comparison is reported but not read as a test of the tied start.
- BP minus tied and BP minus independent, paired by seed, with 95% intervals (development slice: 4.33 and 3.81 points).
- Training accuracy and per-epoch test accuracy for every run; seconds per run.

## Costs

42 runs (3 arms x 14 seeds) at about 28 to 31 seconds each on the development slice; scoring 10,000 instead of 5,000 images adds a few seconds per epoch. Estimate 20 to 25 minutes of CPU on this laptop, one job under the heavy lock. Disk under 20 MB of results.

## Rerun tolerance

A clean rerun of the 42 runs with the same seeds must reproduce each run's test accuracy within 0.1 points (TensorFlow CPU kernels may not be bit-exact across processes) and the primary verdict exactly. A changed verdict is reported as a rerun failure.

## Failure handling

- A run that exits non-zero, times out (1,200 seconds) or prints an upstream error message is kept with its receipt and counted as failed; it is not retried within the sealed run. If any seed loses an arm, that seed is dropped from the paired analysis and the drop is reported.
- Any change to code, seeds or analysis after the seal goes into `AMENDMENT-<n>.md` and a new run directory; the first results are never overwritten.

## Validation scope

Validation reads the raw per-run JSON files and recomputes per-run accuracy from `eval_correct` and the endpoint from PROTOCOL.md, without importing `src/`. It covers this network, Fashion-MNIST, 10,000 training images and 5 epochs only. It does not cover the paper's 50-epoch, 60,000-image setting, dropout, CIFAR-10 or SVHN.

## Unrun

- The sealed extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- The paper-scale baseline (60,000 images, 50 epochs, dropout, 10 trials), which might close the 4.3-point BP gap seen at reduced scale: about 50 x 27 seconds per model; not afforded at quick depth.
- Gamma 0 (frozen E) and the learning-rate grid for BP (IDEAS.md candidates 1 and 2).
- A literature search for later work on EKDAA initialization (quick depth).
