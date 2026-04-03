from __future__ import annotations

from pathlib import Path

from flask import Flask, jsonify, request, send_file

from app_service import run_scenario, run_trade


app = Flask(__name__)


@app.get("/")
def index():
    return send_file(Path(__file__).with_name("index.html"))


@app.get("/api/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "service": "SentinelClaw",
            "mode": "offline-core-python-backend",
        }
    )


@app.get("/api/scenario")
def scenario():
    name = request.args.get("name", "a")
    try:
        payload = run_scenario(name)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    status = 200 if payload["validation"]["approved"] else 403
    return jsonify(payload), status


@app.post("/api/trade")
def trade():
    payload = request.get_json(silent=True) or {}
    try:
        result = run_trade(
            ticker=str(payload["ticker"]),
            size_usd=float(payload["size_usd"]),
            requested_by=str(payload.get("requested_by", "web")),
        )
    except KeyError as exc:
        return jsonify({"error": f"missing field: {exc}"}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    status = 200 if result["validation"]["approved"] else 403
    return jsonify(result), status
