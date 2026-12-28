# Monsoon runoff forecasts
Yashraj Abhay Gaikwad · Illinois Institute of Technology · CAMP 2027 · Abstract 2.4.6

[Interactive explorer](https://yashraj-gaikwad.github.io/monsoon-runoff-benchmark/) · [ChatGPT Sites mirror](https://camp-2027-monsoon-hydrograph-246.peppyhamster32.chatgpt.site) · [Benchmark methods](runoff-benchmark/README.md)

Does a soft water-availability penalty improve one-day-ahead runoff forecasts? Across 18 high-flow windows at five CAMELS-IND gauges, the penalty reduced estimated supply exceedances from 24.2% to 21.5% of comparable test days. Event-day MAE rose from 10.03 to 10.23 mm/day. These retrospective daily results do not validate operational warnings.

## Reproduce the explorer

The saved predictions are included. From the repository root with Python 3.10 or later:

```sh
cd monsoon-replay
python prepare.py
python -m http.server 8000 --directory dist
```

Open http://localhost:8000. To update Pages, copy the contents of dist into the repository's docs directory. The training instructions in runoff-benchmark require NumPy and PyTorch. Raw training archives are excluded.

## Sources

- [CAMELS-IND v2.2](https://doi.org/10.5281/zenodo.14999580), Mangukiya et al. See the dataset record for attribution and usage terms.
- The separate Karnaprayag replay uses August 2023 CWC telemetry from the National Water Data Portal, linked on the replay page. It does not contribute to model scores.
