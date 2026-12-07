# Claims

Every sentence and number for the site or the email, with its evidence label and pointer. Machine copy: claims.json.

## C1

The released EKDAA code sets each error kernel E to the transpose of the forward weights W at build, while Section 4.1 of the paper describes E as Glorot-random.

- Label: authored diagnostic
- Evidence: SOURCES.md, GAP.md
- Display values: 4.1

## C2

Over 14 seeds, tied E minus independent E test accuracy averaged -2.12 points (sd 2.52), 95% interval [-3.58, -0.67]: inconclusive under the sealed protocol.

- Label: actual local execution; locally frozen; separately implemented local validation; clean rerun did not match
- Evidence: results/extension-summary.json#/primary_tied_minus_independent, results/extension-validation.json
- Display values: 14, -2.12, 2.52, -3.58, -0.67

## C3

The interval crosses the -1.0-point margin bound and its half-width of 1.45 points misses the 0.6-point precision floor.

- Label: actual local execution; locally frozen; separately implemented local validation; clean rerun did not match
- Evidence: results/extension-summary.json#/primary_tied_minus_independent/ci95, results/extension-summary.json#/margin_points, PROTOCOL.md
- Display values: -1.0, 1.45, 0.6

## C4

Independent E scored higher on 10 of 14 seeds.

- Label: actual local execution; locally frozen; separately implemented local validation; clean rerun did not match
- Evidence: results/extension-summary.json#/primary_tied_minus_independent/diffs
- Display values: 10, 14

## C5

Mean test accuracy over 14 seeds: BP 83.75, EKDAA tied E 77.77, EKDAA independent E 79.89.

- Label: actual local execution; locally frozen; separately implemented local validation; clean rerun did not match
- Evidence: results/extension-summary.json#/accuracy
- Display values: 14, 83.75, 77.77, 79.89

## C6

BP minus tied E: 5.98 points [4.46, 7.50]; BP minus independent E: 3.86 points [2.96, 4.76].

- Label: actual local execution; locally frozen; separately implemented local validation; clean rerun did not match
- Evidence: results/extension-summary.json#/secondary_bp_minus_tied, results/extension-summary.json#/secondary_bp_minus_independent
- Display values: 5.98, 4.46, 7.50, 3.86, 2.96, 4.76

## C7

Final mean cosine between E and W transpose on the 4 lower weighted layers: 0.938 tied, 0.006 independent (thresholds above 0.8 and below 0.2).

- Label: actual local execution; separately implemented local validation
- Evidence: results/extension-summary.json#/mechanism_final_mean_cosine
- Display values: 4, 0.938, 0.006, 0.8, 0.2

## C8

The paper reports Fashion-MNIST test accuracy of 90.01 +/- 0.11 for EKDAA and 89.97 +/- 0.14 for BP over 10 trials.

- Label: released-output replay
- Evidence: SOURCES.md, BASELINE_FIDELITY.md
- Display values: 90.01, 0.11, 89.97, 0.14, 10

## C9

Our setup differs from the paper: 10,000 training images instead of 60,000, 5 epochs instead of 50, dropout 0 instead of 0.1 and 0.3, TensorFlow 2.15.1 on CPU.

- Label: locally frozen
- Evidence: PROTOCOL.md, BASELINE_FIDELITY.md
- Display values: 10,000, 60,000, 5, 50, 0, 0.1, 0.3, 2.15.1

## C10

The development baseline was outside tolerance: BP 85.11, tied EKDAA 80.78 over 3 seeds, a 4.33-point gap against a 1.0-point band.

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md
- Display values: 85.11, 80.78, 3, 4.33, 1.0

## C11

The clean rerun did not match: it stopped after 34 of 42 runs, and all 34 differ from the sealed run by more than 0.1 points (largest 13.15).

- Label: clean rerun
- Evidence: results/rerun.json#/run_status, results/rerun.json#/max_abs_diff_points, results/rerun-disposition.json
- Display values: 34, 42, 0.1, 13.15
