# Provenance — TIFS Streaming Deepfake Screening: Latency Ablation Experiments

This document records, for reproducibility and revision purposes, exactly where
every artifact behind the ablation-study results (Table 1 and the
batching/latency ablation figures) in the manuscript lives, how it was
produced, and how to regenerate it from scratch.

## 1. Manuscript

- Working title: *A Lyapunov/Queueing-Theoretic Latency Guarantee for
  Streaming Deepfake Screening*
- Target venue: IEEE Transactions on Information Forensics and Security (TIFS)
- Authors:
  - Bambang Sugiantoro (corresponding), UIN Sunan Kalijaga —
    bambang.sugiantoro@uin-suka.ac.id
  - Faiz Akhmad Hafizuddin (alumnus, Informatics), UIN Sunan Kalijaga —
    faizdanisa@gmail.com
  - Equal contribution; no external funding.

## 2. Experiment identity

- SLURM job ID: **7820**, job name `tifs_ablation`
- Cluster: UIN Sunan Kalijaga HPC (`login-localhpc`, Open OnDemand at
  `hpc.uin-suka.ac.id`)
- Partition: `l40s` — 1 node, 4 CPUs, 16G RAM, 1× NVIDIA L40S GPU
  (`--gres=gpu:l40s:1`)
- Scheduled wall-clock limit: 02:00:00; actual run: **2026-12-22 23:20:50 →
  23:27:20 (local, UTC+7), elapsed 00:06:30**
- Working directory on the cluster: `~/deepfake/tifs_ablation/`
- Entry point: `submit.sh` → `python3 -u bench_ablation.py` (run inside the
  `~/venv_df` virtual environment)

## 3. File inventory and checksums (MD5)

All files below were transcribed byte-for-byte from the HPC working directory
and verified against MD5 checksums computed on the cluster itself. Every
checksum below matches the HPC ground truth exactly.

