import pytest

from firing import sales

HEAD = "date,order,product,units,amount\n"


def write(tmp_path, text):
    p = tmp_path / "s.csv"
    p.write_text(text, encoding="utf8")
    return p


def test_reads_sales_and_returns_in_date_order(tmp_path):
    got = sales.load(write(tmp_path, HEAD + "2026-01-03,B2,Mug,-1,-300\n2026-01-01,B1,Mug,2,600\n"))
    assert [(x.order, x.units, x.amount) for x in got["Mug"]] == [("B1", 2, 600), ("B2", -1, -300)]


@pytest.mark.parametrize("row", ["2026-13-01,B1,Mug,1,300", "2026-01-01,,Mug,1,300", "2026-01-01,B1,,1,300", "2026-01-01,B1,Mug,1,-300", "2026-01-01,B1,Mug,1,nan", "2026-01-01,B1,Mug,1.5,300", "2026-01-01,B1"])
def test_refuses_bad_lines_and_says_where(tmp_path, row):
    with pytest.raises(ValueError, match="line 2"):
        sales.load(write(tmp_path, HEAD + row + "\n"))


def test_refuses_a_file_without_the_columns_or_without_sales(tmp_path):
    with pytest.raises(ValueError, match="units, amount"):
        sales.load(write(tmp_path, "date,order,product\n"))
    with pytest.raises(ValueError, match="no sales"):
        sales.load(write(tmp_path, HEAD))


def test_one_channel_at_a_time(tmp_path):
    p = write(tmp_path, "date,order,product,units,amount,channel\n2026-01-01,B1,Mug,1,300,Amazon\n2026-01-01,B2,Mug,1,280,Myntra\n")
    assert len(sales.load(p, "amazon")["Mug"]) == 1
    with pytest.raises(ValueError, match="Blinkit"):
        sales.load(p, "Blinkit")
    with pytest.raises(ValueError, match="no channel column"):
        sales.load(write(tmp_path, HEAD + "2026-01-01,B1,Mug,1,300\n"), "Amazon")
