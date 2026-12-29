#!/bin/bash
#SBATCH --partition=normal
#SBATCH --ntasks-per-node=24
#SBATCH --cpus-per-task=8
#SBATCH --exclusive
source /etc/profile >/dev/null 2>&1
module load chem CP2K/2026.2-foss-2025b-cpu >/dev/null 2>&1
D=$BENCHMARK_FOLDER
L=$LIBINT_INSTALL
export OMP_NUM_THREADS=8 OMP_PROC_BIND=close OMP_PLACES=cores OMP_STACKSIZE=256M OPENBLAS_NUM_THREADS=1; ulimit -s unlimited
echo "nodes $SLURM_JOB_NODELIST"
for T in after node_free; do
  W=$D/MgH2/${SLURM_NNODES}_nodes_second_job/$T; mkdir -p $W; cd $W || exit 1; cp $D/MgH2/gw.inp .
  CP2K_DATA_DIR=$D/runtime_$T/data LD_LIBRARY_PATH=$D/runtime_$T:$L/lib:$LD_LIBRARY_PATH \
    srun --cpus-per-task=8 --cpu-bind=cores --distribution=block:block $D/runtime_$T/cp2k.psmp -i gw.inp -o gw.out > stdout 2> stderr
  echo "$T exit $? $(date)"; rm -f *.wfn* *.kp
done
