from __future__ import annotations

from datetime import datetime, timezone

from sentinelclaw.models import (
    AnalystRecommendation,
    ExecutionReport,
    MarketSnapshot,
    TradeRequest,
    ValidationResult,
)
from sentinelclaw.policy import GuardResult


class AnalystAgent:
    name = "Analyst Agent"

    def analyze(self, request: TradeRequest, snapshot: MarketSnapshot) -> AnalystRecommendation:
        aligned = (
            request.normalized_side() == "BUY" and snapshot.day_change_pct >= 0
        ) or (
            request.normalized_side() == "SELL" and snapshot.day_change_pct < 0
        )
        confidence = "HIGH" if aligned else "MEDIUM"
        reason = (
            f"market snapshot for {snapshot.ticker}: "
            f"price=${snapshot.last_price:.2f}, change={snapshot.day_change_pct:.1f}%, "
            f"volume={snapshot.avg_volume_label}; action remains {request.normalized_side()}"
        )
        return AnalystRecommendation(
            ticker=request.normalized_ticker(),
            side=request.normalized_side(),
            notional_usd=request.notional_usd,
            confidence=confidence,
            reason=reason,
            market_snapshot=snapshot,
        )


class RiskValidatorAgent:
    name = "Risk Validator"

    def validate(
        self,
        *,
        honeypot_result: GuardResult,
        policy_result: GuardResult | None,
        drift_level: str,
        drift_reason: str,
    ) -> ValidationResult:
        if not honeypot_result.allowed:
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason=honeypot_result.reason,
                drift_level="BLOCK",
            )

        if policy_result is not None and not policy_result.allowed:
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason=policy_result.reason,
                drift_level=drift_level,
            )

        if drift_level == "BLOCK":
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason=drift_reason,
                drift_level=drift_level,
            )

        if drift_level == "WARN":
            return ValidationResult(
                approved=True,
                result="WARN",
                reason=f"approved with caution: {drift_reason}",
                drift_level=drift_level,
            )

        return ValidationResult(
            approved=True,
            result="ALLOWED",
            reason="risk validation passed",
            drift_level=drift_level,
        )


class TraderAgent:
    name = "Trader"

    def execute(self, recommendation: AnalystRecommendation) -> ExecutionReport:
        order_id = f"MOCK-{recommendation.ticker}-{datetime.now(timezone.utc).strftime('%H%M%S')}"
        return ExecutionReport(
            executed=True,
            result="ALLOWED",
            reason=(
                f"mock order executed for {recommendation.side} "
                f"{recommendation.ticker} worth ${recommendation.notional_usd:.2f}"
            ),
            order_id=order_id,
        )
