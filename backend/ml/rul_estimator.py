"""
PredictaGuard 2.0 — RUL (Remaining Useful Life) estimator

Uses Linear Regression on recent anomaly scores to extrapolate when score reaches 1.0.
"""
import numpy as np
from sklearn.linear_model import LinearRegression


def estimate_rul(anomaly_scores: list[float], interval_hours: float = 1.0) -> dict:
    """
    Estimate Remaining Useful Life from a list of recent anomaly scores.

    Parameters
    ----------
    anomaly_scores : list of anomaly scores (0.0–1.0) ordered oldest → newest
    interval_hours : time interval between successive readings in hours

    Returns
    -------
    dict with keys:
        rul_hours : float — estimated hours until score reaches 1.0
        trend     : str   — 'stable' / 'degrading' / 'critical'
    """
    if not anomaly_scores or len(anomaly_scores) < 2:
        return {"rul_hours": 999.0, "trend": "stable"}

    scores = np.array(anomaly_scores, dtype=np.float64)
    time_steps = np.arange(len(scores)).reshape(-1, 1)

    model = LinearRegression()
    model.fit(time_steps, scores)

    slope = float(model.coef_[0])
    intercept = float(model.intercept_)

    # If slope <= 0 the score is not increasing → stable / improving
    if slope <= 0:
        return {"rul_hours": 999.0, "trend": "stable"}

    # Extrapolate to find when score reaches 1.0
    # score = intercept + slope * t  →  t = (1.0 - intercept) / slope
    steps_to_failure = (1.0 - intercept) / slope
    remaining_steps = steps_to_failure - len(scores)

    if remaining_steps <= 0:
        rul_hours = 0.0
    else:
        rul_hours = round(remaining_steps * interval_hours, 2)

    # Determine trend
    current_score = scores[-1]
    if current_score >= 0.75 or rul_hours < 5:
        trend = "critical"
    elif slope > 0.01 or rul_hours < 50:
        trend = "degrading"
    else:
        trend = "stable"

    return {"rul_hours": rul_hours, "trend": trend}
