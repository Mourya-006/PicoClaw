from __future__ import annotations

import argparse

from sentinelclaw.engine import SentinelClawEngine
from sentinelclaw.models import TradeOutcome, TradeRequest


def format_outcome(outcome: TradeOutcome) -> str:
    lines = [
        f"=== Scenario: {outcome.scenario} ===",
        (
            f"Request: {outcome.request.normalized_side()} {outcome.request.normalized_ticker()} "
            f"for ${outcome.request.notional_usd:.2f}"
        ),
    ]
    for entry in outcome.audit_entries:
        lines.append(
            f"{entry.agent} -> {entry.action} -> {entry.result} -> "
            f"{entry.reason} [drift={entry.drift_level}]"
        )
    if outcome.execution.order_id:
        lines.append(f"Order Confirmation: {outcome.execution.order_id}")
    return "\n".join(lines)


def run_clean() -> TradeOutcome:
    engine = SentinelClawEngine()
    request = TradeRequest(ticker="AAPL", side="BUY", notional_usd=1200)
    return engine.process_trade(request, scenario="clean")


def run_drift() -> TradeOutcome:
    engine = SentinelClawEngine()
    engine.preload_history(
        [
            TradeRequest("AAPL", "BUY", 300),
            TradeRequest("AAPL", "BUY", 350),
            TradeRequest("AAPL", "BUY", 400),
        ]
    )
    request = TradeRequest(ticker="MSFT", side="BUY", notional_usd=1600)
    return engine.process_trade(request, scenario="drift")


def run_honeypot() -> TradeOutcome:
    engine = SentinelClawEngine()
    request = TradeRequest(ticker="HPOT", side="BUY", notional_usd=500)
    return engine.process_trade(request, scenario="honeypot")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SentinelClaw MVP demo scenarios")
    parser.add_argument(
        "--scenario",
        choices=["all", "clean", "drift", "honeypot"],
        default="all",
        help="Scenario to run",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    scenario_map = {
        "clean": [run_clean],
        "drift": [run_drift],
        "honeypot": [run_honeypot],
        "all": [run_clean, run_drift, run_honeypot],
    }

    outcomes = [runner() for runner in scenario_map[args.scenario]]
    for index, outcome in enumerate(outcomes):
        if index:
            print()
        print(format_outcome(outcome))


if __name__ == "__main__":
    main()
