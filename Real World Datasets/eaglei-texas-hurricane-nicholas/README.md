# Texas power outages during Hurricane Nicholas

Use [texas_outages_34kt_to_landfall.csv](data/texas_outages_34kt_to_landfall.csv) for the outage series. Each row gives the number of electric customers without power in one county at one time. The panel contains **24 counties × 215 timestamps = 5,160 rows**. The [fitting code](../../optimization%20problem/real_data.py) also reads [counties_34kt.csv](data/counties_34kt.csv) to check county membership.

## Why 53.5 hours?

We chose **September 12, 2021 at 00:00 UTC** as a common starting point to include observations before the storm’s estimated wind footprint reached any selected county. This is hour zero on the plots. The endpoint is the [National Hurricane Center’s reported landfall](https://www.nhc.noaa.gov/data/tcr/AL142021_Nicholas.pdf#page=3) on **September 14 at 05:30 UTC**.

The two full days to midnight on September 14 contribute 48 hours. Another 5 hours and 30 minutes brings the total to 53.5 hours. At 15-minute spacing, that gives 214 intervals and **215 timestamps** including both endpoints.

## How were the 24 counties selected?

1. Start with all 254 Texas county polygons from the 2021 U.S. Census Bureau boundaries.
2. Read the storm center and the estimated reach of winds of at least 34 knots from the National Hurricane Center (NHC) best track. The reach varies by quadrant and over time. The first available 34-knot record is September 12 at 12:00 UTC.
3. From that record through landfall, linearly interpolate the center and the four radii every 15 minutes. At each time, draw one sector per nonzero radius using distances on the WGS84 ellipsoid. Together the sectors form the estimated wind footprint.
4. Keep a county if its polygon touches or overlaps the footprint at least once. This selects **24 distinct counties**. The [county list](data/counties_34kt.csv) records each county’s first overlap in UTC.

Every selected county contributes the full 53.5 hours, including observations before its first overlap. The geographic rule measures potential exposure. It cannot establish what caused an individual outage.

## How to read the panel

| Column | Meaning |
|---|---|
| `timestamp_utc` | Observation time in UTC |
| `elapsed_hours` | Hours since the common start, from 0 to 53.5 in steps of 0.25 |
| `county_fips` | Five-digit county identifier used to match outage records to Census polygons |
| `county` | County name from the Census boundary file |
| `customers_out` | Absolute number of electric customers without power at that time, used directly in both fits |

Of the 5,160 county-time pairs, 3,319 have a reported count. We assign zero to the 2 blank counts and 1,839 pairs with no record. EAGLE-I omits zero-outage entries, so a zero can also reflect a gap in reporting. See the [EAGLE-I data descriptor](https://doi.org/10.1038/s41597-024-03095-5).

## Rebuild the two CSVs

With the [repository dependencies](../../requirements.txt) installed, run this command from the directory containing this README. Leave both compressed archives intact.

```sh
python3 scripts/prepare_data.py
```

The command runs offline. It overwrites the two files in `data/` and leaves the three inputs in `sources/` unchanged.

| File | Purpose |
|---|---|
| [EAGLE-I extract](sources/eaglei_source_observations.csv) | Preserves 11,947 Texas source rows within the 53.5-hour window, before county selection or zero filling. Keeping statewide observations lets the geographic selection be reproduced independently. |
| [NHC best track](sources/bal142021.dat.gz) | Contains Nicholas’s storm positions and quadrant wind radii in nautical miles. The script reads the 34-knot records from this [NHC archive](https://ftp.nhc.noaa.gov/atcf/archive/2021/bal142021.dat.gz). |
| [Census boundaries](sources/cb_2021_us_county_500k.zip) | Contains the [2021 U.S. county shapefile at 1:500,000](https://www2.census.gov/geo/tiger/GENZ2021/shp/cb_2021_us_county_500k.zip) and supporting files. Supplies the polygons, names and county codes. |
| [select_counties.py](scripts/select_counties.py) | Computes the wind footprints and writes the county list with first overlap times. Called automatically by the preparation script. |
| [prepare_data.py](scripts/prepare_data.py) | Runs county selection, matches EAGLE-I observations by county code and UTC time, fills missing counts and writes the complete panel. |

### EAGLE-I source and optional refresh

Brelsford, C. et al. (2023). *The Environment for Analysis of Geo-Located Energy Information’s Recorded Electricity Outages 2014–2022*. [Figshare, version 1](https://doi.org/10.6084/m9.figshare.24237376.v1).

Only to replace the included extract, download the [annual 2021 CSV](https://ndownloader.figshare.com/files/42547891) and run `python3 scripts/prepare_data.py --source eaglei_outages_2021.csv`. This filters the annual file to Texas and the inclusive time window before rebuilding both outputs.
