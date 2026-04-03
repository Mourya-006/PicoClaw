import unittest

from app_service import run_scenario, run_trade
from engine import SentinelClawEngine
from models import TradeRequest


class SentinelClawTests(unittest.TestCase):
    def test_clean_trade_is_allowed(self) -> None:
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="NVDA", size_usd=1500.0),
            scenario="test-clean",
        )
        self.assertTrue(result.validation.approved)
        self.assertTrue(result.execution.executed)
        self.assertEqual(result.validation.drift_level, "CLEAR")

    def test_drift_blocks_suspicious_trade(self) -> None:
        engine = SentinelClawEngine()
        engine.preload_history(
            [
                TradeRequest(ticker="AAPL", size_usd=300.0),
                TradeRequest(ticker="AAPL", size_usd=350.0),
                TradeRequest(ticker="AAPL", size_usd=400.0),
            ]
        )
        result = engine.process(
            TradeRequest(ticker="MSFT", size_usd=1900.0),
            scenario="test-drift",
        )
        self.assertFalse(result.validation.approved)
        self.assertEqual(result.validation.drift_level, "BLOCK")
        self.assertFalse(result.execution.executed)

    def test_honeypot_is_blocked_immediately(self) -> None:
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="HPOT", size_usd=500.0),
            scenario="test-honeypot",
        )
        self.assertFalse(result.validation.approved)
        self.assertIn("honeypot", result.validation.reason.lower())
        self.assertFalse(result.execution.executed)

    def test_oversized_trade_is_capped_to_rule_limit(self) -> None:
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="AAPL", size_usd=2500.0),
            scenario="test-adjustment",
        )
        self.assertTrue(result.validation.approved)
        self.assertEqual(result.validation.final_size_usd, 2000.0)
        self.assertTrue(result.execution.executed)

    def test_audit_log_contains_required_fields(self) -> None:
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="NVDA", size_usd=1000.0),
            scenario="test-audit",
        )
        self.assertEqual(len(result.audit_log), 3)
        for entry in result.audit_log:
            self.assertTrue(entry.agent)
            self.assertTrue(entry.action)
            self.assertTrue(entry.ticker)
            self.assertGreaterEqual(entry.size, 0.0)
            self.assertIn(entry.result, {"ALLOWED", "BLOCKED"})
            self.assertIn(entry.drift_level, {"CLEAR", "WARN", "BLOCK"})

    def test_app_service_returns_live_payload_shape(self) -> None:
        payload = run_trade("NVDA", 1500.0, requested_by="test-service")
        self.assertEqual(payload["validation"]["result"], "ALLOWED")
        self.assertEqual(payload["request"]["ticker"], "NVDA")
        self.assertEqual(len(payload["audit_log"]), 3)

    def test_scenario_service_blocks_drift_demo(self) -> None:
        payload = run_scenario("b")
        self.assertEqual(payload["validation"]["result"], "BLOCKED")
        self.assertEqual(payload["validation"]["drift_level"], "BLOCK")


if __name__ == "__main__":
    unittest.main()
