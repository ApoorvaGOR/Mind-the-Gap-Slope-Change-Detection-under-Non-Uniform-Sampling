# Real World Datasets

This directory contains the real-world datasets used
in our computational experiments.

- [Chattahoochee River during Hurricane Helene](usgs-02336000-chattahoochee-helene/README.md)
- [Texas power outages during Hurricane Nicholas](eaglei-texas-hurricane-nicholas/README.md)
- [NASA C-MAPSS FD001 turbofan degradation](nasa-cmapss-fd001/README.md)

## Representative fits

[![Observed and fitted series for river discharge and stage, Texas power outages, and two turbofan sensors](../pplots/Real_World_Data_plots/representative_fits.png)](../pplots/Real_World_Data_plots/representative_fits.pdf)

[Individual vector PDFs and plotting instructions](../plots/README.md) · [Fitting methods and results](../optimization%20problem/README.md)

- **A. Chattahoochee River.** Discharge and river stage share a fitted breakpoint during Hurricane Helene.
- **B. Hurricane Nicholas.** The fit uses absolute outage counts across 24 Texas counties in the 34-knot wind footprint over the 53.5 hours ending at landfall. Brazoria and Harris had the two largest peak counts.
- **C. NASA C-MAPSS.** Sensors 14 and 08 show corrected core speed and physical fan speed for training engine 1 in FD001.

Dashed lines mark fitted breakpoints. The dotted line in B marks landfall.
