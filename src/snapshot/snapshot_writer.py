# src/snapshot/snapshot_writer.py

from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import numpy as np


# === PATHS ===

PREPARED_PATH = Path("data/prepared/markets_prepared.csv")
SNAPSHOT_PATH = Path("data/snapshots/snapshots.parquet")


# === CONFIG ===

USE_FAKE_DATA = True


# === LOAD MARKETS ===

def load_markets() -> pd.DataFrame:
    return pd.read_csv(PREPARED_PATH)


# === LOAD PREVIOUS SNAPSHOT ===

def load_previous_snapshot() -> pd.DataFrame | None:
    if not SNAPSHOT_PATH.exists():
        return None

    df = pd.read_parquet(SNAPSHOT_PATH)

    if df.empty:
        return None

    df["timestamp_utc"] = pd.to_datetime(df["timestamp_utc"], utc=True)

    latest = (
        df.sort_values("timestamp_utc")
        .groupby("market_id")
        .tail(1)
    )

    return latest[["market_id", "price"]]


# === FETCH MARKET STATE ===

def fetch_market_state(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if USE_FAKE_DATA:
        prev = load_previous_snapshot()

        if prev is not None:
            # merge → prev price kommt als "price_y"
            df = df.merge(prev, on="market_id", how="left", suffixes=("", "_prev"))

            # sicherstellen dass price_prev existiert
            if "price_prev" not in df.columns:
                df["price_prev"] = np.nan

            # 🔥 FIX: fillna korrekt (kein ndarray direkt!)
            mask = df["price_prev"].isna()
            df.loc[mask, "price_prev"] = np.random.uniform(0.4, 0.6, size=mask.sum())

            # random walk
            noise = np.random.uniform(-0.02, 0.02, size=len(df))
            df["price"] = (df["price_prev"] + noise).clip(0.01, 0.99)

            df.drop(columns=["price_prev"], inplace=True)

        else:
            # erster run
            df["price"] = np.random.uniform(0.4, 0.6, size=len(df))

        df["volume"] = np.random.randint(100, 10000, size=len(df))
        df["spread"] = np.random.uniform(0.01, 0.1, size=len(df))

    else:
        raise NotImplementedError("Real API not implemented yet")

    return df


# === ADD TIMESTAMP ===

def add_timestamp(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    timestamp = datetime.now(timezone.utc).isoformat()
    df["timestamp_utc"] = timestamp

    return df


# === BUILD SNAPSHOT ===

def build_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "market_id",
        "timestamp_utc",
        "price",
        "volume",
        "spread"
    ]

    cols = [c for c in cols if c in df.columns]

    return df[cols].copy()


# === APPEND SNAPSHOT ===

def append_snapshot(df: pd.DataFrame):
    SNAPSHOT_PATH.parent.mkdir(parents=True, exist_ok=True)

    if SNAPSHOT_PATH.exists():
        existing = pd.read_parquet(SNAPSHOT_PATH)
        combined = pd.concat([existing, df], ignore_index=True)
    else:
        combined = df

    combined.to_parquet(SNAPSHOT_PATH, index=False)


# === MAIN ===

def run_snapshot():
    print("SNAPSHOT: loading markets...")
    df = load_markets()

    print("SNAPSHOT: fetching market state...")
    df = fetch_market_state(df)

    print("SNAPSHOT: adding timestamp...")
    df = add_timestamp(df)

    print("SNAPSHOT: building snapshot...")
    snapshot_df = build_snapshot(df)

    print(f"SNAPSHOT: writing {len(snapshot_df)} rows...")
    append_snapshot(snapshot_df)

    print("SNAPSHOT: done.")