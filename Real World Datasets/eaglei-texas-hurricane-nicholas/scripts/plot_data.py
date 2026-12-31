"""Plot both outage windows and fit common breakpoints to complete series."""

from datetime import datetime, timedelta, timezone

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

from prepare_data import AUSTIN, DATA, ROOT, WINDOWS, read_rows, write_rows

FIGURES = ROOT / "figures"
LANDFALL = datetime(2021, 9, 14, 5, 30, tzinfo=timezone.utc)
RAW = "customers_out"
CUSTOMER_RATE = "pct_modeled_electric_customers_out"
RESIDENT_RATE = "customers_out_per_1000_acs_residents"
BLUE = "#165b89"
TEAL = "#006a62"
GOLD = "#9e4d09"


def get_window(window, counties):
    columns = (RAW, CUSTOMER_RATE, RESIDENT_RATE)
    data = {column: {fips: [] for fips in counties} for column in columns}
    hours = []
    first_county = next(iter(counties))
    for row in read_rows(DATA / f"texas_outages_{window}.csv"):
        fips = row["county_fips"]
        if fips == first_county:
            hours.append(float(row["elapsed_hours"]))
        for column in columns:
            data[column][fips].append(float(row[column]) if row[column] else np.nan)
    return np.array(hours), data


def common_breakpoint(hours, values):
    def fit(design):
        coefficients = np.linalg.lstsq(design, values, rcond=None)[0]
        prediction = design @ coefficients
        return np.sum((values - prediction) ** 2), prediction

    linear = np.column_stack((np.ones_like(hours), hours))
    linear_sse, _ = fit(linear)
    best = None
    # One-minute grid with at least two sample timestamps on either side.
    for minute in range(round(hours[1] * 60) + 1, round(hours[-2] * 60)):
        hinge = np.maximum(hours - minute / 60, 0)
        sse, prediction = fit(np.column_stack((linear, hinge)))
        if best is None or sse < best[0]:
            best = sse, minute, prediction
    sse, minute, prediction = best
    return minute, prediction, 100 * (1 - sse / linear_sse)


def county_pages(pdf, window, hours, data, counties, landfall_hour, normalized):
    entries = sorted(counties.items(), key=lambda entry: entry[1])
    page_size = 48
    tick_step = 12 if window == "56h" else 2
    for offset in range(0, len(entries), page_size):
        page = entries[offset:offset + page_size]
        figure, axes = plt.subplots(8, 6, figsize=(14, 12), sharex=True)
        figure.subplots_adjust(left=.055, right=.98, bottom=.06, top=.9, wspace=.32, hspace=.66)
        for index, ax in enumerate(axes.flat):
            if index >= len(page):
                ax.set_visible(False)
                continue
            fips, name = page[index]
            column = RAW
            if normalized:
                column = RESIDENT_RATE if fips == AUSTIN else CUSTOMER_RATE
            values = data[column][fips]
            observed = np.isfinite(values)
            color = GOLD if column == RESIDENT_RATE else TEAL if normalized else BLUE
            ax.set_title(name, loc="left", fontsize=8, fontweight="bold", color=color, pad=4)
            ax.axvline(landfall_hour, color=".5", linestyle=":", linewidth=.85)
            if observed.any():
                ax.plot(hours, values, color=color, linewidth=.85, marker=".", markersize=1.7)
                top = max(values[i] for i in np.flatnonzero(observed))
                peak = f"{top:,.0f}" if column == RAW else f"{top:,.2f}"
                if column == CUSTOMER_RATE:
                    peak += "%"
                elif column == RESIDENT_RATE:
                    peak += "/1k"
                ax.text(.02, .92, f"Peak {peak}", transform=ax.transAxes,
                        va="top", fontsize=6.5, color=color)
                ax.set_ylim(0, top * 1.25)
                ax.locator_params(axis="y", nbins=3)
            else:
                ax.text(.5, .5, "No record", transform=ax.transAxes, ha="center", fontsize=7, color=".4")
                ax.set_yticks([])
            ax.set_xlim(hours[0], hours[-1])
            ax.set_xticks(np.arange(0, hours[-1] + 1, tick_step))
            ax.tick_params(labelsize=6, length=2, labelbottom=True)
            ax.spines[["right", "top"]].set_visible(False)
            ax.grid(axis="y", color=".9", linewidth=.4)
        title = "Normalized outages" if normalized else "Customers without power"
        units = (
            "Modeled electric customers (%)  •  Austin County: customers out per 1,000 ACS residents"
            if normalized else "Reported customers without power"
        )
        figure.suptitle(f"Hurricane Nicholas | Texas counties | {window} | {title}",
                        x=.055, y=.977, ha="left", fontsize=18, fontweight="bold")
        figure.text(.055, .945, f"{units}  •  Dotted line: NHC landfall, Sep 14 at 05:30 UTC", fontsize=10)
        figure.text(.055, .02, f"Hours from {WINDOWS[window]:%b %d at %H:%M} UTC"
                    f"  •  Counties {offset + 1}–{offset + len(page)} of {len(entries)}", fontsize=9)
        pdf.savefig(figure)
        plt.close(figure)


