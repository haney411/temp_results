#!/usr/bin/env python3
"""delta_Q for an explicit list of (a,b,c) components on a Wannier _tb.dat model.

usage: mpiexec -np 4 python3 run_dQ.py TB CENTRES EF NK OUT COMP [COMP ...]
  NK: '120' (2D, n x n), or '120,120' / '40,40,40' (3D)
  COMP: 'yyy' = delta_Q^{ab}(c) with a=y, b=y, c (DC field)=y
Writes OUT.npz (total, terms, groups, tau) and appends a line to OUT.txt.
Settings: thermal formulation, wannier_r on, kT/eta_sos from env (default 0.025 / 1e-4).
"""
import sys, os, time, numpy as np
sys.path.insert(0, '/home/haney411/wrk/tightbinding')
from tightbinding import parallel
from tightbinding.wannier import build_system_from_tb
from tightbinding.calc.delta_Q import compute_delta_Q

tb, cen, ef, nk, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
comps = sys.argv[6:]
nk = [int(x) for x in nk.split(',')]
if len(nk) == 1: nk = nk * 2
kT = float(os.environ.get('DQ_KT', 0.025)); eta_sos = float(os.environ.get('DQ_ETA_SOS', 1e-4))

s = build_system_from_tb(tb, centres_path=cen)
by_c = {}
for comp in comps:
    by_c.setdefault(comp[2], []).append(comp[:2])
res, t0 = {}, time.time()
for c, ab in by_c.items():
    cfg = {'system': {'wannier_r': True},
           'calc': {'type': 'delta_Q', 'formulation': 'thermal', 'nk': nk, 'eflist': [ef],
                    'kT': kT, 'eta_sos': eta_sos, 'components': ab, 'field_direction': [c]}}
    r = compute_delta_Q(s, cfg)
    for p in ab:
        k = p + c
        res[k] = dict(total=r['delta_Q'][p[0]][p[1]][c][0],
                      terms={t: v[0] for t, v in r['delta_Q_terms'][p[0]][p[1]][c].items()},
                      groups={g: v[0] for g, v in r['delta_Q_groups'][p[0]][p[1]][c].items()},
                      tau=r['delta_Q_tau'][p[0]][p[1]][c][0])
if parallel.is_root():
    tag = 'x'.join(map(str, nk))
    flat = {'nk': np.array(nk), 'ef': ef, 'kT': kT, 'eta_sos': eta_sos}
    for k, v in res.items():
        flat[f'{k}/total'] = v['total']; flat[f'{k}/tau'] = v['tau']
        for t, x in v['terms'].items(): flat[f'{k}/term/{t}'] = x
        for g, x in v['groups'].items(): flat[f'{k}/group/{g}'] = x
    np.savez(f'{out}_nk{tag}.npz', **flat)
    new = not os.path.exists(f'{out}.txt')
    with open(f'{out}.txt', 'a') as f:
        if new:
            f.write(f'# delta_Q^(ab)(c), thermal, wannier_r on, ef={ef}, kT={kT}, eta_sos={eta_sos}; per cell, BZ average\n')
            f.write(f"# {'nk':>12s}" + ''.join(f'{k:>16s}' for k in res) + f"{'max|Im|':>12s}{'time_s':>9s}\n")
        im = max(abs(v['total'].imag) for v in res.values())
        f.write(f"  {tag:>12s}" + ''.join(f"{v['total'].real:16.9f}" for v in res.values()) + f'{im:12.1e}{time.time()-t0:9.0f}\n')
    print(open(f'{out}.txt').read())
