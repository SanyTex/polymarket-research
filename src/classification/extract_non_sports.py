import csv
from pathlib import Path

INPUT_PATH = Path("data/processed/markets_coarse.csv")
OUTPUT_PATH = Path("data/processed/markets_non_sports.csv")


def run():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(INPUT_PATH, "r", encoding="utf-8") as f_in, \
         open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f_out:

        reader = csv.DictReader(f_in)
        fieldnames = reader.fieldnames
        writer = csv.DictWriter(f_out, fieldnames=fieldnames)

        writer.writeheader()

        count = 0

        for row in reader:
            if row.get("coarse_domain") == "non_sports":
                writer.writerow(row)
                count += 1

    print("NON_SPORTS COUNT:", count)
    print("OUTPUT:", OUTPUT_PATH)


if __name__ == "__main__":
    run()