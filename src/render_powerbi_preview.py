#!/usr/bin/env python3
"""Render static previews of the two Power BI pages into powerbi/preview/.

The .pbip project in powerbi/ is the real dashboard. These images only let the README show the pages
without Power BI Desktop. They use the same files and rules as the Power BI model:
  - customers and segments from Data/customers_rfm_segmented.csv
  - cohort retention from metrics/cohort_user_counts.csv (the partial Dec 2009 cohort is left out of averages)

Run from the project root: python src/render_powerbi_preview.py
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "powerbi", "preview")
os.makedirs(OUT, exist_ok=True)

INK, MUTED, GRID, BLUE, GREY, BG = "#0F172A", "#475569", "#E2E8F0", "#0284C7", "#94A3B8", "#F8FAFC"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID})
ORDER = ["Champions", "Loyal Customers", "At Risk", "Hibernating", "Potential Loyalists", "Lost", "New / Recent Customers"]

cust = pd.read_csv(os.path.join(ROOT, "Data", "customers_rfm_segmented.csv"))
seg = cust.groupby("segment").agg(customers=("customer_id", "size"), revenue=("monetary_value", "sum"),
                                  recency=("recency_days", "mean"), orders=("frequency", "mean"),
                                  spend=("monetary_value", "mean")).reindex(ORDER)
seg["pct_cust"] = seg.customers / seg.customers.sum() * 100
seg["pct_rev"] = seg.revenue / seg.revenue.sum() * 100

counts = pd.read_csv(os.path.join(ROOT, "metrics", "cohort_user_counts.csv"), index_col=0)
ret = counts.div(counts["0"], axis=0)
ret.index = pd.to_datetime(ret.index).strftime("%Y-%m")
avg = ret.iloc[1:].mean()                      # leave out the partial Dec 2009 cohort
m1 = avg["1"] * 100


def canvas(title, subtitle):
    fig = plt.figure(figsize=(12.8, 7.2), dpi=100)
    fig.patch.set_facecolor(BG)
    fig.text(0.019, 0.955, title, fontsize=19, color=INK, weight="bold", va="top")
    fig.text(0.019, 0.905, subtitle, fontsize=9.5, color=MUTED, va="top")
    return fig


def panel(fig, x, y, w, h):
    fig.patches.append(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.006", transform=fig.transFigure,
                                      facecolor="white", edgecolor=GRID, linewidth=1, zorder=-1))


def kpi(fig, x, y, w, h, value, label):
    panel(fig, x, y, w, h)
    fig.text(x + 0.012, y + h - 0.03, label, fontsize=9, color=MUTED, va="top")
    fig.text(x + 0.012, y + 0.025, value, fontsize=22, color=INK, weight="bold", va="bottom")


# ---------------------------------------------------------------- page 1: overview
fig = canvas("Online Retail  ·  Customer Segments and Retention",
             "5,878 identified customers of a UK online retailer, Dec 2009 – 9 Dec 2011 (UCI Online Retail II). "
             "RFM reference date: 10 Dec 2011.")
top2 = seg.loc[["Champions", "Loyal Customers"], "pct_rev"].sum()
for i, (v, l) in enumerate([(f"{int(seg.customers.sum()):,}", "Customers"),
                            (f"£{seg.revenue.sum()/1e6:.2f}M", "Revenue (identified customers)"),
                            (f"{top2:.1f}%", "Revenue from Champions + Loyal"),
                            (f"{m1:.1f}%", "Return in month 1 (avg, excl. Dec 2009)")]):
    kpi(fig, 0.019 + i * 0.244, 0.745, 0.231, 0.133, v, l)

panel(fig, 0.019, 0.305, 0.481, 0.417)
fig.text(0.031, 0.705, "Share of customers vs share of revenue by RFM segment", fontsize=10.5, color=INK, weight="bold", va="top")
ax = fig.add_axes([0.15, 0.33, 0.33, 0.33])
y = range(len(ORDER))
ax.barh([i - 0.2 for i in y], seg.pct_cust, height=0.38, color=GREY, label="% of customers")
ax.barh([i + 0.2 for i in y], seg.pct_rev, height=0.38, color=BLUE, label="% of revenue")
for i, (c, r) in enumerate(zip(seg.pct_cust, seg.pct_rev)):
    ax.text(c + 0.8, i - 0.2, f"{c:.1f}%", va="center", fontsize=7.5, color=MUTED)
    ax.text(r + 0.8, i + 0.2, f"{r:.1f}%", va="center", fontsize=7.5, color=INK)
ax.set_yticks(list(y), ORDER, fontsize=8.5)
ax.invert_yaxis()
ax.set_xticks([])
ax.tick_params(length=0)
ax.legend(loc="lower right", frameon=False, fontsize=8)

panel(fig, 0.512, 0.305, 0.469, 0.417)
fig.text(0.524, 0.705, "Segment profile", fontsize=10.5, color=INK, weight="bold", va="top")
cols = ["Segment", "Customers", "Revenue", "% revenue", "Days since\nlast order", "Avg\norders", "Avg\nspend"]
xs = [0.524, 0.655, 0.718, 0.772, 0.830, 0.893, 0.935]
for x, c in zip(xs, cols):
    fig.text(x, 0.655, c, fontsize=7.8, color=MUTED, weight="bold", va="top")
for r, (name, row) in enumerate(seg.sort_values("revenue", ascending=False).iterrows()):
    yy = 0.595 - r * 0.038
    vals = [name, f"{int(row.customers):,}", f"£{row.revenue/1e6:.2f}M", f"{row.pct_rev:.1f}%",
            f"{row.recency:.0f}", f"{row.orders:.1f}", f"£{row.spend:,.0f}"]
    for x, v in zip(xs, vals):
        fig.text(x, yy, v, fontsize=8.2, color=INK, va="top")

panel(fig, 0.019, 0.022, 0.234, 0.261)
fig.text(0.031, 0.265, "Filter by segment", fontsize=10.5, color=INK, weight="bold", va="top")
for i, s in enumerate(ORDER):
    fig.text(0.035, 0.225 - i * 0.027, "☐  " + s, fontsize=8.5, color=MUTED, va="top")

panel(fig, 0.266, 0.022, 0.715, 0.261)
fig.text(0.278, 0.265, "What the data says", fontsize=10.5, color=INK, weight="bold", va="top")
risk = seg.loc["At Risk"]
notes = [f"• Champions and Loyal Customers are {seg.loc[['Champions','Loyal Customers'],'pct_cust'].sum():.0f}% of customers "
         f"but {top2:.0f}% of revenue.",
         f"• At Risk: {int(risk.customers):,} customers who used to order often ({risk.orders:.1f} orders) but have not ordered "
         f"for about a year;\n   £{risk.revenue/1e6:.2f}M past spend, the clearest win-back target.",
         f"• Hibernating is the largest group ({seg.loc['Hibernating','pct_cust']:.0f}% of customers) but brings only "
         f"{seg.loc['Hibernating','pct_rev']:.0f}% of revenue.",
         "• Directional only: the data has no marketing cost, channel or margin, so actions cannot be costed."]
for i, n in enumerate(notes):
    fig.text(0.282, 0.225 - i * 0.05 - (0.02 if i > 1 else 0), n, fontsize=9, color=INK if i < 3 else MUTED, va="top")
fig.savefig(os.path.join(OUT, "01_overview.png"), facecolor=BG)
plt.close(fig)

# ---------------------------------------------------------------- page 2: cohort retention
fig = canvas("Cohort Retention",
             "Customers grouped by the month of their first order. Retention = share of the cohort that ordered again "
             "N months later. Averages leave out the partial Dec 2009 cohort.")
kpi(fig, 0.019, 0.745, 0.231, 0.133, f"{m1:.1f}%", "Return in month 1 (avg)")
panel(fig, 0.019, 0.545, 0.231, 0.185)
fig.text(0.029, 0.715, "About 1 in 5 new customers orders again\nin the month after the first order, and the\n"
         f"rate drifts down to about {avg[[str(m) for m in range(6, 13)]].min()*100:.0f}–"
         f"{avg[[str(m) for m in range(6, 13)]].max()*100:.0f}% by months\n6–12. The biggest loss is right after the\nfirst order.",
         fontsize=8.6, color=INK, va="top", linespacing=1.4)

panel(fig, 0.262, 0.545, 0.719, 0.333)
fig.text(0.274, 0.86, "Average retention by months since first order (months 1–12)", fontsize=10.5, color=INK, weight="bold", va="top")
ax = fig.add_axes([0.29, 0.58, 0.67, 0.24])
months = list(range(1, 13))
vals = [avg[str(m)] * 100 for m in months]
ax.plot(months, vals, color=BLUE, marker="o", linewidth=2.2)
for m, v in zip(months, vals):
    ax.text(m, v + 0.6, f"{v:.1f}%", ha="center", fontsize=7.8, color=INK)
ax.set_xticks(months)
ax.set_yticks([])
ax.set_ylim(0, max(vals) + 4)
ax.tick_params(length=0)

panel(fig, 0.019, 0.022, 0.962, 0.505)
fig.text(0.031, 0.51, "Retention by cohort, months 1–12 (Dec 2009 includes earlier customers)", fontsize=10.5, color=INK, weight="bold", va="top")
mat = ret[[str(m) for m in months]] * 100
ax = fig.add_axes([0.085, 0.04, 0.88, 0.43])
ax.imshow(mat.fillna(0).values, aspect="auto", cmap="Blues", vmin=0, vmax=45)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        v = mat.iat[i, j]
        if pd.notna(v):
            ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=6.2, color="white" if v > 28 else INK)
ax.set_xticks(range(12), months, fontsize=7.5)
ax.set_yticks(range(len(mat)), mat.index, fontsize=6.5)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
fig.savefig(os.path.join(OUT, "02_cohort_retention.png"), facecolor=BG)
plt.close(fig)
print("Wrote", OUT)
