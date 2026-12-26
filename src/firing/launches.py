"""Ranks new products on the same first days of their life."""
from __future__ import annotations

from collections import defaultdict

from .sales import Line

KEEP, WAIT, STOP, EARLY = "Keep making", "Look again", "Stop for now", "Too early"


def start(lines: list[Line]) -> int:
    """The day a product first sold."""
    return min((x.day for x in lines if x.units > 0), default=lines[0].day)


def signs(lines: list[Line], days: int) -> dict:
    """What you could know this many days after launch. Later sales are never read."""
    s = start(lines)
    early = [x for x in lines if s <= x.day < s + days]
    by: dict[str, float] = defaultdict(float)
    for x in early:
        by[x.order] += x.amount
    sold = sum(v for v in by.values() if v > 0)
    return {"sales": round(sum(by.values()), 2), "pieces": sum(x.units for x in early), "orders": len({x.order for x in early if x.units > 0}), "biggest": round(max(by.values()) / sold, 4) if sold > 0 else 0.0}


def later(lines: list[Line], a: int, b: int) -> float:
    s = start(lines)
    return round(sum(x.amount for x in lines if s + a <= x.day < s + b), 2)


def third(n: int) -> int:
    return max(1, round(n / 3))


def pick(rows: list[dict], by: str) -> list[dict]:
    """The best third by one sign. Ties go to the lower product code, so the answer never changes between runs."""
    return sorted(rows, key=lambda r: (-r[by], r["product"]))[: third(len(rows))]


def decide(goods: dict[str, list[Line]], cfg: dict, since: int | None = None) -> list[dict]:
    """The launch list for one brand: keep, look again or stop, with one warning when a single order did most of the work."""
    first, last = min(x.day for v in goods.values() for x in v), max(x.day for v in goods.values() for x in v)
    since = since or first + cfg["settle_days"]
    rows = [{"product": p, "start": start(v), "age": last - start(v) + 1, **signs(v, cfg["days"])} for p, v in goods.items() if start(v) >= since]
    if not rows:
        raise ValueError("no product in this file is new. Use --since with an earlier date")
    ready = [r for r in rows if r["age"] >= cfg["days"]]
    order = sorted(ready, key=lambda r: (-r["sales"], r["product"]))
    n = third(len(ready)) if len(ready) >= 3 else 0
    for i, r in enumerate(order):
        r["decision"] = KEEP if i < n else STOP if n and i >= len(ready) - n else WAIT
        r["warning"] = f"One order is {r['biggest']:.0%} of its sales" if r["biggest"] > cfg["one_order"] and r["orders"] > 1 else "Only one order so far" if r["orders"] == 1 else ""
    young = [r | {"decision": EARLY, "warning": f"On sale for {r['age']} of {cfg['days']} days"} for r in rows if r["age"] < cfg["days"]]
    return order + sorted(young, key=lambda r: r["product"])
