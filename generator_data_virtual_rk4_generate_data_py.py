"""
generate_data.py
----------------
Menjalankan percobaan virtual transmisi roda gigi rasio 2:1 menggunakan
metode integrasi Runge-Kutta Orde 4 (RK4, dt = 0.1 ms), mencuplik posisi
sudut setiap 20 ms (50 Hz), menerapkan kuantisasi encoder optik 600 PPR
mode kuadratur (2400 cacah/putaran) serta jitter waktu 0.5 ms.

Keluaran: data/gear_runs.csv (1.224 baris data: 8 torsi x 3 ulangan x 51 titik).
"""

import csv
import os
import numpy as np
import params as p


def quantize_encoder(theta_rad: float) -> float:
    """Kuantisasi posisi sudut sesuai resolusi encoder kuadratur 2400 cacah/put."""
    return float(np.round(theta_rad / p.DELTA_THETA) * p.DELTA_THETA)


def rk4_step(th1, om1, tau_in, i_eq, tau_feq, b_visk, dt):
    """Satu langkah integrasi Runge-Kutta Orde 4 (RK4) untuk poros 1."""
    def deriv(th, om):
        if om <= 0.0 and tau_in <= tau_feq:
            al = 0.0
        else:
            al = (tau_in - tau_feq - b_visk * om) / i_eq
        return om, al

    k1_th, k1_om = deriv(th1, om1)
    k2_th, k2_om = deriv(th1 + 0.5 * dt * k1_th, om1 + 0.5 * dt * k1_om)
    k3_th, k3_om = deriv(th1 + 0.5 * dt * k2_th, om1 + 0.5 * dt * k2_om)
    k4_th, k4_om = deriv(th1 + dt * k3_th, om1 + dt * k3_om)

    th_next = th1 + (dt / 6.0) * (k1_th + 2.0 * k2_th + 2.0 * k3_th + k4_th)
    om_next = om1 + (dt / 6.0) * (k1_om + 2.0 * k2_om + 2.0 * k3_om + k4_om)
    return th_next, om_next


def main():
    os.makedirs("data", exist_ok=True)
    rng = np.random.default_rng(p.SEED)

    n_steps = int(round(p.T_END / p.DT_RK4))
    sample_every = int(round(p.DT_SAMPLE / p.DT_RK4))
    sample_indices = np.arange(0, n_steps + 1, sample_every)

    experiments = [("kal", t) for t in p.TAU_KAL_MNM] + [("uji", t) for t in p.TAU_UJI_MNM]
    out_path = os.path.join("data", "gear_runs.csv")
    total_rows = 0

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "set", "tau_in_mNm", "tau_in_Nm", "repeat",
            "t_nom_s", "t_meas_s", "theta1_rad", "theta2_rad",
            "omega1_true_rads", "omega2_true_rads"
        ])

        for set_name, tau_mNm in experiments:
            tau_Nm = tau_mNm * 1.0e-3
            for rep in range(1, p.N_REPEATS + 1):
                # Variasi acak torsi gesek 5% antar-ulangan
                tau_feq_run = p.TAU_FEQ_TRUE * (1.0 + rng.normal(0.0, p.FRICTION_REL_STD))

                t_grid = np.zeros(n_steps + 1)
                th1_grid = np.zeros(n_steps + 1)
                om1_grid = np.zeros(n_steps + 1)

                th1, om1 = 0.0, 0.0
                for k in range(n_steps):
                    th1, om1 = rk4_step(
                        th1, om1, tau_Nm, p.I_EQ_TRUE, tau_feq_run, p.B_VISK, p.DT_RK4
                    )
                    t_grid[k + 1] = (k + 1) * p.DT_RK4
                    th1_grid[k + 1] = th1
                    om1_grid[k + 1] = om1

                # Pencuplikan 50 Hz dengan jitter waktu dan kuantisasi encoder
                for idx in sample_indices:
                    t_nom = t_grid[idx]
                    if idx == 0:
                        t_meas = 0.0
                    else:
                        t_meas = float(np.clip(t_nom + rng.normal(0.0, p.TIME_JITTER_STD), 0.0, p.T_END))

                    th1_true = float(np.interp(t_meas, t_grid, th1_grid))
                    th2_true = p.N_RATIO * th1_true
                    om1_true = float(np.interp(t_meas, t_grid, om1_grid))
                    om2_true = p.N_RATIO * om1_true

                    th1_q = quantize_encoder(th1_true)
                    th2_q = quantize_encoder(th2_true)

                    writer.writerow([
                        set_name, tau_mNm, f"{tau_Nm:.6f}", rep,
                        f"{t_nom:.4f}", f"{t_meas:.6f}",
                        f"{th1_q:.6f}", f"{th2_q:.6f}",
                        f"{om1_true:.6f}", f"{om2_true:.6f}"
                    ])
                    total_rows += 1

    print(f"[OK] Data percobaan virtual disimpan ke {out_path} ({total_rows} baris).")


if __name__ == "__main__":
    main()