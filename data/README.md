# Data

All three files are cut down from [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) by Daqing Chen (UCI Machine Learning Repository, 2012), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## sales.csv.gz

142,976 sales lines for 970 products first sold between March 2010 and June 2011. Each product has its first 26 weeks.

| Column | Meaning |
|---|---|
| `date` | Day of the sale |
| `order` | New number that replaces the invoice number |
| `product` | Stock code |
| `units` | Pieces, below zero for a return or cancelled order |
| `amount` | Pieces times price, in British pounds |

Changes from the original: customer numbers, countries and times of day are left out. So are lines with no price, and stock codes that are not products (postage, fees and similar). The original repeats 1 to 9 December 2010 on two sheets, and I kept it once.

To rebuild it, download the workbook and run:

```
firing prepare online_retail_II.xlsx
```

## products.csv

The name used most often for each stock code.

## sample_brand.csv

16 of those products, 4 old and 12 new, in the layout your own file should have. Orders are renumbered as "Bill 1".
