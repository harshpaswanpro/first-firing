"""Reads sales lines and refuses files that would give a wrong answer."""
from __future__ import annotations

import csv
import gzip
import io
import math
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path

NEED = ("date", "order", "product", "units", "amount")


@dataclass(frozen=True, slots=True)
class Line:
    day: int  # date as a plain number, so windows are simple sums
    order: str
    units: int  # below zero for a return
    amount: float


def _read(path: Path) -> str:
    raw = path.read_bytes()
    return (gzip.decompress(raw) if path.suffix == ".gz" else raw).decode("utf-8-sig")


def load(path: Path, channel: str | None = None) -> dict[str, list[Line]]:
    """Every product with its sales, oldest first. A channel column is optional."""
    rows = csv.DictReader(io.StringIO(_read(path)))
    names = rows.fieldnames or []
    missing = [c for c in NEED if c not in names]
    if missing:
        raise ValueError(f"{path.name} has no column called {', '.join(missing)}. It needs {', '.join(NEED)}")
    if channel and "channel" not in names:
        raise ValueError(f"{path.name} has no channel column, so it cannot be split by channel")
    out: dict[str, list[Line]] = defaultdict(list)
    for n, r in enumerate(rows, 2):
        if channel and (r["channel"] or "").strip().lower() != channel.strip().lower():
            continue
        try:
            x = Line(date.fromisoformat(r["date"].strip()).toordinal(), r["order"].strip(), int(r["units"]), float(r["amount"]))
        except (ValueError, AttributeError, TypeError) as err:
            raise ValueError(f"line {n}: {err}") from None
        product = (r["product"] or "").strip()
        if not x.order or not product:
            raise ValueError(f"line {n}: order and product cannot be empty")
        if not math.isfinite(x.amount) or x.units * x.amount < 0:
            raise ValueError(f"line {n}: units and amount must both be above zero for a sale, or both below zero for a return")
        out[product].append(x)
    if not out:
        raise ValueError(f"{path.name} has no sales" + (f" for the channel {channel}" if channel else " in it"))
    for lines in out.values():
        lines.sort(key=lambda x: x.day)
    return dict(out)


def load_names(path: Path) -> dict[str, str]:
    return {r["product"]: r["name"] for r in csv.DictReader(io.StringIO(_read(path)))}


def prepare(workbook: Path, folder: Path, first: str = "2010-03-01", last: str = "2011-06-10", follow: int = 182) -> int:
    """Cuts the original workbook down to new products and their first half year."""
    import re
    from collections import Counter

    from openpyxl import load_workbook

    goods: dict[str, list] = defaultdict(list)
    names: dict[str, Counter] = defaultdict(Counter)
    for i, sheet in enumerate(load_workbook(workbook, read_only=True).worksheets):
        for inv, code, name, qty, at, price, *_ in sheet.iter_rows(min_row=2, values_only=True):
            code, day = str(code).upper(), at.date().isoformat()
            # The two sheets repeat 1 to 9 December 2010. Keep the second copy only
            if i == 0 and day >= "2010-12-01" or not re.fullmatch(r"\d{5}[A-Z]{0,2}", code) or not price or price < 0 or not qty:
                continue
            goods[code].append((day, str(inv), int(qty), round(qty * price, 2)))
            if name:
                names[code][" ".join(str(name).split())] += 1
    order: dict[str, str] = {}
    rows, kept = [], []
    for code, lines in sorted(goods.items()):
        sold = [x[0] for x in lines if x[2] > 0]
        if not sold or not first <= min(sold) <= last:
            continue
        start = date.fromisoformat(min(sold)).toordinal()
        kept.append((code, names[code].most_common(1)[0][0] if names[code] else code))
        rows += [(d, order.setdefault(o, f"O{len(order) + 1}"), code, q, v) for d, o, q, v in sorted(lines) if 0 <= date.fromisoformat(d).toordinal() - start < follow]
    for name, head, body in (("sales.csv.gz", NEED, rows), ("products.csv", ("product", "name"), kept)):
        text = io.StringIO()
        w = csv.writer(text, lineterminator="\n")
        w.writerow(head)
        w.writerows(body)
        raw = text.getvalue().encode()
        (folder / name).write_bytes(gzip.compress(raw, 9, mtime=0) if name.endswith(".gz") else raw)
    return len(rows)
