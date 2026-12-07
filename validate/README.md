# validate

- `validate_extension.py`: separately implemented validator. Reads the 42 raw run files, their receipts and the test labels, recomputes the primary endpoint and the mechanism check, and rejects 10 planted corruptions. Imports nothing from src/ or scripts/. It writes results/extension-validation.json and refuses to overwrite it.
- `rerun_clean.py`: `run` repeats the 42 runs into results/rerun with the locked environment; `compare` writes results/rerun.json (0.1-point tolerance per run, exact verdict). The recorded rerun is partial (34 of 42) and did not match.
