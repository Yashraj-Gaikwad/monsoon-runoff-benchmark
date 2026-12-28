"""Run the chronological CAMELS-IND next-day runoff comparison."""

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


GAUGES = ("15003", "15005", "15007", "15008", "15030")
SEEDS = (42, 123, 2026)
HISTORY = 14
TRAIN_END = "2010-01-01"
TEST_START = "2015-01-01"
TEST_END = "2021-01-01"
METHODS = ("Persistence", "GRU", "GRU + penalty")
FORECAST_COLUMNS = ("persistence_mm_day", "gru_mm_day", "penalty_mm_day")
DATASET = "https://doi.org/10.5281/zenodo.14999580"


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def timestamp(row):
    return date(int(row["year"]), int(row["month"]), int(row["day"])).isoformat()


def nonnegative(value):
    if value is None or value.strip().lower() in {"", "nan", "na", "null"}:
        return np.nan
    number = float(value)
    return number if np.isfinite(number) and number >= 0 else np.nan


def storage_proxy(rain, runoff):
    """Estimate end-of-day storage using shared fast/slow stores in catchment mm."""
    retention = np.array([0.45, 0.90])
    rain_partition = np.array([0.45, 0.55])
    state = np.zeros(2)
    result = np.full((len(rain), 2), np.nan)
    for index, (precip, flow) in enumerate(zip(rain, runoff)):
        if not (np.isfinite(precip) and np.isfinite(flow)):
            state.fill(0)
            continue
        available = state * retention + precip * rain_partition
        total = available.sum()
        state = available * (max(total - flow, 0) / total) if total > 0 else available
        result[index] = state
    return result


@dataclass
class Gauge:
    id: str
    name: str
    area_km2: float
    dates: np.ndarray
    monsoon: np.ndarray
    x: np.ndarray
    q: np.ndarray
    persistence: np.ndarray
    bound: np.ndarray
    normalizer: float
    threshold: float
    train: np.ndarray
    validation: np.ndarray
    test: np.ndarray


def load_data(data_dir):
    names = {row["gauge_id"]: row for row in table(data_dir / "camels_ind_name.csv")}
    areas = {row["gauge_id"]: float(row["ghi_area"]) for row in table(data_dir / "camels_ind_topo.csv")}
    dams = {row["gauge_id"]: float(row["total_storage"]) for row in table(data_dir / "camels_ind_anth.csv")}
    selected = tuple(
        key.zfill(5) for key, row in names.items()
        if row["river_basin"] == "WFRS" and float(row["flow_availability"]) >= 90 and dams[key] == 0
    )
    if tuple(sorted(selected)) != GAUGES:
        raise ValueError(f"CAMELS-IND gauge eligibility did not match the frozen sample: {selected}")

    observations = table(data_dir / "streamflow_observed.csv")
    all_dates = np.array([timestamp(row) for row in observations])
    if len(all_dates) != len(set(all_dates)) or np.any(np.diff(all_dates.astype("datetime64[D]")).astype(int) != 1):
        raise ValueError("Streamflow dates must be unique and daily")
    gauges = []
    for gauge_id in GAUGES:
        key = str(int(gauge_id))
        area = areas[key]
        forcing_rows = table(data_dir / f"{gauge_id}.csv")
        precip_by_date = {timestamp(row): nonnegative(row["prcp(mm/day)"]) for row in forcing_rows}
        precip = np.array([precip_by_date.get(stamp, np.nan) for stamp in all_dates])
        discharge_column = key if key in observations[0] else gauge_id
        runoff = np.array([nonnegative(row[discharge_column]) for row in observations]) * 86.4 / area
        storage = storage_proxy(precip, runoff)
        dates = all_dates[HISTORY:]
        monsoon = np.array([6 <= int(stamp[5:7]) <= 9 for stamp in dates])
        train_period = dates < TRAIN_END
        training_flow = runoff[HISTORY:][train_period & monsoon]
        normalizer, threshold = np.nanquantile(training_flow, [0.90, 0.95])
        if not np.isfinite(normalizer) or normalizer <= 0:
            raise ValueError(f"Invalid training scale for {gauge_id}")

        # Each window ends on the issue day, one day before the target.
        features = np.column_stack((precip / 20, runoff / normalizer, storage / 20))
        windows = np.lib.stride_tricks.sliding_window_view(features[:-1], HISTORY, axis=0).transpose(0, 2, 1)
        target = runoff[HISTORY:]
        persisted = runoff[HISTORY - 1:-1]
        # Next-day observed rain is reserved for the training loss and retrospective diagnostics.
        bound = storage[HISTORY - 1:-1].sum(axis=1) + precip[HISTORY:]
        eligible = np.isfinite(windows).all(axis=(1, 2)) & np.isfinite(target)
        train = eligible & train_period & np.isfinite(bound)
        validation = eligible & ~train_period & (dates < TEST_START) & monsoon
        test = eligible & (dates >= TEST_START) & (dates < TEST_END) & monsoon
        if min(train.sum(), validation.sum(), test.sum()) == 0:
            raise ValueError(f"Missing chronological split for {gauge_id}")
        gauges.append(Gauge(
            gauge_id, names[key]["cwc_site_name"], area, dates, monsoon, windows, target,
            persisted, bound, normalizer, threshold, train, validation, test,
        ))
    return gauges


