#!/usr/bin/env python3
"""Compare the Wannier _tb.dat model (as loaded by the tightbinding code) with DFT bands.

usage: check_wannier_bands.py BANDS_OUT TB CENTRES NEXCL NOCC FROZ_MAX OUT_PNG [EMIN EMAX]
  BANDS_OUT : pw.x 'bands' output (k in cartesian 2pi/alat)
  NEXCL     : number of DFT bands excluded from the Wannierization
  NOCC      : occupied bands inside the Wannier manifold
  FROZ_MAX  : dis_froz_max (eV) — errors are quoted for DFT states below it

Prints: band edges / gap of both, max |E_W - E_DFT| for every Wannier band whose
DFT partner lies below FROZ_MAX, and the RMS. Saves an overlay plot (VBM = 0).
"""
import sys, re, numpy as np
sys.path.insert(0, '/home/haney411/wrk/tightbinding')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from tightbinding.wannier import build_system_from_tb
from tightbinding.bloch import get_H_k

bo, tb, cen = sys.argv[1:4]
nexcl, nocc, froz, png = int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
emin, emax = (float(sys.argv[8]), float(sys.argv[9])) if len(sys.argv) > 9 else (-6, 5)
BOHR = 0.529177210903

text = open(bo).read()
alat = float(re.search(r'lattice parameter \(alat\)\s*=\s*([\d.]+)', text).group(1))
blocks = re.split(r'\n\s*k =', text.split('End of band structure calculation')[1])[1:]
kc, E = [], []
for b in blocks:
    head, rest = b.split('\n', 1)
    nums = re.findall(r'-?\d+\.\d+', head.replace('-', ' -'))[:3]
    kc.append([float(x) for x in nums])
    vals = []
    for line in rest.split('\n'):
        line = line.strip()
        if not line:
            if vals: break
            continue
        if 'occupation' in line or 'k =' in line or 'highest' in line or 'Writing' in line: break
        try: vals += [float(x) for x in line.replace('-', ' -').split()]
        except ValueError:
            if vals: break
    E.append(vals)
kc = np.array(kc) * 2 * np.pi / (alat * BOHR)          # 1/Angstrom
E = np.array(E)

s = build_system_from_tb(tb, centres_path=cen)
EW = np.array([np.linalg.eigvalsh(get_H_k(s, k)[0]) for k in kc])
nw = EW.shape[1]
ED = E[:, nexcl:nexcl + nw]

vbm_d, cbm_d = ED[:, nocc - 1].max(), ED[:, nocc].min()
vbm_w, cbm_w = EW[:, nocc - 1].max(), EW[:, nocc].min()
mask = ED < froz
err = np.abs(EW - ED)[mask]
print(f'{len(kc)} k-points, {nw} Wannier bands, DFT bands {nexcl+1}-{nexcl+nw}')
print(f'DFT     : VBM {vbm_d:.4f}  CBM {cbm_d:.4f}  gap {cbm_d-vbm_d:.4f}')
print(f'Wannier : VBM {vbm_w:.4f}  CBM {cbm_w:.4f}  gap {cbm_w-vbm_w:.4f}')
print(f'below frozen max {froz}: max|dE| = {err.max()*1e3:.2f} meV, rms = {np.sqrt((err**2).mean())*1e3:.2f} meV '
      f'({mask.sum()} states)')
for n in range(max(0, nocc - 4), min(nw, nocc + 4)):
    m = ED[:, n] < froz
    if m.any():
        print(f'  band {n+1:2d}: max|dE| {np.abs(EW[m, n]-ED[m, n]).max()*1e3:7.2f} meV')

x = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(kc, axis=0), axis=1))])
fig, ax = plt.subplots(figsize=(6, 6.5))
ax.plot(x, E - vbm_d, color='0.6', lw=1.6)
ax.plot(x, EW - vbm_d, 'r--', lw=1.0)
ax.axhline(froz - vbm_d, color='b', lw=0.6, ls=':')
ax.plot([], [], color='0.6', label='DFT'); ax.plot([], [], 'r--', label='Wannier (_tb.dat)')
ax.plot([], [], 'b:', label='frozen max')
ax.set_xlim(x[0], x[-1]); ax.set_ylim(emin, emax); ax.set_ylabel('E - VBM (eV)')
ax.set_xticks([]); ax.legend(loc='upper right', fontsize=9)
ax.set_title(png.rsplit('/', 1)[-1].replace('.png', ''))
plt.tight_layout(); plt.savefig(png, dpi=140)
print('saved', png)
