Replication of Table 9
This project reproduces Table 9 from A Framework for Malicious Traffic Detection in IoT Healthcare Environment. The program preprocesses the authors’ datasets, trains the six classifiers used in the paper, and reports Accuracy, Precision, Recall, and F1-score. 

Setup
Clone the repository and enter the project directory:

git clone git@github.com:SeidaSecurity/CS-4371-Group-Project.git
cd CS-4371-Group-Project

Create and activate a virtual environment:
pip install python3
python3 -m venv venv
source venv/bin/activate

Install the required packages:
pip install pandas numpy scikit-learn

Datasets
Extract the dataset ZIP file and place them in the same directory as the project:

Attack.csv
environmentMonitoring.csv
patientMonitoring.csv

Run
With the virtual environment activated, run:

python3 table9-papersDatasets.py

The program loads and combines the datasets, replaces missing values with 0, uses the paper’s ten selected features, creates a 70/30 training and testing split, trains all six classifiers, and prints their performance metrics.

Recording
link here

Results
Table 9 from the Paper
images/table9-paper.png

Our Reproduced Results
images/reproduced-results.png

Results from the Authors’ Repository
images/authors-repository-results.png


Known Difference
Our reproduced KNN result differs from the authors’ repository result. We verified the preprocessing, selected features, and classifier parameters. We also tested scikit-learn 0.24.2, but the repository’s KNN result was not reproduced. The exact cause of the difference could not be confirmed.

Reference
Hussain et al., A Framework for Malicious Traffic Detection in IoT Healthcare Environment, Sensors 2021.