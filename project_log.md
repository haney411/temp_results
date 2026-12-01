# dQ with Spin-Orbit Coupling — MoS2, WTe2, GaAs, GeS

Goal: redo the DFT → Wannier step for four materials **with SOC**, then compute the
DC field-induced change in the quantum geometric tensor δQ^{ab}(c) (`calc.type: delta_Q`
in the tightbinding code) for the **symmetry-allowed components only**.

## Where things live

| What | Where |
|---|---|
| DFT / Wannier conventions (LD_PRELOAD fix, pipeline, `.win` rules) | `../qe/CLAUDE.md` (imported below) |
| SOC DFT + Wannier runs (this project) | `../qe/<Mat>_soc_wannier/` |
| Old no-SOC runs (geometry source, do not modify) | `../qe/<Mat>_wannier/` |
| SOC spinor template that already worked | `../qe/WS2_wannier/` (`spinors = .true.`, 22 WF) |
| tightbinding code | `../tightbinding/` — read `../tightbinding/CLAUDE.md` sections "Delta Q Engine", "Wannier-Gauge Position Correction", and `docs/` (Wannier parts) as needed. **Not imported: 60 KB.** |
| dQ inputs/results | `dQ_final/<Mat>/` (symlinks to `_tb.dat`, `_centres.xyz`; `dQ_final/<Mat>/dft` → `../qe/<Mat>_soc_wannier`) |

@../qe/CLAUDE.md

## Decisions (user, 2026-11-23)

- **WTe2 = 2H phase** (same as the old run), not 1T'/Td.
- **Pseudopotentials:** PseudoDojo nc-fr-04 PBE standard (fully relativistic, norm-conserving),
  all elements from this one family: `../qe/PseudoDojo_nc-fr-04_pbe_standard/<El>.upf`.
  NC → no `ecutrho` needed. Valence counts differ from the old SSSP set — recount
  `exclude_bands` per material: Mo 14, W 14, S 6, Te 16 (4d), Ga 13 (3d), As 15 (3d), Ge 14 (3d).
- **Geometry:** reuse the no-SOC structures exactly (lattice + positions, incl. relaxed GeS),
  so SOC is the only change.
- **Wannierization:** do NOT prioritize symmetry (no symmetry-adapted WFs). Standard
  projections × spinors, `guiding_centres` for 2D.
- **Components:** compute **only** the should-be-nonzero components (table below).
- **Normalization:** report per unit cell (sum over both spins — the engine has no
  spin-degeneracy factor; spinor input is the full count). Not comparable 1:1 with old
  spinless numbers (those are per spin).
- **No re-run of the no-SOC dQ baseline.**
- **No scissor shift** (PBE gaps as-is) for now.

## QE settings for SOC

```
&SYSTEM
  noncolin = .true.
  lspinorb = .true.
  ecutwfc  = 80–90 Ry   (PseudoDojo FR "normal/high" hints ≈ 40–45 Ha)
```
pw2wannier90: add `spin_component = 'none'`. `.win`: `spinors = .true.`, `num_wann` doubled.
NSCF `nbnd` = `num_bands` + number excluded. Launch: `mpirun -np 4 env LD_PRELOAD=... pw.x -nk 4`
(4 physical cores; see `../qe/GeS_wannier/run_pipeline.sh`). wannier90.x has no LD_PRELOAD.

## Symmetry-allowed components (δQ^{ab}(c), a,b = QGT indices, c = DC field)

2D materials: **in-plane only** (z position operator from 2D Wannier files is unreliable).

| Material | Point group | Allowed (computed) | Expected relations |
|---|---|---|---|
| MoS2 (2H) | D3h, M_x mirror in this cell | yyy, yxx, xxy, xyx | yyy = −yxx = −xxy = −xyx (approx., Wannier breaks C3 slightly) |
| WTe2 (2H) | D3h | yyy, yxx, xxy, xyx | same |
| GeS | C2v (Pmn21), M_y; x = armchair/polar, y = zigzag (cell comment) | xxx, xyy, yxy, yyx | independent |
| GaAs | Td (3D) | xyz, xzy, yxz, yzx, zxy, zyx | all six equal |

