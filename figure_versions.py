#!/usr/bin/env python3
"""Run time of chi and Sigma_c on 2 nodes: current CP2K master, first and second version of the pull request."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"],
                     "font.size": 11, "mathtext.default": "it"})
SYSTEMS = (("GW_ZrO2_aug-SZV_k2", "ZrO$\\mathrm{_2}$\n2×2×2"), ("GW_ZnO_all-electron_def2-TZVP_k4", "ZnO\n4×4×4"),
           ("GW_WSe2_aug-TZVP_k12", "WSe$\\mathrm{_2}$\n12×12"), ("GW_Si_aug-TZVP_k8", "Si\n8×8×8"))
VERSIONS = (("master", "current CP2K master", "0.6"), ("pr", "first version of this pull request", "tab:orange"),
            ("pr2", "new version of this pull request", "tab:blue"))
BAR_WIDTH = 0.27

times = defaultdict(list)
for row in csv.DictReader(open("results.csv")):
    folders = row["run"].split("/")
    if folders[0] == "runs" and row["nodes"] == "2":
        key = row["ranks_per_node"], row["system"], folders[3].rsplit("_", 1)[0]
        times[key].append(float(row["compute_chi_s"]) + float(row["compute_Sigma_c_and_QP_s"]))

figure, panels = plt.subplots(1, 2, figsize=(5.6, 4.1), sharey=True)
for panel, ranks, label in zip(panels, ("16", "64"), "ab"):
    for i, (version, name, color) in enumerate(VERSIONS):
        mean = [sum(times[ranks, s, version]) / len(times[ranks, s, version]) for s, _ in SYSTEMS]
        panel.bar([x + (i - 1) * BAR_WIDTH for x in range(len(SYSTEMS))], mean, BAR_WIDTH, color=color,
                  edgecolor="black", linewidth=0.6, label=name)
    panel.set_xticks(range(len(SYSTEMS)), [name for _, name in SYSTEMS], fontsize=9.5)
    panel.yaxis.set_major_locator(MultipleLocator(10))
    panel.yaxis.set_minor_locator(MultipleLocator(5))
    panel.set_ylim(0, 50)
    panel.grid(True, color="0.85", linewidth=0.5)
    panel.grid(True, which="minor", color="0.93", linewidth=0.5)
    panel.set_axisbelow(True)
    panel.set_title(f"2 nodes, {ranks} ranks per node", fontsize=10.5)
    panel.text(0.03, 0.96, f"({label})", transform=panel.transAxes, va="top")
    panel.set_xlabel("system and k-points", fontsize=10.5)
panels[0].set_ylabel("Run time of $χ$ and $Σ_{\\mathrm{c}}$ (s)")
handles, labels = panels[0].get_legend_handles_labels()
figure.legend(handles, labels, loc="upper center", ncol=1, frameon=True, fancybox=False, edgecolor="black",
              facecolor="white", framealpha=1, fontsize=10)
figure.tight_layout(rect=(0, 0, 1, 0.80))
figure.savefig("versions.png", dpi=200)
