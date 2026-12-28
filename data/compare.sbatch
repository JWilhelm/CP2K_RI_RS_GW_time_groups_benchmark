#!/bin/bash -l
#SBATCH -p normal --exclusive --no-requeue
# Usage: sbatch -N <nodes> -t <time> compare.sbatch <ranks per node> <threads> <test> [...]
# Current CP2K master and PR 7517 in turn on the same nodes: master, pr, pr, master
D=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/94_pr7517_time_groups; N=$SLURM_JOB_NUM_NODES; P=$1; T=$2; shift 2
module --force purge; module load DefaultModules toolchain foss/2025b
L=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_noctua_f2/libint_l7/install
export OMP_NUM_THREADS=$T OPENBLAS_NUM_THREADS=1 OMP_PLACES=cores OMP_PROC_BIND=close OMP_STACKSIZE=256M; ulimit -s unlimited; BASE=$LD_LIBRARY_PATH
echo "nodes: $SLURM_JOB_NODELIST"
for t in "$@"; do for v in master_1 pr_1 pr_2 master_2; do
  R=$D/runtime_7517${v%_*}; export LD_LIBRARY_PATH=$R:$L/lib:$BASE CP2K_DATA_DIR=$R/data
  d=$D/runs/${N}_nodes_${P}x${T}/$t/$v; mkdir -p $d; cd $d; [ -e exit_code ] && continue; rm -f done memory.txt; cp $D/inputs/$t.inp run.inp
  srun --overlap -N $N --ntasks-per-node=1 -c 1 --mem=0 bash $D/node_memory.sh $d/done > memory.txt 2>/dev/null &
  sleep 3; timeout 3600 srun --overlap -N $N -n $((N*P)) --ntasks-per-node=$P -c $T --cpu-bind=cores $R/cp2k.psmp -i run.inp -o run.out < /dev/null > run.err 2>&1; c=$?
  touch done; wait; echo $c > exit_code; rm -f *RESTART* *.wfn* *.kp *.bak*
  echo "$(date +%T) $t $v exit $c $(awk '$1=="CP2K" && NF==7 {print $7}' run.out | tail -1) s, GB per node: $(cut -d' ' -f2 memory.txt | tr '\n' ' ')"
done; done; echo end
