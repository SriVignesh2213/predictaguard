"""
PredictaGuard 2.0 — Pandas feature-engineering pipeline

Accepts list of raw reading dicts, returns a feature-enriched DataFrame.
"""
import pandas as pd
import numpy as np


# Sensor columns that represent vibration (used for peak-to-peak amplitude)
_VIBRATION_COLS = {
    "feed_vibration", "spindle_vibration", "conveyor_vibration",
}

_ALL_SENSORS = [
    "spindle_temp", "feed_vibration", "hydraulic_pressure", "spindle_rpm", "drive_current", "die_wear_index",
    "bearing_temp", "spindle_vibration", "yarn_tension", "traveller_speed", "motor_current", "end_breakage_rate",
    "sealing_temp", "conveyor_vibration", "fill_pressure", "pack_speed", "servo_current", "reject_rate"
]


def preprocess(readings: list[dict], window: int = 10) -> pd.DataFrame:
    """
    Convert raw reading dicts into a feature-engineered DataFrame.

    Steps
    -----
    1. Flatten sensor sub-dict into top-level columns.
    2. Rolling mean and std (window=10) for every sensor column.
    3. First-order diff (rate of change) for every sensor column.
    4. Peak-to-peak amplitude for vibration-type columns.
    5. Min-Max normalisation on raw sensor columns.
    """
    if not readings:
        return pd.DataFrame()

    # ── 1. Flatten ────────────────────────────────────────────────────
    rows = []
    for r in readings:
        flat = {
            "machine_id": r["machine_id"],
            "domain": r["domain"],
            "timestamp": r["timestamp"],
        }
        flat.update(r["sensors"])
        rows.append(flat)

    df = pd.DataFrame(rows)
    
    # FORCE EXACT SCHEMA:
    # Fill missing domains with zeros so the model receives a fixed vector size
    for col in _ALL_SENSORS:
        if col not in df.columns:
            df[col] = 0.0

    sensor_cols = _ALL_SENSORS

    if df.empty or not sensor_cols:
        return df

    # ── 2. Rolling mean / std ─────────────────────────────────────────
    for col in sensor_cols:
        df[f"{col}_roll_mean"] = df[col].rolling(window=window, min_periods=1).mean()
        df[f"{col}_roll_std"] = df[col].rolling(window=window, min_periods=1).std().fillna(0)

    # ── 3. First-order diff ───────────────────────────────────────────
    for col in sensor_cols:
        df[f"{col}_diff"] = df[col].diff().fillna(0)

    # ── 4. Peak-to-peak amplitude for vibration columns ───────────────
    vib_cols = [c for c in sensor_cols if c in _VIBRATION_COLS]
    for col in vib_cols:
        df[f"{col}_p2p"] = (
            df[col].rolling(window=window, min_periods=1).max()
            - df[col].rolling(window=window, min_periods=1).min()
        )

    # ── 5. Min-Max normalisation on raw sensor columns ────────────────
    # Removed: normalizing per-batch bounds the signal strictly between 0 and 1,
    # destroying the magnitude differences (e.g. baseline noise vs. huge failure spike 
    # would both look like [0..1] range to the model constraint). Tree models handle raw.

    return df


def extract_feature_vector(df: pd.DataFrame) -> np.ndarray:
    """
    Extract numeric feature columns from a preprocessed DataFrame,
    suitable for ML model input.  Drops metadata columns.
    """
    drop_cols = {"machine_id", "domain", "timestamp"}
    feature_cols = [c for c in df.columns if c not in drop_cols]
    
    # Sort columns alphabetically to guarantee deterministic ordering
    feature_cols.sort()

    return df[feature_cols].values.astype(np.float64)
