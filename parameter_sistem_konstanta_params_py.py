"""
params.py
---------
Penyimpanan terpusat seluruh konstanta fisis, parameter geometri roda gigi,
parameter sistem "nyata" (virtual plant), spesifikasi encoder optik 600 PPR,
serta bibit acak tetap (SEED = 2026) untuk menjamin keterulangan hasil 100%.
"""

import numpy as np

# =========================================================================
# 1. BIBIT ACAK TETAP (REPRODUCIBILITY)
# =========================================================================
SEED = 2026

# =========================================================================
# 2. PARAMETER GEOMETRI RODA GIGI (RASIO 2:1 STEP-UP)
# =========================================================================
R1 = 0.060          # Jari-jari pitch Gear 1 / Driver (m) [60 mm]
Z1 = 40             # Jumlah gigi Gear 1
M1 = 0.400          # Massa Gear 1 (kg)

R2 = 0.030          # Jari-jari pitch Gear 2 / Driven (m) [30 mm]
Z2 = 20             # Jumlah gigi Gear 2
M2 = 0.100          # Massa Gear 2 (kg)

N_RATIO = R1 / R2   # Rasio transmisi n = R1/R2 = Z1/Z2 = 2.0

# Momen inersia geometris ideal cakram pejal: I = 1/2 * M * R^2
I1_GEOM = 0.5 * M1 * (R1 ** 2)                    # 7.20e-4 kg m^2
I2_GEOM = 0.5 * M2 * (R2 ** 2)                    # 4.50e-5 kg m^2
I_EQ_GEOM = I1_GEOM + (N_RATIO ** 2) * I2_GEOM    # 9.00e-4 kg m^2

# =========================================================================
# 3. PARAMETER SISTEM "NYATA" (VIRTUAL PLANT - TERPISAH DARI MODEL IDEAL)
# =========================================================================
# Memperhitungkan tambahan inersia hub dan poros
I1_TRUE = 7.60e-4                                 # kg m^2
I2_TRUE = 5.00e-5                                 # kg m^2
I_EQ_TRUE = I1_TRUE + (N_RATIO ** 2) * I2_TRUE    # 9.60e-4 kg m^2

# Torsi gesek Coulomb bantalan poros 1 & 2
TAU_F1_TRUE = 4.0e-3                              # N m
TAU_F2_TRUE = 2.0e-3                              # N m
TAU_FEQ_TRUE = TAU_F1_TRUE + N_RATIO * TAU_F2_TRUE  # 8.0e-3 N m

# Redaman kental (tidak dimasukkan ke model regresi linear)
B_VISK = 1.5e-5                                   # N m s/rad

# Ketidakpastian / derau eksperimen virtual
FRICTION_REL_STD = 0.05     # Variasi acak torsi gesek 5% antar-ulangan
TIME_JITTER_STD = 0.5e-3    # Jitter waktu pencuplikan 0.5 ms

# =========================================================================
# 4. SPESIFIKASI ENCODER OPTIK & INTEGRATOR RK4
# =========================================================================
ENCODER_PPR = 600                                 # Pulses Per Revolution
COUNTS_PER_REV = ENCODER_PPR * 4                  # Mode kuadratur 4x (2400 cacah/put)
DELTA_THETA = 2.0 * np.pi / COUNTS_PER_REV        # Resolusi sudut ~ 2.618 mrad

DT_RK4 = 1.0e-4             # Langkah waktu integrasi RK4 (0.1 ms)
DT_SAMPLE = 0.020           # Interval cuplik encoder (20 ms = 50 Hz)
T_END = 1.0                 # Durasi simulasi per ulangan (s)

# =========================================================================
# 5. SKENARIO EKSPERIMEN KALIBRASI, UJI, & VARIASI RASIO
# =========================================================================
TAU_KAL_MNM = [20, 35, 50, 65, 80]                # 5 titik kalibrasi (mN m)
TAU_UJI_MNM = [28, 58, 95]                        # 3 titik uji independen (mN m)
N_REPEATS = 3                                     # 3 ulangan per torsi
RATIO_LIST = [1.0, 2.0, 3.0, 4.0]                 # Variasi rasio gear n
TAU_NOMINAL = 0.050                               # Torsi nominal uji energi (N m)