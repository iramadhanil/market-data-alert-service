"""Load the stocks of the Indonesia Sharia Stock Index (ISSI).

The list comes from Kontan.co.id and is cached for 24 hours. If the site cannot be read, a static list is used.
"""

import json
import logging
import re
from datetime import datetime, timedelta
from pathlib import Path

import requests

logger = logging.getLogger(__name__)

CACHE_FILE = Path(__file__).parent / "issi_cache.json"
CACHE_MAX_AGE_HOURS = 24
# Used when the site cannot be read. Source: IDX announcement Peng-00004/BEI.POP/01-2025 and Kontan.co.id
ISSI_STATIC_LIST = (Path(__file__).parent / "issi_static.txt").read_text(encoding="utf-8").split()


def fetch_issi_from_kontan() -> list[str]:
    """Scrape ISSI constituent list from Kontan.co.id"""
    try:
        logger.info("Fetching ISSI list from Kontan.co.id...")
        resp = requests.get(
            "https://www.kontan.co.id/indeks-issi",
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30,
        )
        if resp.status_code != 200:
            logger.warning(f"Kontan returned {resp.status_code}")
            return []

        html = resp.text
        tickers = list(dict.fromkeys(re.findall(r"<td>\s*([A-Z]{4})\s*</td>", html)))  # unique, order kept
        logger.info(f"Found {len(tickers)} ISSI stocks on Kontan")
        return tickers

    except requests.RequestException as e:
        logger.error(f"Failed to fetch from Kontan: {e}")
        return []


def load_issi_list() -> list[str]:
    """
    Load ISSI stock list with caching.
    1. Check cache (< 24h old)
    2. Fetch from Kontan
    3. Fallback to static list
    """
    # 1. Check cache
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE) as f:
                cache = json.load(f)
            cached_time = datetime.fromisoformat(cache.get("timestamp", "2000-01-01"))
            if datetime.now() - cached_time < timedelta(hours=CACHE_MAX_AGE_HOURS):
                tickers = cache.get("tickers", [])
                if len(tickers) > 100:
                    logger.info(f"ISSI cache hit: {len(tickers)} stocks")
                    return tickers
        except (OSError, ValueError, TypeError, AttributeError) as e:
            logger.warning(f"ISSI cache ignored: {e}")

    # 2. Fetch fresh
    tickers = fetch_issi_from_kontan()
    if len(tickers) > 100:
        # Save cache
        try:
            with open(CACHE_FILE, "w") as f:
                json.dump({"timestamp": datetime.now().isoformat(), "tickers": tickers}, f)
            logger.info(f"ISSI cache saved: {len(tickers)} stocks")
        except OSError as e:
            logger.warning(f"ISSI cache not saved: {e}")
        return tickers

    # 3. Fallback to static
    logger.info("Using static ISSI list (fallback)")
    return list(ISSI_STATIC_LIST)
