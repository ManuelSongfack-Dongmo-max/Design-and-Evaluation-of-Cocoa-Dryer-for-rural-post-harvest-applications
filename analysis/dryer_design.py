"""Design calculations for the indirectly heated charcoal cocoa dryer.

Reproduces the analytical estimates (Table 4) of the article: drying load,
energy terms, psychrometric airflow, bed pressure drop, fan operating point,
combustion, heat-exchanger rating, structure and PV supply.
All values are sizing estimates, not measured performance.

Run:  python dryer_design.py        (needs numpy and scipy)
"""
import math
import numpy as np
from scipy.optimize import brentq

P = 101.325  # kPa

def pws(T):
    """Saturation pressure of water [kPa], Hyland-Wexler (over liquid), T in degC."""
    Tk = T + 273.15
    ln = (-5.8002206e3 / Tk + 1.3914993 - 4.8640239e-2 * Tk
          + 4.1764768e-5 * Tk**2 - 1.4452093e-8 * Tk**3 + 6.5459673 * math.log(Tk))
    return math.exp(ln) / 1000

def W_of(T, phi):
    return 0.622 * phi * pws(T) / (P - phi * pws(T))

def h_of(T, W):
    return 1.006 * T + W * (2501 + 1.86 * T)

# ---- inputs (Table 2) ---------------------------------------------------
m0, M0, Mf, td_h = 100.0, 0.60, 0.07, 48.0
T_in, T_a, phi_a, phi_out = 50.0, 30.0, 0.80, 0.70
c_s, c_w, h_fg = 1.7, 4.18, 2382.0
k_ins, delta, h_i, h_o = 0.04, 0.04, 8.0, 10.0
A_wall = 4.25 - 0.70                     # chamber envelope minus shared partition [m^2]
LHV = 30e3                               # kJ/kg
n_t, D_t, L_t = 3, 0.10, 0.40
rho_b, eps, d_p = 600.0, 0.40, 0.012
mu, rho = 1.95e-5, 1.09                  # air at 50 degC
p0, V0, n_f = 24.5, 110.0, 3             # fan: Pa, m^3/h, number
s_open = 0.40
td = td_h * 3600

print("--- Drying load and energy ---")
m_s = m0 * (1 - M0)
m_bf = m_s / (1 - Mf)
m_w = m0 - m_bf
print(f"dry solids {m_s:.1f} kg, final mass {m_bf:.1f} kg, water {m_w:.1f} kg "
      f"({m_w/td_h:.2f} kg/h)")
Q_ev = m_w * h_fg / 1e3
Q_s = (m_s * c_s + m0 * M0 * c_w) * (T_in - T_a) / 1e3
U = 1 / (1 / h_i + delta / k_ins + 1 / h_o)
Qw_dot = U * A_wall * (T_in - T_a)
print(f"Q_ev {Q_ev:.1f} MJ, Q_s <= {Q_s:.1f} MJ, U {U:.3f} W/m2K, "
      f"wall loss {Qw_dot:.0f} W = {Qw_dot*td/1e6:.1f} MJ")

print("--- Psychrometric airflow ---")
W_a = W_of(T_a, phi_a)
h_in = h_of(T_in, W_a)
T_out = brentq(lambda T: h_of(T, W_of(T, phi_out)) - h_in, T_a - 10, T_in)
W_out = W_of(T_out, phi_out)
ma = (m_w / td) / (W_out - W_a)
v_in = 287.05 * (T_in + 273.15) / (P * 1e3) * (1 + 1.6078 * W_a)  # m^3 per kg dry air
V_dot = ma * v_in * 3600
Q_air = ma * (h_in - h_of(T_a, W_a))
print(f"W_a {1e3*W_a:.1f} g/kg, exhaust {T_out:.1f} degC, pick-up {1e3*(W_out-W_a):.1f} g/kg")
print(f"air {ma:.3f} kg/s ({V_dot:.0f} m3/h), heat to air {Q_air:.2f} kW "
      f"= {Q_air*td/1e3:.0f} MJ")

print("--- Bed and fan operating point ---")
A_tr = 0.70 * 0.42
H_b = m0 / (5 * A_tr * rho_b)
def ergun(v):  # Pa per bed
    return H_b * (150 * mu * (1 - eps)**2 * v / (eps**3 * d_p**2)
                  + 1.75 * rho * (1 - eps) * v**2 / (eps**3 * d_p))
