# Texas power outages during Hurricane Nicholas

This dataset contains Oak Ridge National Laboratory EAGLE-I outage records for all 254 Texas counties during Hurricane Nicholas (AL142021). The 56-hour window runs from September 12, 2021 at 00:00 UTC through September 14 at 08:00 UTC, inclusive. The nested 8-hour window starts September 14 at 00:00 UTC and ends at the same time.

| Window | 15-minute timestamps | County-time rows | Source counts | Missing counts filled with zero |
|---|---:|---:|---:|---:|
| 56 hours | 225 | 57,150 | 12,395 | 44,755 |
| 8 hours | 33 | 8,382 | 2,037 | 6,345 |

The processed panels use zero for absent county-time records and blank outage counts before calculating normalized rates. EAGLE-I omits entries with zero outages, so a zero in a processed panel can represent either zero outages or a collection gap. The original extract preserves all source rows, including 51 blank outage counts in the 56-hour window. [EAGLE-I data descriptor](https://doi.org/10.1038/s41597-024-03095-5)

## Normalization

The electric-customer percentage divides the processed outage count by the EAGLE-I **modeled number of electric customers as of 2022** and multiplies by 100. The source field is `Customers` in `MCC.csv`. [Original MCC.csv](https://ndownloader.figshare.com/files/42547708)

**Austin County (FIPS 48015)** uses the U.S. Census Bureau's **2017–2021 American Community Survey 5-year total population estimate of 30,132**, from table **B01003** (`B01003_E001`, geography `0500000US48015`). Its peak of **13,128 customers without power**, at 08:00 UTC on September 14, gives **435.68 customers without power per 1,000 residents**. This rate uses electric customers in the numerator and residents in the denominator, so it cannot be interpreted as a share of residents who lost power. The CSVs also retain the original modeled-customer ratio for auditability. Austin's modeled denominator of 9,780 yields 134.23% at the peak. [Census table](https://data.census.gov/table/ACSDT5Y2021.B01003?g=050XX00US48015) · [Census Summary File](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/acsdt5y2021-b01003.dat)

## Files

| File | Contents |
|---|---|
| [56-hour panel](data/texas_outages_56h.csv) and [8-hour panel](data/texas_outages_8h.csv) | One row per quarter hour and county. `elapsed_hours` starts at zero in each window. `customers_out_per_1000_acs_residents` is populated at every Austin County timestamp. Blank cells in that column mark counties where the Austin-specific rate does not apply. |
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
