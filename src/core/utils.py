import csv
import json
from datetime import datetime, timezone
from pathlib import Path


def now_utc_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_parent_dir(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)


def ensure_csv_header(path: Path, fieldnames):
    ensure_parent_dir(path)

    if not path.exists() or path.stat().st_size == 0:
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()


def append_csv_rows(path: Path, fieldnames, rows):
    ensure_csv_header(path, fieldnames)

    if not rows:
        return 0

    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writerows(rows)

    return len(rows)


def read_csv_rows(path: Path):
    if not path.exists() or path.stat().st_size == 0:
        return []

    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def safe_str(value):
    if value is None:
        return ""
    return str(value).strip()


def safe_json_list(value):
    if value is None:
        return []

    if isinstance(value, list):
        return value

    if isinstance(value, str):
        value = value.strip()
        if not value:
            return []
        try:
            parsed = json.loads(value)
            if isinstance(parsed, list):
                return parsed
        except:
            return []

    return []