## dQ engine defaults (proposed, revise if convergence says otherwise)

`formulation: thermal`, `system.wannier_r: true` + centres file, `ef` = midgap,
`kT` ≪ gap, small `eta_sos` (~1e-4), nk ladder until converged. Spin-split bands touch
along mirror lines (e.g. Γ–M in TMDs) → term splits converge slowly; totals are fine.

## Status

| Material | SCF | NSCF | W90 | Bands check | dQ |
|---|---|---|---|---|---|
| MoS2 | ✓ 14 min | ✓ 2h08 (david) + pw2wan 9 min | ✓ 1.5 min, Ω 37.6 Å² | ✓ 1.6 meV max | ✓ (below) |
| WTe2 | ✓ 30 min | ✓ 8h10 + pw2wan 27 min (bands 1h30) | ✓ 4 min, Ω 74.0 Å² | ✓ ≤3.2 meV bands 1–18; 257 meV bands 19–20 near M–K | ✓ (below; window-sensitive!) |
| GeS | ✓ 2h35 | ✓ 16h10 + pw2wan 40 min (bands 15h32!) | ✓ froz 3.30, 3000 iter (57 min), Ω 70.88 | ✓ all 32 bands ≤6.2 meV (VBs ≤0.4), TRS exact | ✓ (below) |
| GaAs | ✓ 6.5 min | ✓ 6h03 (1000 k) + pw2wan 14 min (bands 1h01) | ✓ 6 min, Ω 60.81 | ✓ gap exact, ≤16 meV near gap, ≤85 meV to froz, TRS exact | ✓ 20³–60³ (below) |

Queue: one chained background job runs WTe2 → GeS → GaAs (`run_pipeline.sh` in each dir,
log `pipeline.log`). The pipeline stops before `wannier90.x`; windows are set by hand.

## Final results (per cell, both spins; thermal, wannier_r on, kT 0.025, eta_sos 1e-4, ef midgap)

| Material | Components (k-converged value) | Model systematic |
|---|---|---|
| MoS2 | yyy −0.67407, xxy +0.66954, yxx = xyx +0.65723 | isolated manifold; C3 spread 2.5% |
| WTe2 | yyy −0.76475, xxy +0.74209, yxx = xyx +0.70907 | froz window ±10–15%; C3 spread 7% |
| GeS | xxx −0.6472, yyx +1.2975, xyy = yxy +1.1730 | froz window ≲4% |
| GaAs | xyz=yxz −1.2324, xzy=zxy −1.2364, yzx=zyx −1.2217 (mean −1.2302) | froz window ≲4%; Td spread 1.2%; Im 1.3e-3 |

### Lessons
- **NSCF with `cg` failed** on MoS2 SOC ("too many bands are not converged"). Use Davidson
  (QE default) for all NSCF runs. Bands step (81 k × 44 bands, 4 cores) took 73 min.
- Don't wait on a queue with `pgrep -f <pattern>`: the waiting shell's own command line
  matches. Chain jobs in one shell instead.

### MoS2 SOC (2026-11-24)
DFT: gap 1.6785 eV direct at K; K splittings VB 146.5 meV, CB 2.8 meV (standard PBE).
Manifold bands 13–34 isolated on the 12×12 grid (34 max 4.138, 35 min 4.521) →
`dis_froz_max = dis_win_max = 4.30` (no real disentanglement). Wannier vs DFT on the bands
path, from the `_tb.dat` via the tightbinding loader: max 1.59 meV, rms 0.26 meV, all 22
bands. Centres: Kramers pairs coincide; Mo-d centres off-site along y (1.708–1.937 vs Mo
1.827 Å), same pattern as the no-SOC file. Midgap ef = 0.0207 (14 occ).
Check plot: `MoS2/dft/MoS2_soc_bands_check.png`.

**δQ (per cell, both spins; thermal, wannier_r on, kT 0.025, eta_sos 1e-4), `MoS2/dQ_mos2_SOC.txt`:**

