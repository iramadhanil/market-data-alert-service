import os
from dataclasses import dataclass, field

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


@dataclass
class TelegramConfig:
    bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")

    def missing(self) -> list[str]:
        """Names of the settings the bot cannot start without."""
        chat_ok = self.chat_id.removeprefix("-").isdigit()
        return [n for n, ok in (("TELEGRAM_BOT_TOKEN", self.bot_token), ("TELEGRAM_CHAT_ID", chat_ok)) if not ok]


@dataclass
class ScreenerConfig:
    volume_surge_multiplier: float = 2.0
    breakout_margin_pct: float = 3.0
    flag_pole_min_pct: float = 5.0
    rsi_short_period: int = 6
    rsi_oversold: float = 30.0
    runaway_range_multiplier: float = 2.0
    ma_short: int = 3
    ma_medium: int = 5
    alert_cooldown_minutes: int = 30
    batch_size: int = 20
    batch_delay: float = 1.0


@dataclass
class IndicatorConfig:
    rsi_period: int = 14
    bb_period: int = 20
    bb_std_dev: float = 2.0
    macd_fast: int = 12
    macd_slow: int = 26
    macd_signal: int = 9
    stoch_k_period: int = 14
    stoch_d_period: int = 3
    confluence_weight: float = 0.05


@dataclass
class DataSourceConfig:
    itick_api_key: str = os.getenv("ITICK_API_KEY", "")
    scan_interval_seconds: int = 120  # pause between two full scans
    watchlist: list[str] = field(default_factory=list)  # filled by main.py at start-up


@dataclass
class AppConfig:
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    screener: ScreenerConfig = field(default_factory=ScreenerConfig)
    indicators: IndicatorConfig = field(default_factory=IndicatorConfig)
    datasource: DataSourceConfig = field(default_factory=DataSourceConfig)


config = AppConfig()
