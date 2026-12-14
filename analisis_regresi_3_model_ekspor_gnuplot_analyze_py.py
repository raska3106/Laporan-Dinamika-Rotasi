"""
analyze.py
----------
Membaca data/gear_runs.csv, lalu melakukan:
1. Pencocokan kuadratik theta(t) = a*t^2 + b*t + c (alpha = 2a) per ulangan.
2. Regresi linear tau_in = I_eq * alpha_1 + tau_feq beserta matriks kovarians.
3. Perbandingan 3 tingkat model pada set kalibrasi dan uji independen.
4. Uji konsistensi internal neraca energi (RK4 deterministik, tau_in = 0.050 N m).
5. Variasi rasio roda gigi n = 1:1 s.d. 4:1 dan sensitivitas galat terhadap I2.
6. Ekspor berkas .dat ke folder gnuplot_data/ untuk digambar oleh plot.gp.
"""

import csv
import os
from collections import defaultdict
import numpy as np
import params as p


def simulate_deterministic_energy(tau_in: float, n_ratio: float = p.N_RATIO, t_end: float = p.T_END):
    """Integrasi RK4 deterministik lengkap dengan pelacakan usaha dan disipasi energi."""
    i_eq = p.I1_TRUE + (n_ratio ** 2) * p.I2_TRUE
    tau_feq = p.TAU_F1_TRUE + n_ratio * p.TAU_F2_TRUE
    steps = int(round(t_end / p.DT_RK4))
    sample_every = int(round(p.DT_SAMPLE / p.DT_RK4))

    # State: [theta1, omega1, W_in, W_f, W_visk]
    y = np.zeros(5, dtype=np.float64)

    def deriv(s):
        om1 = s[1]
        al1 = 0.0 if (om1 <= 0.0 and tau_in <= tau_feq) else (tau_in - tau_feq - p.B_VISK * om1) / i_eq
        return np.array([om1, al1, tau_in * om1, tau_feq * om1, p.B_VISK * om1 * om1])

    t_hist, om1_hist = [0.0], [0.0]
    for k in range(1, steps + 1):
        k1 = deriv(y)
        k2 = deriv(y + 0.5 * p.DT_RK4 * k1)
        k3 = deriv(y + 0.5 * p.DT_RK4 * k2)
        k4 = deriv(y + p.DT_RK4 * k3)
        y += (p.DT_RK4 / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        if k % sample_every == 0:
            t_hist.append(k * p.DT_RK4)
            om1_hist.append(y[1])

    th1, om1, w_in, w_f, w_visk = y
    om2 = n_ratio * om1
    k1_e = 0.5 * p.I1_TRUE * (om1 ** 2)
    k2_e = 0.5 * p.I2_TRUE * (om2 ** 2)
    k_tot = k1_e + k2_e
    w_gesek = w_f + w_visk
    residu = (w_in - w_gesek) - k_tot

    return {
        "i_eq": i_eq, "tau_feq": tau_feq,
        "omega1": om1, "omega2": om2,
        "W_in": w_in, "W_gesek": w_gesek,
        "K1": k1_e, "K2": k2_e, "K_tot": k_tot,
        "residu": residu, "rel_residu": abs(residu) / w_in,
        "t_hist": np.array(t_hist),
        "om1_hist": np.array(om1_hist),
        "om2_hist": n_ratio * np.array(om1_hist),
    }


def main():
    in_path = os.path.join("data", "gear_runs.csv")
    if not os.path.exists(in_path):
        raise FileNotFoundError("Berkas data/gear_runs.csv belum ada. Jalankan generate_data.py terlebih dahulu.")

    os.makedirs("gnuplot_data", exist_ok=True)
    groups = defaultdict(list)

    with open(in_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row["set"], int(row["tau_in_mNm"]), int(row["repeat"]))
            groups[key].append((
                float(row["t_nom_s"]),
                float(row["theta1_rad"]),
                float(row["theta2_rad"]),
            ))

    # 1. Pencocokan kuadratik theta(t) = a*t^2 + b*t + c -> alpha = 2a
    per_torque = defaultdict(lambda: {"a1": [], "a2": []})
    for (set_name, tau_mNm, _), pts in sorted(groups.items()):
        arr = np.array(pts)
        a1 = 2.0 * np.polyfit(arr[:, 0], arr[:, 1], 2)[0]
        a2 = 2.0 * np.polyfit(arr[:, 0], arr[:, 2], 2)[0]
        per_torque[(set_name, tau_mNm)]["a1"].append(a1)
        per_torque[(set_name, tau_mNm)]["a2"].append(a2)

    # 2. Regresi linear tau_in = I_eq * alpha_1 + tau_feq + matriks kovarians
    kal_a1_all, kal_tau_all, kal_summary = [], [], []
    for tau_mNm in p.TAU_KAL_MNM:
        vals = per_torque[("kal", tau_mNm)]["a1"]
        for v in vals:
            kal_a1_all.append(v)
            kal_tau_all.append(tau_mNm * 1.0e-3)
        kal_summary.append((tau_mNm, float(np.mean(vals)), float(np.std(vals, ddof=1))))

    kal_a1_all = np.array(kal_a1_all)
    kal_tau_all = np.array(kal_tau_all)
    coef, cov = np.polyfit(kal_a1_all, kal_tau_all, 1, cov=True)
    i_eq_fit, tau_feq_fit = coef[0], coef[1]
    u_i_eq, u_tau_feq = float(np.sqrt(cov[0, 0])), float(np.sqrt(cov[1, 1]))

    ss_res = float(np.sum((kal_tau_all - (i_eq_fit * kal_a1_all + tau_feq_fit)) ** 2))
    ss_tot = float(np.sum((kal_tau_all - np.mean(kal_tau_all)) ** 2))
    r2 = 1.0 - ss_res / ss_tot

    print("=== HASIL REGRESI LINEAR (KALIBRASI) ===")
    print(f"I_eq    = ({i_eq_fit*1e4:.3f} +/- {u_i_eq*1e4:.3f}) x 10^-4 kg m^2  (geom: {p.I_EQ_GEOM:.3e}, true: {p.I_EQ_TRUE:.3e})")
    print(f"tau_feq = ({tau_feq_fit*1e3:.3f} +/- {u_tau_feq*1e3:.3f}) x 10^-3 N m    (true: {p.TAU_FEQ_TRUE:.3e} N m)")
    print(f"R^2     = {r2:.6f}\n")

    # 3. Perbandingan 3 tingkat model
    print("=== PERBANDINGAN 3 MODEL (alpha2 rad/s^2) ===")
    err_kal = {"m1": [], "m2": [], "m3": []}
    err_uji = {"m1": [], "m2": [], "m3": []}
    galat_rows = []

    for set_name, tau_mNm in [("kal", t) for t in p.TAU_KAL_MNM] + [("uji", t) for t in p.TAU_UJI_MNM]:
        tau_Nm = tau_mNm * 1.0e-3
        a1_m = float(np.mean(per_torque[(set_name, tau_mNm)]["a1"]))
        a2_m = float(np.mean(per_torque[(set_name, tau_mNm)]["a2"]))

        a2_m1 = p.N_RATIO * (tau_Nm / p.I1_GEOM)
        a2_m2 = p.N_RATIO * (tau_Nm / i_eq_fit)
        a2_m3 = p.N_RATIO * ((tau_Nm - tau_feq_fit) / i_eq_fit)

        e1 = 100.0 * (a2_m1 - a2_m) / a2_m
        e2 = 100.0 * (a2_m2 - a2_m) / a2_m
        e3 = 100.0 * (a2_m3 - a2_m) / a2_m

        bucket = err_kal if set_name == "kal" else err_uji
        bucket["m1"].append(abs(e1))
        bucket["m2"].append(abs(e2))
        bucket["m3"].append(abs(e3))
        galat_rows.append((f"{tau_mNm}({set_name})", e1, e2, e3))

        print(f"{set_name:<4} tau={tau_mNm:>2d} mNm | a2={a2_m:>6.2f} (a2/a1={a2_m/a1_m:.4f}) | "
              f"M1:{e1:+6.1f}% | M2:{e2:+6.1f}% | M3:{e3:+5.1f}%")

    print(f"-> Rata-rata |galat| (kal): M1={np.mean(err_kal['m1']):.2f}%, "
          f"M2={np.mean(err_kal['m2']):.2f}%, M3={np.mean(err_kal['m3']):.2f}%")
    print(f"-> Rata-rata |galat| (uji): M1={np.mean(err_uji['m1']):.2f}%, "
          f"M2={np.mean(err_uji['m2']):.2f}%, M3={np.mean(err_uji['m3']):.2f}%\n")

    # 4. Uji konsistensi internal (neraca energi)
    det50 = simulate_deterministic_energy(p.TAU_NOMINAL, p.N_RATIO, p.T_END)
    print("=== UJI KONSISTENSI INTERNAL (NERACA ENERGI, tau_in=0.050 N m, t=1.0 s) ===")
    print(f"W_in = {det50['W_in']:.6f} J, W_gesek = {det50['W_gesek']:.6f} J, K_tot = {det50['K_tot']:.6f} J")
    print(f"K1 = {det50['K1']:.6f} J ({100*det50['K1']/det50['K_tot']:.1f}%), "
          f"K2 = {det50['K2']:.6f} J ({100*det50['K2']/det50['K_tot']:.1f}%)")
    print(f"Residu = {det50['residu']:.3e} J (relatif: {det50['rel_residu']:.2e})\n")

    # 5. Variasi rasio roda gigi n = 1..4
    ratios = {int(n): simulate_deterministic_energy(p.TAU_NOMINAL, n, p.T_END) for n in p.RATIO_LIST}

    # 6. Ekspor berkas .dat untuk Gnuplot
    pts50 = np.array(groups[("kal", 50, 1)])
    t50, th2_enc = pts50[:, 0], pts50[:, 2]
    a2_m1_50 = p.N_RATIO * (p.TAU_NOMINAL / p.I1_GEOM)
    a2_m2_50 = p.N_RATIO * (p.TAU_NOMINAL / i_eq_fit)
    a2_m3_50 = p.N_RATIO * ((p.TAU_NOMINAL - tau_feq_fit) / i_eq_fit)

    with open("gnuplot_data/laju_lintasan.dat", "w", encoding="utf-8") as f:
        f.write("# t_s  omega1  omega2  omega2_M3  theta2_enc  theta2_M1  theta2_M2  theta2_M3\n")
        for i, t in enumerate(t50):
            f.write(f"{t:.4f} {det50['om1_hist'][i]:.6f} {det50['om2_hist'][i]:.6f} "
                    f"{a2_m3_50*t:.6f} {th2_enc[i]:.6f} "
                    f"{0.5*a2_m1_50*t**2:.6f} {0.5*a2_m2_50*t**2:.6f} {0.5*a2_m3_50*t**2:.6f}\n")

    with open("gnuplot_data/regresi_kal.dat", "w", encoding="utf-8") as f:
        f.write("# alpha1_mean  tau_mNm  alpha1_std  tau_fit_mNm\n")
        for tau_mNm, a1_m, a1_s in kal_summary:
            tau_fit = (i_eq_fit * a1_m + tau_feq_fit) * 1.0e3
            f.write(f"{a1_m:.4f} {tau_mNm:.2f} {a1_s:.4f} {tau_fit:.4f}\n")

    with open("gnuplot_data/galat_model.dat", "w", encoding="utf-8") as f:
        f.write("# label  err_M1  err_M2  err_M3\n")
        for lbl, e1, e2, e3 in galat_rows:
            f.write(f"\"{lbl}\" {e1:.2f} {e2:.2f} {e3:.2f}\n")

    with open("gnuplot_data/variasi_rasio.dat", "w", encoding="utf-8") as f:
        f.write("# t_s  om2_1to1  om2_2to1  om2_3to1  om2_4to1\n")
        for i, t in enumerate(ratios[1]["t_hist"]):
            f.write(f"{t:.4f} {ratios[1]['om2_hist'][i]:.5f} {ratios[2]['om2_hist'][i]:.5f} "
                    f"{ratios[3]['om2_hist'][i]:.5f} {ratios[4]['om2_hist'][i]:.5f}\n")

    with open("gnuplot_data/sensitivitas_I2.dat", "w", encoding="utf-8") as f:
        f.write("# I2_1e5  err_n1  err_n2  err_n3\n")
        for i2 in np.linspace(0.0, 15.0e-5, 61):
            f.write(f"{i2*1e5:.3f} {100.0*(1**2*i2/p.I1_GEOM):.3f} "
                    f"{100.0*(2**2*i2/p.I1_GEOM):.3f} {100.0*(3**2*i2/p.I1_GEOM):.3f}\n")

    print("[OK] Ekspor gnuplot_data/*.dat selesai.")


if __name__ == "__main__":
    main()