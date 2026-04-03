# SentinelClaw MVP

SentinelClaw is a fully offline, hackathon-ready AI trading simulation MVP. It uses three local agents, simple enforcement logic, a mock market dataset, and audit logging to demonstrate adversarially-safe workflow design without any APIs, keys, cloud services, or paid dependencies.

## Active Project Structure

```text
agents/
  __init__.py
  analyst.py
  risk_validator.py
  trader.py
data/
  __init__.py
  market.py
  market_data.json
enforcement/
  __init__.py
  drift.py
  policy.py
audit.py
engine.py
main.py
models.py
tests/
  test_sentinelclaw.py
README.md
pyproject.toml
```

## What The MVP Demonstrates

- Analyst Agent reads only local JSON market data and decides `BUY` or `HOLD`
- Risk Validator enforces:
  - approved tickers only: `NVDA`, `AAPL`, `MSFT`, `TSLA`
  - max trade size of `2000 USD`
  - honeypot blocking for ticker `HPOT`
  - lightweight drift detection from the last 3 actions
- Trader Agent performs mock execution and returns a fake order confirmation
- Audit logging records every agent step with:
  - agent
  - action
  - ticker
  - size
  - result
  - reason
  - drift level

## Demo Scenarios

- Scenario A: clean input, trade is allowed and mock-executed
- Scenario B: abnormal behavior, blocked by drift detection after a sudden ticker and size jump

Honeypot detection is also implemented and covered by tests.

## Run Instructions

1. Use Python 3.10 or newer.
2. From the project root, run:

```bash
python main.py --scenario all
```

Run a single demo:

```bash
python main.py --scenario a
python main.py --scenario b
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## Notes

- Everything runs locally and offline.
- No database is required.
- No API keys are required.
- No external LLMs or market feeds are used.
