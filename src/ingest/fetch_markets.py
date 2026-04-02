import time
import requests
import urllib3

from core.config import (
    GAMMA_BASE_URL,
    MARKETS_ENDPOINT,
    PAGE_LIMIT,
)
from core.utils import now_utc_iso, safe_str

# Disable SSL warnings (MVP only)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def http_get_json(url, params, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.get(
                url,
                params=params,
                timeout=60,
                verify=False
            )

            response.raise_for_status()

            return response.json()

        except Exception as e:
            print(f"[RETRY {attempt+1}/{max_retries}] ERROR:", e)
            time.sleep(2)

    return None  # FAIL SOFT


def fetch_markets(max_markets=1000):
    all_markets = []
    offset = 0
    seen_ids = set()

    while len(all_markets) < max_markets:
        params = {
            "active": "true",
            "closed": "false",
            "limit": PAGE_LIMIT,
            "offset": offset,
        }

        url = f"{GAMMA_BASE_URL}{MARKETS_ENDPOINT}"

        print(f"FETCH OFFSET {offset}")

        data = http_get_json(url, params)

        # FAIL SOFT → skip page
        if data is None:
            print(f"SKIP OFFSET {offset}")
            offset += PAGE_LIMIT
            continue

        if not isinstance(data, list) or len(data) == 0:
            print("NO MORE DATA")
            break

        for m in data:
            market_id = safe_str(
                m.get("id")
                or m.get("_id")
                or m.get("conditionId")
            )

            question = safe_str(m.get("question"))

            if not market_id or not question:
                continue

            # deduplicate
            if market_id in seen_ids:
                continue

            seen_ids.add(market_id)

            row = {
                "discovered_at_utc": now_utc_iso(),
                "market_id": market_id,
                "question": question,
                "category": safe_str(m.get("category")),
                "resolution_time": safe_str(
                    m.get("endDate") or m.get("resolutionDate")
                ),
                "status": "active",
                "created_time": safe_str(m.get("createdAt")),
            }

            all_markets.append(row)

            if len(all_markets) >= max_markets:
                break

        offset += PAGE_LIMIT

    print(f"TOTAL MARKETS COLLECTED: {len(all_markets)}")

    return all_markets