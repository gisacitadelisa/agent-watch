"""CLI: watch a URL or a file, print only when it changes.

    python3 -m agent_watch --url https://example.com --interval 300
    python3 -m agent_watch --file notes.md --once   # cron mode

State (digests only) persists in ~/.local/state/agent-watch/state.json
by default, so --once from cron and restarts stay silent until the
content actually changes. Use --no-state to disable.
"""
import argparse
import difflib
import pathlib
import urllib.request

from .watch import Check, watch

DEFAULT_STATE = "~/.local/state/agent-watch/state.json"


def _summarize(old, new) -> str:
    """One-line summary of what changed, instead of dumping content."""
    new_text = str(new)
    if old is None:
        first = new_text.strip().splitlines()[0][:120] if new_text.strip() else "(empty)"
        return f"({len(new_text)} chars) {first}"
    diff = [
        line for line in difflib.unified_diff(
            str(old).splitlines(), new_text.splitlines(), lineterm="")
        if line[:1] in "+-" and not line.startswith(("+++", "---"))
    ]
    if not diff:
        return f"changed ({len(new_text)} chars)"
    added = [line for line in diff if line.startswith("+")]
    head = (added[0] if added else diff[0])[:120]
    more = f" (+{len(diff) - 1} more changed lines)" if len(diff) > 1 else ""
    return f"{head}{more}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="agent-watch",
        description="Watch a URL or file; print only when it changes.")
    ap.add_argument("--url", help="URL to fetch and watch")
    ap.add_argument("--file", help="file to watch")
    ap.add_argument("--interval", type=float, default=3600,
                    help="seconds between checks (default 3600)")
    ap.add_argument("--rounds", type=int,
                    help="stop after this many passes (default: forever)")
    ap.add_argument("--once", action="store_true",
                    help="single pass, for cron/systemd timers")
    ap.add_argument("--state", default=DEFAULT_STATE,
                    help=f"state file (default {DEFAULT_STATE})")
    ap.add_argument("--no-state", action="store_true",
                    help="do not persist state between runs")
    args = ap.parse_args(argv)
    if bool(args.url) == bool(args.file):
        ap.error("give exactly one of --url or --file")

    if args.url:
        def run():
            request = urllib.request.Request(
                args.url, headers={"User-Agent": "agent-watch/0.2"})
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read().decode("utf-8", "replace")
        name = args.url
    else:
        def run():
            return pathlib.Path(args.file).expanduser().read_text()
        name = args.file

    previous = {}

    def report(check_name, value):
        print(f"[changed] {check_name}: {_summarize(previous.get(check_name), value)}",
              flush=True)
        previous[check_name] = value

    watch(
        [Check(name, run, args.interval)],
        report,
        rounds=1 if args.once else args.rounds,
        state_path=None if args.no_state
        else str(pathlib.Path(args.state).expanduser()),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
