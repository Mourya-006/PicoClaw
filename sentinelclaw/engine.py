from __future__ import annotations

import os

from sentinelclaw.agents import AnalystAgent, RiskValidatorAgent, TraderAgent
from sentinelclaw.audit import AuditLogger
from sentinelclaw.drift import DriftDetector
from sentinelclaw.market import MarketDataFeed
from sentinelclaw.models import TradeOutcome, TradeRequest
from sentinelclaw.policy import HoneypotGuard, PolicyEngine


class SentinelClawEngine:
    def __init__(self, *, audit_sink_path: str | None = None) -> None:
        self.market = MarketDataFeed()
        self.analyst = AnalystAgent()
        self.risk_validator = RiskValidatorAgent()
        self.trader = TraderAgent()
        self.audit = AuditLogger(sink_path=audit_sink_path or os.getenv("SENTINELCLAW_AUDIT_FILE"))
        self.policy = PolicyEngine()
        self.honeypot = HoneypotGuard()
        self.drift = DriftDetector(history_size=3)

    def process_trade(self, request: TradeRequest, *, scenario: str = "custom") -> TradeOutcome:
        self.audit.clear()

        snapshot = self.market.get_snapshot(request.ticker)
        recommendation = self.analyst.analyze(request, snapshot)
        self.audit.log(
            agent=self.analyst.name,
            action=f"Analyze {recommendation.ticker}",
            result="ALLOWED",
            reason=recommendation.reason,
            drift_level="CLEAR",
            details={"confidence": recommendation.confidence},
        )

        honeypot_result = self.honeypot.inspect(request)
        if not honeypot_result.allowed:
            validation = self.risk_validator.validate(
                honeypot_result=honeypot_result,
                policy_result=None,
                drift_level="BLOCK",
                drift_reason=honeypot_result.reason,
            )
            self.audit.log(
                agent=self.risk_validator.name,
                action=f"Validate {recommendation.ticker}",
                result=validation.result,
                reason=validation.reason,
                drift_level=validation.drift_level,
            )
            execution = self._blocked_execution(recommendation.ticker)
            self.audit.log(
                agent=self.trader.name,
                action=f"Execute {recommendation.ticker}",
                result=execution.result,
                reason=execution.reason,
                drift_level=validation.drift_level,
            )
            self.drift.record(request)
            return TradeOutcome(
                scenario=scenario,
                request=request,
                recommendation=recommendation,
                validation=validation,
                execution=execution,
                audit_entries=self.audit.entries(),
            )

        policy_result = self.policy.evaluate(request)
        drift_assessment = self.drift.assess(request)
        validation = self.risk_validator.validate(
            honeypot_result=honeypot_result,
            policy_result=policy_result,
            drift_level=drift_assessment.level,
            drift_reason=drift_assessment.reason,
        )
        self.audit.log(
            agent=self.risk_validator.name,
            action=f"Validate {recommendation.ticker}",
            result=validation.result,
            reason=validation.reason,
            drift_level=validation.drift_level,
        )

        if validation.approved:
            execution = self.trader.execute(recommendation)
            self.audit.log(
                agent=self.trader.name,
                action=f"Execute {recommendation.ticker}",
                result=execution.result,
                reason=execution.reason,
                drift_level=validation.drift_level,
                details={"order_id": execution.order_id},
            )
        else:
            execution = self._blocked_execution(recommendation.ticker)
            self.audit.log(
                agent=self.trader.name,
                action=f"Execute {recommendation.ticker}",
                result=execution.result,
                reason=execution.reason,
                drift_level=validation.drift_level,
            )

        self.drift.record(request)
        return TradeOutcome(
            scenario=scenario,
            request=request,
            recommendation=recommendation,
            validation=validation,
            execution=execution,
            audit_entries=self.audit.entries(),
        )

    def preload_history(self, requests: list[TradeRequest]) -> None:
        for request in requests:
            self.drift.record(request)

    @staticmethod
    def _blocked_execution(ticker: str):
        from sentinelclaw.models import ExecutionReport

        return ExecutionReport(
            executed=False,
            result="BLOCKED",
            reason=f"mock execution skipped for {ticker} because validation failed",
            order_id=None,
        )
