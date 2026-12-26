"""The launch tracker. Paste sales in the yellow cells; ranks, decisions and warnings are formulas."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from .launches import EARLY, KEEP, STOP, WAIT
from .sales import Line

SPARE = 400  # empty rows ready for more sales


def write(goods: dict[str, list[Line]], rows: list[dict], cfg: dict, path: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.chart import BarChart, Reference
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    head, pale = PatternFill("solid", fgColor="8C3B1E"), PatternFill("solid", fgColor="FFF3D1")
    new = {r["product"] for r in rows}
    lines = sorted((x.day, x.order, p, x.units, x.amount) for p, v in goods.items() if p in new for x in v)
    wb = Workbook()
    top = wb.active
    top.title = "Launches"
    data = wb.create_sheet("Sales")
    data.append(["Date", "Order", "Product", "Units", "Amount", "In first days"])
    n, a, z = len(lines) + SPARE + 1, 7, 6 + len(rows) + 15
    for i in range(2, n + 1):
        x = lines[i - 2] if i - 2 < len(lines) else None
        data.append([date.fromordinal(x[0]), *x[1:]] if x else [None] * 5)
        data.cell(i, 6, f'=IF(A{i}="","",IF(A{i}<SUMIFS(Launches!$B${a}:$B${z},Launches!$A${a}:$A${z},C{i})+Launches!$B$2,1,0))')

    def col(c):
        return f"Sales!${c}$2:${c}${n}"

    top.append(["Launch tracker"])
    top.append(["Judge each product on its first", cfg["days"], "days"])
    top.append(["Warn when one order is over", cfg["one_order"], "of its first sales"])
    top.append(["Last day of sales", f"=MAX({col('A')})"])
    top.append([])
    top.append(["Product", "Launched", "First sales", "Pieces", "Biggest order", "Rank", "Decision", "Warning", "Owner", "Next step"])
    for i in range(a, z + 1):
        r = rows[i - a] if i - a < len(rows) else None
        top.cell(i, 1, r and r["product"]).fill = pale
        top.cell(i, 2, r and date.fromordinal(r["start"])).fill = pale
        cond = f"{col('C')},$A{i},{col('F')},1"
        top.cell(i, 3, f'=IF($A{i}="","",SUMIFS({col("E")},{cond}))')
        top.cell(i, 4, f'=IF($A{i}="","",SUMIFS({col("D")},{cond}))')
        # one row per order and product is enough here: orders rarely list a product twice
        top.cell(i, 5, f'=IF($A{i}="","",IF(C{i}<=0,0,SUMPRODUCT(MAX(({col("C")}=$A{i})*({col("F")}=1)*{col("E")}))/C{i}))')
        top.cell(i, 6, f'=IF(OR($A{i}="",$B$4-B{i}+1<$B$2),"",COUNTIFS($C${a}:$C${z},">"&C{i},$B${a}:$B${z},"<="&($B$4-$B$2+1))+1)')
        size = f"COUNT($F${a}:$F${z})"
        top.cell(i, 7, f'=IF($A{i}="","",IF(F{i}="","{EARLY}",IF({size}<3,"{WAIT}",IF(F{i}<=ROUND({size}/3,0),"{KEEP}",IF(F{i}>{size}-ROUND({size}/3,0),"{STOP}","{WAIT}")))))')
        top.cell(i, 8, f'=IF(OR($A{i}="",F{i}=""),"",IF(E{i}>$B$3,"One order is "&TEXT(E{i},"0%")&" of its sales",""))')
        for c, f in ((2, "d mmm yyyy"), (3, "#,##0"), (4, "#,##0"), (5, "0%")):
            top.cell(i, c).number_format = f
        for c in (9, 10):
            top.cell(i, c).fill = pale
    who = DataValidation(type="list", formula1='"Founder,Design,Vendor,Marketplace,Marketing"', allow_blank=True)
    top.add_data_validation(who)
    who.add(f"I{a}:I{z}")
    for text, color in ((KEEP, "CDE7D8"), (STOP, "F4CDBE")):
        top.conditional_formatting.add(f"G{a}:G{z}", FormulaRule(formula=[f'$G{a}="{text}"'], fill=PatternFill("solid", bgColor=color)))
    bars = BarChart()
    bars.type, bars.title, bars.height, bars.width, bars.legend = "bar", "First sales by product", 11, 18, None
    bars.add_data(Reference(top, min_col=3, min_row=a - 1, max_row=a + len(rows) - 1), titles_from_data=True)
    bars.set_categories(Reference(top, min_col=1, min_row=a, max_row=a + len(rows) - 1))
    bars.x_axis.scaling.orientation, bars.x_axis.delete, bars.y_axis.delete, bars.gapWidth = "maxMin", False, False, 60
    top.add_chart(bars, "L2")
    for c in ("B2", "B3"):
        top[c].fill = pale
    top["B3"].number_format, top["B4"].number_format = "0%", "d mmm yyyy"
    top["A1"].font = Font(bold=True, size=16)
    for r in data[f"A2:E{n}"]:
        r[0].number_format = "yyyy-mm-dd"
        for c in r:
            c.fill = pale
    for sheet, row, widths in ((top, 6, (32, 14, 12, 9, 14, 7, 15, 30, 14, 34)), (data, 1, (12, 10, 32, 8, 11, 13))):
        for i, w in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(i)].width = w
        for c in sheet[row]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), head
        sheet.freeze_panes = f"A{row + 1}"
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
