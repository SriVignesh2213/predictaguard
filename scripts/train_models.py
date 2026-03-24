"""
PredictaGuard 2.0 — Model Training Script

Generates synthetic normal + fault data for all 3 domains,
trains Isolation Forest and Random Forest, saves to backend/ml/saved_models/.
"""
import sys
import os

# Ensure project root is on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.ml.sensor_simulator import SensorSimulator, DOMAIN_CONFIG
from backend.ml import anomaly_detector, failure_predictor


def generate_data():
    """Generate synthetic normal and fault readings for all domains."""
    all_normal = []
    all_fault = []

    for domain, cfg in DOMAIN_CONFIG.items():
        print(f"\n{'─' * 50}")
        print(f"  Domain: {domain.upper()}")
        print(f"  Machines: {', '.join(cfg['machines'])}")
        print(f"{'─' * 50}")

        for machine_id in cfg["machines"]:
            sim = SensorSimulator(domain, machine_id)

            # Normal readings — 1000 per machine
            normal = sim.generate_batch(1000)
            all_normal.extend(normal)
            print(f"  ✓ {machine_id}: {len(normal)} normal readings generated")

            # Fault readings — 200 per machine (inject fault from the start)
            sim.reset()
            sim.inject_fault()
            fault = sim.generate_batch(200)
            all_fault.extend(fault)
            print(f"  ✓ {machine_id}: {len(fault)} fault readings generated")

    return all_normal, all_fault


def main():
    print("=" * 60)
    print("  PredictaGuard 2.0 — Model Training")
    print("=" * 60)

    normal_readings, fault_readings = generate_data()

    print(f"\n  Total normal readings: {len(normal_readings)}")
    print(f"  Total fault readings:  {len(fault_readings)}")

    # ── Train Isolation Forest ────────────────────────────────────────
    print(f"\n{'─' * 50}")
    print("  Training Isolation Forest (anomaly detection)...")
    anomaly_detector.train(normal_readings, save=True)
    print("  ✓ Isolation Forest trained and saved.")

    # ── Train Random Forest ───────────────────────────────────────────
    print(f"\n{'─' * 50}")
    print("  Training Random Forest (failure prediction)...")
    failure_predictor.train(normal_readings, fault_readings, save=True)
    print("  ✓ Random Forest trained and saved.")

    print(f"\n{'=' * 60}")
    print("  Training complete. Models saved to backend/ml/saved_models/")
    print("=" * 60)


if __name__ == "__main__":
    main()
