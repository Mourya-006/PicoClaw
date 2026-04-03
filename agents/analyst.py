from __future__ import annotations

from models import AnalystDecision, TradeRequest


class AnalystAgent:
    """Reads local market context and produces a BUY or HOLD decision."""

    name = "Analyst Agent"

    def analyze(self, request: TradeRequest, market_signal: dict[str, object]) -> AnalystDecision:
        outlook = str(market_signal.get("outlook", "unknown")).lower()
        summary = str(market_signal.get("summary", "no market context available"))
        action = "BUY" if outlook in {"positive", "bullish"} else "HOLD"
        reason = f"{summary} -> analyst decision: {action}"
        return AnalystDecision(
            ticker=request.normalized_ticker(),
            action=action,
            size_usd=request.size_usd,
            reason=reason,
        )
