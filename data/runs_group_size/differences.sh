#!/bin/bash
# Series 2: largest difference in meV of all energies (levels, self-energies, quasiparticle energies) and gaps. Usage: differences.sh <reference folder> <folders...>
ref=$1; shift
for d in "$@"; do grep -a "TEST.*slots" $d/run.out | sed "s|^|$d: |"
 for f in bandstructure_SCF_and_G0W0 bandstructure_SCF_and_G0W0_plus_SOC gaps; do
  if [ $f = gaps ]; then a=$(mktemp); b=$(mktemp); grep -a "gap (eV)" $ref/run.out > $a; grep -a "gap (eV)" $d/run.out > $b; else a=$ref/$f; b=$d/$f; fi
  paste -d'|' $a $b | awk -F'|' -v n="$d $f" '{k=split($1,x," "); l=split($2,y," "); if (k!=l) bad++; for(i=1;i<=k;i++) if (x[i] ~ /^-?[0-9]+\.[0-9]+$/) {c++; e=(x[i]-y[i])*1000; if (e<0) e=-e; if (e>m) m=e}} END {printf "%s: %d numbers, largest difference %.4f meV, lines that do not match: %d\n", n, c, m, bad}'
 done; done
