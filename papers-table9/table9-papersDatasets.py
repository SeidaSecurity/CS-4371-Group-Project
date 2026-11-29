import pandas as pd

from sklearn import preprocessing
from sklearn.model_selection import train_test_split

from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.ensemble import AdaBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# load the csv datasets
attack = pd.read_csv("Attack.csv", low_memory=False)
env = pd.read_csv("environmentMonitoring.csv", low_memory=False)
patient = pd.read_csv("patientMonitoring.csv", low_memory=False)

# merge the three datasets 
df = pd.concat(
    [attack, env, patient],
    ignore_index=True
)

# account for missing values
df.fillna(0, inplace=True)

# use same features they did in the paper
features = [
    'frame.time_delta',
    'tcp.time_delta',
    'tcp.flags.ack',
    'tcp.flags.push',
    'tcp.flags.reset',
    'mqtt.hdrflags',
    'mqtt.msgtype',
    'mqtt.qos',
    'mqtt.retain',
    'mqtt.ver',
    'label'
]

df = df[features]

# encode mqtt.hdrflags
label_encoder = preprocessing.LabelEncoder()

df['mqtt.hdrflags'] = label_encoder.fit_transform(
    df['mqtt.hdrflags']
)

# split the features and label them
X = df.drop(columns=['label'])
y = df['label']

# split the set for 70 training and 30 testing 
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=100
)

# add the models used in the paper for training/testing
models = {
    "NB": GaussianNB(),

    "KNN": KNeighborsClassifier(
        n_neighbors=5
    ),

    "RF": RandomForestClassifier(
        max_depth=10,
        random_state=100
    ),

    "AB": AdaBoostClassifier(),

    "LogR": LogisticRegression(
	max_iter=1000,
	random_state=100,
    ),

    "DT": DecisionTreeClassifier(
        criterion="gini",
        random_state=100,
        max_depth=10,
        min_samples_leaf=5
    )
}

# train them and store results
results = []

for name, model in models.items():

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    results.append([
        name,
        accuracy_score(y_test, predictions) * 100,
        precision_score(y_test, predictions) * 100,
        recall_score(y_test, predictions) * 100,
        f1_score(y_test, predictions) * 100
    ])

# create results table
df_results = pd.DataFrame(
    results,
    columns=[
        "Classifier",
        "Accuracy",
        "Precision",
        "Recall",
        "F1-Score"
    ]
)

df_results = df_results.round(4)

print("\n-------Performance Evaluation----------")
print(df_results)
