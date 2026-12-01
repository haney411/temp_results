#!/bin/bash
# SCF -> DFT bands (separate outdir) -> w90 -pp -> NSCF -> pw2wannier90.
# wannier90.x itself is run by hand after the windows are set in ges.win.
set -e
cd "$(dirname "$0")"
MPI="mpirun -np 4 env LD_PRELOAD=/home/haney411/wrk/qe/fix_snprintf.so"
PW="$MPI pw.x -nk 4"
t0=$SECONDS
$PW -in ges_scf.in > ges_scf.out;                 echo "scf done $((SECONDS-t0))s"
rm -rf tmp_bands && cp -r tmp tmp_bands
sed "s#'./tmp'#'./tmp_bands'#" ges_bands.in > ges_bands_run.in
$PW -in ges_bands_run.in > ges_bands.out;         echo "bands done $((SECONDS-t0))s"
printf "&BANDS
  prefix='ges'
  outdir='./tmp_bands'
  filband='ges_bands.dat'
  lsym=.false.
/
" > ges_bandpp.in
$MPI bands.x < ges_bandpp.in > ges_bandpp.out;    echo "bandpp done"
sed -e 's/WIN_MAX/100.0/' -e 's/FROZ_MAX/0.0/' ges.win > pp_tmp.win
cp pp_tmp.win ges_pp.win && rm pp_tmp.win
/home/haney411/wrk/wannier90_source/wannier90/wannier90.x -pp ges_pp && mv ges_pp.nnkp ges.nnkp;      echo "pp done"
$PW -in ges_nscf.in > ges_nscf.out;               echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < ges.pw2wan > ges_pw2wan.out; echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
