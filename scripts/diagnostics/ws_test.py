"""H(k) from seed_hr.dat with and without the wsvec (use_ws_distance) shifts; compare to DFT bands + TRS."""
import sys, re, numpy as np
d, seed, nexcl = sys.argv[1], sys.argv[2], int(sys.argv[3])
L = open(f'{d}/{seed}_hr.dat').read().split('\n')
nw, nR = int(L[1]), int(L[2]); i = 3; deg = []
while len(deg) < nR: deg += [int(x) for x in L[i].split()]; i += 1
H = {}
for ln in L[i:]:
    p = ln.split()
    if len(p) < 7: continue
    R = tuple(int(x) for x in p[:3]); m, n = int(p[3])-1, int(p[4])-1
    H.setdefault(R, np.zeros((nw, nw), complex))[m, n] = float(p[5]) + 1j*float(p[6])
Rs = list(H); degd = dict(zip(Rs, deg))
W = open(f'{d}/{seed}_wsvec.dat').read().split('\n')[1:]; ws = {}; j = 0
while j < len(W):
    p = W[j].split()
    if len(p) != 5: j += 1; continue
    key = tuple(int(x) for x in p[:3]) + (int(p[3])-1, int(p[4])-1); nd = int(W[j+1])
    ws[key] = [np.array([int(x) for x in W[j+2+t].split()]) for t in range(nd)]; j += 2 + nd
def Hk(kf, use_ws):  # kf fractional
    out = np.zeros((nw, nw), complex)
    for R in Rs:
        if not use_ws:
            out += H[R] * np.exp(2j*np.pi*np.dot(kf, R)) / degd[R]; continue
        for m in range(nw):
            for n in range(nw):
                Ts = ws[R + (m, n)]
                out[m, n] += H[R][m, n] / degd[R] * sum(np.exp(2j*np.pi*np.dot(kf, np.array(R)+T)) for T in Ts) / len(Ts)
    return out
# DFT bands path: read cartesian k (2pi/alat) and convert to fractional via the cell
text = open(f'{d}/{seed}_bands.out').read()
alat = float(re.search(r'lattice parameter \(alat\)\s*=\s*([\d.]+)', text).group(1))
A = np.array([[float(x) for x in re.search(rf'a\({i}\) = \(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)', text).groups()] for i in (1,2,3)])
blocks = re.split(r'\n\s*k =', text.split('End of band structure calculation')[1])[1:]
kc, E = [], []
for b in blocks:
    head, rest = b.split('\n', 1)
    kc.append([float(x) for x in re.findall(r'-?\d+\.\d+', head.replace('-', ' -'))[:3]])
    vals = []
    for line in rest.split('\n'):
        line = line.strip()
        if not line:
            if vals: break
            continue
        try: vals += [float(x) for x in line.replace('-', ' -').split()]
        except ValueError: break
    E.append(vals)
kf = np.array(kc) @ A.T          # k_cart(2pi/alat) . a_i(alat) = fractional
E = np.array(E)[:, nexcl:nexcl+nw]
step = int(sys.argv[4]) if len(sys.argv) > 4 else 4
for use in (False, True):
    EW = np.array([np.linalg.eigvalsh(Hk(k, use)) for k in kf[::step]]); ED = E[::step]
    trs = max(np.abs(np.linalg.eigvalsh(Hk(k, use)) - np.linalg.eigvalsh(Hk(-k, use))).max() for k in kf[::step*3])
    err = np.abs(EW-ED).max(axis=0)
    print(f'use_ws={use}: per-band max|dE| (meV) {np.round(err*1e3,1)}\n   TRS max|E(k)-E(-k)| {trs*1e3:.2f} meV')
