# Monsoon river forecasts across India

Yashraj Abhay Gaikwad · School of Computing, Illinois Institute of Technology · CAMP 2027 · P1-10

[Interactive explorer](https://yashraj-gaikwad.github.io/monsoon-runoff-benchmark/) · [Sites mirror](https://camp-2027-monsoon-hydrograph-246.peppyhamster32.chatgpt.site) · [35 × 41 in poster](docs/poster.pdf) · [A1 poster](docs/poster-A1.pdf) · [Code and protocol](EXPERIMENT_PROTOCOL.md) · [Data checks](DATA_QUALITY.md)

## Hourly forecasts at 19 gauges

[Methods, data and saved predictions](expand/) · [Full scores](expand/metrics.csv)

At six hours ahead, LSTM had the lowest mean absolute error (3.22 cm) and caught 11 of 47 danger starts. Ridge caught 18 with 112 false hours versus 86 for LSTM. Adding upstream height to a GRU with local height and rain raised hits from 5 to 14 and false hours from 80 to 89.

A start follows 24 hours below the station threshold. Each hit must match its exact hour. The 2025–26 test includes 105,379 eligible forecasts at each of five leads. Gauges share storms and two sites were previously inspected. The hourly models have no water budget. These are retrospective tests. The CWC archive subset is covered by ODbL 1.0 separately from the MIT code license.

## Threshold check

At six hours, LSTM caught 29 of 92 warning starts and ridge caught 22. At danger level ridge caught 18 of 47 and LSTM caught 11. The Godavari contributed 8 versus 2. Grouping successive starts on the same river within 72 hours gave 18 groups. Gauges and groups can share storms. These rankings depend on lead time and threshold.

The main results use archive metadata. The [CWC April 2025 SOP](https://cwc.gov.in/sites/default/files/sopapril2025.pdf#page=16) prints five slightly different Ganga danger levels. Applying those values to fixed six-hour forecasts gave 48 starts, with 17 ridge, 14 GRU and 10 LSTM hits. Bantwal warning levels also differ (7 m printed versus 8 m archived, page 37). That warning level was unchanged in this check. Historical operational levels have not been independently validated. Run python threshold_check.py after data.py in expand/ to reproduce the [sensitivity scores](expand/threshold_check.csv).

Both daily GRUs used estimated fast and slow storage. Observations exceeded the estimated supply on 438 of 1,913 test days. Peak-day MAE in mm/day was 16.99 for linear regression, 19.83 for both GRUs and 28.37 for the two-store model. The linear and two-store comparisons reused inspected years.

## Daily study and earlier two-gauge experiments

[Visual poster, 35 × 41 inches](docs/poster.pdf) · [Ballia observations](poster/ballia.csv) · [Two-page report](camp_extension/CAMP-experiment-report.pdf) · [Recompute from saved predictions](camp_extension/README.txt)

1. **Daily runoff.** On 148 event days at five Indian gauges, mean absolute error was 10.03 mm/day for a GRU, 10.23 with a soft water penalty and 12.90 for a separate two-store model. Its accounting closes inside each window. Initial storage is estimated and reset for each window.
2. **Hourly river height.** A separate GRU used local and upstream river levels plus available local rainfall. At six hours, ridge regression was closest on average at Neamatighat (2.83 cm) and persistence at Bantwal (7.04 cm). This model does not enforce a water balance.
3. **Danger levels.** At Neamatighat, the six-hour GRU caught 2 of 3 upward crossings of 85.54 m, with 16 false-high hours. The three runs caught 3, 0 and 3. Only two crossings were scorable one hour ahead and both were missed. These data do not establish operational warning skill.

See [daily results](camp_extension/daily_results.csv) and [hourly scores](camp_extension/hourly_results.csv). Run `python camp_extension/score.py` with NumPy to regenerate the summary. Hourly models trained on available June–September data through August 2024, selected checkpoints in September 2024 and tested in 2025–26. Coverage and ranges were inspected when selecting locations. See [hourly.py](camp_extension/hourly.py) for exclusions. These are retrospective comparisons, not live alerts.

**Attribution.** CWC station data via [diagram-chasing](https://github.com/diagram-chasing/cwc-flood-forecasts), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The hourly data and derivative database are available under ODbL 1.0, separate from the MIT code. [CWC thresholds](https://cwc.gov.in/sites/default/files/sopapril2025.pdf#page=12). [CAMELS-IND v2.2](https://doi.org/10.5281/zenodo.14999580). The downloadable release includes the filtered station data and daily model checkpoints.

## Original comparison

The penalty reduced proxy exceedances from 24.2% to 21.5%. Observations exceeded the proxy on 438 of 1,913 eligible days (22.9%). The change in pooled event MAE was +0.20 mm/day (exploratory paired event bootstrap interval −0.25 to +0.70). All three original models missed the first crossing in all 18 retained events. Persistence had the lowest observed-peak-day MAE among those three.

|Model|All MAE|Event MAE|Peak-day MAE|High days detected / 35|False highs|Misses|
|---|---:|---:|---:|---:|---:|---:|
|persistence|2.687|11.740|18.290|13|23|22|
|gru|2.501|10.026|19.829|11|10|24|
|penalty|2.689|10.230|19.826|10|12|25|

## Follow-up experiments

Validation selected weight 0 with storage features. The grid was run after inspecting earlier test results. All MAEs are in mm/day. Masking removes both direct storage inputs. The weight-one loss still uses storage for its proxy. Each model averages three seeds.

|Storage / weight|Validation Smooth L1|Event MAE|All MAE|Above proxy|First crossings / 18|
|---|---:|---:|---:|---:|---:|
|stores_0|0.042597|10.026|2.501|24.20%|0|
|stores_0.01|0.042620|10.053|2.498|24.15%|0|
|stores_0.1|0.042751|10.134|2.482|23.78%|0|
|stores_0.5|0.044843|10.249|2.585|22.69%|0|
|stores_1|0.049670|10.230|2.689|21.54%|0|
|stores_2|0.060247|10.446|2.903|19.60%|0|
|stores_5|0.077940|10.599|3.259|16.62%|0|
|masked_0|0.042932|9.852|2.479|24.46%|0|
|masked_1|0.049750|9.956|2.518|22.43%|0|

## Additional controls

The secondary controls use one thread per fit. Compare each positive-training row with its corresponding reference. Removing training windows with any zero flow is a stress test. Real zero flows may be lost.

|Control|Event MAE|All MAE|First crossings / 18|
|---|---:|---:|---:|
|linear|9.900|3.552|1|
|reference_0|10.030|2.504|0|
|reference_1|10.230|2.689|0|
|positive_train_0|9.942|2.471|0|
|positive_train_1|10.157|2.684|0|

The exploratory linear regression reused the test years. Its event MAE was 9.90 mm/day versus 10.03 for the original GRU. Its observed-peak-day MAE was 16.99 versus 18.29 mm/day for persistence. It detected 4 of 35 high days, missed 31 and produced 24 false highs. It caught 1 of 18 first crossings. These results do not establish a reliable warning system.

## Reading the poster

The 18 complete events cover 148 days, including 34 of the 35 high days across all 1,913 test gauge-days. The extra high day at Ayilam on 6 September 2017 fell outside the complete windows. Persistence repeats yesterday’s flow, so it cannot catch the first high day.

At Bantwal in August 2018, three recorded zeros account for 74% of the apparent improvement. Their reliability is uncertain. Across all events, excluding 22 days with zero flow on that day or the day before left 126 days. Mean absolute error rose from 7.58 to 8.26 mm/day with the penalty. This extra check may remove genuine low flows and some high days. It does not replace the full results.

On 75 test days the estimated water supply was zero, yet measured flow was positive on 72 of them. This shows why the estimate needs independent checks.

Run `python runoff-benchmark/check_poster.py` to verify the counts and sensitivity results.

## Run locally

Run `python -m http.server 8000 --directory docs` from the root. To rebuild, run `python prepare.py` in monsoon-replay and copy dist contents into docs. GitHub Pages serves docs. [Poster build](poster/README.md). [Data source and event definitions](runoff-benchmark/README.md).

## Rights and related work

MIT applies to original code only. Dataset records, conference materials, logos and third-party content remain under their respective terms. Cite [CAMELS-IND v2.2](https://doi.org/10.5281/zenodo.14999580). Karnaprayag telemetry is from the Central Water Commission via the National Water Data Portal, linked in the separate replay. Related studies: [Hoedt et al.](https://proceedings.mlr.press/v139/hoedt21a.html) and [Frame et al.](https://hess.copernicus.org/articles/26/3377/2022/).
