"""Energy balance and drying-time estimate for one 100 kg batch.

Reproduces the analytical sizing of Chapter 2.5 of the thesis from the
input parameters of Table 2.7. Run:  python energy_balance.py
"""
import math

# ---- inputs (Table 2.7) -------------------------------------------------
m_b   = 100.0      # wet cocoa beans per batch [kg]
M0    = 0.55       # initial moisture content, wet basis [-]
Mf    = 0.07       # target moisture content, wet basis [-]
Me    = 0.06       # equilibrium moisture content [-]
T_amb = 30.0       # ambient temperature [degC]
T_dry = 60.0       # drying chamber temperature [degC]
t_h   = 48.0       # drying time [h]
CV_f  = 30_000.0   # calorific value of charcoal [kJ/kg]
h_fg  = 2257.0     # latent heat of vaporisation [kJ/kg]
c_b   = 1.7        # specific heat of beans [kJ/(kg K)]
k_ins = 0.04       # glass wool conductivity [W/(m K)]
A     = 5.32       # wall area [m^2]
d     = 0.04       # insulation thickness [m]
eta_assumed = 0.35 # overall dryer efficiency assumed for fuel sizing [-]
k_dry = 0.06       # Newton drying constant [1/h]

# ---- energy balance -----------------------------------------------------
m_w    = m_b * (M0 - Mf)                       # water removed, as in the thesis [kg]
m_w_ex = m_b * (M0 - Mf) / (1 - Mf)            # exact mass balance on dry matter [kg]
Q_evap = m_w * h_fg                            # [kJ]
Q_sens = m_b * c_b * (T_dry - T_amb)           # [kJ]
Q_loss = k_ins * A / d * (T_dry - T_amb) * t_h * 3600 / 1000  # wall conduction only [kJ]
Q_tot  = Q_evap + Q_sens + Q_loss
m_f    = Q_tot / (CV_f * eta_assumed)          # charcoal per batch [kg]
eta_ev = Q_evap / (m_f * CV_f)                 # share of fuel energy used to evaporate water

# ---- drying kinetics (Newton model, MR = exp(-k t)) ---------------------
M_end = Me + (M0 - Me) * math.exp(-k_dry * t_h)
t_to  = lambda M: math.log((M0 - Me) / (M - Me)) / k_dry

print(f"Water removed (thesis formula)   : {m_w:8.1f} kg")
print(f"Water removed (dry-matter basis) : {m_w_ex:8.1f} kg")
print(f"Evaporation energy               : {Q_evap/1e3:8.1f} MJ")
print(f"Sensible heat of beans           : {Q_sens/1e3:8.1f} MJ")
print(f"Wall conduction loss over {t_h:.0f} h  : {Q_loss/1e3:8.1f} MJ")
print(f"Total heat demand                : {Q_tot/1e3:8.1f} MJ")
print(f"Charcoal per batch (eta = {eta_assumed:.2f})  : {m_f:8.1f} kg")
print(f"Evaporation / fuel energy        : {100*eta_ev:8.1f} %")
print(f"Moisture after {t_h:.0f} h (k = {k_dry} 1/h): {100*M_end:8.2f} %")
print(f"Time to reach 7.5 % / 7.0 %       : {t_to(0.075):5.1f} h / {t_to(0.07):5.1f} h")
