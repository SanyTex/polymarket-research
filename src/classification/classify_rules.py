import csv
import re
from pathlib import Path


INPUT_PATH = Path("data/processed/markets_non_sports.csv")
OUTPUT_PATH = Path("data/processed/markets_classified_rules.csv")


def normalize_text(text: str) -> str:
    text = (text or "").lower().strip()
    text = text.replace("’", "'").replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return text


def contains_any(text: str, keywords: list[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def is_sports_leak(q: str) -> bool:
    keywords = [
        "premier league",
        "champions league",
        "bundesliga",
        "la liga",
        "ligue 1",
        "serie a",
        "ucl",
        "nhl",
        "nba",
        "mlb",
        "nfl",
        "stanley cup",
        "super bowl",
        "top goal scorer",
        "golden boot",
        "relegated",
        "relegation",
        "finish in the top 4",
        "finish in 1st place",
        "finish in 2nd place",
        "finish in 3rd place",
        "finish in last place",
        "promoted",
        "promotion",
        "playoffs",
        "finals",
        "season",
        "match",
        "vs ",
        " team ",
        "goal scorer",
        "score a goal",
        "wins the league",
        "wins the cup",
    ]
    return contains_any(q, keywords)


def is_weather(q: str) -> bool:
    weather_keywords = [
        "temperature",
        "temp ",
        " temp",
        "°c",
        "°f",
        "degrees",
        "rain",
        "rainfall",
        "snow",
        "snowfall",
        "storm",
        "thunderstorm",
        "hurricane",
        "typhoon",
        "tornado",
        "wind speed",
        "windspeed",
        "precipitation",
        "heatwave",
        "cold wave",
        "weather",
        "record high",
        "record low",
    ]

    weather_blacklist = [
        "election",
        "president",
        "prime minister",
        "senate",
        "house",
        "congress",
        "government",
        "war",
        "ceasefire",
        "troops",
        "military",
        "ukraine",
        "russia",
        "china",
        "taiwan",
        "putin",
        "zelensky",
        "netanyahu",
        "trump",
        "biden",
        "macron",
        "starmer",
        "erdogan",
        "visit ",
        "meet ",
        "recognize ",
        "annex ",
        "peace deal",
        "tempo",
        "token",
        "crypto",
        "market",
        "ipo",
        "ai",
        "out as",
        "out by",
    ]

    if any(b in q for b in WEATHER_BLACKLIST):
        return False

    return True


def is_crypto(q: str) -> bool:
    keywords = [
        "bitcoin",
        " btc",
        "btc ",
        "ethereum",
        " eth",
        "eth ",
        "solana",
        " sol ",
        "sol ",
        "crypto",
        "token",
        "airdrop",
        "defi",
        "onchain",
        "on-chain",
        "metamask",
        "consensys",
        "hyperliquid",
        "fdv",
        "market cap",
        "marketcap",
        "ipo"  # only if tied to crypto firms below
    ]

    crypto_entities = [
        "meg aeth".replace(" ", ""),
        "megaeth",
        "opensea",
        "ink fdv",
        "metamask",
        "consensys",
        "hyperliquid",
        "eth etf",
        "bitcoin etf",
        "national bitcoin reserve",
    ]

    if contains_any(q, crypto_entities):
        return True

    if "ipo" in q and contains_any(q, ["consensys", "circle", "kraken", "opensea", "metamask"]):
        return True

    return contains_any(q, keywords)


def is_finance(q: str) -> bool:
    keywords = [
        "fed rate cut",
        "fed rate cuts",
        "rate cut",
        "rate cuts",
        "interest rate",
        "interest rates",
        "federal reserve",
        "fed ",
        " cpi",
        "cpi ",
        "inflation",
        "recession",
        "gdp",
        "unemployment",
        "treasury",
        "yield",
        "dollarize",
        "dollarization",
        "market cap on ipo day",
        "ipo day",
        "largest company in the world by market cap",
        "market cap be between",
        "market cap be less than",
        "market cap be greater",
    ]

    finance_blacklist = [
        "openai",
        "anthropic",
        "google",
        "microsoft",
        "apple",
        "tesla",
        "spacex",
        "starship",
        "rocket",
        "bitcoin",
        "ethereum",
        "megaeth",
        "opensea",
        "metamask",
        "consensys",
        "hyperliquid",
    ]

    if contains_any(q, finance_keywords := keywords):
        return True

    if "market cap" in q and not contains_any(q, finance_blacklist):
        return True

    return False


def is_ai_tech(q: str) -> bool:
    keywords = [
        "openai",
        "anthropic",
        "google",
        "deepseek",
        "mistral",
        "xai",
        "gpt",
        "agi",
        "ai model",
        "best ai model",
        "top ai model",
        "release optimus",
        "tesla release optimus",
        "apple release",
        "macbook",
        "tiktok acquire",
        "microsoft acquire tiktok",
        "market cap on ipo day",
        "openai ipo",
        "anthropic ipo",
        "discord ipo",
        "databricks ipo",
        "stripe ipo",
        "fannie mae ipo",
        "freddie mac ipo",
        "app lovin",
        "applovin",
    ]

    if contains_any(q, keywords):
        return True

    if "ipo" in q and contains_any(q, ["openai", "anthropic", "discord", "databricks", "stripe"]):
        return True

    if "market cap" in q and contains_any(q, ["openai", "anthropic", "discord", "databricks", "stripe", "microsoft", "apple", "google"]):
        return True

    return False


def is_space(q: str) -> bool:
    keywords = [
        "spacex",
        "starship",
        "superheavy",
        "booster",
        "nasa",
        "rocket",
        "launch",
        "splashdown",
        "mars",
        "moon",
        "satellite",
        "orbital",
        "space mission",
        "spacecraft",
    ]
    return contains_any(q, keywords)


def is_geopolitics(q: str) -> bool:
    keywords = [
        "invade",
        "invasion",
        "blockade",
        "ceasefire",
        "peace deal",
        "war",
        "military clash",
        "military",
        "troops",
        "nato",
        "article 5",
        "annex",
        "recognize palestine",
        "iranian regime",
        "leave nato",
        "country leave nato",
        "fight in ukraine",
        "russia",
        "ukraine",
        "china",
        "taiwan",
        "iran",
        "israel",
        "gaza",
        "palestine",
        "saudi arabia normalize",
        "nuclear deal",
        "crimean",
        "crimea",
        "russian sovereignty",
    ]
    return contains_any(q, keywords)


def is_politics(q: str) -> bool:
    keywords = [
        "election",
        "elections",
        "president",
        "prime minister",
        "senate",
        "house",
        "congress",
        "governor",
        "midterm",
        "nominee",
        "endorse",
        "impeach",
        "impeached",
        "resign",
        "pardon",
        "ballot",
        "parliamentary",
        "called by",
        "election held",
        "election called",
        "vote on secession",
        "presidential runoff",
        "control the senate",
        "control the house",
        "balance of power",
        "donald trump",
        "trump ",
        " biden",
        "bernie",
        "macron",
        "starmer",
        "gavin newsom",
        "mitch mcconnell",
        "lula",
        "bolsonaro",
        "sen ",
        "gov ",
        "visit ",
        "out as president",
        "out as prime minister",
        "step down from the senate",
    ]
    return contains_any(q, keywords)


def classify_market(question: str) -> tuple[str, str, str, str]:
    q = normalize_text(question)

    if is_sports_leak(q):
        return "other", "B", "drop", "sports_leak"

    if is_weather(q):
        return "weather", "A", "keep", "weather_strict"

    if is_crypto(q):
        return "crypto", "A", "keep", "crypto"

    if is_finance(q):
        return "finance", "A", "keep", "finance"

    if is_space(q):
        return "space", "B", "keep", "space"

    if is_ai_tech(q):
        return "ai_tech", "B", "keep", "ai_tech"

    if is_geopolitics(q):
        return "geopolitics", "B", "keep", "geopolitics"

    if is_politics(q):
        return "politics", "B", "keep", "politics"

    return "other", "B", "keep", "fallback_other"


def run():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(INPUT_PATH, "r", encoding="utf-8") as f_in, open(
        OUTPUT_PATH, "w", newline="", encoding="utf-8"
    ) as f_out:
        reader = csv.DictReader(f_in)

        fieldnames = list(reader.fieldnames) + [
            "category_v2",
            "track_v2",
            "filter_action",
            "matched_rule",
        ]

        writer = csv.DictWriter(f_out, fieldnames=fieldnames)
        writer.writeheader()

        total = 0
        kept = 0
        dropped = 0

        for row in reader:
            category, track, filter_action, matched_rule = classify_market(
                row.get("question", "")
            )

            row["category_v2"] = category
            row["track_v2"] = track
            row["filter_action"] = filter_action
            row["matched_rule"] = matched_rule

            writer.writerow(row)

            total += 1
            if filter_action == "keep":
                kept += 1
            else:
                dropped += 1

    print("CLASSIFIED TOTAL:", total)
    print("KEPT:", kept)
    print("DROPPED:", dropped)
    print("OUTPUT:", OUTPUT_PATH)


if __name__ == "__main__":
    run()