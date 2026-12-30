# CAMP 2027 | Hourly river-height extension

Read PROTOCOL.md first. The bundled analysis covers the hourly experiment only. The daily study, including its original results, is at https://github.com/Yashraj-Gaikwad/monsoon-runoff-benchmark . The QR opens the expanded explorer.

## Reproduce
Use Python 3.12 with numpy 2.5.5, duckdb 2.0.1, torch 2.16.0 CPU and xgboost 3.5.0. From this directory run the following in order.

    python data.py
    python score.py
    python quality.py
    python verify.py

To refit in a separate copy insert python run.py after data.py. This launches concurrent CPU jobs and replaces saved forecasts. Floating point results can vary. No downloads needed for scoring with dependencies installed. extract.py documents the original subsetting step only and requires the larger parent archive. Skip it.

## Read the results
Filter metrics.csv to site ALL, level danger, lead 6. caught24 / fresh24 counts exact-hour hits after 24 hours below. false_hours counts individual false positives across all eligible hours. last repeats current height, tree is XGBoost, ct5 is a diagonal continuous-time state model. 2 denotes local stage and change, 3 adds local rain, 5 adds upstream stage and change. Seed suffixes are single runs. Saved model arrays are predicted changes in metres ordered by split == 2 in regenerated input.npz, columns 1, 3, 6, 12, 24 h. See score.py for indexing. Bootstrap intervals use only eight river-year blocks. Treat these as exploratory. See sensitivity.csv for exclusions, quality_coverage.csv for missing starts and coverage.csv for station selection.

## Source and limits
Central Water Commission FFS records via https://github.com/diagram-chasing/cwc-flood-forecasts . Archive subset and adapted database under ODbL 1.0 https://opendatacommons.org/licenses/odbl/1-0/ . Threshold metadata and upstream pairings are research assumptions. No operational delay simulation or independent threshold audit. Complete future records are required for scoring, so outages may bias performance. Two previously examined sites, linked river reaches and repeated hours limit generalisation. Do not use for public warnings.
