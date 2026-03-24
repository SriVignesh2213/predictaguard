"""
PredictaGuard 2.0 — FastAPI application entry point

- CORS configuration
- Route registration
- WebSocket broadcast background task
- ML model loading on startup
"""
import asyncio
import json
from datetime import datetime, timezone
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.store import store, DOMAIN_MACHINES
from backend.ml import anomaly_detector, failure_predictor
from backend.ml.sensor_simulator import SensorSimulator
from backend.routes import sensors, predictions, alerts, maintenance, websocket


# ── Background broadcast task ─────────────────────────────────────────
async def _ws_broadcast_loop():
    """
    Every 1 second, broadcast the latest reading from all machines
    to every connected WebSocket client.
    """
    while True:
        await asyncio.sleep(1)
        clients = list(store["ws_clients"])
        if not clients:
            continue

        payloads = []
        for domain, machines in DOMAIN_MACHINES.items():
            for mid in machines:
                dq = store["sensor_readings"].get(mid)
                if not dq:
                    continue
                latest = dq[-1]
                # Get latest anomaly/failure if available
                ae = store["anomaly_events"].get(mid)
                fp = store["failure_predictions"].get(mid)
                payload = {
                    "machine_id": mid,
                    "domain": domain,
                    "sensors": latest.get("sensors", {}),
                    "timestamp": latest.get("timestamp", ""),
                    "anomaly_score": ae[-1]["anomaly_score"] if ae else 0.0,
                    "failure_prob": fp[-1]["failure_prob"] if fp else 0.0,
                }
                payloads.append(payload)

        if payloads:
            message = json.dumps(payloads)
            dead = set()
            for ws in clients:
                try:
                    await ws.send_text(message)
                except Exception:
                    dead.add(ws)
            # Clean up dead connections
            for ws in dead:
                store["ws_clients"].discard(ws)


# ── Background Embedded Simulator ─────────────────────────────────────
async def _embedded_simulator_loop():
    """Background task to simulate sensor data locally, removing the need for external scripts."""
    import random
    
    simulators = {}
    for dom, machines in DOMAIN_MACHINES.items():
        for mid in machines:
            simulators[mid] = SensorSimulator(dom, mid)
            
    reading_count = 0
    fault_injected = False
    
    while True:
        await asyncio.sleep(1.0)
        reading_count += 1
        
        if reading_count == 30 and not fault_injected:
            fault_injected = True
            for dom, machines in DOMAIN_MACHINES.items():
                fault_machine = machines[1]
                simulators[fault_machine].inject_fault()
                simulators[fault_machine].degradation = 0.60
                
        for dom, machines in DOMAIN_MACHINES.items():
            for mid in machines:
                reading = simulators[mid].generate_reading()
                
                # Visual anomaly spikes (3% chance)
                if random.random() < 0.03:
                    keys = list(reading["sensors"].keys())
                    if keys:
                        k = random.choice(keys)
                        direction = 1 if random.random() > 0.5 else -1
                        reading["sensors"][k] *= (1.0 + direction * 0.40)
                
                # Ingest directly into store 
                from collections import deque
                with store["_lock"]:
                    if mid not in store["sensor_readings"]:
                        store["sensor_readings"][mid] = deque(maxlen=500)
                    store["sensor_readings"][mid].append(reading)
                    
                # Optionally trigger failure evaluation natively to trigger alerts 
                if reading_count % 15 == 0:
                    try:
                        readings_history = list(store["sensor_readings"][mid])[-50:]
                        if len(readings_history) > 10:
                            p_data = failure_predictor.predict(readings_history)
                            if p_data.get("failure_prob", 0) >= 0.70:
                                from backend.routes.alerts import trigger_alert
                                from backend.routes.maintenance import schedule_maintenance
                                from backend.models.schemas import AlertRequest, MaintenanceRequest
                                trigger_alert(mid, AlertRequest(domain=dom, failure_prob=p_data["failure_prob"], rul_hours=p_data["rul_hours"], risk_level=p_data["risk_level"]))
                                schedule_maintenance(mid, MaintenanceRequest(domain=dom, priority=1, notes="Auto-scheduled risk response"))
                    except Exception:
                        pass


# ── Lifespan ──────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: load ML models + launch broadcast loop. Shutdown: cancel."""
    # Load pre-trained models
    print("[STARTUP] Loading ML models...")
    anomaly_detector.load_model()
    failure_predictor.load_model()
    print("[STARTUP] ML models loaded (or not found — run train_models.py first).")

    # Launch WebSocket broadcast loop and Simulator
    task1 = asyncio.create_task(_ws_broadcast_loop())
    task2 = asyncio.create_task(_embedded_simulator_loop())
    print("[STARTUP] WebSocket broadcast loop and Embedded Simulator started.")

    yield

    task1.cancel()
    task2.cancel()
    print("[SHUTDOWN] Broadcast loops cancelled.")


# ── App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="PredictaGuard 2.0",
    description="AI-Powered Predictive Maintenance System — In-Memory Edition",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(sensors.router)
app.include_router(predictions.router)
app.include_router(alerts.router)
app.include_router(maintenance.router)
app.include_router(websocket.router)


@app.get("/", tags=["root"])
def root():
    return {
        "app": "PredictaGuard 2.0",
        "status": "running",
        "domains": list(DOMAIN_MACHINES.keys()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
