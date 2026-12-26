import json
import re

import openpyxl
import pytest

from firing import launches, sales, study
from firing.__main__ import main


def same(a, b):
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    return a == pytest.approx(b, abs=1e-3) if isinstance(a, float) else a == b


def test_saved_results_are_current(root, fresh):
    assert same(json.loads(json.dumps(fresh)), json.loads((root / "reports" / "summary.json").read_text(encoding="utf8")))


def test_the_headline(fresh):
    r, g = fresh["rules"], fresh["ranges"]
    assert r["sales"]["1"] > r["pieces"]["1"] and g["money_over_pieces"][0] > 0.1
    assert g["sales1"][0] > fresh["chance"] + 0.2
    assert 0 < r["sales"]["8"] - r["sales"]["1"] < 0.1
    for v in fresh["other_minimums"].values():
        assert v["sales"] > v["pieces"] + 0.1


def test_hits_counts_by_hand():
    rows = [{"product": str(i), "early": e, "later": n} for i, (e, n) in enumerate([(9, 9), (8, 1), (1, 8), (1, 1), (0, 0), (0, 0)])]
    assert study.hits({"q": rows}, "early") == (1, 2)
    assert study.missed({"q": rows}, "early") == {"stopped": 2, "winners_lost": 0, "share": 0.0}


def test_the_rounds_on_the_page_are_real_and_typical(fresh, goods, root):
    names = {n.capitalize(): p for p, n in sales.load_names(root / "data" / "products.csv").items()}
    assert len(fresh["batches"]) == 3
    for b in fresh["batches"]:
        x = b["items"]
        assert len(x) == 9 and sum(i["best"] for i in x) == 3
        assert min(i["later"] for i in x if i["best"]) > max(i["later"] for i in x if not i["best"])
        assert sum(i["best"] for i in sorted(x, key=lambda i: -i["sales"])[:3]) == 2
        s = launches.signs(goods[names[x[0]["name"]]], 7)
        assert (round(s["sales"]), s["pieces"]) == (x[0]["sales"], x[0]["pieces"])


def test_the_page_carries_its_data(root, fresh):
    page = (root / "docs" / "index.html").read_text(encoding="utf8")
    assert "/*DATA*/null" not in page and f'"launches":{fresh["launches"]}' in page
    assert "<script src" not in page and not re.search(r"https?://", page)


def test_the_tracker_has_formulas(root):
    wb = openpyxl.load_workbook(root / "reports" / "launch_tracker.xlsx")
    assert wb.sheetnames == ["Launches", "Sales"]
    assert all(str(wb["Launches"].cell(7, c).value).startswith("=IF(") for c in range(3, 9))


def test_commands(root, capsys, tmp_path):
    for cmd in (["decide", "--excel", str(tmp_path / "t.xlsx")], ["study"]):
        assert main(["--root", str(root), *cmd]) == 0
    text = capsys.readouterr().out
    assert "Keep making:" in text and "Pieces sold" in text and (tmp_path / "t.xlsx").exists()
    assert main(["--root", str(root), "decide", str(tmp_path / "none.csv")]) == 1
    assert main(["--root", str(root), "decide", "--channel", "Amazon"]) == 1
