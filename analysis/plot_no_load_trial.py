"""Plot the preliminary no-load trial (data/no_load_trial.csv).

Readings after 210 min are shown but not used: the field log and the
plotted record disagree there (see the article, Appendix A).
Run from the repository root:  python analysis/plot_no_load_trial.py
"""
import csv
import statistics
import matplotlib.pyplot as plt

rows = list(csv.DictReader(open("data/no_load_trial.csv")))
t = [int(r["time_min"]) for r in rows]
T = [float(r["field_log_degC"]) for r in rows]
used = [r["used"] == "yes" for r in rows]
rech = [r["recharge"] == "1" for r in rows]

ret = [T[i] for i in range(len(t)) if used[i] and 30 <= t[i] <= 210]
print(f"30-210 min: mean {statistics.mean(ret):.1f} degC, "
      f"std {statistics.stdev(ret):.1f} degC, n = {len(ret)}")

fig, ax = plt.subplots(figsize=(7, 3.6))
ax.axhspan(40, 60, color="#d8ecd8", label="design band 40-60 °C")
ax.axhline(30, color="grey", ls=":", lw=1, label="ambient ≈ 30 °C")
tu = [t[i] for i in range(len(t)) if used[i]]
Tu = [T[i] for i in range(len(t)) if used[i]]
ax.errorbar(tu, Tu, yerr=1.0, fmt="o-", color="#1f5fa8", capsize=3, label="measured (±1 °C)")
ax.plot([t[i] for i in range(len(t)) if not used[i]],
        [T[i] for i in range(len(t)) if not used[i]],
        "x", color="#999999", label="excluded (log/plot mismatch)")
for i in range(len(t)):
    if rech[i]:
        ax.axvline(t[i], color="#d9822b", ls="--", lw=1)
ax.plot([], [], color="#d9822b", ls="--", label="charcoal recharge")
ax.set_xlabel("Elapsed time (min)")
ax.set_ylabel("Chamber temperature (°C)")
ax.set_ylim(25, 62)
ax.legend(fontsize=8, loc="upper right", ncol=2)
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig("images/no_load_trial.png", dpi=150)
