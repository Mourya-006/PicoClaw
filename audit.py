from __future__ import annotations

import json
from pathlib import Path

from models import AuditEntry


class AuditLogger:
    """Stores audit records in memory and optionally mirrors them to disk."""

    def __init__(self, json_path: str | None = None) -> None:
        self._entries: list[AuditEntry] = []
        self._json_path = Path(json_path) if json_path else None

    def log(
        self,
        *,
        agent: str,
        action: str,
        ticker: str,
        size: float,
        result: str,
        reason: str,
        drift_level: str,
        details: dict | None = None,
    ) -> AuditEntry:
        entry = AuditEntry.create(
            agent=agent,
            action=action,
            ticker=ticker,
            size=size,
            result=result,
            reason=reason,
            drift_level=drift_level,
            details=details,
        )
        self._entries.append(entry)
        if self._json_path is not None:
            self._json_path.parent.mkdir(parents=True, exist_ok=True)
            with self._json_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry.to_dict()))
                handle.write("\n")
        return entry

    def entries(self) -> list[AuditEntry]:
        return list(self._entries)

    def clear(self) -> None:
        self._entries.clear()
