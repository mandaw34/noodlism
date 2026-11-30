"""
NOODLISM — Dashboard Streamlit (antarmuka opsional, Bab VI.1 / VI.6).
Jalankan:  pip install -r requirements.txt
           streamlit run app.py
Versi web yang dilihat Harris (artifact) adalah penampil offline yang sama
datanya: grafiknya digambar ulang sebagai SVG agar tetap tampil saat CDN
diblokir. Versi Streamlit di bawah ini adalah versi Python-nya — grafik
interaktifnya memakai Plotly, datanya diolah pandas/numpy, dan angka-angkanya
sama persis (lihat kpi_summary.json).

Definisi: revenue & profit hanya order Completed; terlambat = prep > 15 menit
dari order Completed saja (174 dari 876, 19,9%).
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

MAROON = "#542333"
GOLD = "#C6A15B"
ROSE = "#A96D78"
IVORY = "#F8F5F1"

st.set_page_config(page_title="NOODLISM Dashboard", layout="wide")
st.markdown(f"<h1 style='color:{MAROON}'>NOODLISM — Modern Asian Noodle House</h1>"
            "<p>Twirl. Slurp. Repeat. &nbsp;|&nbsp; Padang, 1–30 Sep 2026</p>",
            unsafe_allow_html=True)

DATA = Path(__file__).resolve().parent.parent.parent / "noodlism"
orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
items = pd.read_csv(DATA / "order_items.csv")
menu = pd.read_csv(DATA / "menu_cost.csv")
comp = orders[orders.order_status == "Completed"].copy()
m = (items.merge(comp[["order_id", "order_date", "branch_id", "order_type",
                       "prep_time_minutes"]], on="order_id")
          .merge(menu, on="menu_id"))
m["profit"] = m["quantity"] * (m["unit_price"] - m["food_cost"])

# Filter (minimal 3: tanggal, cabang, kategori — Bab VI.6)
branch = st.sidebar.selectbox("Cabang", ["Semua", "B001", "B002"])
category = st.sidebar.selectbox("Kategori",
                                ["Semua"] + sorted(menu["category"].unique().tolist()))
d0, d1 = st.sidebar.date_input("Rentang tanggal",
                               [pd.Timestamp("2026-09-01"), pd.Timestamp("2026-09-30")])
f = m[(m["order_date"] >= pd.Timestamp(d0)) & (m["order_date"] <= pd.Timestamp(d1))]
if branch != "Semua":
    f = f[f["branch_id"] == branch]
if category != "Semua":
    f = f[f["category"] == category]

revenue = int(f["subtotal"].sum())
n_orders = int(f["order_id"].nunique())
profit = int(f["profit"].sum())
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"Rp {revenue:,}")
c2.metric("Order Selesai", f"{n_orders}")
c3.metric("AOV", f"Rp {revenue // max(n_orders, 1):,}")
c4.metric("Gross Profit", f"Rp {profit:,} ({profit / max(revenue, 1) * 100:.1f}%)")

daily = f.groupby("order_date")["subtotal"].sum().reset_index()
st.plotly_chart(px.line(daily, x="order_date", y="subtotal",
                        title="Revenue Harian", color_discrete_sequence=[MAROON]),
                use_container_width=True)
cat = f.groupby("category")["subtotal"].sum().reset_index().sort_values("subtotal")
st.plotly_chart(px.bar(cat, x="subtotal", y="category", orientation="h",
                       title="Revenue per Kategori",
                       color_discrete_sequence=[GOLD]), use_container_width=True)

# Insight otomatis (aturan bisnis Bab I.7) — contoh 2 aturan, lengkapnya di artifact
delayed = int((comp["prep_time_minutes"] > 15).sum())
if delayed / len(comp) > 0.10:
    st.warning(f"Kitchen Delay: {delayed} dari {len(comp)} order Completed "
               f"({delayed / len(comp) * 100:.1f}%) terlambat >15 menit — target <10%.")
st.info("Stok Noodles kritis di kedua cabang per 30 Sep 2026 "
        "(B001 11,96 pack, B002 16,71 pack vs reorder 35) — restock segera.")
st.caption("Data sintetis NOODLISM, fiktif untuk Proyek Akhir Visualisasi Data "
           "DIF61143, Universitas Andalas. Angka ini untuk laporan, bukan untuk "
           "ditampilkan sebagai footer di dashboard.")
