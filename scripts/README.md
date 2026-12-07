# scripts

- `run_baseline.py`: development baseline (BP and tied EKDAA, seeds 0 to 2).
- `run_devcheck.py`: discriminating check (independent EKDAA, seeds 0 to 2) used to size the cohort.
- `run_extension.py`: the sealed extension, 3 arms x seeds 100 to 113. It refuses to start if the seal is broken or results/extension exists. It has already run once; do not run it again into the same outputs.
