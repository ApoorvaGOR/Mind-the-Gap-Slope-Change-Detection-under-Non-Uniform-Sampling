# NASA C-MAPSS FD001 turbofan degradation

NASA's Commercial Modular Aero-Propulsion System Simulation (C-MAPSS) generates simulated turbofan degradation trajectories. The FD001 subset models high-pressure compressor degradation under a single sea-level operating condition. The analysis CSV contains **FD001 training engine 1**, with **21 sensor channels** recorded over **192 operating cycles** through simulated failure. [NASA dataset catalog](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)

## Files

| File | Contents |
|---|---|
| [fd001_train_engine_001.csv](data/fd001_train_engine_001.csv) | One row per operating cycle and one column per sensor, with the cycles ordered from 1 to 192 |
| [sensor_metadata.csv](data/sensor_metadata.csv) | Sensor column names, symbols, measurement descriptions, and units as listed in the source workbook |
| [NASA_FD001_sensor_by_cycle.xlsx](data/NASA_FD001_sensor_by_cycle.xlsx) | FD001 source workbook containing 100 training and 100 test engine trajectories |
| [prepare_data.py](scripts/prepare_data.py) | Reads the source workbook and regenerates both CSVs |
| [Data provenance and published-use notice](CMAPSS-LICENSE-DATA.txt) | NASA source links and attribution guidance |

## Preprocessing

The preprocessing script selects engine 1 from the workbook's **Train sensors** sheet and transposes the 21 sensor rows so each CSV row represents one operating cycle. It validates the cycle headers against `cycle = 192 - RUL`, where remaining useful life (RUL) decreases from 191 to 0. The CSV contains the cycle index and the sensor readings in their original units, including all seven constant channels. All 192 cycles are present at one-cycle intervals.

Cycle 192 marks simulated failure and corresponds to RUL = 0. This is the endpoint of the degradation trajectory. The sensor measurements are available for exploratory slope-change analysis. [NASA dataset catalog](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data)

To rebuild both CSVs from the included workbook, run `python3 scripts/prepare_data.py` from this folder with Python 3.10 or later and `openpyxl` installed. All 4,032 exported sensor values were checked against `train_FD001.txt` from the NASA archive. [NASA source archive](https://data.nasa.gov/docs/legacy/CMAPSSData.zip)

## Data citation

- Saxena, A., and Goebel, K. (2008). *Turbofan Engine Degradation Simulation Data Set*. NASA Ames Prognostics Data Repository, NASA Ames Research Center, Moffett Field, CA. [NASA Open Data Portal dataset and download](https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data) · [NASA Ames archive record](https://c3.ndc.nasa.gov/dashlink/resources/139/)
- Saxena, A., Goebel, K., Simon, D., and Eklund, N. (2008). *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*. International Conference on Prognostics and Health Management (PHM08), Denver, CO. [Paper DOI](https://doi.org/10.1109/PHM.2008.4711414)
