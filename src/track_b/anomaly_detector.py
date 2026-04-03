# src/track_b/anomaly_detector.py

from pathlib import Path
import pandas as pd
import uuid


# === PATHS ===

SNAPSHOT_PATH = Path("data/snapshots/snapshots.parquet")
EVENTS_PATH = Path("data/events/events.parquet")


# === CONFIG ===

PROB_JUMP_THRESHOLD = 0.05          # 5% probability move
OVERCONFIDENCE_PROB = 0.85
LATE_UNCERTAINTY_PROB = 0.60


# === LOAD SNAPSHOTS ===

def load_snapshots() -> pd.DataFrame:
    if not SNAPSHOT_PATH.exists():
        raise FileNotFoundError(f"SNAPSHOT ERROR: file not found → {SNAPSHOT_PATH}")

    df = pd.read_parquet(SNAPSHOT_PATH)

    # === DEFENSIVE SCHEMA CHECK ===
    required_cols = ["market_id", "timestamp_utc", "price", "volume"]

    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"SNAPSHOT ERROR: Missing required column: {col}")

    if len(df) == 0:
        raise ValueError("SNAPSHOT ERROR: empty dataset")

    return df


# === PREPARE TIME SERIES ===

def prepare_timeseries(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)

    df = df.sort_values(["market_id", "timestamp_utc"])

    return df


# === COMPUTE FEATURES ===

def compute_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # === IMPLIED PROBABILITY ===
    if "price_yes" in df.columns:
        df["prob_yes"] = df["price_yes"]
    else:
        df["prob_yes"] = df["price"]

    # === PREVIOUS PROBABILITY ===
    df["prob_prev"] = df.groupby("market_id")["prob_yes"].shift(1)

    # === DELTA ===
    df["delta_prob"] = df["prob_yes"] - df["prob_prev"]

    return df


# === DETECT EVENTS ===

def detect_events(df: pd.DataFrame) -> pd.DataFrame:
    events = []

    for _, row in df.iterrows():

        # skip first rows without history
        if pd.isna(row["delta_prob"]):
            continue

        event_type = None

        # === 1. PROBABILITY JUMP ===
        if abs(row["delta_prob"]) > PROB_JUMP_THRESHOLD:
            event_type = "prob_jump"

        # === 2. OVERCONFIDENCE ===
        elif row["prob_yes"] > OVERCONFIDENCE_PROB:
            event_type = "overconfidence"

        # === 3. LOW CONFIDENCE ===
        elif row["prob_yes"] < LATE_UNCERTAINTY_PROB:
            event_type = "low_confidence"

        if event_type:
            events.append({
                "event_id": str(uuid.uuid4()),
                "event_type": event_type,
                "market_id": row["market_id"],
                "timestamp_utc": row["timestamp_utc"],
                "prob_yes": row["prob_yes"],
                "delta_prob": row["delta_prob"],
                "direction": "UP" if row["delta_prob"] > 0 else "DOWN"
            })

    return pd.DataFrame(events)


# === APPEND EVENTS ===

def append_events(df: pd.DataFrame):
    EVENTS_PATH.parent.mkdir(parents=True, exist_ok=True)

    if EVENTS_PATH.exists():
        existing = pd.read_parquet(EVENTS_PATH)
        combined = pd.concat([existing, df], ignore_index=True)
    else:
        combined = df

    combined.to_parquet(EVENTS_PATH, index=False)


# === MAIN ===

def run_event_detection():
    print("EVENT: loading snapshots...")
    df = load_snapshots()

    print("EVENT: preparing timeseries...")
    df = prepare_timeseries(df)

    print("EVENT: computing features...")
    df = compute_features(df)

    print("EVENT: detecting probability events...")
    events = detect_events(df)

    print(f"EVENT: found {len(events)} events")

    if len(events) == 0:
        print("EVENT: no events detected")
        return

    print("EVENT: saving...")
    append_events(events)

    print("EVENT: done.")