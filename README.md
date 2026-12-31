# Mind-the-Gap-Slope-Change-Detection-under-Non-Uniform-Sampling
## Reproduce the real-data experiments

Keep [Real World Datasets](Real%20World%20Datasets/README.md) and [optimization problem](optimization%20problem/README.md) together at the repository root. The first contains the source snapshots and preprocessing scripts. The second contains the solver, results and figures.

From the repository root, use Python 3.14.2 for the tested environment. On macOS or Linux, run

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python reproduce.py
```

After dependencies are installed, the rebuild runs offline. It regenerates the Nicholas 34 kt county selection, the outage panels, the Helene river data and the NASA FD001 engine data. It overwrites the prepared CSVs, fit tables and representative PDF and PNG figures. To run only the fits with the saved data, use `.venv/bin/python "optimization problem/run_analysis.py"`.

The rebuild starts from the included Texas EAGLE-I extract and county metadata, NHC track, Census boundaries, USGS snapshot and NASA engine workbook. Refreshing those snapshots from upstream archives is separate. See each dataset README for sources and scope.
