"""
PredictaGuard 2.0 — Sensor routes

POST /sensors/reading           → ingest one reading
GET  /sensors/readings/{id}     → latest 100 readings for a machine
GET  /sensors/machines           → machine list, accepts ?domain= param
"""
from fastapi import APIRouter, Query
from datetime import datetime, timezone

from backend.store import store, DOMAIN_MACHINES
from backend.models.schemas import SensorReading, SensorReadingResponse, MachineListResponse

router = APIRouter(prefix="/sensors", tags=["sensors"])


@router.post("/reading", response_model=SensorReadingResponse)
def ingest_reading(reading: SensorReading):
    """Ingest one sensor reading and append to the in-memory store."""
    data = reading.model_dump()
    machine_id = data["machine_id"]

    with store["_lock"]:
        if machine_id not in store["sensor_readings"]:
            from collections import deque
            store["sensor_readings"][machine_id] = deque(maxlen=500)
        store["sensor_readings"][machine_id].append(data)

    return data


@router.get("/readings/{machine_id}", response_model=list[SensorReadingResponse])
def get_readings(machine_id: str, limit: int = Query(default=100, le=500)):
    """Return latest N readings for a given machine."""
    readings = store["sensor_readings"].get(machine_id)
    if not readings:
        return []
    items = list(readings)
    return items[-limit:]


@router.get("/machines", response_model=MachineListResponse)
def get_machines(domain: str = Query(default="screw")):
    """Return machine list for a given domain."""
    machines = DOMAIN_MACHINES.get(domain, DOMAIN_MACHINES["screw"])
    return {"domain": domain, "machines": machines}
