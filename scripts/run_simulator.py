"""
PredictaGuard 2.0 — Simulator Script

Sends readings for all 3 machines in selected domain every 1 second.
After 30 seconds, injects fault into the second machine.
Every 15 readings, runs /predict/failure for all machines.
If failure_prob >= 0.70, auto-triggers alerts and schedules maintenance.
"""
import sys
import os
import time
import argparse

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import httpx
from backend.ml.sensor_simulator import SensorSimulator, DOMAIN_CONFIG

API_BASE = "http://localhost:8000"


def print_progress_bar(machine_id: str, failure_prob: float, width: int = 30):
    filled = int(width * failure_prob)
    bar = "█" * filled + "░" * (width - filled)
    color = ""
    if failure_prob >= 0.75:
        color = "\033[91m"  # red
    elif failure_prob >= 0.50:
        color = "\033[93m"  # yellow
    elif failure_prob >= 0.30:
        color = "\033[33m"  # orange-ish
    else:
        color = "\033[92m"  # green
    reset = "\033[0m"
    print(f"  {color}{machine_id:<25s} [{bar}] {failure_prob * 100:6.2f}%{reset}")


def main():
    parser = argparse.ArgumentParser(description="PredictaGuard 2.0 Simulator")
    parser.add_argument("--domain", type=str, default="all",
                        choices=["screw", "spinning", "pharma", "all"],
                        help="Industrial domain to simulate")
    args = parser.parse_args()

    if args.domain == "all":
        active_domains = list(DOMAIN_CONFIG.keys())
    else:
        active_domains = [args.domain]

    print("=" * 60)
    print(f"  PredictaGuard 2.0 — Simulator")
    print(f"  Domains : {', '.join(active_domains).upper()}")
    print("=" * 60)

    # Create simulators for each machine
    simulators = {}
    for dom in active_domains:
        for mid in DOMAIN_CONFIG[dom]["machines"]:
            simulators[mid] = SensorSimulator(dom, mid)

    reading_count = 0
    fault_injected = False
    client = httpx.Client(timeout=10.0)
    import random

    try:
        while True:
            reading_count += 1

            # Inject fault into second machine of each domain after 30 seconds
            if reading_count == 30 and not fault_injected:
                for dom in active_domains:
                    fault_machine = DOMAIN_CONFIG[dom]["machines"][1]
                    simulators[fault_machine].inject_fault()
                    # EMERGENCY DEMO ACCELERATION: Jump degradation straight to 60%
                    simulators[fault_machine].degradation = 0.60
                    print(f"\n  ⚠  EMERGENCY FAULT INJECTED into {fault_machine} at reading #{reading_count}")
                fault_injected = True
                print()

            # Send readings for all machines
            for dom in active_domains:
                for mid in DOMAIN_CONFIG[dom]["machines"]:
                    reading = simulators[mid].generate_reading()
                    
                    # Random anomaly injection for visual spikes on dashboard (3% chance)
                    if random.random() < 0.03:
                        sensor_keys = list(reading["sensors"].keys())
                        if sensor_keys:
                            key = random.choice(sensor_keys)
                            direction = 1 if random.random() > 0.5 else -1
                            reading["sensors"][key] *= (1.0 + direction * 0.40)

                    try:
                        client.post(f"{API_BASE}/sensors/reading", json=reading)
                    except Exception:
                        pass  # Fail gracefully if backend is restarting

            # Every 15 readings, run failure prediction
            if reading_count % 15 == 0:
                print(f"\n  ── Reading #{reading_count} — Failure Predictions ──")
                for dom in active_domains:
                    for mid in DOMAIN_CONFIG[dom]["machines"]:
                        try:
                            resp = client.get(f"{API_BASE}/predict/failure/{mid}")
                            data = resp.json()
                            failure_prob = data.get("failure_prob", 0.0)
                            risk_level = data.get("risk_level", "LOW")
                            rul_hours = data.get("rul_hours", 999.0)

                            print_progress_bar(mid, failure_prob)

                            # Auto-trigger alert if threshold crossed
                            if failure_prob >= 0.70:
                                print(f"  🚨 {mid}: ALERT TRIGGERED (prob={failure_prob:.2%}, risk={risk_level})")
                                try:
                                    client.post(f"{API_BASE}/alerts/trigger/{mid}",
                                                json={"domain": dom,
                                                      "failure_prob": failure_prob,
                                                      "rul_hours": rul_hours,
                                                      "risk_level": risk_level})
                                except Exception:
                                    pass
                                try:
                                    client.post(f"{API_BASE}/maintenance/schedule/{mid}",
                                                json={"priority": 1,
                                                      "notes": f"Auto-scheduled: {risk_level} risk, failure_prob={failure_prob:.2%}",
                                                      "domain": dom})
                                except Exception:
                                    pass
                        except Exception as e:
                            pass
                print()

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n  Simulator stopped.")
    finally:
        client.close()


if __name__ == "__main__":
    main()
