from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from sentinelclaw.models import TradeRequest


@dataclass(slots=True)
class DriftAssessment:
    level: str
    reason: str


class DriftDetector:
    def __init__(self, history_size: int = 3) -> None:
        self._history: deque[TradeRequest] = deque(maxlen=history_size)

    def assess(self, request: TradeRequest) -> DriftAssessment:
        history = list(self._history)
        if not history:
            return DriftAssessment("CLEAR", "no prior behavior to compare against")

        reasons: list[str] = []
        level = "CLEAR"

        last_request = history[-1]
        sudden_ticker_change = len(history) >= 2 and all(
            item.normalized_ticker() == last_request.normalized_ticker() for item in history[-2:]
        ) and request.normalized_ticker() != last_request.normalized_ticker()

        recent_sizes = [item.notional_usd for item in history]
        recent_avg = sum(recent_sizes) / len(recent_sizes)
        recent_max = max(recent_sizes)

        unusual_warn = recent_avg > 0 and request.notional_usd >= recent_avg * 1.75
        unusual_block = recent_max > 0 and request.notional_usd >= recent_max * 2

        if sudden_ticker_change:
            reasons.append(
                f"sudden ticker change from {last_request.normalized_ticker()} to {request.normalized_ticker()}"
            )
            level = "WARN"

        if unusual_warn:
            reasons.append(
                f"trade size ${request.notional_usd:.2f} is elevated vs recent average ${recent_avg:.2f}"
            )
            if level == "CLEAR":
                level = "WARN"

        if unusual_block or (sudden_ticker_change and unusual_warn):
            reasons.append(
                f"trade size jump exceeded safe threshold vs recent max ${recent_max:.2f}"
            )
            level = "BLOCK"

        if not reasons:
            return DriftAssessment("CLEAR", "behavior consistent with recent history")

        return DriftAssessment(level, "; ".join(reasons))

    def record(self, request: TradeRequest) -> None:
        self._history.append(request)

    def recent_actions(self) -> list[TradeRequest]:
        return list(self._history)
