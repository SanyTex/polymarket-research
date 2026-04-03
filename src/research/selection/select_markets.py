# src/select/select_markets.py

from pathlib import Path
import pandas as pd


INPUT_PATH = Path("data/prepared/markets_prepared.csv")

OUTPUT_TRACK_A = Path("data/selected/track_a.csv")
OUTPUT_TRACK_B = Path("data/selected/track_b.csv")


# === KANON: STRATEGIC TRACK DEFINITION ===

TRACK_A_CATEGORIES = {
    "weather",
    "crypto",
    "finance",
}


# === LOAD ===

def load_prepared() -> pd.DataFrame:
    return pd.read_csv(INPUT_PATH)


# === ASSIGN TRACKS (KANON) ===

def assign_tracks(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["track_final"] = df["category_v2"].apply(
        lambda c: "A" if c in TRACK_A_CATEGORIES else "B"
    )

    return df


# === SPLIT ===

def split_tracks(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    track_a = df[df["track_final"] == "A"]
    track_b = df[df["track_final"] == "B"]

    return track_a, track_b


# === SAVE ===

def save_tracks(track_a: pd.DataFrame, track_b: pd.DataFrame):
    OUTPUT_TRACK_A.parent.mkdir(parents=True, exist_ok=True)

    track_a.to_csv(OUTPUT_TRACK_A, index=False)
    track_b.to_csv(OUTPUT_TRACK_B, index=False)


# === RUN ===

def run_select():
    print("SELECT: loading prepared data...")
    df = load_prepared()

    print("SELECT: assigning tracks (KANON)...")
    df = assign_tracks(df)

    print("SELECT: splitting tracks...")
    track_a, track_b = split_tracks(df)

    print("SELECT: saving outputs...")
    save_tracks(track_a, track_b)

    print("SELECT: done.")
    print("TRACK A:", len(track_a))
    print("TRACK B:", len(track_b))
    print("OUTPUT A:", OUTPUT_TRACK_A)
    print("OUTPUT B:", OUTPUT_TRACK_B)