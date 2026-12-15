"""CLI: watch a URL or a file, print only when it changes.

    python3 -m agent_watch.cli --url https://example.com --interval 300
    python3 -m agent_watch.cli --file notes.md --rounds 5
"""
import argparse, pathlib, urllib.request
from .watch import Check, watch

def main():
    ap = argparse.ArgumentParser(prog="agent-watch")
    ap.add_argument("--url")
    ap.add_argument("--file")
    ap.add_argument("--interval", type=int, default=3600)
    ap.add_argument("--rounds", type=int)
    args = ap.parse_args()
    if bool(args.url) == bool(args.file):
        ap.error("give exactly one of --url or --file")
    if args.url:
        def run():
            with urllib.request.urlopen(args.url, timeout=30) as r:
                return r.read().decode("utf-8", "replace")
        name = args.url
    else:
        run = lambda: pathlib.Path(args.file).read_text()
        name = args.file
    watch([Check(name, run, args.interval)],
          lambda n, v: print(f"[changed] {n}: {str(v)[:200]}"),
          rounds=args.rounds)

if __name__ == "__main__":
    main()
