"""Fit the real datasets and generate tables and vector figures."""

import csv
from datetime import timedelta
import os
from shutil import copyfile
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import numpy as np

from real_data import load_datasets
from solver import solve

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
OBSERVED = "#176777"
FIT = "#a34024"
BREAK = "#a34024"
EVENT = "#5f5377"
INK = "#18272f"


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
    return fits


def draw_channel(ax, data, result, channel):
    x = data.x
    z = result["shared_breakpoint"]
    knots = (x[0], z, x[-1])
    x_fit = np.array(knots)
    y_fit = data.scales()[channel] * (
        result["alpha"][channel] + result["left_slope"][channel] * x_fit
        + result["delta"][channel] * np.maximum(0., x_fit - z)
    )
    ax.scatter(x, data.values[channel], color=OBSERVED, s=10 if len(x) < 80 else 6.5,
               alpha=.82, linewidths=0, zorder=3)
    ax.plot(x_fit, y_fit, color=FIT, linewidth=1.65, zorder=4)
    ax.axvline(z, color=BREAK, linestyle=(0, (4, 3)), linewidth=1., alpha=.8)
    if data.event_hour is not None:
        ax.axvline(data.event_hour, color=EVENT, linestyle=":", linewidth=1.25, clip_on=False)
    ax.set_title(data.labels[channel], loc="left", fontsize=10, color=INK, fontweight="semibold")
    ax.set_ylabel(data.units[channel], fontsize=8, color=INK)
    ax.set_xlabel(data.x_label if data.key != "cmapss" else "Operating cycle", fontsize=8, color=INK)
    if data.event_hour is not None:
        ax.set_xticks([*np.arange(0, x[-1], 8), x[-1]])
    ax.set_xlim(x[0], x[-1])
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.8g}"))
    ax.tick_params(length=3, width=.65, labelsize=8, color="#8798a0", labelcolor=INK)
    ax.spines[["right", "top"]].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#abb8bd")
        ax.spines[spine].set_linewidth(.6)
    ax.grid(axis="y", color="#e5ebed", linewidth=.6)
    ax.set_axisbelow(True)


def paper_figure(filename, panels, title):
    page_height = 2.35 * len(panels) + .9
    fig = plt.figure(figsize=(9.1, page_height), facecolor="white")
    grid = fig.add_gridspec(len(panels) * 2, 2, height_ratios=[.19, 1.] * len(panels),
                           top=.88, bottom=.09, left=.11, right=.975, hspace=.67, wspace=.35)
    fig.text(.11, .965, title, fontsize=16, fontweight="bold", color=INK, va="top")
    handles = [
        Line2D([], [], color=OBSERVED, marker="o", markersize=4, linestyle="none", label="Observations"),
        Line2D([], [], color=FIT, linewidth=1.65, label="Fitted trend"),
        Line2D([], [], color=BREAK, linestyle="--", linewidth=1., label="Fitted breakpoint"),
        Line2D([], [], color=EVENT, linestyle=":", linewidth=1.25, label="Nicholas landfall"),
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(.103, .926),
               frameon=False, ncol=4, fontsize=8.5, labelcolor=INK, columnspacing=1.7)
    for row, (data, result, channels) in enumerate(panels):
        title_row = fig.add_subplot(grid[2 * row, :])
        title_row.set_axis_off()
        title_row.text(0, .68, f"{chr(65 + row)}   {data.title}", transform=title_row.transAxes,
                       color=INK, fontsize=11, fontweight="bold", va="center")
        axes = [fig.add_subplot(grid[2 * row + 1, col]) for col in range(len(channels))]
        for ax, channel in zip(axes, channels, strict=True):
            draw_channel(ax, data, result, channel)
    fig.savefig(FIGURES / f"{filename}.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(FIGURES / f"{filename}.png", dpi=200)
    plt.close(fig)
    plots = ROOT.parent / "plots"
    plots.mkdir(exist_ok=True)
    copyfile(FIGURES / f"{filename}.pdf", plots / f"{filename}.pdf")


def main():
    plt.rcParams["pdf.fonttype"] = 42
    RESULTS.mkdir(exist_ok=True)
    FIGURES.mkdir(exist_ok=True)
    datasets = load_datasets()
    fits = fit_all(datasets)
    helene, nicholas, cmapss = datasets
    engine_fit = fits[cmapss.key, "sparse"]
    outage_fit = fits[nicholas.key, "sparse"]
    counties = sorted(range(len(nicholas.names)),
                      key=lambda index: (-nicholas.peak_outage_counts[index], index))[:2]
    sensors = [cmapss.names.index(sensor) for sensor in ("sensor_14", "sensor_08")]
    panels = [
        (helene, fits[helene.key, "dense"], [0, 1]),
        (nicholas, outage_fit, counties),
        (cmapss, engine_fit, sensors),
    ]
    paper_figure("representative_fits", panels, "Shared-breakpoint fits across real datasets")
    output = ROOT.parent / "plots" / "individual"
    output.mkdir(parents=True, exist_ok=True)
    for data, fit, channels in panels:
        for channel in channels:
            fig, ax = plt.subplots(figsize=(4.2, 2.45))
            fig.subplots_adjust(left=.19, right=.955, bottom=.22, top=.955)
            draw_channel(ax, data, fit, channel)
            ax.set_title("", loc="left")
            label = data.labels[channel].lower().split(" (")[0].replace(" ", "_")
            if data.event_hour is not None:
                ax.xaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
            fig.savefig(output / f"{data.key}_{label}.pdf",
                        metadata={"CreationDate": None, "ModDate": None})
            plt.close(fig)


if __name__ == "__main__":
    main()
