"""Export FD001 training engine 1 from the workshop's pinned workbook."""

import csv
from itertools import takewhile
from math import isfinite
from pathlib import Path

from openpyxl import load_workbook

DATA = Path(__file__).resolve().parents[1] / "data"
WORKBOOK = DATA / "NASA_FD001_sensor_by_cycle.xlsx"
SENSOR_COLUMNS = [f"sensor_{number:02d}" for number in range(1, 22)]
EXPECTED_CYCLES = tuple(range(1, 193))


def write_csv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    workbook = load_workbook(WORKBOOK, read_only=True, data_only=True)
    try:
        rows = workbook["Train sensors"].iter_rows(values_only=True)
        header = next(rows)
        engine_rows = list(takewhile(lambda row: row[0] == 1, rows))
    finally:
        workbook.close()

    sensors = [row for row in engine_rows if str(row[1]).startswith("Sensor ")]
    rul_rows = [row for row in engine_rows if row[2] == "RUL"]
    expected_sensors = [f"Sensor {number:02d}" for number in range(1, 22)]
    if [row[1] for row in sensors] != expected_sensors or len(rul_rows) != 1:
        raise ValueError("Expected 21 ordered sensor rows and one RUL row for training engine 1")

    end = 5 + len(EXPECTED_CYCLES)
    cycles = header[5:end]
    rul = rul_rows[0][5:end]
    if cycles != EXPECTED_CYCLES or rul != tuple(range(191, -1, -1)):
        raise ValueError("Unexpected cycle or remaining-useful-life index")

    values = list(zip(*(row[5:end] for row in sensors), strict=True))
    if any(not isinstance(value, (int, float)) or not isfinite(value)
           for cycle_values in values for value in cycle_values):
        raise ValueError("Missing or invalid sensor measurement")

    write_csv(
        DATA / "fd001_train_engine_001.csv",
        ["cycle", *SENSOR_COLUMNS],
        ((cycle, *cycle_values) for cycle, cycle_values in zip(cycles, values, strict=True)),
    )
    write_csv(
        DATA / "sensor_metadata.csv",
        ["column", "workbook_label", "symbol", "description", "unit"],
        ((column, *row[1:5]) for column, row in zip(SENSOR_COLUMNS, sensors, strict=True)),
    )


if __name__ == "__main__":
    main()
