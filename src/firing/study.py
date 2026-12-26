"""Can a product's first weeks tell you whether to keep making it? Tested on real launches."""
from __future__ import annotations

import random
from collections import defaultdict
from datetime import date

from .launches import later, pick, signs, start, third
from .sales import Line

RULES = {"sales": "Money taken", "orders": "Orders", "pieces": "Pieces sold"}


def quarter(day: int) -> str:
    d = date.fromordinal(day)
    return f"{d.year} Q{(d.month + 2) // 3}"


def launches(goods: dict[str, list[Line]], cfg: dict) -> dict[str, list[dict]]:
    """Launches by quarter, with what was known early and what happened later. A product needs a few orders in its first week to count."""
    out = defaultdict(list)
    for p, v in goods.items():
        if signs(v, 7)["orders"] < cfg["min_orders"]:
            continue
        r = {"product": p, "later": later(v, *cfg["later_days"])}
        for w in cfg["weeks"]:
            r |= {f"{k}{w}": x for k, x in signs(v, 7 * w).items()}
        out[quarter(start(v))].append(r)
    return dict(sorted(out.items()))


def hits(groups: dict[str, list[dict]], by: str) -> tuple[int, int]:
    """Pick the best third of each quarter early. How many were in the best third later?"""
    right = picked = 0
    for rows in groups.values():
        best = {r["product"] for r in pick(rows, "later")}
        right += sum(r["product"] in best for r in pick(rows, by))
        picked += third(len(rows))
    return right, picked


def spread(groups: dict[str, list[dict]], pairs: dict[str, tuple[str, str | None]], rounds: int, seed: int = 7) -> dict[str, list[float]]:
    """Likely ranges, from redrawing the products of each quarter. A pair gives the range of the gap between two rules."""
    rng, draws = random.Random(seed), {k: [] for k in pairs}
    need = {x for p in pairs.values() for x in p if x}
    for _ in range(rounds):
        g = {q: [r | {"product": f"{r['product']}/{i}"} for i, r in enumerate(rng.choices(rows, k=len(rows)))] for q, rows in groups.items()}
        got = {x: (h := hits(g, x))[0] / h[1] for x in need}
        for k, (a, b) in pairs.items():
            draws[k].append(got[a] - (got[b] if b else 0))
    return {k: [round(sorted(v)[int(rounds * 0.025)], 3), round(sorted(v)[int(rounds * 0.975) - 1], 3)] for k, v in draws.items()}


def missed(groups: dict[str, list[dict]], by: str) -> dict:
    """The risk of stopping too soon: how many of the worst third early were in the best third later."""
    bad = n = 0
    for rows in groups.values():
        best = {r["product"] for r in pick(rows, "later")}
        worst = sorted(rows, key=lambda r: (r[by], r["product"]))[: third(len(rows))]
        bad += sum(r["product"] in best for r in worst)
        n += len(worst)
    return {"stopped": n, "winners_lost": bad, "share": round(bad / n, 4)}


def batches(groups: dict[str, list[dict]], names: dict[str, str], each: int = 9, tries: int = 6000) -> list[dict]:
    """Nine products from one quarter for each round of the page. Drawn at random until the round is typical: the first week finds two of the three winners."""
    out, used = [], set()
    for q in sorted(groups, key=lambda k: (-len(groups[k]), k)):
        rows, rng = [r for r in groups[q] if r["sales1"] >= 20 and r["later"] >= 0], random.Random(q)
        for _ in range(tries):
            nine = rng.sample(rows, each)
            nm = [names[r["product"]] for r in nine]
            best = pick(nine, "later")
            clear = best[-1]["later"] >= 1.3 * sorted(r["later"] for r in nine)[-4]
            money, pieces = ({r["product"] for r in pick(nine, k)} for k in ("sales1", "pieces1"))
            win = {r["product"] for r in best}
            first = sorted((r["sales1"] for r in nine), reverse=True)
            if clear and len(money & win) == 2 and len(pieces & win) <= 1 and first[2] >= 1.1 * first[3] and max(map(len, nm)) <= 32 and len({n.split()[0] for n in nm}) == each and not used & {r["product"] for r in nine}:
                used |= {r["product"] for r in nine}
                out.append({"quarter": q, "items": [{"name": n.capitalize(), "sales": round(r["sales1"]), "pieces": r["pieces1"], "later": round(r["later"]), "best": r["product"] in win} for r, n in zip(nine, nm, strict=True)]})
                break
        if len(out) == 3:
            return out
    raise ValueError("could not find three typical rounds in this data")


def run(goods: dict[str, list[Line]], names: dict[str, str], cfg: dict) -> dict:
    g, weeks = launches(goods, cfg), cfg["weeks"]
    n = sum(map(len, g.values()))
    a, z = weeks[0], weeks[-1]
    pairs = {f"{k}{w}": (f"{k}{w}", None) for k in RULES for w in (a, z)} | {"money_over_pieces": (f"sales{a}", f"pieces{a}"), "last_over_first": (f"sales{z}", f"sales{a}")}
    rules = {k: {str(w): round((h := hits(g, f"{k}{w}"))[0] / h[1], 4) for w in weeks} for k in RULES}
    strict = {str(m): {k: round((h := hits(launches(goods, cfg | {"min_orders": m}), f"{k}{a}"))[0] / h[1], 4) for k in RULES} for m in (1, 5)}
    held = sum(r["later"] for rows in g.values() for r in pick(rows, "later")) / sum(r["later"] for rows in g.values() for r in rows)
    return {"products": len(goods), "launches": n, "picked": hits(g, f"sales{a}")[1], "quarters": {q: len(v) for q, v in g.items()}, "chance": round(sum(third(len(v)) ** 2 / len(v) for v in g.values()) / sum(third(len(v)) for v in g.values()), 4), "best_third_holds": round(held, 4),
            "weeks": weeks, "rules": rules, "names": RULES, "ranges": spread(g, pairs, cfg["redraws"]), "stopping": missed(g, f"sales{a}"), "other_minimums": strict, "batches": batches(g, names)}