def overview(window, hours, data, counties, axes, summaries):
    start = WINDOWS[window]
    landfall_hour = (LANDFALL - start).total_seconds() / 3600
    for ax, column, label, color in zip(
        axes, (RAW, CUSTOMER_RATE, RESIDENT_RATE),
        ("Customers out (sum)", "Modeled customers out (%)\nCounty mean",
         "Austin County\nCustomers out / 1,000 residents"),
        (BLUE, TEAL, GOLD),
    ):
        complete = [
            fips for fips in counties
            if np.isfinite(data[column][fips]).all()
            and (fips != AUSTIN or column != CUSTOMER_RATE)
        ]
        if column == RESIDENT_RATE:
            ax.plot(hours, data[column][AUSTIN], color=color, marker=".", markersize=2, linewidth=1.3)
        else:
            cohort = np.column_stack([data[column][fips] for fips in complete])
            minute, prediction, reduction = common_breakpoint(hours, cohort)
            aggregate = np.sum if column == RAW else np.mean
            ax.plot(hours, aggregate(cohort, axis=1), color=color, linewidth=1.6,
                    label=f"Observed · {len(complete)} complete counties")
            ax.plot(hours, aggregate(prediction, axis=1), color=color, linestyle="--",
                    linewidth=1.1, label="Piecewise linear fit")
            ax.axvline(minute / 60, color=color, linestyle="--", linewidth=1, alpha=.55)
            ax.legend(loc="upper left", frameon=False, fontsize=8)
            breakpoint = start + timedelta(minutes=minute)
            summaries.append((window, column, len(complete), breakpoint.strftime("%Y-%m-%dT%H:%M:%SZ"),
                              f"{reduction:.2f}", " ".join(complete)))
        ax.axvline(landfall_hour, color=".4", linestyle=":", linewidth=1.2)
        ax.set_ylabel(label, fontsize=9)
        ax.set_ylim(bottom=0)
        ax.set_xlim(0, hours[-1])
        ax.grid(axis="y", color=".88", linewidth=.6)
        ax.spines[["right", "top"]].set_visible(False)
    axes[0].set_title(f"{window} window · starts {start:%b %d at %H:%M} UTC",
                      loc="left", fontsize=12, fontweight="bold")
    axes[-1].set_xlabel("Elapsed hours")


def main():
    counties = {row["county_fips"]: row["county"] for row in read_rows(DATA / "counties.csv")}
    FIGURES.mkdir(exist_ok=True)
    figure, axes = plt.subplots(3, 2, figsize=(12, 8.3), sharex="col", layout="constrained")
    figure.suptitle("Hurricane Nicholas | Texas power outages\n"
                    "Dotted line marks NHC landfall on September 14 at 05:30 UTC",
                    fontsize=15, fontweight="bold")
    summaries = []
    for index, (window, start) in enumerate(WINDOWS.items()):
        hours, data = get_window(window, counties)
        overview(window, hours, data, counties, axes[:, index], summaries)
        landfall_hour = (LANDFALL - start).total_seconds() / 3600
        with PdfPages(FIGURES / f"texas_counties_{window}.pdf") as pdf:
            for normalized in (False, True):
                county_pages(pdf, window, hours, data, counties, landfall_hour, normalized)
    figure.savefig(FIGURES / "outage_overview.png", dpi=170)
    plt.close(figure)
    write_rows(
        DATA / "common_breakpoints.csv",
        ["window", "response", "complete_counties", "breakpoint_utc",
         "sse_reduction_percent", "county_fips_list"],
        summaries,
    )


if __name__ == "__main__":
    main()
