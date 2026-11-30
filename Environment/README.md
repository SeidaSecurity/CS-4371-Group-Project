# Environment: Simulated ICU MQTT Network

This folder holds the simulated IoT healthcare network that produces our traffic captures. It follows the setup in "A Framework for Malicious Traffic Detection in IoT Healthcare Environment": patient-monitoring sensors and an infusion pump talk to a control unit through an MQTT broker, all on one ICU bed (`bed1`).

Docker Compose runs each device in its own container on a private bridge network. A capture container records all MQTT traffic to a PCAP, which `Dataset/` then converts into labeled CSVs.

## Components

| Service | Script | Role |
|---|---|---|
| `broker` | Eclipse Mosquitto 2.1.2 | MQTT broker on port 1883. Anonymous access, no TLS (intentionally insecure for the lab). |
| `heartrate` | `device/sensor.py` | Publishes heart rate (bpm) every ~1 s |
| `temperature` | `device/sensor.py` | Publishes body temperature (°C) every ~5 s |
| `oxygen` | `device/sensor.py` | Publishes SpO2 (%) every ~2 s |
| `control` | `device/controller.py` | Control unit. Reads sensor data and sends commands to the pump and alarm. |
| `pump` | `device/pump.py` | Simulated infusion pump. Applies rate commands and reports its status. |
| `capture` | `captures/Dockerfile` | Runs `tcpdump` in the broker's network namespace and writes a PCAP to `captures/` |

All three sensors and the controller and pump share one image built from `device/` (Python 3.12 + `paho-mqtt` 2.1.0). Each service picks its script with the `command` line in `docker-compose.yml` and gets its settings from environment variables.

## How It Works

```
 heartrate ──┐                          ┌──> control ──> pump/set ──> pump
 oxygen    ──┼──> broker (Mosquitto) ───┤                └─> alarm
 temperature ┘         ^                └──> pump <── pump/status ──┘
                       │
                    capture (tcpdump on port 1883)
```

### Sensors

`sensor.py` is one script reused for every sensor. Each reading follows a random walk that drifts back toward a baseline:

```
value += PULL * (BASELINE - value) + gauss(0, STEP)
value = clamp(value, LOW, HIGH)
```

The publish interval is randomized to 70%–130% of `INTERVAL` so the traffic is not perfectly periodic. Sensors publish with QoS 0.

| Variable | heartrate | temperature | oxygen | Meaning |
|---|---|---|---|---|
| `DEVICE_ID` | `heartrate1` | `temp1` | `spo2_1` | MQTT client ID |
| `TOPIC` | `icu/bed1/heartrate` | `icu/bed1/temperature` | `icu/bed1/spo2` | Topic to publish to |
| `INTERVAL` | 1 | 5 | 2 | Seconds between readings |
| `LOW` / `HIGH` | 60 / 130 | 36.1 / 37.8 | 91 / 100 | Clamp range |
| `BASELINE` | 105 | 36.8 | 95 | Value the walk drifts toward |
| `STEP` | 1.5 | 0.03 | 0.4 | Noise per reading (std. dev.) |
| `PULL` | 0.03 | 0.05 | 0.05 | Strength of drift back to baseline |

### Control Unit

`controller.py` subscribes to `icu/bed1/heartrate`, `icu/bed1/spo2` and `icu/bed1/pump/status`. It only publishes when a state changes:

- **Heart rate above `HR_HIGH` (120):** sets the pump to 5.0 mL/h. Back at or below 120, it sets the pump to 2.0 mL/h. Commands go to `icu/bed1/pump/set` with QoS 1.
- **SpO2 below `SPO2_LOW` (92):** turns the alarm on. Back at or above 92, it turns the alarm off. Alarm messages go to `icu/bed1/alarm` with QoS 1.
- **Pump status:** logged only.

The temperature sensor has no subscriber. It adds background traffic, like an unmonitored device in a real ward.

### Infusion Pump

`pump.py` subscribes to `icu/bed1/pump/set`. When a command arrives it updates its rate and publishes its status. It also publishes its status every `STATUS_EVERY` seconds (10). Status goes to `icu/bed1/pump/status` with QoS 1. The pump starts at 2.0 mL/h.

The rate values are made up and are not medically meaningful.

## MQTT Topics

| Topic | Publisher | Subscriber | QoS | Payload |
|---|---|---|---|---|
| `icu/bed1/heartrate` | heartrate | control | 0 | `{"device": "heartrate1", "value": 104.2, "ts": ...}` |
| `icu/bed1/temperature` | temperature | (none) | 0 | `{"device": "temp1", "value": 36.8, "ts": ...}` |
| `icu/bed1/spo2` | oxygen | control | 0 | `{"device": "spo2_1", "value": 95.3, "ts": ...}` |
| `icu/bed1/pump/set` | control | pump | 1 | `{"rate_ml_h": 5.0, "ts": ...}` |
| `icu/bed1/pump/status` | pump | control | 1 | `{"device": "bed1_pump", "rate mL/h": 2.0, "ts": ...}` |
| `icu/bed1/alarm` | control | (none) | 1 | `{"active": true, "reason": "low SpO2", "ts": ...}` |

