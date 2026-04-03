from __future__ import annotations

import re
from pathlib import Path
import pandas as pd


# ============================================================
# PATHS
# ============================================================

INPUT_PATH = Path("data/archive_processed/markets_classified_rules.csv")
OUTPUT_PATH = Path("data/processed/track_b_classified.csv")


# ============================================================
# HELPERS
# ============================================================

def normalize(text: str) -> str:
    text = (text or "").lower().strip()
    text = text.replace("’", "'").replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text


def match_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(p, text) for p in patterns)


def contains_any(text: str, keywords: list[str]) -> bool:
    return any(k in text for k in keywords)


# ============================================================
# REGEX / RULES (Claude basiert)
# ============================================================

# -------- B1 (VOLUME / FLOW) --------

B1_REGEX = [
    r"\bup or down\b.+\d{1,2}:\d{2}[ap]m",
    r"spread:\s+\w+\s+\(-?\d+\.?\d*\)",
]

B1_KEYWORDS = [
    "up or down",
    "spread",
    "win",
    "beat",
    "defeat",
]


# -------- B2 (EVENT) --------

B2_KEYWORDS = [
    "ceasefire", "invade", "invasion", "blockade",
    "annex", "strike iran", "strike lebanon",

    "out as president", "out as prime minister",
    "out as ceo", "resign", "impeach",

    "pardon", "endorsed by", "will endorse",
    "confirmed as", "sentencing", "sentenced",

    "top ai model", "best ai model", "release",
    "acquire tiktok", "flight test",

    "qualify for", "runoff", "first round",
    "election held", "election called",

    "meet with", "summit",

    "upper bound reach", "fed rate",
]


# -------- B3 (SLOW) --------

B3_REGEX = [
    r"\b(senate|house)\b.+\b(control|balance of power)\b",
    r"\bnominee for\b",
    r"\b(hottest|warmest|temperature ranking)\b",
    r"\bearthquake\b",
]

B3_KEYWORDS = [
    "seat", "seats",
]


# -------- B4 (NOISE) --------

B4_REGEX = [
    r"before gta vi",
    r"\b(jesus|christ|return|aliens|ufo|confirmed)\b",
    r"\bstrike \d+ countr",
    r"\bdllm\b",
    r"\bnext james bond\b",
    r"\bai-generated song\b",
    r"\bsecession\b",
]

B4_KEYWORDS = [
    "nuke", "nuclear", "ally",
]


# ============================================================
# CLASSIFIER
# ============================================================

def classify_market(row: pd.Series) -> str:
    q = normalize(row.get("question", ""))
    category = normalize(row.get("category_v2", ""))

    # -----------------------------
    # B4 — NOISE (FIRST, HARTE RULE)
    # -----------------------------
    if match_any(q, B4_REGEX):
        return "B4"

    if contains_any(q, B4_KEYWORDS):
        return "B4"

    # -----------------------------
    # B1 — FLOW
    # -----------------------------
    if match_any(q, B1_REGEX):
        return "B1"

    if contains_any(q, B1_KEYWORDS) and "up or down" in q:
        return "B1"

    # -----------------------------
    # B2 — EVENT
    # -----------------------------
    if contains_any(q, B2_KEYWORDS):
        return "B2"

    if category in ["geopolitics", "space"]:
        return "B2"

    # -----------------------------
    # B3 — SLOW
    # -----------------------------
    if match_any(q, B3_REGEX):
        return "B3"

    if contains_any(q, B3_KEYWORDS) and category == "politics":
        return "B3"

    # -----------------------------
    # DEFAULT FALLBACK
    # -----------------------------
    return "B4"


# ============================================================
# MAIN
# ============================================================

def run_track_b_classification():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"{INPUT_PATH} not found")

    df = pd.read_csv(INPUT_PATH)

    if "question" not in df.columns:
        raise ValueError("Missing column: question")

    df["track_b_category"] = df.apply(classify_market, axis=1)

    # optional: nur aktive Märkte
    if "status" in df.columns:
        df = df[df["status"] == "active"]

    df.to_csv(OUTPUT_PATH, index=False)

    print("=== TRACK B CLASSIFICATION DONE ===")
    print(df["track_b_category"].value_counts())
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    run_track_b_classification()