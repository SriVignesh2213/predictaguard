"""
PredictaGuard 2.0 — Pydantic request / response models
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ── Sensor Reading ────────────────────────────────────────────────────
class SensorReading(BaseModel):
    machine_id: str
    domain: str
    timestamp: str
    sensors: Dict[str, float]


class SensorReadingResponse(BaseModel):
    machine_id: str
    domain: str
    timestamp: str
    sensors: Dict[str, float]


# ── Anomaly Detection ────────────────────────────────────────────────
class AnomalyResult(BaseModel):
    machine_id: str
    is_anomaly: bool
    anomaly_score: float = Field(ge=0.0, le=1.0)
    description: str
    timestamp: str


# ── Failure Prediction ───────────────────────────────────────────────
class FailurePrediction(BaseModel):
    machine_id: str
    failure_prob: float = Field(ge=0.0, le=1.0)
    risk_level: str  # LOW / MEDIUM / HIGH / CRITICAL
    rul_hours: float
    rul_trend: str   # stable / degrading / critical
    timestamp: str


# ── Combined Status ──────────────────────────────────────────────────
class MachineStatus(BaseModel):
    machine_id: str
    domain: str
    anomaly: Optional[AnomalyResult] = None
    failure: Optional[FailurePrediction] = None
    latest_sensors: Optional[Dict[str, float]] = None
    timestamp: str


# ── Maintenance ──────────────────────────────────────────────────────
class MaintenanceRequest(BaseModel):
    priority: int = Field(ge=1, le=5, default=3)
    notes: str = ""
    domain: str = "screw"


class MaintenanceTask(BaseModel):
    task_id: str
    machine_id: str
    domain: str
    priority: int
    notes: str
    status: str  # pending / completed
    created_at: str
    completed_at: Optional[str] = None


# ── Alerts ───────────────────────────────────────────────────────────
class AlertRequest(BaseModel):
    domain: str = "screw"
    failure_prob: Optional[float] = None
    rul_hours: Optional[float] = None
    risk_level: Optional[str] = None


class AlertRecord(BaseModel):
    machine_id: str
    domain: str
    alert_type: str  # sms / email / both
    failure_prob: float
    rul_hours: float
    risk_level: str
    timestamp: str
    sms_sent: bool = False
    email_sent: bool = False


# ── Machine List ─────────────────────────────────────────────────────
class MachineListResponse(BaseModel):
    domain: str
    machines: List[str]
