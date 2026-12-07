# src

- `fmnist_run.py`: trains one Fashion-MNIST model (BP or EKDAA, tied or independent E) through the upstream library and writes one JSON result file. One process per model, because the upstream classes keep state in class-level lists.
- `analyze.py`: the sealed primary analysis (paired per-seed difference, tied minus independent, 95% t interval, verdict against the 1.0-point margin).

Both files are sealed in results/freeze.json. Do not edit them; a change needs an AMENDMENT and a new seal.
