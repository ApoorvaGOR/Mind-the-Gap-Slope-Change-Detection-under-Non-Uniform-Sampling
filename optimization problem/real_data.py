"""Read the repository's prepared datasets on their shared time axes."""

import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

DATASETS = Path(__file__).resolve().parents[1] / "Real World Datasets"


@dataclass(frozen=True)
class Dataset:
    key: str
    title: str
    x: np.ndarray
    values: np.ndarray
    names: tuple[str, ...]
    labels: tuple[str, ...]
    units: tuple[str, ...]
    x_label: str
    standardize: bool
    start_utc: datetime | None = None
    event_hour: float | None = None
    peak_outage_counts: tuple[int, ...] = ()

    @property
    def k(self):
        return len(self.names) // 4

    def scales(self):
        if not self.standardize:
            return np.ones(len(self.values))
        spread = np.std(self.values, axis=1)
        return np.where(np.ptp(self.values, axis=1) > 0, spread, 1.)


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def read_usgs():
    path = DATASETS / "usgs-02336000-chattahoochee-helene/data/helene_48h_paired.csv"
    rows = read_rows(path)
    names = ("discharge_cfs", "stage_ft")
    values = np.array([[float(row[name]) for row in rows] for name in names])
    return Dataset(
        "helene", "Chattahoochee River during Hurricane Helene",
        np.array([float(row["hours_from_plot_start"]) for row in rows]), values,
        names, ("Discharge", "River stage"), ("ft³/s", "ft"),
        "Hours since Sep 26, 18:00 UTC", True,
        start_utc=datetime.fromisoformat(rows[0]["timestamp_utc"]),
    )


def read_eaglei():
    path = DATASETS / "eaglei-texas-hurricane-nicholas/data/texas_outages_34kt_to_landfall.csv"
    footprint = read_rows(path.with_name("counties_34kt.csv"))
    eligible = {row["county_fips"] for row in footprint}
    rows = [row for row in read_rows(path) if row["county_fips"] in eligible]
    names = {row["county_fips"]: row["county"] for row in rows}
    if names.keys() != eligible:
        raise ValueError("Missing outage data for a county in the wind footprint")
    timestamps = {row["timestamp_utc"]: float(row["elapsed_hours"]) for row in rows}
    county_ids, utc_times = sorted(names), sorted(timestamps)
    x = np.array([timestamps[time] for time in utc_times])
    records = {(row["county_fips"], row["timestamp_utc"]): row for row in rows}
    if len(records) != len(rows) or len(rows) != len(county_ids) * len(utc_times):
        raise ValueError("Expected one record per county and timestamp through landfall")
    values = np.array([
        [float(records[fips, time]["customers_out"]) for time in utc_times]
        for fips in county_ids
    ])
    peaks = tuple(max(int(records[fips, time]["customers_out"]) for time in utc_times)
                  for fips in county_ids)
    start = datetime.fromisoformat(utc_times[0])
    landfall = datetime.fromisoformat("2021-09-14T05:30:00+00:00")
    if datetime.fromisoformat(utc_times[-1]) != landfall:
        raise ValueError("Expected the last outage observation at Nicholas landfall")
    return Dataset(
        "nicholas_to_landfall", "Texas power outages through Hurricane Nicholas landfall",
        x, values, tuple(county_ids), tuple(names[fips] for fips in county_ids),
        ("Customers out",) * len(county_ids),
        f"Hours since {start:%b %d, %H:%M} UTC", False,
        start_utc=start, event_hour=(landfall - start).total_seconds() / 3600,
        peak_outage_counts=peaks,
    )


def read_cmapss():
    data = DATASETS / "nasa-cmapss-fd001/data"
    rows = read_rows(data / "fd001_train_engine_001.csv")
    metadata = read_rows(data / "sensor_metadata.csv")
    names = tuple(row["column"] for row in metadata)
    symbols = tuple(f"Sensor {name[-2:]} ({row['symbol']})"
                    for name, row in zip(names, metadata, strict=True))
    return Dataset(
        "cmapss", "NASA C-MAPSS FD001 · Training engine 1",
        np.array([int(row["cycle"]) for row in rows]),
        np.array([[float(row[name]) for row in rows] for name in names]),
        names, symbols, tuple(row["unit"] for row in metadata),
        "Operating cycle", True,
    )


def load_datasets():
    return (read_usgs(), read_eaglei(), read_cmapss())
