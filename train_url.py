
import os
import joblib
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

df = pd.read_csv(os.path.join(BASE_DIR, "url_dataset.csv"))

df["URL"] = df["URL"].astype(str).str.strip()
df["Label"] = df["Label"].astype(int)

X = df["URL"]
y = df["Label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

url_model_v2 = Pipeline([
    ("features", FeatureUnion([
        ("char_features", TfidfVectorizer(
            analyzer="char",
            ngram_range=(3, 5),
            max_features=150000,
            sublinear_tf=True,
            min_df=2
        )),
        ("word_features", TfidfVectorizer(
            analyzer="word",
            token_pattern=r"(?u)\b\w+\b",
            ngram_range=(1, 2),
            max_features=50000,
            sublinear_tf=True,
            min_df=2
        ))
    ])),
    ("classifier", LogisticRegression(
        max_iter=2000,
        C=2.0,
        random_state=42
    ))
])

print("Training URL Model V2 locally...")

url_model_v2.fit(X_train, y_train)

predictions = url_model_v2.predict(X_test)

print("\nTest Accuracy:",
      accuracy_score(y_test, predictions))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    target_names=["GENUINE", "PHISHING"]
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# Save in backend folder
backend_path = os.path.join(
    BASE_DIR, "..", "backend", "url_model_v2_local.pkl"
)

joblib.dump(url_model_v2, backend_path)

print("\nSaved:", os.path.abspath(backend_path))
