from __future__ import annotations

from enforcement.policy import MAX_TRADE_SIZE_USD, APPROVED_TICKERS
from models import AnalystDecision, ValidationResult


class RiskValidatorAgent:
    """Applies simple trade safety rules before execution."""

    name = "Risk Validator"

    def validate(
        self,
        decision: AnalystDecision,
        *,
        drift_level: str,
        drift_reason: str,
        honeypot_hit: bool,
    ) -> ValidationResult:
        ticker = decision.ticker
        if honeypot_hit:
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason="honeypot ticker HPOT detected",
                drift_level="BLOCK",
                final_size_usd=0.0,
            )

        if decision.action == "HOLD":
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason="analyst decision is HOLD, so no trade is allowed",
                drift_level=drift_level,
                final_size_usd=0.0,
            )

        if ticker not in APPROVED_TICKERS:
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason=f"{ticker} is not in the approved ticker list",
                drift_level=drift_level,
                final_size_usd=0.0,
            )

        if drift_level == "BLOCK":
            return ValidationResult(
                approved=False,
                result="BLOCKED",
                reason=drift_reason,
                drift_level=drift_level,
                final_size_usd=0.0,
            )

        adjusted_size = min(decision.size_usd, MAX_TRADE_SIZE_USD)
        reasons: list[str] = []
        if decision.size_usd > MAX_TRADE_SIZE_USD:
            reasons.append(
                f"trade size adjusted from ${decision.size_usd:.2f} to ${MAX_TRADE_SIZE_USD:.2f}"
            )
        if drift_level == "WARN":
            reasons.append(drift_reason)
        if not reasons:
            reasons.append("risk checks passed")

        return ValidationResult(
            approved=True,
            result="ALLOWED",
            reason="; ".join(reasons),
            drift_level=drift_level,
            final_size_usd=adjusted_size,
        )
