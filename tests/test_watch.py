import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from agent_watch import Check, watch
from agent_watch.cli import _summarize


def test_reports_only_on_change():
    values = iter(["a", "a", "b", "b", "c"])
    seen = []
    sent = watch([Check("x", lambda: next(values), 0)],
                 lambda n, v: seen.append(v), rounds=5, sleep=lambda s: None)
    assert seen == ["a", "b", "c"] and sent == 3


def test_broken_check_reports_error_once_then_recovery():
    outcomes = iter([RuntimeError("down"), RuntimeError("down"), "ok"])
    def flaky():
        outcome = next(outcomes)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome
    seen = []
    watch([Check("y", flaky, 0)], lambda n, v: seen.append(v),
          rounds=3, sleep=lambda s: None)
    assert seen == ["error: down", "ok"]


def test_each_check_keeps_its_own_interval():
    now = [0.0]
    runs = {"fast": 0, "slow": 0}
    def make(key):
        def run():
            runs[key] += 1
            return runs[key]
        return run
    watch(
        [Check("fast", make("fast"), 10), Check("slow", make("slow"), 100)],
        lambda n, v: None,
        rounds=12,
        sleep=lambda s: now.__setitem__(0, now[0] + s),
        clock=lambda: now[0],
    )
    # t=0..110 in 10s steps: fast every pass, slow only at t=0 and t=100
    assert runs == {"fast": 12, "slow": 2}


def test_state_persists_across_restarts(tmp_path):
    state = str(tmp_path / "state.json")
    seen = []
    watch([Check("x", lambda: "same", 0)],
          lambda n, v: seen.append(v), rounds=1,
          sleep=lambda s: None, state_path=state)
    watch([Check("x", lambda: "same", 0)],
          lambda n, v: seen.append(v), rounds=1,
          sleep=lambda s: None, state_path=state)
    watch([Check("x", lambda: "different", 0)],
          lambda n, v: seen.append(v), rounds=1,
          sleep=lambda s: None, state_path=state)
    assert seen == ["same", "different"]
    # state holds digests only, never the watched values
    assert "same" not in pathlib.Path(state).read_text()


def test_summarize_shows_changed_line():
    assert "new line" in _summarize("old line\nkeep", "new line\nkeep")
    assert "hello world" in _summarize(None, "hello world")


def test_digest_is_order_independent():
    from agent_watch.watch import _digest
    assert _digest({"a", "b", "c"}) == _digest({"c", "a", "b"})
    assert _digest({"x": 1, "y": 2}) == _digest({"y": 2, "x": 1})
    assert _digest([1, 2]) != _digest([2, 1])


def test_duplicate_names_rejected():
    try:
        watch([Check("x", lambda: 1, 0), Check("x", lambda: 2, 0)],
              lambda n, v: None, rounds=1, sleep=lambda s: None)
    except ValueError:
        return
    raise AssertionError("duplicate names accepted")


def test_zero_interval_forever_rejected():
    try:
        watch([Check("x", lambda: 1, 0)], lambda n, v: None,
              rounds=None, sleep=lambda s: None)
    except ValueError:
        return
    raise AssertionError("zero interval forever accepted")


def test_failed_report_is_retried_not_lost():
    attempts = []
    def flaky_report(name, value):
        attempts.append(value)
        if len(attempts) == 1:
            raise RuntimeError("telegram down")
    sent = watch([Check("x", lambda: "v", 0)], flaky_report,
                 rounds=2, sleep=lambda s: None)
    assert attempts == ["v", "v"] and sent == 1
