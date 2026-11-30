# CS-4371 Group Project

This repository contains our CS 4371 Computer Systems Security project. The project simulates an IoT healthcare environment using MQTT, generates both normal and malicious network traffic, converts captured traffic into datasets, and evaluates machine learning models for malicious traffic detection using the framework presented in *A Framework for Malicious Traffic Detection in IoT Healthcare Environment*.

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

Publishes simulated patient heart rate readings to the MQTT broker.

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

## Research Lineage

### Foundational Research

Meidan, Y., Bohadana, M., Mathov, Y., Mirsky, Y., Breitenbacher, D., Shabtai, A., and Elovici, Y.

*N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders.*

This work demonstrated the effectiveness of machine learning techniques, by extracting behavior snapshots and using deep autoencoders, for detecting malicious IoT traffic 
and helped establish a foundation for later IoT intrusion detection research.

### Primary Research Paper

Hussain, F., Abbas, S. G., Shah, G. A., Pires, I. M., Fayyaz, U. U., Shahzad, F., Garcia, N. M., and Zdravevski, E.

*A Framework for Malicious Traffic Detection in IoT Healthcare Environment.*

Sensors, Volume 21, Issue 9, Article 3025, 2021.

This paper introduced the IoT healthcare traffic generation and evaluation framework that was reproduced and extended in this project.

### Contemporary Research

Koirala, A., Pires, I. M., Garcia, N. M., et al.

*Machine Learning-Based Intrusion Detection Systems for IoT Healthcare Environments: A Survey and Future Directions.*

This work represents more recent research in IoT healthcare intrusion detection and expands upon the continued development and implementation of machine-learning-based approaches 
and automation for protecting IoT systems.

## References

1. Meidan, Y., Bohadana, M., Mathov, Y., Mirsky, Y., Breitenbacher, D., Shabtai, A., and Elovici, Y. *N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders.*

2. Hussain, F., Abbas, S. G., Shah, G. A., Pires, I. M., Fayyaz, U. U., Shahzad, F., Garcia, N. M., and Zdravevski, E. *A Framework for Malicious Traffic Detection in IoT Healthcare Environment.* Sensors, 2021.

3. Koirala, A., Pires, I. M., Garcia, N. M., et al. *Machine Learning-Based Intrusion Detection Systems for IoT Healthcare Environments: A Survey and Future Directions.*
