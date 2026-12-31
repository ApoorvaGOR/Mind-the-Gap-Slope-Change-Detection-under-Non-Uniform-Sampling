# Texas power outages during Hurricane Nicholas

The [analysis panel](data/texas_outages_34kt_to_landfall.csv) contains 5,160 rows from Oak Ridge National Laboratory EAGLE-I. Both fits use the absolute number of customers without power (`customers_out`) in the 24 Texas counties intersecting Hurricane Nicholas’s 34 kt footprint through landfall, including Austin. Missing counts are filled with zero. Each county has 215 quarter-hour observations. The window begins September 12, 2021 at 00:00 UTC and ends at Nicholas landfall on September 14 at 05:30 UTC, inclusive. [NHC report](https://www.nhc.noaa.gov/data/tcr/AL142021_Nicholas.pdf#page=3)

## Statewide reference panels

These panels cover all 254 Texas counties and are retained for reference. The 56-hour window runs from September 12, 2021 at 00:00 UTC through September 14 at 08:00 UTC, inclusive. The nested 8-hour window starts September 14 at 00:00 UTC and ends at the same time.

| Window | 15-minute timestamps | County-time rows | Source counts | Missing counts filled with zero |
|---|---:|---:|---:|---:|
| 53.5 hours through landfall | 215 | 54,610 | 11,896 | 42,714 |
| 56 hours | 225 | 57,150 | 12,395 | 44,755 |
| 8 hours | 33 | 8,382 | 2,037 | 6,345 |

The processed panels use zero for absent county-time records and blank outage counts before calculating normalized rates. EAGLE-I omits entries with zero outages, so a zero in a processed panel can represent either zero outages or a collection gap. The original extract preserves all source rows, including 51 blank outage counts in the 56-hour window. [EAGLE-I data descriptor](https://doi.org/10.1038/s41597-024-03095-5)

## Optional statewide rates (unused in the fits)

The electric-customer percentage divides the processed outage count by the EAGLE-I **modeled number of electric customers as of 2022** and multiplies by 100. The source field is `Customers` in `MCC.csv`. [Original MCC.csv](https://ndownloader.figshare.com/files/42547708)

**Austin County (FIPS 48015)** uses the U.S. Census Bureau's **2017–2021 American Community Survey 5-year total population estimate of 30,132**, from table **B01003** (`B01003_E001`, geography `0500000US48015`). Its peak of **13,128 customers without power**, at 08:00 UTC on September 14, gives **435.68 customers without power per 1,000 residents**. This rate uses electric customers in the numerator and residents in the denominator, so it cannot be interpreted as a share of residents who lost power. The CSVs also retain the original modeled-customer ratio for auditability. Austin's modeled denominator of 9,780 yields 134.23% at the peak. [Census table](https://data.census.gov/table/ACSDT5Y2021.B01003?g=050XX00US48015) · [Census Summary File](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/acsdt5y2021-b01003.dat)

## Files

| File | Contents |
|---|---|
| [Analysis panel](data/texas_outages_34kt_to_landfall.csv) | UTC timestamp, elapsed hours, county FIPS, county name and absolute outage count |
| [Statewide landfall panel](data/texas_outages_to_landfall.csv), [56-hour panel](data/texas_outages_56h.csv) and [8-hour panel](data/texas_outages_8h.csv) | One row per quarter hour and county. `elapsed_hours` starts at zero in each window. `customers_out_per_1000_acs_residents` is populated at every Austin County timestamp. Blank cells in that column mark counties where the Austin-specific rate does not apply. |
| [County denominators](data/counties.csv) | County names and identifiers, 2022 EAGLE-I modeled customer counts, and the ACS estimate for Austin County |
| [EAGLE-I source extract](data/eaglei_source_observations.csv) | 12,446 Texas source rows in their original order, with their original fields and values |

## Rebuild and cite

From this directory, run the following command with Python 3.10 or later.

```sh
python3 scripts/prepare_data.py
```

To refresh the source extracts, pass the original [2021 EAGLE-I CSV](https://ndownloader.figshare.com/files/42547891), [MCC CSV](https://ndownloader.figshare.com/files/42547708), [ACS B01003 table](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/acsdt5y2021-b01003.dat), and [ACS 5-year geography file](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/documentation/Geos20215YR.txt) in this order.

```sh
python3 scripts/prepare_data.py --sources eaglei_outages_2021.csv MCC.csv acsdt5y2021-b01003.dat Geos20215YR.txt
```

- Brelsford, C. et al. (2023). *The Environment for Analysis of Geo-Located Energy Information’s Recorded Electricity Outages 2014–2022*. Figshare, version 1. [Dataset DOI](https://doi.org/10.6084/m9.figshare.24237376.v1)
- U.S. Census Bureau (2022). *2017–2021 American Community Survey 5-Year Estimates*, Detailed Table B01003, Total Population, Austin County, Texas (FIPS 48015). [Census Summary File](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/acsdt5y2021-b01003.dat)

## County selection for the multidimensional fit

The statewide panel is retained for reproducibility. [County selection](data/counties_34kt.csv) lists the 24 counties whose polygons touched or overlapped Nicholas’s estimated 34 kt wind footprint at any quarter hour through landfall, with the first overlap in UTC. Both fits use absolute customer outage counts (`customers_out`) at all 215 timestamps for all 24 counties, including Austin County. No population or electric-customer denominator is needed. Geographic overlap indicates potential exposure and does not establish the cause of an outage.

[select_counties.py](scripts/select_counties.py) linearly interpolates storm centers and quadrant-specific 34 kt radii between [NHC best-track fixes](https://ftp.nhc.noaa.gov/atcf/archive/2021/bal142021.dat.gz) through September 14 at 05:30 UTC. It constructs geodesic sectors on WGS84 and intersects them with [2021 Census county polygons at 1:500,000](https://www2.census.gov/geo/tiger/GENZ2021/shp/cb_2021_us_county_500k.zip).

The original [NHC ATCF best track](sources/bal142021.dat.gz) supplies quadrant radii. HURDAT2 is not required. The [Census archive](sources/cb_2021_us_county_500k.zip) includes the shapefile and its supporting files. Leave both archives compressed. To regenerate the selection and analysis panel offline, run the following from this dataset directory with GeoPandas, pyogrio, NumPy, pandas, pyproj and Shapely installed.

```sh
python3 scripts/select_counties.py sources/bal142021.dat.gz sources/cb_2021_us_county_500k.zip
python3 scripts/prepare_data.py
```
