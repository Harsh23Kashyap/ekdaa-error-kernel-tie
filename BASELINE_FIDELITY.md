# Baseline fidelity

The authors release code but no outputs, logs or checkpoints, so the baseline is the smallest run that can show the reported ordering, on a development slice only.

## Reported

Table 2 of arXiv 2206.01820v2, Fashion-MNIST, mean +/- sd over 10 trials, 50 epochs on 60,000 training images, scored on the 10,000 test images: EKDAA test 90.01 +/- 0.11, BP test 89.97 +/- 0.14 (train 95.83 +/- 0.33 and 95.31 +/- 0.18). The claim checked here is the ordering: EKDAA reaches BP-level accuracy on this network.

## Ours

- Code: upstream zFlow library at commit 9d02211, driven by `src/fmnist_run.py` (the repo has no Fashion-MNIST script).
- Network as in Section 4.1: conv 32, pool, conv 64, pool, conv 128, flatten, dense 128, softmax 10; tanh; Glorot uniform; batch 50; SGD learning rate 5e-4, momentum 0.9 for both rules.
- Differences from the paper: 10,000 training images (indices 0 to 9,999) instead of 60,000; 5 epochs instead of 50 (1,000 updates per model); dropout 0 instead of 0.1 and 0.3 (the upstream BP dropout overwrites the weights with the masked weights); 3 fixed seeds (0, 1, 2) instead of 10 system-time seeds; TensorFlow 2.15.1 on CPU with the legacy SGD optimizer instead of TensorFlow 2.1.0 on a Tesla P4; error kernels initialized as the released code does (E set to the transpose of W, see Verdict).
- Scored on a development slice of 5,000 training images (indices 55,000 to 59,999), disjoint from the training images. The test set is not touched.

## Tolerance

Stated before running:

1. Ordering: the mean development accuracy of EKDAA is within 1.0 point of BP over the 3 seeds (paper gap 0.04 points; our runs are shorter, so a wider band).
2. Scale: each method reaches at least 84.0% mean development accuracy (Figure 3 shows both near 90% test accuracy after about 10 full-data epochs; we use one sixth of the data for 5 epochs).
3. No run prints an upstream error message or exits early.

Within tolerance on all 3 counts means the pipeline reproduces the ordering at reduced scale.

## Verdict

Run 2026-12-02 (actual local execution, development slice, 6 models, receipts in `results/baseline/*.receipt.json.gz`, per-run JSON with per-image correctness in `results/baseline/*.json`).

| Arm | Seed 0 | Seed 1 | Seed 2 | Mean +/- sd (n = 3) |
|---|---|---|---|---|
| BP, dev accuracy % | 85.02 | 85.36 | 84.94 | 85.11 +/- 0.22 |
| EKDAA (tied E), dev accuracy % | 81.00 | 80.56 | 80.78 | 80.78 +/- 0.22 |

Paired BP minus EKDAA: 4.33 +/- 0.42 points (3 of 3 seeds favour BP). Training accuracy after 5 epochs: BP 85.86, 87.11, 86.44; EKDAA 81.37, 81.25, 80.63.

1. Ordering: outside tolerance. EKDAA trails BP by 4.33 points against a 1.0-point band.
2. Scale: BP within (85.11 against the 84.0 floor); EKDAA outside (80.78).
3. No upstream error message in any of the 6 receipts; all exit codes 0.

Discrepancy decision: at one sixth of the data, 5 of 50 epochs and no dropout, the pipeline does not reproduce the paper's tie; EKDAA dev accuracy rose between epochs 4 and 5 in 3 of 3 seeds (per-epoch curves in the JSON files), so the tie may need the full budget, which this package cannot afford (about 50 x 27 seconds per model on 55,000 images, 3 arms, several seeds). The full-budget run is recorded as unrun. The extension does not depend on the tie: its primary endpoint compares two EKDAA arms with each other at matched seeds, and BP is kept only as a reference. The baseline does confirm that the released EKDAA code trains (80.8% against 10% chance) and that its E stays aligned with W transpose (final mean cosine per layer 0.83 to 1.00 over the 5 weighted layers, 3 of 3 seeds).
