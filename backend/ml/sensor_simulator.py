"""
PredictaGuard 2.0 — NumPy-based sensor data generator

Each domain has its own machine names, sensor labels, baselines, and fault signatures.
"""
import numpy as np
from datetime import datetime, timezone

# ── Domain configurations ─────────────────────────────────────────────
DOMAIN_CONFIG = {
    "screw": {
        "machines": ["BOLT_PRESS_01", "THREAD_ROLLER_02", "HEADING_MACHINE_03"],
        "sensors": ["spindle_temp", "feed_vibration", "hydraulic_pressure",
                     "spindle_rpm", "drive_current", "die_wear_index"],
        "baselines": [82.0, 0.6, 3.2, 1200.0, 14.0, 0.1],
        "fault_deltas": [40.0, 5.0, 1.5, -300.0, 6.0, 0.9],
        "units": ["°C", "mm/s", "bar", "rpm", "A", "idx"],
    },
    "spinning": {
        "machines": ["RING_FRAME_01", "DRAW_FRAME_02", "ROVING_MACHINE_03"],
        "sensors": ["bearing_temp", "spindle_vibration", "yarn_tension",
                     "traveller_speed", "motor_current", "end_breakage_rate"],
        "baselines": [68.0, 0.4, 180.0, 8500.0, 10.0, 2.0],
        "fault_deltas": [30.0, 6.0, -50.0, -2000.0, 5.0, 40.0],
        "units": ["°C", "mm/s", "cN", "rpm", "A", "breaks/hr"],
    },
    "pharma": {
        "machines": ["BLISTER_PACK_01", "CARTONER_02", "LABELLER_03"],
        "sensors": ["sealing_temp", "conveyor_vibration", "fill_pressure",
                     "pack_speed", "servo_current", "reject_rate"],
        "baselines": [145.0, 0.3, 1.8, 120.0, 8.0, 0.5],
        "fault_deltas": [-25.0, 3.0, -0.6, -30.0, 4.0, 15.0],
        "units": ["°C", "mm/s", "bar", "packs/min", "A", "%"],
    },
}


class SensorSimulator:
    """Generate realistic sensor readings with optional fault injection."""

    def __init__(self, domain: str, machine_id: str):
        if domain not in DOMAIN_CONFIG:
            raise ValueError(f"Unknown domain: {domain}")
        cfg = DOMAIN_CONFIG[domain]
        if machine_id not in cfg["machines"]:
            raise ValueError(f"Unknown machine '{machine_id}' for domain '{domain}'")

        self.domain = domain
        self.machine_id = machine_id
        self.sensor_names = cfg["sensors"]
        self.baselines = np.array(cfg["baselines"], dtype=np.float64)
        self.fault_deltas = np.array(cfg["fault_deltas"], dtype=np.float64)
        self.units = cfg["units"]

        self.fault_mode = False
        self.degradation = 0.0  # 0.0 → 1.0

    def inject_fault(self):
        """Activate fault injection mode."""
        self.fault_mode = True

    def reset(self):
        """Reset to healthy state."""
        self.fault_mode = False
        self.degradation = 0.0

    def generate_reading(self) -> dict:
        """
        Generate one reading dict with all sensor values.
        Gaussian noise = 2 % of baseline.
        If fault_mode is active, degradation increases 0.005–0.015 per call.
        """
        noise = np.random.normal(0, 0.02, size=len(self.baselines)) * self.baselines
        values = self.baselines + noise

        if self.fault_mode:
            step = np.random.uniform(0.005, 0.015)
            self.degradation = min(self.degradation + step, 1.0)
            values = values + self.fault_deltas * self.degradation

        sensors = {name: round(float(val), 4) for name, val in zip(self.sensor_names, values)}

        return {
            "machine_id": self.machine_id,
            "domain": self.domain,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "sensors": sensors,
        }

    def generate_batch(self, n: int, with_fault_at: int | None = None) -> list[dict]:
        """Generate *n* readings. Optionally inject fault at reading index *with_fault_at*."""
        readings = []
        for i in range(n):
            if with_fault_at is not None and i == with_fault_at:
                self.inject_fault()
            readings.append(self.generate_reading())
        return readings
