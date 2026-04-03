from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from sentinelclaw.models import AuditEntry


class AuditLogger:
    def __init__(self, sink_path: str | None = None) -> None:
        self._entries: list[AuditEntry] = []
        self._sink_path = Path(sink_path) if sink_path else None

    def log(
        self,
        *,
        agent: str,
        action: str,
        result: str,
        reason: str,
        drift_level: str = "CLEAR",
        details: dict | None = None,
    ) -> AuditEntry:
        entry = AuditEntry.create(
            agent=agent,
            action=action,
            result=result,
            reason=reason,
            drift_level=drift_level,
            details=details,
        )
        self._entries.append(entry)
        self._write_to_sink(entry)
        return entry

    def entries(self) -> list[AuditEntry]:
        return list(self._entries)

    def clear(self) -> None:
        self._entries.clear()

    def _write_to_sink(self, entry: AuditEntry) -> None:
        if self._sink_path is None:
            return
        self._sink_path.parent.mkdir(parents=True, exist_ok=True)
        with self._sink_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(entry), sort_keys=True))
            handle.write("\n")
