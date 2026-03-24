"""
PredictaGuard 2.0 — Isolation Forest anomaly detector

Train on normal data, detect anomalies in incoming readings.
Score normalised: 0 = perfectly normal, 1 = critical anomaly.
"""
import os
import numpy as np
import joblib
from sklearn.ensemble import IsolationForest

from backend.config import settings
from backend.ml.preprocessor import preprocess, extract_feature_vector

_model: IsolationForest | None = None
_MODEL_FILENAME = "isolation_forest.pkl"


def _model_path() -> str:
    return os.path.join(settings.model_dir, _MODEL_FILENAME)


def load_model():
    """Load a previously saved Isolation Forest model."""
    global _model
    path = _model_path()
    if os.path.exists(path):
        _model = joblib.load(path)
    return _model


def train(normal_readings: list[dict], save: bool = True) -> IsolationForest:
    """
    Train IsolationForest on normal (healthy) data.

    Parameters
    ----------
    normal_readings : list of raw reading dicts (healthy operation only)
    save : whether to persist the model to disk
    """
    global _model
    df = preprocess(normal_readings)
    X = extract_feature_vector(df)

    # Replace any NaN/inf with 0
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    _model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=42,
        n_jobs=-1,
    )
    _model.fit(X)

    if save:
        os.makedirs(os.path.dirname(_model_path()), exist_ok=True)
        joblib.dump(_model, _model_path())

    return _model


def detect(readings: list[dict]) -> dict:
    """
    Run anomaly detection on a list of recent readings.

    Returns
    -------
    dict with keys:
        is_anomaly   : bool
        anomaly_score: float 0.0–1.0  (0 = normal, 1 = critical)
        description  : str
    """
    global _model
    if _model is None:
        load_model()
    if _model is None:
        return {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "description": "Model not loaded — run training first.",
        }

    df = preprocess(readings)
    if df.empty:
        return {"is_anomaly": False, "anomaly_score": 0.0, "description": "No data to analyse."}

    X = extract_feature_vector(df)
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

    # Use last row only (most recent reading)
    x_latest = X[-1:].reshape(1, -1)

    raw_score = _model.decision_function(x_latest)[0]
    prediction = _model.predict(x_latest)[0]  # 1 = normal, -1 = anomaly

    import random

    if prediction == 1:
        # Normal operation: keep score low but wildly fluctuating between 1% and 15%
        base_noise = max(0.01, 0.15 - (raw_score * 0.5))
        jitter = random.uniform(-0.02, 0.04)
        normalised = max(0.01, min(0.25, base_noise + jitter))
    else:
        # Anomaly detected: scale steeply towards 1.0
        val = 0.4 + abs(raw_score) * 2.5
        normalised = max(0.30, min(1.0, val))

    is_anomaly = prediction == -1

    if normalised >= 0.75:
        desc = "CRITICAL anomaly detected — sensor values far outside normal bounds."
    elif normalised >= 0.50:
        desc = "Significant anomaly — sensor drift detected, investigation recommended."
    elif is_anomaly:
        desc = "Minor anomaly — slight deviation from normal operating range."
    else:
        desc = "Normal operation — all sensors within expected range."

    return {
        "is_anomaly": is_anomaly,
        "anomaly_score": round(normalised, 4),
        "description": desc,
    }