| File | Bytes | MD5 | What it is |
|---|---|---|---|
| `bench_ablation.py` | 4891 | `5626a2276164c08a59eeb8155efbb071` | The experiment driver script (SLURM job 7820's actual code). Runs the per-batch-size latency sweep (Table 1), the (B_max, T_flush) ablation grid, and the no-batching / drop-tail baselines. |
| `submit.sh` | 307 | `2896f520a381910086bbd1d0beed22e9` | SLURM batch script that launches `bench_ablation.py` under job 7820. |
| `table1_extended.json` | 3014 | `c3e7d22b95115c94613c0e2e473109f7` | Per-batch-size latency statistics (mean/p50/p95/p99/max) for B_max ∈ {1,2,4,8,12,16,20,24,28,32,40,48,56,64,80,96,112,128}. Source for the manuscript's extended Table 1. |
| `ablation_grid.json` | 6080 | `b4da24f1da45bcfd9c5c7ed9cebf6df7` | Full (B_max, T_flush_ms) ablation grid: B_max ∈ {16,32,48,64} × T_flush_ms ∈ {0,4,8,16}, 16 configurations, each with wall-clock time, arrival/drop counts and latency percentiles. Source for the ablation-study figure/table. |
| `baselines.json` | 829 | `30e115855a5f46bc511d9220ae65a77e` | The two baseline configurations: `no_batching_Bmax1` (B_max=1, no batching) and `drop_tail_Bmax32_cap64` (B_max=32, drop-tail buffer, cap=64). Used for the baseline-comparison rows in the manuscript. |
| `run_7820.out` | 6276 | `cb60d6e90508af3ea23418d320dd2b70` | Full stdout of SLURM job 7820: GPU identification, Table-1 sweep, ablation grid, and both baselines, in the exact order the script printed them (`PART1_DONE`, `PART2_DONE`, `PART3_DONE ALL_DONE` markers included). |
| `run_7820.err` | 147 | `88c4f88b310e02a2a6703d22090daa2f` | Full stderr of SLURM job 7820: a single tqdm progress bar from the model/weights loading step (0% → 100%, 398/398 steps). |

`table1_extended.json`, `ablation_grid.json` and `baselines.json` are each the
`json.dump(...)`-produced JSON objects exactly as printed/saved by
`bench_ablation.py` (no trailing newline on the final line, matching Python's
default `json.dump` behaviour).

## 4. Mapping to the manuscript

| Manuscript element | Source file(s) |
|---|---|
| Table 1 (per-batch-size latency) | `table1_extended.json`, cross-checked against the `n= ...` lines in `run_7820.out` |
| Ablation study (B_max × T_flush sweep) | `ablation_grid.json` |
| Baseline comparison (no-batching vs. drop-tail) | `baselines.json` |
| Reported GPU / hardware | `run_7820.out` line 1 (`GPU: NVIDIA L40S`), `submit.sh` (`--gres=gpu:l40s:1`) |
| Reported wall-clock / job metadata | SLURM `sacct` record for job 7820 (Section 2 above) |

## 5. How to regenerate

On a SLURM cluster with an NVIDIA L40S (or compatible) GPU and a Python
environment matching `~/venv_df` (the dependencies `bench_ablation.py`
imports):

```bash
cd ~/deepfake/tifs_ablation
sbatch submit.sh
```

This reproduces `run_7820.out` / `run_7820.err` (modulo wall-clock timing,
which is hardware- and load-dependent) and regenerates
`table1_extended.json`, `ablation_grid.json` and `baselines.json` in the same
working directory. The random arrival-process seed, if any, is whatever
`bench_ablation.py` sets internally — see the script for details; this
provenance file does not alter or second-guess the script's own logic.

To re-verify any file against this provenance record:

```bash
md5sum bench_ablation.py submit.sh table1_extended.json ablation_grid.json \
       baselines.json run_7820.out run_7820.err
```

and compare against Section 3's table.

## 6. Where else these files live

- **GitHub**: https://github.com/bambangsugiantoro/tifs-deepfake-latency-ablation
  (public, MIT-licensed code / CC BY 4.0 data, all 10 files committed).
- **Zenodo DOI**: **10.5281/zenodo.25538011** (https://doi.org/10.5281/zenodo.25538011),
  archiving GitHub release `v1.0.0`. See Section 7.
- **Google Drive**: a copy of this whole folder (code + data + this file) is
  kept at
  https://drive.google.com/drive/folders/1hQfU8cOPPejaw4qGuc_j7Crdyc7Qstii
  for manuscript-revision purposes.
- **Local PC**: a copy is also kept at
  `C:\Users\MyBook Pro L7V\Documents\tifs-deepfake-ablation\` on the author's
  own computer.
- **HPC cluster**: the original, authoritative copy remains at
  `~/deepfake/tifs_ablation/` on `login-localhpc`
  (`hpc.uin-suka.ac.id`), SLURM job 7820.

## 7. GitHub / Zenodo

- GitHub repository: **https://github.com/bambangsugiantoro/tifs-deepfake-latency-ablation**
  (created and populated 2026-12-22, MIT license).
- Latest GitHub release / tag: **v1.0.0**
  (https://github.com/bambangsugiantoro/tifs-deepfake-latency-ablation/releases/tag/v1.0.0),
  published 2026-12-22.
- Zenodo DOI: **10.5281/zenodo.25538011**
  (https://doi.org/10.5281/zenodo.25538011 → https://zenodo.org/records/25538011),
  minted automatically by the Zenodo–GitHub integration when `v1.0.0` was
  published. Archived file: `bambangsugiantoro/tifs-deepfake-latency-ablation-v1.0.0.zip`,
  14.8 kB, MD5 `f7ccdf569d774c69cc7a042b803bb559`.
- Suggested citation:
  > Sugiantoro, B., & Hafizuddin, F. A. (2026). *bambangsugiantoro/tifs-deepfake-latency-ablation: v1.0.0 — TIFS ablation-study artifacts* (v1.0.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25538011
- Note: the Zenodo record's author metadata currently lists only
  `bambangsugiantoro`, since Zenodo pulled author info from the GitHub
  account rather than a citation file. To have both authors show on the
  Zenodo record for future releases, add a `CITATION.cff` file to the repo
  listing both authors before cutting the next release (e.g. `v1.0.1`) —
  Zenodo will then pick it up automatically. This does not affect the DOI
  itself, which already resolves correctly and can be cited now.
     (`paper_tifs.tex`).
