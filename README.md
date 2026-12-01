# δQ with spin-orbit coupling: MoS2, WTe2, GeS, GaAs

This repo collects results for the DC field-induced change in the quantum geometric tensor,
δQ^{ab}(c). Here a and b are the QGT indices and c is the DC field direction. The values come
from Wannier tight-binding models built from fully relativistic PBE+SOC DFT
(QE 6.7 → Wannier90, spinor Wannier functions). Only the symmetry-allowed
components are computed.

**Conventions.**
- **Normalization:** δQ is a BZ average per unit cell, summed over both spins. The spinor models
  include both spins, and the engine adds no spin factor.
- **δQ engine:** `calc.type: delta_Q` in the tightbinding code, `formulation: thermal`,
  Wannier-gauge position correction on (`system.wannier_r: true` + centres file),
  kT = 0.025 eV, eta_sos = 1e-4, Fermi level at midgap.
- **No scissor shift:** PBE gaps are used as-is.
- **Geometries:** reused exactly from the earlier no-SOC runs. WTe2 is the 2H phase.
- **Pseudopotentials:** PseudoDojo nc-fr-04 PBE standard.

## Final results

| Material | Point group | δQ components (per cell, k-converged) | Main uncertainty |
|---|---|---|---|
| MoS2 (2H) | D3h | yyy −0.67407, xxy +0.66954, yxx = xyx +0.65723 | isolated Wannier manifold, so no window ambiguity; C3 chain spread 2.5% |
| WTe2 (2H) | D3h | yyy −0.76475, xxy +0.74209, yxx = xyx +0.70907 | frozen-window choice ±10–15%; C3 spread 7% |
| GeS | C2v (x = armchair/polar) | xxx −0.6472, yyx +1.2975, xyy = yxy +1.1730 | frozen-window choice ≲4% |
| GaAs | Td (3D) | xyz = yxz −1.2324, xzy = zxy −1.2364, yzx = zyx −1.2217 (mean −1.230) | window ≲4%; Td spread 1.2%; spurious Im ≈1.3e-3 |

- **Ideal relations.** For D3h, yyy = −xxy = −yxx. For Td, all six components are equal.
  The deviations above come from the Wannier models, which are not symmetry-adapted (by
  choice). For the 2D materials only in-plane components are computed, because the z position
  operator from a 2D Wannier file is unreliable.
- **No-SOC comparison (MoS2 only).** Using the old spinless files, δQ_yyy = −0.335574 per spin,
  which matches the earlier reference value. The SOC per-cell values are +0.45–0.52% above
  twice the per-spin no-SOC values. That difference includes the pseudopotential change: the
  gap went from 1.761 to 1.679 eV.

### Convergence in k

| Material | nk ladder | Leading component |
|---|---|---|
| MoS2 | 60², 120², 240² | yyy −0.674069638 → −0.674070199 → −0.674070339 |
| WTe2 | 60², 120², 240² | yyy −0.764714 → −0.764743 → −0.764750 |
| GeS | 60×72, 120×144, 240×288 | xxx −0.647736 → −0.647467 → −0.647333 |
| GaAs | 20³ … 60³ | xyz −1.4344, −1.2726, −1.2427, −1.2356, −1.2336 (extrapolated −1.2324) |

Full tables, including every component and the imaginary parts, are in `<Mat>/dQ/dQ_*_SOC.txt`.
Each nk point has an `.npz` file with keys `comp/total`, `comp/tau`, `comp/term/<t>` and
`comp/group/<connection|gap_gradient|three_band>`.

## DFT / Wannier summary

| | MoS2 | WTe2 | GeS | GaAs |
|---|---|---|---|---|
| PBE+SOC gap (eV) | 1.6785 direct (K) | 0.6135 direct (K) | 1.664 indirect | 0.4085 direct (Γ) |
| Spinor WFs | 22 (Mo d, S p) | 22 (W d, Te p) | 32 (Ge s,p; S s,p) | 16 (Ga s,p; As s,p) |
| Excluded bands | 1–12 | 1–32 | 1–20 | 1–20 |
| `dis_froz_max` / `dis_win_max` (eV) | 4.30 / 4.30 | 4.60 / 8.0 | 3.30 / 8.0 | 15.7 / 22.2 |
| Ω total (Å²) | 37.6 | 74.0 | 70.9 | 60.8 |
| Wannier vs DFT bands | ≤1.6 meV, all bands | ≤3.2 meV for VBs + 4 CBs; 257 meV for 2 remote CBs | ≤6.2 meV all, VBs ≤0.4 | gap exact; ≤16 meV near the gap |
| Midgap ef (eV) | 0.0207 | 1.8441 | −0.9141 | 9.1169 |

