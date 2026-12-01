# Edge-AI-Based Early Landslide Prediction and Alerting System

This repository contains the currently available software prototype: a Jupyter
notebook for dataset generation and tabular Q-learning, plus a Blynk-connected
sensor integration script. Physical sensors and other IoT hardware are not
software deliverables and are not included.

## Project files

- [`Untitled2.ipynb`](./Untitled2.ipynb) downloads a strong-motion waveform
  from IRIS, creates a proxy accelerometer dataset, adds **synthetic** rainfall
  and soil-moisture values, generates heuristic risk labels, trains a tabular
  Q-learning model, and prints evaluation metrics.
- [`blink.py`](./blink.py) reads rainfall and soil sensor values through an
  ADS1115 and motion through an MPU6050, then sends risk and status values to
  Blynk.
- [Project report](./docs/Project_Report.pdf), [original presentation](./docs/Project_Presentation.pptx),
  and [final presentation](./docs/Final_Presentation.pptx).
- [Sensor list](./docs/Sensor_List.xlsx) and
  [reference bibliography](./docs/References.xlsx).

The referenced research papers are not redistributed in this repository.

The notebook is also available in [Google Colab](https://colab.research.google.com/drive/1U08VQaKfJAR9sudwsgRRbY0KZ5ABmdvf).

## Important: prototype and runtime limitations

- The notebook's rainfall and soil-moisture values and its risk labels are
  generated synthetically/heuristically. Its reported metrics compare against
  those generated labels; they are not validation against observed landslides.
- The notebook trains a tabular Q-learning model and saves
  `q_table_landslide.pkl`. The live script instead imports `DQNAgent` from
  `landslide_detection` and loads `dqn_weights.npz`. Those files and that model
  implementation are not included, and the notebook does not produce the
  weights expected by `blink.py`. Consequently, the live script is not runnable
  from this repository alone.
- The notebook downloads data from IRIS and creates its CSV intermediates when
  run in order. It requires network access and the packages listed in its
  install cells.
- Running the notebook creates `mpu6050_proxy_dataset.csv`,
  `rl_landslide_dataset.csv`, and `q_table_landslide.pkl`; these generated
  files are not included in this repository. Its final Drive-mount cell is
  Colab-specific.
- The notebook contains saved output from a previous Colab run. Rerun its cells
  to regenerate outputs after changing the source.
- This is an academic prototype, not a validated or safety-critical landslide
  warning system. Do not use its outputs for evacuation or other real-world
  safety decisions.

## Blynk and hardware configuration

The integration script requires compatible I2C hardware, an ADS1115 connected
to the rain and soil sensors, an MPU6050, the relevant Adafruit CircuitPython
libraries, `BlynkLib`, and the missing model module and weights described above.
Hardware wiring and sensor calibration are not provided here.

Set the Blynk device token in an environment variable; do not put the token in
source code or commit it:

```powershell
$env:BLYNK_AUTH = "your-device-token"
python blink.py
```

Configure Blynk datastreams to match the script: V0 for risk, V1 for status, V2
for rainfall percentage, and V3 for soil-moisture percentage. The event ID
expected by the script is `landslide_alert_`; it must match the event configured
in Blynk.
