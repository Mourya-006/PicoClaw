from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from sentinelclaw.engine import SentinelClawEngine
from sentinelclaw.main import run_clean, run_drift, run_honeypot
from sentinelclaw.models import TradeOutcome, TradeRequest


def outcome_to_dict(outcome: TradeOutcome) -> dict:
    return {
        "scenario": outcome.scenario,
        "request": asdict(outcome.request),
        "recommendation": asdict(outcome.recommendation),
        "validation": asdict(outcome.validation),
        "execution": asdict(outcome.execution),
        "audit_entries": [asdict(entry) for entry in outcome.audit_entries],
    }


class SentinelClawService:
    def __init__(self) -> None:
        self.engine = SentinelClawEngine()

    def health(self) -> dict:
        return {"status": "ok", "service": "SentinelClaw"}

    def trade(self, payload: dict) -> tuple[int, dict]:
        try:
            request = TradeRequest(
                ticker=str(payload["ticker"]),
                side=str(payload.get("side", "BUY")),
                notional_usd=float(payload["notional_usd"]),
                requested_by=str(payload.get("requested_by", "api")),
            )
        except (KeyError, TypeError, ValueError) as exc:
            return HTTPStatus.BAD_REQUEST, {"error": f"invalid trade payload: {exc}"}

        outcome = self.engine.process_trade(request, scenario="api-trade")
        status = HTTPStatus.OK if outcome.validation.approved else HTTPStatus.FORBIDDEN
        return status, outcome_to_dict(outcome)

    def demo(self, scenario: str) -> tuple[int, dict]:
        scenario_map = {
            "clean": run_clean,
            "drift": run_drift,
            "honeypot": run_honeypot,
        }
        runner = scenario_map.get(scenario)
        if runner is None:
            return HTTPStatus.NOT_FOUND, {"error": f"unknown scenario: {scenario}"}
        return HTTPStatus.OK, outcome_to_dict(runner())


def build_handler(service: SentinelClawService):
    class SentinelClawHandler(BaseHTTPRequestHandler):
        server_version = "SentinelClaw/0.1"

        def do_GET(self) -> None:
            if self.path == "/health":
                self._send_json(HTTPStatus.OK, service.health())
                return

            if self.path.startswith("/demo/"):
                scenario = self.path.removeprefix("/demo/").strip("/")
                status, response = service.demo(scenario)
                self._send_json(status, response)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})

        def do_POST(self) -> None:
            if self.path != "/trade":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "route not found"})
                return

            content_length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(content_length) if content_length else b"{}"
            try:
                payload = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": f"invalid json: {exc}"})
                return

            status, response = service.trade(payload)
            self._send_json(status, response)

        def log_message(self, format: str, *args) -> None:
            return

        def _send_json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    return SentinelClawHandler


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the SentinelClaw HTTP API")
    parser.add_argument("--host", default="0.0.0.0", help="Bind host")
    parser.add_argument("--port", default=8000, type=int, help="Bind port")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    service = SentinelClawService()
    handler = build_handler(service)
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"SentinelClaw API listening on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
