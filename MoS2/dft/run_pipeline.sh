#!/bin/bash
# SCF -> DFT bands (separate outdir) -> w90 -pp -> NSCF -> pw2wannier90.
# wannier90.x itself is run by hand after the windows are set in mos2.win.
set -e
cd "$(dirname "$0")"
MPI="mpirun -np 4 env LD_PRELOAD=/home/haney411/wrk/qe/fix_snprintf.so"
PW="$MPI pw.x -nk 4"
t0=$SECONDS
$PW -in mos2_scf.in > mos2_scf.out;                 echo "scf done $((SECONDS-t0))s"
rm -rf tmp_bands && cp -r tmp tmp_bands
sed "s#'./tmp'#'./tmp_bands'#" mos2_bands.in > mos2_bands_run.in
$PW -in mos2_bands_run.in > mos2_bands.out;         echo "bands done $((SECONDS-t0))s"
printf "&BANDS
  prefix='mos2'
  outdir='./tmp_bands'
  filband='mos2_bands.dat'
  lsym=.false.
/
" > mos2_bandpp.in
$MPI bands.x < mos2_bandpp.in > mos2_bandpp.out;    echo "bandpp done"
sed -e 's/WIN_MAX/100.0/' -e 's/FROZ_MAX/0.0/' mos2.win > pp_tmp.win
cp pp_tmp.win mos2_pp.win && rm pp_tmp.win
/home/haney411/wrk/wannier90_source/wannier90/wannier90.x -pp mos2_pp && mv mos2_pp.nnkp mos2.nnkp;      echo "pp done"
$PW -in mos2_nscf.in > mos2_nscf.out;               echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < mos2.pw2wan > mos2_pw2wan.out; echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
