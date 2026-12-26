"""firing decide | study | report | prepare"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from . import launches, report, sales, study, workbook


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="firing", description="Decide which new products to keep making, after their first week.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("decide", help="your new products: keep, look again or stop")
    c.add_argument("file", type=Path, nargs="?", help="CSV with date, order, product, units, amount (default: the sample brand)")
    c.add_argument("--channel", help="only one channel, such as Amazon, if the file has a channel column")
    c.add_argument("--since", type=date.fromisoformat, help="products first sold on or after this day are new")
    c.add_argument("--excel", type=Path, help="also save the launch tracker as an Excel file")
    sub.add_parser("study", help="run the test on real launches")
    sub.add_parser("report", help="write the results, chart, tracker and page")
    q = sub.add_parser("prepare", help="rebuild data/ from the original workbook")
    q.add_argument("workbook", type=Path)
    x = p.parse_args(argv)
    try:
        cfg, data = report.config(x.root), x.root / "data"
        if x.cmd == "decide":
            goods = sales.load(x.file or data / "sample_brand.csv", x.channel)
            rows = launches.decide(goods, cfg["decision"], x.since.toordinal() if x.since else None)
            print(report.memo(rows, cfg["decision"]))
            if x.excel:
                workbook.write(goods, rows, cfg["decision"], x.excel)
                logging.info("saved %s", x.excel)
        elif x.cmd == "study":
            s = study.run(sales.load(data / "sales.csv.gz"), sales.load_names(data / "products.csv"), cfg["study"])
            print(f"{s['launches']} launches. Picking a third by luck finds {s['chance']:.0%} of the winners.\n")
            print(f"{'Weeks waited':<16}" + "".join(f"{w:>6}" for w in s["weeks"]))
            for k, v in s["rules"].items():
                print(f"{study.RULES[k]:<16}" + "".join(f"{y:>6.0%}" for y in v.values()))
        elif x.cmd == "report":
            s = report.write(x.root)
            logging.info("%s launches tested", s["launches"])
        else:
            logging.info("saved %s sales lines", f"{sales.prepare(x.workbook, data):,}")
    except (ValueError, FileNotFoundError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
