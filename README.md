# agent-watch

Tiny scheduled checks that report **only when something changes**.
Built for always-on personal agents: watch deadlines, prices,
pages and files in the background without spamming yourself.

No dependencies. Python 3.9+.

## Why

An agent that reports every check is noise; an agent that never
checks misses the one change that matters. agent-watch is the
middle: every check runs on its own interval, stays silent while
nothing changes, and speaks up once when it does. State persists
as digests only, so restarts and cron runs do not re-report.

## Library

```python
from agent_watch import Check, watch

watch(
    [
        Check("deadline", fetch_deadline, interval_seconds=3600),
        Check("price", fetch_price, interval_seconds=300),
    ],
    report=lambda name, value: print(f"[changed] {name}: {value}"),
    state_path="~/.local/state/agent-watch/state.json",
)
```

Each check keeps its own interval. A check that raises is reported
once as an error, then stays silent until its result changes again
(including recovering).

## CLI

Watch a URL or a file from the terminal:

    python3 -m agent_watch --url https://example.com --interval 300
    python3 -m agent_watch --file notes.md --once

`--once` is cron mode: one pass, print only if the content changed
since the last run. State lives in
`~/.local/state/agent-watch/state.json` (digests only, never the
content); `--state PATH` moves it, `--no-state` disables it.

Cron example, every 15 minutes:

    */15 * * * * cd /path/to/agent-watch && python3 -m agent_watch --url https://example.com/deadline --once

## Install

    pip install git+https://github.com/gisacitadelisa/agent-watch

or just clone and run `python3 -m agent_watch` — there is nothing
to build and no dependency to install.

## Telegram reports

See [`examples/telegram_report.py`](examples/telegram_report.py) —
token and chat id come from environment variables, never from code.

## Tests

    python3 -m pytest tests -q

## License

MIT. Part of the dnlebsa always-on agent setup:
https://github.com/gisacitadelisa/dnlebsa-agent
