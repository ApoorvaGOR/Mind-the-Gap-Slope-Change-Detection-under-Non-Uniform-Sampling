# Individual time series plots

## Run from a local terminal

Open the repository in your editor and start a new terminal at the **repository root**, the directory containing `Real World Datasets/`, `optimization problem/`, `plots/` and `reproduce.py`. On macOS or Linux, run `ls` to check. If you are inside `plots/`, run `cd ..` first.

### First run

The prepared datasets are included. Paste this block into the terminal to create a virtual environment, install the [dependencies](../requirements.txt), run optimization and generate the plots in order. The tested Python version is 3.14.2.

```sh
python3 -m venv .venv &&
.venv/bin/python -m pip install -r requirements.txt &&
.venv/bin/python "optimization problem/run_analysis.py" &&
.venv/bin/python plots/make_plots.py
```

### Run both steps again

From the repository root, run this single command. It works in a new terminal without activating the virtual environment.

```sh
.venv/bin/python "optimization problem/run_analysis.py" && .venv/bin/python plots/make_plots.py
```

1. **Optimization** reads the prepared datasets and writes the fit tables to [optimization problem/results/](../optimization%20problem/results/).
2. **Plotting** reads the observations and saved fits, then writes six vector PDFs to [individual/](individual/) and a [ZIP archive](individual-fits.zip). The `&&` operator starts plotting only if optimization succeeds.

### Other ways to run

- For styling changes only, reuse the saved fits with `.venv/bin/python plots/make_plots.py`.
- To rebuild the prepared datasets from the included source snapshots, run optimization and generate all six plots in one pass, use `.venv/bin/python reproduce.py` after setup.

## Inputs

[make_plots.py](make_plots.py) uses the same [data loader](../optimization%20problem/real_data.py) as the optimizer. All paths are resolved relative to the scripts.

| Prepared data under Real World Datasets | Fit | Individual PDFs |
|---|---|---|
| [Paired USGS measurements](../Real%20World%20Datasets/usgs-02336000-chattahoochee-helene/data/helene_48h_paired.csv) | Dense, both river series | [Discharge](individual/helene_discharge.pdf), [stage](individual/helene_river_stage.pdf) |
| [Nicholas outages through landfall](../Real%20World%20Datasets/eaglei-texas-hurricane-nicholas/data/texas_outages_34kt_to_landfall.csv) | Sparse, two highest peak outage counts among 24 counties | [Brazoria](individual/nicholas_to_landfall_brazoria_county.pdf), [Harris](individual/nicholas_to_landfall_harris_county.pdf) |
| [FD001 training engine 1](../Real%20World%20Datasets/nasa-cmapss-fd001/data/fd001_train_engine_001.csv) | Sparse, sensors 14 and 08 | [Corrected core speed](individual/cmapss_sensor_14.pdf), [physical fan speed](individual/cmapss_sensor_08.pdf) |

The plotting script reads the shared breakpoint from [fit_summary.csv](../optimization%20problem/results/fit_summary.csv) and matches each series to [channel_coefficients.csv](../optimization%20problem/results/channel_coefficients.csv) by dataset, method and channel ID. The coefficients are already in the original units. The fitted line is

```text
intercept + slope_before * t + slope_change * max(0, t - breakpoint)
```

Dots show the observations. The dashed line marks the fitted breakpoint and the dotted line marks landfall in the outage plots. The PDFs have matching dimensions and omit titles, panel letters and legends for placement in LaTeX. The earlier composite figure is retained as a static preview.
