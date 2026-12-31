# NASA C-MAPSS FD001 turbofan degradation

This folder contains the NASA C-MAPSS trajectory used in the linked NeurIPS workshop repository. C-MAPSS is a turbofan engine simulation. The FD001 subset models a single operating condition at sea level and one fault mode, high-pressure compressor degradation. The analysis CSV contains **FD001 training engine 1**, with **21 sensor channels** observed over **192 operating cycles** from the start of the simulated trajectory through failure. [NASA dataset catalog](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data) · [Workshop dataset description](https://github.com/ApoorvaGOR/Very-High-Dimensional-Slope-Change-Detection-NeurIPS-2026-Workshop/blob/921c90c743b15536d6d91ccf436a1397dfe31b12/README.md#datasets-at-a-glance)

## Files

| File | Contents |
|---|---|
| [fd001_train_engine_001.csv](data/fd001_train_engine_001.csv) | One row per operating cycle and one column per sensor, with the cycles ordered from 1 to 192 |
| [sensor_metadata.csv](data/sensor_metadata.csv) | Sensor column names, symbols, measurement descriptions, and units as listed in the source workbook |
| [NASA_FD001_sensor_by_cycle.xlsx](data/NASA_FD001_sensor_by_cycle.xlsx) | Byte-for-byte copy of the full FD001 workbook used by the workshop, including the train and test engines |
| [prepare_data.py](scripts/prepare_data.py) | Reads the source workbook and regenerates both CSVs |
| [Source attribution and published-use notice](CMAPSS-LICENSE-DATA.txt) | Provenance and data-use information copied from the workshop repository |

## Preprocessing

The export takes the 21 sensor rows for engine 1 from the workbook's **Train sensors** sheet and transposes them into cycle-by-sensor format. The workshop derives the cycle as `191 + 1 - RUL`, with remaining useful life (RUL) decreasing from 191 to 0. This matches the workbook's cycle headers exactly. The analysis CSV contains only those cycle headers and sensor readings. All sensor values are in their original units, and all seven constant channels are retained. Consecutive records are one operating cycle apart, with all 192 cycles present. [Workshop loader](https://github.com/ApoorvaGOR/Very-High-Dimensional-Slope-Change-Detection-NeurIPS-2026-Workshop/blob/921c90c743b15536d6d91ccf436a1397dfe31b12/datasets.py)

The final cycle marks simulated failure. The workbook supplies RUL labels for the run-to-failure trajectory. It supplies no reference cycle for a slope change in an individual sensor. [NASA dataset catalog](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)

To rebuild the CSVs, run `python3 scripts/prepare_data.py` from this folder with Python 3.10 or later and `openpyxl` installed. The workbook matches the SHA-256 recorded in the workshop data manifest, `1febe10f441f4a475cc9d3fc479fcf06cca7afa1897c0b4dcc1ef4d8ffdeef4c`. All 4,032 exported sensor values were checked against NASA's `train_FD001.txt`. [Workshop data manifest](https://github.com/ApoorvaGOR/Very-High-Dimensional-Slope-Change-Detection-NeurIPS-2026-Workshop/blob/921c90c743b15536d6d91ccf436a1397dfe31b12/data/sources.json) · [Pinned source workbook](https://github.com/ApoorvaGOR/C-MAPSS-Turbofan-Data/blob/8707e6363862141eb7e537b2a8036013e6b43df3/data/NASA_FD001_sensor_by_cycle.xlsx)

## Data citation

- Saxena, A., and Goebel, K. (2008). *Turbofan Engine Degradation Simulation Data Set*. NASA Ames Prognostics Data Repository, NASA Ames Research Center, Moffett Field, CA. [NASA dataset record](https://c3.ndc.nasa.gov/dashlink/resources/139/)
- Saxena, A., Goebel, K., Simon, D., and Eklund, N. (2008). *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*. International Conference on Prognostics and Health Management (PHM08), Denver, CO. [Paper DOI](https://doi.org/10.1109/PHM.2008.4711414)
