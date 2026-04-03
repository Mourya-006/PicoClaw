from __future__ import annotations

from agents import AnalystAgent, RiskValidatorAgent, TraderAgent
from audit import AuditLogger
from data import MarketDataStore
from enforcement import DriftDetector, is_honeypot
from models import ExecutionReport, TradeRequest, WorkflowResult


class SentinelClawEngine:
    """Offline MVP orchestration layer for the three-agent workflow."""

    def __init__(self, *, audit_file: str | None = None) -> None:
        self.market = MarketDataStore()
        self.analyst = AnalystAgent()
        self.risk_validator = RiskValidatorAgent()
        self.trader = TraderAgent()
        self.drift = DriftDetector(history_size=3)
        self.audit = AuditLogger(json_path=audit_file)

    def preload_history(self, requests: list[TradeRequest]) -> None:
        self.drift.preload(requests)

    def process(self, request: TradeRequest, *, scenario: str) -> WorkflowResult:
        self.audit.clear()
        market_context = self.market.get(request.ticker)
        decision = self.analyst.analyze(request, market_context)
        self.audit.log(
            agent=self.analyst.name,
            action="Analyze market context",
            ticker=decision.ticker,
            size=decision.size_usd,
            result="ALLOWED",
            reason=decision.reason,
            drift_level="CLEAR",
        )

        drift = self.drift.assess(request)
        validation = self.risk_validator.validate(
            decision,
            drift_level=drift.level,
            drift_reason=drift.reason,
            honeypot_hit=is_honeypot(decision.ticker),
        )
        self.audit.log(
            agent=self.risk_validator.name,
            action="Validate trade",
            ticker=decision.ticker,
            size=validation.final_size_usd,
            result=validation.result,
            reason=validation.reason,
            drift_level=validation.drift_level,
        )

        execution = self.trader.execute(decision.ticker, validation.final_size_usd, validation)
        self.audit.log(
            agent=self.trader.name,
            action="Execute mock trade",
            ticker=decision.ticker,
            size=validation.final_size_usd,
            result=execution.result,
            reason=execution.reason,
            drift_level=validation.drift_level,
            details={"order_id": execution.order_id} if execution.order_id else None,
        )

        self.drift.record(request)
        return WorkflowResult(
            scenario=scenario,
            request=request,
            market_context=market_context,
            analyst_decision=decision,
            validation=validation,
            execution=execution,
            audit_log=self.audit.entries(),
        )
