from pathlib import Path
import pandas as pd


EVENTS_PATH = Path("data/events/events.parquet")
SNAPSHOT_PATH = Path("data/snapshots/snapshots.parquet")
OUTCOME_PATH = Path("data/outcomes/outcomes.parquet")

LOOKAHEAD_STEPS = 1


def load_events() -> pd.DataFrame:
    df = pd.read_parquet(EVENTS_PATH)
    df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True, errors="coerce")
    return df


def load_snapshots() -> pd.DataFrame:
    df = pd.read_parquet(SNAPSHOT_PATH)
    df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True, errors="coerce")
    return df


def prepare_snapshots(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values(["market_id", "timestamp_utc"]).reset_index(drop=True)

    # exakte Reihenfolge pro Markt
    df["snapshot_idx"] = df.groupby("market_id").cumcount()

    return df


def dedupe_events(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    keep_cols = [
        "event_id",
        "market_id",
        "timestamp_utc",
        "price",
        "price_change",
        "volume",
        "volume_ratio",
        "direction",
    ]
    keep_cols = [c for c in keep_cols if c in df.columns]
    df = df[keep_cols].dropna(subset=["market_id", "timestamp_utc"])

    # doppelte Events auf gleichem Markt/Zeitpunkt/Richtung zusammenziehen
    dedupe_keys = ["market_id", "timestamp_utc"]
    if "direction" in df.columns:
        dedupe_keys.append("direction")

    df = df.sort_values(dedupe_keys).drop_duplicates(subset=dedupe_keys, keep="first")
    return df


def compute_outcomes(events: pd.DataFrame, snapshots: pd.DataFrame) -> pd.DataFrame:
    # Event -> exakten Snapshot matchen
    event_map = events.merge(
        snapshots[["market_id", "timestamp_utc", "snapshot_idx", "price"]].rename(
            columns={"price": "entry_price_snapshot"}
        ),
        on=["market_id", "timestamp_utc"],
        how="left",
    )

    event_map = event_map.dropna(subset=["snapshot_idx"]).copy()
    if event_map.empty:
        return pd.DataFrame()

    event_map["snapshot_idx"] = event_map["snapshot_idx"].astype(int)
    event_map["target_snapshot_idx"] = event_map["snapshot_idx"] + LOOKAHEAD_STEPS

    # Ziel-Snapshot holen
    future = event_map.merge(
        snapshots[["market_id", "snapshot_idx", "timestamp_utc", "price"]].rename(
            columns={
                "snapshot_idx": "target_snapshot_idx",
                "timestamp_utc": "future_timestamp_utc",
                "price": "future_price",
            }
        ),
        on=["market_id", "target_snapshot_idx"],
        how="left",
    )

    future = future.dropna(subset=["future_price"]).copy()
    if future.empty:
        return pd.DataFrame()

    # entry_price priorisieren: Event-Preis, sonst Snapshot-Preis
    if "price" in future.columns:
        future["entry_price"] = future["price"]
    else:
        future["entry_price"] = future["entry_price_snapshot"]

    future["price_change"] = future["future_price"] - future["entry_price"]

    result_cols = [
        "event_id",
        "market_id",
        "timestamp_utc",
        "entry_price",
        "future_timestamp_utc",
        "future_price",
        "price_change",
    ]
    result_cols = [c for c in result_cols if c in future.columns]

    out = future[result_cols].copy()

    # gleiches Outcome nicht mehrfach anhängen
    out = out.drop_duplicates(subset=["event_id"], keep="first")
    return out


def append_outcomes(df: pd.DataFrame):
    OUTCOME_PATH.parent.mkdir(parents=True, exist_ok=True)

    if OUTCOME_PATH.exists():
        existing = pd.read_parquet(OUTCOME_PATH)
        combined = pd.concat([existing, df], ignore_index=True)
        combined = combined.drop_duplicates(subset=["event_id"], keep="first")
    else:
        combined = df

    combined.to_parquet(OUTCOME_PATH, index=False)


def run_outcome_tracking():
    print("OUTCOME: loading events...")
    events = load_events()

    if events.empty:
        print("OUTCOME: no events found")
        return

    print("OUTCOME: deduping events...")
    events = dedupe_events(events)

    print("OUTCOME: loading snapshots...")
    snapshots = load_snapshots()

    print("OUTCOME: preparing snapshots...")
    snapshots = prepare_snapshots(snapshots)

    print("OUTCOME: computing outcomes...")
    outcomes = compute_outcomes(events, snapshots)

    print(f"OUTCOME: computed {len(outcomes)} rows")

    if outcomes.empty:
        print("OUTCOME: no valid outcomes yet")
        return

    print("OUTCOME: saving...")
    append_outcomes(outcomes)

    print("OUTCOME: done.")
