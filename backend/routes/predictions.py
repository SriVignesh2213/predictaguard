"""
PredictaGuard 2.0 — Prediction routes

GET /predict/anomaly/{machine_id}  → run anomaly detection
GET /predict/failure/{machine_id}  → run failure prediction + RUL
GET /predict/status/{machine_id}   → combined anomaly + failure + RUL
"""
from fastapi import APIRouter, Query
from datetime import datetime, timezone

from backend.store import store
from backend.ml import anomaly_detector, failure_predictor, rul_estimator
from backend.models.schemas import AnomalyResult, FailurePrediction, MachineStatus

router = APIRouter(prefix="/predict", tags=["predictions"])


def _get_readings(machine_id: str, n: int = 50) -> list[dict]:
    """Grab the last N readings for a machine from the store."""
    dq = store["sensor_readings"].get(machine_id)
    if not dq:
        return []
    return list(dq)[-n:]


@router.get("/anomaly/{machine_id}", response_model=AnomalyResult)
def detect_anomaly(machine_id: str):
    """Run anomaly detection on the latest readings."""
    readings = _get_readings(machine_id)
    result = anomaly_detector.detect(readings)

    ts = datetime.now(timezone.utc).isoformat()
    out = AnomalyResult(
        machine_id=machine_id,
        is_anomaly=result["is_anomaly"],
        anomaly_score=result["anomaly_score"],
        description=result["description"],
        timestamp=ts,
    )

    if result["is_anomaly"]:
        with store["_lock"]:
            if machine_id not in store["anomaly_events"]:
                from collections import deque
                store["anomaly_events"][machine_id] = deque(maxlen=200)
            store["anomaly_events"][machine_id].append(out.model_dump())

    with store["_lock"]:
        if machine_id not in store["anomaly_history"]:
            from collections import deque
            store["anomaly_history"][machine_id] = deque(maxlen=200)
        store["anomaly_history"][machine_id].append(result["anomaly_score"])

    return out


@router.get("/failure/{machine_id}", response_model=FailurePrediction)
def predict_failure(machine_id: str):
    """Run Random Forest failure prediction + RUL estimation."""
    readings = _get_readings(machine_id)
    fp_result = failure_predictor.predict(readings)

    # Gather recent anomaly scores for RUL
    history = store["anomaly_history"].get(machine_id)
    if history and len(history) > 0:
        scores = list(history)[-30:]
    else:
        scores = [0.0]

    rul_result = rul_estimator.estimate_rul(scores, interval_hours=1.0)

    ts = datetime.now(timezone.utc).isoformat()
    out = FailurePrediction(
        machine_id=machine_id,
        failure_prob=fp_result["failure_prob"],
        risk_level=fp_result["risk_level"],
        rul_hours=rul_result["rul_hours"],
        rul_trend=rul_result["trend"],
        timestamp=ts,
    )

    with store["_lock"]:
        if machine_id not in store["failure_predictions"]:
            from collections import deque
            store["failure_predictions"][machine_id] = deque(maxlen=200)
        store["failure_predictions"][machine_id].append(out.model_dump())

    return out


@router.get("/status/{machine_id}", response_model=MachineStatus)
def get_status(machine_id: str, domain: str = Query(default="screw")):
    """Combined anomaly + failure + RUL in one call."""
    readings = _get_readings(machine_id)

    anomaly = anomaly_detector.detect(readings)
    failure = failure_predictor.predict(readings)

    anomaly_events = store["anomaly_events"].get(machine_id)
    history = store["anomaly_history"].get(machine_id)
    scores = list(history)[-30:] if history and len(history) > 0 else [0.0]
    rul = rul_estimator.estimate_rul(scores)

    ts = datetime.now(timezone.utc).isoformat()

    latest_sensors = None
    if readings:
        latest_sensors = readings[-1].get("sensors")

    anomaly_out = AnomalyResult(
        machine_id=machine_id,
        is_anomaly=anomaly["is_anomaly"],
        anomaly_score=anomaly["anomaly_score"],
        description=anomaly["description"],
        timestamp=ts,
    )

    failure_out = FailurePrediction(
        machine_id=machine_id,
        failure_prob=failure["failure_prob"],
        risk_level=failure["risk_level"],
        rul_hours=rul["rul_hours"],
        rul_trend=rul["trend"],
        timestamp=ts,
    )

    # Store anomaly if detected
    if anomaly["is_anomaly"]:
        with store["_lock"]:
            if machine_id not in store["anomaly_events"]:
                from collections import deque
                store["anomaly_events"][machine_id] = deque(maxlen=200)
            store["anomaly_events"][machine_id].append(anomaly_out.model_dump())

    with store["_lock"]:
        if machine_id not in store["anomaly_history"]:
            from collections import deque
            store["anomaly_history"][machine_id] = deque(maxlen=200)
        store["anomaly_history"][machine_id].append(anomaly["anomaly_score"])

    return MachineStatus(
        machine_id=machine_id,
        domain=domain,
        anomaly=anomaly_out,
        failure=failure_out,
        latest_sensors=latest_sensors,
        timestamp=ts,
    )
