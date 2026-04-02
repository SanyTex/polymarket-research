import csv
from pathlib import Path

INPUT_PATH = Path("data/raw/markets/markets_raw.csv")
OUTPUT_PATH = Path("data/processed/markets_coarse.csv")


def classify_coarse(question: str) -> str:
    q = question.lower()

    # esports detection (sehr spezifisch)
    esports_keywords = [
        "map 1", "map 2", "kills", "rounds", "bo3", "bo5",
        "cs2", "valorant", "dota", "league of legends"
    ]

    for k in esports_keywords:
        if k in q:
            return "esports"

    # sports detection (klassische sport teams / leagues)
    sports_keywords = [
        "nba", "nhl", "mlb", "nfl", "champions league",
        "win the", "finals", "stanley cup", "super bowl",
        "team", "vs", "match", "game"
    ]

    for k in sports_keywords:
        if k in q:
            return "sports"

    return "non_sports"


def run():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(INPUT_PATH, "r", encoding="utf-8") as f_in, \
         open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f_out:

        reader = csv.DictReader(f_in)

        fieldnames = reader.fieldnames + ["coarse_domain"]
        writer = csv.DictWriter(f_out, fieldnames=fieldnames)

        writer.writeheader()

        for row in reader:
            question = row.get("question", "")
            row["coarse_domain"] = classify_coarse(question)
            writer.writerow(row)

    print("DONE →", OUTPUT_PATH)


if __name__ == "__main__":
    run()