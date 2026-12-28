#!/bin/bash
# Series 1: maximum time over the ranks in s (last column of the CP2K timing report) and memory per node. Usage: timings.sh <run folders...>
printf "%-55s" run; R="compute_chi compute_Sigma_c_and_QP gather_group_columns prepare_self_energy_groups mp_alltoall_z11v ri_rs_kp_create CP2K"; printf " %s" $R GB_per_node; echo
for d in "$@"; do printf "%-55s" "$(echo $d | sed 's/\/$//')"; for r in $R; do printf " %9s" "$(awk -v r=$r '$1==r && NF==7 {x=$7} END {print x==""?"-":x}' $d/run.out)"; done
 echo "  $(cut -d' ' -f2 $d/memory.txt | tr '\n' ' ') exit $(cat $d/exit_code 2>/dev/null)"; done
