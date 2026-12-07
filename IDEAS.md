# Ideas

## Candidates

0. Tied versus independent error-kernel initialization. The released code starts each E as the transpose of W; the paper text says E is drawn independently by Glorot uniform. Run EKDAA both ways at matched seeds and budget, with BP as the reference, and track the E to W-transpose cosine.
1. Frozen versus learned error kernels. Run EKDAA with gamma 0 (E fixed at its initial value) and gamma 0.1 (the code default) at the same seeds, and measure test accuracy and the cosine between each E and the transposed forward weight. Tests the paper's mechanism directly.
2. Matched tuning budget. Give BP and EKDAA the same learning-rate grid (for example 2.5e-4, 5e-4, 1e-3) and compare the best of each. Tests whether the Fashion-MNIST tie survives equal tuning.
3. Seed-paired variance. Run BP and EKDAA at the same 5 seeds and report the paired difference with a confidence interval, instead of two unpaired means.
4. Beta sweep. Vary the target step size beta (0.5, 0.9, 1.0) to see how sensitive the local targets are.

Chosen: candidate 0. It tests the paper's central claim (credit assignment without weight transport) against a discrepancy between the paper and its released code, and it costs 3 models per seed. Candidate 1 is a weaker version of the same question (it removes learning, not the tied start). Candidate 2 needs 6 or more models per seed and does not fit the 2-hour package budget; candidate 3 is folded into the paired design of candidate 0.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is LRA-E (Ororbia and Mali, 2019, "Biologically motivated algorithms for propagating local target representations", AAAI 2019), which EKDAA extends from dense to convolutional layers; Table 2 also reports feedback alignment from a separate implementation, which is not the same as EKDAA with frozen kernels on the same code.

## Chosen hypothesis

EKDAA's BP-level accuracy on Fashion-MNIST in the released code comes from error kernels that start equal to the transposed forward weights. If so, at matched seeds and budget, with E learned (gamma 0.1) in both arms:

- Independent Glorot E (as the paper describes) scores lower than tied E (as the code does) by more than the equivalence margin, and its E to W-transpose cosine starts near 0 and stays well below the tied arm. Supports dependence on weight transport at initialization.
- The two arms tie within the margin while the independent arm's cosine rises over training. Kernel learning recovers alignment on its own; the code discrepancy does not change the result at this scale.
- The arms tie and the independent arm's cosine stays near 0. Accuracy does not need alignment at this scale; the local targets alone carry the signal.
- Independent E scores higher by more than the margin. The tied start hurts.
