# Reproducibility material

Cap-Aware Gradient Boosting and a Residual Network Hybrid for Day-Ahead Electricity Price and Cleared Volume
Forecasting in the Indian Energy Exchange (IJIES, revision R1).

All files are in the top level of this repository.

## Data

| File | What it holds |
|---|---|
| `IEX_DAM_1h_ALL.csv` | Hourly IEX day-ahead market data (public market-snapshot data, delivery days 1 April 2022 - 6 November 2026; the study uses the hours from 4 April 2022). |
| `IEX_DAM_15min_ALL.csv` | The same data in the 15-minute view of the exchange. |
| `source_manifest.csv` | Dated manifest of the 114 exported monthly files (hourly and 15-minute views): rows, first and last delivery date, download date, size and SHA-256. |
| `download_iex_dam.py` | Rebuilds both data files from the public IEX market-snapshot pages. |

## Methods and settings

| File | What it holds |
|---|---|
| `PSEUDOCODE.md` | Step-by-step pseudocode of the inputs, transformation, both proposed methods, the comparators and the evaluation. |
| `experiment_config.json` | Data conventions, cap schedule and label, transformation, all hyper-parameters, seeds, epoch and checkpoint rules, out-of-fold settings and evaluation definitions. |
| `refit_timestamps.csv` | Every monthly re-fit and the time from which it is available. |
| `run_info_all_origins.json` | Settings and run times recorded by each run. |
| `requirements.txt` | Package versions. |

## Forecasts

| File | What it holds |
|---|---|
| `forecasts_<origin>_<target>.csv` (6 files) | Origins O1 (Jul-Dec 2024), O2 (Jan-Jun 2025) and test (1 Jan - 6 Nov 2026); targets Price and Load (cleared volume). Delivery time, delivery date and hour, issue time (D-1 12:00 IST), re-fit month, actual value, the forecasts of every model, and for the price the cap in force and the cap label. |
| `predictions_<origin>_<target>[_cb, _lear].csv`, `run_info_<origin>_<target>[_cb, _lear].json` | Raw outputs of the monthly re-trained models (`_cb`: CatBoost, `_lear`: LEAR) and their run settings. |
| `catboost_tuning_<target>.csv` | Validation results of the CatBoost settings. |

## Results of the revision analyses

| File | Paper |
|---|---|
| `accuracy_by_origin.csv`, `paired_by_origin.csv`, `paired_comparisons.csv` | Accuracy at the three origins and paired comparisons with block-bootstrap intervals (Tables 15-16). |
| `price_common_cap_policy.csv`, `cap_classifier_behaviour.csv` | Cap policy and classifier comparisons (Tables 17-18). |
| `price_cap_event_detection.csv`, `load_high_volume_decision.csv` | Exact cap events and the fixed-threshold high-volume decision task (Tables 19-20). |
| `monthly_market_stats.csv`, `regime_slices.csv`, `supply_limit_evidence.json` | Regime change in 2026 (Section 5.8, Table A4). |
| `persistence_fallback.csv`, `persistence_fallback_chosen.json` | Validated persistence fallback for the volume. |
| `dated_example_2026-03-01.csv`, `unchanged_hours.json`, `facts.json` | Dated forecast example (Table A2) and counts quoted in the text. |

## How to use

1. To rebuild the data from the source run `python download_iex_dam.py DAM_1h 2022-04 2026-11-06 --hourly`
   (and without `--hourly` into `DAM_15min`), then compare the files with `source_manifest.csv`.
2. The `forecasts_*.csv` files hold the actual values and the forecasts of every model, so all accuracy measures,
   paired comparisons and decision tables of the paper can be recomputed from them with the definitions in
   `experiment_config.json` and `PSEUDOCODE.md`.

## Code availability

The full implementation code is available from the corresponding author on reasonable request.
