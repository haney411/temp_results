"""Rebuild ws_distance shifts from in-plane WF centres only; compare interpolation with DFT."""
import sys, re, numpy as np
d, seed, nexcl, N1, N2 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
src = open('/tmp/claude-1000/-home-haney411-wrk-dQ-final/2801d474-6363-438f-aaba-dcebc409fde6/scratchpad/ws_test.py').read()
pre, post = src.split('# DFT bands path')
sys.argv = ['x', d, seed, str(nexcl)]
exec(pre)
BOHR = 0.529177210903
txt = open(f'{d}/{seed}.win').read()
m = re.search(r'(?is)begin\s+unit_cell_cart\s*\n\s*bohr\s*\n(.*?)end', txt)
A = np.array([[float(x) for x in l.split()] for l in m.group(1).strip().splitlines()]) * BOHR
cen = np.array([[float(x) for x in l.split()[1:4]] for l in open(f'{d}/{seed}_centres.xyz') if l.startswith('X ')])
cen[:, 2] = 0.0
tol = 1e-3
for key in list(ws):
    R = np.array(key[:3]); m_, n_ = key[3], key[4]
    best, Ts = None, []
    for i in range(-2, 3):
        for j in range(-2, 3):
            T = np.array([i*N1, j*N2, 0])
            dist = np.linalg.norm((R + T) @ A + cen[n_] - cen[m_])
            if best is None or dist < best - tol: best, Ts = dist, [T]
            elif abs(dist - best) <= tol: Ts.append(T)
    ws[key] = Ts
exec("#" + post.replace("for use in (False, True):", "for use in (True,):"))
