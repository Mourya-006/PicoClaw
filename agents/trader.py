from __future__ import annotations

from datetime import datetime, timezone

from models import ExecutionReport, ValidationResult


class TraderAgent:
    """Executes mock trades and returns a fake confirmation."""

    name = "Trader Agent"

    def execute(self, ticker: str, size_usd: float, validation: ValidationResult) -> ExecutionReport:
        if not validation.approved or size_usd <= 0:
            return ExecutionReport(
                executed=False,
                result="BLOCKED",
                reason="mock execution skipped because validation failed",
                order_id=None,
            )

        order_id = (
            f"MOCK-{ticker}-{int(size_usd)}-"
            f"{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        )
        return ExecutionReport(
            executed=True,
            result="ALLOWED",
            reason=f"mock BUY order placed for {ticker} worth ${size_usd:.2f}",
            order_id=order_id,
        )
