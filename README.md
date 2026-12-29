# Periodic RI-RS GW: number of MPI ranks per time group

Measurements for pull request [cp2k/cp2k#7517](https://github.com/cp2k/cp2k/pull/7517) on Noctua 2 (128 cores per node), and for MgH₂ on Otus.

In periodic RI-RS GW, the MPI ranks are divided into groups. Each group computes the polarizability χ and the self-energy Σ for some of the 30 imaginary-time points.

![Run time against group size](group_size.png)

2 nodes, sum of `compute_chi` and `compute_Sigma_c_and_QP`, mean over the runs (one or two per point). Green diamonds: group size chosen by the CP2K master of 28 December 2026; black circles: chosen by the pull request.

![Run time of the three versions](versions.png)

`pr`: first version of the pull request (at least one whole node per group). `pr2`: new version (at most as many ranks per group as representative k-points, if memory allows).

![Run time of MgH2](large.png)

MgH₂ with all electrons and 11×11×16 k-points on Otus (192 cores per node, 24 MPI ranks with 8 threads per node), one calculation per bar. Both versions ran one after the other in the same Slurm job on the same nodes; no other job used these nodes. Both versions also contain pull request [cp2k/cp2k#7256](https://github.com/cp2k/cp2k/pull/7256).

![Run time with the smallest groups](smallest_group.png)

MgH₂ on 4 nodes with a third rule: the smallest group that fits into memory, with up to as many batches of grid pairs as there are groups (`smallest_group.patch`, on top of the pull request). It chooses 8 ranks per group with 9 batches for χ and 12 ranks per group with 8 batches for Σ<sub>c</sub>; the pull request chooses 24 ranks with 2 and 3 batches. "Copying" is the routine `gather_group_columns`, which copies the matrix Z(q) and the orbitals ψ(k) at the grid points to every group. The pull request and the third rule ran one after the other in one Slurm job; the current CP2K master is the run of the figure above (another job).

| Folder | Content |
|---|---|
| `data/runs/<nodes>_nodes_<ranks>x<threads>/<system>/` | `master_1`, `master_2`: current CP2K master; `pr_1`, `pr_2`: first version of the pull request; `pr2_1`, `pr2_2`: new version. `callgraph_all_ranks.tar.gz` holds the `*.callgraph` files of all ranks (`CALLGRAPH ALL`) |
| `data/runs_group_size/scan_<ranks>x<threads>/` | runs with a fixed group size, 2 nodes (figure) |
| `data/runs_group_size/shared_round/` | 4 nodes: current CP2K master against 1, 3 and 4 batches of grid pairs; with 3 and 4 batches the last two time points are shared between the groups |
| `data/runs_large/MgH2_<nodes>_nodes/` | MgH₂ on Otus: `master` and `pr2`, input `run.inp`, job script `MgH2.sbatch` |
| `data/runs_large/MgH2_4_nodes_second_job/` | second run of the pull request (`pr2`) and `smallest_group`, job script `MgH2_second_job.sbatch` |
| `results.csv` | group sizes, run times, memory per node and gap of every run |

- `data/runs_group_size/scan.patch` fixes the group size and the number of batches through environment variables. It is only for these tests.
- `results.csv` is written by `collect_results.py`, the figures by `figure.py`, `figure_versions.py`, `figure_large.py` and `figure_smallest_group.py`.
- The runs `pr2` of WSe₂, Si and ZnO on 4 nodes had one slow node (the unchanged routine `compute_d_lP_R_analytic` took up to 107 s instead of 69 s). Do not compare their run times.
- Two identical runs of the current CP2K master differ by up to 0.18 eV for a few levels far from the gap (`shared_round`, `master_1` and `master_2`). The gaps agree within 1 meV in all runs of a system.
