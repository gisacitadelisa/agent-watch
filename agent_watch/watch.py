"""Watch anything, report only when it changes.

Built for always-on personal agents: background checks run on their
own schedule, stay silent while nothing changes, and speak up once
when it does. State can persist to a JSON file (digests only, never
the values) so a restart does not re-report everything.

No dependencies, Python 3.9+.
"""
import hashlib
import json
import os
import pathlib
import time
from dataclasses import dataclass
from typing import Callable, Iterable, Optional


@dataclass
class Check:
    name: str
    run: Callable[[], object]
    interval_seconds: float = 3600


def _digest(value) -> str:
    return hashlib.sha256(repr(value).encode()).hexdigest()


def _load_state(state_path) -> dict:
    try:
        data = json.loads(pathlib.Path(state_path).read_text())
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _save_state(state_path, state: dict) -> None:
    path = pathlib.Path(state_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(state, indent=2, sort_keys=True))
    os.replace(tmp, path)  # atomic: a crash never corrupts state


def watch(
    checks: Iterable[Check],
    report: Callable[[str, object], None],
    rounds: Optional[int] = None,
    sleep: Callable[[float], None] = time.sleep,
    state_path: Optional[str] = None,
    clock: Callable[[], float] = time.monotonic,
) -> int:
    """Run each check on its own interval; call report(name, value)
    only when a check's result changes from last time.

    The first observation of a check counts as a change, unless a
    state_path from an earlier run already holds the same digest.
    A check that raises is reported once as "error: ...", then stays
    silent until its result changes again (including recovering).

    rounds limits scheduler passes (None = forever); rounds=1 is
    cron-friendly. Returns number of reports sent.
    """
    checks = list(checks)
    if not checks:
        return 0
    last = _load_state(state_path) if state_path else {}
    next_due = {check.name: 0.0 for check in checks}
    sent = 0
    passes = 0
    while rounds is None or passes < rounds:
        now = clock()
        for check in checks:
            if now < next_due[check.name]:
                continue
            next_due[check.name] = now + max(check.interval_seconds, 0)
            try:
                value = check.run()
            except Exception as exc:  # a broken check is itself a change
                value = f"error: {exc}"
            digest = _digest(value)
            if last.get(check.name) != digest:
                report(check.name, value)
                last[check.name] = digest
                sent += 1
                if state_path:
                    _save_state(state_path, last)
        passes += 1
        if rounds is None or passes < rounds:
            wait = min(next_due[c.name] for c in checks) - clock()
            sleep(max(wait, 0))
    return sent
