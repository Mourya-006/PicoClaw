from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(slots=True)
class TradeRequest:
    ticker: str
    size_usd: float
    requested_by: str = "demo"

    def normalized_ticker(self) -> str:
        return self.ticker.upper().strip()


@dataclass(slots=True)
class AnalystDecision:
    ticker: str
    action: str
    size_usd: float
    reason: str


@dataclass(slots=True)
class ValidationResult:
    approved: bool
    result: str
    reason: str
    drift_level: str
    final_size_usd: float


@dataclass(slots=True)
class ExecutionReport:
    executed: bool
    result: str
    reason: str
    order_id: str | None


@dataclass(slots=True)
class AuditEntry:
    timestamp: str
    agent: str
    action: str
    ticker: str
    size: float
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
        ticker: str,
        size: float,
        result: str,
        reason: str,
        drift_level: str,
        details: dict[str, Any] | None = None,
    ) -> "AuditEntry":
        return cls(
            timestamp=datetime.now(timezone.utc).isoformat(),
            agent=agent,
            action=action,
            ticker=ticker,
            size=size,
            result=result,
            reason=reason,
            drift_level=drift_level,
            details=details or {},
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class WorkflowResult:
    scenario: str
    request: TradeRequest
    market_context: dict[str, object]
    analyst_decision: AnalystDecision
    validation: ValidationResult
    execution: ExecutionReport
    audit_log: list[AuditEntry]