The band-overlay plots are in `<Mat>/wannier/*_bands_check.png`.

## Caveats and findings

- **WTe2: δQ depends on the frozen window.** The upper conduction bands of the W-d + Te-p manifold
  cross bands from outside that orbital set about 2.3–3.7 eV above the CBM.
  - With only `dis_froz_max` varied, yyy ranges from −0.92 (froz 4.0) to −0.60 (froz 5.1),
    and nothing plateaus.
  - The valence bands and the lowest conduction pair are fit to ≲3 meV in every case.
  - froz 4.6–4.7 is the best compromise. Details are in `window_scans/wte2_froz*`.
  - **A larger basis (adding W s and p, 30 WFs) was tested and is not viable.** A diagnostic
    NSCF (3×3 grid, 200 bands to ~30 eV) shows that the W s/p projector weight lies almost entirely
    in the W 5s/5p semicore (85% / 89%). Bands 33–64 hold 10.6% / 4.0%, and bands 65–200 add only
    1.4% / 2.0%, so there is no W 6s/6p manifold for more bands to capture. The 22-WF result stands.
    See `WTe2/Wsp_basis_test/`.
- **GeS: the first window choice (froz 3.55) was bad and has been superseded.** It sat 40 meV
  below the first band from outside the s+p set.
  - Effects: the Wannierization didn't converge, time-reversal symmetry was broken by up to
    15.7 meV, the position blocks were non-Hermitian, and a spurious Im δQ appeared.
  - xxx was off by about 60%.
  - The production value uses froz 3.30, and models between froz 2.5 and 3.3 agree to ≲4%.
    See `GeS/superseded_froz355/` and `window_scans/ges_froz*`.
- **Quality checks adopted for disentangled models:**
  - E(k) = E(−k) holds.
  - The loader's position-block asymmetry is ≲0.02 Å.
  - The per-band fit on the DFT path is good.
  - Im δQ → 0 with nk.
- **GaAs.**
  - The loader warns that the position diagonal disagrees with the centres. Here this is
    harmless: the R≠0 diagonal elements decay normally, unlike the scrambled z component of the
    2D files.
  - An Im ≈ 1.3e-3 (0.1% of Re) stays flat in nk for every window tried. Read it as an error bar.
  - k convergence is slow because of the small gap at Γ, so the ladder went up to 60³.
- **`_wsvec.dat`.** The tightbinding loader ignores Wannier90's `_wsvec.dat` (use_ws_distance).
  For the GeS model tested, the ws-shifted interpolation was *worse* against DFT than the
  loader's. See `scripts/diagnostics/ws_*.py`.

## Layout

```
<Mat>/dQ/        dQ_<mat>_SOC.txt (summary per nk), dQ_*_nk*.npz, run logs
<Mat>/wannier/   <mat>_tb.dat.gz (gunzip before use), <mat>_centres.xyz, .win, .wout, .eig, band-check plot
<Mat>/dft/       QE scf/nscf/bands inputs + outputs, pw2wannier90 output, pipeline script/log
GeS/superseded_froz355/   the bad first GeS model and its δQ (kept for the record)
MoS2_noSOC_check/         pipeline sanity check on the old spinless MoS2 files
window_scans/             frozen-window sensitivity runs (WTe2 nk 60, GeS 60×72, GaAs 20³)
scripts/                  drivers: run_dQ.py, band_edges(3d).py, check_wannier_bands.py, make_soc_inputs.py
scripts/diagnostics/      TRS check, per-band fit, ws_distance tests
scripts/tightbinding_delta_Q_3d_nk.patch   local (uncommitted) change adding 3D nk grids to delta_Q
project_log.md            full working log (decisions, timings, every table)
```

Scripts contain absolute paths from the original machine
(`/home/haney411/wrk/tightbinding`, the QE and Wannier90 binaries) and need editing before use
elsewhere. To reproduce one δQ point:

```
gunzip -k MoS2/wannier/mos2_tb.dat.gz
mpiexec -np 4 python3 scripts/run_dQ.py MoS2/wannier/mos2_tb.dat MoS2/wannier/mos2_centres.xyz 0.0207 120 out yyy xxy yxx xyx
```
