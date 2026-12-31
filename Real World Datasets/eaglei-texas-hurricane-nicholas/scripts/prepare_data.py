"""Build the Texas county panels from the included source extracts."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
START = datetime(2021, 9, 12, tzinfo=timezone.utc)
END = datetime(2021, 9, 14, 8, tzinfo=timezone.utc)
LANDFALL = datetime(2021, 9, 14, 5, 30, tzinfo=timezone.utc)
WINDOWS = {
    "to_landfall": (START, LANDFALL),
    "56h": (START, END),
    "8h": (datetime(2021, 9, 14, tzinfo=timezone.utc), END),
}


def read_rows(path, delimiter=","):
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file, delimiter=delimiter)


def write_rows(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def extract_sources(outages, geography):
    counties = {
        row["STATE"] + row["COUNTY"]: row["NAME"].removesuffix(", Texas")
        for row in read_rows(geography, "|")
        if row["STATE"] == "48" and row["SUMLEVEL"] == "050" and row["COMPONENT"] == "00"
    }
    if len(counties) != 254:
        raise ValueError(f"Expected 254 Texas counties, got {len(counties)}")

    write_rows(DATA / "counties.csv", ["county_fips", "county"], sorted(counties.items()))

    start = START.strftime("%Y-%m-%d %H:%M:%S")
    end = END.strftime("%Y-%m-%d %H:%M:%S")
    # Filter the 1.14 GB national file before parsing individual CSV fields.
    with outages.open(encoding="utf-8-sig", newline="") as source:
        header = next(source).rstrip("\r\n")
        if header != "fips_code,county,state,customers_out,run_start_time":
            raise ValueError(f"Unexpected EAGLE-I header: {header}")
        records = csv.reader(
            line for line in source
            if line[:5] in counties and start <= line.rstrip("\r\n")[-19:] <= end
        )
        write_rows(DATA / "eaglei_source_observations.csv", header.split(","), records)


def build_panels():
    counties = list(read_rows(DATA / "counties.csv"))
    observations = {}
    for row in read_rows(DATA / "eaglei_source_observations.csv"):
        timestamp = datetime.fromisoformat(row["run_start_time"]).replace(tzinfo=timezone.utc)
        elapsed = timestamp - START
        key = row["fips_code"], timestamp
        if key in observations or not START <= timestamp <= END or elapsed % timedelta(minutes=15):
            raise ValueError(f"Unexpected source observation: {key}")
        observations[key] = int(row["customers_out"] or "0")

    footprint = {r["county_fips"] for r in read_rows(DATA / "counties_34kt.csv")}
    for window, (start, end) in WINDOWS.items():
        timestamps = [
            start + timedelta(minutes=15 * i)
            for i in range((end - start) // timedelta(minutes=15) + 1)
        ]
        rows = []
        for timestamp in timestamps:
            hours = (timestamp - start).total_seconds() / 3600
            for county in counties:
                fips = county["county_fips"]
                value = observations.get((fips, timestamp), 0)
                rows.append((
                    timestamp.strftime("%Y-%m-%dT%H:%M:%SZ"), f"{hours:g}", fips, county["county"],
                    value,
                ))
        if window == "to_landfall":
            selected = [r for r in rows if r[2] in footprint]
            if not footprint or len(selected) != len(footprint) * len(timestamps):
                raise ValueError("Incomplete wind footprint panel")
            write_rows(
                DATA / "texas_outages_34kt_to_landfall.csv",
                ["timestamp_utc", "elapsed_hours", "county_fips", "county", "customers_out"],
                selected,
            )
        write_rows(
            DATA / f"texas_outages_{window}.csv",
            [
                "timestamp_utc", "elapsed_hours", "county_fips", "county", "customers_out",
            ],
            rows,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--sources", type=Path, nargs=2,
        metavar=("OUTAGE_CSV", "GEOGRAPHY_TXT"),
        help="Refresh the extracts from the two original downloads before building the panels.",
    )
    args = parser.parse_args()
    if args.sources:
        extract_sources(*args.sources)
    build_panels()
