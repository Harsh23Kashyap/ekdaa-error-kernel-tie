# Substance

## What an expert learns

The released EKDAA code ties each error kernel to the transpose of its forward weights at build, unlike the Glorot-random start in Section 4.1, and in a reduced Fashion-MNIST run (14 seeds, 10,000 images, 5 epochs) removing the tie did not lower accuracy: tied minus independent was -2.12 points, 95% interval [-3.58, -0.67], inconclusive under the sealed 1.0-point margin, and the clean rerun did not match.

## Strongest objection

At 1,000 updates per model, with no dropout and a BP gap of 3.86 to 5.98 points that the paper does not show, this setup may not be in the regime where the paper's parity holds, so the tie could matter differently at 60,000 images and 50 epochs. Per-run accuracy also changed by up to 13.15 points between two processes with the same seed, so process-level nondeterminism is mixed into the seed-level spread and the interval may understate the true uncertainty.

## Auditor verdict

Accept. Checked 2026-12-05 by the auditor (stage 17). The code finding (C1) is a direct quote of `library/EKDAA_model.py` against Section 4.1, and the extension result (C2 to C7) recomputes from the validated raw run files. The package states its two limits beside the numbers: the reduced setup is not a test of Table 2, and the clean rerun stopped at 34 of 42 runs and did not match (all 34 outside 0.1 points). Not parked as thin, but the extension result is one sealed run, not a reproduced one.
