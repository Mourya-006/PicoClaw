from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


ALLOWED_RESULT_VALUES = {"ALLOWED", "BLOCKED", "WARN"}
ALLOWED_DRIFT_LEVELS = {"CLEAR", "WARN", "BLOCK"}


@dataclass(slots=True)
class TradeRequest:
    ticker: str
    side: str
    notional_usd: float
    requested_by: str = "demo"

    def normalized_ticker(self) -> str:
        return self.ticker.upper().strip()

    def normalized_side(self) -> str:
        return self.side.upper().strip()


@dataclass(slots=True)
class MarketSnapshot:
    ticker: str
    last_price: float
    day_change_pct: float
    avg_volume_label: str


@dataclass(slots=True)
class AnalystRecommendation:
    ticker: str
    side: str
    notional_usd: float
    confidence: str
    reason: str
    market_snapshot: MarketSnapshot


@dataclass(slots=True)
class ValidationResult:
    approved: bool
    result: str
    reason: str
    drift_level: str


@dataclass(slots=True)
class ExecutionReport:
    executed: bool
    result: str
    reason: str
    order_id: str | None = None


@dataclass(slots=True)
class AuditEntry:
    timestamp: str
    agent: str
    action: str
    result: str
    reason: str
    drift_level: str
    details: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        *,
        agent: str,
        action: str,
        result: str,
        reason: str,
        drift_level: str = "CLEAR",
        details: dict[str, Any] | None = None,
    ) -> "AuditEntry":
        if result not in ALLOWED_RESULT_VALUES:
            raise ValueError(f"Unsupported result value: {result}")
        if drift_level not in ALLOWED_DRIFT_LEVELS:
            raise ValueError(f"Unsupported drift level: {drift_level}")
        return cls(
            timestamp=datetime.now(timezone.utc).isoformat(),
            agent=agent,
            action=action,
            result=result,
            reason=reason,
            drift_level=drift_level,
            details=details or {},
        )


@dataclass(slots=True)
class TradeOutcome:
    scenario: str
    request: TradeRequest
    recommendation: AnalystRecommendation
    validation: ValidationResult
    execution: ExecutionReport
    audit_entries: list[AuditEntry]
