# TIFS Streaming Deepfake Screening — Latency Ablation Experiments

Experiment code, raw logs, and results behind the batching/latency ablation
study in:

> *A Lyapunov/Queueing-Theoretic Latency Guarantee for Streaming Deepfake
> Screening* (submitted to IEEE Transactions on Information Forensics and
> Security)

Bambang Sugiantoro (corresponding) and Faiz Akhmad Hafizuddin, UIN Sunan
Kalijaga.

## Contents

| File | Description |
|---|---|
| `bench_ablation.py` | Experiment driver: per-batch-size latency sweep, (B_max, T_flush) ablation grid, and baseline comparisons. |
| `submit.sh` | SLURM batch script used to launch the experiment (job 7820, 1× NVIDIA L40S GPU). |
| `table1_extended.json` | Per-batch-size latency statistics (manuscript Table 1). |
| `ablation_grid.json` | Full (B_max, T_flush_ms) ablation grid results. |
| `baselines.json` | No-batching and drop-tail baseline results. |
| `run_7820.out` / `run_7820.err` | Raw SLURM job stdout/stderr, kept for full reproducibility and audit. |
| `PROVENANCE.md` | Full provenance record: checksums, SLURM job metadata, regeneration instructions, and mapping to manuscript tables/figures. |

## Reproducing

See [`PROVENANCE.md`](./PROVENANCE.md) for exact regeneration steps and
MD5 checksums to verify data integrity.

```bash
sbatch submit.sh
```

## Data availability

All data needed to evaluate the conclusions in the paper are included in this
repository. A versioned, citable copy of release `v1.0.0` is archived on
Zenodo: **https://doi.org/10.5281/zenodo.25538011** (see `PROVENANCE.md`
Section 7 for the full citation and archive details).

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25538011.svg)](https://doi.org/10.5281/zenodo.25538011)

## License

Code is released under the MIT License (see `LICENSE`). Result data files
(`*.json`, `run_7820.out`, `run_7820.err`) are released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
