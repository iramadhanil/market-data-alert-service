"""Entry point: load the stock list and start the Telegram bot."""

import logging
import sys

from config import config
from data_fetcher import DataFetcher
from issi_loader import load_issi_list
from screener import ScreenerEngine
from telegram_bot import IHSGAlertBot


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)  # its request lines contain the bot token
    logger = logging.getLogger(__name__)

    missing = config.telegram.missing()
    if missing:
        logger.error(f"Set {' and '.join(missing)} in .env")
        sys.exit(1)

    config.datasource.watchlist = load_issi_list()
    logger.info(f"Stocks: {len(config.datasource.watchlist)}, pause: {config.datasource.scan_interval_seconds}s")
    IHSGAlertBot(ScreenerEngine(DataFetcher())).run()


if __name__ == "__main__":
    main()
