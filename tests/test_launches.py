import pytest

from firing import launches
from firing.launches import EARLY, KEEP, STOP, WAIT
from firing.sales import Line

CFG = {"days": 7, "settle_days": 28, "one_order": 0.5}


def test_signs_never_read_later_sales():
    now = [Line(100, "A", 2, 50.0), Line(106, "B", 1, 25.0)]
    after = now + [Line(107, "C", 900, 9000.0), Line(150, "D", -1, -25.0)]
    assert launches.signs(now, 7) == launches.signs(after, 7) == {"sales": 75.0, "pieces": 3, "orders": 2, "biggest": 0.6667}


def test_a_cancelled_giant_order_does_not_count():
    s = launches.signs([Line(1, "A", 74215, 77183.6), Line(1, "A-back", -74215, -77183.6), Line(2, "B", 3, 3.12)], 7)
    assert s["sales"] == 3.12 and s["pieces"] == 3


def test_later_window_starts_and_ends_where_it_says():
    lines = [Line(10, "A", 1, 1.0), Line(65, "B", 1, 2.0), Line(66, "C", 1, 4.0), Line(191, "D", 1, 8.0), Line(192, "E", 1, 16.0)]
    assert launches.later(lines, 56, 182) == 12.0


def brand():
    goods = {"Old": [Line(1, "x", 1, 5.0), Line(80, "y", 1, 5.0)]}
    for i in range(6):
        goods[f"New {i}"] = [Line(40 + i, f"a{i}", 1, 10.0 * (i + 1)), Line(41 + i, f"b{i}", 1, 10.0 * (i + 1))]
    goods["Baby"] = [Line(78, "z", 1, 999.0)]
    return goods


def test_decisions():
    got = {r["product"]: r["decision"] for r in launches.decide(brand(), CFG)}
    assert "Old" not in got and got["Baby"] == EARLY
    assert [got[f"New {i}"] for i in range(6)] == [STOP, STOP, WAIT, WAIT, KEEP, KEEP]


def test_warns_about_one_big_order():
    goods = brand()
    goods["New 5"] = [Line(45, "a", 1, 10.0), Line(45, "b", 50, 500.0)]
    assert "98%" in launches.decide(goods, CFG)[0]["warning"]


def test_says_so_when_nothing_is_new():
    with pytest.raises(ValueError, match="--since"):
        launches.decide({"Old": [Line(1, "x", 1, 5.0)]}, CFG)
    assert launches.decide({"Old": [Line(1, "x", 1, 5.0)]}, CFG | {"days": 1}, since=1)[0]["decision"] == WAIT
