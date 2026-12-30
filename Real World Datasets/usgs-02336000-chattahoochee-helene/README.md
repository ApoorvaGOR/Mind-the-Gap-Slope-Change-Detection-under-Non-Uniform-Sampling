# Chattahoochee River discharge and stage during Hurricane Helene

This repository contains USGS continuous observations from **station 02336000, Chattahoochee River at Atlanta, Georgia**. The snapshot covers **September 24, 2024 at 00:00 UTC through October 2, 2024 at 00:00 UTC**, inclusive. The shorter paired file follows the 48-hour time axis in the accompanying signal review. [USGS station page](https://waterdata.usgs.gov/monitoring-location/USGS-02336000/)

| Measurement | USGS parameter | Unit |
|---|---|---|
| Discharge, the volume of water passing the gage per unit time | `00060` | Cubic feet per second |
| River stage, the water surface height relative to the gage datum | `00065` | Feet |

Stage and discharge describe the same river at the same site. USGS generally derives continuous discharge from stage using a rating curve, so the two series are physically related. [USGS streamgaging methods](https://www.usgs.gov/water-science-school/science/how-does-usgs-collect-streamflow-data)

## Files

| File | Contents |
|---|---|
| [`data/usgs_continuous.geojson`](data/usgs_continuous.geojson) | Original USGS API response, including source metadata and record identifiers |
| [`data/continuous_observations.csv`](data/continuous_observations.csv) | One row per published observation in the wider window. Includes 717 discharge records and 715 stage records |
| [`data/helene_48h_paired.csv`](data/helene_48h_paired.csv) | 137 timestamps in the 48-hour review window at which both measurements exist. The join uses exact timestamps |
| [`scripts/prepare_data.py`](scripts/prepare_data.py) | Standard-library Python script to regenerate the CSVs or download a fresh USGS snapshot |

Both CSVs include the observation time in UTC, the same time in `America/New_York` with its UTC offset, and elapsed hours from September 26 at 18:00 UTC. The long CSV retains the source value, parameter code, units, approval status, qualifiers, time-series ID, record ID, and last modification timestamp. The paired CSV places discharge and stage in separate columns and keeps each measurement's approval status and qualifiers. Empty qualifier fields mean USGS returned no qualifier.

## Is it nonuniformly sampled?

**Yes, at the level of available observations.** Every timestamp falls on a quarter-hour mark in this snapshot. Most consecutive records are 15 minutes apart, but gaps in the available record make the observed time spacings unequal.

| Series in the 48-hour window | Records | 15-minute intervals | Longer intervals | Longest interval |
|---|---:|---:|---:|---:|
| Discharge | 145 | 134 | 10 | 2 hours |
| Stage | 143 | 139 | 3 | 9 hours 15 minutes |
| Discharge and stage paired by timestamp | 137 | 134 | 2 | 9 hours 30 minutes |

The two long gaps in the paired file run from **07:00 to 16:30 UTC** and from **17:30 to 22:30 UTC**, both on September 27. The paired export drops times at which only one series has a valid value. Both exports preserve the original timestamps and values, with no interpolation or resampling. Use `hours_from_plot_start` as the time coordinate for time-sensitive analyses.

USGS marked all records in this snapshot **Approved**. It also qualified 10 discharge records as **ESTIMATED**, all within the 48-hour window. The exports retain those records and their qualifiers. [USGS API data documentation](https://api.waterdata.usgs.gov/docs/ogcapi/)

## Hurricane Helene timeline

The review's 48-hour window runs from **September 26 at 18:00 UTC to September 28 at 18:00 UTC**, or **2:00 p.m. EDT on September 26 to 2:00 p.m. EDT on September 28**. This window includes landfall, the storm's passage through Georgia, and the rise and subsequent fall in the river records. NWS Atlanta documents prolonged heavy rain and flooding in the region around September 24–27. [NWS Atlanta September 2024 climate summary](https://www.weather.gov/ffc/September2024climatesummary)

| Event | UTC | Atlanta local time (EDT) | Time on review axis |
|---|---|---|---:|
| Review window begins | Sep 26, 18:00 | Sep 26, 2:00 p.m. | 0 h |
| Helene makes Category 4 landfall in Florida's Big Bend | Sep 27, 03:10 | Sep 26, 11:10 p.m. | 9 h 10 min |
| Helene weakens to a tropical storm near Macon, Georgia | Sep 27, around 09:00 | Sep 27, around 5:00 a.m. | ≈15 h |
| Highest discharge value in the snapshot, 21,000 ft³/s, recorded twice | Sep 27, 17:00 and 17:30 | Sep 27, 1:00 and 1:30 p.m. | 23 h and 23 h 30 min |
| Highest stage value in the snapshot, 23.75 ft | Sep 27, 17:15 | Sep 27, 1:15 p.m. | 23 h 15 min |
| Review window ends | Sep 28, 18:00 | Sep 28, 2:00 p.m. | 48 h |

Storm times come from the [National Hurricane Center landfall update](https://www.nhc.noaa.gov/archive/2024/al09/al092024.update.09270318.shtml) and [Hurricane Helene tropical cyclone report](https://www.nhc.noaa.gov/data/tcr/AL092024_Helene.pdf#page=4). River times come from the downloaded records. The 17:30 discharge value carries the `ESTIMATED` qualifier. Any fitted breakpoints from the review are model estimates. The source observations record water levels and flow at the timestamps shown above.

## View or download from USGS

- [View the station and historical graphs](https://waterdata.usgs.gov/monitoring-location/USGS-02336000/). Under continuous data, select Discharge or Gage height, set the dates, and use the graph's download menu.
- [Download discharge and stage for the wider window directly as CSV](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=csv&monitoring_location_id=USGS-02336000&parameter_code=00060%2C00065&time=2024-09-24T00%3A00%3A00Z%2F2024-10-02T00%3A00%3A00Z&limit=10000).
- [Download the same USGS API response as GeoJSON](https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?f=json&monitoring_location_id=USGS-02336000&parameter_code=00060%2C00065&time=2024-09-24T00%3A00%3A00Z%2F2024-10-02T00%3A00%3A00Z&limit=10000).

Rebuild both CSVs from the included snapshot with Python 3.10 or later:

```sh
python3 scripts/prepare_data.py
```

To refresh the source snapshot and rebuild the exports, run `python3 scripts/prepare_data.py --download`. The script accepts an optional `USGS_API_KEY` environment variable for the refresh. USGS may revise historical records, so use the included snapshot to reproduce the counts in this README.

## Data citation

U.S. Geological Survey, 2026, *USGS Water Data for the Nation*, National Water Information System database, continuous discharge and gage height for station USGS-02336000, September 24–October 2, 2024 UTC. API snapshot timestamp December 30, 2026, 04:34 UTC. [Dataset DOI](https://doi.org/10.5066/F7P55KJN) · [USGS citation guidance](https://waterdata.usgs.gov/citation/)

Credit the U.S. Geological Survey when reusing these public-domain USGS observations. [USGS reuse and attribution guidance](https://www.usgs.gov/information-policies-and-instructions/copyrights-and-credits)
