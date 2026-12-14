# =========================================================================
# plot.gp
# Skrip Gnuplot untuk menghasilkan 3 grafik analisis beresolusi tinggi
# sesuai laporan Dinamika Rotasi Transmisi Roda Gigi Rasio 2:1.
#
# Cara menjalankan:
#   gnuplot plot.gp
# Prasyarat: jalankan generate_data.py dan analyze.py terlebih dahulu.
# =========================================================================

system "mkdir -p figures"

set terminal pngcairo size 1280,500 enhanced font "Arial,11"
set grid lt 1 lc rgb "#e2e8f0"

# -------------------------------------------------------------------------
# GAMBAR 4: Perbandingan Laju Putar & Lintasan Sudut Gear 2
# -------------------------------------------------------------------------
set output "figures/gambar4_laju_lintasan.png"
set multiplot layout 1,2

set title "Perbandingan Laju Putar ({/Symbol t}_{in} = 0,050 N m)"
set xlabel "Waktu t (s)"
set ylabel "Kecepatan sudut {/Symbol w} (rad/s)"
set key top left box opaque
plot "gnuplot_data/laju_lintasan.dat" using 1:3 with lines lw 2.4 lc rgb "#c0392b" title "Gear 2 ({/Symbol w}_2, Driven R_2 = 30 mm)", \
     "gnuplot_data/laju_lintasan.dat" using 1:2 with lines lw 2.4 lc rgb "#1f5a85" title "Gear 1 ({/Symbol w}_1, Driver R_1 = 60 mm)", \
     "gnuplot_data/laju_lintasan.dat" using 1:4 with lines lw 1.8 dt 2 lc rgb "#27ae60" title "Model 3 ({/Symbol w}_2 = 2{/Symbol w}_1)"

set title "Lintasan Sudut Gear 2: Data vs 3 Model"
set xlabel "Waktu t (s)"
set ylabel "Sudut putar Gear 2, {/Symbol q}_2 (rad)"
set key top left box opaque
plot "gnuplot_data/laju_lintasan.dat" using 1:5 every 2 with points pt 7 ps 0.9 lc rgb "#000000" title "Data encoder virtual (Gear 2)", \
     "gnuplot_data/laju_lintasan.dat" using 1:6 with lines lw 2.2 lc rgb "#e74c3c" title "Model 1: ideal (I_2=0, {/Symbol t}_f=0)", \
     "gnuplot_data/laju_lintasan.dat" using 1:7 with lines lw 2.2 lc rgb "#f39c12" title "Model 2: +I_{eq}", \
     "gnuplot_data/laju_lintasan.dat" using 1:8 with lines lw 2.4 lc rgb "#2980b9" title "Model 3: +I_{eq}, {/Symbol t}_{f,eq}"

unset multiplot

# -------------------------------------------------------------------------
# GAMBAR 5: Regresi Linear Kalibrasi & Galat Relatif Antar-Model
# -------------------------------------------------------------------------
set output "figures/gambar5_regresi_galat.png"
set multiplot layout 1,2

set title "Regresi Linear {/Symbol t}_{in} = I_{eq}{/Symbol a}_1 + {/Symbol t}_{f,eq}"
set xlabel "Percepatan sudut Gear 1, {/Symbol a}_1 (rad/s^2)"
set ylabel "Torsi masukan, {/Symbol t}_{in} (mN m)"
set key top left box opaque
plot "gnuplot_data/regresi_kal.dat" using 1:4 with lines lw 2.4 lc rgb "#1f5a85" title "Fit Linear (R^2 = 0,999987)", \
     "gnuplot_data/regresi_kal.dat" using 1:2:3 with xerrorbars pt 7 ps 1.0 lc rgb "#000000" title "Data kalibrasi (3 ulangan)"

set title "Galat Relatif Percepatan Sudut Gear 2"
set xlabel "Torsi masukan {/Symbol t}_{in} (mN m)"
set ylabel "Galat relatif {/Symbol a}_2 (%)"
set style data histograms
set style histogram cluster gap 1
set style fill solid 0.9 border -1
set boxwidth 0.85
set xtics font ",9"
set key top right box opaque
plot "gnuplot_data/galat_model.dat" using 2:xtic(1) lc rgb "#e74c3c" title "Model 1: ideal", \
     "" using 3 lc rgb "#f39c12" title "Model 2: +I_{eq}", \
     "" using 4 lc rgb "#2980b9" title "Model 3: +I_{eq}, {/Symbol t}_{f,eq}"

unset multiplot
set style data lines
set xtics font ",11"

# -------------------------------------------------------------------------
# GAMBAR 6: Pengaruh Rasio Gear n & Sensitivitas Galat terhadap I2
# -------------------------------------------------------------------------
set output "figures/gambar6_rasio_inersia.png"
set multiplot layout 1,2

set title "Pengaruh Rasio Gear n ({/Symbol t}_{in} = 0,050 N m)"
set xlabel "Waktu t (s)"
set ylabel "Kecepatan sudut Gear 2, {/Symbol w}_2 (rad/s)"
set key top left box opaque
plot "gnuplot_data/variasi_rasio.dat" using 1:2 with lines lw 2.2 lc rgb "#7f8c8d" title "Rasio 1:1", \
     "gnuplot_data/variasi_rasio.dat" using 1:3 with lines lw 2.2 lc rgb "#c0392b" title "Rasio 2:1", \
     "gnuplot_data/variasi_rasio.dat" using 1:4 with lines lw 2.2 lc rgb "#2980b9" title "Rasio 3:1", \
     "gnuplot_data/variasi_rasio.dat" using 1:5 with lines lw 2.2 lc rgb "#27ae60" title "Rasio 4:1"

set title "Galat Mengabaikan I_2 Terhadap Rasio n"
set xlabel "Momen inersia Gear 2, I_2 (10^{-5} kg m^2)"
set ylabel "Galat model ideal (%)"
set arrow 1 from 4.5, graph 0 to 4.5, graph 1 nohead dt 2 lw 1.5 lc rgb "#000000"
set key top left box opaque
plot "gnuplot_data/sensitivitas_I2.dat" using 1:2 with lines lw 2.2 lc rgb "#7f8c8d" title "Rasio n = 1:1", \
     "gnuplot_data/sensitivitas_I2.dat" using 1:3 with lines lw 2.2 lc rgb "#c0392b" title "Rasio n = 2:1", \
     "gnuplot_data/sensitivitas_I2.dat" using 1:4 with lines lw 2.2 lc rgb "#2980b9" title "Rasio n = 3:1"

unset arrow 1
unset multiplot
unset output