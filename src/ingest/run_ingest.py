import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from core.utils import now_utc_iso
from ingest.fetch_markets import fetch_markets
import csv


OUTPUT_PATH = Path("data/raw/markets/markets_raw.csv")


def write_markets_csv(markets):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "discovered_at_utc",
                "market_id",
                "question",
                "category",
                "resolution_time",
                "status",
                "created_time",
            ],
        )

        writer.writeheader()

        for row in markets:
            writer.writerow(row)


def run_ingest():
    print("=== INGEST START ===")

    ts = now_utc_iso()
    print("TIME:", ts)

    # bewusst hoch, aber Stop-Logic ist in fetch_markets
    markets = fetch_markets(50000)

    print("FETCHED:", len(markets))

    write_markets_csv(markets)

    print("WROTE CSV:", OUTPUT_PATH)
    print("=== INGEST DONE ===")


if __name__ == "__main__":
    run_ingest()