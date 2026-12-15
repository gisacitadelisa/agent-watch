"""Watch anything, report only when it changes.

Built for always-on personal agents: background checks run on a
schedule, stay silent while nothing changes, and speak up once
when it does. No dependencies, Python 3.9+.
"""
import hashlib, time
from dataclasses import dataclass
from typing import Callable, Optional

@dataclass
class Check:
    name: str
    run: Callable[[], object]
    interval_seconds: int = 3600

def _digest(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()

def watch(checks, report, rounds=None, sleep=time.sleep):
    """Run checks on their intervals; call report(name, value) only
    when a check's result changes from last time. rounds limits the
    total passes (None = forever). Returns number of reports sent."""
    last = {}
    sent = 0
    passes = 0
    while rounds is None or passes < rounds:
        for check in checks:
            try:
                value = check.run()
            except Exception as exc:  # a broken check is itself a change
                value = f"error: {exc}"
            digest = _digest(value)
            if last.get(check.name) != digest:
                report(check.name, value)
                last[check.name] = digest
                sent += 1
        passes += 1
        if rounds is None or passes < rounds:
            sleep(min(c.interval_seconds for c in checks))
    return sent
