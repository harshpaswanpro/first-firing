"""One picture for the README."""
from __future__ import annotations

from pathlib import Path


def draw(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, soft, clay, pale = "#2b2320", "#6d605a", "#a8431c", "#cdb9ae"
    w = s["weeks"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 3.9), dpi=150, gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.42})
    y = [100 * s["rules"]["sales"][str(k)] for k in w]
    a.plot(w, y, color=clay, lw=2, marker="o", ms=8)
    for x, v in zip(w, y, strict=True):
        if x in (w[0], 4, w[-1]):
            a.annotate(f"{v:.0f}%", (x, v), (0, 11), textcoords="offset points", ha="center", fontsize=13, fontweight="bold", color=ink)
    a.set_ylim(0, 100)
    a.set_xticks(w)
    a.set_xlabel("Weeks you wait before deciding", fontsize=11, color=soft)
    a.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
    a.grid(axis="y", color="#e9e1dc", lw=0.8)
    a.set_title("Winners found, ranking by money taken", loc="left", fontsize=12.5, fontweight="bold", color=ink, pad=12)
    names, v = [s["names"][k] for k in s["rules"]], [100 * r[str(w[0])] for r in s["rules"].values()]
    b.barh(range(len(v)), v, color=[clay, pale, pale], height=0.5)
    for i, x in enumerate(v):
        b.text(x + 1.5, i, f"{x:.0f}%", va="center", fontsize=13, fontweight="bold", color=ink)
    b.set_yticks(range(len(v)), names, fontsize=11, color=ink)
    b.invert_yaxis()
    b.set_xlim(0, 80)
    b.set_xticks([])
    c = 100 * s["chance"]
    b.axvline(c, color=ink, lw=1.2, ls=(0, (4, 3)))
    b.text(c, 2.62, f"luck: {c:.0f}%", ha="center", va="top", fontsize=10, color=soft)
    b.set_title("Winners found after one week, by what you count", loc="left", fontsize=12.5, fontweight="bold", color=ink, pad=12, x=-0.32)
    for ax in (a, b):
        ax.tick_params(length=0, colors=soft)
        for side in ax.spines.values():
            side.set_visible(False)
    b.tick_params(axis="y", colors=ink)
    fig.savefig(path, facecolor="white", bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
