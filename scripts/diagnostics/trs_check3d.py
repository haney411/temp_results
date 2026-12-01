import sys, numpy as np
sys.path.insert(0, '/home/haney411/wrk/tightbinding')
from tightbinding.wannier import build_system_from_tb
from tightbinding.bloch import get_H_k, get_reciprocal_lattice
s = build_system_from_tb(sys.argv[1], centres_path=sys.argv[2])
b1, b2, b3 = get_reciprocal_lattice(s.unitcell_vectors)
rng = np.random.default_rng(0); d = []; dg = []
for _ in range(40):
    k = rng.random()*b1 + rng.random()*b2 + rng.random()*b3
    Ep = np.linalg.eigvalsh(get_H_k(s, k)[0]); Em = np.linalg.eigvalsh(get_H_k(s, -k)[0])
    d.append(np.abs(Ep-Em).max()); dg.append(np.abs(Ep[0::2]-Ep[1::2]).max())
print(f'max |E(k)-E(-k)| = {max(d)*1e3:.3f} meV ; max Kramers-pair splitting at generic k = {max(dg)*1e3:.3f} meV')
D = []
for _ in range(40):
    k = rng.random()*b1 + rng.random()*b2 + rng.random()*b3
    D.append(np.abs(np.linalg.eigvalsh(get_H_k(s, k)[0]) - np.linalg.eigvalsh(get_H_k(s, -k)[0])))
print('per-band max |E(k)-E(-k)| (meV):', np.round(np.max(D, axis=0)*1e3, 2))
