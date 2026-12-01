#!/bin/bash
# Re-run from NSCF onward (SCF charge density in ./tmp is reused).
set -e
cd "$(dirname "$0")"
MPI="mpirun -np 4 env LD_PRELOAD=/home/haney411/wrk/qe/fix_snprintf.so"
t0=$SECONDS
$MPI pw.x -nk 4 -in mos2_nscf.in > mos2_nscf.out;          echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < mos2.pw2wan > mos2_pw2wan.out;       echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