v_d = V_dot / 3600 / A_tr
print(f"bed {H_b:.2f} m deep, {m0/(5*A_tr):.0f} kg/m2, v {v_d:.2f} m/s, "
      f"{ergun(v_d):.1f} Pa/bed")
A_tube, A_duct, A_exh = math.pi * D_t**2 / 4, math.pi * 0.15**2 / 4, math.pi * D_t**2 / 4
K_pp = (1 / (0.62 * s_open) - 1)**2
def dp_path(Vh, trays):
    Q = Vh / 3600
    q = lambda K, A, n=1: K * rho * (Q / n / A)**2 / 2
    dp = q(1.62, A_tube, 3) + q(1.76, A_duct) + q(1.5, A_exh, 3) + 5 * q(K_pp, A_tr)
    if trays == "series":
        dp += 5 * ergun(Q / A_tr)
    elif trays == "parallel":
        dp += ergun(Q / 5 / A_tr)
    return dp
fan = lambda Vh: p0 * (1 - (Vh / (n_f * V0))**2)
print(f"other path losses at {V_dot:.0f} m3/h: {dp_path(V_dot, 'empty'):.0f} Pa")
for case in ("empty", "parallel", "series"):
    Vop = brentq(lambda V: fan(V) - dp_path(V, case), 1, n_f * V0)
    print(f"  operating point, {case:8s}: {Vop:5.0f} m3/h at {fan(Vop):.1f} Pa")

print("--- Combustion ---")
C, H, O = 0.80, 0.03, 0.10
AF = 11.51 * C + 34.3 * (H - O / 8)
print(f"AF_st {AF:.1f}, with 100 % excess air {2*AF:.1f}")
for eta in (0.6, 0.5, 0.4):
    Pf = (Q_air + Qw_dot / 1e3) / eta
    print(f"  eta_hx {eta}: firing {Pf:.1f} kW, charcoal {Pf/LHV*3600:.2f} kg/h, "
          f"{Pf/LHV*td:.1f} kg per batch")
print(f"stack head, 1.5 m flue at 200 degC: {9.81*1.5*(1.16-0.75):.1f} Pa")

print("--- Heat-exchanger rating ---")
md_t = ma / n_t
Re = 4 * md_t / (math.pi * D_t * mu)
f = (0.790 * math.log(Re) - 1.64)**-2
Pr, k_air, cp = 0.71, 0.0277, 1.007e3
Nu = (f / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(f / 8) * (Pr**(2 / 3) - 1))
h_t = Nu * k_air / D_t
A_t = n_t * math.pi * D_t * L_t
print(f"Re {Re:.0f}, Nu {Nu:.1f}, h_t {h_t:.1f} W/m2K, A_t {A_t:.3f} m2, "
      f"NTU {h_t*A_t/(ma*cp):.3f}")
for Tw in (100, 130, 160, 190):
    Tout = Tw - (Tw - T_a) * math.exp(-h_t * A_t / (ma * cp))
    L50 = -ma * cp * math.log((Tw - 50) / (Tw - T_a)) / (h_t * n_t * math.pi * D_t)
    print(f"  Tw {Tw}: outlet {Tout:.1f} degC, length for 50 degC {L50:.2f} m")

print("--- Shell temperature, rail, PV ---")
for Ti in (50, 150):
    print(f"  shell at {Ti} degC inside: {T_a + U*(Ti-T_a)/h_o:.1f} degC")
w = (20 + 3) * 9.81 / 2 / 0.70
I, c, L, E = 0.39e-8, 14.02e-3, 0.70, 200e9
print(f"  rail: w {w:.0f} N/m, deflection {1e3*5*w*L**4/(384*E*I):.2f} mm, "
      f"stress {w*L**2/8*c/I/1e6:.1f} MPa")
E_pv = 24 * 4.5 * 0.75
print(f"  PV {E_pv:.0f} Wh/day -> {E_pv/14.4:.1f} h of the three fans; "
      f"12 h needs {14.4*12/(4.5*0.75):.0f} Wp, battery for 12 h night "
      f"{14.4*12/(0.5*0.85):.0f} Wh")

print("--- Lower bound on drying time (Figure 9) ---")
for Tin in (40, 45, 50):
    h1 = h_of(Tin, W_a)
    To = brentq(lambda T: h_of(T, W_of(T, phi_out)) - h1, T_a - 10, Tin)
    for m in (ma, 0.054, 0.032):
        print(f"  T_in {Tin}, {m:.3f} kg/s: >= {m_w/(m*(W_of(To,phi_out)-W_a))/3600:.0f} h")
