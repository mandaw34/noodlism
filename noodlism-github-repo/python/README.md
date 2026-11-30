# NOODLISM — Paket Python (untuk Laporan Bab VI)

Paket ini menjawab ketentuan pustaka laporan: **pandas, numpy, matplotlib,
seaborn, plotly** wajib; **Streamlit** opsional sebagai antarmuka.

## Kenapa ada dua versi dashboard?

| Versi | Dibuat dengan | Gunanya |
|---|---|---|
| Web artifact (`noodlism-dashboard`, v3) | SVG inline + JavaScript vanilla, **tanpa CDN** | Penampil offline yang bisa diklik Harris — Plotly/Leaflet dari CDN terbukti tampil kosong di lingkungannya (v1). Ini penampil, bukan sumber analisis. |
| `generate_charts.py` + `app.py` di sini | pandas, numpy, matplotlib, seaborn, plotly, Streamlit | **Sumber analisis untuk laporan.** Semua grafik Bab VI diambil dari sini, angkanya dihitung ulang dari CSV dan divalidasi (lihat `kpi_summary.json`). |

Jadi di laporan, tulis dengan jujur: analisis dan grafik statis/interaktif dibuat
dengan pustaka wajib di atas; antarmuka web-nya disajikan sebagai artifact
mandiri agar tetap bisa dibuka tanpa internet. Jangan klaim grafik web artifact
itu digambar Plotly — grafik itu digambar ulang sebagai SVG dari data yang sama.

## Menjalankan

```bash
pip install -r requirements.txt
python generate_charts.py   # menghasilkan charts/*.png + *.html + kpi_summary.json
streamlit run app.py        # dashboard Streamlit (Plotly) — butuh internet untuk CDN Plotly
```

## Pemetaan grafik → pustaka (Bab VI)

- V-01 line revenue harian: **matplotlib** (`01_...png`) + **Plotly** (`09_...html`)
- V-02 bar kategori: **seaborn** (`02_...png`) + **Plotly** (`10_...html`)
- V-03 bar top 10 menu: **matplotlib**
- V-04 bar per jam: **seaborn**
- V-05 histogram prep: **matplotlib + numpy** (bins)
- V-06 scatter item vs prep: **seaborn** + **Plotly** (`11_...html`)
- V-07 box plot prep per cabang: **seaborn**
- V-08 tren stok Noodles: **matplotlib**
- Donut pembayaran: **Plotly** (`12_...html`)

## Angka yang divalidasi (`kpi_summary.json`)

Revenue Rp 66.434.000, 876 Completed / 24 Cancelled, AOV Rp 75.838,
gross profit Rp 37.701.500 (margin 56,8%), prep rata-rata 12,12 menit,
**terlambat 174 dari 876 Completed (19,9%)** — bukan 178. 178 adalah hitungan
semua 900 order termasuk 4 Cancelled (ORD00045, ORD00053, ORD00362: 16 mnt;
ORD00714: 17 mnt). Dashboard v3 sudah memakai 174.
