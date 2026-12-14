# Simulasi Dinamika Rotasi: Transmisi Roda Gigi Rasio 2:1

Repositori ini berisi seluruh kode sumber **Python**, **Gnuplot**, dan **Arduino (Wokwi)** untuk mereproduksi hasil eksperimen numerik dan verifikasi pada laporan:
> *"Pembuktian Penguatan Kecepatan Sudut dan Peran Inersia Terpantul pada Transmisi Roda Gigi Rasio 2:1: Studi Kasus Dinamika Rotasi dengan Simulasi Python, Encoder Optik, dan Gnuplot"*
> **Kelompok 14** — Raska Fajar Fatiha (2042261015) & Farhan Widagdo (2042261066), Departemen Teknik Instrumentasi, Fakultas Vokasi, ITS.

---

## 1. Struktur Folder & Fungsi Berkas

```text
.
├── params.py               # Parameter geometri (R1=60mm, R2=30mm), plant nyata, & SEED=2026
├── generate_data.py        # Integrator RK4 (dt=0.1 ms, 50 Hz) + encoder 600 PPR -> data/gear_runs.csv
├── analyze.py              # Fit kuadratik, regresi + kovarians, 3 model, neraca energi -> gnuplot_data/*.dat
├── plot.gp                 # Skrip Gnuplot untuk merender Gambar 4, 5, dan 6 ke folder figures/
├── arduino/
│   └── gear_encoder.ino    # Sketch Arduino Uno (mode simulasi Wokwi & mode hardware encoder)
└── README.md               # Panduan penggunaan ini
```

---

## 2. Prasyarat Perangkat Lunak

1. **Python 3.9+** dengan pustaka `numpy`:
   ```bash
   pip install numpy
   ```
2. **Gnuplot 5.2+** (untuk merender grafik dari `plot.gp`):
   - **Windows:** Unduh dari [gnuplot.info](http://www.gnuplot.info/) dan centang *Add to PATH* saat instalasi.
   - **Linux (Ubuntu/Debian):** `sudo apt install gnuplot`
   - **macOS:** `brew install gnuplot`
3. **Arduino IDE / Wokwi** (opsional, untuk menjalankan `arduino/gear_encoder.ino`).

---

## 3. Tutorial Menjalankan Pipeline Simulasi (Python → Gnuplot)

Buka terminal/Command Prompt pada folder proyek ini, lalu jalankan tiga perintah berikut secara berurutan:

### Langkah 1 — Bangkitkan Data Percobaan Virtual (`generate_data.py`)
```bash
python3 generate_data.py
```
- **Proses:** Menjalankan simulasi RK4 ($\Delta t = 0{,}1\text{ ms}$) untuk 5 torsi kalibrasi (`20, 35, 50, 65, 80 mN m`) dan 3 torsi uji (`28, 58, 95 mN m`), masing-masing 3 ulangan dengan kuantisasi encoder 2400 cacah/putaran dan *jitter* waktu $0{,}5\text{ ms}$.
- **Keluaran:** `data/gear_runs.csv` (tepat **1.224 baris** data).

### Langkah 2 — Analisis Regresi, 3 Model, & Neraca Energi (`analyze.py`)
```bash
python3 analyze.py
```
- **Proses:** Melakukan pencocokan kuadratik $\theta(t)$, regresi linear $\tau_{\mathrm{in}} = I_{\mathrm{eq}}\alpha_1 + \tau_{f,\mathrm{eq}}$ dengan matriks kovarians, membandingkan Model 1/2/3, memverifikasi neraca energi ($W_{\mathrm{in}} - W_{\mathrm{gesek}} = K_{\mathrm{tot}}$), dan mengevaluasi variasi rasio $1:1$ hingga $4:1$.
- **Keluaran:** Ringkasan numerik di terminal serta 5 berkas `.dat` di folder `gnuplot_data/`.

### Langkah 3 — Render Grafik Resolusi Tinggi (`plot.gp`)
```bash
gnuplot plot.gp
```
- **Keluaran:** Tiga grafik final di dalam folder `figures/`:
  - `figures/gambar4_laju_lintasan.png`
  - `figures/gambar5_regresi_galat.png`
  - `figures/gambar6_rasio_inersia.png`

> **Keterulangan 100%:** Karena bibit acak dikunci pada `SEED = 2026` di `params.py`, setiap kali Anda menjalankan ulang 3 perintah di atas, hasil angka dan grafik akan selalu identik. Jika ingin bereksperimen mengubah massa, jari-jari, atau rasio gigi, cukup edit `params.py` lalu jalankan ulang ketiga langkah di atas.

---

## 4. Tutorial Simulasi Arduino di Wokwi (`arduino/gear_encoder.ino`)

1. Buka [wokwi.com](https://wokwi.com/) dan buat proyek baru **Arduino Uno**.
2. Salin seluruh isi berkas `arduino/gear_encoder.ino` ke editor kode Wokwi.
3. Pastikan baris `#define MODE_SIMULASI 1` aktif (untuk simulasi virtual tanpa memutar encoder secara manual).
4. Klik tombol **Start Simulation** (ikon Play hijau) dan buka **Serial Monitor** (`115200 baud`).
5. Serial Monitor akan mencetak 51 baris data CSV (`t_s,theta1_rad,theta2_rad`) setiap 20 ms hingga `t = 1.000 s` dengan sudut akhir $\theta_1 = 21{,}76150\text{ rad}$ dan $\theta_2 = 43{,}52300\text{ rad}$ (rasio tepat `2.0000`).
6. **Untuk perangkat keras fisik:** Ubah `#define MODE_SIMULASI 0`, hubungkan Encoder 1 (Gear 1) ke pin **D2 (A1) & D4 (B1)** serta Encoder 2 (Gear 2) ke pin **D3 (A2) & D5 (B2)** dengan catu daya 5V & GND, lalu unggah ke Arduino Uno.