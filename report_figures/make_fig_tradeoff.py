# Redraws report Figure 4 from outputs/03_results.xlsx (sheet base_case), written by 03_simulation.ipynb.
import sys, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
src = sys.argv[1] if len(sys.argv) > 1 else "outputs/03_results.xlsx"
b = pd.read_excel(src, sheet_name="base_case", index_col=0)
b.index = b.index.str.strip()
pol = ["B0", "P50", "P80", "P90", "P95"]
plt.rcParams.update({"font.family": "serif", "font.serif": ["Liberation Serif", "Times New Roman", "Times"],
                     "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(7.0, 2.45), gridspec_kw={"width_ratios": [1, 1.25]})
x = b.loc["Electives deferred", pol] + b.loc["Electives transferred", pol]
y = b.loc["Emergencies without a bed (patients)", pol]
a1.plot(x, y, "-o", color="#1f4e99", ms=4, lw=1.4)
for p in pol:
    a1.annotate(p, (x[p], y[p]), xytext=(5, 3), textcoords="offset points", fontsize=8)
a1.set_xlabel("Electives deferred or transferred per week")
a1.set_ylabel("Emergencies without a bed per week")
a1.set_xlim(0, 7.2); a1.grid(alpha=.3, lw=.5)
terms = [("cost: overflow", "Overflow", "#c0392b"), ("cost: off-ward placements", "Off-ward placements", "#e59866"),
         ("cost: deferrals", "Deferrals", "#7fa7d6"), ("cost: elective transfers", "Elective transfers", "#1f4e99"),
         ("cost: surge", "Surge beds", "#7f8c8d")]
bottom = pd.Series(0.0, index=pol)
for key, lab, col in terms:
    v = b.loc[key, pol]; a2.bar(pol, v, bottom=bottom, color=col, label=lab, width=.62); bottom += v
for p in pol:
    a2.text(p, bottom[p] + 1.5, f"{b.loc['Average cost per week', p]:.2f}", ha="center", fontsize=8)
a2.set_ylabel("Average cost per week"); a2.set_ylim(0, 92)
a2.legend(frameon=False, fontsize=7.5, loc="upper left", bbox_to_anchor=(1.0, 1.0))
fig.tight_layout(w_pad=1.2)
fig.savefig(sys.argv[2] if len(sys.argv) > 2 else "fig_tradeoff.pdf")
