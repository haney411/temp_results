"""VBM/CBM of a 3D Wannier _tb.dat model on an n^3 grid (+ Gamma exactly).
usage: band_edges3d.py TB CEN NOCC [n=20]"""
import sys, numpy as np
sys.path.insert(0, '/home/haney411/wrk/tightbinding')
from tightbinding.wannier import build_system_from_tb
from tightbinding.bloch import get_H_k, get_reciprocal_lattice
tb, cen, nocc = sys.argv[1], sys.argv[2], int(sys.argv[3])
n = int(sys.argv[4]) if len(sys.argv) > 4 else 20
s = build_system_from_tb(tb, centres_path=cen)
B = np.array(get_reciprocal_lattice(s.unitcell_vectors))
fr = [np.array([i, j, l]) / n for i in range(n) for j in range(n) for l in range(n)]
E = np.array([np.linalg.eigvalsh(get_H_k(s, f @ B)[0]) for f in fr])
iv, ic = E[:, nocc-1].argmax(), E[:, nocc].argmin()
vbm, cbm = E[iv, nocc-1], E[ic, nocc]
print(f'nbands={E.shape[1]} nocc={nocc} n={n}^3  VBM={vbm:.4f} at {np.round(fr[iv],4)}  '
      f'CBM={cbm:.4f} at {np.round(fr[ic],4)}  gap={cbm-vbm:.4f}  midgap={(vbm+cbm)/2:.4f}')
