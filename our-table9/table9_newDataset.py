import pandas as pd

from sklearn.feature_selection import SelectFromModel
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, StandardScaler

from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import RandomForestClassifier, AdaBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)

# columns excluded before feature selection
drop_cols = {
    "tcp.srcport",
    "tcp.dstport",
    "mqtt.topic",
    "mqtt.msg",
    "tcp.payload",
    "mqtt.clientid",
    "mqtt.conflags",
    "mqtt.conack.flags",
    "class",
}

# load and merge the datasets
df = pd.concat(
    [
        pd.read_csv(
            filename,
            usecols=lambda col: col not in drop_cols,
            low_memory=False
        )
        for filename in ["normal.csv", "attack.csv"]
    ],
    ignore_index=True
)


# create the label
attacker_ip = "172.18.0.1"

df["label"] = (
    (df["ip.src"] == attacker_ip) |
    (df["ip.dst"] == attacker_ip)
).astype("int8")

df.drop(columns=["ip.src", "ip.dst"], inplace=True)
df.fillna(0, inplace=True)


# split the data
X = df.drop(columns=["label"])
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.30,
    random_state=100,
    stratify=y
)

# encode any text columns
text_cols = X_train.select_dtypes(
    include=["object", "string"]
).columns

if len(text_cols) > 0:

    encoder = OrdinalEncoder(
        handle_unknown="use_encoded_value",
        unknown_value=-1,
        dtype="float32"
    )

    X_train = X_train.copy()
    X_test = X_test.copy()

    X_train[text_cols] = encoder.fit_transform(
        X_train[text_cols].astype(str)
    )

    X_test[text_cols] = encoder.transform(
        X_test[text_cols].astype(str)
    )

X_train = X_train.astype("float32")
X_test = X_test.astype("float32")

# select the ten features
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)

selector = SelectFromModel(
    LogisticRegression(
        penalty="l1",
        solver="liblinear",
        C=0.1,
        max_iter=500,
        class_weight="balanced",
        random_state=100
    ),
    threshold="0.9*median",
    max_features=10
)

selector.fit(X_train_scaled, y_train)

features = X_train.columns[
    selector.get_support()
].tolist()

X_train = X_train[features]
X_test = X_test[features]


# train the models
models = {
    "NB": GaussianNB(),

    "KNN": KNeighborsClassifier(
        n_neighbors=5,
        n_jobs=-1
    ),

    "RF": RandomForestClassifier(
        max_depth=10,
        random_state=100,
        n_jobs=-1
    ),

    "AB": AdaBoostClassifier(
        random_state=100
    ),

    "LogR": LogisticRegression(
        max_iter=1000,
        random_state=100
    ),

    "DT": DecisionTreeClassifier(
        criterion="gini",
        max_depth=10,
        min_samples_leaf=5,
        random_state=100
    )
}

results = []

for name, model in models.items():

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    results.append([
        name,
        accuracy_score(y_test, predictions) * 100,
        precision_score(
            y_test,
            predictions,
            zero_division=0
        ) * 100,
        recall_score(
            y_test,
            predictions,
            zero_division=0
        ) * 100,
        f1_score(
            y_test,
            predictions,
            zero_division=0
        ) * 100
    ])


df_results = pd.DataFrame(
    results,
    columns=[
        "Classifier",
        "Accuracy",
        "Precision",
        "Recall",
        "F1-Score"
    ]
).round(4)

print("\n-------Performance Evaluation----------")
print(df_results.to_string(index=False))
