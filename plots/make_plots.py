"""Render one vector PDF per series using saved optimization results."""

import csv
from pathlib import Path
import sys
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import numpy as np

PLOTS = Path(__file__).resolve().parent
OPTIMIZATION = PLOTS.parent / "optimization problem"
RESULTS = OPTIMIZATION / "results"
OUTPUT = PLOTS.parent / "pplots" / "Real_World_Data_plots"

# Share the solver's loader so observations, time axes and channel IDs match.
# real_data.py reads the three prepared CSVs under Real World Datasets/.
sys.path.insert(0, str(OPTIMIZATION))
from real_data import load_datasets

OBSERVED = "#176777"
FIT = BREAK = "#a34024"
EVENT = "#5f5377"
INK = "#18272f"


def read_results(filename, keys):
    path = RESULTS / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run optimization problem/run_analysis.py first.")
    with path.open(newline="", encoding="utf-8") as file:
        return {tuple(row[key] for key in keys): row for row in csv.DictReader(file)}


def plot_series(data, channel, z, coefficients):
    # Saved coefficients are already in the original measurement units.
    # A continuous two-segment line needs only the endpoints and the breakpoint.
    x = data.x
    x_fit = np.array([x[0], z, x[-1]])
    y_fit = (float(coefficients["intercept"])
             + float(coefficients["slope_before"]) * x_fit
             + float(coefficients["slope_change"]) * np.maximum(0, x_fit - z))

    fig, ax = plt.subplots(figsize=(4.2, 2.45))
    fig.subplots_adjust(left=.19, right=.955, bottom=.22, top=.955)
    ax.scatter(x, data.values[channel], color=OBSERVED, s=10 if len(x) < 80 else 6.5,
               alpha=.82, linewidths=0, zorder=3)
    ax.plot(x_fit, y_fit, color=FIT, linewidth=1.65, zorder=4)
    ax.axvline(z, color=BREAK, linestyle=(0, (4, 3)), linewidth=1., alpha=.8)
    if data.event_hour is not None:
        ax.axvline(data.event_hour, color=EVENT, linestyle=":", linewidth=1.25, clip_on=False)
    ax.set_ylabel(data.units[channel], fontsize=8, color=INK)
    ax.set_xlabel(data.x_label if data.key != "cmapss" else "Operating cycle", fontsize=8, color=INK)
    if data.event_hour is not None:
        ax.set_xticks([*np.arange(0, x[-1], 8), x[-1]])
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
    ax.margins(x=0.02)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.8g}"))
    ax.tick_params(length=3, width=.65, labelsize=8, color="#8798a0", labelcolor=INK)
    ax.spines[["right", "top"]].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#abb8bd")
        ax.spines[spine].set_linewidth(.6)
    ax.grid(axis="y", color="#e5ebed", linewidth=.6)
    ax.set_axisbelow(True)

    label = data.labels[channel].lower().split(" (")[0].replace(" ", "_")
    path = OUTPUT / f"{data.key}_{label}.pdf"
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return path


def main():
    plt.rcParams["pdf.fonttype"] = 42
    OUTPUT.mkdir(parents=True, exist_ok=True)
    summary = read_results("fit_summary.csv", ("dataset", "method"))
    coefficients = read_results("channel_coefficients.csv", ("dataset", "method", "channel"))
    river, storm, engine = load_datasets()

    # Rank counties by the maximum observed number of customers without power.
    peaks = storm.peak_outage_counts
    counties = sorted(range(len(peaks)), key=lambda i: -peaks[i])[:2]
    selections = [
        (river, "dense", ["discharge_cfs", "stage_ft"]),
        (storm, "sparse", [storm.names[i] for i in counties]),
        (engine, "sparse", ["sensor_14", "sensor_08"]),
    ]

    files = []
    for data, method, channels in selections:
        fit = summary[data.key, method]
        if data.values.shape != (int(fit["channels"]), int(fit["time_points"])):
            raise ValueError(f"Data dimensions changed for {data.key}. Rerun optimization.")
        for name in channels:
            row = coefficients[data.key, method, name]
            files.append(plot_series(data, data.names.index(name), float(fit["breakpoint"]), row))

    with ZipFile(OUTPUT / "individual-fits.zip", "w") as archive:
        for path in files:
            archive.write(path, path.name)


if __name__ == "__main__":
    main()
