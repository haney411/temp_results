"""VBM/CBM of a Wannier _tb.dat model on a dense k-grid (+ K and Gamma exactly)."""
import sys, numpy as np
sys.path.insert(0, '/home/haney411/wrk/tightbinding')
from tightbinding.wannier import build_system_from_tb
from tightbinding.bloch import get_H_k, get_reciprocal_lattice
tb, cen, nocc, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 90
s = build_system_from_tb(tb, centres_path=cen)
b1, b2, b3 = get_reciprocal_lattice(s.unitcell_vectors)
ks = [i/n*b1 + j/n*b2 for i in range(n) for j in range(n)] + [(b1+b2)/3, 2*(b1+b2)/3]
E = np.array([np.linalg.eigvalsh(get_H_k(s, k)[0]) for k in ks])
iv, ic = E[:, nocc-1].argmax(), E[:, nocc].argmin()
vbm, cbm = E[iv, nocc-1], E[ic, nocc]
frac = lambda k: np.round(np.linalg.solve(np.array([b1, b2, b3]).T, k), 4)
print(f'nbands={E.shape[1]} nocc={nocc}  VBM={vbm:.4f} at {frac(ks[iv])}  CBM={cbm:.4f} at {frac(ks[ic])}  gap={cbm-vbm:.4f}  midgap={(vbm+cbm)/2:.4f}')
