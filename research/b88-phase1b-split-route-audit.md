# B88 Phase 1B split-route audit

Date: 2026-08-29

Status: **the planar and direct cross kernels pass; the proposed dense validated trajectory
contract requires revision and no time integration is certified.**

This audit records the exact structural gain from splitting the frozen 44-mode datum, the two
independent hostile reviews of the first bridge design, one fail-closed adapter bug, two planar
kernel passes, one deliberately preserved fine-grid failure, and the corrected direct cross-kernel
pass.  It does not claim a trajectory enclosure, basin entry, continuation of the frozen datum,
arbitrary-data regularity, or a Clay result.

## Exact split

Write

```text
U0=P0+S0,
P0=1_(k_z=0)U0,
S0=1_(k_x=k_y=0)U0.
```

Exact sparse replay gives

| field | support | transformed extents |
| --- | ---: | --- |
| `U0` | 44 | `(754,754,2)` |
| `P0` | 40 | `(754,754,0)` |
| `S0` | 4 | `(0,0,2)` |
| `B(P0,P0)` | 462 | `(1048,1012,0)` |
| `Q(P0,S0)=B(P0,S0)+B(S0,P0)` | 160 | `(754,754,2)` |
| `B(S0,S0)` | 0 | `(0,0,0)` |

With the repository's rotational convention,

```text
B(U0,U0)=B(P0,P0)+Q(P0,S0)
```

exactly.  All 80 first-generation modes omitted by the Phase 1A `2304 x 2304 x 24` mask are
planar `P-P` output.  Every initial genuinely three-dimensional cross mode is retained by that
mask.  The `k_z=0` subspace is an invariant global 2D3C system: the horizontal velocity solves
two-dimensional Navier--Stokes and the third component is a passively advected diffusive scalar.
The split does not make the three-dimensional remainder autonomous or small.

## Candidate bridge and hostile disposition

The first design packet proposed independent `3200^2` and `4096^2` planar grids, banded
`2304^2 x 24` and `2560^2 x 30` remainder grids, and 112/224-step coarse/fine ETD2 meshes through
`delta=10^-6`.  Its exact draft hash is

```text
f211b84e4e72755c82a2dd988139447f96a19fe185abc1e4b4d7a314163e78a7
  /tmp/b88_phase1b_split_bridge_design.md
```

Both independent hostile reviews returned **REVISE**, not implementation approval.

Mathematical review:

```text
e5c94b051bc3ae3c1d4defb2b23235f54d06636a078ad103be27b20596375bac
  /tmp/b88_phase1b_math_hostile_review.md
```

Its blocking corrections are:

1. B87 uses the unnormalized physical norm on the side-`2pi` torus.  If the bridge assembles a
   coefficient-space `H1` value `G_coeff`, then

   ```text
   G_phys^4=(2pi)^6 G_coeff^4.
   ```

   The omitted multiplier would be about `61,528.91`, so every terminal radius needs an explicit
   physical Parseval conversion.
2. The terminal perturbation must charge the direct validated error in `P(delta)` as well as the
   error it induces in the remainder.
3. The exact zero mode of `P` is conserved, but a numerical residue must be set to zero only while
   charging its outward error, or retained in the handoff shear enclosure.
4. The analytic radii, heat gain, bilinear constant, horizontal/vertical tails, and their terminal
   `H1` and shear-derivative embeddings must be explicit executable inequalities.

Computational review:

```text
7715d9ea98617ccde53c9ba2796cd503cbf32a388e8ab1a7efc4ae278dfe3578
  /tmp/b88_phase1b_compute_hostile_review.md
```

Its principal corrections are:

1. The frozen SciPy 1.18.0 runtime dispatches to the compiled DUCC extension, not pocketfft.  A
   pocketfft source audit would not enclose the executed kernel.
2. Complete zero-padded fine products need about `107.9 GiB` for `R-R` and `170.0 GiB` for the
   declared `P-R` bands under the design's lifecycle model, above the 64-GiB cap.
3. Coarse/fine comparison, `P(t)` transfer, predictor ownership, checkpointing, and replay need an
   explicit capacity-closed lifetime graph.
4. A time-dependent analytic weight changes the tail factor to

   ```text
   sup_k exp[-|k|^2(t-s)+(rho(t)-rho(s))|k_h|],
   ```

   not the printed unweighted heat factor.
5. The planar fine band extends to transformed index 1365 while the fine remainder retains only
   through 853.  Every outer-planar interaction, including cancellation back into the retained
   remainder band, needs a transfer or analytic shell bound.

The proposed center-only allocations do fit and the exact support/mask arithmetic recomputes.
The defect is the omitted validated-numerics lifecycle, not an arithmetic typo and not a no-go for
every split method.

## Planar preflights

The first 2D wrapper stopped before a nonlinear FFT because the inherited signed-axis rule mapped
the singleton vertical index to `-1`.  The failure was preserved:

