import os
import time
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from xgboost import XGBClassifier

DATA_DIR = "backend/app/data/sample_data"
MODEL_DIR = "backend/app/data/trained_models"

def train_phishing_url_ensemble():
    t0 = time.time()
    print("--- Training Module 1: Phishing URL Ensemble (Random Forest + XGBoost) ---")
    url_path = os.path.join(DATA_DIR, "phishing_url_dataset.csv")
    if not os.path.exists(url_path):
        raise FileNotFoundError(f"Dataset not found at {url_path}")

    df = pd.read_csv(url_path)
    X = df.drop(columns=["label"])
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # 1. Random Forest Classifier
    rf = RandomForestClassifier(n_estimators=200, max_depth=18, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    rf_preds = rf.predict(X_test)
    rf_acc = accuracy_score(y_test, rf_preds)
    print(f"Random Forest Accuracy: {rf_acc * 100:.2f}%")

    # 2. XGBoost Classifier
    xgb = XGBClassifier(
        n_estimators=250,
        max_depth=7,
        learning_rate=0.08,
        subsample=0.9,
        colsample_bytree=0.9,
        random_state=42,
        eval_metric='logloss',
        n_jobs=-1
    )
    xgb.fit(X_train, y_train)
    xgb_preds = xgb.predict(X_test)
    xgb_acc = accuracy_score(y_test, xgb_preds)
    print(f"XGBoost Accuracy:       {xgb_acc * 100:.2f}%")

    # Combined Ensemble soft-voting predictions
    rf_probs = rf.predict_proba(X_test)[:, 1]
    xgb_probs = xgb.predict_proba(X_test)[:, 1]
    ensemble_probs = 0.5 * rf_probs + 0.5 * xgb_probs
    ensemble_preds = (ensemble_probs >= 0.50).astype(int)

    acc = accuracy_score(y_test, ensemble_preds)
    prec = precision_score(y_test, ensemble_preds)
    rec = recall_score(y_test, ensemble_preds)
    f1 = f1_score(y_test, ensemble_preds)

    print(f"--> Combined Phishing Ensemble Metrics:")
    print(f"    Accuracy:  {acc * 100:.2f}%")
    print(f"    Precision: {prec * 100:.2f}%")
    print(f"    Recall:    {rec * 100:.2f}%")
    print(f"    F1-Score:  {f1 * 100:.2f}%")

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(rf, os.path.join(MODEL_DIR, "phishing_rf.joblib"))
    joblib.dump(xgb, os.path.join(MODEL_DIR, "phishing_xgb.joblib"))
    print(f"Saved phishing model artifacts to {MODEL_DIR}/ ({time.time() - t0:.2f}s)")

def train_email_ensemble():
    t0 = time.time()
    print("\n--- Training Module 2: Email Classification Ensemble (Naive Bayes + XGBoost) ---")
    email_path = os.path.join(DATA_DIR, "email_dataset.csv")
    if not os.path.exists(email_path):
        raise FileNotFoundError(f"Dataset not found at {email_path}")

    df = pd.read_csv(email_path)
    X_text = df["text"].fillna("")
    y = df["label"]

    # Tabular interaction features
    tabular_cols = [
        "urgency_score", "mismatch", "suspicious_sender",
        "has_attachment", "has_phish_link", "has_malware_link", "url_count"
    ]
    for col in tabular_cols:
        if col not in df.columns:
            df[col] = 0

    X_tab = df[tabular_cols].values

    # Map string labels to numeric for XGBoost
    label_mapping = {"Legitimate": 0, "Spam": 1, "Phishing": 2, "Malware": 3}
    y_num = y.map(label_mapping)

    (
        X_train_text, X_test_text,
        X_train_tab, X_test_tab,
        y_train, y_test
    ) = train_test_split(
        X_text, X_tab, y_num,
        test_size=0.2, random_state=42, stratify=y_num
    )

    # 1. High-Dimensional Semantic Processing: Vectorize incoming text with TF-IDF Vectorizer
    tfidf = TfidfVectorizer(ngram_range=(1, 2), max_features=20000, min_df=2, stop_words='english', sublinear_tf=True)
    X_train_vec = tfidf.fit_transform(X_train_text)
    X_test_vec = tfidf.transform(X_test_text)

    # 2. Multinomial Naive Bayes Classifier (high-dimensional semantic processing)
    nb = MultinomialNB(alpha=0.05)
    nb.fit(X_train_vec, y_train)
    nb_test_probs = nb.predict_proba(X_test_vec)
    nb_preds = np.argmax(nb_test_probs, axis=1)
    print(f"Naive Bayes Accuracy (Semantic TF-IDF):       {accuracy_score(y_test, nb_preds) * 100:.2f}%")

    # 3. XGBoost Classifier (mapping non-linear tabular interactions)
    xgb = XGBClassifier(
        n_estimators=150,
        max_depth=5,
        learning_rate=0.08,
        random_state=42,
        eval_metric='mlogloss',
        n_jobs=-1
    )
    xgb.fit(X_train_tab, y_train)
    xgb_test_probs = xgb.predict_proba(X_test_tab)
    xgb_preds = np.argmax(xgb_test_probs, axis=1)
    print(f"XGBoost Accuracy (Non-linear Tabular):        {accuracy_score(y_test, xgb_preds) * 100:.2f}%")

    # 4. Synchronized Soft-Voting / Stacking Fusion
    w_nb = 0.75
    w_xgb = 0.25
    ensemble_probs = (w_nb * nb_test_probs) + (w_xgb * xgb_test_probs)
    ensemble_preds = np.argmax(ensemble_probs, axis=1)

    acc = accuracy_score(y_test, ensemble_preds)
    f1 = f1_score(y_test, ensemble_preds, average='weighted')

    print(f"--> Combined Email Ensemble Metrics:")
    print(f"    Accuracy:  {acc * 100:.2f}%")
    print(f"    F1-Score:  {f1 * 100:.2f}%")
    print(classification_report(y_test, ensemble_preds, target_names=["Legitimate", "Spam", "Phishing", "Malware"], digits=3))

    os.makedirs(MODEL_DIR, exist_ok=True)
    joblib.dump(nb, os.path.join(MODEL_DIR, "email_nb.joblib"))
    joblib.dump(xgb, os.path.join(MODEL_DIR, "email_xgb.joblib"))
    joblib.dump(tfidf, os.path.join(MODEL_DIR, "email_tfidf.joblib"))

    metadata = {
        "categories": ["Legitimate", "Spam", "Phishing", "Malware"],
        "label_mapping": label_mapping,
        "tabular_cols": tabular_cols,
        "weights": {"nb": w_nb, "xgb": w_xgb},
        "accuracy": float(acc),
        "f1_score": float(f1)
    }
    joblib.dump(metadata, os.path.join(MODEL_DIR, "email_metadata.joblib"))
    print(f"Saved email model artifacts & metadata to {MODEL_DIR}/")

if __name__ == "__main__":
    train_phishing_url_ensemble()
    train_email_ensemble()
