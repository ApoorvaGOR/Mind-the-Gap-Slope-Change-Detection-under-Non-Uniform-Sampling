# Common-breakpoint optimization for the real-data examples

This folder implements the continuous least-squares problem in Section 2 of *Mind the Gap: Slope Change Detection under Non-Uniform Sampling*. For each channel (j), fit an intercept, a pre-change slope and a hinge term `delta_j * max(0, x - z)`. All channels share the breakpoint `z`, which is free to fall between observations. The sparse model allows a nonzero hinge coefficient in at most `k` channels.

## Solver

- **Dense, Section 2.1.** Within each admissible observation interval, the pooled gain is a ratio of quadratic polynomials. The solver evaluates both endpoints and the real interior stationary points and chooses the largest gain. This gives the continuous dense optimum up to floating-point arithmetic.
- **Sparse, Section 2.2.** At each interval midpoint, the sum of the top `k` gains gives a feasible fit. The sum of the top `k` individual interval maxima gives a relaxed gain bound and hence a lower bound on SSE. Intervals are pruned against the best midpoint found and surviving intervals are bisected. The run records bounds after 1, 4 and 8 rounds. The final fit and numerical bound are reported separately.
- **API.** `solver.solve(x, y, k=None)` accepts strictly increasing times and a finite `(channels, time points)` response array. Omit `k` for the dense solver. Supply `k` for sparse domain reduction. The solver uses the supplied response units and returns coefficients on the supplied time axis. The runner handles the response scaling used in these examples.

The sparse search and shared gain routines are adapted from the MIT-licensed [domain-reduction implementation](https://github.com/ApoorvaGOR/Very-High-Dimensional-Slope-Change-Detection-NeurIPS-2026-Workshop/blob/921c90c743b15536d6d91ccf436a1397dfe31b12/domain_reduction.py). See [software license](LICENSE-domain-reduction).

## Inputs and fits

Dense fits run on all inputs. Sparse fits use a default budget of 25% of the `J` input channels, rounded down, so `k = floor(0.25 × J)`. The Helene example uses a dense fit because both river channels show a change in trend. For Helene and C-MAPSS, each nonconstant response is divided by its sample-window population standard deviation. Constant channels are retained with divisor one. Nicholas uses absolute counts of customers without power directly in the loss. Plots and coefficient tables use the response units before standardization.

| Input | Time points | Channels | Sparse k | Dense breakpoint | Sparse breakpoint |
|---|---:|---:|---:|---|---|
| [Chattahoochee River during Helene](../Real%20World%20Datasets/usgs-02336000-chattahoochee-helene/README.md), 48-hour paired window | 137 | 2 | — | Sep 27, 2024 at 18:05:43 UTC | — |
| [Texas outages during Nicholas](../Real%20World%20Datasets/eaglei-texas-hurricane-nicholas/README.md), 53.5 hours through landfall | 215 | 24 | 6 | Sep 14, 2021 at 00:23:50 UTC | Sep 14 at 00:22:31 UTC |
| [NASA C-MAPSS FD001](../Real%20World%20Datasets/nasa-cmapss-fd001/README.md), training engine 1 | 192 | 21 | 5 | Cycle 135.05 | Cycle 132.45 |

The USGS fit uses the original paired timestamps and preserves sampling gaps. For Nicholas, both fits use unscaled customers out in all 24 counties intersecting the 34 kt wind footprint at least once through landfall. A filled zero can represent an unobserved outage count. C-MAPSS uses all 21 sensors at their original operating cycles. The outage and engine inputs are on regular grids after preprocessing. Fitted breakpoints are retrospective estimates. The dotted reference in the outage figures is the independently reported **05:30 UTC September 14** Nicholas landfall. [NHC report](https://www.nhc.noaa.gov/data/tcr/AL142021_Nicholas.pdf#page=3)

## Figures and tables

- [Individual PDFs and plotting script](../plots/README.md). **Static preview** ([vector PDF](../pplots/Real_World_Data_plots/representative_fits.pdf) · [PNG](../pplots/Real_World_Data_plots/representative_fits.png)).
- **Fit summary** ([CSV](results/fit_summary.csv)). Breakpoints, linear baselines, fitted SSE and numerical bounds in objective units. UTC values are displayed to seconds for aligning series and events.
- **Channel coefficients** ([CSV](results/channel_coefficients.csv)). Native-unit intercepts, slopes, slope changes and response divisors for every channel. The intercept corresponds to time zero on that dataset's axis.
- **Sparse checkpoints** ([CSV](results/sparse_checkpoints.csv)). Feasible SSE, numerical lower bounds, absolute gaps and interval counts by refinement depth.

## Draft figure captions

**Representative fits.** Dots show the input data, solid lines show the fitted trends, and dashed vertical lines mark the fitted shared breakpoint `z`. By default, sparse fits allow 25% of channels to change slope, rounded down, and use eight domain-reduction bisection rounds.

**(A) Chattahoochee River during Hurricane Helene.** Discharge and river stage both visibly change trend, so the dense fit allows both channels to change slope (`J = k = 2`). The continuous dense search gives `z = 24.10` hours after September 26 at 18:00 UTC.

**(B) Texas power outages during Hurricane Nicholas.** The sparse fit uses absolute counts of customers without power in all 24 Texas counties intersecting the estimated 34 kt wind footprint by landfall. The 215 quarter-hour observations per county span September 12 at 00:00 UTC through September 14 at 05:30 UTC, 2021. With a budget of six counties, the estimated shared breakpoint (dashed line) occurs at `z = 48.38` hours, approximately 00:23 UTC on September 14. Brazoria and Harris recorded the largest peak counts (21,701 and 16,810 customers, respectively). Both were selected for slope changes. The dotted line marks landfall.

**(C) NASA C-MAPSS FD001 training engine 1.** Two of the 21 sensor channels are shown. Sensor 14 measures corrected core speed (NRc) and sensor 08 measures physical fan speed (Nf). The sparse fit uses `k = 5` and gives `z = 132.45` operating cycles.

## Reproduce

From this folder, with Python 3.10 or later:

```sh
python3 -m pip install -r requirements.txt
python3 run_analysis.py
python3 ../plots/make_plots.py
```

The first command after installation writes the fit tables. The second reads those tables and the prepared data to generate six individual plots. The PDFs use vector graphics and embedded fonts.
