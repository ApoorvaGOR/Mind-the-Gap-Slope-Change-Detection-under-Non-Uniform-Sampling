# PhysioNet treadmill speed-drop data

This folder contains two breath-by-breath treadmill tests from the University of Malaga dataset on PhysioNet. Each processed CSV retains the recorded timestamps and includes a time axis centered on the first sample at the terminal treadmill speed. [PhysioNet dataset, version 1.0.1](https://doi.org/10.13026/7ezk-j442)

| Test | Last sample before the drop | First sample at terminal speed | Source rows | Unique timestamps |
|---|---|---|---:|---:|
| **824_1** | 1,249 s at 15.9 km/h | **1,251 s at 0 km/h** | 833 | 831 |
| 2_1 (signal review) | 846 s at 16.3 km/h | 848 s at 5 km/h | 602 | 602 |

Use **824_1** for the stop-to-zero experiment. The recorded speed stays at zero from the 1,251 s sample through the last sample at 1,374 s. The speed observations bracket the transition in **(1,249 s, 1,251 s]**. For analysis aligned to the recorded event, `seconds_from_speed_drop = 0` at 1,251 s. The reference marks a change in treadmill speed. The timing of any physiological response is a separate empirical question.

## Files and preprocessing

| File | Contents |
|---|---|
| [treadmill_824_1.csv](data/treadmill_824_1.csv) and [treadmill_2_1.csv](data/treadmill_2_1.csv) | One row per observed timestamp, with test time, event-relative time, treadmill speed, heart rate, oxygen uptake, carbon dioxide production, respiration rate, ventilation, and the number of source rows at that timestamp |
| [speed_drop_events.csv](data/speed_drop_events.csv) | Timestamps and speeds of the observations bracketing each drop |
| [source_824_1.csv](data/source_824_1.csv) and [source_2_1.csv](data/source_2_1.csv) | Original PhysioNet rows for the two tests |
| [prepare_data.py](scripts/prepare_data.py) | Standard-library preprocessing script |

The script averages available physiological measurements that share a timestamp. Test 824_1 has two such timestamps, 1,187 s and 1,214 s, with matching treadmill speeds within each pair. Test 2_1 has unique timestamps. The processed files retain unequal spacing between samples and leave missing heart-rate values blank. Recorded numeric values, including the recorded zero heart rate at 0 s in test 824_1, are kept as supplied for timestamps with one source row.

## Rebuild and cite

From a fresh checkout, run the following command from this folder with Python 3.11 or later. It populates the [data folder](data/README.md) with both source extracts, both processed CSVs, and the speed-drop events CSV.

```sh
python3 scripts/prepare_data.py --download
```

Run `python3 scripts/prepare_data.py` to regenerate the processed CSVs from existing source extracts. If you already have the full PhysioNet [test_measure.csv](https://physionet.org/files/treadmill-exercise-cardioresp/1.0.1/test_measure.csv), pass its path to rebuild the extracts too.

```sh
python3 scripts/prepare_data.py --source /path/to/test_measure.csv
```

The downloaded file was verified against [PhysioNet's published SHA-256 checksum](https://physionet.org/content/treadmill-exercise-cardioresp/1.0.1/SHA256SUMS.txt). The generated CSVs are kept local and excluded from Git under the dataset's data-use terms. [PhysioNet Data Use Agreement](https://physionet.org/content/treadmill-exercise-cardioresp/view-dua/1.0.1/)

Mongin, D., García Romero, J., & Alvero Cruz, J. R. (2021). *Treadmill Maximal Exercise Tests from the Exercise Physiology and Human Performance Lab of the University of Malaga* (version 1.0.1). PhysioNet. RRID:SCR_007345. [Dataset DOI](https://doi.org/10.13026/7ezk-j442)
