"""
PredictaGuard 2.0 — Random Forest failure predictor

Train on labelled normal + fault data, predict failure probability and risk level.
"""
import os
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

from backend.config import settings
from backend.ml.preprocessor import preprocess, extract_feature_vector

_model: RandomForestClassifier | None = None
_MODEL_FILENAME = "random_forest.pkl"


def _model_path() -> str:
    return os.path.join(settings.model_dir, _MODEL_FILENAME)


def load_model():
    """Load a previously saved Random Forest model."""
    global _model
    path = _model_path()
    if os.path.exists(path):
        _model = joblib.load(path)
    return _model


def train(normal_readings: list[dict], fault_readings: list[dict], save: bool = True) -> RandomForestClassifier:
    """
    Train RandomForestClassifier on normal (label=0) + fault (label=1) data.
    Prints accuracy on a held-out test set.
    """
    global _model

    df_normal = preprocess(normal_readings)
    df_fault = preprocess(fault_readings)

    X_normal = extract_feature_vector(df_normal)
    X_fault = extract_feature_vector(df_fault)

    X_normal = np.nan_to_num(X_normal, nan=0.0, posinf=0.0, neginf=0.0)
    X_fault = np.nan_to_num(X_fault, nan=0.0, posinf=0.0, neginf=0.0)

    # Ensure same number of columns
    min_cols = min(X_normal.shape[1], X_fault.shape[1])
    X_normal = X_normal[:, :min_cols]
    X_fault = X_fault[:, :min_cols]

    X = np.vstack([X_normal, X_fault])
    y = np.concatenate([np.zeros(len(X_normal)), np.ones(len(X_fault))])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y,
    )

    _model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )
    _model.fit(X_train, y_train)

    y_pred = _model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"  Random Forest accuracy on test set: {acc:.4f}")

    if save:
        os.makedirs(os.path.dirname(_model_path()), exist_ok=True)
        joblib.dump(_model, _model_path())

    return _model


def predict(readings: list[dict]) -> dict:
    """
    Predict failure probability for the most recent reading.

    Returns
    -------
    dict with keys:
        failure_prob : float 0.0–1.0
        risk_level   : str  LOW / MEDIUM / HIGH / CRITICAL
    """
    global _model
    if _model is None:
        load_model()
    if _model is None:
        return {"failure_prob": 0.0, "risk_level": "LOW"}

    df = preprocess(readings)
    if df.empty:
        return {"failure_prob": 0.0, "risk_level": "LOW"}

    X = extract_feature_vector(df)
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    x_latest = X[-1:].reshape(1, -1)

    # Ensure feature count matches training
    n_features = _model.n_features_in_
    if x_latest.shape[1] > n_features:
        x_latest = x_latest[:, :n_features]
    elif x_latest.shape[1] < n_features:
        pad = np.zeros((1, n_features - x_latest.shape[1]))
        x_latest = np.hstack([x_latest, pad])

    proba = _model.predict_proba(x_latest)[0]
    # proba[1] = probability of class 1 (failure)
    failure_prob = float(proba[1]) if len(proba) > 1 else 0.0

    if failure_prob >= 0.75:
        risk_level = "CRITICAL"
    elif failure_prob >= 0.50:
        risk_level = "HIGH"
    elif failure_prob >= 0.30:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "failure_prob": round(failure_prob, 4),
        "risk_level": risk_level,
    }