| nk | yyy | xxy | yxx | xyx |
|---|---|---|---|---|
| 60 | −0.674069638 | 0.669463690 | 0.657264374 | 0.657264374 |
| 120 | −0.674070199 | 0.669528012 | 0.657233699 | 0.657233699 |
| 240 | −0.674070339 | 0.669544092 | 0.657226030 | 0.657226030 |

Converged: yyy to 1e-7 rel; xxy/yxx converge as 1/nk² (steps shrink 4×), nk-240 within
~2e-5 of the limit. vs 2× the no-SOC (per-spin) values: +0.45% (yyy), +0.50% (xxy),
+0.52% (yxx) — combined effect of SOC *and* the pseudopotential change (gap 1.679 vs 1.761).
C3 chain spread 2.6% (same as no-SOC; Wannier centres break C3). Three-band piece
dominates (yyy: connection +0.087, three-band −0.761). Loader warns the z position blocks
are scrambled (expected for 2D; in-plane only).

### WTe2 SOC (2H, 2026-11-24)
DFT: gap 0.6135 eV direct at K (14 occ in manifold; bands 33–54 = manifold, 1–32 excluded).
Bands 53/54 overlap 55+ (54 max 5.87, 55 min 5.20) → real disentanglement:
`dis_win_max = 8.0`, `dis_froz_max = 4.60` (bands 33–52; band 53 min 4.667 on the 18×18 grid;
CBM 2.151). Old no-SOC run froze only the valence bands (froz 1.2 < CBM 1.287).
Ω 74.0 Å² (vs 2×29.05 no-SOC). Wannier vs DFT: bands 1–18 (all VBs + 4 CBs, up to ~2 eV
above CBM) ≤3.2 meV; bands 19–20 (DFT 51–52, ~2.4 eV above CBM) off by up to 257 meV
between M and K where an excluded band (53) anticrosses near the frozen edge. Exact on grid
points. Midgap ef = 1.8441. Check plot: `WTe2/dft/WTe2_soc_bands_check.png`.

**δQ (per cell; thermal, wannier_r on, kT 0.025, eta_sos 1e-4, ef 1.8441), `WTe2/dQ_wte2_SOC.txt`:**

| nk | yyy | xxy | yxx | xyx |
|---|---|---|---|---|
| 60 | −0.764714120 | 0.742540045 | 0.708822003 | 0.708822003 |
| 120 | −0.764743155 | 0.742177676 | 0.709018100 | 0.709018100 |
| 240 | −0.764750392 | 0.742087080 | 0.709067093 | 0.709067093 |

k-converged (1/nk², nk-240 within ~3e-5). Times 3/12/47 min (sharing CPU with GeS DFT).
C3 chain spread 7.3% of |yyy| (MoS2: 2.5%). Groups at nk 240, yyy: connection +1.251, three_band −2.016
(large cancellation, vs MoS2 +0.087/−0.761).
**Window sensitivity (nk 60, win_max 8.0, only dis_froz_max varied; scratchpad `wte2_froz*/`):**

| froz | Ω (Å²) | DFT fit bands ≤4.6 eV: rms / max (meV) | yyy | xxy | yxx | C3 spread |
|---|---|---|---|---|---|---|
| 4.00 | 62.5 | 49 / 564 | −0.923 | 0.897 | 0.874 | 5% |
| 4.30 | 62.8 | 49 / 566 | −0.920 | 0.894 | 0.868 | 6% |
| 4.50 | 69.9 | 24 / 442 | −0.860 | 0.828 | 0.799 | 7% |
| **4.60** (production) | 74.0 | 11 / 257 | −0.765 | 0.743 | 0.709 | 7% |
| 4.70 | 84.4 | 2.8 / 39 | −0.742 | 0.707 | 0.669 | 10% |
| 4.90 | 102.3 | 5.1 / 63 (≤4.9) | −0.673 | 0.559 | 0.519 | 23% |
| 5.10 | 106.3 | 4.4 / 90 (≤5.1) | −0.597 | 0.460 | 0.416 | 30% |

