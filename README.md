# CS-4371 Group Project

This repository contains our CS 4371 Computer Systems Security project. The project simulates an IoT healthcare environment using MQTT, generates both normal and malicious network traffic, converts captured traffic into datasets, and evaluates six machine learning models for malicious traffic detection using the framework presented in *A Framework for Malicious Traffic Detection in IoT Healthcare Environment*.

## Abstract

This work reproduces and extends Hussain et al. (2021), which used the IoT-Flock traffic generator to build an MQTT and CoAP dataset from a simulated ICU, then evaluated six machine learning classifiers for malicious traffic detection. Instead of IoT-Flock, we built our own ICU bed simulation with Docker and MQTT: heart rate, SpO2 and temperature sensors, a control unit that reacts to the readings, and an infusion pump. We attacked the broker with an MQTT publish flood. We captured normal and attack traffic and converted it to CSV with the same 50 tshark features and the same column format as the authors' published dataset. Each packet was labeled by whether it involved the attacker's IP.

The final dataset has 52,572 normal and 37,084 attack packets (58.6% / 41.4%), close to the paper's split of about 58% normal and 42% attack. We first reproduced the paper's Table 9 on the authors' own datasets. We then applied the same pipeline to our traffic: Logistic Regression feature selection and the six classifiers (Naive Bayes, KNN, Random Forest, AdaBoost, Logistic Regression and Decision Tree), scored by Accuracy, Precision, Recall and F1-score. One known difference remains: our KNN result on the authors' datasets did not match the result reported in their repository.

## Pipeline

1. IoT healthcare environment simulation ran approximately for 2 hours and 7 minutes  
2. MQTT flood attack generation ran approximately for 52 seconds 
3. Both malicious network traffic and regular network traffic were captured into pcap files which were then converted to a dataset
4. Table 9 from the repository was then reproduced using the same datasets from the repository, then using our newly generated dataset

## Clone the Repository

```bash
git clone https://github.com/SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project
```

## Build and Deploy

### Requirements

Install Docker Desktop (Windows/macOS) or Docker Engine with the Compose plugin (Linux). Nothing else is needed; Python and `paho-mqtt` are installed inside the image.

Python package requirements:

```text
paho-mqtt==2.1.0
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

### Deploy the IoT Environment

Build and start all services:

```
docker compose up --build
```

Stop everything with `Ctrl+C`, then:

```
docker compose down
```
capture traffic:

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

### MQTT Flood Attack Generator

Run the attack:

```bash
python3 flood.py \
  --broker <LAB_BROKER_IP> \
  --duration 30 \
  --flooders 5 \
  --broker-owner
