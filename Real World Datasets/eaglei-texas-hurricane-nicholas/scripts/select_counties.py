"""Identify Texas counties intersecting the 34 kt footprint through landfall."""

import csv
import gzip
from pathlib import Path
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod
from shapely.geometry import Polygon

DATA = Path(__file__).resolve().parents[1] / "data"
GEOD = Geod(ellps="WGS84")


def track(path):
    fixes = {}
    with gzip.open(path, "rt") as file:
        for row in csv.reader(file, skipinitialspace=True):
            if row[11] != "34" or row[12] != "NEQ":
                continue
            time = pd.to_datetime(row[2] + (row[3] or "00"), format="%Y%m%d%H%M", utc=True)
            if time <= pd.Timestamp("2021-09-14T05:30Z"):
                fixes[time] = [float(row[6][:-1])/10, -float(row[7][:-1])/10,
                               *map(float, row[13:17])]
    frame = pd.DataFrame.from_dict(fixes, orient="index").sort_index()
    if frame.index[-1] != pd.Timestamp("2021-09-14T05:30Z"):
        raise ValueError("Missing Nicholas landfall fix")
    return frame.resample("15min").interpolate("time")


def sectors(lat, lon, *radii):
    for quadrant, radius in enumerate(radii):
        if radius <= 0:
            continue
        bearings = 90 * quadrant + np.linspace(0, 90, 361)
        points = [GEOD.fwd(lon, lat, angle, radius * 1852)[:2] for angle in bearings]
        yield Polygon([(lon, lat), *points])


def main(best_track, boundaries):
    counties = gpd.read_file(boundaries, where="STATEFP = '48'").to_crs(4326)
    if len(counties) != 254:
        raise ValueError("Expected 254 Texas counties")
    first = {}
    for time, fix in track(best_track).iterrows():
        for sector in sectors(*fix):
            for fips in counties.loc[counties.intersects(sector), "GEOID"]:
                first.setdefault(fips, time.strftime("%Y-%m-%dT%H:%M:%SZ"))
    selected = counties[counties.GEOID.isin(first)].sort_values("GEOID")
    with (DATA / "counties_34kt.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["county_fips", "county", "first_overlap_utc"])
        for row in selected.itertuples():
            writer.writerow([row.GEOID, row.NAME + " County", first[row.GEOID]])


if __name__ == "__main__":
    main(*sys.argv[1:])
