from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

MARKETS_CSV_PATH = RAW_DIR / "markets" / "markets_raw.csv"
SNAPSHOTS_CSV_PATH = RAW_DIR / "snapshots" / "snapshots_raw.csv"

GAMMA_BASE_URL = "https://gamma-api.polymarket.com"
MARKETS_ENDPOINT = "/markets"

REQUEST_TIMEOUT_SEC = 20
PAGE_LIMIT = 100
DEFAULT_MAX_MARKETS = 1000
DEFAULT_SNAPSHOT_INTERVAL_SEC = 60

MARKETS_FIELDNAMES = [
    "discovered_at_utc",
    "market_id",
    "question",
    "category",
    "resolution_time",
    "status",
    "created_time",
]

SNAPSHOT_FIELDNAMES = [
    "timestamp_utc",
    "market_id",
    "price",
]