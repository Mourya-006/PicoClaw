from __future__ import annotations

import json
from pathlib import Path


class MarketDataStore:
    """Loads a local JSON file containing mock market sentiment."""

    def __init__(self, data_path: Path | None = None) -> None:
        self._data_path = data_path or Path(__file__).with_name("market_data.json")
        self._market_data = json.loads(self._data_path.read_text(encoding="utf-8"))

    def get(self, ticker: str) -> dict[str, object]:
        normalized = ticker.upper().strip()
        fallback = {
            "ticker": normalized,
            "outlook": "unknown",
            "summary": "ticker not found in local dataset",
        }
        return dict(self._market_data.get(normalized, fallback))
