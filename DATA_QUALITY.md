# Data quality and limits

The original scoring uses the archived series unchanged. Negative and invalid readings are treated as missing. The proxy resets both stores after a missing record. A recorded zero is a valid numerical value and may reflect real conditions or a measurement problem. We cannot resolve that distinction without independent gauge quality flags.

## Coverage

Among otherwise eligible examples there are 6,666 zero targets in training, 195 in validation and 128 in testing. Counting either a zero target or a zero anywhere in the 14 input flows gives 8,079, 440 and 470 affected windows respectively. See [counts per gauge](runoff-benchmark/results/experiments/zero_audit.json). The 148 event days include 11 recorded zeros. On the Bantwal August chart, 12, 15 and 19 August are drawn as open circles. Broken lines display the uncertainty but do not remove records from scoring.

The original post-fit sensitivity removes whole event windows with any zero target or previous-day flow. It leaves 11 events and 85 days. Event-day MAE changes from 6.29 to 6.54 mm/day with the penalty. The separate training intervention drops training windows containing any zero flow and keeps the test dates unchanged. Neither intervention reconstructs true runoff. Storage may carry earlier anomalies.

## Selection

Of 25 grouped high-flow candidates, 18 meet the full-window eligibility rules. Five excluded windows lack both targets and complete histories. Two lack complete histories alone. [Candidate manifest](runoff-benchmark/results/experiments/event_eligibility.csv). Missingness may be related to extremes, so the evaluated sample is conditional on availability. The illustrated flood case at Bantwal was the largest favourable change in error. It was selected separately from the automatic highest-relative-peak example at Ayilam. See [selection metadata](runoff-benchmark/results/event_selection.json).

## Proxy stress test

Observed runoff exceeded the proxy on 438 of 1,913 days, including 5 of the 35 observed high days. Changing the fast/slow daily retention coefficients to 0.35/0.80 produced 525 exceedances, compared with 438 at 0.45/0.90 and 352 at 0.55/0.95. The rainfall partition stayed fixed. These are illustrative proxy calculations, not calibrated parameter estimates or new GRU training runs. [Per-gauge checks](runoff-benchmark/results/experiments/retention.csv).

The heuristic does not explicitly model evapotranspiration, routing, withdrawals, exchanges or a complete water balance. A soft loss discourages large outputs relative to that estimate. Agreement with the proxy is not evidence of physical validity. The plain GRU achieves lower event error in four gauges, while the penalised GRU has slightly lower pooled event error at Ayilam.

## What would change the evidence?

Validate against independently observed storage and gauge quality flags. Test additional catchments and hydrological baselines, including a conservation-aware architecture. Evaluate a separate sub-daily dataset, actual data latency, official thresholds and lead times before discussing warning deployment. The current retrospective experiment cannot support a causal explanation of the penalty effect or a claim of statistical superiority.
