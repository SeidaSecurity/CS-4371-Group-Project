# Replication of Table 9

This project reproduces Table 9 from *A Framework for Malicious Traffic Detection in IoT Healthcare Environment*. The program preprocesses the authors’ datasets, trains the six classifiers used in the paper, and reports Accuracy, Precision, Recall, and F1-score.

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

## The Program

The program loads and combines the datasets, replaces missing values with 0, uses the paper’s ten selected features, creates a 70/30 training and testing split, trains all six classifiers, and prints their performance metrics.

## Recording

[Project Recording](https://1drv.ms/v/c/7d311e1bcfee8378/IQCyzO95NzMCQ4EkXZFfDaMYAZCMfPK857bBYBIbqEd3nWI?e=ekFM3W)

## Results

### Table 9 from the Paper

<img width="1463" height="466" alt="Table 9 from the paper" src="https://github.com/user-attachments/assets/e600df76-4911-463d-9191-a74a24d805eb" />

### Our Reproduced Results

<img width="730" height="305" alt="Table 9 recreation from paper" src="https://github.com/user-attachments/assets/3892faeb-a854-4dc5-9237-f55a73c3effb" />

### Results from the Authors’ Repository

<img width="537" height="153" alt="Table 9 from the repository" src="https://github.com/user-attachments/assets/2b1f31ca-d886-420b-9f76-315aa88e92d0" />

## Known Difference

Our reproduced KNN result differs from the authors’ repository result. We verified the preprocessing, selected features, and classifier parameters. We also tested scikit-learn 0.24.2, but the repository’s KNN result was not reproduced. The exact cause of the difference could not be confirmed.

## Reference

Hussain et al., *A Framework for Malicious Traffic Detection in IoT Healthcare Environment*, Sensors 2021.
