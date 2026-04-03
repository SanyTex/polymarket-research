import csv
import re
from pathlib import Path


INPUT_PATH = Path("data/processed/markets_non_sports.csv")
OUTPUT_PATH = Path("data/processed/markets_track_a_candidates.csv")


def normalize_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = text.replace("’", "'").replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text


def contains_any(text: str, keywords: list[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def is_candidate(q: str) -> bool:
    weather_keywords = [
        "temperature", "temp", "rain", "snow",
        "precipitation", "wind", "weather"
    ]

    numeric_keywords = [
        "above", "below", "over", "under",
        "%", "greater than", "less than"
    ]

    data_keywords = [
        "cpi", "inflation", "rate", "gdp", "unemployment"
    ]

    return (
        contains_any(q, weather_keywords)
        or contains_any(q, numeric_keywords)
        or contains_any(q, data_keywords)
    )


def is_excluded(q: str) -> bool:
    sports_keywords = [
        "vs", "match", "game", "team"
    ]

    politics_keywords = [
        "election", "win", "president",
        "nominee", "approval", "debate"
    ]

    crypto_keywords = [
        "btc", "eth", "bitcoin", "price of"
    ]

    return (
        contains_any(q, sports_keywords)
        or contains_any(q, politics_keywords)
        or contains_any(q, crypto_keywords)
    )


def main():
    total = 0
    kept = 0

    with INPUT_PATH.open("r", encoding="utf-8") as f_in, \
         OUTPUT_PATH.open("w", encoding="utf-8", newline="") as f_out:

        reader = csv.DictReader(f_in)
        fieldnames = [
            "market_id",
            "question",
            "category",
            "resolution_time"
        ]
        writer = csv.DictWriter(f_out, fieldnames=fieldnames)
        writer.writeheader()

        for row in reader:
            total += 1

            q = normalize_text(row.get("question", ""))

            if is_candidate(q) and not is_excluded(q):
                kept += 1
                writer.writerow({
                    "market_id": row.get("market_id"),
                    "question": row.get("question"),
                    "category": row.get("category"),
                    "resolution_time": row.get("resolution_time"),
                })

    pct = (kept / total * 100) if total > 0 else 0

    print(f"total rows: {total}")
    print(f"kept rows: {kept}")
    print(f"kept %: {pct:.2f}%")


if __name__ == "__main__":
    main()