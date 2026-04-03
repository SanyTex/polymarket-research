# src/select/refine_track_a.py

from pathlib import Path
import pandas as pd
import re


INPUT_PATH = Path("data/selected/track_a.csv")
OUTPUT_PATH = Path("data/selected/track_a_refined.csv")


def has_clear_date(q: str) -> bool:
    return bool(re.search(r'\b(20\d{2})\b', q))


def has_numeric_threshold(q: str) -> bool:
    return bool(re.search(r'\$[\d,.]+|\d+%', q))


def is_comparison(q: str) -> bool:
    patterns = [
        r'\bbest\b',
        r'\bfirst\b',
        r'\bhigher than\b',
        r'\blower than\b',
        r'\bor\b.+\bor\b',
    ]
    return any(re.search(p, q) for p in patterns)


def is_vague(q: str) -> bool:
    patterns = [
        r'\brecession\b',
        r'\bdollarize\b',
        r'\bbefore gta vi\b',
    ]
    return any(re.search(p, q) for p in patterns)


def refine(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["has_date"] = df["question"].apply(has_clear_date)
    df["has_threshold"] = df["question"].apply(has_numeric_threshold)
    df["is_comparison"] = df["question"].apply(is_comparison)
    df["is_vague"] = df["question"].apply(is_vague)

    # 🔥 HARD FILTER
    df = df[df["has_date"] == True]
    df = df[df["has_threshold"] == True]
    df = df[df["is_comparison"] == False]
    df = df[df["is_vague"] == False]

    return df


def run_refine():
    print("REFINE: loading track A...")
    df = pd.read_csv(INPUT_PATH)

    print("REFINE: applying filters...")
    df = refine(df)

    print("REFINE: saving...")
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)

    print("REFINE: done.")
    print("FINAL COUNT:", len(df))
    print("OUTPUT:", OUTPUT_PATH)