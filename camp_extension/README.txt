CAMP 2027 | Exploratory extension | Reproduction notes
================================================
Read CAMP-experiment-report.pdf first. Two distinct studies, no combined hourly conservation model. See the v3.0.0 release ZIP for station subsets and daily weights.
Data: Central Water Commission, India, via diagram-chasing/cwc-flood-forecasts, ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/).
https://github.com/diagram-chasing/cwc-flood-forecasts
https://cwc.gov.in/sites/default/files/sopapril2025.pdf#page=12
CAMELS-IND v2.2: https://doi.org/10.5281/zenodo.14999580
Reproduction: preserve the folder tree. Run from its parent with Python 3.12, torch 2.16.0 CPU, numpy 2.5.5 and duckdb 2.0.1.
python camp_extension/score.py recomputes scores from included CSVs without retraining (numpy only).
For training, obtain the original five CAMELS-IND gauge files and tables under camels-input using runoff-benchmark/fetch_camels.py and its instructions. Run python camp_extension/daily.py then audit.py. This is a custom two-store state model, not MC-LSTM. The saved daily model 'mean' is the three-seed ensemble. All daily errors in mm/day.
For the hourly script place hourly.parquet and stations.parquet in camp_extension, then run python camp_extension/hourly.py followed by score.py. The supplied station subset can be copied to the two exact file names. The unabridged source files change over time; see files.md. Frozen subset contains just four gauges and HHS/MPS for monsoon months. Hourly level errors are in metres. The first hours of June with insufficient in-season history are unavailable. No interpolation. Rain is only supplied when newly observed. HHS is gauge stage, not discharge. Reported observations may have been revised; no real-time feed delay was simulated.
Ridge is standardized ridge regression (fixed unit penalty including intercept). GRU forecasts the change from issue level; ensemble predictions average three initializations. Both use target station, upstream stage and local precipitation. Validation MAE selects epoch. In hourly_fits.json, fields are target, horizon, seed, epoch, validation MAE, training, validation, test counts. Results are exploratory: data ranges and availability were inspected when choosing sites, and the daily test period was reused. Archive quality, operating thresholds and datum require field verification before any practical warning use.
In hourly_results.csv onset means a scored hour at or above threshold preceded by an observed hour below it. clean_onsets additionally require a below-threshold issue and every intermediate hour below with available scored records. High/false/miss are hour counts, not independent events. Lead refers to nominal target horizon. See scripts for exact filters.
Original archive SHA-256:
hourly.parquet 57b71f7cba501e2218278f458c61f8002f21d971dd644d60bc5a0a47838e6e66
stations.parquet 6fa5c8dee55a7c33ac1fbf5ad813b4a334e696773fc717ed11a413287c864c33
