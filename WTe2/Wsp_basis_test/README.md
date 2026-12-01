# WTe2 W s,p,d + Te p (30 spinor WF) basis test — not viable

- `wte2.win`, `wte2.wout`: the first attempt reused the production NSCF (bands 33–64) with froz 4.60
  and win 10.2. Ω was 265.5 Å², the W s/p WFs spread to 11–29 Å² and sat off-site, and the
  Wannierization didn't converge.
- `diag/`: a 3×3 NSCF with 200 bands. `diag/allbands/wte2.amn.gz` holds the hydrogenic projections
  onto all 200 bands, including the excluded 1–32.

| W s / W p projector weight in | W s | W p |
|---|---|---|
| Bands 1–32 (W 5s at −72 eV, 5p at −44/−34 eV) | 0.851 | 0.885 |
| Bands 33–64 (production NSCF) | 0.106 | 0.040 |
| Bands 65–200 (to ~30 eV) | 0.014 | 0.020 |

The weight is almost complete within 200 bands (0.97 / 0.95) and lies in the semicore. A larger
NSCF would not help.
