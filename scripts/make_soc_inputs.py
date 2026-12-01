#!/usr/bin/env python3
"""Build SOC (noncollinear, spinor-Wannier) inputs from an old no-SOC Wannier run.

Usage: make_soc_inputs.py OLD_DIR NEW_DIR SEED --ecut 80 --nbnd 44 --num-bands 32 \
           --num-wann 22 --exclude 1-12 [--np 4]

Geometry, k-grids, projections and k-paths are copied verbatim from OLD_DIR.
Disentanglement windows in the .win are left as placeholders (WIN_MAX / FROZ_MAX):
set them after the NSCF eigenvalues are known.
"""
import argparse, re, pathlib

PD = '/home/haney411/wrk/qe/PseudoDojo_nc-fr-04_pbe_standard'
PRE = '/home/haney411/wrk/qe/fix_snprintf.so'
W90 = '/home/haney411/wrk/wannier90_source/wannier90/wannier90.x'


def fix_pw(text, ecut, nbnd=None):
    text = re.sub(r"pseudo_dir\s*=\s*'[^']*'", f"pseudo_dir    = '{PD}'", text)
    text = re.sub(r"\n\s*ecutrho\s*=.*", "", text)
    text = re.sub(r"\n\s*nbnd\s*=.*", "", text)
    text = re.sub(r"\n\s*(noncolin|lspinorb)\s*=.*", "", text)
    extra = f"  ecutwfc       = {ecut}\n  noncolin      = .true.\n  lspinorb      = .true.\n"
    if nbnd:
        extra += f"  nbnd          = {nbnd}\n"
    text = re.sub(r"\s*ecutwfc\s*=[^\n]*\n", "\n" + extra, text, count=1)
    # ATOMIC_SPECIES: replace pseudo filename with <El>.upf
    def species(m):
        lines = m.group(0).splitlines()
        out = [lines[0]]
        for ln in lines[1:]:
            p = ln.split()
            if len(p) >= 3:
                el = re.match(r'[A-Z][a-z]?', p[0]).group(0)
                out.append(f"  {p[0]:<4s}{p[1]:>9s}   {el}.upf")
            else:
                out.append(ln)
        return "\n".join(out)
    text = re.sub(r"ATOMIC_SPECIES[^\n]*\n(?:[ \t]*\S+[ \t]+\S+[ \t]+\S+[^\n]*\n)+",
                  lambda m: species(m) + "\n", text)
    return text


def fix_win(text, a):
    keys = ['num_bands', 'num_wann', 'spinors', 'exclude_bands', 'dis_win_max',
            'dis_froz_max', 'restart']
    for k in keys:
        text = re.sub(rf"(?im)^\s*{k}\s*[=:][^\n]*\n", "", text)
    head = (f"num_bands         = {a.num_bands}\n"
            f"num_wann          = {a.num_wann}\n"
            f"spinors           = .true.\n"
            f"exclude_bands     = {a.exclude}\n"
            f"dis_win_max       = WIN_MAX\n"
            f"dis_froz_max      = FROZ_MAX\n")
    # drop leading comment lines from the old file (they describe the no-SOC setup)
    body = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith('!')
                     or 'Begin' in l)
    return f"! {a.seed}: PBE + SOC (PseudoDojo FR), spinor Wannier functions\n" + head + body.lstrip('\n') + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('seed')
    ap.add_argument('--ecut', type=float, required=True)
    ap.add_argument('--nbnd', type=int, required=True)
    ap.add_argument('--num-bands', type=int, required=True)
    ap.add_argument('--num-wann', type=int, required=True)
    ap.add_argument('--exclude', required=True)
    ap.add_argument('--np', type=int, default=4)
    a = ap.parse_args()
    old, new, s = pathlib.Path(a.old), pathlib.Path(a.new), a.seed
    new.mkdir(parents=True, exist_ok=True)

    (new / f'{s}_scf.in').write_text(fix_pw((old / f'{s}_scf.in').read_text(), a.ecut))
    (new / f'{s}_nscf.in').write_text(fix_pw((old / f'{s}_nscf.in').read_text(), a.ecut, a.nbnd))
    (new / f'{s}_bands.in').write_text(fix_pw((old / f'{s}_bands.in').read_text(), a.ecut, a.nbnd))
    (new / f'{s}.win').write_text(fix_win((old / f'{s}.win').read_text(), a))
    (new / f'{s}.pw2wan').write_text(
        f"&inputpp\n  outdir    = './tmp'\n  prefix    = '{s}'\n  seedname  = '{s}'\n"
        f"  write_amn = .true.\n  write_mmn = .true.\n  spin_component = 'none'\n/\n")
    run = f"""#!/bin/bash
# SCF -> DFT bands (separate outdir) -> w90 -pp -> NSCF -> pw2wannier90.
# wannier90.x itself is run by hand after the windows are set in {s}.win.
set -e
cd "$(dirname "$0")"
MPI="mpirun -np {a.np} env LD_PRELOAD={PRE}"
PW="$MPI pw.x -nk {a.np}"
t0=$SECONDS
$PW -in {s}_scf.in > {s}_scf.out;                 echo "scf done $((SECONDS-t0))s"
rm -rf tmp_bands && cp -r tmp tmp_bands
sed "s#'./tmp'#'./tmp_bands'#" {s}_bands.in > {s}_bands_run.in
$PW -in {s}_bands_run.in > {s}_bands.out;         echo "bands done $((SECONDS-t0))s"
printf "&BANDS\n  prefix='{s}'\n  outdir='./tmp_bands'\n  filband='{s}_bands.dat'\n  lsym=.false.\n/\n" > {s}_bandpp.in
$MPI bands.x < {s}_bandpp.in > {s}_bandpp.out;    echo "bandpp done"
sed -e 's/WIN_MAX/100.0/' -e 's/FROZ_MAX/0.0/' {s}.win > pp_tmp.win
cp pp_tmp.win {s}_pp.win && rm pp_tmp.win
{W90} -pp {s}_pp && mv {s}_pp.nnkp {s}.nnkp;      echo "pp done"
$PW -in {s}_nscf.in > {s}_nscf.out;               echo "nscf done $((SECONDS-t0))s"
$MPI pw2wannier90.x < {s}.pw2wan > {s}_pw2wan.out; echo "pw2wan done $((SECONDS-t0))s"
echo "All done"
"""
    (new / 'run_pipeline.sh').write_text(run)
    (new / 'run_pipeline.sh').chmod(0o755)
    print('wrote', sorted(p.name for p in new.iterdir()))


if __name__ == '__main__':
    main()
