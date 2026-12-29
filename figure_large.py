#!/usr/bin/env python3
"""Total run time of G0W0 for MgH2 on 2 and 4 nodes: current CP2K master and the pull request."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Liberation Sans", "Arial", "DejaVu Sans"],
                     "font.size": 11, "mathtext.default": "it"})
VERSIONS = (("master", "current\nCP2K master"), ("pr2", "this pull\nrequest"))


def routine_time(output, routine):
    """Largest total time of a routine over all ranks, in s"""
    words = [line.split() for line in open(output)]
    return next(float(w[6]) for w in words if len(w) == 7 and w[0] == routine and w[1].isdigit())


figure, panels = plt.subplots(1, 2, figsize=(5.0, 3.9), sharey=True)
for panel, nodes, label in zip(panels, (2, 4), "ab"):
    outputs = [f"data/runs_large/MgH2_{nodes}_nodes/{folder}/run.out" for folder, _ in VERSIONS]
    chi_sigma = [routine_time(o, "compute_chi") + routine_time(o, "compute_Sigma_c_and_QP") for o in outputs]
    other = [routine_time(o, "CP2K") - t for o, t in zip(outputs, chi_sigma)]
    print(nodes, chi_sigma, other)
    panel.bar(range(2), chi_sigma, 0.55, color="tab:blue", edgecolor="black", linewidth=0.6, label="$χ$ and $Σ_{\\mathrm{c}}$")
    panel.bar(range(2), other, 0.55, bottom=chi_sigma, color="0.75", edgecolor="black", linewidth=0.6,
              label="all other steps")
    panel.set_xticks(range(2), [name for _, name in VERSIONS], fontsize=10)
    panel.set_xlim(-0.6, 1.6)
    panel.set_ylim(0, 3000)
    panel.yaxis.set_major_locator(MultipleLocator(500))
    panel.yaxis.set_minor_locator(MultipleLocator(100))
    panel.grid(True, color="0.85", linewidth=0.5)
    panel.grid(True, which="minor", color="0.93", linewidth=0.5)
    panel.set_axisbelow(True)
    panel.text(0.03, 0.97, f"({label})  {nodes} nodes", transform=panel.transAxes, va="top")
panels[0].set_ylabel("Run time of the $G$$\\mathrm{_0}$$W$$\\mathrm{_0}$ calculation (s)")
handles, labels = panels[0].get_legend_handles_labels()
figure.legend(handles, labels, loc="upper center", ncol=2, frameon=True, fancybox=False, edgecolor="black",
              facecolor="white", framealpha=1, fontsize=10)
figure.text(0.5, 0.855, "MgH$\\mathrm{_2}$, 11×11×16 k-points, 24 MPI ranks per node", ha="center", fontsize=10.5)
figure.tight_layout(rect=(0, 0, 1, 0.87))
figure.savefig("large.png", dpi=200)
