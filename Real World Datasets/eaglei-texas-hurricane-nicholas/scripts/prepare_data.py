"""Rebuild the Nicholas county selection and outage panel from local sources."""

import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path

from select_counties import DATA, main as select_counties

SOURCES = DATA.parent / "sources"
EXTRACT = SOURCES / "eaglei_source_observations.csv"
START = datetime(2021, 9, 12)  # All EAGLE-I times are UTC.
LANDFALL = datetime(2021, 9, 14, 5, 30)
STEP = timedelta(minutes=15)


def refresh(path):
    """Keep Texas records in the inclusive time window from the annual CSV."""
    if path.resolve() == EXTRACT.resolve():
        raise ValueError("Supply the annual EAGLE-I file, not the local extract")
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = [r for r in reader if r["state"] == "Texas"
                and str(START) <= r["run_start_time"] <= str(LANDFALL)]
    if not rows:
        raise ValueError("No matching Texas observations")
    with EXTRACT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=reader.fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def build():
    DATA.mkdir(exist_ok=True)
    select_counties(SOURCES / "bal142021.dat.gz", SOURCES / "cb_2021_us_county_500k.zip")
    with (DATA / "counties_34kt.csv").open() as f:
        counties = {r["county_fips"]: r["county"] for r in csv.DictReader(f)}
    observations = {}
    with EXTRACT.open() as f:
        for row in csv.DictReader(f):
            code = row["fips_code"]
            if code not in counties:
                continue
            time = datetime.fromisoformat(row["run_start_time"])
            key = time, code
            if key in observations or not START <= time <= LANDFALL or (time - START) % STEP:
                raise ValueError(f"Unexpected observation {key}")
            observations[key] = int(row["customers_out"] or 0)

    with (DATA / "texas_outages_34kt_to_landfall.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["timestamp_utc", "elapsed_hours", "county_fips", "county", "customers_out"])
        for i in range((LANDFALL - START) // STEP + 1):
            time = START + i * STEP
            for code, name in counties.items():
                writer.writerow([time.isoformat() + "Z", f"{i / 4:g}", code, name,
                                 observations.get((time, code), 0)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Optional annual EAGLE-I CSV to refresh the extract")
    args = parser.parse_args()
    if args.source:
        refresh(args.source)
    build()
