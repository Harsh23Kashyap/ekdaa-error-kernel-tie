# Findings

Paper: Zee, Ororbia, Mali and Nwogu, "A Robust Backpropagation-Free Framework for Images" (EKDAA), TMLR 2023, arXiv 2206.01820v2. Code: github.com/tzee/EKDAA-Release at commit 9d02211 (MIT). Data: Fashion-MNIST.

## Question

The released code sets each error kernel E to the transpose of the forward weights W when the layer is built (`library/EKDAA_model.py`, `add_weights`). Section 4.1 of the paper describes E as Glorot-random. We asked whether this tie changes test accuracy, comparing tied E with independent Glorot-random E under one sealed protocol.

## Primary result

Inconclusive. Over 14 seeds (100 to 113), test accuracy with tied E minus test accuracy with independent E averaged -2.12 points (sd 2.52), 95% t interval [-3.58, -0.67]. The interval crosses the -1.0-point margin bound, so the protocol's verdict rule gives "inconclusive". Its half-width is 1.45 points, which misses the protocol's 0.6-point precision floor. Independent E scored higher on 10 of 14 seeds. The directional hypothesis, tied E better with a lower bound above +1.0, was not supported. As the protocol requires, no extra seeds were added.

Label: actual local execution, locally frozen, separately implemented local validation. The clean rerun did not match, so none of these numbers are fresh reproduced.

## Control beside it

Mean test accuracy over the same 14 seeds, 10,000 test images each:

| Arm | Mean test accuracy % (n = 14) |
|---|---|
| Backpropagation (BP) | 83.75 |
| EKDAA, tied E (released code) | 77.77 |
| EKDAA, independent E (paper text) | 79.89 |

BP minus tied E: 5.98 points, 95% interval [4.46, 7.50]. BP minus independent E: 3.86 points, 95% interval [2.96, 4.76].

Mechanism check, passed: at the end of training the mean cosine between E and W transpose on the 4 lower weighted layers was 0.938 for tied E and 0.006 for independent E (protocol thresholds above 0.8 and below 0.2). The two arms did differ in the way intended.

## Difference from the paper

Table 2 of the paper reports EKDAA 90.01 +/- 0.11 and BP 89.97 +/- 0.14 on Fashion-MNIST test accuracy (10 trials). In our reduced setup BP led both EKDAA arms by 3.86 to 5.98 points. This comes from a different setup and does not test the paper's result: 10,000 training images instead of 60,000, 5 epochs instead of 50, dropout 0 instead of 0.1 and 0.3, fixed seeds, TensorFlow 2.15.1 on CPU instead of TensorFlow 2.1.0 on a GPU. The repository has no Fashion-MNIST script, so our driver was assembled from Section 4.1 and Table 5. The development baseline was already outside its stated tolerance (BP 85.11, tied EKDAA 80.78, 3 seeds, gap 4.33 against a 1.0-point band), as recorded before the extension ran.

## What failed

- Clean rerun: the rerun stopped after 34 of 42 runs when its session ended, and all 34 returned exit code 0. All 34 differ from the sealed run by more than the 0.1-point tolerance per run (largest 13.15 points, EKDAA tied seed 104; mean signed difference +0.30). Seeds and the locked environment were the same, so per-run test accuracy is not reproducible across processes in this setup. The rerun's primary verdict was not computed because 8 runs are missing. The clean rerun did not match, and this applies to the primary endpoint, the per-arm means and both secondary differences.
- Baseline fidelity: outside tolerance on ordering (4.33-point gap against 1.0) and on EKDAA scale (80.78 against the 84.0 floor).

## Limits

- Reduced scale: 1,000 updates per model, one sixth of the training data.
- Run-to-run variation within one seed is large (up to 13.15 points in the rerun), so the seed-level spread mixes seed effects with process-level nondeterminism.
- One dataset, one network, one learning rate (5e-4, from the paper; the example script uses 1e-3).
- The seed is the unit of analysis; per-image McNemar counts were saved but not computed.

## Unrun

- The 8 missing rerun runs (EKDAA tied and independent at seed 111, all three arms at seeds 112 and 113). They would not change the non-match. If wanted, run them into a new directory under an AMENDMENT only, never into results/rerun.
- The paper-scale baseline (60,000 images, 50 epochs, dropout, 10 trials).
- Frozen E (gamma 0) and a BP learning-rate grid.
- A literature search for later work on EKDAA initialization.
