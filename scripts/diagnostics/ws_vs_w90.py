import sys, numpy as np
sys.argv = ['x', '/home/haney411/wrk/qe/GeS_soc_wannier', 'ges', '20', '1000000']
src = open(sys.argv[0] if False else '/tmp/claude-1000/-home-haney411-wrk-dQ-final/2801d474-6363-438f-aaba-dcebc409fde6/scratchpad/ws_test.py').read()
src = src.split('# DFT bands path')[0]
exec(src)
P = '/tmp/claude-1000/-home-haney411-wrk-dQ-final/2801d474-6363-438f-aaba-dcebc409fde6/scratchpad/ges_plot'
kf = np.loadtxt(f'{P}/ges_band.kpt', skiprows=1)[:, :3]
d = np.loadtxt(f'{P}/ges_band.dat'); EW90 = d[:, 1].reshape(-1, len(kf)).T
sel = slice(None, None, 6)
for use in (False, True):
    E = np.array([np.linalg.eigvalsh(Hk(k, use)) for k in kf[sel]])
    print(f'use_ws={use}: max|E - E_W90| per band (meV)', np.round(np.abs(E-EW90[sel]).max(0)*1e3, 2))
