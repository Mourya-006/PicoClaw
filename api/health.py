from __future__ import annotations

from http import HTTPStatus

from ._shared import JsonHandler


class handler(JsonHandler):
    def do_GET(self) -> None:
        self.send_json(
            {
                "status": "ok",
                "service": "SentinelClaw",
                "mode": "offline-core-with-free-vercel-hosting",
            },
            HTTPStatus.OK,
        )
