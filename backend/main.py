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


# ── Lifespan ──────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: load ML models + launch broadcast loop. Shutdown: cancel."""
    # Load pre-trained models
    print("[STARTUP] Loading ML models...")
    anomaly_detector.load_model()
    failure_predictor.load_model()
    print("[STARTUP] ML models loaded (or not found — run train_models.py first).")

    # Launch WebSocket broadcast loop
    task = asyncio.create_task(_ws_broadcast_loop())
    print("[STARTUP] WebSocket broadcast loop started.")

    yield

    task.cancel()
    print("[SHUTDOWN] Broadcast loop cancelled.")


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
