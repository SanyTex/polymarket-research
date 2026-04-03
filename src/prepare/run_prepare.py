from pathlib import Path
import pandas as pd

from src.prepare.classify_rules import classify_market


# === PATHS (EXPLIZIT, KEIN MAGIC) ===

INPUT_PATH = Path("data/raw/markets_raw.csv")
OUTPUT_PATH = Path("data/prepared/markets_prepared.csv")


# === STEP 1 — LOAD ===

def load_raw_markets() -> pd.DataFrame:
    df = pd.read_csv(INPUT_PATH)
    return df


# === STEP 2 — CLEAN ===

def clean_markets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["question"] = df["question"].astype(str).str.strip().str.lower()
    return df


# === STEP 3 — FILTER (KANON: coarse_domain) ===

def filter_markets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "coarse_domain" in df.columns:
        df = df[df["coarse_domain"] == "non_sports"]

    return df


# === STEP 4 — CLASSIFY (KANON) ===

def classify_markets(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    results = df["question"].apply(classify_market)

    df["category_v2"] = results.apply(lambda x: x[0])
    df["track_v2"] = results.apply(lambda x: x[1])
    df["filter_action"] = results.apply(lambda x: x[2])
    df["matched_rule"] = results.apply(lambda x: x[3])

    return df


# === STEP 5 — FINAL FILTER (KANON) ===

def apply_final_filter(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df[df["filter_action"] == "keep"]
    return df


# === STEP 6 — SAVE ===

def save_prepared(df: pd.DataFrame):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)


# === MAIN PIPELINE ===

def run_prepare():
    print("PREPARE: loading raw markets...")
    df = load_raw_markets()

    print("PREPARE: cleaning...")
    df = clean_markets(df)

    print("PREPARE: filtering (coarse)...")
    df = filter_markets(df)

    print("PREPARE: classifying (KANON)...")
    df = classify_markets(df)

    print("PREPARE: applying final filter...")
    df = apply_final_filter(df)

    print("PREPARE: saving...")
    save_prepared(df)

    print("PREPARE: done.")
    print("ROWS FINAL:", len(df))
    print("OUTPUT:", OUTPUT_PATH)