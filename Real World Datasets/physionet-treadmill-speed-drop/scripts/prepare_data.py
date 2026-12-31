"""Prepare two PhysioNet treadmill tests on their original time axes."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

DATA = Path(__file__).resolve().parents[1] / "data"
TESTS = ("824_1", "2_1")
SOURCE_FIELDS = ("time", "Speed", "HR", "VO2", "VCO2", "RR", "VE", "ID_test", "ID")
SIGNALS = {
    "HR": "heart_rate_bpm",
    "VO2": "oxygen_uptake_ml_min",
    "VCO2": "carbon_dioxide_production_ml_min",
    "RR": "respiration_rate_breaths_min",
    "VE": "ventilation_l_min",
}


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        yield from csv.DictReader(file)


def write_rows(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def extract_source(path):
    rows_by_test = {test: [] for test in TESTS}
    for row in read_rows(path):
        if row["ID_test"] in rows_by_test:
            rows_by_test[row["ID_test"]].append([row[field] for field in SOURCE_FIELDS])
    for test, rows in rows_by_test.items():
        if not rows:
            raise ValueError(f"Source file contains no records for test {test}")
    for test, rows in rows_by_test.items():
        write_rows(DATA / f"source_{test}.csv", SOURCE_FIELDS, rows)


def prepare_test(test):
    by_time = defaultdict(list)
    for row in read_rows(DATA / f"source_{test}.csv"):
        by_time[int(row["time"])].append(row)

    observations = []
    for timestamp, rows in sorted(by_time.items()):
        speeds = {Decimal(row["Speed"]) for row in rows}
        if len(speeds) != 1:
            raise ValueError(f"Conflicting speeds at {timestamp} s for test {test}")
        physiological_values = []
        for field in SIGNALS:
            values = [Decimal(row[field]) for row in rows if row[field] != ""]
            physiological_values.append(mean(values) if values else "")
        observations.append((timestamp, speeds.pop(), physiological_values, len(rows)))

    # The terminal speed is taken directly from the final constant-speed segment.
    stop = len(observations) - 1
    terminal_speed = observations[stop][1]
    while stop > 0 and observations[stop - 1][1] == terminal_speed:
        stop -= 1
    if stop == 0 or observations[stop - 1][1] <= terminal_speed:
        raise ValueError(f"No terminal speed drop in test {test}")
    previous_time, previous_speed, _, _ = observations[stop - 1]
    event_time = observations[stop][0]

    write_rows(
        DATA / f"treadmill_{test}.csv",
        ("time_s", "seconds_from_speed_drop", "treadmill_speed_kmh", *SIGNALS.values(),
         "source_rows_at_time"),
        (
            (time, time - event_time, speed, *values, source_count)
            for time, speed, values, source_count in observations
        ),
    )
    return test, previous_time, previous_speed, event_time, terminal_speed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="PhysioNet v1.0.1 test_measure.csv")
    args = parser.parse_args()
    DATA.mkdir(exist_ok=True)
    if args.source:
        extract_source(args.source)
    events = [prepare_test(test) for test in TESTS]
    write_rows(
        DATA / "speed_drop_events.csv",
        ("test_id", "last_pre_drop_time_s", "pre_drop_speed_kmh",
         "first_terminal_speed_time_s", "terminal_speed_kmh"),
        events,
    )


if __name__ == "__main__":
    main()