`ts` is a Unix timestamp from `time.time()`.

## Setup

Install Docker Desktop (Windows/macOS) or Docker Engine with the Compose plugin (Linux). Nothing else is needed; Python and `paho-mqtt` are installed inside the image.

Clone the repository and enter this folder:

```
git clone git@github.com:SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project/Environment
```

## Run

Build and start everything:

```
docker compose up --build
```

Each device prints what it sends and receives, for example:

```
heartrate1 -> icu/bed1/heartrate: 121.4
bed1_control: HR 121.4 -> pump rate 5.0 mL/h
bed1_pump: rate set to 5.0 mL/h
spo2_1 -> icu/bed1/spo2: 91.8
bed1_control: SpO2 91.8 -> alarm ON
```

Devices retry every 2 s until the broker is up, so "broker not ready, retrying..." at startup is normal.

Stop everything with `Ctrl+C`, then:

```
docker compose down
```

To watch a single device's output:

```
docker compose logs -f control
```

To watch all broker traffic from the host (needs `mosquitto_sub` installed locally):

```
mosquitto_sub -h localhost -p 1883 -t 'icu/#' -v
```

## Capturing Traffic

The `capture` service starts with the rest of the stack. It shares the broker's network namespace, so it sees every packet to and from port 1883, and writes it to `captures/<OUTFILE>`. The default file name is `capture.pcap`.

Set `OUTFILE` to name the capture. Capture normal and attack traffic in separate files so labeling is simple.

Linux/macOS:

```
OUTFILE=normal.pcap docker compose up --build
```

Windows PowerShell:

```
$env:OUTFILE="normal.pcap"; docker compose up --build
```

The PCAP is finished when the stack stops. Existing files with the same name are overwritten.

To capture an attack, start the stack with a new `OUTFILE` (for example `attack.pcap`), then run the flood from `Attack/` against `localhost:1883` (or the host's IP). Traffic from the host reaches the broker through the bridge gateway, `172.18.0.1`, which is the address `Dataset/` uses to label attack packets. If Docker gives the network a different subnet, check it with `docker network inspect environment_iotnet` and update the label rule in `Dataset/pcap2csv_tshark.py`.

On a Linux host you can also capture from outside the containers, since the bridge is named `br-iot`:

```
sudo tcpdump -i br-iot -w attack.pcap port 1883
```

## Resource Limits

The broker and the heart-rate sensor are limited to 64 MB of memory each. The broker gets 0.1 CPU and the heart-rate sensor 0.25 CPU. The tight broker limit mimics a low-power IoT gateway and makes the effect of a publish flood easy to see. Remove `mem_limit` and `cpus` in `docker-compose.yml` to run without limits.

## Files

| File | Purpose |
|---|---|
| `docker-compose.yml` | Defines all services, their settings and the `iotnet` network |
| `mosquitto.conf` | Broker config: listen on 1883, allow anonymous clients |
| `device/Dockerfile` | Shared image for all devices |
| `device/requirements.txt` | `paho-mqtt==2.1.0` |
| `device/sensor.py` | Generic sensor |
| `device/controller.py` | Bed control unit |
| `device/pump.py` | Infusion pump |
| `captures/Dockerfile` | `tcpdump` capture image |
| `captures/*.pcap` | Saved captures |

## Known Limitations

- The broker has no authentication or encryption. This is on purpose so the attack works and the traffic can be read in a capture. Do not expose port 1883 outside the lab.
- `controller.py` uses nested double quotes inside f-strings, which only works on Python 3.12 or newer. It runs fine in the container (Python 3.12) but fails with a `SyntaxError` on older local Pythons, such as the 3.11 `.venv`.
- The default for `SPO2_LOW` in `controller.py` is `29`. Compose always sets it to `92`, but running the script without Compose would almost never trigger the alarm.
- The pump reads `rate_ml_h` from commands but reports `rate mL/h` in its status. Both work, but the keys are inconsistent.
- Only one bed is simulated. Add more beds by copying the services with a different `BED`, `DEVICE_ID` and `TOPIC`.

## Reference

Hussain, F., Abbas, S. G., Shah, G. A., Pires, I. M., Fayyaz, U. U., Shahzad, F., Garcia, N. M., and Zdravevski, E. "A Framework for Malicious Traffic Detection in IoT Healthcare Environment." Sensors, vol. 21, no. 9, article 3025, 2021.
