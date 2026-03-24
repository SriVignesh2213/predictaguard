"""
PredictaGuard 2.0 — In-Memory Store (replaces all database layers)

All route handlers read and write ONLY from this store dict.
Use store["_lock"] for all write operations.
deque(maxlen=N) auto-evicts oldest entries automatically.
Data resets on server restart — this is intentional.
"""
from collections import deque
import heapq
import threading

MAX_READINGS = 500
MAX_ANOMALIES = 200
MAX_PREDICTIONS = 200
MAX_ALERTS = 100

# ── Domain → Machine mapping ─────────────────────────────────────────
DOMAIN_MACHINES = {
    "screw": ["BOLT_PRESS_01", "THREAD_ROLLER_02", "HEADING_MACHINE_03"],
    "spinning": ["RING_FRAME_01", "DRAW_FRAME_02", "ROVING_MACHINE_03"],
    "pharma": ["BLISTER_PACK_01", "CARTONER_02", "LABELLER_03"],
}

ALL_MACHINES = []
for machines in DOMAIN_MACHINES.values():
    ALL_MACHINES.extend(machines)


def _build_deques(maxlen: int) -> dict:
    """Create a dict of machine_id -> deque for every machine across all domains."""
    return {mid: deque(maxlen=maxlen) for mid in ALL_MACHINES}


store = {
    "sensor_readings": _build_deques(MAX_READINGS),
    "anomaly_events": _build_deques(MAX_ANOMALIES),
    "anomaly_history": _build_deques(MAX_ANOMALIES),
    "failure_predictions": _build_deques(MAX_PREDICTIONS),
    "repair_queue": [],            # heapq — list of (priority_int, task_counter, task_dict)
    "repair_tasks": {},            # task_id (str) -> task_dict
    "alert_log": deque(maxlen=MAX_ALERTS),
    "ws_clients": set(),           # active WebSocket connection objects
    "_lock": threading.Lock(),
    "_task_counter": 0,
}