class RunoffGRU(nn.Module):
    def __init__(self):
        super().__init__()
        self.recurrence = nn.GRU(input_size=4, hidden_size=20, batch_first=True)
        self.head = nn.Linear(20, 1)

    def forward(self, x):
        _, hidden = self.recurrence(x)
        return F.softplus(self.head(hidden[-1]).squeeze(-1))


def group(gauges, split):
    pieces = []
    for gauge in gauges:
        mask = getattr(gauge, split)
        pieces.append((gauge.x[mask], gauge.q[mask] / gauge.normalizer, gauge.bound[mask] / gauge.normalizer))
    return tuple(
        torch.as_tensor(np.concatenate([part[index] for part in pieces]), dtype=torch.float32)
        for index in range(3)
    )


def train_model(training, validation, seed, weight):
    torch.manual_seed(seed)
    model = RunoffGRU()
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)
    generator = torch.Generator().manual_seed(seed)
    train_x, train_y, train_cap = training
    valid_x, valid_y, _ = validation
    best_loss = float("inf")
    checkpoint = None
    for epoch in range(18):
        model.train()
        for indices in torch.randperm(len(train_x), generator=generator).split(384):
            prediction = model(train_x[indices])
            loss = F.smooth_l1_loss(prediction, train_y[indices], beta=0.5)
            excess = F.relu(prediction - train_cap[indices])
            loss = loss + weight * F.smooth_l1_loss(excess, torch.zeros_like(excess), beta=0.5)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 2)
            optimizer.step()
        model.eval()
        with torch.no_grad():
            validation_loss = F.smooth_l1_loss(model(valid_x), valid_y, beta=0.5).item()
        if validation_loss < best_loss:
            best_loss = validation_loss
            checkpoint = {key: value.detach().clone() for key, value in model.state_dict().items()}
            best_epoch = epoch + 1
    model.load_state_dict(checkpoint)
    return model.eval(), {"seed": seed, "weight": weight, "validation_loss": best_loss, "epoch": best_epoch}


def test_events(gauge):
    # The threshold is fixed from training only. Nearby exceedances form one event.
    above = np.flatnonzero(gauge.monsoon & (gauge.dates >= TEST_START) & (gauge.dates < TEST_END) & (gauge.q >= gauge.threshold))
    runs = np.split(above, np.flatnonzero(np.diff(above) > 7) + 1)
    events = []
    years = gauge.dates.astype("datetime64[Y]")
    for run in runs:
        if not len(run):
            continue
        window = np.arange(max(0, run[0] - 3), min(len(gauge.dates), run[-1] + 4))
        # All models must have valid forecasts throughout the entire event window.
        if gauge.test[window].all() and years[window[0]] == years[window[-1]]:
            events.append(window)
    return events, len([run for run in runs if len(run)])


@torch.no_grad()
def predict(model, gauge):
    values = np.full(len(gauge.dates), np.nan)
    features = torch.as_tensor(gauge.x[gauge.test], dtype=torch.float32)
    values[gauge.test] = model(features).numpy() * gauge.normalizer
    return values


def summarize(gauges, predictions, events):
    metrics = {}
    for index, method in enumerate(METHODS):
        event_days, peak_error, timing_error = [], [], []
        false_alarms = misses = excess_count = comparable_days = 0
        for gauge in gauges:
            predicted = predictions[gauge.id][index]
            for window in events[gauge.id]:
                obs, pred = gauge.q[window], predicted[window]
                event_days.extend(abs(pred - obs))
                peak_error.append(abs(pred.max() - obs.max()))
                timing_error.append(abs(pred.argmax() - obs.argmax()))
            mask = gauge.test
            observed_high = gauge.q[mask] >= gauge.threshold
            predicted_high = predicted[mask] >= gauge.threshold
            false_alarms += int(np.count_nonzero(predicted_high & ~observed_high))
            misses += int(np.count_nonzero(~predicted_high & observed_high))
            valid_bound = mask & np.isfinite(gauge.bound)
            comparable_days += int(valid_bound.sum())
            excess_count += int(np.count_nonzero(predicted[valid_bound] > gauge.bound[valid_bound]))
        metrics[method] = {
            "event_day_mae_mm": float(np.mean(event_days)),
            "peak_mae_mm": float(np.mean(peak_error)),
            "peak_timing_mae_days": float(np.mean(timing_error)),
            "false_high_flow_days": false_alarms,
            "missed_high_flow_days": misses,
            "proxy_exceedance_percent": 100 * excess_count / comparable_days,
        }
    return metrics


def save_csv(path, fieldnames, data):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fieldnames)
        writer.writerows(data)


