from __future__ import annotations

from http import HTTPStatus

from app_service import run_trade

from ._shared import JsonHandler


class handler(JsonHandler):
    def do_POST(self) -> None:
        try:
            payload = self.read_json_body()
            ticker = str(payload["ticker"])
            size_usd = float(payload["size_usd"])
            requested_by = str(payload.get("requested_by", "web"))
            result = run_trade(ticker=ticker, size_usd=size_usd, requested_by=requested_by)
            status = (
                HTTPStatus.OK
                if result["validation"]["approved"]
                else HTTPStatus.FORBIDDEN
            )
            self.send_json(result, status)
        except KeyError as exc:
            self.send_json({"error": f"missing field: {exc}"}, HTTPStatus.BAD_REQUEST)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def do_GET(self) -> None:
        self.send_json(
            {"error": "use POST with JSON: {\"ticker\":\"NVDA\",\"size_usd\":1500}"},
            HTTPStatus.METHOD_NOT_ALLOWED,
        )
