# agent-watch

Tiny scheduled checks that report **only when something changes**.
Built for always-on personal agents: watch deadlines, prices,
pages and files in the background without spamming yourself.

No dependencies. Python 3.9+.

## Library

```python
from agent_watch import Check, watch

watch(
    [Check("deadline", lambda: fetch_deadline(), interval_seconds=3600)],
    report=lambda name, value: print(f"[changed] {name}: {value}"),
)
```

A check that raises is reported once as an error, then stays
silent until its result changes again.

## CLI

Watch a URL or a file from the terminal:

    python3 -m agent_watch --url https://example.com --interval 300
    python3 -m agent_watch --file notes.md --rounds 5

## Telegram reports

See [`examples/telegram_report.py`](examples/telegram_report.py) —
token and chat id come from environment variables.

## Tests

    python3 -m pytest tests -q

Part of the dnlebsa always-on agent setup:
https://github.com/gisacitadelisa/dnlebsa-agent
