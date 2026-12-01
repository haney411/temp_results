#!/bin/bash
# SCF -> DFT bands (separate outdir) -> w90 -pp -> NSCF -> pw2wannier90.
# wannier90.x itself is run by hand after the windows are set in wte2.win.
set -e
cd "$(dirname "$0")"
MPI="mpirun -np 4 env LD_PRELOAD=/home/haney411/wrk/qe/fix_snprintf.so"
PW="$MPI pw.x -nk 4"
t0=$SECONDS
$PW -in wte2_scf.in > wte2_scf.out;                 echo "scf done $((SECONDS-t0))s"
rm -rf tmp_bands && cp -r tmp tmp_bands
sed "s#'./tmp'#'./tmp_bands'#" wte2_bands.in > wte2_bands_run.in
$PW -in wte2_bands_run.in > wte2_bands.out;         echo "bands done $((SECONDS-t0))s"
printf "&BANDS
  prefix='wte2'
  outdir='./tmp_bands'
  filband='wte2_bands.dat'
  lsym=.false.
/
" > wte2_bandpp.in
$MPI bands.x < wte2_bandpp.in > wte2_bandpp.out;    echo "bandpp done"
sed -e 's/WIN_MAX/100.0/' -e 's/FROZ_MAX/0.0/' wte2.win > pp_tmp.win
cp pp_tmp.win wte2_pp.win && rm pp_tmp.win
/home/haney411/wrk/wannier90_source/wannier90/wannier90.x -pp wte2_pp && mv wte2_pp.nnkp wte2.nnkp;      echo "pp done"
$PW -in wte2_nscf.in > wte2_nscf.out;               echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < wte2.pw2wan > wte2_pw2wan.out; echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
