# Reproducibility package

Cap-Aware Gradient Boosting and a Residual Network Hybrid for Day-Ahead Electricity Price and Cleared Volume
Forecasting in the Indian Energy Exchange (IJIES, revision R1).

## Contents

| Folder | What it holds |
|---|---|
| `Data_IEX_DAM/source_manifest.csv` | Dated manifest of the 114 exported monthly files (hourly and 15-minute views): rows, first and last delivery date, download date, size and SHA-256. The files used in the study, `DAM_1h/IEX_DAM_1h_ALL.csv` and `DAM_15min/IEX_DAM_15min_ALL.csv` (public IEX market-snapshot data, delivery days 1 April 2022 - 6 November 2026; the study uses the hours from 4 April 2022), are included; `scripts/download_iex_dam.py` rebuilds them from the public IEX pages, and the checksums let you confirm that a new download matches ours. |
| `scripts/download_iex_dam.py` | Rebuilds the hourly and 15-minute data files from the public IEX market-snapshot pages. |
| `docs/PSEUDOCODE.md` | Step-by-step pseudocode of the inputs, transformation, both proposed methods, the comparators and the evaluation. |
| `config/` | `experiment_config.json` (data conventions, cap schedule and label, transformation, all hyper-parameters, seeds, epoch and checkpoint rules, out-of-fold settings, evaluation definitions), `refit_timestamps.csv` (every monthly re-fit and when it is available), `run_info_all_origins.json` (settings and run times recorded by each run). |
| `forecasts/` | 6 files `forecasts_<origin>_<target>.csv`: delivery time, delivery date and hour, issue time (D-1 12:00 IST), re-fit month, actual value, the forecasts of every model, and for the price the cap in force and the cap label. |
| `results/` | `main_run/` (outputs of the main experiment, including the test forecasts of Tables 7-14), `rolling/`, `post_hoc/`, `post_hoc2/`, `extra/` (outputs of the revision analyses). |

## How to use

1. The data files are in `Data_IEX_DAM/`. To rebuild them from the source run
   `python scripts/download_iex_dam.py Data_IEX_DAM/DAM_1h 2022-04 2026-11-06 --hourly` (and without `--hourly` into
   `Data_IEX_DAM/DAM_15min`), then compare the files with `Data_IEX_DAM/source_manifest.csv`.
2. The files in `forecasts/` hold the actual values and the forecasts of every model, so all accuracy measures,
   paired comparisons and decision tables of the paper can be recomputed from them with the definitions in
   `config/experiment_config.json` and `docs/PSEUDOCODE.md`.

## Code availability

The full implementation code is available from the corresponding author on reasonable request.
