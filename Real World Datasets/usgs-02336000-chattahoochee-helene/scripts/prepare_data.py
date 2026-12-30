"""Rebuild CSVs from the checked-in USGS snapshot, or refresh it explicitly."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[1] / "data"
SNAPSHOT = DATA / "usgs_continuous.geojson"
STATION = "USGS-02336000"
PARAMETERS = {"00060": ("discharge", "ft^3/s"), "00065": ("stage", "ft")}
ORIGIN = datetime(2024, 9, 26, 18, tzinfo=timezone.utc)
PLOT_END = ORIGIN + timedelta(hours=48)
ATLANTA = ZoneInfo("America/New_York")
QUERY = {
    "monitoring_location_id": STATION,
    "parameter_code": ",".join(PARAMETERS),
    "time": "2024-09-24T00:00:00Z/2024-10-02T00:00:00Z",
    "limit": 10000,
    "f": "json",
}
URL = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?" + urlencode(QUERY)
TIME_COLUMNS = ("timestamp_utc", "timestamp_atlanta", "hours_from_plot_start")
LONG_COLUMNS = (*TIME_COLUMNS, "parameter_code", "measurement", "value", "unit",
                "approval_status", "qualifiers", "time_series_id", "source_record_id",
                "last_modified")
PAIRED_COLUMNS = (*TIME_COLUMNS, "discharge_cfs", "stage_ft", "discharge_approval_status",
                  "stage_approval_status", "discharge_qualifiers", "stage_qualifiers")


def download():
    headers = {"Accept": "application/geo+json", "User-Agent": "usgs-02336000-helene-data/1.0"}
    if os.environ.get("USGS_API_KEY"):
        headers["X-Api-Key"] = os.environ["USGS_API_KEY"]
    with urlopen(Request(URL, headers=headers), timeout=45) as response:
        return response.read()


def load_series(payload):
    document = json.loads(payload)
    features = document["features"]
    if document["numberReturned"] != len(features):
        raise ValueError("USGS response count does not match features")
    if any(link["rel"] == "next" for link in document.get("links", [])):
        raise ValueError("The fixed-window download unexpectedly spans multiple pages")
    series = {code: {} for code in PARAMETERS}
    for feature in features:
        row = feature["properties"]
        code = row["parameter_code"]
        name, unit = PARAMETERS[code]
        if row["monitoring_location_id"] != STATION or row["unit_of_measure"] != unit:
            raise ValueError("Unexpected station or units in the USGS response")
        instant = datetime.fromisoformat(row["time"]).astimezone(timezone.utc)
        if instant in series[code]:
            raise ValueError(f"Multiple records for {code} at {instant}")
        series[code][instant] = {
            "parameter_code": code, "measurement": name, "value": row["value"], "unit": unit,
            "approval_status": row["approval_status"], "qualifiers": "|".join(row["qualifier"] or []),
            "time_series_id": row["time_series_id"], "source_record_id": feature["id"],
            "last_modified": row["last_modified"],
        }
    if any(not records for records in series.values()):
        raise ValueError("Expected both discharge and stage")
    return series


def time_fields(instant):
    return dict(timestamp_utc=instant.isoformat().replace("+00:00", "Z"),
                timestamp_atlanta=instant.astimezone(ATLANTA).isoformat(),
                hours_from_plot_start=(instant - ORIGIN).total_seconds() / 3600)


def write_csv(filename, fields, rows):
    with (DATA / filename).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch a fresh USGS snapshot.")
    args = parser.parse_args()
    payload = download() if args.download else SNAPSHOT.read_bytes()
    series = load_series(payload)
    discharge, stage = series["00060"], series["00065"]
    observations = (
        {**time_fields(instant), **series[code][instant]}
        for instant in sorted(discharge.keys() | stage.keys())
        for code in PARAMETERS
        if instant in series[code]
    )
    pairs = []
    for instant in sorted(discharge.keys() & stage.keys()):
        flow, level = discharge[instant], stage[instant]
        if ORIGIN <= instant <= PLOT_END and flow["value"] is not None and level["value"] is not None:
            pairs.append({**time_fields(instant), "discharge_cfs": flow["value"],
                          "stage_ft": level["value"],
                          "discharge_approval_status": flow["approval_status"],
                          "stage_approval_status": level["approval_status"],
                          "discharge_qualifiers": flow["qualifiers"],
                          "stage_qualifiers": level["qualifiers"]})
    write_csv("continuous_observations.csv", LONG_COLUMNS, observations)
    write_csv("helene_48h_paired.csv", PAIRED_COLUMNS, pairs)
    if args.download:
        SNAPSHOT.write_bytes(payload)
    print(f"{len(discharge)} discharge records, {len(stage)} stage records, {len(pairs)} 48-hour pairs")


if __name__ == "__main__":
    main()
