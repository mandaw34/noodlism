# NOODLISM — Dashboard Manajemen Restoran

Dashboard manajemen untuk NOODLISM, Modern Asian Noodle House fiktif di Padang,
Sumatera Barat. Proyek akhir mata kuliah Visualisasi Data (DIF61143, Semester 5).

Periode data: 1–30 September 2026 (data sintetis).
Revenue Rp 66.434.000 dari 876 order Completed (900 order tercatat),
gross profit Rp 37.701.500 (margin 56,8%).

## Isi repositori

| Folder / berkas | Isi |
|---|---|
| `dashboard/noodlism-dashboard.html` | Dashboard interaktif (1 berkas HTML mandiri, tanpa dependensi eksternal) |
| `data/` | Dataset sintetis: `orders.csv` (900 baris), `order_items.csv` (1.937 baris), `menu_cost.csv`, `inventory.csv`, `tables.csv`, `feedback.csv` (299 ulasan), `branches.csv`, `data_dictionary.csv` |
| `python/` | Kode analisis: `generate_charts.py`, `app.py` (aplikasi Streamlit), `requirements.txt`, `kpi_summary.json`, `charts/` (grafik hasil generate) |
| `notebooks/` | `noodlism_analysis.ipynb` — notebook Jupyter yang menghasilkan seluruh visualisasi pada Bab VI laporan langsung dari berkas CSV pada `data/` (sudah dijalankan sampai selesai, tanpa error) |
| `assets/` | Logo NOODLISM |

## Cara menjalankan dashboard

Buka `dashboard/noodlism-dashboard.html` langsung di peramban (Chrome atau
Firefox) pada komputer lokal. Tidak perlu instalasi dan tidak perlu server.

## Cara menjalankan analisis Python

```bash
cd python
pip install -r requirements.txt
python generate_charts.py   # membuat ulang grafik pada charts/
streamlit run app.py        # menjalankan aplikasi analisis
```

Pustaka yang digunakan: pandas, numpy, matplotlib, seaborn, plotly, streamlit
(Python 3).

## Fitur dashboard

8 halaman: Dashboard, Orders, Tables, Kitchen, Inventory, Sales, Reports,
Food Cost & Profit. Filter tanggal, cabang, kategori, dan tipe order; 8 KPI;
peringatan otomatis (stok kritis, keterlambatan, ulasan rendah, jam puncak).
