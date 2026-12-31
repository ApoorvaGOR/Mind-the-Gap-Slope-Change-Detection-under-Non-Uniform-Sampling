"""Rebuild the prepared datasets, fit tables and figures from local snapshots."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def run(folder, *args):
    subprocess.run([sys.executable, "-B", *args], cwd=folder, check=True)


if __name__ == "__main__":
    data = ROOT / "Real World Datasets"
    storm = data / "eaglei-texas-hurricane-nicholas"
    run(storm, "scripts/select_counties.py", "sources/bal142021.dat.gz",
        "sources/cb_2021_us_county_500k.zip")
    for folder in (storm, data / "usgs-02336000-chattahoochee-helene", data / "nasa-cmapss-fd001"):
        run(folder, "scripts/prepare_data.py")
    run(ROOT / "optimization problem", "run_analysis.py")
