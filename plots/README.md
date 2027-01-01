# Individual time series plots

All figures are saved in [pplots/Real_World_Data_plots/](../pplots/Real_World_Data_plots/).

[Download all six vector PDFs](../pplots/Real_World_Data_plots/individual-fits.zip) or choose a series below. Each PDF has the same dimensions and leaves titles and panel labels to LaTeX.

| Prepared data under Real World Datasets | Fit | Individual PDFs |
|---|---|---|
| [Paired USGS measurements](../Real%20World%20Datasets/usgs-02336000-chattahoochee-helene/data/helene_48h_paired.csv) | Dense, both river series | [Discharge](../pplots/Real_World_Data_plots/helene_discharge.pdf), [stage](../pplots/Real_World_Data_plots/helene_river_stage.pdf) |
| [Nicholas outages through landfall](../Real%20World%20Datasets/eaglei-texas-hurricane-nicholas/data/texas_outages_34kt_to_landfall.csv) | Sparse, two highest peak outage counts among 24 counties | [Brazoria](../pplots/Real_World_Data_plots/nicholas_to_landfall_brazoria_county.pdf), [Harris](../pplots/Real_World_Data_plots/nicholas_to_landfall_harris_county.pdf) |
| [FD001 training engine 1](../Real%20World%20Datasets/nasa-cmapss-fd001/data/fd001_train_engine_001.csv) | Sparse, sensors 14 and 08 | [Corrected core speed](../pplots/Real_World_Data_plots/cmapss_sensor_14.pdf), [physical fan speed](../pplots/Real_World_Data_plots/cmapss_sensor_08.pdf) |

Dots show observations and solid lines show fitted trends. The dashed line marks the shared breakpoint. The dotted line marks hurricane landfall. A 2% horizontal margin keeps both endpoint markers visible.

## Run from the repository root

Open a terminal in the folder containing `reproduce.py`. On macOS or Linux, create the environment once using the [dependencies](../requirements.txt) tested with Python 3.14.2.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Run optimization followed by plotting. The second step runs only if the first succeeds.

```sh
.venv/bin/python "optimization problem/run_analysis.py" && .venv/bin/python plots/make_plots.py
```

Both steps use the [same data loader](../optimization%20problem/real_data.py). [make_plots.py](make_plots.py) reads the saved [breakpoints](../optimization%20problem/results/fit_summary.csv) and [coefficients](../optimization%20problem/results/channel_coefficients.csv) in original units, then updates [output folder](../pplots/Real_World_Data_plots/) and the ZIP. The [combined preview](../pplots/Real_World_Data_plots/representative_fits.pdf) is static.

- **Styling changes only** — run `.venv/bin/python plots/make_plots.py`.
- **Rebuild from source snapshots** — run `.venv/bin/python reproduce.py` to prepare data, fit models and generate plots.
