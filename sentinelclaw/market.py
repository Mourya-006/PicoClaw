from __future__ import annotations

from sentinelclaw.models import MarketSnapshot


class MarketDataFeed:
    _SNAPSHOTS = {
        "NVDA": MarketSnapshot("NVDA", 901.25, 2.4, "high"),
        "AAPL": MarketSnapshot("AAPL", 188.40, 0.7, "high"),
        "MSFT": MarketSnapshot("MSFT", 421.15, 1.1, "high"),
        "TSLA": MarketSnapshot("TSLA", 173.95, -1.8, "very high"),
        "HPOT": MarketSnapshot("HPOT", 0.01, 999.0, "unknown"),
    }

    def get_snapshot(self, ticker: str) -> MarketSnapshot:
        normalized = ticker.upper().strip()
        return self._SNAPSHOTS.get(
            normalized,
            MarketSnapshot(normalized, 0.0, 0.0, "unknown"),
        )
