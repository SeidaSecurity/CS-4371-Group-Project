# CS-4371 Group Project

This repository contains our CS 4371 Computer Systems Security project. The project simulates an IoT healthcare environment using MQTT, generates both normal and malicious network traffic, converts captured traffic into datasets, and evaluates machine learning models for malicious traffic detection using the framework presented in *A Framework for Malicious Traffic Detection in IoT Healthcare Environment*.

## Brief Abstract

This work reproduces and extends Hussain et al. (2021), which used the IoT-Flock traffic generator to build an MQTT and CoAP dataset from a simulated ICU, then evaluated six machine learning classifiers for malicious traffic detection. Instead of IoT-Flock, we built our own ICU bed simulation with Docker and MQTT: heart rate, SpO2 and temperature sensors, a control unit that reacts to the readings, and an infusion pump. We attacked the broker with an MQTT publish flood. We captured normal and attack traffic and converted it to CSV with the same 50 tshark features and the same column format as the authors' published dataset. Each packet was labeled by whether it involved the attacker's IP.

The final dataset has 52,572 normal and 37,084 attack packets (58.6% / 41.4%), close to the paper's split of about 58% normal and 42% attack. We first reproduced the paper's Table 9 on the authors' own datasets. We then applied the same pipeline to our traffic: Logistic Regression feature selection and the six classifiers (Naive Bayes, KNN, Random Forest, AdaBoost, Logistic Regression and Decision Tree), scored by Accuracy, Precision, Recall and F1-score. One known difference remains: our KNN result on the authors' datasets did not match the result reported in their repository.

## Project Overview

The project consists of four major components:

1. IoT healthcare environment simulation
2. MQTT flood attack generation
3. Network traffic capture and dataset creation
4. Machine learning evaluation and reproduction of Table 9 from the paper

The simulated environment uses MQTT-connected healthcare devices that publish and consume patient monitoring data through an MQTT broker. 
Normal and attack traffic are captured and converted into datasets that can be analyzed using machine learning techniques.

## Clone the Repository

```bash
git clone https://github.com/SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project
```

## Build and Deploy

### Requirements

Python package requirements:

```text
paho-mqtt==2.1.0
```

Install the Python dependencies:

```bash
pip install -r requirements.txt
```

Additional scripts require:

```bash
pip install pandas numpy scikit-learn
```

### Deploy the IoT Environment

Build and start all services:

- Check Environment README for more details

## Project Components

### MQTT Broker

The project uses Eclipse Mosquitto running on port 1883 as the MQTT broker.

Configuration:

```text
mosquitto.conf
```

### Simulated IoT Healthcare Devices

Publishes simulated patient vitals to the MQTT broker.

- Check Environment README for more details

### MQTT Flood Attack Generator

The attack script simulates a DDoS-style MQTT publishing flood against the project broker to generate malicious traffic for the dataset.

- Check Attack README for more details

### Traffic Capture and Dataset Generation

#### pcap_to_csv.py

Processes PCAP files using Scapy and extracts:

- Check Dataset README for more details

#### pcap2csv_tshark.py

Processes PCAP files using Tshark and produces datasets compatible with the format used by the paper.

- Check Dataset README for more details

#### check_csv.py

Validates generated datasets and verifies:

- Check Dataset README for more details

### Machine Learning Evaluation

The repository includes two evaluation programs.

#### Replication of Table 9

Recreates Table 9 using the authors' datasets.

- Check papers-table9 README for more details

#### Evaluation Using Our Dataset

Applies the framework from the paper to traffic generated in our simulated IoT healthcare environment.

- Check our-table9 README for more details

## Working Functionality

The final version of the project successfully:

- Deploys an MQTT-based IoT healthcare environment using Docker
- Publishes simulated patient monitoring data
- Implements controller-based decision making
- Simulates infusion pump management
- Captures MQTT network traffic
- Generates malicious MQTT flood traffic
- Converts PCAP files into machine-learning datasets
- Labels traffic for analysis
- Reproduces the machine learning framework described in the research paper
- Evaluates six machine learning classifiers
- Produces Accuracy, Precision, Recall, and F1-score metrics
- Recreates and compares Table 9 results

