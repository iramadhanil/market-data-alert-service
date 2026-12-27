"""Pattern detection on made-up price bars. No network and no API key needed."""

from datetime import datetime

import pytest

from config import config
from data_fetcher import DataFetcher, StockSnapshot
from issi_loader import ISSI_STATIC_LIST
from screener import ScreenerEngine
from telegram_bot import AlertFormatter

FLAT = [{"open": 100, "high": 101, "low": 99, "close": 100, "volume": 1000}] * 40


class FakeFetcher:
    def __init__(self, bars, snapshot):
        self.bars, self.snapshot = bars, snapshot

    def fetch_historical(self, ticker, days):
        return self.bars[-days:]

    def fetch_bulk(self, tickers):
        return {t: self.snapshot for t in tickers}


def day(**values):
    base = dict(open=100, high=101, low=99, close=100, prev_close=100, volume=1000)
    return StockSnapshot(ticker="TEST", timestamp=datetime(2026, 4, 1), **{**base, **values})


def analyze(snapshot, bars=FLAT):
    return ScreenerEngine(FakeFetcher(bars, snapshot)).analyze(snapshot)


def names(alert):
    return {p.name for p in alert.patterns}


def test_quiet_day_gives_no_alert():
    alert = analyze(day())
    assert not alert.is_strong_buy and not alert.patterns


def test_breakout_with_volume_is_an_alert():
    alert = analyze(day(open=101, high=110, low=100, close=110, volume=5000))
    assert {"Volume Breakout", "Runaway Bar"} <= names(alert)
    assert alert.is_strong_buy and 0 < alert.overall_strength <= 100


def test_gap_without_double_volume_is_not_an_alert():
    alert = analyze(day(open=103, high=104, low=103, close=104, volume=1500))
    assert "Breakaway Gap" in names(alert)
    assert not alert.is_strong_buy


def test_flag_breakout():
    pole = [
        {"open": c, "high": c, "low": c, "close": c, "volume": v}
        for c, v in [(100, 1000)] * 20
        + [(100, 1000), (103, 1000), (106, 1000), (108, 1000), (110, 1000)]
        + [(109, 300)] * 4
    ]
    assert "Flag Breakout" in names(analyze(day(high=112, low=110, close=112, volume=3000), pole))


def test_every_indicator_has_enough_history():
    ind = analyze(day()).indicators
    assert all([ind.rsi, ind.macd, ind.bollinger, ind.stochastic, ind.vwap])


def test_same_ticker_is_not_repeated_within_the_cooldown():
    snap = day(open=101, high=110, low=100, close=110, volume=5000)
    engine = ScreenerEngine(FakeFetcher(FLAT, snap))
    assert len(engine.scan_all(["TEST"])) == 1
    assert engine.scan_all(["TEST"]) == []


def test_alert_message_shows_the_numbers_behind_each_pattern():
    text = AlertFormatter.format_alert(analyze(day(open=103, high=110, low=103, close=110, volume=5000)))
    assert "MA5:   Rp 102" in text  # volume breakout
    assert "High kemarin: Rp 101" in text  # gap
    assert "Range: Rp 7 (3.5x normal)" in text  # runaway bar


@pytest.mark.parametrize("loaded, expected", [(["BBTN"], ["BBTN"]), ([], ISSI_STATIC_LIST)])
def test_stock_list(monkeypatch, loaded, expected):
    monkeypatch.setattr(config.datasource, "itick_api_key", "")
    monkeypatch.setattr(config.datasource, "watchlist", loaded)
    DataFetcher()
    assert config.datasource.watchlist == expected


def test_todays_unfinished_bar_is_not_counted_twice():
    """The sources return today's bar as well; with it, yesterday's high would be today's high and no gap could show."""
    snap = day(open=103, high=110, low=103, close=110, volume=5000)
    today = {"date": "2026-04-01", "open": 103, "high": 109, "low": 103, "close": 109, "volume": 4000}
    alert = analyze(snap, [*FLAT, today])
    assert "Breakaway Gap" in names(alert)
    assert snap.volume_surge_ratio == 5


def test_empty_history_is_asked_again():
    snap = day(open=101, high=110, low=100, close=110, volume=5000)
    fetcher = FakeFetcher([], snap)
    engine = ScreenerEngine(fetcher)
    assert engine.analyze(snap) is None
    fetcher.bars = FLAT
    assert engine.analyze(snap).is_strong_buy
