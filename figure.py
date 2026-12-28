#!/usr/bin/env python3
"""Run time of chi and Sigma_c against the number of ranks per time group (2 nodes)."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, MultipleLocator, NullLocator

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"],
                     "font.size": 11, "mathtext.default": "it"})
SYSTEMS = (("GW_WSe2_aug-TZVP_k12", "WSe$\\mathrm{_2}$, 12×12 k-points"),
           ("GW_ZrO2_aug-SZV_k2", "ZrO$\\mathrm{_2}$, 2×2×2 k-points"))
LAYOUTS = (("16", "tab:blue", "o"), ("64", "tab:red", "s"))

times = defaultdict(list)
for row in csv.DictReader(open("results.csv")):
    if row["run"].startswith("runs_group_size/scan"):
        key = row["system"], row["ranks_per_node"], int(row["ranks_per_time_group"])
        times[key].append(float(row["compute_chi_s"]) + float(row["compute_Sigma_c_and_QP_s"]))

figure, panels = plt.subplots(1, 2, figsize=(5.6, 4.1), sharey=True)
for panel, (system, title), label in zip(panels, SYSTEMS, "ab"):
    for ranks, color, marker in LAYOUTS:
        sizes = sorted(size for s, r, size in times if s == system and r == ranks)
        mean = [sum(times[system, ranks, size]) / len(times[system, ranks, size]) for size in sizes]
        panel.plot(sizes, mean, color=color, marker=marker, ms=6 if ranks == "16" else 4.5, label=f"2 nodes, {ranks} ranks per node")
        last = ranks == LAYOUTS[-1][0]
        panel.plot(sizes[0], mean[0], "D", ms=14, mfc="none", mec="tab:green", mew=1.6, ls="none",
                   label="chosen by the current CP2K master" if last else None)
        whole_node = sizes.index(int(ranks))
        panel.plot(sizes[whole_node], mean[whole_node], "o", ms=15, mfc="none", mec="black", mew=1.4, ls="none",
                   label="chosen by this pull request (one node)" if last else None)
    panel.set_xscale("log", base=2)
    panel.xaxis.set_major_locator(FixedLocator([2, 4, 8, 16, 32, 64, 128]))
    panel.xaxis.set_minor_locator(NullLocator())
    panel.xaxis.set_major_formatter(lambda value, _: f"{value:.0f}")
    panel.yaxis.set_major_locator(MultipleLocator(10))
    panel.yaxis.set_minor_locator(MultipleLocator(5))
    panel.set_xlim(1.35, 190)
    panel.set_ylim(0, 50)
    panel.grid(True, color="0.85", linewidth=0.5)
    panel.grid(True, which="minor", color="0.93", linewidth=0.5)
    panel.set_axisbelow(True)
    panel.set_xlabel("MPI ranks per time group", fontsize=10.5)
    panel.set_title(title, fontsize=11)
    panel.text(0.03, 0.96, f"({label})", transform=panel.transAxes, va="top")
panels[0].set_ylabel("Run time of $χ$ and $Σ_{\\mathrm{c}}$ (s)")
handles, labels = panels[0].get_legend_handles_labels()
figure.legend(handles, labels, loc="upper center", ncol=1, frameon=True, fancybox=False, edgecolor="black",
              facecolor="white", framealpha=1, fontsize=10, markerscale=0.6)
figure.tight_layout(rect=(0, 0, 1, 0.76))
figure.savefig("group_size.png", dpi=200)