## Known Limitations

- Attack traffic labeling is based on the attacker IP address 172.18.0.1.
- The environment is a simulation and does not use physical medical devices.
- The generated malicious traffic consists of MQTT flooding.
- Results depend on the characteristics of the generated traffic.
- Feature selection may return fewer than ten features depending on the dataset.
- Our reproduced KNN result differs from the result reported in the authors' repository.
- Results may differ from the original paper because the datasets and generated traffic are different.

## Prior and Derivative Work

Our primary paper, Hussain et al. (2021), builds on two lines of prior work. Meidan et al. (2018) showed with N-BaIoT that malicious IoT traffic can be detected from network behavior using machine learning, which helped establish network-based IoT intrusion detection. Ghazanfar et al. (2020), from the same lab as Hussain et al., introduced IoT-Flock, an open-source generator of normal and malicious MQTT and CoAP traffic. Hussain et al. used IoT-Flock to create their ICU dataset. Hindy et al. (2020) took a similar approach for MQTT with the MQTT-IoT-IDS2020 dataset, extracting packet- and flow-level features from simulated MQTT traffic.

Later work from the same group, Husnain et al. (2022), moved from detecting attacks to preventing them, adding an MQTT parsing engine to an intrusion detection system to catch protocol-level vulnerabilities. Koirala, Bista and Ferreira (2023) also generated attack data against healthcare IoT devices and trained machine learning models on it, and checked their dataset against the public BoT-IoT dataset.

We did not extend the paper's CoAP traffic or its range of attacks. Our derivative work instead tests whether the framework holds up with traffic from an independently built environment: our own Docker and MQTT ICU simulation in place of IoT-Flock, with an MQTT publish flood as the attack. We kept the authors' feature extraction (`pcap2Csv.py`) and evaluation pipeline unchanged so that our results can be compared directly with Table 9.

## Works Cited

Ghazanfar, Syed, Faisal Hussain, Atiq Ur Rehman, Ubaid U. Fayyaz, Farrukh Shahzad, and Ghalib A. Shah. 2020. "IoT-Flock: An Open-source Framework for IoT Traffic Generation." In *2020 International Conference on Emerging Trends in Smart Technologies (ICETST)*. arXiv:2004.00844. https://arxiv.org/abs/2004.00844

Hindy, Hanan, Ethan Bayne, Miroslav Bures, Robert Atkinson, Christos Tachtatzis, and Xavier Bellekens. 2020. "Machine Learning Based IoT Intrusion Detection System: An MQTT Case Study (MQTT-IoT-IDS2020 Dataset)." arXiv:2006.15340. https://arxiv.org/abs/2006.15340

Husnain, Muhammad, Khizar Hayat, Enrico Cambiaso, Ubaid U. Fayyaz, Maurizio Mongelli, Habiba Akram, Syed Ghazanfar Abbas, and Ghalib A. Shah. 2022. "Preventing MQTT Vulnerabilities Using IoT-Enabled Intrusion Detection System." *Sensors* 22 (2): 567. https://doi.org/10.3390/s22020567

Hussain, Faisal, Syed Ghazanfar Abbas, Ghalib A. Shah, Ivan Miguel Pires, Ubaid U. Fayyaz, Farrukh Shahzad, Nuno M. Garcia, and Eftim Zdravevski. 2021. "A Framework for Malicious Traffic Detection in IoT Healthcare Environment." *Sensors* 21 (9): 3025. https://doi.org/10.3390/s21093025

Koirala, Ashish, Rabindra Bista, and Joao C. Ferreira. 2023. "Enhancing IoT Device Security through Network Attack Data Analysis Using Machine Learning Algorithms." *Future Internet* 15 (6): 210. https://doi.org/10.3390/fi15060210

Meidan, Yair, Michael Bohadana, Yael Mathov, Yisroel Mirsky, Dominik Breitenbacher, Asaf Shabtai, and Yuval Elovici. 2018. "N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders." *IEEE Pervasive Computing* 17 (3): 12–22. https://arxiv.org/abs/1805.03409
