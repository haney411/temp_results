import sys, runpy, numpy as np
sys.argv = sys.argv[1:]
g = runpy.run_path('/home/haney411/wrk/dQ_final/scripts/check_wannier_bands.py')
EW, ED, froz = g['EW'], g['ED'], g['froz']
for n in range(EW.shape[1]):
    m = ED[:, n] < froz
    if m.any():
        i = np.argmax(np.abs(EW[m, n]-ED[m, n]))
        print(f'band {n+1:2d}: max|dE| {np.abs(EW[m,n]-ED[m,n]).max()*1e3:8.2f} meV at k#{np.where(m)[0][i]}  E_DFT {ED[m,n][i]:.3f}  ({m.sum()} pts)')
E = g['E']
for k in [20,24,27,30,33,36,40]:
    print(k, 'DFT 49-56:', np.round(E[k,48:56],3), ' W 17-22:', np.round(EW[k,16:22],3))
