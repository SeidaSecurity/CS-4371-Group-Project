# Dataset Generation: PCAP to Labeled CSV

This program converts the packet captures from our simulated ICU environment into labeled CSV datasets. It follows the paper "A Framework for Malicious Traffic Detection in IoT Healthcare Environment": it extracts the same 50 tshark features as the paper's `pcap2Csv.py`, then adds `class` and `label` columns so the output matches the paper's `ICUDatasetProcessed` CSVs.

The output (`normal.csv` and `attack.csv`) is the input for the Table 9 evaluation in `our-table9/`.

## Setup

Clone the repository and enter the project directory:

```
git clone git@github.com:SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project
```

Install:

- Python 3 (no extra Python packages needed; the script uses only `csv` and `subprocess`)
- Wireshark, which includes `tshark`
  - Windows: `winget install WiresharkFoundation.Wireshark`
  - Ubuntu: `sudo apt-get install tshark`

The script expects tshark at `C:\Program Files\Wireshark\tshark.exe`. On Linux or macOS, change the `TSHARK` line at the top of `pcap2csv_tshark.py` to:

```python
TSHARK = "tshark"
```

## Input PCAPs

Place these captures in the repository root:

| File | Contents |
|---|---|
| `normal.pcap` | 61 s of normal device traffic |
| `normalCature.pcap` | about 2 hours of normal device traffic |
| `Attack.pcap` | 55 s of MQTT publish flood, plus the normal device traffic during the attack |

The PCAPs are not committed to git (`Attack.pcap` is over GitHub's 100 MB limit), so get them from the team's shared Drive.

## Run

From the repository root, run:

```
python Dataset/pcap2csv_tshark.py
```

Expected output:

```
finished normal.pcap
finished normalCature.pcap
finished Attack.pcap
rows written (0=normal, 1=attack): {0: 52572, 1: 37084}
  Dataset/normal.csv: 52572 rows
  Dataset/attack.csv: 37084 rows
```

## The Program

The program:

1. Runs tshark on each PCAP with the paper's 50 fields and the same settings as `pcap2Csv.py` (`-E header=y -E separator=, -E quote=d -E occurrence=f`). The raw output for each PCAP is saved as `Dataset/<pcap>_raw.csv`.
2. Renames `tcp.connection.synack` to `tcp.connection.sack`, the paper's name for the field (newer Wireshark versions renamed it).
3. Labels each packet. Any packet sent to or from the attacker IP `172.18.0.1` is attack (`label = 1`, `class = Attack`). Everything else is normal (`label = 0`, `class = patientMonitoring`).
4. Writes the columns in the same order as the paper's dataset, with every value quoted.
5. Splits rows by label into `normal.csv` and `attack.csv`.

Labeling is done per packet, not per file, because `Attack.pcap` also contains 361 normal device packets. Those rows go to `normal.csv`.

## Output

| File | Rows | Size | Label |
|---|---|---|---|
| `Dataset/normal.csv` | 52,572 | 24 MB | 0 / patientMonitoring |
| `Dataset/attack.csv` | 37,084 | 364 MB | 1 / Attack |

Both files have the same 52 columns in the same order as the paper's `ICUDatasetProcessed/*.csv` files: the 50 tshark features, then `class` and `label`. The dataset is 58.6% normal and 41.4% attack, close to the paper's split of about 58% normal and 42% attack.

The CSVs are not committed to git because of their size, so share them through the team Drive.

## Verification

- Row counts match the raw packet counts in each PCAP. No packets were dropped.
- Both CSVs load in pandas with 0 missing labels and no misaligned rows.
- 0 label mismatches: every row involving `172.18.0.1` is labeled 1, and every other row is 0.
- MQTT topics agree with the labels. All `icu/bed1/flood` rows are attack, and all device topics (`heartrate`, `spo2`, `temperature`, `pump/*`) are normal.
- The column headers match the paper's dataset files exactly.

## Known Limitations

- Attack labels come from the attacker IP `172.18.0.1`. An attack sent from a device's own IP would need a different rule, such as client ID or a time window.
- `occurrence=f` keeps only the first MQTT message in each packet. Flood packets often carry many messages, as in the paper.
- About 8,800 attack rows show `mqtt.msgtype` 6 or 7 (PUBREL/PUBCOMP), even though every flood PUBLISH used QoS 0. This is most likely caused by packets the capture dropped during the flood. The labels are not affected.
- `ip.src`, `ip.dst`, `mqtt.topic`, `mqtt.clientid`, `tcp.payload` and `mqtt.msg` give away the label and should be dropped before feature selection.
- Some `tcp.payload` cells are longer than 130,000 characters, which is over Excel's 32,767-character cell limit. Open the CSVs with pandas (`pd.read_csv`), not Excel or Google Sheets, which split the cells and shift columns.

## Other Files

- `pcap_to_csv.py` and `check_csv.py` are an earlier Scapy-based version of this work, kept for reference. Scapy decodes each packet separately and does not reassemble TCP streams, so it misread MQTT fields in the flood traffic. The tshark version replaces it.

## Reference

Hussain, F., Abbas, S. G., Shah, G. A., Pires, I. M., Fayyaz, U. U., Shahzad, F., Garcia, N. M., and Zdravevski, E. "A Framework for Malicious Traffic Detection in IoT Healthcare Environment." Sensors, vol. 21, no. 9, article 3025, 2021.

Paper repository (`pcap2Csv.py` and `ICUDatasetProcessed`): https://github.com/ThingzDefense/Malicious-Traffic-Detection-in-IoT-Healthcare-Environment
