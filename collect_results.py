#!/usr/bin/env python3
"""Write results.csv: group sizes, run times, memory and gap of every finished run below data/."""
import csv
import re
from pathlib import Path

ROUTINES = ("compute_chi", "compute_Sigma_c_and_QP", "gather_group_columns", "mp_alltoall_z11v", "CP2K")


def total_time(text, routine):
    """Last column (maximum over the ranks) of the timing table; empty if the routine is not listed."""
    lines = [l.split() for l in text.splitlines() if l.startswith(f" {routine} ") and len(l.split()) >= 6]
    return lines[-1][-1] if lines else ""


with open("results.csv", "w", newline="") as output:
    table = csv.writer(output)
    table.writerow(["run", "nodes", "ranks_per_node", "threads", "system", "ranks_per_time_group",
                    *(f"{r}_s" for r in ROUTINES), "memory_per_node_GB", "G0W0_direct_gap_eV"])
    for path in sorted(Path("data").rglob("run.out")):
        text = path.read_text(errors="replace")
        folder = path.parent.relative_to("data")
        if folder.parts[0] in ("runs", "runs_same_nodes"):
            nodes, layout = re.match(r"(\d+)_nodes_(\w+)", folder.parts[1]).groups()
        else:
            nodes, layout = (4, "16x8") if "shared" in folder.parts[1] else (2, folder.parts[1][5:])
        ranks, threads = layout.split("x")
        groups = {m for m in re.findall(r"split over \d+ groups of (\d+) MPI ranks", text)}
        size = "/".join(sorted(groups)) or str(int(nodes) * int(ranks))
        memory = max(float(l.split()[1]) for l in (path.parent / "memory.txt").read_text().splitlines() if l.strip())
        gap = re.findall(r"G0W0 direct band gap \(eV\):\s+([\d.]+)", text)
        table.writerow([folder, nodes, ranks, threads, folder.parts[2], size,
                        *(total_time(text, r) for r in ROUTINES), memory, gap[-1] if gap else ""])