Bands 1–16 (all VBs + lowest CB pair) are fit to ≲3 meV in every case; the spread comes from
how the remote CBs (DFT 51–54, 2.3–3.7 eV above CBM) enter the 22-WF d+p model. No plateau:
freezing 53–54 into the model delocalizes the WFs (Ω↑) and breaks C3 badly. 4.6–4.7 is the
best compromise → WTe2 δQ carries a ~±10–15% Wannier-model uncertainty. MoS2 has an isolated
manifold, so no such ambiguity there. Asked the user (2026-11-24) whether to test a larger basis.

### GeS SOC (2026-11-25/26)
DFT: gap 1.664 eV indirect (Wannier dense grid: VBM (0.617,0.992), CBM (0,0.608) frac),
20 occ in the manifold (bands 21–52; 1–20 = Ge 3d excluded). Manifold overlaps band 53+
(52 max 4.43, 53 min 3.590) → real disentanglement, `dis_win_max = 8.0`.
Cell 4.40 (x) × 3.68 (y) Å → dQ nk ladder 60×72, 120×144, 240×288 (ratio 1.2).

**Production: `dis_froz_max = 3.30`**, num_iter 3000 (converged, grad 1e-3): Ω 70.88 (vs
2×44.58 no-SOC), all 32 bands vs DFT ≤6.2 meV (VBs ≤0.4 meV, CBM pair ≤0.5 meV),
gap 1.6640 vs 1.6643, E(k)=E(−k) exact, position-block asymmetry 0.020 Å. Midgap ef −0.9141.

**δQ (per cell; thermal, wannier_r on, kT 0.025, eta_sos 1e-4, ef −0.9141), `GeS/dQ_ges_SOC.txt`:**

| nk | xxx | yyx | xyy | yxy |
|---|---|---|---|---|
| 60×72 | −0.647735844 | 1.296828474 | 1.173900133 | 1.173900133 |
| 120×144 | −0.647467153 | 1.297141885 | 1.173445332 | 1.173445332 |
| 240×288 | −0.647332500 | 1.297304764 | 1.173225377 | 1.173225377 |

Steps halve per nk doubling (~1/nk): extrapolated xxx ≈ −0.6472, yyx ≈ 1.2975, xyy ≈ 1.1730
(240×288 within ~0.02%). max Im 2.7e-7. Times 4/14/56 min. Groups (240×288): xxx connection
−1.475, three_band +0.827; yyx conn +0.078, gap_grad −0.324, 3band +1.544; xyy conn −0.459,
gap_grad +0.162, 3band +1.471. Window systematic (scan above) ≲4%.

**Superseded: `dis_froz_max = 3.55`** (files in `GeS/dft/froz355_superseded/` and
`GeS/froz355_superseded/`). It sat 40 meV below the first foreign band (53 min 3.590) and
the disentanglement went bad: Ω 94.5 (500 iter not converged; 3000 iter grad still 0.34),
errors up to 77 meV inside the frozen window, TRS broken by up to 15.7 meV, position
asymmetry 0.119 Å, and a spurious Im δQ_xyy = 3.8e-3 (vanishes with wannier_r off → from
the position blocks). Its δQ (240×288): xxx −0.4070, yyx 1.2867, xyy 1.1767 — **xxx was off
by ~60%**. Side finding: the loader ignores `_wsvec.dat` (use_ws_distance); for that bad model
W90's ws-shifted interpolation was *worse* vs DFT than the loader's (scratchpad `ws_*.py`).

**Window scan (nk 60×72, scratchpad `ges_froz*/`):**

| froz | Ω (Å²) | fit (≤froz) rms / max meV | TRS | xxx | yyx | xyy | max Im |
|---|---|---|---|---|---|---|---|
| 2.50 | 57.9 | 1.2 / 38 | exact | −0.657 | 1.349 | 1.227 | 3e-6 |
| 3.00 | 67.2 | 1.2 / 29 (bands 29–32 off 110–120 above 3.0) | exact | −0.672 | 1.335 | 1.211 | 1e-6 |
| **3.30** | 70.9 | 0.6 / 6.2 (all bands) | exact | −0.648 | 1.297 | 1.174 | 4e-7 |
| 3.55 ✗ | 94.5 | 13 / 366 | 15.7 meV | −0.406 | 1.286 | 1.177 | 3.8e-3 |

