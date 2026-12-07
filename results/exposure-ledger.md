# Exposure ledger

Which data each step saw, before the seal. The evaluation cohort is the 10,000-image Fashion-MNIST test set.

| Date | Step | Training images | Scored on | Test set exposure |
|---|---|---|---|---|
| 2026-12-02 | Preflight smoke, EKDAA tied, seed 0, 1 epoch | train 0 to 9,999 | dev slice, train 55,000 to 59,999 | none |
| 2026-12-02 | Baseline, BP and EKDAA tied, seeds 0 to 2, 5 epochs | train 0 to 9,999 | dev slice | none |
| 2026-12-02 | Discriminating-power check, EKDAA independent, seeds 0 to 2, 5 epochs | train 0 to 9,999 | dev slice | none |
| 2026-12-02 | Unit test `test_test_split_has_10000_images` | none | none | file read and array shape checked; no model scored, no label statistics looked at |

Seeds 0 to 2 were used for design. The sealed run uses seeds 100 to 113, never used before the seal.

## After the seal

| Date | Step | Training images | Scored on | Test set exposure |
|---|---|---|---|---|
| 2026-12-02 | Sealed extension, 3 arms x seeds 100 to 113, 5 epochs | train 0 to 9,999 | test set, 10,000 images | 42 of 42 runs scored |
| 2026-12-02 | Clean rerun into results/rerun (validate/rerun_clean.py run), same seeds and command | train 0 to 9,999 | test set, 10,000 images | 34 of 42 runs scored; the job stopped when its session ended (last output 10:00 +0530). Not rerun into the same directory. |
| 2026-12-05 | Rerun comparison (validate/rerun_clean.py compare), read only | none | none | no new scoring; 34 of 34 completed runs outside the 0.1-point tolerance, recorded in results/rerun.json and results/rerun-disposition.json |

| 2026-12-05 | Audit and verification (stages 17 and 20), read only | none | none | no new scoring; no run started |
