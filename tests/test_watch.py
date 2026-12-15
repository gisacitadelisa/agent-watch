import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from agent_watch import Check, watch

def test_reports_only_on_change():
    values = iter(["a", "a", "b", "b", "c"])
    seen = []
    sent = watch([Check("x", lambda: next(values), 0)],
                 lambda n, v: seen.append(v), rounds=5, sleep=lambda s: None)
    assert seen == ["a", "b", "c"] and sent == 3

def test_broken_check_reports_error_once():
    def boom():
        raise RuntimeError("down")
    seen = []
    watch([Check("y", boom, 0)], lambda n, v: seen.append(v),
          rounds=3, sleep=lambda s: None)
    assert seen == ["error: down"]