Across the good models (2.5–3.3) the components move by ≤4% (xxx), ≤4% (yyx), ≤4.5% (xyy).

### Lessons on windows (from GeS)
Keep `dis_froz_max` well clear (≳0.3 eV) of the first foreign band minimum. Quality gates for
any disentangled model before running δQ: E(k)=E(−k) (`scratchpad/trs_check.py`), loader's
position "max asymmetry" ≲0.02 Å, per-band fit on the DFT path, Im δQ → 0 with nk.
WTe2 (froz 4.60, 67 meV below band 53) passes these gates (TRS exact, 0.022 Å).

### GaAs SOC (2026-11-26)
DFT: gap 0.4085 eV direct at Γ (PBE+SOC at the old lattice). Manifold bands 21–36
(1–20 = Ga+As 3d excluded); 8 occ (As 4s pair + sp³ valence). First foreign band 37 min 16.081.
`dis_win_max = 22.2` (VBM+13.3, as the old run), `dis_froz_max = 15.7` (0.38 eV below band 37;
the old run froze to 0.1 eV below — avoided per the GeS lesson). W90 converged (DIS 137,
wannierise 140 iter), Ω 60.81 (vs 2×32.34), all centres exactly on the atoms.
Gates: TRS exact; position asymmetry 0.043 Å; fit vs DFT: gap exact, bands 1–10 ≤16 meV,
11–16 ≤85 meV (near froz). Midgap ef = 9.1169 (24³ grid).
**Loader warning (x,y,z diag ≠ centres) is benign here:** Ga WFs are wrapped by whole lattice
vectors; As WFs carry a fixed offset (−0.679, 0.038, −0.679) in lattice coords, identical in the
old no-SOC file. The band-diagonal R≠0 elements decay normally (0.12 → 0.002 Å over 0–25 Å,
like MoS2's good x/y), unlike MoS2's scrambled z (~2 Å at all R). So all three components are usable.
Note βE_gap = 16 at kT 0.025 (thermal ≈ subspace to ~e^-8).

**δQ, first ladder (froz 15.7; per cell; thermal, wannier_r on, kT 0.025, eta_sos 1e-4, ef 9.1169),
`GaAs/dQ_gaas_SOC.txt`** (columns pair by Re symmetry in ab: xyz=yxz [c=z], xzy=zxy [c=y], yzx=zyx [c=x]):

| nk | c=z (xyz) | c=y (xzy) | c=x (yzx) | max Im |
|---|---|---|---|---|
| 20³ | −1.434362 | −1.439544 | −1.422484 | 1.1e-3 |
| 30³ | −1.272599 | −1.276640 | −1.261327 | 1.3e-3 |
| 40³ | −1.242691 | −1.246591 | −1.231670 | 1.3e-3 |
| 50³ | −1.235640 | −1.239435 | −1.224644 | 1.3e-3 |
| 60³ | −1.233578 | −1.237418 | −1.222693 | 1.3e-3 |

Steps 0.16, 0.030, 0.0070, 0.0021 (ratio ~0.28, ≈n^-5): extrapolated c=z −1.2324, c=y −1.2364,
c=x −1.2217 (±5e-4); 60³ within ~0.1% of the limit. Times 13/47/106/206/350 min.
Td spread 1.2% at every nk (grid is Oh-invariant → model-level). Im ~1e-3 flat in nk (position
blocks, cf. GeS 3.55). Groups (40³, c=z): connection −3.391, gap_grad −0.002, three_band +2.150.
**Window scan at 20³ (scratchpad `gaas_froz*/`):**

| froz | Ω | asym (Å) | fit max (≤froz, meV) | c=z | c=y | c=x | Td spread | max Im |
|---|---|---|---|---|---|---|---|---|
| 12.5 | 42.8 | 0.015 | 173 | −1.4914 | −1.4882 | −1.4835 | 0.5% | 1.8e-3 |
| 14.0 | 48.2 | 0.023 | 109 | −1.4805 | −1.4845 | −1.4715 | 0.9% | 1.5e-2 |
| **15.7** | 60.8 | 0.043 | 85 | −1.4344 | −1.4395 | −1.4225 | 1.2% | 1.1e-3 |

Window systematic ≲4%; no window removes the ~1e-3 Im. Kept 15.7 (best fit).

## Reference check: MoS2 no-SOC (old `../qe/MoS2_wannier` files), 2026-11-23

`MoS2_noSOC/`: gap 1.7611 eV direct at K (7 occ), midgap ef = −0.0301. thermal, wannier_r on,
kT 0.025, eta_sos 1e-4: **δQ_yyy = −0.335573872**, identical at nk 60/120/240 (matches the
−0.335574 in `../tightbinding/CLAUDE.md`). Spinless file → this is per spin. User asked for
this as a sanity check of the pipeline before the SOC runs.

## Local change to ../tightbinding (uncommitted, user-approved 2026-11-23)

`calc/delta_Q.py` accepts `nk: [n1, n2, n3]` (3D grid, for GaAs). 2D output verified
bit-identical to the pre-edit code (110 arrays, all formulations, MoS2 Wannier incl.);
3D path verified on the gapped honeycomb with the plane placed along (b1,b3) and (b2,b3):
36 nonzero components agree to 1.8e-13. Docs (`user_guide.md` "exactly two entries") not yet updated.
Drivers: `scripts/run_dQ.py` (dQ, explicit components), `scripts/band_edges.py TB CEN NOCC`, `scripts/band_edges3d.py TB CEN NOCC [n]` (3D),
`scripts/check_wannier_bands.py` (Wannier `_tb.dat` vs DFT bands.out), `scripts/make_soc_inputs.py`.

## Results repo (2026-11-30)
Pushed to `git@github.com:haney411/temp_results.git` (main) from `/home/haney411/wrk/temp_results`:
README (summary), per-material dQ/ wannier/ (tb.dat gzipped) dft/ (inputs+outputs), window
scans, scripts + diagnostics, tightbinding 3D-nk patch, `project_log.md` = this file.
Large intermediates (mmn/amn/chk/tmp) not pushed.

## WTe2 larger basis (W s,p,d + Te p = 30 spinor WFs), 2026-11-30/12-01 — not viable, dropped
Dir `../qe/WTe2_soc_wannier_Wsp/` (reuses the original mmn/eig: nnkp k-blocks identical;
new amn only, pw2wan 25 min). First try with the existing 32 bands (33–64, up to ~9.9 eV),
froz 4.60, win 10.2: **failed** — Ω 265.5, W s/p WFs 11–29 Å² and off-site, wannierise not
converged (2000 iter, 45 min). Projectability: bands 33–64 hold only 11% (W s) / 4% (W p) of
the hydrogenic projector weight (W d 78%, Te p 57%) → W s/p lies higher, among vacuum states
of the slab. W.upf has no 6p PP_CHI (5s,5p,5d,6s only) → projwfc can't locate 6p.
Diagnostic `diag/`: 3×3 grid NSCF with nbnd 200, amn only → cumulative W s/p weight vs band,
to size a full NSCF (the full 18×18 one with 64 bands took 8 h).
**Diagnostic result (2026-12-01; NSCF 2h01, 3×3 grid, 200 bands up to ~30 eV; amn also over all
200 bands incl. excluded 1–32 in `diag/allbands/`):** the hydrogenic W s / W p projector weight is
essentially complete within bands 1–200 (97% / 95%), and it sits in the **W 5s (−72 eV) and 5p
(−44, −34 eV) semicore** (85% / 89%). Bands 33–64 hold 10.6% / 4.0%; bands 65–200 add only
1.4% / 2.0%, spread thinly with no band concentrating it. There is no W 6s/6p manifold
higher up to be captured, so a full NSCF with more bands would not fix the 30-WF model. **Dropped;
the 22-WF (W d + Te p) result with its ±10–15% window systematic stands.** No full NSCF was run.
