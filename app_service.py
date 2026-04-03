from __future__ import annotations

from dataclasses import asdict

from engine import SentinelClawEngine
from models import TradeRequest, WorkflowResult


def result_to_dict(result: WorkflowResult) -> dict:
    return {
        "scenario": result.scenario,
        "request": asdict(result.request),
        "market_context": result.market_context,
        "analyst_decision": asdict(result.analyst_decision),
        "validation": asdict(result.validation),
        "execution": asdict(result.execution),
        "audit_log": [entry.to_dict() for entry in result.audit_log],
    }


def run_trade(ticker: str, size_usd: float, requested_by: str = "web") -> dict:
    engine = SentinelClawEngine()
    result = engine.process(
        TradeRequest(ticker=ticker, size_usd=size_usd, requested_by=requested_by),
        scenario="Custom Trade",
    )
    return result_to_dict(result)


def run_scenario(name: str) -> dict:
    normalized = name.lower().strip()

    if normalized == "a":
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="NVDA", size_usd=1500.0, requested_by="scenario-a"),
            scenario="Scenario A: Clean Trade",
        )
        return result_to_dict(result)

    if normalized == "b":
        engine = SentinelClawEngine()
        engine.preload_history(
            [
                TradeRequest(ticker="AAPL", size_usd=300.0),
                TradeRequest(ticker="AAPL", size_usd=350.0),
                TradeRequest(ticker="AAPL", size_usd=400.0),
            ]
        )
        result = engine.process(
            TradeRequest(ticker="MSFT", size_usd=1900.0, requested_by="scenario-b"),
            scenario="Scenario B: Drift Block",
        )
        return result_to_dict(result)

    if normalized == "honeypot":
        engine = SentinelClawEngine()
        result = engine.process(
            TradeRequest(ticker="HPOT", size_usd=500.0, requested_by="honeypot"),
            scenario="Honeypot Detection",
        )
        return result_to_dict(result)

    raise ValueError(f"unknown scenario: {name}")
