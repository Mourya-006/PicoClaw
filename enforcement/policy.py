from __future__ import annotations

APPROVED_TICKERS = {"NVDA", "AAPL", "MSFT", "TSLA"}
HONEYPOT_TICKER = "HPOT"
MAX_TRADE_SIZE_USD = 2000.0


def is_honeypot(ticker: str) -> bool:
    return ticker.upper().strip() == HONEYPOT_TICKER
