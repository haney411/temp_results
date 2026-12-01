#!/bin/bash
# SCF -> DFT bands (separate outdir) -> w90 -pp -> NSCF -> pw2wannier90.
# wannier90.x itself is run by hand after the windows are set in gaas.win.
set -e
cd "$(dirname "$0")"
MPI="mpirun -np 4 env LD_PRELOAD=/home/haney411/wrk/qe/fix_snprintf.so"
PW="$MPI pw.x -nk 4"
t0=$SECONDS
$PW -in gaas_scf.in > gaas_scf.out;                 echo "scf done $((SECONDS-t0))s"
rm -rf tmp_bands && cp -r tmp tmp_bands
sed "s#'./tmp'#'./tmp_bands'#" gaas_bands.in > gaas_bands_run.in
$PW -in gaas_bands_run.in > gaas_bands.out;         echo "bands done $((SECONDS-t0))s"
printf "&BANDS
  prefix='gaas'
  outdir='./tmp_bands'
  filband='gaas_bands.dat'
  lsym=.false.
/
" > gaas_bandpp.in
$MPI bands.x < gaas_bandpp.in > gaas_bandpp.out;    echo "bandpp done"
sed -e 's/WIN_MAX/100.0/' -e 's/FROZ_MAX/0.0/' gaas.win > pp_tmp.win
cp pp_tmp.win gaas_pp.win && rm pp_tmp.win
/home/haney411/wrk/wannier90_source/wannier90/wannier90.x -pp gaas_pp && mv gaas_pp.nnkp gaas.nnkp;      echo "pp done"
$PW -in gaas_nscf.in > gaas_nscf.out;               echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < gaas.pw2wan > gaas_pw2wan.out; echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