```text
01fc1db40e89cfe33fc3b913c4cf6fb43965411a06534fae1fbeceae8705a74e  v1 script
b849063026c3c1b2eccd6579d75011ba4e24cb9ef2e9fb98177c8cdc49d6a502  v1 report
```

V2 made the sole adapter repair `signed_axis(1)=[0]` and restarted both grids from the beginning.
Both returned `KernelPass`:

| grid | full relative `L2` error | max per-mode relative | wall | peak RSS | swap |
| --- | ---: | ---: | ---: | ---: | ---: |
| `3200^2` | `1.6799681064088197e-15` | `3.6080550169085993e-10` | `2.52 s` | `1,220,368 KiB` | 0 |
| `4096^2` | `1.8114466759551714e-15` | `3.6401042836731403e-10` | `3.48 s` | `1,942,100 KiB` | 0 |

Each run compared all 462 exact `P-P` modes, including the prior 80 omissions, scanned the entire
retained exact-zero complement, returned zero Hermitian error, obtained relative divergence below
`1.60e-16`, and rejected the transformed-coordinate Leray forgery at relative error
`1.0459732395184551`.

The frozen artifacts are
[`b88-phase1b-pp-preflight-v2.py.txt`](b88-phase1b-pp-preflight-v2.py.txt) and
[`b88-phase1b-pp-preflight-v2-report.md`](b88-phase1b-pp-preflight-v2-report.md):

```text
51049b4b2b93deb4904c86d5207100e68d1cb97b59b4eba86bd6adbd7cf5fdee  v2 script
a678324671d55c13f2193dc2678f73757f8d32d7baf876163d25b73716f7491c  v2 report
```

The V2 executable imports the V1 bytes by hash, so the preserved V1 script is also archived as
[`b88-phase1b-pp-preflight-v1.py.txt`](b88-phase1b-pp-preflight-v1.py.txt).

## Fine cross failure and direct-kernel repair

The first fine `2560^2 x 30` packet evaluated the full combined field and then projected to the
nonzero vertical grades.  Mathematically this isolates the 160-mode cross field, but numerically it
allows the enormous planar `P-P` calculation to pollute the much smaller cross bands.  It stopped
fail-closed at

```text
cross global L2 error exceeds the binary64 gate.
```

The run used `34.59 s`, `17,090,436 KiB`, and zero swap.  Its failure record preserved the gate but
not the rejected raw candidate values; that schema defect is explicit and no values were invented.
The frozen failed packet is
[`b88-phase1b-cross-preflight-v1.py.txt`](b88-phase1b-cross-preflight-v1.py.txt) and
[`b88-phase1b-cross-preflight-v1-report.md`](b88-phase1b-cross-preflight-v1-report.md):

```text
ba5a99d443cff909624545d7e0eb878e662047f7f77468387e4b8f369234081f  v1 script
24e77bf2c4c79bae11910f2b513a20ed0c4b77f1a76eb626b920084e34be0213  v1 report
```

V2 serialized raw metrics before gating and computed only

```text
Q(P0,S0)=P0 x curl(S0)+S0 x curl(P0).
```

No `P-P` product entered the floating path.  The sole frozen run returned `KernelPass`:

| metric | observed |
| --- | ---: |
| exact cross modes checked | 160 |
| full target relative `L2` error | `3.6522790967169153e-16` |
| full target absolute `L2` error | `3.2347104722087983e-6` |
| max mode error / reference max | `3.57655369417488e-16` |
| max per-mode relative error | `4.302241917517908e-15` |
| exact-zero complement maximum | `1.564117609165391e-7` |
| complement modes above gate | 0 |
| Hermitian error | 0 |
| relative divergence | `6.183131404218938e-18` |
| wrong-projector relative error | `0.6414430902829802` |
| wall / peak RSS / swap | `21.55 s / 14,326,604 KiB / 0` |

The direct V2 artifacts are
[`b88-phase1b-cross-preflight-v2.py.txt`](b88-phase1b-cross-preflight-v2.py.txt) and
[`b88-phase1b-cross-preflight-v2-report.md`](b88-phase1b-cross-preflight-v2-report.md):

```text
0de78614a9ad49fe2386594cc0c04723dcf96e864e075e48b9b8bfc59d29a8d2  v2 script
cd3e7bbb8f21edeef02466a17ab130ed248ae200091e1c355f51f4a5878788c2  v2 report
```

This establishes an important numerical design rule: exploit the exact invariant split in the
kernel itself rather than form a huge irrelevant background and remove it afterward.

## Decision

The exact split and all three selected one-evaluation kernels are validated in binary64 against
independent exact sparse references.  The first dense validated-trajectory design is not approved:
its backend, tail, transfer, normalization, and capacity contracts are incomplete.

The next attempt must treat the DUCC path only as a candidate center and certify the mathematical
residual independently, or use a different exact finite-convolution engine.  It must still close
the infinite tail, time-slab self-map, actual terminal mean shear, direct planar endpoint error, and
the unnormalized physical B87 gate.  No time step in this packet carries theorem evidence.