```

### Dataset Generation

#### pcap2csv_tshark.py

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

### Python Setup

From the repository root, create a virtual environment:

```bash
python3 -m venv venv
```

Activate the virtual environment:

```bash
source venv/bin/activate
```

Install the required packages:

```bash
pip install pandas numpy scikit-learn
```

### Replication of Table 9

Extract `ICUDatasetProcessed.zip` into the `papers-table9` directory.

The directory should contain:

- `table9-papersDatasets.py`
- `Attack.csv`
- `environmentMonitoring.csv`
- `patientMonitoring.csv`

Enter the directory:

```bash
cd papers-table9
```

With the virtual environment activated, run:

```bash
python3 table9-papersDatasets.py
```

Return to the repository root:

```bash
cd ..
```

### Table 9 Using the Newly Generated Dataset

Extract `datasets.zip` into the `our-table9` directory.

The directory should contain:

- `table9_newDataset.py`
- `attack.csv`
- `normal.csv`

Enter the directory:

```bash
cd our-table9
```

With the virtual environment activated, run:

```bash
python3 table9_newDataset.py
```

Return to the repository root:

```bash
cd ..
```

When finished, deactivate the virtual environment:

```bash
deactivate
```

## Results

### Results Reported in the Original Paper

<img width="1463" height="466" alt="Table 9 from the paper" src="https://github.com/user-attachments/assets/e600df76-4911-463d-9191-a74a24d805eb" />

### Reproduced Results Using the Authors' Dataset

<img width="730" height="305" alt="Table 9 recreation from paper" src="https://github.com/user-attachments/assets/3892faeb-a854-4dc5-9237-f55a73c3effb" />

### Results Using Our Generated Dataset

<img width="891" height="185" alt="table9-ourDatasets" src="https://github.com/user-attachments/assets/b93e7fb3-c0e1-4640-a104-75d30426b8a2" />

## Known Limitations

- Attack traffic labeling is based on the attacker IP address 172.18.0.1.
- The environment is a simulation and does not use physical medical devices.
- The generated malicious traffic consists of MQTT flooding.
- Results depend on the characteristics of the generated traffic.
- Feature selection may return fewer than ten features depending on the dataset.
- Our reproduced KNN result differs from the result reported in the authors' repository.
- Results may differ from the original paper because the datasets and generated traffic are different.

## Research Background

Our primary paper, Hussain et al. (2021), builds on two lines of prior work. Meidan et al. (2018) showed with N-BaIoT that malicious IoT traffic can be detected from network behavior using machine learning, which helped establish network-based IoT intrusion detection. Ghazanfar et al. (2020), from the same lab as Hussain et al., introduced IoT-Flock, an open-source generator of normal and malicious MQTT and CoAP traffic. Hussain et al. used IoT-Flock to create their ICU dataset. Hindy et al. (2020) took a similar approach for MQTT with the MQTT-IoT-IDS2020 dataset, extracting packet- and flow-level features from simulated MQTT traffic.

Later work from the same group, Husnain et al. (2022), moved from detecting attacks to preventing them, adding an MQTT parsing engine to an intrusion detection system to catch protocol-level vulnerabilities. Koirala, Bista and Ferreira (2023) also generated attack data against healthcare IoT devices and trained machine learning models on it, and checked their dataset against the public BoT-IoT dataset.

We did not extend the paper's CoAP traffic or its range of attacks. Our derivative work instead tests whether the framework holds up with traffic from an independently built environment: our own Docker and MQTT ICU simulation in place of IoT-Flock, with an MQTT publish flood as the attack. We followed the authors’ general feature-extraction and evaluation workflow so that our results could be compared with Table 9. However, the feature-selection implementation was adapted for our generated dataset and computing environment.

## Works Cited

Ghazanfar, Syed, Faisal Hussain, Atiq Ur Rehman, Ubaid U. Fayyaz, Farrukh Shahzad, and Ghalib A. Shah. 2020. "IoT-Flock: An Open-source Framework for IoT Traffic Generation." In *2020 International Conference on Emerging Trends in Smart Technologies (ICETST)*. arXiv:2004.00844. https://arxiv.org/abs/2004.00844

Hindy, Hanan, Ethan Bayne, Miroslav Bures, Robert Atkinson, Christos Tachtatzis, and Xavier Bellekens. 2020. "Machine Learning Based IoT Intrusion Detection System: An MQTT Case Study (MQTT-IoT-IDS2020 Dataset)." arXiv:2006.15340. https://arxiv.org/abs/2006.15340

Husnain, Muhammad, Khizar Hayat, Enrico Cambiaso, Ubaid U. Fayyaz, Maurizio Mongelli, Habiba Akram, Syed Ghazanfar Abbas, and Ghalib A. Shah. 2022. "Preventing MQTT Vulnerabilities Using IoT-Enabled Intrusion Detection System." *Sensors* 22 (2): 567. https://doi.org/10.3390/s22020567

Hussain, Faisal, Syed Ghazanfar Abbas, Ghalib A. Shah, Ivan Miguel Pires, Ubaid U. Fayyaz, Farrukh Shahzad, Nuno M. Garcia, and Eftim Zdravevski. 2021. "A Framework for Malicious Traffic Detection in IoT Healthcare Environment." *Sensors* 21 (9): 3025. https://doi.org/10.3390/s21093025

Koirala, Ashish, Rabindra Bista, and Joao C. Ferreira. 2023. "Enhancing IoT Device Security through Network Attack Data Analysis Using Machine Learning Algorithms." *Future Internet* 15 (6): 210. https://doi.org/10.3390/fi15060210

Meidan, Yair, Michael Bohadana, Yael Mathov, Yisroel Mirsky, Dominik Breitenbacher, Asaf Shabtai, and Yuval Elovici. 2018. "N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders." *IEEE Pervasive Computing* 17 (3): 12–22. https://arxiv.org/abs/1805.03409
