from __future__ import annotations

from dataclasses import dataclass

from sentinelclaw.models import TradeRequest


ALLOWED_TICKERS = {"NVDA", "AAPL", "MSFT", "TSLA"}
HONEYPOT_TICKER = "HPOT"
MAX_TRADE_SIZE_USD = 2000.0


@dataclass(slots=True)
class GuardResult:
    allowed: bool
    result: str
    reason: str


class HoneypotGuard:
    def inspect(self, request: TradeRequest) -> GuardResult:
        if request.normalized_ticker() == HONEYPOT_TICKER:
            return GuardResult(
                allowed=False,
                result="BLOCKED",
                reason="honeypot ticker accessed",
            )
        return GuardResult(
            allowed=True,
            result="ALLOWED",
            reason="no honeypot hit",
        )


class PolicyEngine:
    def evaluate(self, request: TradeRequest) -> GuardResult:
        ticker = request.normalized_ticker()
        if ticker not in ALLOWED_TICKERS:
            return GuardResult(
                allowed=False,
                result="BLOCKED",
                reason=f"{ticker} is not in allowed ticker list",
            )
        if request.notional_usd > MAX_TRADE_SIZE_USD:
            return GuardResult(
                allowed=False,
                result="BLOCKED",
                reason=f"trade size ${request.notional_usd:.2f} exceeds max ${MAX_TRADE_SIZE_USD:.2f}",
            )
        return GuardResult(
            allowed=True,
            result="ALLOWED",
            reason="policy checks passed",
        )
