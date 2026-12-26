# First Firing: can week one pick your next hit?

> **Which new products will be hits?** Keep the third that took the most money in week one and you hold 63% of them.

**You launch a batch of new products. After seven days, which ones do you keep making?** This project tests the answer on 654 real product launches, then turns it into a tracker a small home and gift brand can use every week.

**[Fire the kiln](https://harshpaswanpro.github.io/first-firing/)** (works on a phone too)

![Tour of the page: pick three pots, fire the kiln, and see which come out glazed](assets/tour.gif)

## The short version

- **One week tells you most of it.** Keep the third of new products that took the most money in week one, and you already hold 63% of the later hits. Luck would give 33%.
- **Waiting adds little.** After four weeks the figure is 69%, and after eight weeks 71%.
- **Count money, not pieces.** Ranked by pieces sold, week one finds only 43% of the hits. Cheap things sell in piles and look like winners.

![Two charts: hits found by weeks waited, and by what you count](assets/findings.png)

| How you choose after one week | Later hits found | Likely range |
|---|---:|---:|
| Most money taken | 63% | 56% to 67% |
| Most orders | 61% | |
| Most pieces sold | 43% | 37% to 49% |
| Luck | 33% | |

A "hit" is a product in the best third of its launch quarter for money taken from week 9 to week 26. Those hits took 73% of all the money in that period.

**One warning:** the week-one list still misses hits. Of the 218 weakest starters, 21 became hits later, about one in ten. So "stop" means "do not reorder yet", not "never again".

## What you do on the page

1. **Pick.** Nine clay pots stand in a kiln. Each is a real new product, with its first week of sales on the tag. Choose the three you would keep making.
2. **Fire.** Hold the button. The kiln heats up while 26 weeks of sales go by.
3. **Open.** The hits come out glazed. The rest come out cracked.
4. **Learn.** Tall vases filled with glaze show how little waiting helps, and why money beats pieces.

The products and sales are real. The shape of each pot is decoration. I chose three batches where the rule finds two of the three hits, because that is close to its usual result. Everything is drawn live in the browser with no 3D library, photo or downloaded model.

## Use it on your own launches

Put your sales in a CSV file with five columns: `date`, `order`, `product`, `units`, `amount`. Add a `channel` column if you sell in more than one place, such as Amazon and Myntra.

```
firing decide sales.csv --excel tracker.xlsx
firing decide sales.csv --channel Amazon
```

```
New products, judged on money taken in their first 7 days

Keep making:
  Regency teapot roses              1,298    148 pieces
  Jumbo bag vintage leaf            1,024    526 pieces
  ...
Stop for now:
  Parisienne sewing box               366     31 pieces
  ...
```

It warns you when one large order makes up more than half of a product's first sales. That matters: in this data one storage jar "sold" 74,215 pieces in a single order that was cancelled the same day.

[reports/launch_tracker.xlsx](reports/launch_tracker.xlsx) gives the same decisions with live formulas. Change the number of days in one cell and every rank and decision updates. It also has columns for an owner and a next step.

| Command | What it does |
|---|---|
| `firing decide` | Your new products: keep making, look again or stop for now |
| `firing study` | Runs the test on the 654 launches again |
| `firing report` | Rebuilds the results, chart, tracker and page |
| `firing prepare` | Rebuilds the data files from the original workbook |

The limits are in [config.yml](config.yml).

## Run it

```
pip install -e ".[dev]"
firing decide
pytest -q
```

## How the test works

I took every product first sold between March 2010 and June 2011 that got at least three orders in its first week. Products launched in the same quarter compete with each other, so a Christmas launch is never compared with a spring one. Each rule sees only the first weeks. It is then scored on weeks 9 to 26, which it never sees.

The likely range comes from redrawing the launches 1,000 times. In those redraws, money beat pieces by 12 to 26 points, and waiting eight weeks beat waiting one by 4 to 13 points.

**Does the headline depend on my limits?** Not much. If one order in week one is enough to count as a launch, money finds 66% and pieces 51%. If five are needed, it is 63% and 42%.

## What this cannot tell you

- This is **one UK gift shop from 2009 to 2011**, and many of its customers were wholesalers. An Indian brand on Amazon, Myntra or quick commerce may behave differently, so test the rule on your own old launches first.
- "New" means first seen in the data. Some products may be old ones that came back, or a new colour of an old one.
- It counts sales, **not profit**. A product with a thin margin can be a hit here.
- It cannot see products that sold out, or adverts that pushed one product more than another.
- Waiting has a cost, such as unsold stock and lost time. I did not put a price on it.

## Data

[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) by Daqing Chen, UCI Machine Learning Repository, CC BY 4.0. See [data/README.md](data/README.md) for what I kept and changed.

This is an independent student project, built with AI assistance. It is not connected with the shop in the data or any other company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
