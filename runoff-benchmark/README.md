# CAMELS-IND runoff benchmark

This retrospective benchmark tests one-day-ahead outlet discharge forecasts. CAMELS-IND v2.2 provides daily gauge discharge, IMD catchment-average rainfall, and drainage area. The five gauges are all southern west-flowing catchments in the archive with at least 90% reported flow availability and zero mapped reservoir storage. The station list and split are fixed in the script. [CAMELS-IND v2.2](https://doi.org/10.5281/zenodo.14999580)

- **Splits.** Train through 2009, select checkpoints using June–September 2010–2014, and test June–September 2015–2020. These gauges have usable test observations through 2018. Each forecast sees the preceding 14 days up to and including the issue day. Windows with missing inputs or target flow are excluded equally across methods.
- **Models.** Persistence carries forward the latest observed flow. The two GRUs take identical inputs with matched initial weights and batch order for seeds 42, 123, and 2026. The penalized GRU adds a weight-one smooth-L1 loss on positive excess over a water-availability proxy. The proxy is the sum of estimated fast and slow end-of-issue storage and target-day rain. Target-day rain enters the training penalty and retrospective diagnostics only. Storage uses fixed geometric retention, a fixed rainfall partition, and subtraction of observed past runoff. It is a proxy with lumped losses. The loss imposes a soft training penalty.
- **Events.** At each gauge, use the training June–September 95th percentile to detect held-out high flows. Group exceedance days at most seven days apart and evaluate from three days before the first exceedance to three days after the last. Each retained window has forecasts on every day. These statistical events do not establish official flood-stage crossings. The automated example in featured-event.csv is Ayilam, 25 June 2015, the highest observed peak relative to its threshold. The manually illustrated poster event is different.
- **Scoring.** The reported neural forecasts are the means of three seeds. Event-day MAE pools the days in complete event windows. Observed peak-day MAE scores each model on the observed maximum's date. Timing MAE uses the absolute difference between predicted and observed peak dates, using the first day of any tie. The JSON also retains window-maximum magnitude errors. Persistence can score zero on that last metric by copying the observed peak one day later. False and missed high-flow days are computed over all eligible June–September test days. Proxy exceedances are retrospective diagnostics on test days with target-day rainfall available.

Run from this directory with Python, NumPy, and PyTorch installed.

```text
python fetch_camels.py data
python fetch_camels.py data 15003 15005 15007 15008 15030
python benchmark.py data --output rerun
```

`results/results.json` contains the metrics, split sizes, and seed-level summaries. `results/held-out-predictions.csv` contains forecast and observation rows. The poster uses event `15008_2018-08-06` from that file, selected because flooding at Bantwal was documented in August 2018. `results/featured-event.csv` separately exports the highest observed peak relative to its gauge threshold. See ../poster for the current build instructions. [Bantwal flood report](https://timesofindia.indiatimes.com/city/mangaluru/539-people-on-nethravathi-river-banks-in-bantwal-taluk-shifted-to-safer-places/articleshow/65436767.cms)

The archive contains suspicious zero entries during some high-flow sequences, including three in the Bantwal figure. The figure marks them explicitly. The main benchmark uses the source values as archived. The post-fit sensitivity drops whole test windows containing a zero observation or a zero latest-flow input and recomputes event-day MAE from the same predictions. It does not retrain or impute those readings.

See [the reproduction protocol](../EXPERIMENT_PROTOCOL.md) for the follow-up runs and evidence files.
