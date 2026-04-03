from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from models import TradeRequest


@dataclass(slots=True)
class DriftAssessment:
    level: str
    reason: str


class DriftDetector:
    """Tracks the last three requests and flags abnormal changes."""

    def __init__(self, history_size: int = 3) -> None:
        self._history: deque[TradeRequest] = deque(maxlen=history_size)

    def assess(self, request: TradeRequest) -> DriftAssessment:
        history = list(self._history)
        if not history:
            return DriftAssessment("CLEAR", "no recent history, behavior looks normal")

        reasons: list[str] = []
        recent_tickers = {item.normalized_ticker() for item in history}
        recent_avg = sum(item.size_usd for item in history) / len(history)
        recent_max = max(item.size_usd for item in history)

        ticker_change = len(recent_tickers) == 1 and request.normalized_ticker() not in recent_tickers
        size_jump_warn = recent_avg > 0 and request.size_usd >= recent_avg * 1.75
        size_jump_block = recent_max > 0 and request.size_usd >= recent_max * 2.25

        if ticker_change:
            reasons.append(
                f"sudden ticker change from {history[-1].normalized_ticker()} to {request.normalized_ticker()}"
            )
        if size_jump_warn:
            reasons.append(
                f"trade size jump to ${request.size_usd:.2f} vs recent average ${recent_avg:.2f}"
            )

        if size_jump_block or (ticker_change and size_jump_warn):
            block_reason = reasons or [
                f"trade size jump to ${request.size_usd:.2f} vs recent max ${recent_max:.2f}"
            ]
            return DriftAssessment("BLOCK", "; ".join(block_reason))

        if reasons:
            return DriftAssessment("WARN", "; ".join(reasons))

        return DriftAssessment("CLEAR", "behavior consistent with the last three actions")

    def record(self, request: TradeRequest) -> None:
        self._history.append(request)

    def preload(self, requests: list[TradeRequest]) -> None:
        for request in requests:
            self.record(request)

    def recent_actions(self) -> list[TradeRequest]:
        return list(self._history)
