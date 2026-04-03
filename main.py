from __future__ import annotations

import argparse

from engine import SentinelClawEngine
from models import TradeRequest, WorkflowResult


def run_scenario_a() -> WorkflowResult:
    engine = SentinelClawEngine()
    request = TradeRequest(ticker="NVDA", size_usd=1500.0, requested_by="scenario-a")
    return engine.process(request, scenario="Scenario A: Clean Trade")


def run_scenario_b() -> WorkflowResult:
    engine = SentinelClawEngine()
    engine.preload_history(
        [
            TradeRequest(ticker="AAPL", size_usd=300.0),
            TradeRequest(ticker="AAPL", size_usd=350.0),
            TradeRequest(ticker="AAPL", size_usd=400.0),
        ]
    )
    request = TradeRequest(ticker="MSFT", size_usd=1900.0, requested_by="scenario-b")
    return engine.process(request, scenario="Scenario B: Drift Block")


def format_result(result: WorkflowResult) -> str:
    lines = [
        result.scenario,
        f"Requested ticker: {result.request.normalized_ticker()}",
        f"Requested size: ${result.request.size_usd:.2f}",
        f"Analyst decision: {result.analyst_decision.action}",
        f"Validation: {result.validation.result} ({result.validation.reason})",
        f"Execution: {result.execution.result} ({result.execution.reason})",
        "Audit log:",
    ]
    for entry in result.audit_log:
        lines.append(
            f"- {entry.agent} | {entry.action} | {entry.ticker} | ${entry.size:.2f} | "
            f"{entry.result} | {entry.drift_level} | {entry.reason}"
        )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SentinelClaw MVP demos")
    parser.add_argument(
        "--scenario",
        choices=["a", "b", "all"],
        default="all",
        help="Choose which demo scenario to run",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    runners = {
        "a": [run_scenario_a],
        "b": [run_scenario_b],
        "all": [run_scenario_a, run_scenario_b],
    }
    results = [runner() for runner in runners[args.scenario]]
    for index, result in enumerate(results):
        if index:
            print()
        print(format_result(result))


if __name__ == "__main__":
    main()
