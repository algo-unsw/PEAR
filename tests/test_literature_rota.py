"""The literature-search rota (tools/literature_rota.py) must not drift: the values are
pinned, so a change of hash or start date fails here."""

import importlib.util
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("literature_rota", ROOT / "tools" / "literature_rota.py")
rota = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rota)


def test_dates_follow_the_rota():
    assert rota.date_value(date(2026, 12, 29)) == 0
    assert rota.date_value(date(2026, 12, 30)) == 1
    assert rota.date_value(date(2027, 1, 1)) == 3
    assert rota.date_value(date(2027, 1, 27)) == 29
    assert rota.date_value(date(2027, 1, 28)) == 0


def test_problem_values_are_pinned():
    assert rota.problem_value("target-set-selection") == 0
    assert rota.problem_value("subset-sum") == 5
    assert rota.problem_value("vertex-cover") == 28


def test_every_problem_is_due_once_per_cycle():
    data = ROOT / "data"
    start = date(2027, 3, 10)
    seen = [p for i in range(rota.CYCLE) for p in rota.due(start + timedelta(days=i), data)]
    assert sorted(seen) == rota.problem_ids(data)
