"""Writes everything the study and the sample launch list produce."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import yaml

from . import chart, launches, sales, study, workbook


def config(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))
    d, s = cfg["decision"], cfg["study"]
    if not isinstance(d["days"], int) or d["days"] < 1:
        raise ValueError("config.yml: decision.days must be a whole number, 1 or more")
    if not 0 < d["one_order"] < 1:
        raise ValueError("config.yml: decision.one_order must be between 0 and 1")
    if s["weeks"] != sorted(set(s["weeks"])) or 7 * s["weeks"][-1] > s["later_days"][0]:
        raise ValueError("config.yml: study.weeks must rise and must end before study.later_days begins")
    return cfg


def memo(rows: list[dict], cfg: dict) -> str:
    """The note for the founder."""
    out = [f"New products, judged on money taken in their first {cfg['days']} days"]
    for what in (launches.KEEP, launches.WAIT, launches.STOP, launches.EARLY):
        got = [r for r in rows if r["decision"] == what]
        if got:
            out += ["", f"{what}:"] + [f"  {r['product']:<30}{r['sales']:>9,.0f}{r['pieces']:>7,} pieces" + (f"   {r['warning']}" if r["warning"] else "") for r in got]
    return "\n".join(out)


def summary(root: Path) -> dict:
    cfg, d = config(root), root / "data"
    s = study.run(sales.load(d / "sales.csv.gz"), sales.load_names(d / "products.csv"), cfg["study"])
    rows = launches.decide(sales.load(d / "sample_brand.csv"), cfg["decision"])
    return s | {"sample": [r | {"start": str(date.fromordinal(r["start"]))} for r in rows]}


def write(root: Path) -> dict:
    cfg, s = config(root), summary(root)
    for d in ("reports", "assets", "docs"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports" / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf8", newline="\n")
    chart.draw(s, root / "assets" / "findings.png")
    goods = sales.load(root / "data" / "sample_brand.csv")
    workbook.write(goods, launches.decide(goods, cfg["decision"]), cfg["decision"], root / "reports" / "launch_tracker.xlsx")
    page = (Path(__file__).parent / "site.html").read_text(encoding="utf8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError("site.html must hold /*DATA*/null exactly once")
    carry = {k: s[k] for k in ("launches", "chance", "weeks", "rules", "batches")}
    (root / "docs" / "index.html").write_text(page.replace("/*DATA*/null", json.dumps(carry, separators=(",", ":"))), encoding="utf8", newline="\n")
    return s
