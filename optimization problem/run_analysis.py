"""Run the optimization and save fit tables for plots/make_plots.py."""

import csv
from datetime import timedelta
from pathlib import Path

import numpy as np

from real_data import load_datasets
from solver import solve

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def write_csv(filename, header, rows):
    with (RESULTS / filename).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def fit_all(datasets):
    fits = {}
    summary_rows, coefficient_rows, checkpoint_rows = [], [], []
    for data in datasets:
        scale = data.scales()
        values = data.values / scale[:, None]
        settings = [("dense", None)]
        if data.k:
            settings.append(("sparse", data.k))
        for method, k in settings:
            result = solve(data.x, values, k=k)
            fits[data.key, method] = result
            breakpoint = result["shared_breakpoint"]
            fitted = (result["alpha"][:, None]
                      + result["left_slope"][:, None] * data.x
                      + result["delta"][:, None] * np.maximum(0., data.x - breakpoint))
            np.testing.assert_allclose(np.sum((values - fitted)**2), result["feasible_loss"],
                                       rtol=1e-8, atol=1e-8)
            lower = result["feasible_loss"]
            if method == "sparse":
                dense_loss = fits[data.key, "dense"]["feasible_loss"]
                if dense_loss > result["feasible_loss"] + 1e-8 * max(1, result["feasible_loss"]):
                    raise ArithmeticError(f"Dense fit is worse than sparse fit for {data.key}")
                lower = result["refinement_lower_bound_SSE"][-1]
                for row in zip(
                    result["refinement_iterations"], result["refinement_feasible_SSE"],
                    result["refinement_lower_bound_SSE"], result["refinement_intervals_evaluated"],
                    result["refinement_intervals_retained"], strict=True,
                ):
                    checkpoint_rows.append((data.key, *row, row[1] - row[2]))
            utc = ((data.start_utc + timedelta(hours=breakpoint)).isoformat(timespec="seconds")
                   if data.start_utc else "")
            upper = result["feasible_loss"]
            gap = upper - lower
            summary_rows.append((
                data.key, method, len(data.x), len(values), k or len(values),
                "unit_variance" if data.standardize else "customers_out",
                breakpoint, utc, result["C"], upper, lower, gap,
                100 * (1 - upper / result["C"]) if result["C"] else 0,
            ))
            support = set(result["selected_support"])
            for index, name in enumerate(data.names):
                coefficient_rows.append((
                    data.key, method, name, data.labels[index], data.units[index], scale[index],
                    index in support, result["alpha"][index] * scale[index],
                    result["left_slope"][index] * scale[index],
                    (result["left_slope"][index] + result["delta"][index]) * scale[index],
                    result["delta"][index] * scale[index],
                    result["Cj"][index] - result["losses_by_dimension"][index],
                ))
    write_csv("fit_summary.csv", (
        "dataset", "method", "time_points", "channels", "k", "response_scaling",
        "breakpoint", "breakpoint_utc", "linear_baseline_sse", "fitted_sse",
        "lower_bound_sse", "absolute_sse_gap", "sse_reduction_percent",
    ), summary_rows)
    write_csv("channel_coefficients.csv", (
        "dataset", "method", "channel", "label", "native_unit", "response_divisor",
        "in_fitted_support", "intercept", "slope_before", "slope_after", "slope_change",
        "objective_sse_gain",
    ), coefficient_rows)
    write_csv("sparse_checkpoints.csv", (
        "dataset", "bisections", "feasible_sse", "numerical_lower_bound_sse",
        "cumulative_intervals_evaluated", "intervals_retained", "absolute_sse_gap",
    ), checkpoint_rows)


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    fit_all(load_datasets())
