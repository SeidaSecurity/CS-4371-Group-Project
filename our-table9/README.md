# Table 9 Evaluation Using Our Dataset

This program applies the framework presented in the paper "A Framework for Malicious Traffic Detection in IoT Healthcare Environment" to recreate Table 9 with our newly generated IoT traffic.

## Setup

Clone the repository and enter the project directory:

```bash
git clone git@github.com:SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project
```

Create and activate a virtual environment:

```bash
pip install python3
python3 -m venv venv
source venv/bin/activate
```

Install the required packages:

```bash
pip install pandas numpy scikit-learn
```

## Datasets

Place the following files in the same directory as the Python program:

normal.csv
attack.csv

The CSV files must contain the network, TCP, and MQTT fields extracted from the PCAP captures. The raw datasets contain fields such as ip.src, ip.dst, TCP timing and flag fields, and MQTT fields.

## Run

With the virtual environment activated, run:

```bash
python3 table9_newDataset.py
```

## The Program

The program: Labels packets involving 172.18.0.1 as attack traffic. Removes identifier, port, topic, client, message, and payload fields. Replaces missing values with 0. Encodes text fields. Splits the data into 70% training and 30% testing. Selects up to ten features using Logistic Regression. Trains the six classifiers used in the paper. Prints Accuracy, Precision, Recall, and F1-score.

The six classifiers are Naive Bayes, K-Nearest Neighbors, Random Forest, AdaBoost, Logistic Regression, and Decision Tree.

## Recording

[Project Recording](https://1drv.ms/v/c/7d311e1bcfee8378/IQDQXzNgURuUR76BwQVQyiatAVim366IIKS9g2Ye42_FAVU?e=WcQfqn)

## Results

Selected Features and Performance Results

<img width="891" height="185" alt="table9-ourDatasets" src="https://github.com/user-attachments/assets/b93e7fb3-c0e1-4640-a104-75d30426b8a2" />

## Known Limitations

Attack labels are assigned using the attacker IP address 172.18.0.1.
The results represent the traffic and attack type generated for this project.
The program selects no more than ten features, but SelectFromModel may select fewer if fewer features meet its threshold.
Results may differ from the paper because the datasets and generated traffic are different.

## Reference

Hussain, F., Abbas, S. G., Shah, G. A., Pires, I. M., Fayyaz, U. U., Shahzad, F., Garcia, N. M., and Zdravevski, E. "A Framework for Malicious Traffic Detection in IoT Healthcare Environment." Sensors, vol. 21, no. 9, article 3025, 2021.
