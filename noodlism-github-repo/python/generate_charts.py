"""
NOODLISM — Analisis & grafik dengan pustaka wajib laporan (Bab VI).
Pustaka wajib: pandas, numpy, matplotlib, seaborn, plotly.
Jalankan dari folder ini:  python generate_charts.py
Input : ../.. / noodlism CSVs di ~/workspace/noodlism/ (salinan NOODLISM_Dataset_Pack.zip)
Output: charts/*.png (matplotlib/seaborn) + charts/*.html (plotly interaktif)
        + kpi_summary.json (validasi angka dashboard & laporan)

Definisi yang dipakai di SEMUA hitungan (konsisten dengan kamus data):
- Revenue & profit HANYA dari order Completed (876 dari 900; 24 Cancelled dikeluarkan).
- Terlambat = prep_time_minutes > 15, dihitung dari order Completed saja:
  174 dari 876 (19,9%). Angka lama 178 adalah hitungan semua 900 order
  (termasuk 4 Cancelled ber-prep 16-17 menit) dan TIDAK dipakai lagi.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go

BASE = Path(__file__).resolve().parent
DATA = Path.home() / "workspace" / "noodlism"
OUT = BASE / "charts"
OUT.mkdir(exist_ok=True)

# Palet baru dashboard v3 (Bab V.3)
MAROON = "#542333"
GOLD = "#C6A15B"
IVORY = "#F8F5F1"
ROSE = "#A96D78"
CHAMP = "#E9DCCB"
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white",
                     "axes.edgecolor": CHAMP, "text.color": MAROON,
                     "axes.labelcolor": MAROON, "xtick.color": MAROON,
                     "ytick.color": MAROON})
sns.set_palette([MAROON, GOLD, ROSE, "#7A4A52", "#D9B98A"])

orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
items = pd.read_csv(DATA / "order_items.csv")
menu = pd.read_csv(DATA / "menu_cost.csv")
feedback = pd.read_csv(DATA / "feedback.csv")
inventory = pd.read_csv(DATA / "inventory.csv", parse_dates=["stock_date"])

comp = orders[orders.order_status == "Completed"].copy()
m = (items.merge(comp[["order_id", "order_date", "branch_id", "order_type",
                       "payment_method", "prep_time_minutes"]], on="order_id")
          .merge(menu, on="menu_id"))
m["profit"] = m["quantity"] * (m["unit_price"] - m["food_cost"])

# ---- KPI (numpy/pandas) ----
revenue = int(m["subtotal"].sum())
n_orders = int(len(comp))
aov = revenue / n_orders
profit = int(m["profit"].sum())
margin = profit / revenue * 100
avg_prep = float(comp["prep_time_minutes"].mean())
delayed = int((comp["prep_time_minutes"] > 15).sum())
delayed_pct = delayed / n_orders * 100
rating = float(feedback["rating"].mean())
kpi = {"revenue": revenue, "completed_orders": n_orders, "total_orders": int(len(orders)),
       "cancelled": int((orders.order_status == "Cancelled").sum()),
       "aov": round(aov), "gross_profit": profit, "margin_pct": round(margin, 1),
       "avg_prep_min": round(avg_prep, 2), "delayed_completed": delayed,
       "delayed_pct": round(delayed_pct, 1), "on_time_completed": int(n_orders - delayed),
       "avg_rating": round(rating, 2), "feedback_n": int(len(feedback))}
print(json.dumps(kpi, indent=2))
assert revenue == 66_434_000 and n_orders == 876 and delayed == 174, kpi
(OUT.parent / "kpi_summary.json").write_text(json.dumps(kpi, indent=2))

def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)

# V-01 line chart revenue harian — matplotlib
daily = m.groupby("order_date")["subtotal"].sum()
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(daily.index, daily.values, color=MAROON, linewidth=2, marker="o", markersize=3)
ax.fill_between(daily.index, daily.values, color=ROSE, alpha=0.15)
ax.set_title("Revenue Harian NOODLISM, 1–30 Sep 2026 (Rp)", fontsize=12, color=MAROON)
ax.set_ylabel("Revenue (Rp)"); ax.grid(axis="y", color=CHAMP)
save(fig, "01_daily_revenue_line_matplotlib.png")

# V-02 bar kategori — seaborn
cat = m.groupby("category").agg(revenue=("subtotal", "sum")).reset_index().sort_values("revenue")
fig, ax = plt.subplots(figsize=(9, 4.5))
sns.barplot(data=cat, y="category", x="revenue", ax=ax, color=MAROON)
ax.set_title("Revenue per Kategori Menu"); ax.set_xlabel("Revenue (Rp)")
save(fig, "02_category_bar_seaborn.png")

# V-03 bar top 10 menu — matplotlib
top = m.groupby("menu_name")["subtotal"].sum().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(9, 5))
top.sort_values().plot.barh(ax=ax, color=GOLD, edgecolor=MAROON)
ax.set_title("Top 10 Menu berdasarkan Revenue"); ax.set_xlabel("Revenue (Rp)")
save(fig, "03_top10_menu_bar_matplotlib.png")

# V-04 bar order per jam — seaborn
comp["hour"] = pd.to_datetime(comp["order_time"], format="%H:%M:%S").dt.hour
hourly = comp.groupby("hour").size().reset_index(name="orders")
fig, ax = plt.subplots(figsize=(9, 4))
sns.barplot(data=hourly, x="hour", y="orders", ax=ax, color=ROSE)
ax.set_title("Order Selesai per Jam (puncak 19.00)")
save(fig, "04_hourly_bar_seaborn.png")

# V-05 histogram prep time — matplotlib + numpy bins
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(comp["prep_time_minutes"], bins=np.arange(4, 29, 2), color=MAROON,
        edgecolor="white")
ax.axvline(15, color=GOLD, linestyle="--", linewidth=2, label="Batas terlambat 15 mnt")
ax.set_title("Histogram Waktu Persiapan (menit)"); ax.legend()
save(fig, "05_prep_histogram_matplotlib.png")

# V-06 scatter prep vs nilai order — seaborn (korelasi ~0, sesuai data)
ot = m.groupby(["order_id", "prep_time_minutes"]).agg(total=("subtotal", "sum"),
                                                      n_items=("quantity", "sum")).reset_index()
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.scatterplot(data=ot, x="n_items", y="prep_time_minutes", ax=ax,
                color=ROSE, s=28)
ax.set_title("Scatter: Jumlah Item vs Waktu Persiapan")
print("korelasi item-prep:", round(float(np.corrcoef(ot["n_items"], ot["prep_time_minutes"])[0, 1]), 3))
save(fig, "06_scatter_items_vs_prep_seaborn.png")

# V-07 box plot prep per cabang — seaborn
fig, ax = plt.subplots(figsize=(7, 4.5))
sns.boxplot(data=comp, x="branch_id", y="prep_time_minutes", ax=ax,
            palette=[MAROON, ROSE])
ax.set_title("Box Plot Waktu Persiapan per Cabang (B001 lebih lambat)")
save(fig, "07_box_prep_by_branch_seaborn.png")

# V-08 tren stok Noodles — matplotlib
nood = inventory[inventory["ingredient_name"] == "Noodles"]
fig, ax = plt.subplots(figsize=(9, 4))
for b, g in nood.groupby("branch_id"):
    ax.plot(g["stock_date"], g["stock_quantity"], marker="o", markersize=3,
            label=b, color=MAROON if b == "B001" else ROSE)
ax.axhline(35, color=GOLD, linestyle="--", label="Reorder level 35")
ax.set_title("Tren Stok Noodles per Cabang (kritis 30 Sep 2026)"); ax.legend()
save(fig, "08_noodles_stock_trend_matplotlib.png")

# ---- Plotly interaktif (untuk Bab VI.6 / lampiran HTML) ----
fig = px.line(daily.reset_index(), x="order_date", y="subtotal",
              title="Revenue Harian NOODLISM — Plotly",
              color_discrete_sequence=[MAROON])
fig.update_layout(plot_bgcolor="white", paper_bgcolor="white",
                  font_color=MAROON, title_font_color=MAROON)
fig.write_html(str(OUT / "09_daily_revenue_plotly.html"), include_plotlyjs="cdn")

fig = px.bar(cat, x="revenue", y="category", orientation="h",
             title="Revenue per Kategori — Plotly",
             color_discrete_sequence=[GOLD])
fig.write_html(str(OUT / "10_category_plotly.html"), include_plotlyjs="cdn")

fig = px.scatter(ot, x="total", y="prep_time_minutes", color="n_items",
                 title="Scatter: Nilai Order vs Waktu Persiapan — Plotly",
                 color_continuous_scale=[[0, ROSE], [1, MAROON]])
fig.write_html(str(OUT / "11_scatter_plotly.html"), include_plotlyjs="cdn")

fig = go.Figure(go.Pie(labels=["QRIS", "Cash", "Debit"],
                       values=comp["payment_method"].value_counts().reindex(
                           ["QRIS", "Cash", "Debit"]).tolist(),
                       marker_colors=[MAROON, GOLD, ROSE], hole=0.45))
fig.update_layout(title="Metode Pembayaran (order Completed) — Plotly")
fig.write_html(str(OUT / "12_payment_donut_plotly.html"), include_plotlyjs="cdn")
print("Selesai. Grafik di:", OUT)
