# Market-Data Alert Service (IHSG Alert Bot)

[![tests](https://github.com/iramadhanil/market-data-alert-service/actions/workflows/tests.yml/badge.svg)](https://github.com/iramadhanil/market-data-alert-service/actions/workflows/tests.yml)

A Python bot that scans Indonesian stocks during trading hours, looks for breakout patterns that come with unusual volume, and sends the result to Telegram. I built it in April 2026 and ran it pro bono for about 12 active users on a Linux VPS as a systemd service.

I uploaded it in October 2026 from my local copy of the project. `history/` keeps the installer script of every version. The root folder is the version I ran (v6) plus the fixes listed under December 2026 below.

## What it does

1. **Builds the stock list.** About 600 stocks in the Indonesia Sharia Stock Index (ISSI), fetched from Kontan.co.id, cached for 24 hours, with a static fallback list of 449.
2. **Pulls market data.** Quotes and daily bars from the iTick REST API, with Yahoo Finance (`yfinance`) as a fallback.
3. **Scans in a loop.** During Indonesia Stock Exchange hours (weekdays 09:00 to 11:30 and 13:30 to 15:00 Jakarta time) it goes through the whole list in batches of 20, waits two minutes and starts again. Rate limiting alone makes one pass over 600 stocks take about two minutes, so a stock is checked every few minutes, not in real time.
4. **Checks five patterns.**
   - Volume breakout: close at least 3% above the 5-day moving average
   - Flag or pennant breakout after a pole of 5% or more
   - RSI(6) bounce from oversold
   - Breakaway or runaway gap
   - Runaway bar with a range at least twice the normal range
5. **Alerts only on volume.** A stock is sent as an alert when at least one pattern fires and today's volume is at least twice its 20-day average. Each alert gets a 0 to 100 strength score from the pattern, the volume ratio, the distance from the day's high and indicator agreement (RSI, Bollinger Bands, MACD, Stochastic, VWAP). A ticker is not repeated within 30 minutes.
6. **Talks through Telegram.** Commands: `/start`, `/stop`, `/scan`, `/movers`, `/status`, `/detail`, `/help`. Messages are in Indonesian.

The bot only produces signals. It never places orders, and nothing here is investment advice.

## Files

| File | Purpose |
|---|---|
| `main.py` | Entry point: loads the stock list and starts the Telegram bot |
| `config.py` | Thresholds and settings, secrets read from `.env` |
| `issi_loader.py`, `issi_static.txt` | Fetches and caches the ISSI stock list; the text file is the fallback |
| `data_fetcher.py` | iTick and Yahoo Finance data sources |
| `screener.py` | Pattern detection and alert scoring |
| `indicators.py` | RSI, Bollinger Bands, MACD, Stochastic, VWAP |
| `telegram_bot.py` | Telegram commands, market-hours loop and message format. Answers only the chat set in `.env` |
| `deploy_vps.sh` | Sets up a Ubuntu/Debian VPS: virtual environment, `.env`, systemd service with automatic restart |
| `start_bot.bat`, `start_bot_hidden.vbs` | Start the bot on Windows (the hidden version is used for auto-start) |
| `history/` | Installer scripts for v1 to v6 (each one writes the bot files for that version) |

## Version history (April 2026)

| Version | Script | Main change |
|---|---|---|
| v1 | `create_bot.py` | First version: generates the config, indicators, data fetcher, screener and Telegram bot |
| v1 fix | `create_bot_fix.py` | Jakarta time zone, watchlist display, extra data source |
| v2 | `upgrade_v2.py` | iTick API for live Indonesian market data, auto-start on Windows boot |
| v3 | `upgrade_v3.py` | Four detection patterns (breakout, gap, flag, runaway) and a cleaner Telegram message |
| v4 | `upgrade_v4.py` | Automatic push alerts, top gainers and losers, detailed output per pattern, ready for a VPS |
| v5 | `upgrade_v5.py` | Scans the whole exchange (800+ stocks) in batches instead of a 40-stock watchlist |
| v6 | `upgrade_v6.py` | Stock list switched to the ISSI sharia index (about 600 stocks), fetched automatically with a fallback |

### December 2026 fixes

Found while reviewing the code and adding tests:

- Alert messages left out the numbers behind three of the patterns, because v5 renamed the patterns and the message code still used the old names.
- MACD was never calculated: it needs 35 daily bars and the bot asked for 30.
- Today's unfinished bar was counted twice, which lowered the volume ratio and stopped the gap pattern from ever firing.
- The full exchange list could replace the sharia list at start-up, and the static fallback pointed at a setting that no longer existed.
- A scan blocked the bot, so `/stop` had to wait for it. Scans now run in a thread.
- Anyone who found the bot could give it commands. It now answers only the configured chat, and request URLs, which contain the bot token, stay out of the log.
- Only the first five alerts of a scan were sent. Now all of them are.
- Failed requests are logged instead of silently ignored, and the installer runs from the cloned folder with a private `.env`.

## Run it

Needs Python 3.10+.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in the bot token and chat ID; the iTick key is optional
python main.py
```

On an Ubuntu or Debian VPS, clone the repository and run `bash deploy_vps.sh`. It installs the dependencies, asks for the settings and registers the `ihsg-bot` systemd service, which restarts on failure and starts again after a reboot.

Tests use made-up price bars and need no network or API key: `pip install -r requirements-dev.txt`, then `pytest`.

## Limits

- The thresholds are rules of thumb and this repository has no backtest. The score ranks alerts and says nothing about returns.
- Requests run one after another. Parallel requests would shorten a scan, within the API's rate limit.
- Bot messages are in Indonesian.
- The scripts in `history/` are kept as they were and are not maintained.

MIT licence.

## 概要（日本語）

インドネシア株（シャリア適合銘柄 約600社）を取引時間中に繰り返しスキャンし、出来高を伴うブレイクアウトなどのパターンを検出してTelegramに通知するPythonボットです。2026年4月に作成し、約12名の利用者向けに無償で、LinuxのVPS上のsystemdサービスとして運用しました。シグナルの通知のみで、自動売買は行いません。
