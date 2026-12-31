# PhysioNet data files

To populate this folder with the five CSVs, run this command from the dataset folder with Python 3.11 or later.

```sh
python3 scripts/prepare_data.py --download
```

The script downloads PhysioNet version 1.0.1, verifies the published checksum, and generates the source extracts, processed measurements, and speed-drop timestamps. Under the [PhysioNet Data Use Agreement](https://physionet.org/content/treadmill-exercise-cardioresp/view-dua/1.0.1/), the generated CSVs stay local and are excluded from Git.
