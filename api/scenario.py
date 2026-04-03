from __future__ import annotations

from http import HTTPStatus
from urllib.parse import parse_qs, urlparse

from app_service import run_scenario

from ._shared import JsonHandler


class handler(JsonHandler):
    def do_GET(self) -> None:
        query = parse_qs(urlparse(self.path).query)
        name = query.get("name", ["a"])[0]
        try:
            result = run_scenario(name)
            status = (
                HTTPStatus.OK
                if result["validation"]["approved"]
                else HTTPStatus.FORBIDDEN
            )
            self.send_json(result, status)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
