# Protocol and reproduction

The original comparison is frozen in runoff-benchmark/results/results.json and held-out-predictions.csv. Follow-ups were designed after reviewing this test period. They explore sensitivity on the same five gauges and years. They are not independent confirmation.

## Environment

Use CPython 3.12.16, CPU PyTorch and NumPy pinned in requirements.txt. The original environment was not locked, so the new reference runs can differ slightly. The main grid uses three threads per fit. The zero-sensitive comparison uses one thread for both its reference and its intervention. Small floating-point differences can change the best epoch. Use results/diagnostics.json for replication discrepancies. Only the sensitivity pairs have archived state dictionaries. Load trusted local state dictionaries into benchmark.RunoffGRU with torch.load(path, weights_only=True, map_location="cpu").

Run from the repository root in an isolated environment. On machines with fewer cores pass --jobs 1 to experiments.py. The following writes reruns under an ignored directory.

```sh
python -m pip install -r requirements.txt
cd runoff-benchmark
python fetch_camels.py data
python fetch_camels.py data 15003 15005 15007 15008 15030
python benchmark.py data --output rerun
python experiments.py data --output rerun/experiments
python sensitivity.py data --output rerun/experiments
python check_proxy.py data --out rerun/experiments
python diagnostics.py --results rerun
```

If byte ranges or the archive size change, obtain CAMELS_IND_Catchments_Streamflow_Sufficient.zip from [Zenodo](https://doi.org/10.5281/zenodo.14999580). Extract the three attributes_csv files named in fetch_camels.BASE_FILES, streamflow_timeseries/streamflow_observed.csv and catchment_mean_forcings/{gauge}.csv for each of the five gauge IDs. Place all nine CSV files directly under data. Check the version and the included input checksums before comparing. No raw archive is committed.

## Controls and scoring

* Frozen windows use 14 days ending on issue day. Training before 2010 uses all seasons. Validation uses June–September 2010–2014. Test targets are restricted to June–September 2015–2020 inclusive, with eligible records through 2018. Splits are chronological within gauges. Overlapping inputs can use earlier observed test flows.
* Storage channels use an arbitrary scale of 20 mm. The gauge-specific training monsoon 90th percentile scales target and flow, while the 95th defines high flow. The GRU has four inputs, 20 hidden units, a scalar linear head and softplus. Matched seeds 42, 123, 2026, AdamW at 0.003, 18 epochs, clip norm 2, batch 384. Some checkpoints reached epoch 18, so convergence is unproven.
* Fit loss is Smooth L1 with beta 0.5 in normalised units. The added term applies the same loss to positive excess over the proxy. Target-day rain is privileged information in that term and in hindsight diagnostics. No inference-time cap or observed future forcing is applied.
* Storage ablation uses four configurations (two channels masked to zero or present, crossed with weights 0 and 1). Keeping all dimensions and examples fixed isolates direct access to the engineered features. At weight 1 even a masked model still uses storage in the training target for the penalty.
* Weight sweep uses 0, 0.01, 0.1, 0.5, 1, 2, 5 with stores. Each seed retains the epoch with the lowest validation fit loss excluding the penalty. Rank by mean of these minima, breaking ties in grid order. Test forecasts are averaged across seeds before scoring. Two configurations overlap the ablation, for 9 unique configurations and 27 fits.
* The sensitivity control refits both original configurations on one thread, then removes training windows containing any zero runoff input or zero target and refits. It preserves all validation and test days, scaling and upstream storage calculations. This also changes the training set size and optimiser step count. A separate least-squares baseline pools all 14 lagged rain and runoff pairs, with intercept, gauge scaling and nonnegative output.
* diagnostics.py resamples whole paired event windows with replacement, pooling daily sums over sampled lengths. It uses 20,000 draws and NumPy seed 2027. The 2.5th and 97.5th percentiles describe sampling variability conditional on fixed forecasts. Correlated storms and gauges, selection, fitting and model-search uncertainty are not resolved. No significance claim is made.
* High-day precision = hits / (hits + false highs), recall = hits / (hits + misses), CSI = hits / (hits + false highs + misses). Onsets count predicted highs on the first observed high date, not an event-level warning service. See diagnostics.json for signed bias, per-seed metrics and per-gauge scores.

## Offline verification

From runoff-benchmark run `python test_results.py` using only the standard library. To recompute diagnostics from published CSVs without training, run `python diagnostics.py` with NumPy installed. This regenerates diagnostics.json and experiments/predictions.csv. The new per-seed members correspond to the new grid, not recovered historical weights.