def score_archived_events(path):
    """Score the observed peak dates and check sensitivity to archived zeros."""
    events = defaultdict(list)
    for row in table(path):
        if row["event_id"]:
            events[row["event_id"]].append(row)
    peak_rows = [max(window, key=lambda row: float(row["observed_mm_day"])) for window in events.values()]
    peak_mae = {
        method: sum(abs(float(row[column]) - float(row["observed_mm_day"])) for row in peak_rows) / len(peak_rows)
        for method, column in zip(METHODS, FORECAST_COLUMNS)
    }
    nonzero_rows = [
        row for window in events.values()
        if all(float(r["observed_mm_day"]) > 0 and float(r["persistence_mm_day"]) > 0 for r in window)
        for row in window
    ]
    sensitivity = {
        "events": len({row["event_id"] for row in nonzero_rows}),
        "event_days": len(nonzero_rows),
        "event_day_mae_mm": {
            method: sum(abs(float(row[column]) - float(row["observed_mm_day"])) for row in nonzero_rows)
            / len(nonzero_rows)
            for method, column in zip(METHODS, FORECAST_COLUMNS)
        },
    }
    return peak_mae, sensitivity


def run(data_dir, output):
    torch.set_num_threads(3)
    torch.use_deterministic_algorithms(True)
    output.mkdir(parents=True, exist_ok=True)
    gauges = load_data(data_dir)
    eligibility = {gauge.id: test_events(gauge) for gauge in gauges}
    events = {key: value[0] for key, value in eligibility.items()}
    if sum(map(len, events.values())) == 0:
        raise ValueError("No eligible held-out high-flow events")
    for gauge in gauges:
        print(gauge.id, gauge.name, "days:", gauge.train.sum(), gauge.validation.sum(), gauge.test.sum(),
              "eligible events:", len(events[gauge.id]), flush=True)
    training, validation = group(gauges, "train"), group(gauges, "validation")
    fits, seed_metrics = [], {}
    members = {gauge.id: {0: [], 1: []} for gauge in gauges}
    for seed in SEEDS:
        predictions = {gauge.id: [gauge.persistence] for gauge in gauges}
        for weight in (0, 1):
            model, fit = train_model(training, validation, seed, weight)
            fits.append(fit)
            print(f"Fit {fit}", flush=True)
            for gauge in gauges:
                values = predict(model, gauge)
                predictions[gauge.id].append(values)
                members[gauge.id][weight].append(values)
        seed_metrics[seed] = summarize(gauges, predictions, events)
    mean_predictions = {}
    for gauge in gauges:
        means = [np.mean(members[gauge.id][weight], axis=0) for weight in (0, 1)]
        mean_predictions[gauge.id] = [gauge.persistence, *means]

    # The display event is selected solely from observations, before inspecting model skill.
    featured, window = max(
        ((gauge, window) for gauge in gauges for window in events[gauge.id]),
        key=lambda event: float(event[0].q[event[1]].max() / event[0].threshold),
    )
    featured_id = f"{featured.id}_{featured.dates[window[0]]}"
    present = mean_predictions[featured.id]
    fields = ("gauge_id", "date", "observed_mm_day", "persistence_mm_day", "gru_mm_day", "penalty_mm_day")
    save_csv(output / "featured-event.csv", fields, (
        (featured.id, featured.dates[i], featured.q[i], *(pred[i] for pred in present)) for i in window
    ))
    save_csv(output / "held-out-predictions.csv", (*fields, "event_id", "threshold_mm_day", "storage_proxy_bound_mm_day"), (
        (gauge.id, gauge.dates[i], gauge.q[i], *(pred[i] for pred in mean_predictions[gauge.id]),
         next((f"{gauge.id}_{gauge.dates[w[0]]}" for w in events[gauge.id] if w[0] <= i <= w[-1]), ""),
         gauge.threshold, gauge.bound[i])
        for gauge in gauges for i in np.flatnonzero(gauge.test)
    ))
    metrics = summarize(gauges, mean_predictions, events)
    peak_day_mae, sensitivity = score_archived_events(output / "held-out-predictions.csv")
    for method, score in peak_day_mae.items():
        metrics[method]["observed_peak_day_mae_mm"] = score
    info = {
        "data": DATASET,
        "train_end_exclusive": TRAIN_END,
        "test_start": TEST_START,
        "lookback_days": HISTORY,
        "forecast_days": 1,
        "seeds": SEEDS,
        "fits": fits,
        "gauges": [{"id": g.id, "name": g.name, "area_km2": g.area_km2, "threshold_mm_day": g.threshold,
                    "train_days": int(g.train.sum()), "validation_monsoon_days": int(g.validation.sum()),
                    "test_monsoon_days": int(g.test.sum()), "candidate_events": eligibility[g.id][1],
                    "events": len(events[g.id])} for g in gauges],
        "featured_event": {"id": featured_id, "gauge": featured.name, "area_km2": featured.area_km2,
                           "start": featured.dates[window[0]], "end": featured.dates[window[-1]],
                           "peak_date": featured.dates[window[featured.q[window].argmax()]],
                           "peak_mm_day": float(featured.q[window].max())},
        "metrics": metrics,
        "nonzero_event_sensitivity": sensitivity,
        "seed_metrics": seed_metrics,
    }
    (output / "results.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"metrics": info["metrics"], "featured": info["featured_event"]}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    run(args.data, args.output)
