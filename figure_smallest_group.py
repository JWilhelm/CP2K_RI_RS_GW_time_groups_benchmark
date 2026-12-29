#!/usr/bin/env python3
"""Run time of G0W0 for MgH2 on 4 nodes: current CP2K master, the pull request and the smallest groups that fit into memory."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from figure_large import routine_time

RUNS = (("MgH2_4_nodes/master", "current\nCP2K master"), ("MgH2_4_nodes_second_job/pr2", "this pull\nrequest"),
        ("MgH2_4_nodes_second_job/smallest_group", "smallest groups that\nfit into memory"))
outputs = [f"data/runs_large/{folder}/run.out" for folder, _ in RUNS]
copies = [routine_time(o, "gather_group_columns") for o in outputs]
chi_sigma = [routine_time(o, "compute_chi") + routine_time(o, "compute_Sigma_c_and_QP") - c for o, c in zip(outputs, copies)]
other = [routine_time(o, "CP2K") - t - c for o, t, c in zip(outputs, chi_sigma, copies)]
print(chi_sigma, copies, other)

figure, panel = plt.subplots(figsize=(5.0, 3.9))
bottom = [0, 0, 0]
for times, color, name in ((other, "0.75", "all other steps"), (chi_sigma, "tab:blue", "$χ$ and $Σ_{\\mathrm{c}}$ without copying"),
                           (copies, "tab:red", "copying Z and ψ to the groups")):
    panel.bar(range(3), times, 0.55, bottom=bottom, color=color, edgecolor="black", linewidth=0.6, label=name)
    bottom = [b + t for b, t in zip(bottom, times)]
panel.set_xticks(range(3), [name for _, name in RUNS])
panel.set_xlim(-0.6, 2.6)
panel.set_ylim(0, 2500)
panel.yaxis.set_major_locator(MultipleLocator(500))
panel.yaxis.set_minor_locator(MultipleLocator(100))
panel.grid(True, color="0.85", linewidth=0.5)
panel.grid(True, which="minor", color="0.93", linewidth=0.5)
panel.set_axisbelow(True)
panel.set_ylabel("Run time of the $G$$\\mathrm{_0}$$W$$\\mathrm{_0}$ calculation (s)")
panel.set_title("MgH$\\mathrm{_2}$, 11×11×16 k-points, 4 nodes, 24 MPI ranks per node", fontsize=10.5)
handles, labels = panel.get_legend_handles_labels()
panel.legend(handles[::-1], labels[::-1], loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white",
             framealpha=1, fontsize=10)
figure.tight_layout()
figure.savefig("smallest_group.png", dpi=200)
