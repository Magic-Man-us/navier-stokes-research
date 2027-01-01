# Navier–Stokes persistence research

This collection studies when rapid growth in a periodic fluid can persist. It combines exact calculations for sparse Fourier modes, finite-resolution experiments, and records of approaches that failed. The results have specific hypotheses. The collection makes no claim to settle general three-dimensional regularity or blowup.

## Reading guide

| Question | Where to start |
|---|---|
| What counts as numerical evidence or a theorem? | [Evidence levels](research/evidence-levels.md) |
| Why does a single interacting triad lie in a plane? | [Single-triad planarity](proofs/single-triad-planarity.md) |
| What did the last checkpoint establish? | [Pressure Hessian and maximum strain](proofs/pressure-hessian-maximum-strain-discriminator.md) |
| How did the investigation develop? | [Research journal](research/journal.md) and [proof notes](proofs/) |
| Which papers informed the work? | [Bibliography](REFERENCES.md) and [annotated source index](sources/README.md) |
| Which original commits are recorded? | [Publication notes](provenance/README.md) and [619-commit inventory](provenance/commits.csv) |

The public edition is a snapshot of checkpoint `71223c715b9db5322e8f2073b478c07e2514a961`. Drafts are marked separately in [proofs/drafts](proofs/drafts/). Historical run records refer to the original inputs. See the [replay limits](provenance/README.md#replay-limits) before trying to reproduce those runs.

## Run two focused checks

With Python 3.12 or later and uv, run these tests from the repository root. They exercise the sparse-triad calculations and the final pressure-Hessian certificate.

```sh
uv sync --frozen --no-install-project
uv run --no-sync python -m pytest -q tests/test_sparse_triad.py tests/test_pressure_hessian_maximum_strain_discriminator.py
```

## Navier-Stokes persistence instrument

This package provides a typed NumPy reference core for finite-resolution experiments on a
periodic cube. Its Fourier convention is
`u_hat = fftn(u) / N^3`, and every nonlinear evaluation uses the strict componentwise mask
`abs(k_i) < N / 3` before and after multiplication.

The spectral experiments report numerical evidence. Exact-rational certificates prove narrowly
stated continuum results for the explicit sparse data below; none is a generic three-dimensional
regularity theorem or counterexample.

Research claims use the [E0--E6 evidence levels](research/evidence-levels.md). E0 is a checked
algebraic derivation, E3 is an exact instantaneous continuum certificate, and E5 is a continuum
theorem on a time interval with the full PDE residual controlled.

Run the deterministic small-grid viability sweep with explicit seed, grid schedule, fixed physical
bandwidth, and increasing bandwidth schedule:

```sh
PYTHONPATH=src python3 -m ns_persistence.experiments.viability \
  --grid-sizes 26 38 \
  --fixed-bandwidth 2 \
  --increasing-bandwidths 2 4 \
  --candidate-count 4 \
  --seed 871 \
  --energy-cap 100
```

The command emits one validated JSON experiment. Fixed-bandwidth rows preserve the same physical
Fourier modes while the grid changes. Increasing-bandwidth rows identify added degrees of freedom
with a separate active cutoff. Feasible rows satisfy `K <= energy_cap` and
`A_dot >= -absolute_tolerance`; an infeasible row contains no frontier candidate. The candidate
budget is a deterministic shape search. Every shape is optimized exactly along its positive
amplitude ray using coefficients derived from the nonlinear and viscous spectral operators. The
result certifies the one-dimensional ray optimum, not a global optimum over Fourier shapes.
Scientific sweeps use `N > 6b` for active bandwidth `b` so every quadratic output mode is
retained.

## Single-triad rank obstruction

At E0, the [single-triad planarity theorem](proofs/single-triad-planarity.md) proves that every
closed Fourier triad and its conjugates generate an integer lattice of rank at most two. Continuum
convolution stays in that lattice, so the solution is a globally smooth 2D3C flow on a possibly
oblique quotient torus. Three velocity components or nonzero `k_z` do not change this conclusion.

The exact integer classifier in `ns_persistence.lattice` detects rotated planar supports, returns a
canonical primitive common normal, and rejects rank-three supports. Consequently no isolated
triad can test generic three-dimensional regularity; the next candidate family must contain
connected noncoplanar triads whose union has rank three.

## Exact sparse-triad result

The package includes a normalized heterochiral triad on modes `(1,0,0)`, `(0,1,0)`, and
`(-1,-1,0)`. At `L=2pi` and `nu=0.01`, its exact ray optimum has
`K=15.412749525674`, `A=8.9764667984972e-5`, and
`A_dot=0.000162212226847594`. The values agree across `N=14,26,38`.

This is an explicit instantaneous two-derivative persistence mechanism and a finite-dimensional
computational breakthrough. It is not a blowup trajectory, a regularity result, or a historical
novelty claim. Integer dilation is an obstruction: optimized `A` decays as `n^-2`, optimized `K`
grows as `n^2`, and optimized `A_dot` is invariant.

A deterministic random control used seeds 1000 through 1015, 64 candidates per seed,
`energy_cap=1_000_000`, `nu=0.01`, `L=2pi`, and absolute and relative tolerances of `1e-10`.
Its 4,096 rays count four increasing-bandwidth shape searches: `16 * 64 * 4`. The bandwidth-two
comparison uses the fixed `b=2`, `N=14` rows, whose best `A` was
`1.0207332817334193e-6`; the exact triad value is `87.9413550937938` times larger. This control is
neither proof nor a fair optimized-family comparison. Existing `feasible` and `lead` labels
enforce the `A_dot` constraint only and do not imply `A > 0`.

## Certified continuum local persistence

The exact optimum datum has only `k_z=0` modes, so its three-dimensional solution is the globally
smooth 2D3C lift of a two-dimensional Navier--Stokes solution and a passive scalar. A
`fractions.Fraction` replay proves `E(t)>0`, `A(t)>0`, and `A_dot(t)>0` on
`0 <= t <= 1e-6`. The full normalization, datum-specific H3 residual, sharpened vorticity
expansion, and theorem boundary
are in the [certificate proof](proofs/certified-local-persistence.md). NumPy is used only as an
independent oracle, never as certificate arithmetic.

## Certified genuinely three-dimensional local persistence

An additive exact certificate treats a genuinely rank-three datum. The connected two-triad field
has five representative modes, `1/20` of its unit-shape energy outside the base triad lattice, and
exact amplitude `39/10`. Its support has rank three with determinant witness one and no common
normal. The full continuum residual evaluates all 100 ordered initial-mode pairs and retains every
generated mode.

Exact outward `Fraction` intervals prove `E(t)>0`, `Q(t)>10`, `A(t)>0`, and `A_dot(t)>0` on
`0 <= t <= 1e-6`. This is a [datum-specific local continuum theorem](proofs/certified-genuinely-3d-persistence.md),
not global regularity, blowup, or a solution of the Clay problem. NumPy grids `N=14,26,38` are
independent coefficient and diagnostic oracles only.

A separate [closed-radical witness](proofs/exact-rank-three-instantaneous.md) gives a shorter exact
proof that another rank-three datum has `E'(0)>0` and `Q(0)>0`. Standard smooth local existence
and continuity yield the signs on some unspecified positive interval; this qualitative theorem is
independently useful but weaker than the explicit-time certificate above.

The reviewed [open-neighborhood theorem](proofs/open-rank-three-neighborhood.md) extends the
explicit-time result to every real mean-zero divergence-free datum in the closed homogeneous `H5`
ball of radius `10^-6` around the certified field. That ball remains more than
`999999/1000000` away in `L2` from the union of all rotated 2D3C Fourier-support subspaces. Uniform
exact Sobolev and a posteriori bounds retain `E>0`, `Q>10`, `A>0`, and `A_dot>0` through `10^-6`.
This is an open set of local behavior, not a global theorem for that set.

Run the packet gate from the repository root:

```sh
python3 -m pytest tests/test_sparse_triad.py -q
python3 -m pytest tests/test_certified_local_persistence.py -q
python3 -m pytest tests -q
ruff check src tests
mypy src tests
```

## Critical-efficiency budget

At E0, the [critical-efficiency barrier proof](proofs/critical-efficiency-barrier.md) derives

```text
(1/E)' = -A/(L nu),
integral_0^t A(s) ds = L nu [1/E(0) - 1/E(t)].
```

For any hypothetical finite-time breakdown of a smooth unforced periodic solution, the energy
identity then forces `limsup A(t) = +infinity` and
`integral A(t) E(t) dt = +infinity`. Local positivity and increase of `A` are therefore far below
the necessary blowup behavior.

Conversely, a global solution with `A(0)>0` cannot keep `A_dot>=0` until
`L nu/[A(0)E(0)]`. Reusing the E5 rational bounds for the certified datum proves that it exits the
positive increasing-efficiency regime before time 40. This is a no-go theorem for monotone
critical-efficiency growth, not a general regularity result.

## Osgood continuation criterion

The reviewed [Osgood proof](proofs/critical-efficiency-osgood-criterion.md) applies to every smooth
periodic 3D solution. If a positive nondecreasing function `g` satisfies

```text
integral^infinity d xi/[xi g(xi)] = infinity
```

and `A_+(t)<=g(E(t))`, then kinetic-energy loss bounds the corresponding Osgood functional of
enstrophy and the solution continues globally. In particular, a logarithmic upper bound on `A_+`
gives an explicit double-exponential bound on `E`.

The proof isolates, but does not prove, the additional estimate

```text
A Q <= [27 L E(0)/(8 pi^4 nu^2)] (E')^2
```

in the dangerous logarithmic-barrier region. That estimate would imply global regularity. A scalar
countermodel proves that the energy identity, cubic enstrophy bound, and positivity of `A`,
`A_dot`, and `Q` do not imply it.

The independently reviewed [super-Osgood proof](proofs/super-osgood-blowup-concentration.md)
sharpens the necessary profile of any hypothetical finite-time singularity. For every positive
nondecreasing Osgood control `g`, such a profile must satisfy

```text
limsup_(t -> T-) A_+(t)/g(E(t)) = infinity.
```

Thus `A_+` must outrun every fixed finite product of iterated logarithms arbitrarily late. At the
same time, the cubic estimate and energy identity make `A_+` integrable in ordinary time but place
it outside every finite `L^p` space for the enstrophy-dissipation measure. These are necessary
concentration conditions, not the construction of a singularity.

The same calculation gives an unconditional strict small-data theorem on every periodic cube:

```text
E(0) K(0) < 16 pi^4 nu^4/27

implies

E(t) <= E(0)/[1-27 E(0) K(0)/(16 pi^4 nu^4)]
```

and hence global smooth continuation. Exact scaling to the unit cube proves that `E K`, `A`, and
the coefficient are independent of the side length. The equality case and unrestricted data are
not covered.

## Globally smooth rank-three family

The reviewed [rank-three perturbation theorem](proofs/globally-smooth-rank-three-family.md) adds the
transverse shear `2 epsilon e_1 cos(x_3)` to the certified 2D3C datum. For every sufficiently small
nonzero `|epsilon|`, Iftimie's near-2D theorem gives a unique global smooth solution. The initial
support has rank three and no common normal, and an exact convolution generates the mixed mode
`(1,0,1)` immediately. The strict local signs `E>0`, `Q>10`, `A>0`, and `A_dot>0` persist through
`10^-6`.

This family is outside the invariant 2D3C Fourier subspace but remains inside a known near-2D
regularity class. Its existence is not a generic three-dimensional regularity theorem.

## Explicit small global rank-three datum

The [small rank-three proof](proofs/explicit-small-global-rank-three.md) rescales the exact
closed-radical witness by `c=1/2000` at `nu=1/100`. Scaling preserves its ten-mode rank-three
support, absence of a common normal, and nonzero mixed interaction. Its exact initial values obey

```text
K = pi^3/100000,
E = 7 pi^3/500000,
[27/(8 pi^4)] E K/(2 nu^4) = 189 pi^2/8000 < 1.
```

The reviewed strict small-data theorem therefore gives a unique global smooth solution and the
explicit uniform bound `E(t)<7 pi^3/381875`. This proof uses neither planar invariance nor a
non-explicit near-2D radius. It remains one member of a standard small-data class and proves
nothing for unrestricted data. Exact arithmetic also gives `E'(0)<0` and `Q(0)<0`, so this datum
does not combine global control with the positive increasing-efficiency mechanism.

The same proof gives a necessary-and-sufficient fixed-ray test for simultaneous strict smallness,
`E'>0`, and `Q>0`. A complete deterministic scan of the current 8,960-shape minimal network found
no overlap, but that finite null is E1 evidence only and does not prove the overlap set empty.

## Fixed-ray tangential obstruction

The E0 [fixed-ray proof](proofs/fixed-ray-tangential-obstruction.md) exactly optimizes normalized
cubic saturation along every positive amplitude ray. For

```text
E(cv)=e c^2,                 E'(cv)=S c^3-nu D c^2,
```

the unique positive-production optimum is

```text
c_theta = 4 nu D/(3S),
theta_max = 27 S^4/(256 gamma e^3 D^3).
```

Radial optimization does not control the required Osgood slope. At the optimum, let `F` be the
Navier--Stokes vector field, put `R=E'`, and remove its radial component by
`F_T=F-[R/(2E)]u`. Exact directional differentiation gives

```text
Q/(E')^2 = 1 + E DR(u)[F_T]/(E')^2.
```

The tangential directional derivative `DR(u)[F_T]` is the first genuinely PDE-dependent
obstruction. A constrained shape critical point has `Q/(E')^2=1`, whereas a logarithmic Osgood
barrier needs quantitative depletion toward zero. The displayed radial identities do not evaluate
the missing directional derivative; additional shape-dependent PDE information is required. The
material-curvature analysis below pursues this target and shows why full stationarity must be
checked before using the stationary curvature reduction.

## Material curvature and full stationarity

At E0, the [material-curvature proof](proofs/material-curvature-obstruction.md) retains every generated
mode in the first three material velocity fields:

```text
F = N(u)-nu Lambda u,
G = N'_u[F]-nu Lambda F,
H = 2N(F)+N'_u[G]-nu Lambda G,
E''' = 3(F,G)_E+(u,H)_E.
```

If the initial Fourier bandwidth is `b`, complete evaluation reaches bandwidth `4b` and requires
`N>12b` under the strict third-rule mask. A test-local exact sparse oracle independently derives
the displayed quadratic-field values from the helical coefficients.

For `R=E'>0`, the general material curvature is

```text
C = E'''/R-(E''/R)^2-3E''/E+3(R/E)^2.
```

The shorter expression `E'''/R-5E''/E` is valid only when the full material-stationarity condition
`E E''=3R^2`, equivalently `Q=R^2`, has already been proved. Both exact witnesses and the exact
stationary point inside the restricted triad family fail this full condition. Their negative
curvatures therefore do not establish immediate depletion at a full-space extremum.

The E1 [stationarity experiment](src/ns_persistence/experiments/tangential_stationarity.py) searches
the connected five-mode family, checks 16 sampled coordinates of its 248-coordinate analytic
complete gradient by centered differences, evaluates every complete-gradient coordinate through
bandwidth two, and replays the third material derivative on `N=14,26,38`. Its reports retain every
deterministic start and label the result as numerical reconnaissance. A small family residual is
not full stationarity.

The broader E1 [full-bandwidth campaign](src/ns_persistence/experiments/full_bandwidth_stationarity.py)
uses all 13 representative modes and 52 transverse real coordinates in the bandwidth-one cube,
then ranks candidates by the quotient residual in all 248 bandwidth-two gradient coordinates. The
sealed 128-start run is retained as
[raw JSON](research/runs/t22-b1-128-starts.json), SHA-256
`a456cafaaf6a55430aaf121bb430000861ca4b8c1bfd863530e33d90c62c02a0`. Its best restricted
residual is `6.79049430875077e-8`, but its complete quotient residual is
`3.39499795328181`; the latter is entirely an outer-mode obstruction to displayed precision.
Agreement on `N=14,26,38` is below `3e-15` for that residual. This is a strong finite-search null,
not an exclusion theorem: it rules out only the retained candidates, not every bandwidth-one shape
and certainly not every three-dimensional velocity field.

The campaign's repeated endpoint has now been extracted exactly. The E0
[canonical cubic-orbit theorem](proofs/canonical-cubic-orbit.md) gives a genuinely rank-three
nine-representative-pair, 18-signed-mode field with

```text
a^2=(29-sqrt(73))/72,       b^2=(sqrt(73)-5)/144.
```

An independent rational sparse-convolution oracle proves that all 52 bandwidth-one first
variations vanish, while the next 196 outer coordinates have exact squared quotient residual

```text
rho_B2^2=(1457+133sqrt(73))/225 > 0.
```

This is an exact Galerkin ghost: it is stationary for the complete bandwidth-one truncation and
provably not stationary in the continuum Fourier space. The separate E0
[single-triad theorem](proofs/single-triad-stationarity-obstruction.md) proves that a
positive-stretching exact-support single triad with arbitrary mixed-helicity coefficients cannot be
fully stationary. Its mixed unique-pair block also proves that, under the outer equations, a
nonzero bandwidth-one corner coefficient can coexist with at most one adjacent face diagonal. The
larger-support two-unique-difference corollary remains pure-helical. The E0
[outer-system reduction](proofs/bandwidth-one-outer-system-reduction.md) proves the complementary
global bandwidth-one statement: vanishing of all 196 outer first variations forces zero stretching
for every real Hermitian divergence-free field supported in the nonzero bandwidth-one cube. Its
exact oracle exhausts `378=64+314` Hermitian nonaxial support strata. It eliminates 269 of the 314
corner-bearing strata by exact scalar, line-rank, and bilinear-resultant contradictions, then closes
15 structural-zero and 30 axis-rank survivors. The 19 maximal survivors form complete proper-cube
rotation orbits of sizes 1, 6, and 12. This is a theorem about the outer necessary system only, not
a classification of the inner stationary equations or of arbitrary finite support. The sparse
bandwidth-two results below extend this outer-system obstruction through eight representative pairs;
dense bandwidth-two systems, continuum stationary shapes and extremizers, global regularity or
blowup, and the Clay problem remain open. The single-triad proof also supplies an explicit Beltrami
exposed-face construction showing why outermost-support induction alone cannot classify arbitrary
finite supports. The E0
[multiplier-Ansatz obstruction](proofs/bandwidth-one-multiplier-ansatz-obstruction.md) separately
proves that one proposed degree-six ideal certificate cannot exist; it rules out that certificate,
not stationary zero-stretching shapes.

## Finite-support bandwidth-two outer obstructions

These results use the exact signed support `K=-K` and the complete actual-absent set

```text
A(K)=(-(K+K)) minus (K union {0}).
```

This includes holes inside the active cube, not only modes outside a bounding shell. Both
transverse components of `DS(u)` must vanish at every character in `A(K)`.

The E0 [nearest-supported-point theorem](proofs/finite-support-clean-edge-obstruction.md) handles
populated as well as support-clean exposed edges. If `p` is a vertex of the full-dimensional
`conv(K)` and `q` is the nearest other supported point on an incident exposed edge, then `p+q` is
absent and `{p,q}` is its unique supported representation. More generally, whenever `p,q` are any
noncollinear unique pair for an absent sum, `|p|!=|q|`, and `|p|!=|p+q|`, the outer equations force
`u_p` into `span_C{p,q}`. The symmetric statement at `q` has the corresponding two length
inequalities; neither one-sided result requires all three lengths to be pairwise distinct. Two
`p`-generic incident edges in independent radial planes contradict exact support. At a rank-three
outer-stationary support, all `p`-generic incident-edge radial planes therefore coincide and some
incident edge must obey `|p|=|q|` or `|p|=|p+q|`. At a bandwidth-two corner the second equality is
impossible, so a supported corner vertex must have an incident nearest supported point that is
another corner. This is a support-incidence condition, not a classification theorem.

The [five-representative theorem](proofs/bandwidth-two-five-support-obstruction.md) proves
`DS|A(K)=0 => S=0` for every exact support in `B_2` with at most five positive Hermitian
representatives. Among the `C(62,5)=6,471,002` five-pair supports, 878,526 contain a noncollinear
triad; exact filtering leaves 3,252 raw survivors and 190 proper-cube orbits. Fifty rank-two orbits
have zero active-triad stretching, and the other 140 have incompatible pair-plane constraints.
The same exact oracle records the separate dense exterior census: 62 positive modes, 248 Hermitian
real coordinates, and a `1,208`-row `B_4\B_2` system of exact rank `1,180`. At one explicit dense
`B_1` core, the `1,208 by 196` shell Jacobian has full column rank, giving a local no-thickening
theorem. The core itself fails actual-support outer stationarity, so this is not a dense
bandwidth-two classification.

The [six-representative theorem](proofs/bandwidth-two-six-support-obstruction.md) extends the same
implication through six positive representatives. The complete universe splits as

```text
C(62,6)=61,474,519
15,678,039  supports containing a noncollinear triad
45,796,480  supports with no noncollinear triad
```

The triad-containing class has 1,417 all-even reductions, 15,563,102 immediate closures, and
113,520 raw survivors in 5,191 proper-cube orbits. Their first exact certificates split into
4,959 pair-plane contradictions, 222 all-triads-zero orbits, and 10 exceptions. Of the conflict
orbits, 4,939 already have the local populated-edge certificate. Complete restricted tensor
algebra closes the ten exceptions as four zero cubics, three singleton-row eliminations, two
Hermitian magnitude cycles, and one rank-three sign contradiction.

The [seven-representative theorem](proofs/bandwidth-two-seven-support-obstruction.md) proves the
same implication for every exact support in `B_2` with at most seven positive representatives. A
committed C++20/OpenMP verifier directly visits all `C(62,7)=491,796,152` seven-pair supports.
Among them, 198,857,543 contain a noncollinear triad, and the exact first filter leaves 2,654,832
raw survivors in 113,595 proper-cube orbits. The complete generic-pair pass splits those orbits
into 113,156 pair-plane contradictions, 407 all-triads-zero cases, and 32 provisional exceptions;
112,803 of the contradictions already have the local populated-edge certificate. The 32-record
frontier has SHA-256
`65987e96cc350431355845405301c68b0a3f1174dd5c9605dd24cb378dadaafe`.

An independent exact tensor reconstruction closes all 32 exceptions: five restricted stretching
polynomials vanish identically, 24 rank-two cases close by singleton-row elimination, and three
rank-three cases contradict exact support. It reconstructs 626 nonzero restricted outer rows and
138 nonzero restricted stretching terms; its certificate serialization has SHA-256
`2813e5c16a15cc0e80e6b772181dd276cda31521bb596e3192f789d85bd1cf18`.

The [eight-representative theorem](proofs/bandwidth-two-eight-support-obstruction.md) extends the
outer implication through eight positive representatives. Its direct C++20/OpenMP verifier visits
all `C(62,8)=3,381,098,545` supports. The first exact filter leaves 45,800,223 raw survivors in
1,923,744 proper-cube orbits. Complete generic-pair classification splits those orbits into

```text
1,923,347  pair-plane contradictions
      305  all active non-equal-shell triads have two planar endpoints
       92  provisional frontier orbits
```

An independent exact tensor engine closes the 92-orbit frontier as `17+70+2+3`: 17 rank-two
restricted stretching polynomials vanish identically, 70 rank-two cases close by Hermitian
singleton propagation, two rank-three cases contradict exact support, and three residual rank-two
systems close by incompatible squared-magnitude identities. The frontier SHA-256 is
`684a37819c3c5b19777f8fd968cbf940db64c8ae3c40b6b830550e00dae31f07`; the independent tensor
and residual-cycle serializations have SHA-256
`b6eda84779a4dfe36cb9fc39e489ace0e0ae9def83437cc3e01c7074397debfc` and
`e0fdeb055d1a2eaa37e5893befacac859d44f591613f26189e5af650169e948a`.

Independent review reproduced the entire census and all 92 closures, matched 1,746 restricted
outer rows and 354 stretching monomials, and reported no actionable finding. A full exhaustive
UBSan/bounds run completed in `2:55.10` and reproduced the frontier byte-for-byte. The bounded
review also passed the focused exact gate, Ruff, mypy, and strict warning-as-error C++ compilation;
it did not rerun the full repository suite.

Independent hostile reconstructions and integration reviews reported no actionable finding in the
edge, five-pair, six-pair, seven-pair, or eight-pair packets. The six-pair checkpoint's integrated gate
reported `294 passed in 508.26s`, with clean Ruff, mypy, and diff checks; the seven-pair packet
also passed its focused exact gate and independent review before promotion. The unconditional
statements above concern the defined `DS`-outer property. Their implication for stationarity of
the fixed-ray saturation functional requires `S(u) != 0`, in particular the physical branch
`S(u)>0`; at `S=0` the derivative of its `S^4` numerator vanishes without forcing `DS=0`.

The [rank-three nine-representative theorem](proofs/bandwidth-two-nine-rank-three-obstruction.md)
proves

```text
span_R(K)=R^3,  at most 9 positive representatives,  and  DS|A(K)=0  imply  S=0.
```

The direct hostile census reports the following complete decomposition of all
`C(62,9)=20,286,591,270` nine-representative supports:

```text
14,431,987,643  contain a noncollinear signed triad
 5,854,603,627  contain no noncollinear signed triad
           712  are all-even and contain a triad
13,819,608,688  are killed by the first exact triad filter
   612,378,243  survive that filter
```

Of the raw survivors, 612,142,827 have a raw size-eight parent and 235,416 do not. Canonical
augmentation plus a bounded-witness generator reduces them to 25,583,604 proper-cube orbits. The
orbit sizes are `3:23`, `4:22`, `6:2,183`, `8:1`, `12:132,335`, and `24:25,449,040`; their weighted
sum is exactly 612,378,243. Complete generic-pair classification gives

```text
rank two:             0 conflicts, 61 all-active-triads-zero, 125 frontier
rank three: 25,583,415 conflicts,  0 all-active-triads-zero,   3 frontier.
```

An independent exact tensor reconstruction closes the three rank-three frontier orbits by exact-
support contradiction. Across all 128 frontier orbits it reconstructs 4,412 nonzero restricted
outer rows and 1,260 nonzero stretching monomials; the 125 remaining frontier orbits are rank two
and are not needed for the theorem.

The rank hypothesis is essential. The same proof gives an exact rank-two 2D3C field with nine
positive representatives. Its actual-absent set has 42 signed characters. All 84 Cartesian
complex transverse rows and all 84 independently reconstructed real Hermitian curl/Leray
derivatives vanish exactly, for 168 matching absent-mode checks, while

```text
S(u)  = -172,974,204,
S(-u) =  172,974,204.
```

Thus the unrestricted theorem through eight representatives is sharp. The counterexample is not
fully stationary: an occupied sine variation at `(0,0,1)` has `DE=DD=0` and `DS=492,804`. It is
also globally regular by 2D3C invariance, so it is neither blowup evidence nor a Navier--Stokes
counterexample.

The [exact component theorem](proofs/bandwidth-two-nine-component-obstruction.md) isolates a
complete nonzero outer-solution component containing this datum. It is a smooth real 13-dimensional
2D3C component with parameters `(a,n,m,p,d,e,tau)`, where `a,n,m,tau` are nonzero, and physical
stretching

```text
S = 2 Im[n(a conj(e) + p conj(m))]
    + (32 tau/9)|n|^2(|a|^2-|m|^2).
```

At occupied mode `(0,0,2)`, its normal covector is

```text
DS_N = (8 i tau/3) conj(m)n conj(a),
```

which is nowhere zero on the exact-support component while `DE_N=DD_N=0`. This excludes
Euler--Lagrange stationarity of `theta_max` everywhere on the component where `S!=0`. It does not
make that stationarity conclusion at `S=0`, where differentiating the `S^4` numerator no longer
forces `DS=0`.

The same packet proves a complete family-specific lift obstruction. Every one of the 50 positive
off-plane `B_2` representatives, comprising 18 orbits under the four-element stabilizer of the
rank-two support, has two exact pair-block certificates forcing its new coefficient to zero. No
exact rank-three ten-representative outer solution can therefore be obtained by adjoining one
off-plane representative to this nine-mode support, even when all old coefficients vary. This
does not cover arbitrary rank-three size-ten supports.

The rank-three size-nine packet was promoted as commit `772b920` from source commit `51b5e265`.
Independent review returned no actionable findings, reran the committed augmentation verifier in
`114.62s` at about `2.1 GiB`, and passed the four-test exact gate in `121.26s`, strict C++ warning-
as-error compilation, Ruff, mypy, and diff checks. The reviewer checked, but did not rerun, the
separate 20.286-billion-support direct census. The component and one-mode-lift packet was promoted
as commit `21fe5d6` from source commit `7266c156`; independent review returned no actionable
findings, independently recovered Jacobian rank `23/36`, checked two hostile component points and
all 50 lifts through 18 orbits, 100 pair certificates, and 400 Cartesian rows, and passed its five-
test exact gate in `0.85s` with clean Ruff, mypy, and diff checks.

The decisive deterministic hashes are

```text
44db6883919d79979d850a781d65dfd15f249d4f9a30c31695cadf376c051d59  raw-orbit fingerprint
46de80f90792676ecf30ea30d8b1639df515b2d3101ac349af5c27f81ec6bbdb  128-orbit frontier
9c4fd6240ab1d3f504fd2401ec68c83520615b9da0cd4d8b8409f12edcc367ed  tensor serialization
f05a5cccff7467d85e0124d9bfc33f47372e96cdb0e62760020c67b3dcd301ae  hostile direct-census source
cd3c048591d0fcf649b6e371c40ad5fab03c86d07995fc6852a4f8ad63b77f46  hostile direct-census output
c2566771fccf06485bc812c01b82d70154f83d67fd874ee9d280a5f9cdcd1908  rank-two counterexample
a9683e1f92cc43425ea7b6feb94e585f8975d42ed9c623cb821ffcf43a235db3  hostile counterexample source
5ffbb3a029c7f9f3516c6aaff8a942ea41e83736fe1a42ecb11e58cd69830651  component discovery source
739d1bde7da762daad8561bce3253b522203aa07fce8269fc9884d50786a544d  component discovery output
a02607c7a78df30faafa273abff3bb7d870a4429af4a03f8202fc8efad7c9fc6  final lift source
5241f26a0a70be580d9e357d1d58ba2f8ac269dccf2a0bb1ba7bbcf8ee2c5b99  final lift output
```

The one-mode lift theorem closes only extensions of the displayed nine-mode rank-two support and
must not be extrapolated to arbitrary size-ten supports. The complete rank-three size-ten census
below supersedes the former active-frontier statement. Dense `B_2`, arbitrary bandwidth beyond
six positive representatives, general finite support, full stationarity, continuum extremizers,
dynamics, regularity, blowup, and the Clay Millennium problem all remain open.

### Rank-three size-ten theorem and rank-two classification

The E0 [rank-three ten-representative theorem](proofs/bandwidth-two-ten-rank-three-obstruction.md)
proves

```text
span_R(K)=R^3,  at most 10 positive representatives,  and  DS|A(K)=0  imply  S=0.
```

The certificate first closes the only deletion-minimality loophole left by the size-nine parent
argument. Of the `C(13,9)*49=35,035` supports with nine all-even representatives and one odd
representative, 18,854 pass the exact raw predicate and zero are deletion-minimal. Consequently
every mixed-parity raw size-ten support has a raw size-nine parent. Fresh augmentation emits
1,355,931,012 occurrences and external deduplication gives 272,834,323 canonical raw proper-cube
orbits, representing 6,541,777,383 labeled raw supports.

Complete actual-absent classification gives

```text
                              conflict   all triads zero   frontier
rank two                             0                 3         58
rank three                 272,834,256                 1          5
overall                    272,834,256                 4         63.
```

The unique rank-three all-zero orbit has canonical mask `1407392176685570`. An independent exact
tensor reconstruction closes four of the five rank-three frontier orbits by exact-support
contradiction. For the fifth, mask `9051188446273544`, two actual-absent rows give an exact
two-by-two system with determinant 23,040 and force both transverse coordinates of the occupied
mode `(1,1,-2)` to vanish. This closes all five rank-three frontier cases. The 58 rank-two cases
are outside the theorem.

The decisive committed checks are

```text
fddeb4c39a60fb6386b621ef57d8beb67000f3bf4a082731c10df86476b20614  parity census
68068fef6dff5309244f00a094537ce00b5778bf990775a0891dd8c86e5a9458  direct 18-mode oracle
96604a0d6f1e856f38fac3145355e1a32ef7bf72babd3ee3c02b22f025dfaf20  size-nine parents
ada323896095bcfb1889e0118b2cec25baa7485900ca7e9a4dc6afc5a503bd03  occurrence fingerprint
e65e94d02699b040fb20c74fc7c903436c0c520635b0c8f9a2325834d1869154  canonical fingerprint
1bdba371b8833872543c9185d8914e9207e29a98dca0aa1f1ff919dd9c74cb3e  labeled fingerprint
e0de97521ad3b4cfabd9733d9a34e52b14b7d01c33787d4184724da307860e5f  63-orbit frontier
680593ff79c6f97341fd4269c5cf538b108a22ede9cfabee70aa6b747757b03c  frontier fingerprint
c2e767d5b385d20eff528802ad45b26b36b70371ff4cb37fa4c50d2a51da557a  tensor serialization
```

Commit `b718da9` promotes source commit `ce92118`. The implementation exhaustive run completed in
`1098.02s`; an independent fresh exhaustive run completed in `1073.03s`, reproduced the census
and hashes, and reported no actionable findings. The focused rank-three gate on main reported
`5 passed, 1 skipped in 10.39s`; the skipped test is the explicit 13-GiB exhaustive run.

The initial reviewed [plane-basis reduction](proofs/bandwidth-two-ten-rank-two-frontier.md) at
commit `4dfd98a` makes an invertible transverse-coordinate change on the 58 rank-two frontier
supports. It sharpens their exact tensor split from `2+24+32` to

```text
 2  stretching-identically-zero
51  propagation-kills-S
 5  residual systems at indices 8, 17, 34, 44, and 49.
```

The hostile reconstruction matched 1,746 nonzero outer rows, 616 stretching monomials, and 378
propagation steps, with no actionable findings. Its canonical certificate SHA-256 is
`f27390c5bf01c7344d10418b9a8cd2f5a6c612394f42c54ce2c595e705ee36c3`.
All five residual supports are ten-point subsets of the same 12-point ladder, with either an axis
or face-diagonal step and one of three two-point hole templates.

Commit `2a3ea30`, promoted from source commit `05ae174`, supplies the reviewed second pass and
completely classifies those five systems:

| Index | Exact conclusion |
|---|---|
| `8`, `34`, `49` | Polynomial row-module identities, including every denominator-zero branch, force `S=0`. |
| `44` | Fitting minors and exact real/imaginary sector ranks contradict exact support on its only nonzero branch; its zero branch has `S=0`. |
| `17` | An explicit exact-support field satisfies every actual-absent equation and has nonzero `S`. |

For index 17, all 60 signed actual-absent characters and all 120 independently reconstructed real
Hermitian absent derivatives vanish exactly. Its stripped stretching is `-71i/22`, while the
physical Fourier convention gives

```text
S=71/22.
```

An occupied Hermitian direction satisfies `DE=DD=0` but `DS=-71/22`, so the field is not a
constrained stationary point. Its support lies in a plane and the field is 2D3C, hence globally
regular by the two-dimensional vorticity mechanism. It is not a singular trajectory or a Clay
counterexample.

The promoted proof and test SHA-256 values are

```text
9428991c52db6ce0a68eb4ee721cdfe0559340c2b9beaf1ac42d6d2aebd5de05  proof
10e27c0faf779ad386c862201c815f36e962df13498b1bee9d96dea5910a0bcb  test
```

Independent hostile review rechecked the three Cramer row-module certificates and their 18
augmented determinants, the index-44 Fitting minors and exact sector-rank pivots, and the index-17
Cartesian outer and occupied-direction calculations. It reported no actionable findings. The
focused rank-two gate reported `10 passed`; the combined lightweight size-ten gate reported
`15 passed, 1 skipped`, with only the explicit 13-GiB exhaustive census skipped.

The certified endpoint now classifies every rank-three support with at most ten representatives
and every rank-two system on the exactly-ten frontier: rank-three support forces `S=0`; 57 of the
58 rank-two frontier systems force `S=0` or exclude exact support; and index 17 permits nonzero
outer stretching. The one occupied direction above excludes stationarity only for that explicit
field; this does not classify full occupied stationarity across all outer components or supports,
arbitrary support size or bandwidth, Fourier tails, or dynamics. It proves neither global
regularity nor blowup and does not solve the Clay Millennium problem.

## Arbitrary-bandwidth four-representative obstruction

The E0 [arbitrary-bandwidth proof](proofs/arbitrary-bandwidth-four-support-obstruction.md) removes
the Fourier-box restriction at the smallest genuinely three-dimensional support sizes. Let
`K=-K` be the finite exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial, and let

```text
A(K) = (-(K+K)) \ (K union {0})
```

be its actual-absent characters. The theorem proves

```text
span_R(K)=R^3,  at most 4 positive Hermitian representatives,
and both transverse components of DS vanish on A(K)  imply  S=0,
```

with no bound on the integer wave numbers.

The analytic mechanism is support-theoretic. If there is no noncollinear triad, every stretching
character vanishes. An equal-shell active triad vanishes by the helical Vandermonde cancellation.
For any remaining active triad, some difference `p-q` has `|p|`, `|q|`, and `|p-q|` pairwise
distinct. Rank three places the lone fourth antipodal pair off the triad plane. That pair can
neither occupy `p-q` nor make it multiply represented, including by a repeated-input
representation: either event would put the fourth mode back in the plane. The difference is
therefore actual-absent and uniquely represented. Its two transverse equations force the two
endpoint coefficients into the triad plane, and the two-planar-endpoint identity kills the full
triad stretching contribution.

Two exact hostile enumerations test the finite combinatorics independently of the proof:

```text
534      noncollinear signed triad supports in B2
83,130   rank-raising four-pair supports after adjoining a B3 representative
54,402   of those supports whose fourth representative lies outside B2

22,992   signed algebraic protection candidates
 6,408   already-supported old-mode occurrences
16,584   new signed occurrences
 8,292   new antipodal-pair occurrences
 5,940   new signed occurrences inside B3
 2,970   new antipodal pairs inside B3; the full candidate set reaches B6.
```

Every algebraic protection candidate is planar. A separate hostile search of 100,000
huge-integer cases found no counterexample to the four-pair support lemma. The proof, rather than
either finite search, supplies the arbitrary-bandwidth quantifier.

The proof also records why exposed hull edges are insufficient. A strictly convex prism with two
radius shells defeats edge-only spherical propagation, but its full nonedge pair graph supplies
two independent normals at one supported mode and excludes exact support. This is a falsifier of
the edge-only argument, not an outer solution.

Commit `ce0f39a`, promoted from source commit `9810218`, introduced the analytic theorem and
hostile regression. Review returned revise; the exact count-pinning repair was promoted as commit
`9f23dcc` from source commit `958c851`, after which independent review reported no actionable
findings. The committed focused gate reports `6 passed`. An isolated full gate reported
`326 passed, 1 skipped, 1 deselected in 726.35s`; the deselected stale old-base README text check
is recorded as baseline-only, not as theorem evidence.

This theorem concerns only finite exact Hermitian rank-three supports with at most four positive
representatives and only the actual-absent `DS` equations. It does not supply the occupied
equations or classify full stationarity. At this checkpoint, five representatives were the first
uncovered support size; the separately reviewed theorems below close both the five- and
six-representative cases. The narrow seven-representative disjoint-matching theorem below also
closes one exact protector topology, but not the arbitrary-seven problem. These results still do
not control the other seven-representative topologies, arbitrary finite support size, infinite
Fourier tails, continuum extremizers, Navier--Stokes dynamics, regularity, or blowup, and they do
not solve the Clay Millennium problem.

The arbitrary-bandwidth and fixed-`B_2` size-ten theorems complement one another: one removes the
bandwidth restriction at small support, while the other reaches larger support inside a fixed
box.

## Arbitrary-bandwidth five-representative obstruction

The E0 [five-representative proof](proofs/arbitrary-bandwidth-five-support-obstruction.md) extends
the preceding result by one antipodal pair. Together, the two theorems prove

```text
span_R(K)=R^3,  at most 5 positive Hermitian representatives,
and both transverse components of DS vanish on A(K)  imply  S=0,
```

for finite exact Hermitian support at arbitrary integer Fourier bandwidth.

Every non-equal-shell active triad has at least two generic differences: for each selected pair,
the two endpoint lengths and the difference length are pairwise distinct. A generic difference
that remains actual-absent and uniquely represented forces both endpoint coefficients into the
triad plane and kills that triad's stretching. The proof therefore classifies every way the two
extra antipodal pairs could protect such a difference.

If one protector is planar and the other raises the support rank, the planar mode belongs to an
exact six-form list. Unique blocks between the rank raiser and the planar support then force a
shell/collinearity pattern. The last two apparent shell escapes either expose another generic
unique block or require an integer vector with squared length `15n^2`, which the three-squares
obstruction excludes. If both protectors are off-plane, their normal components cancel. Exact
pair-collision coordinates show that the other two old triad differences remain actual-absent and
uniquely represented; at least one is generic and kills the triad. Equal-shell triads vanish by
the helical Vandermonde, and collinear triples vanish by divergence freedom.

The committed hostile regression records

```text
102,048  ordered generic lattice triads with p,q in B3
 15,264  one-planar protector cores
 39,552  two-off-plane core occurrences
 79,104  exact representation checks of the two old differences.
```

It reconstructs signed supports, occupied outputs, multiply represented outputs, and repeated
inputs, and an independent formal-basis calculation pins the complete two-off-plane collision
inventory. Independent review also ran the 29-test single-triad, clean-edge, arbitrary-four, and
arbitrary-five dependency chain, plus an independent 200,000-case large-coordinate falsifier with
tested values reaching `2,941,007,516,289`; it reported no actionable findings.

The promoted proof and test SHA-256 values are

```text
d5c024f2ee083529c611b249413e75ac451a617a80a8821cca7611bc9d27d35b  proof
54df6f0d026dbd3c12c7ad02e03cb9dd249a70a4d8b9609401e178b3dd4047c5  test
```

Commit `11ca7ce` promotes source commit `aa875e9`; their proof and test blobs are identical.

This is an outer necessary-system theorem for finite exact Hermitian rank-three support. The
six-representative theorem below closes the next support size. Neither theorem classifies occupied
equations or full stationarity, covers arbitrary finite support or infinite Fourier support,
controls continuum extremizers or Navier--Stokes dynamics, or proves regularity or blowup. Neither
solves the Clay Millennium problem.

## Arbitrary-bandwidth six-representative obstruction

The E0 [six-representative proof](proofs/arbitrary-bandwidth-six-support-obstruction.md) closes the
next exact finite-support size without imposing a Fourier box. Let `K=-K` be the finite exact
nonzero Fourier support of a real Hermitian, mean-zero, divergence-free trigonometric polynomial,
with actual-absent characters

```text
A(K) = (-(K+K)) \ (K union {0}).
```

The theorem proves

```text
span_R(K)=R^3,  at most 6 positive Hermitian representatives,
and both transverse components of DS vanish on A(K)  imply  S=0,
```

for arbitrary integer Fourier bandwidth. The result is analytic: finite exact normal forms,
positive-semidefinite Gram separation, integer-lattice obstructions, and complete tensor
identities supply the bandwidth-independent quantifier.

Fix a non-equal-shell active triad and two of its generic differences. There are three remaining
antipodal pairs. Let `t` be the number of those representatives in the triad plane. The proof
closes all four values.

- For `t=0`, each difference must be represented by two off-plane extras. Shared-extra signs give
  exactly the same-sign and opposite-sign cores. The same-sign shell table has `12` unique edges,
  `15` maximal generic sets, and `39` terminal Gram spaces: `36` have exact
  positive-semidefinite separators, while three positive-definite rays are excluded by complete
  singleton outer rows. The opposite-sign table has `15`, `14`, and `24`; `23` terminals have
  separators, and its one positive-definite shell family is excluded by two exact tensor
  covectors with determinant `+3u z^2 K`.
- For `t=1`, either an off-plane pair protects one difference and the planar extra belongs to an
  exact six-form list, or the planar extra protects both differences and is forced to be `2p`.
  The first branch has `96` terminal spaces: `95` have separators and the last has singular Gram.
  In the second branch, the full mixed-output arrangement has `175` parameter points. After the
  exact-support exclusions, the subcase `gamma!=0` leaves `52`, split exactly into `36`
  cross-collisions and `16` repeated-input cases. Off that arrangement, equal-`P` shells are
  excluded before the plane inference forces `gamma=0`.
- On the resulting two-parameter plane, `beta=0` is the only additional continuous
  plane-degeneracy locus. There `b=alpha a`, and a direct-sum argument proves every required
  `a+-h` and `b+-h` character unique for every rational `alpha!=0,+-1`. Opposite-pair shell
  constraints force both off-plane lengths to equal at least two of the same three planar
  lengths, hence `|a|=|b|` and `alpha^2=1`, contradicting exact support. This parameter-free
  argument covers the full locus; the twelve intervals and eight valid breakpoints are only
  hostile corroboration. The planar additive arrangement has `63` points; those points and the
  generic chambers close by exact shell tables, norm propagation, and the three-squares
  obstruction. The `24` noncollision
  special points produce `608=596+12` terminal spaces, and the `13` collision cores produce
  `276=251+25`; every residual forces the same lattice-impossible `15n^2` squared norm.
- For `t=2`, the unique off-plane mode forces every planar mode off its shell to be collinear.
  The complete two-target mechanism table has `36` signed mechanisms per target and `1,296`
  ordered pairs: `776` point solutions, `512` inconsistencies, and four families in each free
  direction. There are `664` distinct points; `464` exact-support-valid certificates collapse to
  `448` points, and shell compatibility leaves `24` at `B/Q=2/3`, all lattice-impossible. The
  sole free family fixes one extra at `2v`. A separate uniqueness-and-plane argument first proves
  that both ladder targets require protection. Their `20 by 20` table has only four consistent
  pairs; distinct support leaves the final extra `3v`, and the last generic blocks force `B=9Q`.
- For `t=3`, the support is planar and contradicts the rank-three hypothesis. Equal-shell triads
  vanish by the helical Vandermonde, and collinear closing triples vanish by divergence freedom.

The remaining `B=9Q` axial ladder is closed without sampling. With
`x=z.q` and `y=z.p`, exact stacked transverse blocks require

```text
(y^2-B^2/4)(x y+BQ/2)=0,
((x+y)^2-B^2/4)(BQ/2-x(x+y))=0.
```

In the normalized quotient ring, all nine nonzero stacked minors contain the first factorization,
and one quotient is `72 sqrt(35) g^3`; rank three is exactly `g!=0`. The corresponding `r` block
follows by the exact `p`--`r` substitution. Taking both second factors gives a non-positive Gram,
mixed factor choices require an irrational ratio of integer dot products, and the two first
factors leave only `x=0`, `y=+-B/2`. On that special locus, exact covectors at `p` and `r` make the
old triad's alternating amplitude factor vanish, so its complete stretching contribution is zero.

The promoted proof and test SHA-256 values are

```text
99f3c793cad38266a678425b4efe1960c19f673c3b347f8398d37abba10675ec  proof
ed23164586f32e0182e65e1c362d5f628156a6fd5c8877a52af8d5a2a5d8109a  test
```

The audited packet reached main through four source-to-main promotions:

| Source | Main | Role |
|---|---|---|
| `107dd87` | `d65472b` | Initial six-representative proof and exact regression |
| `4c1aef3` | `4549e30` | Shell, tensor, and two-planar audit repairs |
| `4b25f14` | `39293cb` | Uniform `beta=0` closure |
| `50cf656` | `59f77f3` | Full mixed-output taxonomy and final completeness repairs |

Three independent reviewers then audited the exact frozen source commit `50cf656`; all returned
no actionable findings. The full-factor reviewer independently regenerated the
`175 -> 52 -> 36+16` and two-planar partitions, reconstructed the quotient-ring tensor, and passed
`20` six-pair tests in `294.77s` plus `10` arbitrary-four/five dependency tests in `2.25s`. The
tensor reviewer independently checked the same-sign rays, opposite-sign covectors, both axial
signs, and the module identity; its gates reported `20 passed in 290.02s` and `10 passed in
2.26s`, with clean Ruff, mypy, and diff checks. The combinatorial reviewer used a separate
maximal-set and row-space enumerator to reproduce the decisive shell digests, rebuilt every
signed protection table, and reported `20 passed in 290.56s`; its broader dependency chain
reported `49 passed in 294.60s`, with clean repository-wide Ruff, strict mypy across `57` files,
and diff checks.

The final integrated main gate at `4673d09` reported
`356 passed, 1 skipped in 1037.46s (0:17:17)`. The only skipped test is the explicit opt-in 13-GiB
exhaustive size-ten census; it is not part of the six-representative evidence.
`.venv/bin/ruff check .` was clean, and
`.venv/bin/mypy --no-incremental --cache-dir=/tmp/ns-mypy-4673d09 src tests` succeeded across
`57` files. Strict C++20/OpenMP builds of the size-nine and size-ten verifiers were clean with
`-Wall -Wextra -Wpedantic -Wshadow -Werror`, and `git diff --check` was clean. Initial parallel
`uv run` attempts for Ruff and mypy encountered local uv-cache lock/read-only temporary-file
contention while the full pytest process owned the wrapper; rerunning the pinned tools directly
passed. That event was runner contention, not a failed code gate.

This theorem concerns only finite exact Hermitian, mean-zero, divergence-free support of real rank
three, at most six positive antipodal representatives, and the actual-absent transverse `DS`
system. The occupied equations and full stationarity remain open. The next theorem treats one
seven-representative normal form, not all seven-representative supports. Neither result covers
arbitrary finite support size, infinite Fourier tails, continuum extremizers, Navier--Stokes
dynamics, regularity, or blowup. Neither solves the Clay Millennium problem.

## Arbitrary-bandwidth seven-representative disjoint-matching obstruction

The E0 [disjoint-matching proof](proofs/arbitrary-bandwidth-seven-disjoint-matching-obstruction.md)
closes one sharply delimited seven-representative normal form at arbitrary integer bandwidth. Let
`K=-K` be the finite exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial. Assume that `K` has seven positive antipodal
representatives, spans `R^3`, contains a noncollinear triad `p+q+r=0`, and that its four distinct
off-plane representatives obey

```text
a+b=p-q,                 c+d=p-r.
```

This is the `t=0` disjoint-matching protector topology. If both transverse components of `DS(u)`
vanish at every actual-absent character, the theorem proves that `S(u)=0` or exact support is
contradicted.

The proof first closes the complement of a finite additive arrangement by the unprotected old
difference, two-sided plane-label graph, shell, Gram-positivity, and endpoint-collinearity
arguments. Its exact arrangement reconstruction contains `331` raw parameter points and `226`
rank-three exact-support-valid points. The conservative finite closure then finds

```text
11,590  maximal compatible plane sets,
   878  terminal Gram row spaces,
   864  spaces with exact nonzero positive-semidefinite separators,
    14  open spaces.
```

The open spaces reduce by endpoint swap to `beta=-2,-1,1` plus the equal-shell
`beta=3/2` case, whose stretching is zero. At each nonzero branch, the regression reconstructs
literal signed-input fibers with repetition and the complete six-permutation symmetrized `DS`
tensor. The final two covectors have determinants with exact leading constants `-135/2`, `-108`,
and `-54`; the proof checks every remaining factor is nonzero throughout the corresponding
positive-definite interval. Thus both transverse coordinates at the target vanish, contradicting
exact support.

The packet reached main through commits `161b4fa`, `484d0f2`, and `5bb5fee`. The initial exact
census review reported one pass in `498.66s` and found a High omission: the last 14 spaces lacked
a first-principles `DS` tensor closure. Commit `484d0f2` repaired that gap by deriving the literal
fibers, all six tensor permutations, the exact covectors, and the three determinant constants. A
repair review reported `3 passed in 0.11s` and one Low wording issue at `t=7`; `5bb5fee` clarified
that an individual covector component may vanish there while the determinant remains nonzero.
The final frozen repair review reported `1 passed in 0.03s`, no actionable findings, and a clean
theorem verdict only for this `t=0` disjoint-matching topology. The final SHA-256 values are

```text
b8c0d604448346bfb769073a725a256c30428cc8423360e1dceddd7ecdd46490  proof
72e42c39fb0efa2833d2cdd1840143a4a55b3240f0cab08419d1f04cfc7064ca  test
```

This theorem does **not** prove the arbitrary-seven theorem. The next theorem closes the
`SS/OS+off-plane-spare` forms; star/path, planar-spare, `t=1/2` spare-breaking, and the `t=3`
rank-raiser remain open. Neither theorem supplies occupied equations or full stationarity, covers
arbitrary finite support size or infinite Fourier tails, controls Navier--Stokes dynamics, proves
regularity or blowup, or solves the Clay Millennium problem.

## Arbitrary-bandwidth seven-representative SS/OS+off-plane-spare obstruction

The E0 [SS/OS proof](proofs/arbitrary-bandwidth-seven-ss-os-spare-obstruction.md) closes two more
sharply delimited seven-representative normal forms at arbitrary integer bandwidth. Starting from
a non-equal-shell active triad `p+q+r=0`, their six-mode cores obey

```text
SS: a+b=p-q,       a+c=p-r,
OS: a+b=p-q,      -a+c=p-r,
```

and the seventh representative is an unused spare outside `span(p,q)`. If both transverse
components of `DS(u)` vanish at every actual-absent character, then `S(u)=0` or exact support is
contradicted.

Outside a finite breaker set, the spare cannot alter an old absent fiber or create a new
noncollinear active triad, so the reviewed arbitrary-six theorem applies literally. Every breaker
has one of the exhaustive forms `d=+-s`, `d=+-s/2`, or `d=+-(s-z)`. Exact rational
canonicalization leaves `85` SS points and `93` OS points, with digests

```text
ef8a17ff3bcda1766d06dfe56c8de98188b06878dcf334a5d50f305f3fd72944  SS
4ca700169d1eb6823d4f622f15421b8126d64a52c45f57c948c50f75f2eac8e4  OS
```

Complete shell/plane branching gives

| form | maximal plane sets | terminal Gram spaces | PSD-closed | open |
| --- | ---: | ---: | ---: | ---: |
| SS | 3,797 | 449 | 443 | 6 |
| OS | 3,816 | 323 | 319 | 4 |

Every open RREF has rank five and hence a one-dimensional Gram nullspace. Three SS rays are
excluded by scale-invariant `3`-adic norm obstructions; two OS rays are excluded by a
sum-of-two-squares descent. The other five rays have lattice realizations in two exact support
orbits. Literal signed-pair reconstruction and full six-permutation tensors close the common
orbit with determinant `-2,211,840` or the SS conjugate-row mismatch, and close the exceptional
OS orbit with determinants `-23,040` and, redundantly, `-16` after primitive row reduction.

The first branch draft incorrectly treated a normalized Gram determinant's square class as
scale-invariant. A scale-two OS lattice realization disproved that step and forced the second
tensor closure. Later hostile review found that fixed fixtures had not been connected to every
realization of their Gram rays. The final proof now derives

```text
B^T B=lambda g,       B_0^T B_0=lambda_0 g
implies
B=s O B_0
```

with `s>0` rational and `O` rational orthogonal. The similarity bijects complete pair fibers,
preserves shell genericity and exact support, and multiplies every stripped tensor row by the same
nonzero factor `s^3`, including when `det(O)=-1`. A five-entry table applies this bridge to every
surviving ray. Independent rereview exercised all five fixtures with rational orthogonal maps of
both determinant signs and returned no actionable findings.

The main commits are `9cb467d`, `b999eef`, and `155f3ff`. The complete focused file passed
`7 passed in 331.65s`; the arbitrary-six plus disjoint-seven dependency gate passed
`22 passed in 795.87s`. Ruff, strict mypy, and diff checks were clean. The frozen hashes are

```text
d29b86e22cdfe96f39e28634c8994abd29635ab0db4de5ab88dee06bbaa9a1ca  proof
c56fc72c32947032f5e9908cfc22e261d527a744a497d53dde453e6e9d9bd56a  test
```

This is still not the arbitrary-seven theorem. It excludes planar spares and does not treat
star/path, `t=1/2` spare-breaking, or the `t=3` rank-raiser. It has no implication for occupied
equations, full stationarity, infinite support, evolution, regularity, blowup, or the Clay problem.

## Zero-stretching boundary tangent cone

The E0 [boundary-cone proof](proofs/bandwidth-one-zero-stretching-boundary.md) classifies the
second-order Lyapunov--Schmidt tangent cone at the normalized face--axis field

```text
V^(-1/2)(sqrt(3) cos(y+z), 2^(-1/2) cos x, 2^(-1/2) cos x).
```

An independent exact `Q(sqrt(2),sqrt(3))` convolution rebuilds all 248 bandwidth-two first
variations and proves that they vanish at the base. The 196-coordinate outer linearization has
rank 38 and a complete 14-dimensional kernel. After the energy tangent is imposed, exact
elimination reduces the 26 nonzero second-order cokernel rows to 14 independent quadratics. Their
real zero set is exactly five noncontained linear cones of dimensions `8,7,7,7,8` before
projectivization.

The cubic stretching coefficient factors exactly on all five cones and vanishes identically on
two. Three exact positive-semidefinite KKT calculations give fixed-tangent-fiber residual squares
`197/2025`, `197/2025`, and `197/81`. These are not global projective infima and do not prove a
positive neighborhood gap.

The continued exact oracle identifies the second cubic-zero cone as the tangent to the full
eight-real-dimensional space supported on `±(0,1,1)` and `±(1,0,0)`. Every coefficient of its
outer quadratic first variation and cubic stretching vanishes identically; inner bandwidth-one
variations may remain. It also identifies an eight-real-dimensional rank-three outer component
supported on selected coordinates of `±(0,1,-1)`, `±(0,1,1)`, and `±(1,0,0)`. Its tangent is the
first genuine order-five branch. This component is not invariant under the Navier--Stokes
quadratic evolution and is not full stationarity.

On both cubic-zero cones the order-three compatibility matrices, their rank strata, and universal
corrections are exact. Declared canonical lifts satisfy
`q_2=q_3=q_4=0` and `S_3=S_4=0`, so quartic positivity fails. On the first cone, where `x2=0` but
`x3` remains free, the canonical order-five cokernel factors as

```text
(y0,y1)y2 y3 H,
```

with `H` explicitly positive definite. Its projective zero set is the union of branches of
dimensions `5,6,6`. This factor belongs to the selected canonical lift, not the saturated
noncanonical fiber ideal.

After localizing the two genuine branches away from `(y0,y1)=(0,0)`, the saturated compatibility
ideals at orders four through nine are exact prime graph ideals. Each leaves eight free kernel
coordinates. Their primary graph generators have `2,5,18,55,170,470` terms; the proof records
nonzero target coefficients and deterministic hashes for the 170- and 470-term certificates.
The compatible-data dimension through `q_8` is 55, not the conventional degree-eight jet
dimension 68; through `q_9` the corresponding numbers are 63 and 76.

All constructed coefficients lie in the active-mode parity class `k_x+k_y` odd. Half-translation
by `pi(1,1,0)` sends every field in this class to its negative. Translation invariance and cubic
homogeneity therefore force stretching to vanish identically on the whole subspace, at every
Taylor order. This symmetry does not solve the compatibility equations. Order ten is the first
unclosed equation, and no all-orders induction or convergence theorem is claimed. The global
cubic comparison on the other three cones also remains open. The result does not exclude all
bandwidth-one stationary shapes and does not imply a continuum theorem, global regularity,
blowup, or a solution of the Clay problem.

## Saturation Hessian tails

The conditional E0 [finite-support Hessian theorem](proofs/saturation-hessian-tail.md) derives the
complete bilinear Hessian of `log Theta`. For a fixed finite-support shape, all sufficiently high
Fourier directions are strictly negative. A finite quotient-low Hessian bound and the matching
low--tail cross norm close to full coercivity only if the strict Schur condition

```text
a c_rho > beta^2
```

is proved after removing the amplitude and actual translation gauges. The theorem supplies this
reduction, not the missing finite matrix inequality or a local-maximum remainder estimate.

The E0 [general stationary-shape theorem](proofs/stationary-shape-regularity-tail.md) removes finite
support. Any full weak stationary shape in `H2` satisfies the Euler--Lagrange identity strongly
enough to bootstrap to `H3`, hence to `W^(1,infinity)`. For its physical Fourier tail,

```text
c_rho^(infinity)
  = 6rho^2/D + 3/e - 8M_v/S
    - 3||P_(>=rho)v||_E^2/e^2
    - 12||P_(>=rho)Lambda v||_E^2/D^2.
```

This constant is positive for every sufficiently large `rho`, so the nonnegative Hessian subspace
is finite-dimensional on the `H2` form domain. Stationary-shape existence, quotient-low
coercivity, a nonlinear remainder, and a dynamical exit estimate remain open. Consequently these
results do not prove general three-dimensional regularity or solve the Clay problem.

## Current compactness, support-graph, and variational frontier

### Conditional stationary-sequence compactness

The reviewed E0
[stationary-sequence theorem](proofs/stationary-sequence-compactness-tail.md) gives a precise
finite-to-infinite bridge for normalized sequences with a positive stretching floor, a uniform
`D=||v||_(dot H2)^2` cap, and a uniformly bounded **full** enstrophy-dual residual. It derives an
explicit uniform `H3` bound, strong `H2` compactness, passage to a full stationary limit when the
residual tends to zero, uniform `H1`/`H2` Fourier tails, and a uniform high-mode Hessian constant

```text
c_*(rho)=3rho^2/D_0+6-8M_*/s_0-12D_0/rho^2.
```

Galerkin truncations of a full `H3` stationary shape converge in the full dual residual. Therefore
a uniform residual gap over every Fourier degree, support size, and scale-tight class would exclude
such a shape; pointwise finite-support obstructions do not provide that gap. Actual-absent `DS`
equations are insufficient. Integer dilation preserves full stationarity while sending
`D->infinity` and `Theta->0` as `n^-6`; localized critical scaling preserves `Theta` while also
sending `D->infinity`, so the remaining scale-free branch needs profile compactness and rigidity.

Commit `b259cf8` promotes source `84a50b8`. Independent frozen review found no actionable issue;
24 focused and adjacent tests passed, with clean Ruff/format, strict mypy across 58 files, and diff
checks. The final SHA-256 values are

```text
884d912f994870fcaae1ddc7f8b7e0511064ed3040947a0e83ff7200decfa7f4  proof
1d19e764d687011dd7ee1d377f816c0e52ca8b7da9efe90eb1f92e3789d66b83  test
```

### Support-pair representation graph

The E0 [pair-graph theorem](proofs/support-pair-representation-graph.md) has no support-count or
Fourier-bandwidth bound. Complete singleton actual-absent fibers attach directed pair-plane labels
to supported modes. Two distinct labels at one mode contradict exact support; compatible labels
can instead force every active triad contribution to vanish. The proof also gives a sharp local
shielding core of at most nine antipodal pairs for the generic differences of one non-equal-shell
triad. Its explicit nine-pair example needs all nine pairs.

The independent regression exhausts all `2^13=8,192` antipodal subsets of `B_1`; exactly 5,784
rank-three subsets contain a non-equal-shell active triad, and every one has a directed-plane
conflict. This bounded census is a hostile falsifier, not the source of the arbitrary-support
quantifier. The central obstruction is non-descent:

```text
DS_K=0 does not imply DS_C_T=0.
```

Removing modes changes complete representation fibers and can create newly absent rows. Thus the
sharp nine-pair shielding core cannot simply be fed into the existing finite-support theorems.
The first independent review found the theorem sound but reported two Low record defects: the
`w`/`-w` derivative-row orientation and incomplete `7,814`-versus-`8,192` census wording. Source
repair `6daa5af` was independently re-reviewed with no findings; main commits are `85103c8` and
`36b89b2`. The original review passed 26 focused and adjacent tests in `125.10s`; the repair passed
11 tests, with clean Ruff, strict mypy across 58 files, and diff checks. Final hashes are

```text
170f7bae9aad5d052ac96f9e3f573c97e86804a4d16ed6518975e23a7ea69c5f  proof
40235a7d3b64baa3959deaf36faa331025cd719902cb1844f123aa21ec421344  test
```

### Stretching envelope dichotomy

The E0 [variational theorem](proofs/stretching-envelope-variational-dichotomy.md) maximizes
stretching under `||v||_E=1` and `D(v)<=D_0`. The maximum is attained; it is zero at the Poincare
floor, positive above it, and every positive maximizer saturates `D=D_0`. Saturation uses an exact
positive-stretching bubble whose Schwartz precursor satisfies

```text
S(W_infinity)=185/7776 (pi/3)^(3/2)>0.
```

For `M(d)=max S` and `Phi(d)=M(d)^4/d^3`, every finite local maximum of `Phi`, including a
nonsmooth one, makes every cap maximizer an `H2`-local full stationary shape for `Theta`. Finite
global attainment gives a global `Theta` maximizer. Otherwise every maximizing cap sequence has
`d->infinity`; this is an ultraviolet loss of the `H2` bound, not a proved spatial-concentration
profile.

The independent review of source `8e89a30` found a High conclusion defect: the first version
incorrectly allowed a nonsmooth finite local maximum to escape the stationary conclusion. Source
repair `98a3c58` proved the direct normalization inequality and nonsmooth multiplier pinning and
was independently re-reviewed with no findings. Main commits are `fc2fb45` and `fe48523`. The
initial review passed 44 tests; the repaired packet passed 46 in `3.01s`, with clean Ruff, strict
mypy, formatting, and diff checks. Final hashes are

```text
d1217c83020ec91e55c8213c77373feeedfc9867021da412239a0e738674dbed  proof
0aca8bd215d75c176666b95c6cc6e0e245c56d1d29ae34a82fd770ce79cb6757  test
```

### Euclidean ultraviolet threshold

The E0 [Euclidean reduction](proofs/euclidean-profile-threshold-reduction.md) defines

```text
C_R3 = sup |S_R(W)|^4/[e_R(W)^3 D_R(W)^3]
```

over nonzero compactly supported smooth divergence-free fields on `R3` and proves
`0<C_R3<infinity`. The periodic cap normalization is `e_T=1/2`, so concentrating compact bubbles
give the exact factor

```text
liminf_(d->infinity) Phi_T(d) >= C_R3/8,
Phi_T(d)=M_T(d)^4/d^3.
```

The same packet proves two exact reductions. A periodic inequality with the sharp leading
coefficient `C_R3^(1/4)` and an `e_T^(3/2)` lower-order term is equivalent to boundedness of
`M_T(d)-(C_R3/8)^(1/4)d^(3/4)`. The upper threshold
`limsup Phi_T<=C_R3/8` is equivalent to the corresponding epsilon-sharp Aubin inequalities. Its
expanding-torus rescaling fixes `e=1/2` and `D=1`; a stated profile-decomposition lemma would have
closed the upper bound, but that lemma is explicitly unproved and is not used as theorem evidence.

Main commit `4a08bf5` introduced the reduction. Independent review found no mathematical defect,
but reported a Low regression-coupling gap around the exact bounded-defect constants and the
epsilon-Aubin fourth-power normalization. Repair `46fed43` pins both directions and their literal
proof statements. The repaired proof and test SHA-256 values are

```text
22469240759703e14463592f3945830436f7310ca6fd11954558096b7dd5dc5b  proof
cd0b74662415d2b37c4f35bb6cc331e2b403a243f4f163c3c587f33e155cdabc  test
```

The E0 [translated-seam theorem](proofs/euclidean-threshold-translated-cutoff.md) then proves the
upper bound without profile decomposition. On expanding tori of sidelength `ell`, every real
mean-zero divergence-free field normalized by `e<=1/2` and `D<=1` satisfies

```text
|S(V)| <= C_R3^(1/4) 2^(-3/4)+C ell^(-1/4).
```

The proof uses a smooth low-frequency projector, the exact vector-potential identity
`curl(-Delta)^(-1)Omega_h=H`, and a solenoidal cutoff across a translated boundary layer. The
cutoff fills all but an `O(R/ell)` fraction of one fundamental cell; translation averaging
recovers its cubic mass with the correct sign. Choosing

```text
eta=ell^(-1/2),       R=ell^(3/4)
```

makes every low-frequency, localization, and seam error `O(ell^(-1/4))` or smaller. Consequently

```text
lim_(d->infinity) Phi_T(d)=C_R3/8,
M_T(d) <= (C_R3/8)^(1/4)d^(3/4)+C_L d^(5/8).
```

The `d^(5/8)` remainder is subleading but unbounded; it is not the `O(1)` defect required by the
exact lower-order inequality. Independent review found the theorem sound and reported a Low test
coupling omission: the low-frequency estimate, signed translation-average identity, and
consolidated seven-term error bound were not pinned literally. Main repair `e42ad14`, following
the initial theorem commit `eb96d84`, added those checks. The final SHA-256 values are

```text
0eab143ff77fb3acce5f8ee7ca829d42710b8b6e466472c6f0a86c859ce42e28  proof
3a5401ed848853e495847f1e6ffcd5723c022b81fa40d54f95926b044ed32847  test
```

The old seam architecture cannot reach bounded defect by parameter optimization. For its three
dominant errors

```text
x=eta^(1/2),       y=R/ell,       z=(R eta)^(-1),
```

one has `x^2 y z=ell^(-1)` and therefore

```text
x+y+z >= 2sqrt(2) ell^(-1/4).
```

The E0 [Leray-localization theorem](proofs/euclidean-bounded-defect-leray-localization.md) replaces
that architecture and proves, for every real mean-zero divergence-free `V in H2(T_ell^3)`,

```text
|S_T(V)|
 <= C_R3^(1/4)e_T(V)^(3/4)D_T(V)^(3/4)
    +B_* ell^(-3/2)e_T(V)^(3/2).
```

This is the sharp periodic lower-order inequality. On `T_L^3`, it gives the exact bounded cap
defect

```text
M_T(d)
 <= (C_R3/8)^(1/4)d^(3/4)+2^(-3/2)B_* L^(-3/2),

sup_d [M_T(d)-(C_R3/8)^(1/4)d^(3/4)] < infinity.
```

The constants in the converse are also exact: a nonnegative cap-defect bound `K_L` yields the
periodic lower-order coefficient `B_L=2^(3/2)K_L`, while an inequality with coefficient `B_L`
gives `K_L<=2^(-3/2)B_L`.

For a fixed compact window `chi_ell(y)=chi_0(y/ell)`, the proof projects the localized vorticity
by the Euclidean Leray projector and reconstructs its Biot--Savart velocity:

```text
f_z=chi_ell Omega(.+z),
Xi_z=P_R3 f_z,
W_z=curl(-Delta)^(-1)Xi_z.
```

Leray contraction and integration by parts give the exact dissipation correction

```text
Q_z=-integral chi_ell Delta chi_ell |Omega_z|^2.
```

Translation-space Young inequalities preserve the same cubic cutoff mass `m_3` in the leading
quadratic product and put the `Q_z` contribution at `O(ell^(-3/2)e^(3/2))`. In the averaged cubic
Fourier kernel, the zeroth term is exactly `m_3 S_T`; every first packet moment vanishes because
`integral (partial chi_0)chi_0^2=0`. The remaining multiplier is
`O(min(|k|,|l|,|m|)^(-2))`. Partitioning each triad by its least mode and using
`sum_(k!=0)|k|^(-4)<infinity` closes the cubic error in `ell2` without derivative loss. The proof
also checks the continuous zero-frequency region, `H2` Biot--Savart admissibility, and real compact
solenoidal density.

A pre-freeze conceptual audit found no theorem flaw and requested one harmless record tightening:
the density construction now explicitly preserves Hermitian symmetry and real approximants. Its
six focused tests passed. Independent frozen review of exact source commit `c614d44` returned no
actionable findings; its focused and adjacent gate reported `19 passed in 0.03s`, including all
seven new tests, with clean Ruff, strict mypy across `63` files, and diff checks. Main commit
`b2665e3` promotes that source. The promoted hashes are

```text
486e555085227b8a18334bbe6f9bcea045f45c482acc50a7d5d98db5cad4d718  proof
f8dc1f6b19805eafd870fb99d33bb808a179286980c27bdef271349db19d6b30  test
```

This closes the sharp scalar lower-order inequality and bounded defect. At commit `b2665e3` it did
not yet prove a Euclidean extremizer, rigidity of near-extremizers, a finite-cap maximizer, full
stationarity, trajectory control, regularity, or blowup. The later attainment theorem below closes
the first question and gives qualitative, but not quantitative, profile rigidity.

### Euclidean extremizer attainment and qualitative rigidity

Commit `0c02a20` proves that the Euclidean sharp constant is attained in the natural homogeneous
velocity class. In vorticity variables,

```text
X_sigma={Omega in H1(R3;R3): div Omega=0},
W=curl(-Delta)^(-1)Omega.
```

Amplitude and critical dilation normalize a maximizing sequence by

```text
||Omega_n||_2^2=1,       ||grad Omega_n||_2^2=1,
S(Omega_n)->C_R3^(1/4)2^(-3/4).
```

The only imported input is Okumura's inhomogeneous `H1` profile decomposition, pinned by URL,
version, source lines, and verified TeX hash in the [primary-source index](sources/README.md). Its
`L3`-small remainder is exactly subcritical in dimension three. The repository proof separately
derives solenoidal vector-profile extraction, Biot--Savart trilinear decoupling, and the strict
profile inequality

```text
sum_j e_j^(3/4)D_j^(3/4)
 <=(sum_j e_j^(3/2))^(1/2)(sum_j D_j^(3/2))^(1/2)
 <=(sum_j e_j)^(3/4)(sum_j D_j)^(3/4).
```

Two nonzero profiles make the chain strict. Equality at the sharp value therefore leaves one
profile consuming both quadratic norms, so after translation

```text
Omega_n -> Omega_*       strongly in H1(R3).
```

Before normalization this is compactness modulo amplitude, translation, and critical scaling.
It gives a non-explicit qualitative deficit modulus to the normalized optimizer set, not the
quadratic stability constant needed for dynamics.

The optimizer satisfies the exact Euler--Lagrange equation

```text
P F(Omega_*)=(3s_*/2)(1-Delta)Omega_*,

F(Omega)
 =(Omega dot grad)W+(grad W)^T Omega
  -curl(-Delta)^(-1)[(Omega dot grad)Omega].
```

This is derived from the unconstrained derivative of the sharp quotient, avoiding unjustified
differentiation of the dilation group at `H1` regularity. The equation makes `Omega_*hat` bounded
at zero and proves that the selected extremizing velocity is in inhomogeneous `H2`. Compactness
still cannot be strengthened to the full velocity `H2` norm: a diffuse velocity packet retains
fixed `L2` mass while its vorticity vanishes in `H1`.

Independent hostile review found and repaired the initial dilation-generator regularity gap, then
returned no actionable findings. The adjacent Euclidean gate passed `25 passed in 0.02s`; Ruff was
clean, strict mypy succeeded across `65` files, and whitespace checks were clean. The frozen hashes
are

```text
a0dcb7ffe468d96e63aeef05fbe03395b8bd52abd3ddd6116e4ab3b62dcedb54  proof
8633f50472aad2c7fa2205229896d7d6592c462b0247fffd7de0dd7257393695  test
547ddce5c1fc417661367c77b52cb40cf9b67d9c68a60fcc02407ae9eda792ba  source index
```

### Vanishing saturation and the state-only dynamics obstruction

Commit `2fae5b9` identifies the exact scale mismatch at a sublinear Osgood barrier. On positive
production intervals,

```text
theta=[nu^2/(gamma L)]A/E.
```

Thus along any high-enstrophy first-contact sequence `A=Cg(E)` with `g(E)/E->0`, one has
`theta->0`. The bounded defect makes the simultaneous ultraviolet escape quantitative. For
`u=sqrt(2E)v`, `e(v)=1/2`, and `d=D(v)`,

```text
d >= [(A sqrt(2E)/(4Lnu)-b)/a]^(4/3).
```

The first-contact sequence therefore also has `d->infinity`. A hypothetical super-Osgood spike
sequence has `d->infinity` as well, although its saturation need not vanish.

At the fixed-ray optimum, the material observable sees only one projection of the full residual:

```text
rho=(R/E)[Q/R^2-1],

r(v)^2
 =rho^2/||v_t||_E^2
  +||g_v-[rho/||v_t||_E^2]v_t||_E^2.
```

Small `rho` gives no upper bound on `r(v)` without controlling the orthogonal term. Commit
`ab64769` sharpens this into an exact [state-only no-go](proofs/dynamical-alignment-state-no-go.md).
For a differentiable cap envelope, its maximizer obeys

```text
(s/4)R_v=(M'(d)-3s/(4d))(DD-2dDe),
```

with a necessary zero-mismatch case split before taking the dual norm. Bounded value defect does
not pin the derivative mismatch; an explicit increasing oscillatory scalar envelope proves that
information limitation.

More decisively, two disjoint compact copies with amplitudes `1` and `2` give the exact direction

```text
D log Theta(W)[h]=-16/15.
```

Critically concentrate this shape in one torus chart and multiply its amplitude by
`c_lambda=lambda^beta`, `1/2<beta<3/2`. The resulting smooth periodic initial data satisfy

```text
D(v_lambda)->infinity,
theta_lambda->0,
r(v_lambda)>=delta>0,
limsup A_lambda/g(E_lambda)=infinity
```

for every positive nondecreasing Osgood control `g`. Each datum launches a smooth local
Navier--Stokes solution, but the family is not one trajectory. It rules out the state-only
implication from large `A` and the displayed sharp-inequality data to small full residual; it does
not rule out a history-dependent alignment or exit theorem.

The dynamics packet's first review found and repaired a zero-times-infinity error in the residual
norm and narrowed one overbroad scope sentence. Final independent review returned no actionable
findings. Its focused-plus-adjacent gate passed `62 passed in 0.03s`; Ruff, strict mypy across `66`
files, and whitespace checks were clean. The final hashes are

```text
7ecc68b0d31e2dd499a4dbcd900dae6c49fce91e39f2bd942305b58f212489b5  proof
7dc71672ddfaadc9fcc5c237c07d1ccbbbec61c24882dc14b4e6f2d8893cc8f0  test
```

### Log-enstrophy history-action limitation

Commit `1e0737c` proves that merely integrating the known material identity does not repair the
state-only obstruction. On every positive-production interval, use the exact clock

```text
sigma=log(E/E_0),
d sigma/dt=A E/(L nu),
-dK/d sigma=2L nu^2/A.
```

Large efficiency therefore makes an order-one interval of log-enstrophy time cheap in kinetic
energy. The normalized shape identity observes only

```text
partial_sigma log Theta(v)=D log Theta(v)[v_sigma],
```

while the full residual norm contains an orthogonal Pythagorean term. Endpoint integration gives
a lower bound on residual-speed action, not an upper bound on the residual or the action.

The proof makes the information gap exact. For `1/2<alpha<1`, the scalar history

```text
E=M(T-t)^(-alpha),
A=C_A E^((1-alpha)/alpha),
theta=C_theta E^((1-alpha)/alpha-1)
```

satisfies the energy equality and cubic estimate after choosing `M`, has finite kinetic loss and
finite `integral A dt`, but infinite log-enstrophy time and permanent eventual violation of every
logarithmic barrier. An abstract three-dimensional Hilbert decoration keeps `Theta` constant
along a rotating shape path while placing an arbitrary residual floor entirely orthogonal to the
material direction. Its residual action is infinite although the exact sigma-clock energy cost is
finite. This is an information countermodel, not a Navier--Stokes trajectory.

The same note proves that the two-copy concentrated state family has the fixed quotient gap

```text
J(W)/J_* <= 9/5^(3/2) < 1,
```

so Euclidean near-extremizer compactness cannot receive arbitrary dangerous states without a new
dynamical near-maximization theorem. Independent review found no mathematical defect and prompted
stronger direct tests of the Pythagorean decomposition, strict ray inversion, infinite action,
and finite sigma energy cost. The final adjacent gate passed `53 passed in 0.03s`; Ruff, strict
mypy, and diff checks were clean. Frozen hashes are

```text
294568141be40e579a926fecfc26ee08e61a8bcee6eb45c85e8f9dbfed51da18  proof
087661924f674cfb992aa689ee66dc01fa8085cd2bc13ebe46954adcc7746b08  test
```

### Autonomous shape--ray dynamics and endpoint desingularization

Commit `81beb3a` rewrites an actual smooth periodic Navier--Stokes solution on every
positive-enstrophy-production interval as an autonomous normalized system. With

```text
c=sqrt(2E),       v=u/c,       sigma=log(E/E_0),
S=(v,N(v))_E,     D=(v,Lambda v)_E,
x=3cS/(4nuD)>3/4,
Y=N/(2S)-v/2,     Z=N/S-Lambda v/D,
```

the exact equations are

```text
v_sigma=Y+3Z/[2(4x-3)],
x_sigma/x=1/2+DH[Y]+3DH[Z]/[2(4x-3)],
A=3LS^2(4x-3)/(4Dx^2),       H=log(S/D).
```

The normalized kinetic energy obeys the strict PDE identity

```text
K(v)_sigma=-K(v)-3/[2D(v)(4x-3)],
```

and its integrating-factor form supplies a weighted inverse-threshold budget. Independently of
the ray coordinate, energy dissipation and Fourier interpolation show that every hypothetical
finite-time maximal-strong breakdown must satisfy

```text
K(v(t))->0,       D(v(t))->infinity.
```

The singularity at `x=3/4` belongs to the log-enstrophy clock, not to the physical PDE. Put
`y=4x-3`, `B=DH[Y]`, `C=DH[Z]`, and use the nonsingular palinstrophy clock
`d tau/dt=2nuD/3`. Then

```text
v_tau=yY+3Z/2,
y_tau=(y+3){y(1/2+B)+3C/2},
K_tau=-yK-3/(2D).
```

These equations remain valid at the threshold `E'=0`, where

```text
E''=nu^2 c^2D^2 C.
```

The reciprocal coordinate `r=1/x` similarly compactifies the large-ray endpoint. The first
review caught an overstatement about a fixed Sobolev-domain vector field and a missing
maximal-strong qualifier. The second caught an invalid use of the singular `sigma` clock at
`E'=0` and a missing smooth-lifespan alternative in the exit statement. Both were repaired;
final independent review returned no actionable findings. The frozen proof and test hashes are

```text
9c6966cdb775df8df1e5f19fa822b60add99c1d73f1a7b31c45520b1a5814fe8  proof
25b8ae4bcd1281313181c666a53d0e810b282387079c5cf35f5e30e50544184f  test
```

### Exact observability limitations

Three promoted packets determine how much of the missing residual can be recovered from the
known scalar and instantaneous directional data.

Commit `5de34c1` derives the genuine normalized Navier--Stokes identities

```text
v_sigma=(cP-nuZ)/(2a),
k_sigma=-k-Lnu^2/(AE),
d_sigma=[c(P,Z)-nu||Z||_E^2]/a,
||v_sigma||_E^2=||cP-nuZ||_E^2/(4a^2),
```

then constructs a curve of actual smooth periodic rank-three states satisfying every current
scalar balance, the cubic estimate, the normalized kinetic identity, zero observed residual
projection, and infinite residual-speed action. The curve is not one Navier--Stokes trajectory;
it proves that these scalar data alone cannot provide the missing full-vector estimate.

Commit `bbef543` gives the exact material-jet hierarchy on an abstract Hilbert sphere,

```text
d^n f/dsigma^n
 =sum_(k=0)^(n-1) binom(n-1,k) (nabla_sigma^k df)[nabla_sigma^(n-k-1)v_sigma].
```

It shows why even a spanning collection of material directions does not recover `df`: the
covector jets can cancel the residual evaluations. An exact `S^2` model has a full two-vector
tangent frame, every raw scalar jet zero, and an arbitrary nonzero residual. Review caught that
`log Theta` is not `C^m` on the bare `H1` enstrophy sphere; the final note is an abstract theorem
and states the stronger-manifold or dual-extension hypotheses needed for a Navier--Stokes use.

Commit `42c20df` splits the full sharp-quotient residual relative to the two intrinsic directions
`Y,Z`. If `h=grad_E^T H`, `g=grad_E^T log Theta`, `G=Gram(Y,Z)`, and
`p=(B,C)`, then

```text
g=4h+4Y-2Z,
||g||_E^2=(4p+G(4,-2))^T G^dagger (4p+G(4,-2))
          +16||P_(span{Y,Z})^perp h||_E^2.
```

An exact algebraic `S^3` model keeps `B=-1` and `C=1/2` fixed while making the invisible
orthogonal term arbitrary. This model is deliberately not the Navier--Stokes nonlinearity; its
role is to isolate the precise full-vector quantity a PDE estimate must control.

The independently reviewed hashes for these three packets are

```text
d916c3a67b89071f7fa8d91f07c30977e650b83acc50000c8c05b87281c308e4  kinematic proof
11e1a0a260d23866b2ef30ddeffb361c48369864b826f8882410da9712c47509  kinematic test
82bb0d3604f9bc1b8cd42f8eef5048d3c66d20448fb9110d3351bea79981e891  material-jet proof
ee1954776717d2168ba5779a2b7368899ad9d0c0f74b45d749e6ce8794ff6107  material-jet test
d84a8753dce50d6a44de67b16fb70f7661b1edda96c63ceab95d7551cfec835a  two-direction proof
93503f4cabe4d405b262b332ee367e3bbbc7119585fa9a679fe3d0d69b3acbeb  two-direction test
```

### Exact finite dynamic-frame and threshold-sign obstructions

Commits `f594625` and `1f0433d` test a more PDE-specific idea: generate the frozen quotient
Krylov frame

```text
H_0=P X(v),       H_(j+1)=P DX_v[H_j],
```

where `P` removes amplitude and translation gauges. A rank-three rational four-representative
field has normalized-Parseval invariants `(e,S,D)=(84,2,652)`. Its complete residual is outside
every prefix of the first six exact directions: all six augmented Gram determinants are positive.
The complete determinant packet has digest

```text
ebef2812cd39e542a4d3ccd126256d5660424134846f2fb5b836e73669a9221b.
```

The dilation `U_n v=n^(-1)v(nx)` transports this obstruction to arbitrarily large finite
bandwidth. Numerical retained-support checks at two resolutions leave residual fractions
`0.712500365391` and `0.717566232365`. Hostile review corrected the complete-domain count to 17
positive representatives, distinguished it from the 13-representative nonzero residual support,
and reconciled normalized and volume-integrated Parseval conventions. Final review independently
replayed the derivative, support, Gram, dilation, and sixteen-seed checks and returned clean.

Commit `e2bb7aa` then closes the most tempting threshold shortcut. For one exact smooth
rank-three Hermitian family, the threshold-crossing scalar is

```text
C(v_delta)=(x+102)P(x)/[10(x+174)^2],       x=delta^2,
P(x)=265x^3+92184x^2+8010532x-1100976.
```

The polynomial is strictly increasing for `x>=0`, yet

```text
C(v_(1/3))=-140541283229/1988946090<0,
C(v_(1/2))= 23752695041/77729440>0.
```

Exact `Fraction` convolution retains all 24 nonlinear modes. An independent alternate
`-P((u dot grad)u)` reconstruction verified the sign convention, all pair sums, homogeneity, and
the direct derivative `DH[Z]`. Consequently the threshold vector field is neither universally
inward nor universally outward, even inside one genuinely three-dimensional finite Fourier
family. This is a statewise sign theorem, not a trajectory or regularity result. The final hashes
are

```text
9d505f977a0049320c8d46ac3b0026a059c6f62e2f2e0d8466817646ae496d2d  frame proof
0294b16adb3face60522aa23765b86b37a5fc07dafec853d6f104368e2c8d55b  frame source
c8ea122bab56c923376b9a078367f14ff6e3bd07fd5a1adfbfed865350988205  frame test
a8d62b30f31ffbcaeb67e3a5d61d845425f3edeae192ba43adc27e2cb1f90c04  sign proof
7baf7452beb0ed78577e5f7d84b13c0efeb2f0e7fb31904cfeadd4b40df94a55  sign test
```

### Exact local threshold crossings and tangential entry

Commit `aa0b317` turns the statewise sign family into actual local trajectory theorems. For the
unnormalized shape `w_delta`, `x=delta^2`, and viscosity `nu>0`, the exact amplitude

```text
a_delta=nu(x+174)/2
```

makes `E'(0)=0`. Complete convolution gives

```text
delta=1/3:
E''(0)=-[375514227437099/1180980]nu^4V<0,

delta=1/2:
E''(0)= [28213381479641/20480]nu^4V>0.
```

The corresponding forward smooth Navier--Stokes solutions immediately enter negative and
positive enstrophy production, respectively. Small positive-production amplitude perturbations
of the first datum cross downward through the threshold; small negative-production perturbations
of the second cross upward. These use only forward local well-posedness, never a backwards
parabolic solution.

There is also an exact nontransverse threshold datum. With `J_C=DC[Z]`, the threshold jets are

```text
y_tau=9C/2,
y_tautau=(27/4)C^2+(27/2)C(1/2+B)+(27/4)J_C.
```

On the same family,

```text
J_C(v_delta)=Q(x)/[150(x+174)^4],
```

where `Q` is an exact degree-eight polynomial reconstructed by unrestricted `Fraction`
convolution. The unique root `x_*` of the earlier crossing polynomial lies in `(1/9,1/4)`.
Strict concavity of `Q` and positive exact endpoint values prove `J_C(x_*)>0`; hence the exact
algebraic threshold datum satisfies

```text
y(0)=y_tau(0)=0,       y_tautau(0)>0.
```

Its actual forward solution enters positive production quadratically. Integer Navier--Stokes
dilation preserves the complete path in palinstrophy time while scaling normalized kinetic change
by `n^(-2)`. Thus the endpoint identities alone cannot assign a positive scale-independent
normalized kinetic toll to local threshold departure. The theorem does not control later
recrossing or a global trajectory. Frozen hashes are

```text
4f4124773aa88b61be164250295bb8e78570e6aada91098f8cb36e397162874a  proof
b5c7361e94fa7568c5e99bf21323676bcc6a499937bbed90487f7899684c1ae5  test
```

### Scalar endpoint cancellation no-go

Commit `d0e0556` classifies all `C1` first-derivative functionals
`F=Phi(K,D,y,H)` that algebraically cancel the unclosed material scalar in the palinstrophy-clock
system. The exact chain rule is

```text
F_tau
 =Phi_K[-yK-3/(2D)]+D Phi_D(q,V)
  +[Phi_H+(y+3)Phi_y]H_tau+[y(y+3)/2]Phi_y.
```

Cancellation of `B,C` is equivalent to

```text
Phi_H+(y+3)Phi_y=0.
```

Its complete characteristic invariant on `y>-3` is

```text
J=log(y+3)-H=log(3c/nu),
```

so `Phi=Psi(K,D,J)`. If every remaining unclosed shape-direction coefficient must also cancel
without adding a new PDE relation, then formally `Psi_D=0`; the survivors are `Psi(K,J)`.
The natural `K exp(2J)=9K(u)/nu^2` is only physical energy. The proof explicitly does not assert
that actual PDE values are freely independent at fixed scalar data or rule out a new
Navier--Stokes inequality for a special `D`-dependent functional.

Two exact statewise certificates sharpen the classification. The endpoint derivative
`D log D[Z]` takes the values

```text
-13104/26569,       3378244/2455489,
```

on two smooth rational rank-three states, so every weight `D^alpha exp(-pJ)` with `alpha!=0` has
both endpoint derivative signs. At the rational dynamic-frame witness,

```text
det Gram(Y_bar,Z_bar,g_w)
 =7203324519796608/664225>0,

||P_(span{Y_bar,Z_bar})^perp g_w||_E^2
 =24306650604/35895775>0.
```

This is an actual Navier--Stokes-admissible Fourier state, not the preceding abstract `S^3`
model. Hostile review found and repaired an omitted normalization bridge
`g_w=lambda^(-1)g_v`, `Y_bar=lambda Y(v)`, `Z_bar=lambda Z(v)`, then returned clean. The packet
is instantaneous and supplies no residual-action bound. Frozen hashes are

```text
01fcf1eadd127cc4297770d8bb5b2d3a12965fecc4c151c714f972a45d538b74  proof
f0a7cb288ebcd719f7805fd401e2c34dfaf1035e9a2de85d6037dae68039f2c9  test
```

### Moving shape-gradient evolution and the exact orthogonal-energy frontier

Commit `2b1e024` derives the full covariant evolution of

```text
h=grad_E^T log(S/D),       g=grad_E^T log Theta
```

on the normalized enstrophy sphere. If `s=grad_E S`, `H_S=Ds`, and

```text
K_S=H_S[Lambda v]-Lambda s,
```

then the last identity is stated first in the weak form

```text
(xi,K_S)_E=D^2S(v)[xi,Lambda v]-DS(v)[Lambda xi].
```

This avoids claiming a strong Riesz representative on the bare `H1` sphere. For smooth fields,
put `ell=Lambda v-Dv`, `kappa=3/(2D)`, and

```text
C_H=nabla_ell h-P_v Lambda h.
```

The exact nonsingular moving-gradient equation is

```text
nabla_tau h+kappa P_v Lambda h
 =(y+3)nabla_Y h-kappa C_H.
```

Its full energy law contains the genuine favorable form
`(h,Lambda h)_E=||Lambda h||_2^2`, but the defect has the same ultraviolet weight. On every
constant-rank stratum of `W=span{Y,Z}`, writing `h=h_W+h_perp` gives the complete identity

```text
(1/2)d||h_perp||_E^2/dtau
 =-[3/(2D)]||Lambda^(1/2)h_perp||_E^2
   -[3/(2D)](h_perp,Lambda h_W)_E
   +{y/2+3DS[Lambda v]/(2DS)}||h_perp||_E^2
   +((y+3)/(2S))(h_perp,J_v)_E
   -(3/(2DS))(h_perp,K_S)_E
   -(h_perp,(nabla_tau L)alpha)_E.
```

Thus diffusion, cross-frame coupling, Euler curvature, the stretching commutator, scalar
normalization, and frame rotation must all be retained. Passing to the translation quotient adds
the exact projector-connection term

```text
R_v(nabla_(V_tau)Pi_v)Pi_vF_i;
```

the proof states both the translation-orbit and projected-frame constant-rank hypotheses.

An exact two-parameter algebraic family on `S^3` then holds `N(e_0)`, `DN(e_0)`, `Y,Z`, their
first moving frame derivatives, `B,C`, and `H_tau` fixed while varying the first unseen jet
`D^2S`. With fixed rational `R!=0` and arbitrary rational `M`, it has

```text
h_perp=R e_3,
(1/2)d||h_perp||^2/dtau=R(9R/4+3M/2).
```

The first draft had `h_perp=0` and therefore obstructed only the full vector evolution. Hostile
review rejected that overclaim. The repaired family above makes the orthogonal energy derivative
arbitrary while its stated first-frame data remain fixed. It is an algebraic homogeneous
quadratic countermodel, not a Navier--Stokes field. Frozen hashes are

```text
f5043d1285d24d99915a539ee2f441e94d51054ace5b8f1a084363ddb4fabc52  proof
5bb2bc08fddb58c1125bee49eb23d86808d72f3d999510f84d17b980ff34bdf0  test
```

### Exact Fourier obstruction to naive commutator absorption

Commits `d5a5e75` and `af58c7c` test the complete defect `C_H`, rather than the cubic commutator
`K_S` alone, on actual smooth periodic divergence-free fields. The adverse witness has four
positive antipodal representatives, Fourier rank three, and exact unnormalized invariants

```text
||w||_E^2=144,       S(w)=8,       D(w)=152,
||Lambda w||_E^2=168,       DS(w)[Lambda w]=32.
```

For `v=w/12`, unrestricted `Fraction` convolution reconstructs every weak action on all 68 real
transverse directions in the complete signed domain `K union (K+K)`. The proof closes modes
outside that domain by the exact triad condition. The signed support counts of
`(grad_E S,K_S,h,C_H)` are `(24,8,26,26)`, and the contractions are

```text
||Lambda h||_2^2=34489603/6498,
(h,C_H)_E=-4041913613/617310,

(h,C_H)_E/||Lambda h||_2^2
 =-4041913613/3276512285<-1,

||Lambda h||_2^2+(h,C_H)_E
 =-42522296/34295<0.
```

Therefore the complete viscous part of the raw `h`-energy law can reverse sign. No universal
estimate

```text
(h,C_H)_E>=-theta||Lambda h||_2^2,       theta<=1,
```

holds on every smooth normalized positive-stretching rank-three state. Integer dilation preserves
the ratio and multiplies the adverse gap by `n^2`; consequently no fixed lower-order remainder
`C||h||_E^2` repairs such an estimate. A second exact four-representative rank-three field gives

```text
(h,C_H)_E/||Lambda h||_2^2
 =3140697811/12878393121>0,
```

so the complete pairing is sign-indefinite.

At the adverse state, `det Gram(Y,Z)=3285/38` and the exact statewise split has

```text
||P_(span{Y,Z})^perp h||_E^2=742698/1387>0.
```

At `y=0`, the reversed viscous contribution is positive, but

```text
Hess H[Y,h]=-701937066006/171475,
(h,nabla_tau h)_E=-40004672252382/3258025<0.
```

Direct differentiation along `3Z/2` gives the same total. Thus the Euler Hessian overwhelms the
reversed viscous pair at this datum; the certificate does not claim total gradient growth.

Independent reconstruction reproduced the two fields, 17 complete positive representatives, 68
weak equations, every invariant and support count, direct-versus-expanded `C_H`, both rational
ratios, the statewise `W` split, the complete threshold derivative, and `n=3` dilation. This is a
pointwise no-go for raw full-gradient principal-plus-defect absorption. It does not establish a
`K_S`-only obstruction, control the moving `P_(span{Y,Z})^perp h`, or rule out coupled modified
energies, moving-frame cancellation, or spacetime estimates. Frozen hashes are

```text
fac1d7e4695523d931a46be7404f8736c67d3409507816bf8f4d24cc2f519ec8  proof
9336265c46ae4c888c6f4260a5d021cef6510acf6bde61f3acb1ba4b3b149264  test
```

### Exact sign obstruction for the complete moving normal residual

The [moving normal-residual certificate](proofs/moving-normal-residual-sign-obstruction.md)
tests the coupled quantity left open by the raw-gradient obstruction. On a constant-rank stratum
of `W=span{Y,Z}`, write

```text
L(a,b)=aY+bZ,       G=L*L,
alpha=G^(-1)L*h,
h_perp=h-L alpha.
```

For any tangent velocity `V`, exact differentiation of the moving projector gives

```text
R_V:=(1/2)V||h_perp||_E^2
 =(h_perp,nabla_Vh-(nabla_VL)alpha)_E.                    (A)
```

The coefficient derivative disappears only after pairing with `h_perp`; both frame-rotation
terms in `(nabla_VL)alpha` remain. Along the normalized Navier--Stokes velocity

```text
V_tau=yY+3Z/2,
```

the statewise rate is affine:

```text
R_v(y)=A_v y+B_v.                                        (B)
```

The earlier adverse-commutator field gives the exact threshold value

```text
R_(v_-)(0)=-2579207330830482/913790275<0.
```

A newly found six-representative rational rank-three field has unnormalized invariants

```text
||w_+||_E^2=5776=76^2,       S(w_+)=312,       D(w_+)=28300.
```

For `v_+=w_+/76`, the complete projection data are

```text
det Gram(Y,Z)=9012794877717/33837602500,

||h_perp||_E^2
 =13148209178917139618624639/349434746891794985850,

R_(v_+)(0)
 =6591303944635969996254677302189477895271698775413
  /8949912919165809278273789368396291417500
 >0.
```

More strongly, the slope in (B) is positive while

```text
R_(v_+)(-3)
 =-94493386887605186481826048209221022928111
  /1604789836680259867002651850169677500
 <0.
```

The unique rational zero `y_*` lies strictly in `(-3,0)`. The physical value

```text
y=-29999/10000
```

lies in `(-3,y_*)` and gives an exact negative rate, whereas `y=0` gives the positive rate above.
For every viscosity `nu>0`, the amplitude

```text
c=nu D(y+3)/(3S)>0
```

turns either point into a smooth physical initial datum on the same normalized shape ray. Since
`d tau/dt=2nuD/3>0`, the signs are also the actual physical-time signs. Continuity yields only a
datum-dependent short interval with the same strict direction; there is no uniform or macroscopic
persistence theorem.

Hostile review found and repaired a material support defect in the first certificate draft. The
gradient `h` itself is supported through `K union (K+K)`, but `nabla_Vh` with
`V in span{Y,Z}` reaches the direction-dependent domain

```text
K union supp(V) union (K+supp(V)) subset 3K.
```

The final exact regression reconstructs 164 and 320 real Hessian directions for the four- and
six-representative witnesses. The corresponding full derivatives have 80 and 156 signed nonzero
modes; 48 and 100 of them lie outside the earlier domain. Their pairings with `h_perp` vanish
exactly, so every scalar rate above survives, but the proof now verifies the full field identity
rather than relying on that cancellation silently. Direct differentiation of `G`, `alpha`, and
the projector agrees fieldwise with (A).

Integer critical dilation preserves `G`, `alpha`, `h_perp`, `A_v`, `B_v`, `y_*`, and the complete
rate. Thus the same-ray sign obstruction persists at arbitrary finite Fourier frequency. It rules
out a universal pointwise Lyapunov sign for the complete moving normal residual. It does not rule
out weighted, averaged, nonlocal, history-dependent, or higher-frame spacetime estimates.

The final proof and executable hashes are

```text
31083ed9a5492a255059f2a0fc0734b48964ba36a67b2da4ad1d941c0b6996b4  proof
c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a  test
```

### Translation-quotient Lie-bracket observability

The [Lie-bracket endpoint theorem](proofs/lie-bracket-endpoint-observability.md) begins from the
exact one-form identity

```text
B=dH(Y),       C=dH(Z),

Y(C)-Z(B)=dH([Y,Z]).                                     (C)
```

The Hessian cancels by symmetry. Recursively, if `b_X=dH(X)`, then

```text
b_[X,U]=X(b_U)-U(b_X).
```

For any finite Lie frame `F_1,...,F_m`, with column map `L`, Gram matrix `G=L*L`, and observations
`b_i=dH(F_i)`, the exact statewise projection is

```text
P_Fh=L G^dagger b,
||P_Fh||_E^2=b^T G^dagger b.                              (D)
```

This turns the endpoint scalars into a finite-dimensional observability theorem whenever the Lie
flag spans. It is statewise: it does not yet give a cutoff-uniform lower frame bound or a bound
along one target trajectory.

The first new normal direction has a concrete PDE form. Let

```text
p=N-Sv,       ell=Lambda v-Dv,
Y=p/(2S),     Z=p/S-ell/D.
```

After removing the sphere radial direction, translations, and the horizontal endpoint plane,
the exact projector `Q_v` satisfies

```text
Q_v[Y,Z]
 =[1/(2SD)]Q_v{DN_v[Lambda v]-Lambda N(v)}.               (E)
```

Thus the first hidden direction is the normal Euler--Laplacian commutator. Equation (C) observes
its pairing with `h` without retaining the symmetric Hessian.

The independent-amplitude issue also has an exact physical resolution at one state. Choose two
positive amplitudes on the same normalized ray with `y_1!=y_2>-3`. Their genuine local smooth
Navier--Stokes solutions obey

```text
f_tau^(i)=y_iY(f)+(3/2)Z(f).
```

Solving this two-by-two system recovers `Y(f)` and `Z(f)`. In particular, the pair `y=0,1` gives

```text
dH([Y,Z])
 =C_tau^(1)-C_tau^(0)-(2/3)B_tau^(0).                    (F)
```

This is an amplitude-ensemble initial-rate theorem. The auxiliary amplitudes are different
solutions with different kinetic energies. Without a new uniform comparison estimate, (F) does
not transfer control back to one target trajectory.

Nested exact dual arithmetic constructs the quotient Lie flags through bracket depth three on
both rational Fourier witnesses. With `T_j=partial_jv`, the regression forms the exact translation
Gram matrix, horizontal projector, and every horizontally projected Hall word before computing a
rank or residual. The translation-orbit determinants are

```text
det Gamma_-=23/648>0,       det Gamma_+=387/31250>0.
```

The quotient ranks at maximum bracket depths zero, one, two, and three are

```text
adverse:     2,3,5,7,
comparator:  2,3,5,8.
```

The first bracket sees a nonzero part of the original residual at both fields, and every tested
quotient residual remains strictly positive. At depth three the exact squared residuals are

```text
adverse:
1692078098939498388009/6336758608753133545>0,

comparator:
113372716564268942864464400584482706268594417501861856
/17419689364767728778743405613630644519864546507513
>0.
```

All quotient ranks, Gram entries, observations, and residual norms are invariant under integer
critical dilation. The flag is therefore materially better than `span{Y,Z}`, but low-depth
incompleteness persists at arbitrary finite bandwidth. No bracket of depth four is claimed in the
promoted packet.

Hostile review forced two substantive repairs: it rejected the initial ambient-only flag as a
translation-quotient certificate, and it required `Q_v` to be defined on ambient fields before
applying it to the raw commutator in (E). The final proof and executable hashes are

```text
74a94934b8723330b0916b36602b9c014cd1da5d12dcf3533dbdeb6d173f8be5  proof
78fc19ac56338c30d0303af35caf3029271abd55e865693050c321314d5666f8  test
```

### No monomial weight restores a moving-normal derivative sign

The [weighted normal-residual theorem](proofs/weighted-normal-residual-monomial-obstruction.md)
tests the first surviving modulation route at its full two-parameter scale-homogeneous level. For
arbitrary fixed real exponents, define

```text
J_(p,q)=S^p D^q ||h_perp||_E^2.
```

With the complete moving frame and threshold velocity retained, exact differentiation gives

```text
d_tau J_(p,q)
 =S^p D^q(C_0+pC_p+qC_q),

C_0=2(h_perp,h_tau-L_tau alpha)_E,
C_p=||h_perp||_E^2 S_tau/S,
C_q=||h_perp||_E^2 D_tau/D.
```

The positive prefactor reduces each state to one closed half-plane in the real `(p,q)` plane.
Five explicit smooth Hermitian transverse rank-three states give an exact infeasible system in
both orientations. For a universally nonnegative derivative, witnesses A and B require

```text
q<=3.41584...,
```

while C and B require `q>=38.1473...`. For a universally nonpositive derivative, the reversed D
and A inequalities require `q>=5.32840...`, while reversed D and E require `q<=-50.1733...`.
The executable certificate compares the full rational bounds by cross multiplication; the
decimals only identify their order. Therefore every real exponent pair has a positive derivative
at at least one certified state and a negative derivative at at least one.

The geometrically natural desingularization is already sign-indefinite:

```text
F=(1/2)S^2||h_perp||_E^2,

F_tau=124021795513/87723866400>0
```

at the existing four-representative adverse state, whereas a new five-representative state gives

```text
F_tau
 =-800498865674245757518778733880153631
   /21333078106102388793317265340453800
 <0.
```

The [exact regression](tests/test_weighted_normal_residual_monomial_obstruction.py) reconstructs
all seven literal Fourier fields. It uses the complete `K union supp(V) union (K+supp(V))`
directional domain through `3K`, retains every restored derivative mode, proves their residual
pairings vanish exactly, and checks the direct moving-projector identity as both a field and a
scalar. Integer dilation obeys

```text
J_(p,q)(U_n v)=n^(2q)J_(p,q)(v),
(J_(p,q))_tau(U_n v)=n^(2q)(J_(p,q))_tau(v),
```

so every sign obstruction persists at arbitrary finite bandwidth and only `q=0` is critical in
magnitude. Independent hostile review re-derived the scaling, inequalities, reversals, support,
and projector calculus without a blocker. The theorem commit and frozen hashes are

```text
00bcf74  weighted moving-normal monomial obstruction
6a43dbf559d3352817f647ae2608bdd36e118f6117b6790f4e73e5338b14c86d  proof
139018f3b5124cdfbfc33e109fc66c5e89d79576a7460cce33e5ebba81958d8d  test
```

This closes the fixed monomial-weight route, not every weight. A nonlinear local weight can have
state-dependent logarithmic slopes; averaged, history-dependent, and trajectory-dependent
functionals have still more freedom. The theorem is instantaneous and statewise. It proves no
macroscopic persistence, continuation criterion, blowup, global regularity, or Clay solution.

### Quantified robustness beyond exact monomials

The [nonlinear-weight robustness theorem](proofs/nonlinear-weight-log-gradient-robustness.md)
keeps the weight arbitrary and isolates exactly what its first jet can change. For every positive
`C^1` function `Phi(S,D)`, put

```text
a=partial_(log S) log Phi,
b=partial_(log D) log Phi,
e=||h_perp||_E^2.
```

On a local rank-two frame stratum, the complete moving-projector calculation gives

```text
(d_tau(Phi e))/Phi=C_0+aC_p+bC_q.                       (F)
```

Two exact positive Farkas combinations of the five preceding witnesses cancel the coefficient
vectors `(C_p,C_q)`. The `A,B,C` combination has a strictly negative constant margin; the
`D,A,E` combination has a strictly positive constant margin. Comparing each margin with the
weighted coefficient `l1` norm gives exact radii `delta_ABC<delta_DAE`, with

```text
delta_ABC
=180002803560193358467575701975823873475706323502252241375541089418162957896477464683265225452565821
 /15593074240384441530413751990051088436511323631555978324755908516577127824934971952837036074832885600
=0.01154376621218... .
```

If the pairwise `l-infinity` oscillation of the five logarithmic-gradient jets is strictly less
than `delta_ABC`, then (F) is negative at at least one of `A,B,C` and positive at at least one of
`D,A,E`. The common part of the gradient cancels, so its magnitude is unrestricted. This strictly
extends the monomial theorem to nonlinear weights with a quantified small variation of their
logarithmic gradient across the five invariant points.

The proof also establishes the exact boundary of this argument. The five `(S,D)` points are
distinct. Smooth disjoint bump interpolation can prescribe arbitrary first jets at finitely many
distinct logarithmic invariant points, so no integrability condition couples those values. A new
same-invariant fiber was then constructed by four fourth-root phase twists of one six-
representative field. All four states have

```text
(S,D)=(39/54872,7075/1444)
```

and distinct exact nonlinear and Gram data, but the common jet `(a,b)=(0,0)` makes all four
brackets positive while `(3,0)` makes all four negative. This genuine collision therefore has
nonempty half-plane intersections in both orientations; it cannot exclude arbitrary `C^1`
weights.

The [exact regression](tests/test_nonlinear_weight_log_gradient_robustness.py) reconstructs all
coefficient triples and Farkas cancellations, checks the full directional `3K` domain and moving
projector, asserts both exact radii, and rebuilds the four literal phase fields and their common
invariants. Hostile review caught and repaired one wording overclaim: log-gradient covariance is
sufficient, not necessary, for dilation to preserve a nonlinear weight's bracket. The final
theorem commit and hashes are

```text
c37ca86  nonlinear log-gradient robustness and collision boundary
b1a61203f8595915a4e3aed88445615c76e2924d442cdb0b62a2f6bcc0b51dd7  proof
3c046761e54951e70b502491542acd2eca15e6e084ee21080d7c50db166b8084  test
```

This theorem does not exclude every positive `C^1` weight. Such a result now requires an
infeasible same-invariant fiber, a finite-point accumulation that invokes continuity, or a closed
invariant-plane loop that contradicts the zero circulation of a gradient. It remains statewise
and proves no trajectory estimate, continuation, blowup, global regularity, or Clay solution.

### No positive local weight of `(S,D)` restores a universal sign

The [common-fiber theorem](proofs/arbitrary-local-weight-common-fiber-obstruction.md) closes the
entire positive `C^1` scalar-weight class that depends only on the current endpoint invariants.
Let `U` be any open subset of `(0,infinity)^2` containing the two certified invariant points, let
`Phi:U->(0,infinity)` be `C^1`, and write

```text
e=||h_perp||_E^2,
J_Phi=Phi(S,D)e,

(J_Phi)_tau/J_Phi=r_0+a r_S+b r_D,
r_0=e_tau/e,
r_S=S_tau/S,
r_D=D_tau/D,
a=partial_(log S)log Phi,
b=partial_(log D)log Phi.                              (G)
```

The reduction by the positive, state-dependent `e` is essential. The certificates cancel
`r_S,r_D`, not the raw weighted coefficients from the monomial theorem.

The first three explicit six-representative rank-three fields share raw invariants

```text
Q=13600, S=6052, D=63200,
```

and hence the one normalized invariant point

```text
(S,D)=(89/(4000 sqrt(34)),79/17).
```

At that point every `Phi` supplies the same jet `(a,b)`. The primitive positive multipliers

```text
(33538326186808901482,
 1265874795627238386,
 640829432921631107)
```

annihilate the exact weighted sums of both `r_S` and `r_D`, while their weighted `r_0` sum is
strictly negative. Therefore no jet can make all three derivatives nonnegative.

The second three fields share

```text
Q=13600, S=7176, D=63200,
(S,D)=(897/(34000 sqrt(34)),79/17).
```

The primitive positive multipliers

```text
(5940121349321696440,
 275454665038717247478,
 18551053361294880027)
```

again annihilate both exact jet coefficients, but now the weighted `r_0` sum is strictly positive.
No jet can make all three derivatives nonpositive. Combining the two fibers proves that every
such positive `C^1` weight has a negative derivative at at least one certified state and a
positive derivative at at least one certified state.

The [exact regression](tests/test_arbitrary_local_weight_common_fiber_obstruction.py) reconstructs
the six literal Fourier fields. Each has six occupied positive representatives, lattice rank
three, positive stretching, positive residual energy and a positive frame Gram determinant. The
full moving derivative uses `29/116` base representatives/directions and `77/308` directional
representatives/directions. Its 154 signed modes split as `58+96`, with no mode outside the
directional domain and exact zero pairing from the restored modes. Direct field and scalar
projector derivatives agree.

The witnesses came from a deterministic 338,000-state widening with 162,292 positive-production
states, 24,568 exact raw-stretching fibers, and five coefficient-cone candidates. All five were
exactified. Those counts are search provenance, not assumptions or an exhaustive classification
of Fourier space. Independent hostile reconstruction reproduced both fibers, both primitive
circuits, the signed margins, and the full support/projector identities. The theorem commit and
final hashes are

```text
3034350  arbitrary local `(S,D)` weight obstruction
6167b59a27aeffbd56dd6af9ce2020a49c3e6efd454241f575dc2cf38d3fd371  proof
b5f1b0e3d8498264e9348cecc9e201a4b7ca21591f60e1637678e79cc96e6973  test
```

This is an exact statewise obstruction for every positive `C^1` weight of the two current
invariants. It does not cover weights depending on additional state variables, nonlocal or
history-dependent functionals, or a dynamically growing frame. It proves no persistence along
one trajectory, spacetime estimate, continuation, blowup, global regularity, or Clay solution.

### One-target material-jet history observation

The [target-history theorem](proofs/target-history-material-jet-observability.md) makes a narrow
but genuine transition from endpoint comparisons to one actual normalized Navier--Stokes
trajectory. For the autonomous shape--amplitude system

```text
v_tau=V(v,y)=yY+3Z/2,
y_tau=(y+3){y(1/2+B)+3C/2},
```

the threshold `y=0` gives `V=3Z/2` and `y_tau=9C/2`. If `R_v` denotes the
translation-horizontal projector on the unit-enstrophy sphere, the first two base-horizontal
material jets of the raw physical vector field are

```text
V_1=R_vV,
V_2=R_v nabla_VV
   =R_v{(9/2)CY+(9/4)nabla_ZZ}.                          (H)
```

The order of operations in (H) is essential. The raw velocity is not translation-horizontal at
either witness. Differentiating the moving horizontal field instead gives

```text
R_v nabla_tau(R_vV)=R_v DV[(R_vV,y_tau)],
```

which is exactly different from `V_2`. The permanent exact regression independently
differentiates the translation map, its Gram matrix, the projection coefficients, the sphere
projection, and the final horizontal projection. Independent hostile review replayed this
identity fieldwise on both witnesses and found no actionable issue.

Let `Pi^S` be sphere parallel transport back to a base time `tau_0`, keep the base projector
`R_0` fixed, and set

```text
r(s)=Pi^S_(tau_0<-tau_0+s)V(tau_0+s),
q(s)=R_0r(s).
```

Then `q(0)=V_1` and `q'(0)=V_2`. The corrected scalar history is

```text
m_tilde(s)
 =H_tau(tau_0+s)
  -(integral_0^s Pi^S nabla_Vh dr,r(s))_E
 =(h(tau_0),q(s))_E.                                   (I)
```

The correction in (I) cannot be dropped: raw time derivatives contain Hessian and higher
covector jets. For the history Gramian `G_T=integral_0^T q(s) tensor q(s) ds`, restriction to
`X=span{V_1,V_2}` gives

```text
det_X G_T=det Gram(V_1,V_2) T^4/12+O(T^5).              (J)
```

Both Breakthrough-20 witnesses have a strictly positive exact determinant. For the adverse state,

```text
det Gram(V_1,V_2)=89842110124528155852/2997383,
||P_X^perp h||_E^2=11446083519540271/23479691726135.
```

For the opposite state,

```text
det Gram(V_1,V_2)
 =27374362437934976160330625/78005373952,
||P_X^perp h||_E^2
 =4139474415342434244092311085/394190819106263656708761.
```

Thus one target's own acceleration supplies a genuinely new quotient direction, but the positive
residuals prove that two material jets do not recover `h`. The exact support counts for velocity
and acceleration are `26/76` and `26/80`, with no leakage outside
`K union supp(V) union (K+supp(V))`. Critical integer dilation transports both jets and preserves
all displayed scalar certificates.

The theorem commit and frozen hashes are

```text
00eaaae  target-history material-jet observability
86672bd77fdc399dd929dcc9b3ed8b607780ff39b35db39aad9253fe92b1613c  proof
3782614dbb7e018b1457766701e645b2ed42e326fa0ceb679d700f218916adfa  test
```

This is only qualitative small-time coercivity on one certified two-dimensional space. A
single-vector history Gramian is trace class and cannot lower-bound the identity on an
infinite-dimensional tangent space. No uniform observation time, cutoff-independent lower frame
bound, high-frequency tail estimate, correction estimate, rank-stratum continuation, or PDE
continuation theorem is proved. It does not prove blowup or global regularity and does not solve
the Clay problem.

### Next proof targets

The next scale-free target is **Euclidean optimizer classification and quantitative deficit
rigidity**. Existence and qualitative compactness are now proved. What remains is a theorem that
converts

```text
C_R3^(1/4)e_R(W)^(3/4)D_R(W)^(3/4)-|S_R(W)|
```

into a quadratic distance from a classified optimizer manifold, modulo amplitude, translation,
critical scaling, and rotations. This requires identifying the full Hessian kernel and proving a
uniform transverse gap.

The trajectory target must use PDE information beyond the current scalar history identities and
beyond every fixed finite collection of frozen material directions. The new one-target theorem
proves that acceleration can add a genuine direction, but also exposes the exact missing terms:
a high-frequency tail estimate and uniform control of the covector-jet correction in (I). The
moving-gradient evolution is exact, the raw principal-plus-commutator absorption shortcut is
false, and the complete moving `P_(span{Y,Z})^perp h` energy itself has both signs on one physical
rank-three shape ray. A universal pointwise sign for that residual is therefore no longer a viable
target.

Two narrower routes survive. The first is a weight using additional state information, an
averaged/history-dependent functional, or a trajectory-dependent modulation energy that retains
the complete Euler, diffusion, commutator, normalization, frame, translation, and kinetic-budget
coupling. Every positive `C^1` weight of the current pair `(S,D)` is now excluded. The second is a
growing translation-quotient Lie frame. It must prove rank and a lower frame bound uniformly in
Galerkin cutoff and bracket depth, control derivative loss, and convert amplitude-ensemble
observations into a bound along one target solution. Either route must then integrate the endpoint
systems to prove global exit, overshoot, and re-entry control for both `x->3/4` and `x->infinity`.

A bounded exact search gives useful negative guidance for the first route. Across the full
338,000-state B23 pool, adjoining any one of `e=||h_perp||_E^2`, `B=dH(Y)`, `C=dH(Z)`, or
`det Gram(Y,Z)` separated every previously repeated `(S,D)` state; there was no augmented common
fiber. This is search provenance, not a theorem about all Fourier fields. The case `I=e` is also
structurally unsuitable for an unrestricted weight no-go because `I_tau=e r_0`, and choosing
`Phi=1/e` makes `Phi e` constant. The sharpest next scalar target is therefore `C`: at threshold
`H_tau=3C/2`, and an exact obstruction would require common `(S,D,C)` fibers with a positive
circuit cancelling `(r_S,r_D,C_tau)` while retaining an opposite `r_0` margin.

Universal sign, universal transversality, a fixed normalized kinetic crossing toll, four-scalar
cancellation, raw full-gradient commutator absorption, unweighted moving-normal monotonicity,
every fixed `S^pD^q` normal-residual weight, and every positive `C^1` local weight of `(S,D)` are
now all ruled out.

The finite-support residual-peeling problem remains open independently. The promoted
arbitrary-bandwidth seven-representative results now close the `t=0` disjoint-matching and
`SS/OS+off-plane-spare` normal forms. Planar spares, star/path, `t=1/2` spare-breaking, and the
`t=3` rank-raiser remain open, so these narrow theorems must not be confused with either a
complete arbitrary-seven theorem or the already promoted fixed-`B_2` seven-representative theorem.

Navier--Stokes global regularity and blowup remain unsolved. The autonomous system is an exact
reduction along smooth solutions, and the countercertificates rigorously eliminate several proof
routes, but none controls every smooth three-dimensional trajectory up to arbitrary time. None of
the finite-support, variational, endpoint, or observability results solves the Navier--Stokes
Millennium problem.

### Breakthrough-17 integrated endpoint replay

The theorem-and-documentation input checkpoint for this replay is
`131e7001bcd1f89077bbe00c103e281d1b45cf65`. Collection found exactly 476 tests across all 56
modules matching `tests/test_*.py`. The sorted manifest was run one module per pinned-venv pytest
process with eight concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 8 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The aggregate result is

```text
475 passed, 1 expected skip.
```

The skip is the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a replay of
that 15-minute, 13-GiB certificate. The longest modules reported

```text
arbitrary-six theorem:                  20 passed in 503.13s
SS/OS+off-plane-spare seven theorem:     7 passed in 527.77s
disjoint-matching seven theorem:          2 passed in 709.05s
```

The six new proof modules also passed together as `34 passed in 143.63s`. Repository-wide Ruff
was clean, strict mypy succeeded across 75 Python files, `git diff --check` was clean, and the
README structural audit found no issue. The seven-, eight-, nine-, and ten-representative native
verifiers rebuilt with

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and all four compilations exited zero. This verifies the committed identities, exact
countercertificates, and numerical retained-support regressions at this checkpoint. It does not
execute the opt-in exhaustive size-ten census again and does not change any truth boundary above.

### Previous integrated endpoint replay

The theorem-and-documentation input checkpoint is
`232900663c0cf4acfd9b46ea24c8ea5a9f594e8c`. Collection found exactly 484 tests across all 58
modules matching `tests/test_*.py`. Eight-way per-module replay returned

```text
483 passed, 1 expected skip.
```

Every process exited zero. The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census
and is not counted as a new execution of that 15-minute, 13-GiB certificate. The three longest
modules reported

```text
arbitrary-six theorem:                  20 passed in 498.50s
SS/OS+off-plane-spare seven theorem:     7 passed in 524.51s
disjoint-matching seven theorem:          2 passed in 677.58s
```

The two new theorem modules passed `8 passed` under hostile review, and the wider adjacent gate
passed `14 passed`. Repository Ruff was clean, strict mypy succeeded across 77 Python files,
`git diff --check` was clean, and the README structural audit found no issue. The seven-, eight-,
nine-, and ten-representative native verifiers again rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the new local trajectory, tangential-
entry, scalar-cancellation, endpoint-sign, and Gram certificates together with every prior
committed regression. It does not rerun the opt-in exhaustive size-ten census and does not prove a
global spacetime estimate or the Clay problem.

### Breakthrough-19 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`0931556fcb7f80121b502357691fa388c15f4385`. Collection found exactly 498 tests across
all 60 modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran
with twelve concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 12 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The aggregate result is

```text
497 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that 15-minute, 13-GiB certificate. The three longest modules reported

```text
arbitrary-six theorem:                  20 passed in 511.85s
SS/OS+off-plane-spare seven theorem:     7 passed in 539.24s
disjoint-matching seven theorem:          2 passed in 721.72s
```

The two new theorem modules passed `14 passed`, and the wider documentation-adjacent gate passed
`71 passed`. Repository Ruff was clean, strict mypy succeeded across 79 Python files,
`git diff --check` was clean, and the README structural/local-target audit found no issue after a
typographic false-link repair. The seven-, eight-, nine-, and ten-representative native verifiers
all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the moving-gradient identities,
constant-rank frame and translation connections, repaired algebraic orthogonal-energy no-go,
complete Fourier commutator sign reversal, opposite-sign comparator, threshold cancellation, and
dilation obstruction together with every prior committed regression. It does not rerun the
opt-in exhaustive size-ten census, prove a coupled moving-`h_perp` estimate, control a global
trajectory, or solve the Clay problem.

### Breakthrough-20 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`d0346817ad8334b499ca23c09f8a1124137ba8d0`. Collection found exactly 510 tests across all 62
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
509 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that 15-minute, 13-GiB certificate. The longest modules reported under concurrent
load were

```text
disjoint-matching seven theorem:          2 passed in 708.55s
SS/OS+off-plane-spare seven theorem:       7 passed in 565.67s
arbitrary-six theorem:                    20 passed in 527.88s
translation-quotient Lie theorem:          8 passed in 493.78s
moving normal-residual sign theorem:       4 passed in 328.59s
```

Repository-wide Ruff was clean, strict mypy succeeded across 81 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the full direction-dependent `3K`
moving-projector derivative, same-ray sign reversal at two positive amplitudes, exact translation
quotient, amplitude polarization, and Hall flags through bracket depth three together with every
prior committed regression. It does not execute the opt-in exhaustive size-ten census, prove
uniform Lie-frame completeness or a cutoff-independent lower frame bound, turn an amplitude
ensemble into control of one target trajectory, establish a spacetime residual estimate, or
solve the Clay problem. The annotated Breakthrough-20 tag resolves to this documented seal.

### Breakthrough-21 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`ef4459202d9b4dc1501071439026b2d4dd63468d`. Collection found exactly 515 tests across all 63
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
514 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that 15-minute, 13-GiB certificate. The longest modules reported under concurrent
load were

```text
disjoint-matching seven theorem:          2 passed in 712.95s
SS/OS+off-plane-spare seven theorem:       7 passed in 578.88s
arbitrary-six theorem:                    20 passed in 516.89s
translation-quotient Lie theorem:          8 passed in 507.31s
weighted normal-residual theorem:          5 passed in 48.43s
```

Repository-wide Ruff was clean, strict mypy succeeded across 82 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the real-exponent half-plane
obstruction, the two exact desingularized-energy signs, full directional `3K` reconstruction, and
dilation law together with every prior committed regression. It does not execute the opt-in
exhaustive size-ten census, exclude arbitrary state-dependent or history-dependent weights, prove
one-trajectory persistence or a spacetime estimate, establish continuation, or solve the Clay
problem. The annotated Breakthrough-21 tag resolves to this documented seal.

### Breakthrough-22 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`4dd474a0b2d8606f993ac8f9d9f687ad5df88417`. Collection found exactly 520 tests across all 64
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
519 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that 15-minute, 13-GiB certificate. The longest modules reported under concurrent
load were

```text
disjoint-matching seven theorem:          2 passed in 788.26s
SS/OS+off-plane-spare seven theorem:       7 passed in 615.98s
arbitrary-six theorem:                    20 passed in 569.53s
translation-quotient Lie theorem:          8 passed in 523.78s
nonlinear-weight robustness theorem:       5 passed in 88.20s
```

Repository-wide Ruff was clean, strict mypy succeeded across 83 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the general local-weight derivative,
both exact Farkas margins and radii, finite-jet interpolation boundary, four-state common-
invariant collision, full directional `3K` projector reconstruction, and nonlinear dilation
qualification together with every prior committed regression. It does not execute the opt-in
exhaustive size-ten census, exclude arbitrary positive `C^1` weights, prove a trajectory or
spacetime estimate, establish continuation, construct blowup, or solve the Clay problem. The
annotated Breakthrough-22 tag resolves to this documented seal.

### Breakthrough-23 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`d28465489445e53d509217fbdc0fb6b4835c8108`. Collection found exactly 524 tests across all 65
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
523 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that 15-minute, 13-GiB certificate. The longest modules reported under concurrent
load were

```text
disjoint-matching seven theorem:          2 passed in 706.40s
SS/OS+off-plane-spare seven theorem:       7 passed in 552.29s
arbitrary-six theorem:                    20 passed in 523.18s
translation-quotient Lie theorem:          8 passed in 493.99s
arbitrary local-weight theorem:            4 passed in 28.14s
```

Repository-wide Ruff was clean, strict mypy succeeded across 84 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the two exact common invariant fibers,
reduced common-jet law, primitive Farkas circuits and opposite margins, six full directional `3K`
projector reconstructions, and domain quantifier together with every prior committed regression.
It does not execute the opt-in exhaustive size-ten census, exclude weights using additional state
or history, prove persistence along one trajectory or a spacetime estimate, establish
continuation, construct blowup, or solve the Clay problem. The annotated Breakthrough-23 tag
resolves to this documented seal.

### Breakthrough-24 integrated endpoint replay

The theorem-and-documentation input checkpoint is
`79f88fcd850919224e198279c1d65ca09333c29c`. Collection found exactly 529 tests across all 66
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
528 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that prior 15-minute, 13-GiB certificate. The longest modules under concurrent load
were

```text
disjoint-matching seven theorem:          2 passed in 704.22s
SS/OS+off-plane-spare seven theorem:       7 passed in 559.58s
arbitrary-six theorem:                    20 passed in 522.83s
translation-quotient Lie theorem:          8 passed in 494.76s
```

Repository-wide Ruff lint was clean, strict mypy succeeded across 85 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. The B24 test module passed focused formatting validation. A diagnostic repository-wide
format check reported 38 pre-existing files outside the B24 packet that would be reformatted; no
bulk formatting was applied and this is not represented as a clean repository-wide format gate.
The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the two complete raw material jets,
the independently differentiated moving-projector identity, exact support closure, both positive
two-direction Gram determinants, both positive residuals, the dilation transport, and the
finite-dimensional corrected-history theorem together with every prior committed regression.
It does not estimate the covector-jet correction, produce a cutoff-uniform high-frequency tail
bound or common observation window, prove continuation, construct blowup, establish global
regularity, or solve the Clay problem. The annotated Breakthrough-24 tag resolves to this
documented seal.

### Breakthrough-25 ultraviolet and additional-`C` boundaries

The exact theorem checkpoint is `1c9ed755d07d21475b2b2c02aaa4a2ebe7bdf954`; the frozen bounded
search is checkpointed at `b39257e67a92172191edb5df44c0e60e06dfa715`. The
[history-tail theorem](proofs/target-history-ultraviolet-correction-barrier.md) separates the
three estimates that the Breakthrough-24 history identity would need for a genuine closure:
finite-frame coercivity, cutoff-uniform tail compactness, and control of the transported
covector-jet correction.

For the adverse exact datum `w_0`, the rational unit-enstrophy sequence

```text
alpha_N=(2N^4-1)/(2N^4+1),
a_N=2N/(2N^4+1),
v_N=alpha_N w_0+a_N(e^(iNx)+e^(-iNx))e_2
```

converges strongly in `Hdot^2`, stays bounded in `Hdot^3`, and has convergent `(Q,S,D)`, but its
endpoint residual retains high-frequency enstrophy tending to `2592/361`. Its material covector
jet is still worse:

```text
||P_{+/-k_N} A_N[V_N]||_E^2 ~ 18 N^4/D_0^4,
(A_N[V_N],V_N)_E/N^2 -> -52488/6859.
```

An exhaustive support ledger includes the twelve twice-high sidebands near `+/-2k_N`; they are
disjoint from `V_N` and therefore pair to zero. This proves that endpoint budgets plus an `Hdot^3`
bound do not supply the missing uniform tail compactness. It is a family of initial states, not a
claim about a cascade along one solution.

At either fixed Breakthrough-20 trajectory, the weakest eigenvalue of the two-jet history Gramian
and the squared correction are both order `T^3`. Their norm ratio tends to the nonzero value
`2|gamma|/||V_2^perp||_E`, so shortening the observation interval alone does not absorb the
correction. The theorem also records the strongest valid conditional estimate: closure follows
if the three independent inputs above are supplied uniformly.

The [additional-`C` theorem](proofs/additional-C-weight-fiber-reduction.md) proves the exact
kinematic identity

```text
r_S-r_D=(3/2)C.
```

Therefore every finite common `(S,D,C)` fiber with `C!=0` can be made instantaneously increasing
or decreasing by the positive weight `Phi=(S/D)^t`; no finite Farkas obstruction can live there.
The only eligible fiber is `C=0`, where the local-weight law reduces to two effective columns,
`r_0+eta r_S+gamma C_tau`, and a generic certificate needs three states. Exact differentiation of
`C_tau` closes through `3K` in its Riesz-field form and through `4K` under direct nested
convolution, and is invariant under critical dilation.

The exact search evidence is frozen with hashes and replay instructions in
[`research/runs/b25-c-weight-search`](research/runs/b25-c-weight-search/README.md). It covers
93,504 phase/polarization states, exact replay of 550 states in 268 common fibers, 676,000 fresh
four-shell states, all 524,288 `b`/`d` polarization codes, and 4,900 phase circles. It finds no
eligible positive circuit. Two algebraic `C=0` phase crossings exist, but both have the same
negative `r_S=r_D` orientation and cannot cancel. These are bounded null results, not an
impossibility theorem.

The narrowest next search is a shell-energy family on `C=0` with variable-sign `r_D` at fixed
normalized `(S,D)`. Independently, a trajectory proof still requires a new spacetime smoothing or
compactness estimate strong enough to control both the ultraviolet residual and the covector-jet
correction. Breakthrough 25 proves neither continuation nor blowup, does not establish global
regularity, and does not solve the Clay Millennium problem.

### Breakthrough-25 integrated replay

The theorem, search, and documentation input checkpoint is
`d1097840f539df76d28249a5bb3d167667e9934b`. Collection found exactly 540 tests across all 68
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
539 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that prior 15-minute, 13-GiB certificate. The longest modules under concurrent load
were

```text
disjoint-matching seven theorem:          2 passed in 712.39s
SS/OS+off-plane-spare seven theorem:       7 passed in 567.32s
arbitrary-six theorem:                    20 passed in 519.91s
translation-quotient Lie theorem:          8 passed in 476.17s
```

Repository-wide Ruff lint was clean, strict mypy succeeded across 87 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. Both B25 test modules passed focused formatting validation. A diagnostic repository-wide
format check again reported the same 38 pre-existing files outside B25 that would be reformatted;
no bulk formatting was applied and this is not represented as a clean full-tree format gate. The
seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the exact ultraviolet sequence and
support ledger, fixed-trajectory correction asymptotics, conditional history inequality,
additional-`C` derivative and fiber reduction, algebraic `C=0` pair, and every prior committed
regression. It authenticates the bounded search artifacts but does not turn their null result into
an exhaustive theorem. No tail compactness or correction estimate on the actual infinite-
dimensional trajectory class, continuation result, blowup construction, global regularity
theorem, or Clay solution follows. The annotated Breakthrough-25 tag resolves to this documented
seal.

### Breakthrough-26 parabolic heat absorption and shell-envelope boundary

The exact theorem checkpoint is `69c853dd2ff44b051e3ce19fa36fb2efd8b5eedf`; the frozen
shell-energy search is checkpointed at `2ead8f0b0988a388d1c405ef234e53f5544f41aa`.

The [parabolic-clock theorem](proofs/parabolic-clock-heat-correction-absorption.md) changes from
normalized time to the exact viscous clock

```text
theta=integral 3/(2D) d tau=nu(t-t_0).
```

In this clock the normalized shape velocity is

```text
W=v_theta=-Lambda v+((y+3)D/(3S))N(v)-(yD/3)v,
```

so its high-frequency principal generator is exactly `-Lambda`. For a nonnegative self-adjoint
`L`, a vector spectrally supported above `K^2`, and

```text
phi(s)=(g,exp(-sL)g),
m_tilde=kappa phi(s),
c=kappa{phi(2s)-phi(s)},
```

exact spectral-kernel algebra proves

```text
||c||_L2(0,T)
 <=[6(1-exp(-2K^2T))]^(-1/2)||m_tilde||_L2(0,T).        (B26.1)
```

The kernel gap is the nonnegative square

```text
(lambda-mu)^2
/[3(lambda+mu)(lambda+2mu)(2lambda+mu)].
```

Thus the high principal correction is strictly absorbable when
`K^2T>(1/2)log(6/5)`, with limiting constant `1/sqrt(6)`. The B25 isolated high pair is the sharp
one-rate boundary layer: its correction-to-corrected-signal squared ratio is exactly `1/6`, while
both quantities decay like `N^(-2)` after integration in `theta`. This is the first mechanism in
the program that beats the B25 ultraviolet correction sequence rather than assuming it away.

A separate dyadic theorem rules out repairing the endpoint estimate with any fixed positive
measurable scalar time weight. If the weight makes the B25 principal covector jets uniformly
square integrable, then every dyadic interval
`[1/(2N^2),1/N^2]` carries a fixed positive amount of reciprocal-weight mass. Those disjoint
intervals accumulate at zero, so the reciprocal is not locally integrable and weighted
Cauchy--Schwarz cannot control the Volterra primitive. Power and logarithmic weights are special
cases of this exact incompatibility.

The [shell-envelope theorem](proofs/monotone-shell-envelope-common-fiber-obstruction.md) tests a
different outside-the-box route. For residual shell energy `E_m`, shell rate `C_m`, and any fixed
state-independent positive nondecreasing `C^1` profile, define

```text
F_psi=sum_m psi(m/D)E_m.
```

Its complete moving-projector derivative is

```text
(F_psi)_tau
 =sum_m {psi(m/D)C_m-r_D(m/D)psi'(m/D)E_m}.             (B26.2)
```

Two exact six-representative B23 states have common raw `(Q,S,D)=(13600,6052,63200)`, opposite
`r_D` signs, and the same 13 residual shells. Every one of the 13 shell pairings is strictly
positive at one state and strictly negative at the other; the moving-cutoff term reinforces both
orientations. Therefore no profile in this class can have a universal nonnegative or universal
nonpositive threshold derivative. The regression reconstructs the full `G_dot`, `b_dot`,
`alpha_dot`, tangent projection, and shell ledger; the `alpha_dot` term cancels only after total
pairing and cannot be omitted shellwise. This theorem does not cover anisotropic, helical,
off-diagonal, weighted-projector, state-dependent, or historical operators.

The bounded [shell-energy search](research/runs/b26-shell-energy-search/README.md) performed
265,632 systematic field evaluations and located 248 numerical `C=0` brackets. Every bracket has
negative `r_S`, between approximately `-2.6751445390` and `-0.3460292995`. An independent
continuous common-fiber solve found 22 more solutions with both signs of `C_tau`, but again only
negative `r_S`. These branch-local nulls do not prove a global sign theorem; they show that passive
spectator-shell transfers cannot supply the desired Farkas circuit in the tested families.

The next algebraic target must vary active-triad amplitudes or phases so `S` and its material rate
move while separate shell coordinates enforce fixed `q,D,C=0`. The analytic target is the
nonlinear high-symbol perturbation theorem that would replace (B26.1) by

```text
[6(1-exp(-2K^2T))]^(-1/2)+epsilon_K<1,
```

together with prior smoothing age, transport/projector commutators, a compatible low-frequency
Gramian bound, low/high scalar-cancellation control, and a separate low-mode correction estimate.
None of those trajectory hypotheses is closed here. Breakthrough 26 proves no continuation,
finite-time blowup, global regularity, or Clay solution.

### Breakthrough-26 integrated replay

The theorem, search, and documentation input checkpoint is
`79ab6c7c98096e3212d014e4382cf94acca9b5df`. Collection found exactly 553 tests across all 70
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
552 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as a new
execution of that prior 15-minute, 13-GiB certificate. The longest modules under concurrent load
were

```text
disjoint-matching seven theorem:          2 passed in 726.89s
SS/OS+off-plane-spare seven theorem:       7 passed in 560.18s
arbitrary-six theorem:                    20 passed in 532.84s
translation-quotient Lie theorem:          8 passed in 471.34s
```

Repository-wide Ruff lint was clean, strict mypy succeeded across 89 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. Both B26 test modules passed focused formatting validation. A diagnostic repository-wide
format check again reported the same 38 pre-existing files outside B26 that would be reformatted;
no bulk formatting was applied and this is not represented as a clean full-tree format gate. The
seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the exact parabolic clock, abstract
heat-kernel absorption, B25 boundary-layer sharpness, arbitrary scalar-time-weight dyadic
obstruction, full moving-projector shell envelope theorem, and every prior committed regression.
It authenticates the frozen branch-local shell searches but does not make them exhaustive. It
does not prove the nonlinear high-symbol perturbation estimate or any of the low-frequency,
smoothing-age, transport, or Gramian hypotheses needed for trajectory closure. No continuation,
blowup, global regularity, or Clay solution follows. The annotated Breakthrough-26 tag resolves
to this documented seal.

### Breakthrough-27 aggregate raw history and active-triad boundaries

The exact theorem, corrected search, and primary-source index are checkpointed at
`2f15f28a6583a9ac4a5b2ccbcfb51e4605ee8c28`.

The [nonlinear annular theorem](proofs/nonlinear-annular-heat-perturbation-frontier.md) transfers
the B26 heat calculation to an actual Fourier annulus, conditional on explicit additive
high-symbol errors. For `T=c/K^2`, `kappa=D_0/2`, and

```text
bar h_K=exp(-sLambda)g_K+r_K,
q_K=kappa exp(-sLambda)g_K+z_K,
```

the exact corrected-history ratio is

```text
||c_K||_L2/||m_tilde_K||_L2
 <=[rho(c)+C_c(3eta_K+eta_K^2)]/[1-C_c eta_K],

rho(c)=[6(1-exp(-2c))]^(-1/2),       C_c=exp(4c)/sqrt(c).
```

It is strictly absorbable when `c>(1/2)log(6/5)` and
`C_c(4eta_K+eta_K^2)<1-rho(c)`. More importantly, the uncorrected principal raw history satisfies
the sharp finite-window comparison

```text
(1/sqrt(2))||m_0||_L2 <= ||m_raw,0||_L2 <= ||m_0||_L2
```

for every positive window; no lower spectral-time threshold is needed. The velocity Duhamel
route yields absolute annular errors of order `K^(-1-sigma)` in `Linf E` and `K^(-2-sigma)` in
`L2 E` under the displayed `H^(3+sigma)` and normalized-chart hypotheses. Literal one-mode
Duhamel integration and a low--high/high--low/high--high paraproduct ledger now test those powers;
the escape-time discussion is explicitly a proposed route until cutoff-uniform periodic Besov,
guard-band, and reconstruction estimates are proved.

The [aggregate theorem](proofs/aggregate-raw-history-additive-observability.md) removes the most
damaging hypothesis in the annular statement. For a finite orthogonal direct sum with spectrum
at most `K_*^2`, `T=c/K_*^2`, base norm `G`, and absolute field remainders `R,Z`, put

```text
beta(c)=(1/2)sqrt(1-exp(-4c)),
mathcal M_J=||sum_j(bar h_j,q_j)_E||_L2.
```

Positivity of every principal heat component and direct-sum Cauchy--Schwarz give

```text
mathcal M_J
 >=[kappa beta(c)G^2-(Z+kappa R)G-RZ]/K_*.
```

Solving the resulting quadratic gives the unconditional additive observability bound

```text
G <=[(Z+kappa R)
      +sqrt((Z+kappa R)^2
            +4kappa beta(c)(RZ+K_*mathcal M_J))]
     /[2kappa beta(c)].                                  (B27.1)
```

There is no division by `G`, no per-shell lower envelope, and no smallness assumption in
(B27.1). An orthogonal partition of every mode `|k|<=K_*` makes the aggregate exactly the
transported base-horizontal low-pass scalar, so internal low/window cancellation disappears.
Comparison with the physical scalar remains the exact, unresolved decomposition

```text
H_theta=M_J+Tail_>+Xi_tr/pr.                             (B27.2)
```

Hostile review replaced a tautological regression for (B27.2) with an exact rational four-
dimensional matrix example. It returns the correct ordered observation `151/5`, while projection
before transport returns `-69/25` and low-pass projection before the base projector returns `-1`.

The additive form is necessary. The rational unit-circle forced-heat example creates a nonzero
component from zero initial signal, and the exact B23 Navier--Stokes state realizes the same
source-to-zero-signal mechanism. At that state both endpoint fields vanish above squared shell
`21`, but their material derivatives occupy 26 signed high modes and have the exact positive
pairing

```text
1331487386163356112197071939840000
/6478882259436382570707933.
```

Thus upper Sobolev or Gevrey smoothing alone cannot imply relative source-to-signal coherence.
It does not obstruct the additive estimate because `G=0` is already the favorable conclusion.

The [escape-window theorem](proofs/escape-time-parabolic-window-alignment.md) checks a separate
scaling coincidence in the primary Bradshaw--Grujic theorem. If

```text
K_nom=c_1 M_B^(1/(1-epsilon)),       T_window=T_*/2,
```

then `K_nom^2 T_window` is independent of the Besov size. After the exact Littlewood--Paley
support correction `K_spec=2^(ceil(J_high)-1)`, the conservative bound is

```text
K_spec^2 T_window >=(c_1^2/8)c_0^(2/(1-epsilon)).       (B27.3)
```

The constants can be chosen so (B27.3) exceeds the B26 heat threshold. This is an `R^3` velocity-
block theorem in the source, not a periodic scalar-history theorem. A periodic analogue,
normalized-chart bounds, cutoff-uniform nonlinear estimates, and the bridge to (B27.2) remain
open.

The [translation-kernel theorem](proofs/translation-invariant-quadratic-kernel-collapse.md)
closes one proposed shell-functional escape. Translation invariance of a fixed self-adjoint
quadratic kernel forces every Fourier block `K(k,l)` with `k!=l` to vanish. Proper rotational
isotropy leaves the helical block `aP+bJ`, with positivity exactly `a>=|b|`; reflection symmetry
forces `b=0`, and strong radial scale criticality reduces to the scalar profile class already
tested in B26. Fixed cross-mode PSD couplings are therefore not physical translation-invariant
observables. Anisotropic or helical diagonal multipliers, state-dependent equivariant kernels,
weighted projectors, and history operators are not excluded.

The [active-triad theorem](proofs/active-triad-common-fiber-rate-obstruction.md) implements the B26
algebraic target rather than sampling another spectator family. Scaling the six active/spectator
modes `(100),(010),(110),(001),(120),(021)` gives the exact four-real-parameter common fiber

```text
q=4816,                 S=312,                 D=23500,
u={39/(yz)+4x}/43.
```

Both resonant triads remain active because admissibility gives `yzu>31/43`. On `C=0`, exact
elimination yields

```text
Q=116920-132z^2,
T=(57096+1728xyz)/43,
r_S=r_D=3q(DT-SQ)/(S D^2),
r_S<-23935128/89740625<0.                               (B27.4)
```

Hence this entire active two-triad scalar-rescaling family lies in one strict rate half-plane and
cannot contain the desired positive Farkas circuit. Exact signed zero-sum enumeration finds only
the two claimed resonances; both algebraic `C=0` phase roots replay with
`r_S=r_D=-161405832/448703125`.

The hermetic [search evidence](research/runs/b27-active-triad-search/README.md) records a local
coarse phase-grid cap of 54,925 with 2,118 roots and a deterministic broad cap of 204,000 with 560
roots. These caps exclude bisection and final full-rate evaluations. Every root has negative
`r_S`; the local roots nevertheless realize both signs of `C_tau`. Both sixteen-worker searches
and the exact certificate reproduced their frozen JSON byte-for-byte after a reviewer caught and
repaired stale `/tmp` import shadowing. This bounded search corroborates (B27.4); it is not used to
prove it.

The theorem/test hashes at the checkpoint are

```text
96761f2d85ff565daa1969a891aae2ca192bf7fa3da980fbf08bbfc8562f9b54
41eae61134b1ca0c7f25136d6e6811e7c687bedd19eb94cf17074ab2043d84bf
cf3674537e8c41ebf8e09cd94daf8ae839389281043de586ac11c0ecc93b51bf
ed94d2a81f1e126d76dae7df507e7c7d1159991ff6c0a3682b2f175c4b6f02e8
29e6a8df512774fc589ec013ade359eaeb0fd03a73895117167ec08869c38889
bcf6b275eac5840a7f4cfc1bdd1eb1954d7307fdccc237b15de0a59153e0b6bd
57f8eaadfbaeba2b5a5860878e2be9c3ed3e659a6d61b81da2418b1c82972c8a
0ecfd3ad96772a3212c8645c6a3dd4e6baacfa943c6f036bb39ba15d12982568
ca8eabfd7d267fd1e339290ee748c7deec73e14b1fb0070befa3edb07ba74c1c
d434c1a4e83e4d9f4f82236fdaa5682d28e51c9589c0f6b75f3a921e6c0d2afa
```

The combined focused packet returned `34 passed`; repository-wide Ruff lint, focused formatting,
strict mypy across 94 Python files, all six active-search checksums, and `git diff --check` were
clean. Integrated replay is pending at this documentation checkpoint.

The strongest next analytic target is no longer a per-shell lower envelope. It is to control the
signed physical scalar in (B27.2), including its high complement and transport/projector
mismatch, on a full dangerous interval. The next algebraic target can add a third active
resonance to the scalar-rescaling family or vary phase/polarization more freely. Breakthrough 27
does not prove continuation, finite-time blowup, global regularity, or a solution of the Clay
Millennium problem.

### Breakthrough-27 integrated replay

The final repository-wide replay began from
`4ae413d42fb3f4e108699dac4d45a7097e6672d6`. Collection found exactly 587 tests across all 75
modules matching `tests/test_*.py`. One pinned-venv pytest process per sorted module ran with
sixteen concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
586 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a new execution of
that prior 15-minute, 13-GiB certificate. The longest modules under concurrent load were

```text
disjoint-matching seven theorem:          2 passed in 728.75s
SS/OS+off-plane-spare seven theorem:       7 passed in 565.86s
arbitrary-six theorem:                    20 passed in 528.18s
translation-quotient Lie theorem:          8 passed in 473.40s
```

Repository-wide Ruff lint was clean, strict mypy succeeded across 94 Python files,
`git diff --check` was clean, and the strict README structural/local-target audit returned no
finding. All five B27 test modules passed focused formatting validation. A diagnostic repository-
wide format check reported the same 38 pre-existing files outside B27 that would be reformatted;
56 files were already formatted. No bulk formatting was applied, and this is not represented as
a clean full-tree format gate. The seven-, eight-, nine-, and ten-representative native verifiers
all rebuilt under

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay verifies the nonlinear annular and aggregate raw-
history theorems, the source-to-zero-signal certificate, the escape-time scale alignment,
translation-kernel collapse, the active-family exact half-plane theorem, the hermetic search
artifacts, and every prior committed regression.

The seal materially narrows the problem but does not close it. Additive aggregation removes the
per-shell source denominator and internal low-pass scalar cancellation; it does not control the
physical high tail, transport/projector mismatch, or signed total scalar on an entire dangerous
trajectory. The active two-resonance scalar-rescaling family is excluded, not every active phase
or polarization family. No continuation, finite-time blowup, global regularity, or Clay solution
follows. The annotated tag `breakthrough-27-aggregate-history-and-active-triad-boundaries`
identifies this reproducible boundary.

### Breakthrough-28 amplitude bridge and fixed-cutoff boundary

The [amplitude-bridge audit](proofs/finite-observation-amplitude-bridge.md) tests whether the B27
normalized scalar history can reach a physical continuation criterion. On a smooth
positive-production chart it derives the exact identity

```text
H_theta=D[C+(2/3)yB],
c_phys=(nu/S){D+[H_theta-DC]/(2B)}                    when B!=0.       (B28.1)
```

The `B=0` calculation is deliberately conditional: B28 constructs no Navier--Stokes Fourier shape
on that locus. Algebraically, if such a shape occurs, `H_theta=DC` for every amplitude-ray
coordinate `y`, so the instantaneous scalar cannot invert amplitude. Hostile review rejected the
first draft's stronger “counterfamily” wording and its attempted weak-solution consequence.

B27 does give a pointwise low-pass scalar envelope from its existing field `Linf` assumptions. If
`G_hat` is the B27 quadratic inverse, then

```text
|M_J(s)|<=U_J
 :=kappa G_hat^2+(Z+kappa R)G_hat+RZ
  =kappa[1+beta(c)]G_hat^2-K_* mathcal M_J.                       (B28.2)
```

The exact comparison with the physical rate is

```text
H_theta-M_J
 =(P_perp h_tilde,P_perp W_tilde)_E
  +(P h_tilde,P(I-R_0)W_tilde)_E.                                (B28.3)
```

Separate scalar `Tail_>,Xi_tr/pr` bounds and the stronger product-of-field-norm estimate for
(B28.3) are alternative sufficient routes, not equivalent norms. More importantly, every current
B27 construction is smooth and local. A Leray--Hopf application would require a new Galerkin-
stable chart, weak chain rule, transported decomposition, and full-interval terminal control.

The decisive simplification is that the natural shape ceilings proposed by the bridge already
close regularity without the new scalar. Normalized kinetic energy `K=(1/2)||v||_2^2` satisfies
`1<=2DK`, while the physical energy inequality gives

```text
K_phys(t)=c_phys^2 K<=K_phys(0),
c_phys^2<=2D K_phys(0).                                           (B28.4)
```

Thus a uniform `D` ceiling is already a full physical enstrophy bound. The tempting ratio ceiling
is equally redundant. The sealed periodic cubic estimate gives, under unit enstrophy,

```text
S<=(sqrt(2)/pi)D^(3/4),
D/S<=rho_0  ==>  D<=4rho_0^4/pi^4.                               (B28.5)
```

This invalidates both original “conditional breakthrough” branches as new criteria. The formulas
remain correct algebra, but their stated `D` or `D/S` hypotheses already contain the conclusion
through (B28.4)--(B28.5).

A second scalar does remove the one-dimensional `y`-coordinate degeneracy:

```text
K_theta=-1-(2D/3)yK,
||d_y(H_theta,K_theta)||_2
 =(2D/3)sqrt(B^2+K^2)>=1/3.                                      (B28.6)
```

This is not uniform conditioning in physical amplitude. The physical Jacobian is
`(2S/nu)(B,-K)`, and its kinetic component decays like `n^(-2)` under the exact critical dilation
`U_n v=n^(-1)v(nx)`. Projecting the kinetic scalar creates an additional nonlinear flux. For a
fixed low Stokes projector,

```text
(K_q)_theta
 =-L_q+[D(y+3)/(3S)]Phi_q-(2Dy/3)K_q,
partial_y(K_q)_theta=(D/3)[Phi_q/S-2K_q].                        (B28.7)
```

The coefficient can vanish algebraically. More decisively, dilating any sealed positive-
stretching finite-support shape above a fixed `q` gives exactly

```text
P_qv=0,        K_q=0,        Phi_q=0,
partial_y(K_q)_theta=0.                                           (B28.8)
```

No one fixed cutoff is therefore uniformly amplitude-sensitive on the normalized dilation class.
The exact Fourier regression reconstructs `N(v)`, the shape velocity, `P_q`, the flux, the kinetic
tail, and (B28.7)--(B28.8); it is not a scalar restatement of the displayed formulas.

For primary-source comparison, B28 indexes the March 2026 Balakrishna--Biswas reformulation,
including its fixed-`h` quantifier and factor `4`. Its TeX prints `W_h` in the criterion and defines
`W_tilde_h` afterward; all reduced thresholds are explicitly conditional on identifying those
symbols, and no author correction is claimed. Energy plus Bernstein still grows as `h^(-2)`, while
the theorem permits only `h^(-1)`. Their overlap is the classical kinetic-enstrophy small-data
scale, not a large-data bridge.

The focused B28 regression currently returns `14 passed`; the B28+B27+threshold adjacent gate
returns `28 passed`. Ruff lint and formatting, strict mypy, and `git diff --check` are clean.
Repository-wide integration is not claimed at this checkpoint. The strongest nonredundant next
target is a scale-critical or multiscale physical observation: it must avoid hidden `D`, `D/S`, or
low-mode-mass ceilings and must control the nonlinear cutoff flux on a fixed full interval.

Breakthrough 28 is an exact route audit and obstruction theorem, not a continuation theorem,
finite-time blowup result, global-regularity proof, or solution of the Clay Millennium problem.

### Breakthrough-29 cutoff flux and scale-critical kinetic frontier

The [cutoff-flux theorem](proofs/cutoff-flux-scale-critical-frontier.md) starts from the B28
projected kinetic identity and proves two pointwise flux estimates for every smooth real mean-zero
unit-enstrophy field. With `e_>q=||A^(1/2)Q_qv||_2^2`, Sobolev interpolation gives

```text
|Phi_q|<=C_6^(3/2)q^(-1/2)e_>q^(1/2).                         (B29.1)
```

For the sharp projector, splitting `v=P_(q/2)v+Q_(q/2)v` removes the low-low-high interaction and
keeps normalized dissipation explicit:

```text
|Phi_q|
 <=2C_A D^(5/4)q^(-3)
   +4(C_B+C_6^(3/2))D^(3/2)q^(-7/2).                         (B29.2)
```

The leading power is exact. The Hermitian three-mode family with wavevectors
`p=(0,1,0)`, `k=(n,0,0)`, and `r=(n,-1,0)` has normalized `D<3` and

```text
n^6|Phi_n|^2 -> 1/2.                                         (B29.3)
```

The regression builds those Fourier coefficients, calls the repository's exact sparse
convolution and Leray projection, applies the radial cutoff, and recovers the raw flux,
enstrophy, and dissipation for `n=2,3,5,11`. It therefore tests the PDE definitions rather than
only the closed formulas. The family is planar and makes no positive-stretching claim.

B29 also records three route boundaries. A single shell exactly saturates the `q^2` modal
Bernstein factor, so the flux improvement does not improve modal enstrophy. A uniform `D` ceiling
or a uniform `D/S` ceiling already controls physical amplitude by energy. Any fixed cutoff is
exactly evacuated by the covering dilation from B28. These are exclusions of proposed routes,
not evidence for blowup.

The surviving scale-critical identity uses

```text
sigma=S/D^(3/4),
J_crit=D^(1/4)[1-(K_theta+1)/(2DK)],
c_phys=nu J_crit/sigma.                                      (B29.4)
```

At one fixed smooth state, choose `q>=eta D^(1/2)` and freeze that projector while differentiating.
For

```text
R_q=2DK_q-L_q-(K_q)_theta|_(q frozen),
Gamma_q=D(2K_q-Phi_q/S),
```

the exact centered identity and B29.2 give

```text
R_q=(y+3)Gamma_q/3,
Gamma_q>=gamma_eta,

gamma_eta
 =1-eta^(-2)
  -[2C_A eta^(-3)+4(C_B+C_6^(3/2))eta^(-7/2)]/sigma_0.       (B29.5)
```

Thus, when `sigma>=sigma_0>0`, `gamma_eta>0`, and
`D^(1/4)|R_q|<=R_0`, one obtains the exact statewise bound

```text
c_phys<=nu R_0/(sigma_0 gamma_eta).                           (B29.6)
```

This is the first route in the present program that avoids assuming a `D`, `D/S`, or fixed
low-mode-mass ceiling. It is still not a continuation theorem. The cutoff is selected from the
current smooth state and then frozen for one derivative. A moving sharp cutoff has spectral-shell
jumps; a smooth filter has an additional cutoff-velocity term. For Leray--Hopf solutions, `D` may
not be finite or Galerkin-stable, and no measurable cutoff rule, full-interval centered-rate
bound, weak chain rule, or terminal-time passage has been proved. The final Euclidean-localization
scaling in the theorem is explicitly proposed and unsealed.

Two independent hostile reviews re-derived B29.1--B29.6, checked upward spectral rounding and all
quantifiers, and found no mathematical defect. One review narrowed two scope phrases before the
final checkpoint. The focused B29 module returns `9 passed`; the B28+B29 gate returns `23 passed`.
Ruff, focused formatting, strict mypy across the source package and B29 module, and
`git diff --check` are clean. The theorem and test hashes at this checkpoint are

```text
ab5871019a7f5f9266ae0531455e3cf6186ff58af77f751d1ac67419d1f682ab
85e2d1fd9f4d8ca6048a793f723b86b090a3d61f1bd27f8965c22b288ca5f408
```

Repository-wide integration is pending at this documentation checkpoint. Breakthrough 29 does
not prove continuation, finite-time blowup, global regularity, or a solution of the Clay
Millennium problem. The next required lemma must turn the adaptive statewise frozen record into a
measurable, approximation-stable full-interval observation without reintroducing a hidden
amplitude bound.

### Breakthrough-29 integrated replay

The repository-wide replay began from exact theorem checkpoint
`6fa7ee0b28543b22aa95a03175d37bd044b3a345`. The tracked manifest contains 77 modules and collects
610 tests. One pinned-venv pytest process per sorted module ran with 32-way concurrency; every
process exited zero. The exact aggregate is

```text
609 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a new execution of
that sealed high-cost enumeration. Repository-wide Ruff lint passed. Strict mypy succeeded across
96 tracked Python files. The strict README audit and `git diff --check` returned no finding. The
B29 file passed focused Ruff formatting. A diagnostic format check over the exact tracked manifest
reported the unchanged historical baseline: 38 files would be reformatted and 58 were already
formatted, so no unrelated bulk formatting was applied.

The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This replay integrates the exact cutoff-flux bounds,
bounded-`D` sharp family, dilation blindness, and statewise adaptive centered-record theorem with
every prior committed regression. It does not close the admitted weak, measurable-selection,
full-interval, or terminal-time gaps and therefore proves no continuation, finite-time blowup,
global regularity, or Clay solution.

### Breakthrough-30 fixed-bank and parabolic-persistence frontier

The [fixed-bank theorem](proofs/fixed-bank-parabolic-persistence-frontier.md) removes the moving-
projector calculus error without pretending to solve the temporal estimate. Predeclare the
countably infinite bank `q_j=q_0 2^j`, differentiate every fixed coordinate, and define

```text
Gamma_j=D(2K_j-Phi_j/S),
R_j=2DK_j-L_j-(K_j)_theta|_(q_j frozen).
```

Every coordinate then satisfies

```text
R_j=(y+3)Gamma_j/3,
R_j Gamma_k=R_k Gamma_j.                                    (B30.1)
```

Only after these derivatives exist is the minimal eligible index
`m(D)=min{j:q_j>=eta D^(1/2)}` selected. This is not the derivative of the composite
`K_(m(D(theta)))`: a switching selector adds exact Dirac masses equal to the projected kinetic-
energy jumps. Under the B29 stretching floor and positive gap, the explicitly assumed record

```text
ess sup_I D^(1/4)|R_(m(D))|<=R_0                           (B30.2)
```

gives the conditional interval bound

```text
ess sup_I c_phys<=nu R_0/(sigma_0 gamma_eta).                (B30.3)
```

The theorem consumes (B30.2); it does not produce it. Countability makes the selected record
measurable only after `D` and all fixed-coordinate records have measurable representatives. A
finite bank ending at `q_M` covers the interval only under `D<=q_M^2/eta^2`, which is the redundant
amplitude-controlling ceiling already excluded in B29. The nonredundant construction is therefore
an infinite observation, not a Balakrishna--Biswas finite-mode criterion.

A second exact construction uses factor-two record-high stopping times. A starting offset is
chosen so that the epoch's frozen cutoff remains above `eta sqrt(D)` until the next record is hit.
The selector never switches downward, is locally finite on every compact smooth preterminal
interval, and may accumulate only as `D` becomes unbounded at the terminal time. For finitely many
switches, subtracting the accumulated nonnegative shell-energy jumps makes a stitched kinetic
signal continuous and removes its distributional atoms. The centered identity must still use the
raw `K^st`, not the compensated `Khat`; the exact regression shows the wrong substitution changes
the centered rate by `-2DC_j`.

For a moving smooth spectral filter the exact extra term is

```text
(log q)_theta(M_qv,partial_(log q)M_qv)_2.                   (B30.4)
```

Subtracting its time integral produces a corrected history signal but supplies no estimate. For
`q=eta sqrt(D)` the coefficient is `D_theta/(2D)`, which is not weak-safe in the present theory.

The first unproved analytic target is now explicit. A cutoff-uniform parabolic persistence bound
would have the form

```text
|J_q(theta_*)|^2
 <=Cq^2 integral_(theta_*-cq^(-2))^(theta_*+cq^(-2))|J_q|^2,
J_q=D^(1/4)R_q.                                               (B30.P1)
```

It must preserve cutoff eligibility throughout the window, survive Galerkin limits, handle
switches and terminal windows, and be paired with a genuine scale-uniform `L^2` bound. B27 controls
a different covector history and does not imply B30.P1. Narrow positive temporal spikes show that
bare `L^2` control and continuity are insufficient. B30.P1 remains proposed. The later B31--B32
packets resolve the smooth-filter direction spatially but do not supply this temporal estimate.

Two independent hostile reviews re-derived the theorem and found no mathematical defect. A final
review found that the original tests did not lock the truth boundaries or the false `Khat`
substitution; both regressions were added. The focused B30 module returns `8 passed`, and the
B28+B29+B30 gate returns `31 passed`. Ruff, focused formatting, strict mypy across the source
package and B30 module, and `git diff --check` are clean. The final proof and test hashes are

```text
468ed2c02f71c9ba1e02fbfcda36bee6acd58031c30d1109c1af97942e89f62f
27f8e592af4a0aedecb5d345a06e9ec671fd5f5b873161bbd17094758f8124dc
```

Repository-wide B30 integration is not claimed at this checkpoint. The fixed bank resolves one
calculus obstruction but supplies no weak centered-rate persistence estimate, terminal control,
continuation theorem, finite-time blowup result, global-regularity proof, or Clay solution.

### Breakthrough-31 smooth-filter cancellation on the exact sharp family

The [smooth-triad theorem](proofs/smooth-filter-triad-cancellation-frontier.md) evaluates B29's
bounded-`D` three-mode family through an arbitrary radial multiplier. If `a=m^2`, `q_n>0`, and
`x_n=n/q_n`, its exact raw weighted flux is

```text
Phi_(q_n)^(m,raw)
 =2n^(-3){a(x_n sqrt(1+n^(-2)))-a(x_n)}
  +2n^(-5){a(x_n/n)-a(x_n sqrt(1+n^(-2)))}.                  (B31.1)
```

For `q_n=alpha n`, `s_0=1/alpha`, and the unit-enstrophy normalization, this gives the exact jump
criterion

```text
lim q_n^3 Phi_(q_n)^m
 =alpha^3[a(s_0+)-a(s_0)]/sqrt(2).                           (B31.2)
```

B29's sharp `|k|<=q` convention has a unit jump at the boundary and recovers
`n^3 Phi_n ->-1/sqrt(2)`. A fixed continuous symbol cancels that cubic coefficient. If `a` is
locally Holder-`beta`, the same family is
`O(n^(-min{3+2beta,5}))`. Under `C^1` regularity,

```text
lim n^5 Phi_(q_n)^m
 ={s_0a'(s_0)+2[a(0)-a(s_0)]}/(2sqrt(2)).                    (B31.3)
```

The `q^(-5)` wording requires `q_n/n->alpha` in `(0,infinity)`. Hostile review caught its omission
from the first summary. The repaired exact regression takes `q_n=n^2` for
`a(s)=(1+s^2)^(-2)` and verifies `n^9 Phi_raw->6` while `q_n^5 Phi_raw` is unbounded, preventing
that quantifier from drifting again.

For one compact `C^infinity` flat-top symbol, placement inside the unit plateau gives exact zero,
placement at the plateau edge gives super-algebraic decay, an interior transition is generically
order `n^(-5)`, and placement at or beyond the support boundary leaves the exact low transfer
`2n^(-5)`. Smoothness by itself is not uniform: an `n`-dependent transition of width `n^(-2)`
samples distinct weights on the two high radii and restores order `n^(-3)`. A valid uniform
theorem must exclude that narrowing at the sampled radii, for example through one fixed scaled
symbol or suitable uniform local bounds.

The exact test reconstructs the arbitrary weighted modal ledger with the repository's sparse
Fourier convolution for several weights and indices. It also checks the sharp jump, rational
smooth symbol, compact placements, finite contact orders, narrowing family, cutoff-scale
counterexample, and proof truth boundary. After hostile review narrowed the two summary
quantifiers, no actionable finding remained. The focused B31 module returns `8 passed`; the
B29--B31 adjacent gate returns `25 passed`. Ruff, focused formatting, strict mypy, and
`git diff --check` are clean. The proof and test hashes are

```text
48a82de9ad5d11eb49d03d7ed492a2bd40ea9b232cecf2964d0153a5dea6a678
9673d0c285f70715a52747c82e86701e2524b865816d46731637775948151873
```

B31 is a family-specific cancellation theorem, not by itself a universal smooth-filter estimate.
The subsequent B32 commutator theorem supplies the arbitrary-field upper bound for fixed flat-top
profiles. Repository-wide B31 integration is not claimed, and no weak chain rule, persistence
estimate, continuation result, global-regularity proof, or Clay solution follows.

### Breakthrough-32 universal flat-top flux commutator

The [flat-top commutator theorem](proofs/smooth-flat-top-flux-commutator-frontier.md) first proves
that generic smoothness is insufficient. On the exact B13 positive-stretching field, any profile
with `a(s)=a_0-cs^2` throughout the occupied low-frequency window gives

```text
Phi_(a,q)=-cS/q^2.                                           (B32.1)
```

The repository-native witness has `(v,N)=0`, `S=2`, and, for `c=3/5`, `q=6`, exact weighted flux
`-1/30`. Nonzero linear radial jets can similarly produce order `q^(-1)`. These examples exclude
those low jets from the desired estimate; they do not prove that every non-flat profile fails.

The positive theorem assumes a real radial `W^(1,infinity)` energy weight that is constant on
`[0,rho]` and again constant after `beta`. With

```text
M=||a-a_0||_infinity,       L=||a'||_infinity,
c=rho/3,                    cq>=1,
```

the exact commutator symmetrization and Fourier support split give

```text
|Phi_(a,q)|<=C_a D^(3/2)q^(-7/2),                            (B32.2)

C_a=c^(-7/2){C_F[M+(beta+c)L/2]+M C_6^(3/2)}.                (B32.3)
```

The former sharp leading interaction becomes a multiplier difference. Lipschitz continuity gains
`|ell|/q`; the differentiated transition mode consumes the inverse `q`, and the bounded-`H^2`
Fourier count costs `q^(1/2)`. This proves a universal half-power improvement over the sharp
projector at bounded `D`, not the two-power improvement seen on B29's sparse triad.

For a nonnegative flat-top energy weight with `a_0=1`, put `H=||1-a||_infinity`. At a frozen
cutoff `q>=eta D^(1/2)` and under `sigma>=sigma_0`, the weighted kinetic gap obeys

```text
Gamma_(a,q)>=gamma_(a,eta),

gamma_(a,eta)
 =1-H/(rho^2eta^2)-C_a/(sigma_0eta^(7/2)).                   (B32.4)
```

The illustrative exact ledger `rho=H=sigma_0=1`, `eta=4`, `C_a=2` gives `59/64`. If the separate
record `D^(1/4)|R_(a,q)|<=R_0` holds, the same amplitude inversion gives
`c_phys<=nu R_0/(sigma_0 gamma_(a,eta))`. The theorem improves the spatial error in that
conditional criterion; it still does not create the centered-rate record.

The B31 sparse family has exact flat-top flux `-2(n^2-1)/(3n^7)`, hence order `n^(-5)`, and is not
uniformly sharp. A dense transition-annulus packet is the proposed sharpness target for B32. Its
lattice realization, nonzero polarization integral, cross interactions, and normalization remain
unsealed, so no optimality claim is made.

Two independent hostile reviews re-derived the commutator sign, factor `1/2`, support conditions,
constants, adaptive tail, and exact witnesses. They found no mathematical defect after the
positivity condition, illustrative-ledger label, stale B30/B31 cross-references, and one overly
broad flatness claim were repaired. The focused B32 module returns `5 passed`; the B29--B32 gate
returns `30 passed`. Ruff, focused formatting, strict mypy across the source package and three new
test modules, and `git diff --check` are clean. The final B32 proof and test hashes are

```text
7ed4cf1f36e51725e35c0bd59e31bd5d17ceb04b031817da7f16e2a169db014b
8c734367621ee47fe770856aafd97c01903bf327d9d4930c1cfddff49fade381
```

Repository-wide B32 integration is not claimed. This is a universal pointwise spatial flux bound,
not a weak normalized chain rule, temporal persistence theorem, finite observation, continuation
result, global-regularity proof, or Clay solution.

### Breakthrough-33 physical ratio and parabolic-Morrey frontier

The [physical-ratio theorem](proofs/physical-ratio-parabolic-morrey-frontier.md) rewrites the
centered identity without hiding the amplitude normalization. With physical enstrophy `X=c^2`,
palinstrophy `P`, stretching `T`, fixed-multiplier energy `E_a`, viscous pairing `L_a`, and flux
`F_a`, it proves

```text
X R_a=2T E_a/(nu X)-F_a/nu,
X Gamma_a=2P E_a/X-PF_a/T,
R_a=T Gamma_a/(nu P).                                      (B33.1)
```

Substitution into the B29 amplitude formula returns `sqrt(X)` identically. The differentiated
normalized rate already contains the ray amplitude, so this is an exact physical change of
variables, not a new weak reconstruction. A stronger history obstruction holds for every fixed
compact low pass: covering-dilated data remain in an invariant high-frequency sublattice, making
`E_a`, `L_a`, `F_a`, and their complete smooth local histories identically zero for arbitrary
initial amplitude.

Where the gap is nonzero, the ratio

```text
Q=D^(1/4)R_a/Gamma_a=D^(1/4)z/3=c sigma/nu                 (B33.2)
```

is multiplier-independent. Its intrinsic full-state extension, not the measured quotient at a
zero gap, obeys the energy consequence

```text
integral Q^2 dtheta<=C_sigma^2 K_phys(t_0)/nu^2.            (B33.3)
```

The exact amplitude dynamics also give the sharp scalar inequality

```text
(log c)_theta=Q D^(3/4)-D<=27 Q_+^4/256.                   (B33.4)
```

Thus a finite `L^4_theta` history of `Q_+` forces a physical-amplitude bound and ordinary strong
continuation. Energy supplies only `L^2_theta`, not this critical `L^4` record. When `S<=0`, the
amplitude strictly decreases, so dangerous growth remains confined to positive stretching.

B30's P1 acts on `J_q=D^(1/4)R_q=Gamma_qQ`, whereas energy acts on `Q`. There is no current upper
history estimate for `Gamma_q`. Even granting the stronger hypothetical situation in which P1 and
global `L^2` concern the same scalar does not close the gap: the analytic family

```text
J_A(theta)=A sech(A^4(theta-theta_0)),       q_A=A^2
```

has uniform P1 constant, `||J_A||_2^2=2/A^2`, and `||J_A||_infinity=A`. The genuinely sufficient
input is the parabolic Morrey record `sup q^2 integral_window |J_q|^2`, restricted to eligible
full windows. Under P1 that record controls eligible centers; conversely a pointwise bound on the
larger union of their windows controls the record. This two-domain comparison becomes an
equivalence only with additional window stability or a full-interval pointwise bound. Endpoints
and bank switches still require one-sided estimates or traces. These scalar spikes are not claimed
to be Navier--Stokes trajectories.

Two independent hostile reviews re-derived every physical factor, the `nu^(-2)` energy constant,
the sharp `27/256` optimizer, the hyperbolic P1 constant, the invariant sublattice, and the
nonpositive-stretching sign. Review repairs separated `Q` from `J`, restricted Morrey quantifiers
to eligible full windows, exercised signed multipliers and zero gaps, and corrected the source of
the amplitude tautology and the window-hull quantifier. The focused B33 module returns `8 passed`;
the B29--B33 adjacent gate
returns `38 passed`. Ruff, focused formatting, strict mypy, and `git diff --check` are clean. The
final B33 proof and test hashes are

```text
e105d439bdc9d17b43ea0552ff8d9ab600b942bc95f8975ae2a23ff9232387bb
bc8a5323f2e497f5c8495d7962dc1312c8bff1b067506fef4681fd815f283e5b
```

Repository-wide B33 integration is not claimed. B33 proves a conditional critical scalar
criterion and two observation obstructions; it does not produce the `L^4` or Morrey estimate,
justify a weak enstrophy chain rule, control terminal windows, prove global regularity, or solve
the Clay problem.

### Breakthrough-34 temporal-Bernstein initial-jet obstruction

The [initial-jet theorem](proofs/temporal-bernstein-initial-jet-obstruction.md) first records the
elementary implication behind the most direct P1 proof. On a centered window of half-width
`h=c_0q^(-2)`, every scalar `J in H^1` obeys

```text
|J(theta_*)|^2
 <=h^(-1) integral |J|^2+2h integral |J_theta|^2.           (B34.1)
```

Therefore a cutoff-uniform temporal Bernstein estimate
`integral |J_theta|^2<=Lambda_0^2q^4 integral |J|^2` would imply P1. The stronger pointwise route
`|J_theta|<=Lambda_0q^2|J|` is false.

The exact counterfamily augments the B13 positive-stretching datum `w_0` by an isolated plane wave
at `+/-n e_1` with rational coefficients

```text
a_n=(n^2-1)/(n^2+1),              b_n=2/(n^2+1),
w_n=a_nw_0+b_ne_n.
```

The Pythagorean identity `a_n^2+n^2b_n^2=1` keeps unit normalized enstrophy. At the single fixed
cutoff `q=3`, the whole family has

```text
D_n<331/42<9=q^2,
sigma_n>=sigma_0>0,
delta_3>=(23/84)(12/13)^2>0.                              (B34.2)
```

Choosing the common physical amplitude `c_n=nu sqrt(168)` makes every initial shape jet exactly
rational. Direct Fourier convolution and linearization prove

```text
D_n->331/42,                 (D_n)_theta/n^2->-8,

boxed:
(log J_3)_theta/n^2->-84/331.                              (B34.3)
```

All other logarithmic terms remain bounded. Hence no resolution-independent constant can satisfy
the pointwise temporal-Bernstein estimate, even with fixed eligible `q`, positive stretching
efficiency, and positive gap. This is an actual family of smooth Navier--Stokes initial data, not a
scalar surrogate.

The conclusion is intentionally narrower than P1. An order-`n^2` initial derivative can relax on
an order-`n^(-2)` interval, so B34 neither falsifies the integrated Bernstein estimate nor the
reverse-Holder theorem. Two hostile reviews independently re-derived the support separation,
normalization, rate limit, and bounded remainder terms. Their only finding was shared derivative-
oracle verification; exact polynomial coefficient extraction now independently checks the
stretching, low-flux, and dissipation derivatives. The focused B34 module returns `6 passed`; the
B29--B34 adjacent gate returns `44 passed`. Ruff, focused formatting, strict mypy, and
`git diff --check` are clean. The B34 proof and test hashes are

```text
aa3f536eea62f7c457b7a400e62ae203e49c91c77115fc3876153424fafcc249
c95c6563e4e1b502c6ed9018b63786243057367215768cd0285edb55ed66c49a
```

Repository-wide B34 integration is not claimed. The remaining route must prove an integrated
Harnack/Morrey mechanism that survives arbitrarily fast harmless initial relaxation; no weak
chain rule, terminal estimate, continuation theorem, global-regularity proof, or Clay solution
follows from B34.

### Breakthrough-34 integrated replay

The repository-wide replay was pinned to theorem checkpoint
`849b151b9231962327fb39b0ffdee03b65d8819e`. The tracked manifest contains 82 `test_*.py`
modules and collects 645 tests. One pinned-venv pytest process per sorted module ran with 32-way
concurrency; every process exited zero. The aggregate is

```text
644 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census. Repository-wide Ruff lint
passed. Strict mypy succeeded across 101 tracked Python files. The strict README audit and
`git diff --check` returned no finding. The exact tracked-tree format diagnostic preserved the
historical baseline: 38 files would be reformatted and 63 files were already formatted. No
unrelated bulk formatting was applied.

The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. This integrates the universal flat-top commutator, physical
critical quotient, parabolic-Morrey audit, and temporal-Bernstein initial-jet obstruction with the
entire prior exact archive. It does not prove the integrated P1 estimate, a critical Morrey or
`L^4` history, weak compactness, terminal control, global regularity, or a Clay solution.

### Breakthrough-35 oriented variation and three-jet heat-layer frontier

The [oriented-variation theorem](proofs/oriented-log-variation-fast-layer-frontier.md) replaces
the false two-sided pointwise derivative route with a strictly weaker sufficient condition. If
`J>0` is absolutely continuous on the centered window and

```text
V_+(theta,h)=integral_(theta-h)^theta ((log J)_s)_+ ds,
```

then direct integration gives

```text
J(theta)^2
 <=exp(2V_+(theta,h))h^(-1)integral_(theta-h)^theta J(s)^2 ds. (B35.1)
```

Thus `h=c_0q^(-2)` and a cutoff-uniform bound `V_+<=V_0` imply centered P1 with constant
`exp(2V_0)/c_0`. This is a sufficient route, not a necessary characterization of arbitrary P1
signals. It applies on eligible B30 components with `sigma>0` and `Gamma_q>0`; zeros, sign
switches, endpoints, and weak traces remain separate.

An exact triangular multilayer signal shows why net signed logarithmic variation cannot replace
`V_+`. With

```text
A_m=2^m,      q_m=A_m^2,      h_m=A_m^(-4),
w_m=A_m^(-8), epsilon_m=A_m^(-4),
```

the endpoint log change is zero while

```text
q_m^2 integral J_m^2=O(A_m^(-2)),        J_m(0)^2=A_m^2. (B35.2)
```

Positive and negative variations are both `5log A_m`; their cancellation erases precisely the
residence-time information needed by P1. This is scalar logic, not a Navier--Stokes cascade.

For B34's actual smooth rational Fourier initial data, exact Taylor recursion through order four
has generic support sizes `10,38,130,358,812`. A separate leading ledger proves, for `k=1,2,3`,

```text
P_n^(k)(0)=672(-2)^k n^(2k)+O(n^(2k-2)),

(log X_n)^(k), (log T_n)^(k), (log delta_(3,n))^(k)
 =O(n^(2k-2)).                                            (B35.3)
```

Consequently the first three scaled centered-signal jets are exactly

```text
n^(-2k) partial_theta^k log J_3(0)
 ->(-84/331, 27384/109561, 273840/36264691).              (B35.4)
```

They match the first three derivatives of the candidate fast layer

```text
L(s)=(1/4)log[(163+168exp(-2s))/331],       s=n^2theta.    (B35.5)
```

The candidate has only the bounded total drop `(1/4)log(163/331)` and retains the positive factor
`(163/331)^(1/4)`. This explains how B34's order-`n^2` negative initial rate can be harmless on an
order-`n^(-2)` heat layer. It remains a finite-jet conclusion: uniform profile convergence,
sideband and return bounds, positive denominator persistence, and the bridge from the rescaled
layer to the fixed `q=3` window have not been proved.

Three independent hostile reviews re-derived the variation orientations, scalar bump, physical
logarithm, Taylor recurrence, leading ledger, heat fractions, and finite-shell sign obstruction.
Repairs closed the endpoint domain, qualified gap positivity, made one-sided BV explicitly
sufficient rather than necessary, split the nonlinear target into fast-layer and post-layer
regimes, and replaced a weak modest-`n` regression with direct bilinear convolution and
discriminating exact asymptotic checks. The focused B35 module returns `8 passed`; the B29--B35
adjacent gate returns `52 passed`. Ruff, focused formatting, strict mypy, and `git diff --check`
are clean. The final B35 proof and test hashes are

```text
6a5181f94b3cb697f2e837e90c61755ecaea0770386029c6a949354cb147109e
e69c26bc571cd26adc6102fc2ef35959362cac12821e1740162bbd965c76194f
```

Repository-wide B35 integration is not yet claimed. B35 proves a new sufficient scalar route and
three exact Navier--Stokes jets; it does not prove the required one-sided variation bound, actual
interval convergence, P1, critical Morrey control, weak stability, continuation, global
regularity, or a Clay solution.

### Breakthrough-35 integrated replay

The repository-wide replay was pinned to theorem checkpoint
`08495d1289ba0ff265d2fabbe7d32071e132c99d`. The tracked manifest contains 83 `test_*.py`
modules and collects 653 tests. One pinned-venv pytest process per sorted module ran with 32-way
concurrency; every process exited zero. The aggregate is

```text
652 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census. Repository-wide Ruff lint
passed. Strict mypy succeeded across 102 tracked Python files. The strict README audit and
`git diff --check` returned no finding. The exact tracked-tree format diagnostic preserved the
historical baseline: 38 files would be reformatted and 64 were already formatted. No unrelated
bulk formatting was applied.

The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

with all four compilers exiting zero. The pre-existing untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`; no root-writing scanner
was run. This integrates the oriented-variation theorem and exact heat-layer jets with the prior
archive. It does not prove their missing nonlinear interval bridge, P1, global regularity, or a
Clay solution.

### Breakthrough-36 actual heat layer and family-specific P1 closure

The [B34-family closure theorem](proofs/b34-heat-layer-p1-closure.md) proves that the obstruction
family from B34 is not a counterfamily to P1. Exact orthogonality first gives

```text
||w_n-w_0||_2^2=856/(n^2+1)^2,
||w_n-w_0||_(Hdot^1)^2=672/(n^2+1),

||w_n||_(Hdot^1)^2=168,
||w_n||_(Hdot^2)^2
 =652a_n^2+168n^4b_n^2<1324.                              (B36.1)
```

The uniform `H^2` bound supplies one common local strong interval. The Sobolev product and heat
estimates

```text
||N(f)||_(H^1)<=C_N||f||_(H^2)^2,
||exp(-tLambda)g||_(H^2)<=C_Ht^(-1/2)||g||_(H^1)
```

then turn the mild equation into the explicit actual-trajectory decomposition

```text
x_n(s/n^2)=w_0+b_nexp(-s)e_n+rho_n(s),

sup_(0<=s<=S)||rho_n(s)||_(H^2)
 <=[2||w_0||_(H^2)+S||w_0||_(H^4)]/n^2
   +2C_HC_NM^2sqrt(S)/n.                                  (B36.2)
```

The reference field in (B36.2) depends on `n` and retains order-one `H^2` high-mode mass; no false
strong convergence to a single field is claimed. Exact support separation instead gives its
scalar ledger

```text
bar X_n=168+168n^2b_n^2exp(-2s),
bar P_n=652+168n^4b_n^2exp(-2s),
bar T_n=2,       bar E_(3,n)=23,       bar F_(3,n)=0,
bar delta_(3,n)=46/bar X_n.                                (B36.3)
```

Uniform local Lipschitz control of these functionals on `H^2` balls proves the actual nonlinear
scalar limit

```text
J_(3,n)(s/n^2)/J_(3,n)(0)
 ->[(163+168exp(-2s))/331]^(1/4)                            (B36.4)
```

on every fixed rescaled interval. Thus B35's finite-jet candidate is the correct value profile.
The result does not control the profile's derivative or Jordan variation.

The bridge to a full common window takes `S_n=log n` and
`theta_n=(log n)/n^2`. The early-layer error is `O(sqrt(log n)/n)`, and the remaining high pair is
`O_(H^2)(n^(-1))` at `theta_n`. Hence `x_n(theta_n)->x_0(theta_n)` in `H^2`. A restarted `H^2`
difference estimate with a constant independent of `theta_n` transports that convergence through
a fixed B13 interval. The early exact profile and late stability combine to give common constants

```text
0<j_*<=J_(3,n)<=j^*,
T_n>0,       delta_(3,n)>0,       D_n<9                   (B36.5)
```

on `[0,h]` for all `n>=5`, after handling finitely many small indices by continuity. With
`c_0=9h`, this proves

```text
J_(3,n)(0)^2
 <=[(j^*)^2/(c_0j_*^2)] 3^2
   integral_0^(c_0 3^(-2)) J_(3,n)(theta)^2 dtheta.        (B36.6)
```

This is a genuine family-uniform forward P1 at the launch endpoint. Its fixed `q=3` condition is
the `eta=1` scale condition with actual family-specific gap floors. It does not supply B30's
general coercive `eta`, cutoff or Galerkin uniformity, an arbitrary-trajectory P1 theorem, weak
stability, or terminal control.

Three independent hostile reviews re-derived the mild estimate, scalar ledger, logarithmic bridge,
moving restart, finite-index reduction, and P1 constant. Repairs distinguished the `n`-dependent
field reference from scalar convergence, qualified the `eta=1` condition, made the scalar transfer
uniformly locally Lipschitz, displayed the restart Gronwall constant, narrowed the exact-support
test scope, and added absolute and nonzero-flux regressions that detect signal factors, powers,
and signs. The focused B36 module returns `11 passed`; the B29--B36 adjacent gate returns
`63 passed`. Ruff, focused formatting, strict mypy, and `git diff --check` are clean. Final B36
hashes are

```text
06b6feefa42d04dbd64609026565febcb6de8cd7c167bf460ef10a4a440421bc
d5423d707029a8bffa96ef8e7fa0ae4d1c8f8e25af7d7231bd196b5c88bd1439
```

Repository-wide B36 integration is not yet claimed. B36 closes the B34 counterfamily and proves
its actual scalar heat profile; it does not prove the general P1 or one-sided-variation estimate,
continuation, global regularity, or a Clay solution.

### Breakthrough-36 integrated replay

The theorem checkpoint is `3b40ff1d7262e13448e013ec19bb100f98265db1`. The manifest now has 84
test modules and 664 collected tests. One pinned-venv pytest process per sorted module ran with 32
concurrent workers; every process exited zero, giving

```text
663 passed, 1 expected skip.
```

The unchanged skip is the opt-in size-ten census. Repository Ruff passed, strict mypy passed all
103 tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic remained a baseline observation only: 38 historical files would reformat and
65 files were already formatted. All four finite-support native verifiers rebuilt under C++20,
OpenMP, strict warnings, shadow warnings, and warnings as errors.

The pre-existing untracked Pydantic inventory was not scanned or modified. Its SHA-256 remains
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates the
actual heat-layer profile and family-specific P1 theorem with the prior archive. It does not make
P1 cutoff-uniform or weakly stable, prove continuation or global regularity, or solve the Clay
Millennium problem.

### Breakthrough-37 capped H1 neighborhoods and the planar P1 boundary

The [capped-neighborhood theorem](proofs/h1-compact-h2-bounded-p1-neighborhood.md) removes the
isolated-wave structure from B36. Fix any smooth positive-stretching datum `w_*`, an inhomogeneous
`H^2` cap `M_0>||w_*||_(H^2)`, and `eta>=1`. There are packet-dependent `h,q,epsilon>0` such that
every datum `u_in` with

```text
||u_in||_(H^2)<=M_0,             ||u_in-w_*||_(H^1)<=epsilon
```

has one common strong interval `[0,h]` on which

```text
T>=t_->0,       B_q:=2TE_q/X-F_q>=b_->0,
D<=(q/eta)^2,                 0<j_-<=J_q<=j_+.             (B37.1)
```

The mechanism is compactness strictly below `H^2`. Uniform local `H^2` theory and the mixed
difference estimate

```text
||N(x)-N(x_*)||_2<=C_M||x-x_*||_(H^1)
```

give uniform `H^1` stability. Interpolation yields uniform `H^(3/2)` convergence, which is exactly
enough for continuity of the vorticity-stretching cubic by `H^(1/2)->L^3`. At fixed cutoff,

```text
F_q(u)=integral u tensor u : grad P_qu
```

is locally Lipschitz even in `L^2`, with a constant allowed to depend on `q`. Although `P` need not
converge, the `H^2` cap and an `X` floor bound `D`. The cutoff is chosen after that packet bound so
that P2 holds and after using `E_q->||w_*||_2^2/2`, `F_q->0` to obtain a positive base gap. The
division-free formula

```text
J_q=P^(1/4)X^(-5/4)B_q
```

then has two-sided bounds, proving every contained fixed-`q` forward or centered P1 window. For a
sequence `w_n->w_*` in `H^1` with a uniform `H^2` bound, the same statement holds for a tail; an
uncontrolled finite prefix is deliberately excluded.

Positive stretching is a sharp boundary for this local theorem. The exact planar family with

```text
p=(0,1,0),       k=(n,n,0),       ell=(-n,1-n,0),
hat u_n(p)=(1,0,0),
hat u_n(k)=n^(-3)(-n,n,0),
hat u_n(ell)=i n^(-3)(n-1,-n,0)
```

and Hermitian conjugates converges in `H^1` and stays uniformly bounded in `H^2`. With
`lambda_n=2n^2-2n+1`, exact convolution gives

```text
X_n=2+8/n^2+2lambda_n^2/n^6,
P_n=18+2lambda_n^3/n^6,
E_q=1,       T_n=0,       F_q=2(2n-1)/n^5.                (B37.2)
```

Planarity and the `x`-frequency sublattice `n Z` persist under the actual equation. The nonzero
part satisfies

```text
||h_n(theta)||_2^2<=8n^(-4)exp(-n^2theta),
|F_q(theta)|<=C_(q,M)n^(-4)exp(-n^2theta).
```

Consequently `J_q(0)^2>=sqrt(32/27)n^(-8)` while its fixed parabolic-window mass is
`O(n^(-10))`; the forward-P1 ratio is bounded below by `c_(q,M)n^2`. A fixed sufficiently large
`q` also enforces P2 for the tail, so this failure comes from `T=0`, not scale ineligibility. It is
outside B30's positive-stretching chart and is not a counterexample to B30.

Three hostile reviews independently checked the functional analysis, Fourier ledger, dynamical
planar estimate, cutoff order, P1 constants, and truth boundary. Repairs replaced an incorrect
`H^2 x H^2 -> H^1` stability justification by the mixed `L^2` estimate above, narrowed an
asymptotic phrase to the proved quadratic lower bound, removed a notation collision, restricted
the cutoff quantifier, and added an absolute rational `J_q(0)^4` regression. The focused module
returns `11 passed`; the B29--B37 adjacent gate returns `74 passed`; repository Ruff, strict mypy
over 104 source files, focused formatting, and `git diff --check` are clean. The theorem checkpoint
is `7ad70d4e3d387f214aa1ddb655a858c92dcb875b`; final hashes are

```text
e429db3f40928ca404dbea5ffaab0843cf841c6a67e92cc2307d15191eb20265
e4a302a7813f95d6dcf31d38fef89822050e9b1b5b8db3981c2953f3e5f8758f
```

Repository-wide B37 integration is not yet claimed. The new theorem isolates the next loss of
compactness: any genuinely global route must survive unbounded `H^2`, cutoff-dependent constants,
and approach to the boundary `T=0`. It does not supply weak compactness, terminal control,
continuation, global regularity, or a Clay solution.

### Breakthrough-37 integrated replay

The theorem checkpoint is `7ad70d4e3d387f214aa1ddb655a858c92dcb875b`. The manifest now has 85
test modules and 675 collected tests. One pinned-venv pytest process per sorted module ran with 32
concurrent workers; all processes exited zero, giving

```text
674 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed, strict mypy passed all 104
tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic preserved the historical 38-file reformat baseline, with 66 files already
formatted. All four native support verifiers rebuilt with C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The pre-existing untracked Pydantic inventory was neither scanned nor modified. Its SHA-256 is
still `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates
the capped-neighborhood theorem and planar boundary with the prior archive. It does not turn the
packet-dependent cutoff into a scale-uniform estimate or close the weak, terminal, continuation,
global-regularity, or Clay gaps.

### Breakthrough-38 launch-positive 2D3C forward-endpoint obstruction

The [2D3C endpoint theorem](proofs/launch-positive-2d3c-forward-p1-obstruction.md) closes one of
B30's proposed repairs negatively. It constructs actual smooth trajectories whose launch has
`T>0` and `delta_q>0`, whose entire fixed forward window obeys P2, but whose division-free forward
P1 ratio diverges. At unit viscosity the physical signal is exactly B30's signal:

```text
B_q=2TE_q/X-F_q,       XR_q=B_q,
J_q=P^(1/4)X^(-5/4)B_q=D^(1/4)R_q.                         (B38.1)
```

For `n>=5`, take

```text
p=(0,1,0),       k=(n,n,0),       ell=(-n,1-n,0),
hat u_n(p)=(1,0,0),
hat u_n(k)=n^(-3)(-n,n,n),
hat u_n(ell)=i n^(-3)(n-1,-n,-n),
```

with Hermitian conjugates. The fields are transverse, independent of the third coordinate, and
their `x` frequencies lie in `n Z`. With `lambda_n=2n^2-2n+1`, exact convolution gives

```text
X_n=2+12/n^2+2lambda_n/n^4+2lambda_n^2/n^6,
P_n=26+2lambda_n^2/n^4+2lambda_n^3/n^6,

E_q=1,       T_n=2(2n-1)/n^3,
F_(q,n)=2(2n-1)/n^5=T_n/n^2,
delta_(q,n)=2/X_n-1/n^2>47/75.                             (B38.2)
```

Thus `2<X_n<3`, `26<P_n<50`, `D_n<25`, `B_(q,n)>n^(-2)`, and

```text
J_(q,n)(0)^2>sqrt(26/243)n^(-4)>5/(27n^4).                 (B38.3)
```

The data converge strongly in `H^1` to the low shear and remain uniformly bounded in `H^2`.

The dynamic part uses no ideal heat approximation. Split the actual solution into its `x` average
and nonzero part, `u_n=L_n+h_n`. The invariant 2D3C subspace and `n Z` lattice give

```text
||h_n(theta)||_2^2<12n^(-4)exp(-n^2theta).                 (B38.4)
```

The 2D3C stretching identity has no pure-low or one-high terms. Two-dimensional interpolation and
the common `H^2` cap yield

```text
|T_n(theta)|<=C_Mn^(-2)exp(-n^2theta/2),
|F_(q,n)(theta)|<=C_(q,M)n^(-4)exp(-n^2theta),
|J_(q,n)(theta)|<=C_(q,M)n^(-2)exp(-n^2theta/2).            (B38.5)
```

Consequently

```text
integral_0^(c_0q^(-2))J_(q,n)^2<=C_(q,M)n^(-6),

J_(q,n)(0)^2/[q^2 integral J_(q,n)^2]>=c_(q,M)n^2.         (B38.6)
```

For fixed `eta,c_0`, first obtain the common local bound, then choose one fixed
`q>=max{eta sqrt(D_*),sqrt(c_0/H),1}`, and only then take `n>q`. This makes P2 valid on the whole
forward window while (B38.6) defeats every universal forward constant.

The orientation and chart boundaries are decisive. This is a launch or starting-epoch forward
obstruction. B30's literal P1 is centered at an interior time and remains open. Exact positivity
of `T,delta_q` is proved at launch, not throughout the window; a forward theorem assuming a full
positive chart is not refuted. Moreover `sigma=T/(XP)^(3/4)->0`, so B29's conditional amplitude
theorem with a uniform `sigma_0>0` is untouched.

Three hostile reviews independently checked the Fourier ledger, B30 normalization, 2D3C energy
identity, interpolation exponents, flux support, P2 quantifiers, and scope. Repairs restricted
“epoch endpoint” to its left/starting orientation, connected a rational `J^2` lower certificate
to the exact ledger, tied the decay envelope to that ledger, and added exact radical-free
`D,Gamma,R,J` regressions. All repaired re-reviews are clean. The focused module returns
`11 passed`; B29--B38 returns `85 passed`; repository Ruff, focused formatting, strict mypy over
105 source files, and `git diff --check` are clean. The theorem checkpoint is
`3ade07ba5a8fc1d06fbc3033640eb52ef87ab5d0`; final hashes are

```text
2a7e0cb31f28125424bb5b5f3bd0cfdbbb22d98c03a844f189aab64a2f434da6
6ab95ef0d4acb75722b02877213c3371596256a5b5e65136f298dacbdc5bc23a
```

Repository-wide B38 integration is not yet claimed. B38 removes a tempting one-sided restart
route; it does not settle centered P1, cutoff-uniform Morrey control, weak compactness, terminal
continuation, global regularity, or the Clay problem.

### Breakthrough-38 integrated replay

The theorem checkpoint is `3ade07ba5a8fc1d06fbc3033640eb52ef87ab5d0`. The manifest now has 86
test modules and 686 collected tests. One pinned-venv pytest process per sorted module ran with 32
concurrent workers; every process exited zero, giving

```text
685 passed, 1 expected skip.
```

The unchanged skip is the opt-in size-ten census. Repository Ruff passed, strict mypy passed all
105 tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic preserved the 38-file historical reformat baseline, with 67 files already
formatted. All four native support verifiers rebuilt under C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The pre-existing untracked Pydantic inventory was not scanned or modified. Its SHA-256 remains
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates the
launch-positive forward obstruction with its exact endpoint scope. It does not convert that result
into a centered counterexample or close any weak, terminal, continuation, global-regularity, or
Clay bridge.

### Breakthrough-39 centered-P1 compact-core exclusion

The [compact-core theorem](proofs/centered-p1-compact-core-exclusion.md) converts B37--B38 into an
exact loss-of-compactness alternative for any hypothetical centered-P1 countersequence. Normalize
at the center of each window by

```text
c_n=sqrt(X(u_n(theta_n))),
w_n(s)=u_n(theta_n+s)/c_n,
w_(n,s)=c_nN(w_n)-Lambda w_n,       X(w_n(0))=1.           (B39.1)
```

This fixed amplitude normalization is not a Navier--Stokes scaling symmetry. The centered-P1
ratio is unchanged because the division-free signal scales linearly. At the normalized center put

```text
D_n=P(w_n(0)),
mu_n=J_(q_n)(w_n(0))=D_n^(1/4)B_(q_n)(w_n(0)).             (B39.2)
```

The intrinsic margin `mu` remains defined on chart-boundary limits. Wherever `T!=0`, it is exactly
`sigma_nGamma_n`. Fixing finite `Q,C,D_bar` and positive `mu_0,c_0`, every centered window with

```text
1<=q_n<=Q,       0<c_n<=C,       1<=D_n<=D_bar,
mu_n>=mu_0                                                   (B39.3)
```

obeys centered P1 with one constant depending only on those five parameters. The center data have

```text
D_n<=||w_n(0)||_(H2)^2<=D_n+3,                             (B39.4)
```

so they are precompact in `H1`. The proof also closes the coefficient limit `c_n->c_*`, including
the heat endpoint `c_*=0`, using

```text
||cN(f)-dN(g)||_2
 <=C_(C,M)||f-g||_(H1)+C_M|c-d|.                           (B39.5)
```

Uniform `H1` stability and the common `H2` cap give `H3/2` continuity of stretching. Bounded
cutoffs contain only finitely many projectors, so their low energy and flux are uniformly
continuous as well. The center margin therefore persists on one forward time `h`. With

```text
ell=min{h,c_0/Q^2},
C_P1=j_+^2/(ell j_-^2),                                   (B39.6)
```

the interval `[0,ell]` lies in the right half of every centered window and supplies the P1
history lower bound. No backward evolution from the center is used.

Consequently every centered-P1 countersequence in the positive signal component must satisfy

```text
q_n+c_n+D_n+mu_n^(-1)->infinity.                           (B39.7)
```

If full-window P2 holds and the physical kinetic energy at each center has a common ceiling,
bounded `q_n` bounds both `D_n` and `c_n`; the alternative reduces to

```text
q_n+mu_n^(-1)->infinity.                                   (B39.8)
```

For the smallest eligible dyadic cutoff, cutoff escape is equivalent to `D_n->infinity`, hence
to loss of normalized `H2` compactness. If the separate B29 margins
`sigma_n>=sigma_0>0` and `Gamma_n>=gamma_eta>0` hold, margin collapse is excluded and only that
ultraviolet escape remains. Arbitrary nonminimal cutoffs retain a distinct over-resolution escape.

B38 exactly demonstrates that the signal floor is not supplied by the other compact-core bounds:

```text
D_n->25,                     Gamma_n->25,
n^2sigma_n->2/(5sqrt(10)),   n^2mu_n->sqrt(10).             (B39.9)
```

That family is a forward endpoint obstruction, not a centered countersequence. It proves a
genuine margin-collapse mechanism but neither theorem-level necessity of a positive `mu_0` for
centered P1 nor sufficiency of margin collapse for centered failure.

Three hostile reviews independently checked the normalization, varying-coefficient heat limit,
compactness, projector quantifiers, common right-half interval, energy/P2 reduction, dyadic
selector, B38 asymptotics, and truth boundary. The reviews found one missing coefficient-forcing
term, one B38 scope overclaim, and three executable-regression gaps. All were repaired; the final
hash spot check is clean. The focused module returns `17 passed`; B29--B39 returns `102 passed`;
repository Ruff, focused formatting, strict mypy over 106 source files, and `git diff --check` are
clean. The theorem checkpoint is `8b2e982a2c95921be5768cce27b1477ac0641cc1`; final hashes are

```text
ca9ae56ec377caa47116bf0942a9a50e0fdef69179fe85985c4a6a4a3b4bc4e1
eb84f864b38b2576a671037cfe5973a292d3300856fb7b3bf907241adba01867
```

This is a rigorous exclusion theorem and a sharper search boundary. It is not a proof of centered
P1, a cutoff-uniform residence theorem, a critical Morrey bound, terminal continuation, global
regularity, or the Clay problem.

### Breakthrough-39 integrated replay

The theorem checkpoint is `8b2e982a2c95921be5768cce27b1477ac0641cc1`. The manifest now contains
87 test modules and 703 collected tests. One pinned-venv pytest process per sorted module ran with
32 concurrent workers; all processes exited zero, giving

```text
702 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed, strict mypy passed all 106
tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic preserved the historical 38-file reformat baseline, with 68 files already
formatted. All four native support verifiers rebuilt under C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The pre-existing untracked Pydantic inventory was not scanned or modified. Its SHA-256 remains
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates only
the centered compact-core exclusion. It forces the next search into normalized ultraviolet escape
or intrinsic signal-margin collapse; it does not close either route or prove global regularity.

### Breakthrough-40 critical rescaling and bounded-coefficient residence

The [critical-rescaling theorem](proofs/critical-rescaled-centered-p1-residence.md) attacks B39's
ultraviolet branch without taking a weak limit. For a center-normalized trajectory

```text
w_s=cN(w)-Lambda w,             X(w(0))=1,
```

and a cutoff `q`, put

```text
Omega_q=(R/(2pi q Z))^3,
tau=q^2s,
V(y,tau)=q^(-1/2)w(y/q,tau/q^2),
alpha=c/sqrt(q).                                             (B40.1)
```

The expanding torus uses the fixed-density pairing `(2pi)^(-3) integral_(Omega_q)`, not its
per-volume average. Direct scaling gives

```text
V_tau=alpha N(V)-Lambda V,
X_V=X_w,                    P_V=q^(-2)P_w,
T_V=q^(-3/2)T_w,
E_1=q^2E_q,                 F_1=q^(1/2)F_q,
L_1=L_q.                                                   (B40.2)
```

The bracket scales by `sqrt(q)` while `P^(1/4)` scales by its reciprocal. Consequently both the
signal and its complete centered history are invariant:

```text
mathcal J_1(V)=J_q(w),
integral_(-c_0)^(c_0)mathcal J_1^2dtau
 =q^2 integral_(-c_0q^-2)^(c_0q^-2)J_q^2ds.               (B40.3)
```

For the smallest eligible member of a fixed dyadic bank, the rescaled center palinstrophy
`d=D/q^2` lies in one compact positive shell. Above the base cutoff,

```text
1/(4eta^2)<d<=1/eta^2.                                     (B40.4)
```

The base branch has the separate lower bound from normalized mean-zero data.

Fix positive center margins `sigma>=sigma_0` and `Gamma_q>=gamma`. If

```text
alpha=c/sqrt(q)<=A,                                        (B40.5)
```

scale-uniform homogeneous Sobolev estimates on `Omega_q` give one common `Hdot2` interval and

```text
||V(tau)-V(0)||_(Hdot1)<=C_A tau^(1/2),
||V(tau)-V(0)||_(Hdot(3/2))<=C_A tau^(1/4).                (B40.6)
```

The second estimate preserves the positive stretching floor. The critical stretching inequality
then gives a positive palinstrophy floor. The sharp unit-cutoff flux has the tail representation
`F_1=-b(V,V,Q_1V)`, is bounded, and is locally Lipschitz in `Hdot1`. Although the rescaled low
energy `E_1` may be arbitrarily large, its derivative is uniformly bounded:

```text
(E_1)_tau=alpha F_1-L_1.                                  (B40.7)
```

Writing `A_V=2T_V/X_V` and `mathcal B_1=A_VE_1-F_1`, the exact relative identity

```text
mathcal B_1(tau)
 =r mathcal B_1(0)+(r-1)F_1(0)
  +A_V(tau)[E_1(tau)-E_1(0)]-[F_1(tau)-F_1(0)],
r=A_V(tau)/A_V(0),                                        (B40.8)
```

removes every dependence on an upper bound for `E_1(0)`. It gives one common right-half interval
on which `mathcal J_1(tau)>=kappa mathcal J_1(0)>0`, and therefore a cutoff-uniform centered-P1
constant.

The exact countersequence consequence is

```text
boxed:
c_n/sqrt(q_n)->infinity.                                  (B40.9)
```

Thus B39's positive-margin alternatives collapse to a supercritical physical-amplitude/cutoff
regime. A common physical kinetic-energy ceiling does not close it:

```text
c_n^2<=2K_0D_n<=2K_0q_n^2/eta^2,
alpha_n^2<=2K_0q_n/eta^2.                                 (B40.10)
```

This is the first unavoidable nonlinear coefficient after critical rescaling. Bounding it by an
amplitude theorem would be circular.

The packet also isolates the required temporal geometry. Any launch family converging uniformly
to one fixed self-similar fast profile has a bounded centered ratio because window containment and
the `q^2` factor cancel its rate acceleration. An exact abstract depth-`d` causal chain instead has

```text
a_d(t)=exp(-K^2t)(K^2t)^d/d!,
q_d^2=c_0K^2/d,
R_d>=exp(-2d)2^(2d+1)d^(2d+1)/[c_0(2d)!]
    ~sqrt(d)/(c_0sqrt(pi)).                                (B40.11)
```

This proves that growing delay relative to local width is an algebraically sufficient scalar
mechanism. It is an acceptance oracle, not a Navier--Stokes construction. A genuine Fourier
realization must still exclude shorter Hermitian convolution words, isolate the terminal signal,
and preserve P2 plus positive chart margins.

Three hostile reviews independently re-derived every scaling power, the expanding-torus constants,
minimal shell, stretching and flux continuity, large-`E_1` algebra, energy ceiling, subsequence
logic, and causal-chain asymptotics. Repairs made the fixed-profile convergence uniform, separated
finite profiles from their limits, narrowed the temporal claim, stated the mean-zero hypothesis,
displayed (B40.8), and added exact rejection and recurrence/moment tests. All final reviews are
clean. The focused module returns `22 passed`; B29--B40 returns `124 passed`; Ruff, focused
formatting, strict mypy over 107 source files, and `git diff --check` are clean. The theorem
checkpoint is `cf8ac4cbbfbb8beb864b69486e20b81408036b69`; final hashes are

```text
e586a57180bb75d339ff2336152943e076bf857cd288484ba1307f5ede54c52a
fbc3cd5e9abc37ed284d4ca7db00b367482b124eb91b577e20424317bde68d5e
```

This is a cutoff-uniform residence theorem under the bounded critical coefficient (B40.5). It is
not an unconditional proof of centered P1, a construction of the remaining countersequence, a
critical Morrey theorem, terminal continuation, global regularity, or a Clay solution.

### Breakthrough-40 integrated replay

The theorem checkpoint is `cf8ac4cbbfbb8beb864b69486e20b81408036b69`. The manifest now contains
88 test modules and 725 collected tests. One pinned-venv pytest process per sorted module ran with
32 concurrent workers; every process exited zero, giving

```text
724 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed, strict mypy passed all 107
tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic preserved the historical 38-file reformat baseline, with 69 files already
formatted. All four native support verifiers rebuilt under C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The unrelated untracked Pydantic inventory remains byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates the
bounded-critical-coefficient theorem and its exact escape boundary only. The regime
`c/sqrt(q)->infinity` and an actual growing-depth Fourier realization remain open.

### Breakthrough-41 Hermitian launch leakage obstructs the one-shell passive chain

B40 left a concrete construction problem rather than a qualitative slogan: realize a signal whose
first `d-1` jets vanish while a terminal mode appears after `d` causal steps. The most direct
candidate used a real one-shell 2D Euler base and one vertical passive-scalar seed. B41 separates
the spatial and dynamical questions exactly. The spatial word geometry succeeds through depths
three, four, and five, but Hermitian closure forces the full stretching signal to start at first
order for every nontrivial instance of the whole single-seed class.

At unit viscosity, let

```text
u=(v_1(x_1,x_2),v_2(x_1,x_2),b(x_1,x_2)),
v=grad^perp psi,       supp hat psi subset {|p|=r},
b_0=a exp(i k dot x)+conjugate(a)exp(-i k dot x),   |k|=R>r.
```

The one-shell vorticity is proportional to `psi`, so the horizontal Leray nonlinearity vanishes.
The resulting 2D3C field is an actual global-forward Navier--Stokes solution with

```text
v(t)=exp(-r^2t)v(0),       b_t+v dot grad b=Delta b.        (B41.1)
```

Put `H=-Delta` and `A(t)=-v(t) dot grad`. The vertical stretching is
`T_b=(Hb,A(t)b)`. Since `Hb_0=R^2b_0`, launch stretching vanishes. Direct differentiation along
the actual equation gives

```text
T_b'(0)=(A_0b_0,(H-R^2)A_0b_0)
        =4r^2|a|^2 sum_(p in P_+)|v_p dot k|^2>0.          (B41.2)
```

The strict inequality holds whenever the base transports the seed. The condition `R>r` prevents
children of `+k` from colliding with children of `-k`; within one source the shifts are injective.
For each real base pair `+-p`, the two radial defects sum to `2r^2`, and the `-k` seed doubles the
contribution. All base and scalar phases disappear into absolute squares. In the intended
same-radius case,

```text
|k+p|=|k|  implies
|k+p|^2-R^2=0,       |k-p|^2-R^2=2r^2.                   (B41.3)
```

Thus the desired edge has zero stretching, but its forced conjugate edge has the same coupling and
a positive defect. Removing that leakage also removes the desired transport.

For a sharp cutoff containing the horizontal base and excluding the seed and every first child,
the horizontal flux is identically zero and

```text
F_q(0)=F_q'(0)=0,
B_q'(0)=2E_q(0)T_b'(0)/X(0)>0,
J_q'(0)=2E_q(0)P(0)^(1/4)X(0)^(-9/4)T_b'(0)>0.            (B41.4)
```

The complete B30 division-free observable therefore has an unavoidable order-one jet. The exact
repository Fourier engine reconstructs one simultaneous two-base-pair packet with

```text
E_q=4,       X=138,       P=7474,       T_b'=976,
B_q'=3904/69,
(J_q')^4=54255322731118592/35452087835576229.              (B41.5)
```

Independent rational complex phases leave `T_b'=976`. This is an exact nonlinear/viscous replay,
not a scalar formula copied into the test.

The lattice candidate itself is genuine. With

```text
rho=(24+7i)/25,
k_j=25^(d-j)(24+7i)^j,
p_j=k_j-k_(j-1),
```

all `k_j` lie on the shell `|k_j|^2=25^(2d)`, all generators lie on
`|p_j|^2=2*25^(2d-1)`, and

```text
25p_(j+2)-48p_(j+1)+25p_j=0.                              (B41.6)
```

Gauss's lemma and the primitive minimal polynomial `25x^2-48x+25` exclude every nonzero generator
relation of coefficient `l1` norm at most ten. Exact breadth-first enumeration yields

| depth | intended vertex distances | shortest terminal words | signed sphere sizes |
| --- | --- | --- | --- |
| `3` | `0,1,2,3` | `6=3!` | `6,18,38` |
| `4` | `0,1,2,3,4` | `24=4!` | `8,32,88,192` |
| `5` | `0,1,2,3,4,5` | `120=5!` | `10,50,170,450,1002` |

Every shortest terminal word is a positive permutation of the generators, and only the prescribed
order remains on the high shell at every intermediate step. Spatial shortcuts therefore do not
explain the failure. Reality-driven off-shell leakage does. A radial observation has an additional
defect: because every intended vertex lies on the same high shell, it cannot isolate the terminal
from its predecessors.

Three hostile reviews independently re-derived the launch derivative, collision exclusion,
low-flux product rule, signal factors, minimal polynomial, shell identities, word distances, and
shortest-path counts. Repairs made unit viscosity and `A(t)` explicit, replaced a convention-
dependent vorticity sign, expanded the `F_q'(0)` derivation, restricted the cutoff claim to launch,
corrected relation wording to net signed multiplicities, fixed equation references, instantiated
actual complex phases, and froze the missing exact Cayley and signal literals. All final reviews
are clean. The focused module returns `22 passed`; B29--B41 returns `146 passed`; Ruff, focused
formatting, strict mypy, and `git diff --check` are clean. The theorem checkpoint is
`f8c073be40ac9797e687e0642d0f2ac7bee762bb`; final hashes are

```text
9abc3821d614db6507e7403bc77cff543ad76ca6b6deff6b2a0b7ef8f57738d2
821a55450550d6ffdcf8844ea779372f3844957e7db8b135a5902a5334124849
```

This closes the single-real-seed, real-one-shell 2D passive realization at every depth `d>=2`. It
does not exclude multi-seed dark-state cancellation, a genuinely three-dimensional helical base,
a non-passive construction, or another observation geometry. It proves neither centered P1 nor
its failure, supplies no critical Morrey record or terminal continuation, and does not establish
global regularity or solve the Clay problem.

### Breakthrough-41 integrated replay

The theorem checkpoint is `f8c073be40ac9797e687e0642d0f2ac7bee762bb`. The manifest contains 89
test modules and 747 collected tests. One pinned-venv pytest process per sorted module ran under
32-way concurrency; every process exited zero, giving

```text
746 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed, strict mypy passed all 108
tracked Python files, and `git diff --check` was clean. The format diagnostic preserved the exact
38-file historical baseline, with 70 files already formatted. The seven-, eight-, nine-, and
ten-representative native verifiers all rebuilt under C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The unrelated untracked Pydantic inventory remains byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates the
Hermitian single-seed obstruction only. The next exact question is whether a prepared multi-seed
high-shell packet can cancel every off-shell first child without also killing its intended
same-shell transport, or whether a convex-support/commutator argument excludes all such finite
dark states.

### Breakthrough-42 strict-dark classification and balanced second-jet obstruction

B41's positive first-jet formula used one scalar seed, where Parseval leaves no child collisions.
B42 resolves the first multi-seed split. For every finite real 2D base on one lower shell and
finite Hermitian scalar support on one higher shell, perfect cancellation of every off-radial
child is impossible unless transport vanishes. Signed radial defects can nevertheless balance:
an exact rational five-seed family has `T_b'(0)=0` and nonzero same-shell transport. On the
complete real amplitude sector containing that family, every nontrivial balanced scalar bends
into negative stretching at second order.

For the universal statement, let

```text
P=-P subset {|p|=r},       S_0=-S_0 subset {|k|=R},       0<r<R,
A=-grad^perp psi dot grad.
```

Here `P` is the actual finite base support and `S_0` is an ambient scalar support. Let `M_rad`
retain the coefficients of `Ab` outside the radius-`R` shell. Then

```text
boxed: ker M_rad=ker(A restricted to S_0).                 (B42.1)
```

If `P` contains two nonparallel Hermitian pairs, `M_rad` is injective. If `P={+-p_0}` is a shear,
the kernel consists exactly of scalar modes parallel to `p_0`, and every such mode has zero
transport.

The proof applies to the actual support of each putative kernel vector. Expose `P+supp b` by one
active scalar mode `k_0`. Its scalar face is the unique point `k_0`; every maximizing base mode
`p` gives a uniquely represented outward child. Darkness and actual support force
`det(p,k_0)=0`, so `p_0=(r/R)k_0` belongs to `P`. Repeating over the scalar support makes every
scalar direction a base direction. If the base has another direction, take an angular neighbor
`p_1` of `p_0` with gap at most `pi/2`. The chord face leaves only the possible collision

```text
k_1+p_0=k_0+p_1
 iff (R/r-1)(p_1-p_0)=0,                                  (B42.2)
```

which is impossible. The remaining unique child has positive radial defect and nonzero
coefficient. Thus only the transport-free shear kernel survives. The same conclusion holds for
the stronger map retaining every output outside the literal scalar support.

Exact regressions distinguish the proof boundaries. At `r^2=1,R^2=25`, the axis-cross base has
off-radial rank `12/12`; the one-pair shear has rank `10/12`, with precisely the two parallel
transport-free modes in its kernel. The diagonal-cross `r^2=2` base again has rank `12/12`.
Another packet cancels two contributions at one child but the complete matrix remains rank `4/4`.
An on-shell child outside the literal support is separately retained with exact coefficient seven.

The signed form is weaker than strict darkness:

```text
T_b'(0)=sum_m(|m|^2-R^2)|hat(A_0b)(m)|^2.                 (B42.3)
```

Use the real base coefficients

```text
hat v(-3,-1)=(1,-3),       hat v(-3,1)=(-1,-3),           (B42.4)
```

and their Hermitian conjugates, all on `r^2=10`. On `R^2=65`, assign real amplitudes

```text
(-8,-1):35,  (-8,1):35,  (-7,-4):5,  (-4,-7):7,  (-1,-8):16.
```

For general real amplitudes `(x,y,a,b,c)` on those five representatives, the exact first-jet form
is

```text
Q=5840x^2-23104xy+5840y^2
  +15440a^2+36560b^2+46160c^2.                            (B42.5)
```

The displayed rational vector obeys

```text
Q(35,35,5,7,16)=0.                                       (B42.6)
```

It still transports on the high shell:

```text
hat(A_0b)(-4,-7)=-400i,       hat(A_0b)(-1,-8)=-175i,
```

with Hermitian conjugates `400i,175i`. These are a pair of two-cycles, not a depth-growing path.
Holding the first three amplitudes fixed reduces the balance to the rational ellipse

```text
36560b^2+46160c^2=13608400.                               (B42.7)
```

The line-through-`(7,16)` parametrization

```text
d(t)=-(6398+18464t)/(457+577t^2),
b(t)=7+d(t),       c(t)=16+t d(t)                         (B42.8)
```

gives rational balanced packets for every rational `t`, counted with multiplicity. Their
same-shell coefficients are `-25ic,-25ib` and conjugates; the ellipse prevents both from
vanishing. Thus balance with transport is a positive-dimensional exact phenomenon, not one
arithmetic accident.

The actual unit-viscosity Navier--Stokes second-jet form on this complete real five-amplitude
sector is

```text
K=-3026144x^2+8377984xy-3026144y^2
  -6551264a^2-12887264b^2-15122144c^2.                    (B42.9)
```

With `u=x+y` and `z=x-y`, eliminating `u^2` from `Q=0` gives

```text
K|_(Q=0)
 =-[218631296z^2+405550976a^2
     +647881856b^2+681262976c^2]/119<0.                  (B42.10)
```

The inequality is strict for every nonzero scalar amplitude vector on the cone. At the rational
packet,

```text
T(0)=T'(0)=0,       T''(0)=-1817548800.                   (B42.11)
```

Passive-scalar amplitude scaling makes the natural clean cutoff satisfy the `eta=1` instance of
P2 without changing the support or balance. At `lambda=1/100`, the amplitudes are

```text
(7/20,7/20,1/20,7/100,4/25),
q=4,       E_q=20,
X=21807/50,       P=63491/10,
D=P/X=317455/21807<16=q^2.                                (B42.12)
```

The cutoff is clean at launch, and the strict `eta=1` P2 inequality persists on a short forward
window by continuity. Exact differentiation gives

```text
F_q(0)=F_q'(0)=F_q''(0)=0,
T''(0)=-4543872/25,
B_q''(0)=-121169920/7269,

(J_q''(0))^4
 =427702189670707161026498375188480000000000000
  /13768235737815814259062124808626146047,                (B42.13)
J_q''(0)<0.
```

For any cutoff below the scalar shell, the general launch identity is

```text
F_q'(0)=||P_qA_0b||_2^2.                                  (B42.14)
```

The scaled packet therefore cancels the clean first signal jet and satisfies `eta=1` P2, but it
has zero launch chart margins and immediately moves into `T<0,J_q<0`. It is not a centered-P1
counterexample. Moving the cutoff inward or through the seed does not repair the chart: the
unscaled packet gives exact flux derivatives `911370` at `q=8` and `-822220` at `q=9`.

Three hostile reviews independently reconstructed the exposed-face theorem, shear kernel, exact
rank boundaries, first- and second-jet matrices, rational family, full projected Navier--Stokes
jets, scaling law, P2 constants, flux derivatives, and signal powers. Repairs separated ambient
from actual support, exercised the stronger literal-support map and child collision, qualified
nonzero scalar amplitudes and `eta=1`, restricted cleanliness to launch, narrowed the time claim
to the forward solution, and made the family transport and tangent multiplicity explicit. All
final reviews are clean. The focused module returns `17 passed`; B29--B42 returns `163 passed`;
Ruff, focused formatting, strict mypy, and `git diff --check` are clean. The theorem checkpoint is
`6abd69d0386d1e6d0435b7333b73e695801aaa20`; final hashes are

```text
4f5e0f3193d4415139238791e02bbd14c0735e3f04e3e2f0d14efea02fdd67da
da88dd6141299b94606a6ba77fdf4868b2b2ad46a5e58114b77022a2bbf5cc5d
```

B42 completely closes strict finite dark states for real 2D bases on one lower shell transporting
finite Hermitian scalar data on one higher shell. It does not close arbitrary signed-balance
sectors; the exact family shows why. The surviving target is a balanced sector with a nonnegative
next jet and a genuine growing-depth transport graph, or a general theorem forcing negative chart
exit. Neither B42 nor any earlier checkpoint proves centered P1, a critical Morrey record,
terminal continuation, global regularity, or the Clay problem.

### Breakthrough-42 integrated replay

The theorem checkpoint is `6abd69d0386d1e6d0435b7333b73e695801aaa20`. The manifest contains 90
test modules and 764 collected tests. One pinned-venv pytest process per sorted module ran under
32-way concurrency; every process exited zero, giving

```text
763 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed, strict mypy passed all 109
tracked Python files, and `git diff --check` was clean. The format diagnostic preserved the exact
38-file historical baseline, with 71 files already formatted. The seven-, eight-, nine-, and
ten-representative native verifiers all rebuilt under C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

The unrelated untracked Pydantic inventory remains byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay integrates the
strict-dark theorem and one exact balanced-sector second-jet obstruction only. General balanced
multi-seed sectors, growing depth, 3D helical transport, the supercritical B40 coefficient,
centered P1, and the Morrey-to-continuation bridge remain open.

### Breakthrough-43 phase balance escapes the negative second-jet cone

B42's exact balanced family bent into negative stretching because its real amplitude sector killed
the mixed return term. Allowing one relative Hermitian phase exposes the missing mechanism. For
every real one-shell 2D Euler base, higher-shell real vertical scalar, and unit-viscosity 2D3C
launch, put

```text
H=-Delta,       A=-v(0) dot grad,       H b=R^2b,
a=Ab,           g=(H-R^2)a,             Q=(a,g).
```

Differentiating the actual time-dependent transport, including `A_t=-r^2A` and `A_tt=r^4A`, gives
the universal identity

```text
boxed:
T_b''(0)=3(g,A^2b)-||g||_2^2-(3r^2+4R^2)Q.               (B43.1)
```

Thus on the balanced cone `Q=T_b'(0)=0`, the second jet is a competition between a signed cubic
return and the quadratic radial-defect cost. It is not universally negative over all phases.

Use the B42 supports at `r^2=10,R^2=65`, but assign the five negative scalar representatives

```text
(-8,-1):35,  (-8,1):35,  (-7,-4):5,  (-4,-7):7,  (-1,-8):-16i,
```

with Hermitian conjugates. In particular, the opposite of the last coefficient is `+16i`. For the
normalized base `v_0`, exact convolution gives

```text
Q=0,
N=||(H-65)A_0b||_2^2=1817548800,
C=3((H-65)A_0b,A_0^2b)=30191616.                          (B43.2)
```

Scaling the base to `v=rho v_0` therefore yields

```text
T_b''(0)=rho^2(rho C-N),
N/C=295825/4914,              60<N/C<61.                  (B43.3)
```

The minimal positive integer strength for this fixed packet is `rho=61`, where

```text
T_b(0)=T_b'(0)=0,             T_b''(0)=89824106496>0.     (B43.4)
```

Same-shell transport remains nonzero. Before scalar scaling, its four nonzero coefficients are

```text
(-4,-7):-24400,       (-1,-8):-10675i,
( 1, 8): 10675i,      ( 4, 7):-24400.                    (B43.5)
```

The graph limitation is exact: these are two Hermitian reciprocal cycles, so the underlying
same-shell simple-path depth is one. This packet defeats the all-phase negative-second-jet
conjecture but does not yet realize a growing-depth causal chain.

Scale the scalar by `lambda=1/100` and choose `q=4`. The launch ledger is

```text
E_4=74420,
X=74421807/50,              P=148863491/10,
D=P/X=744317455/74421807<16=q^2,

T=T'=0,                    T''=5614006656/625,
F_4=F_4'=F_4''=0.                                            (B43.6)
```

The exact first-child squared radii remain

```text
25,29,37,41,53,65,85,97,109,113,125,
```

so `q=4` is clean at launch. The strict `eta=1` P2 inequality persists on a packet-dependent short
forward interval by continuity. The division-free bracket and signal satisfy

```text
B_4''=111411833423872/124036345>0,

(J_4'')^4
 =1146788920388385535944472660559583301736130784673539690683223244800000
  /864603277483302316578471459697063449940982155839637913465092367746047,
J_4''>0.                                                    (B43.7)
```

Taylor expansion therefore gives

```text
T(t)=(2807003328/625)t^2+O(t^3),
B_4(t)=(55705916711936/124036345)t^2+O(t^3).               (B43.8)
```

For every sufficiently small `t>0`, `T,B_4,J_4` are positive. The positive gap has exact
one-sided limits

```text
delta_4(t) -> 7442000/74421807,
Gamma_4(t) -> 5539210500110000/5538605357145249>0.         (B43.9)
```

At launch, however, `sigma=T/(XP)^(3/4)=0`, and the quotients dividing by `T` are undefined. The
construction gives no universal lower bound on the positive residence time relative to
`c_0q^(-2)`, no prescribed parabolic centered-window estimate, and no cutoff-uniform P1
conclusion.

One implementation reconstruction and two hostile independent reviews derived (B43.1), replayed
the Hermitian packet and full projected Navier--Stokes jets, and checked the phase signs, threshold,
transport graph, P2 constants, Taylor limits, and truth boundary. A final low finding tied the
literal reduced threshold directly to `N/C` in the regression. All final reviews seal the packet.
The focused module returns `9 passed`; B42--B43 returns `26 passed`; B29--B43 returns `172 passed`.
The theorem checkpoint is `be1509ca1f0e5bdc01e961fb2d8d5a0ce72330f8`; final artifact hashes are

```text
bf188a34f3159ce0912b2bb5c6e8a6d3925593b18a410d62f712a664d39c3adf
f1b0c788c6c829b56c74963cef43dcb567b3ba4acfb55ddc2b1f46f80714b6b8
```

B43 proves an exact phase/base-amplitude route from a balanced launch into a short forward positive
chart. It does not prove a prescribed parabolic residence time, growing transport depth, centered
P1, a critical Morrey record, terminal continuation, global regularity, finite-time blowup, or the
Clay problem.

### Breakthrough-43 integrated replay

The theorem checkpoint is `be1509ca1f0e5bdc01e961fb2d8d5a0ce72330f8`. The manifest contains 91
test modules and 773 collected tests. One pinned-venv pytest process per sorted module ran under
32-way concurrency; every process exited zero, giving

```text
772 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 110
tracked Python files; `git diff --check` was clean. The format diagnostic preserved the exact
38-file historical baseline and reported 72 already-formatted files. The seven-, eight-, nine-,
and ten-representative native verifiers all rebuilt under C++20/OpenMP with strict warnings,
shadow warnings, and warnings as errors.

During development, a scanner accidentally rewrote the unrelated untracked Pydantic inventory.
The change was detected by its checksum and the file was restored byte-for-byte from the preserved
backup. Its final SHA-256 is the required
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

This replay integrates only the universal launch identity and one phase-balanced, depth-one
positive-second-jet packet. The next exact target is a balanced scalar support `S`, a terminal mode
`tau` outside `S`, nonzero cubic return, and complete nonzero-coupling distance
`dist(S,tau)>=3`. For any such packet, the base sign and amplitude can then be chosen from (B43.1)
to make the second jet positive. Persistence as depth grows, centered P1, the critical Morrey
bridge, and global regularity remain open.

### Breakthrough-44 closes the depth-three Cayley balance attempt

B41 supplied an exact depth-three same-shell chain. B43 showed that a favorable local second jet
would follow if that geometry admitted a nonzero scalar with `Q=0` and `C!=0`. The complete
depth-three calculation instead gives a stronger obstruction: for every choice of nonzero complex
base coefficients on the three Cayley generators, `Q` is strictly positive on the entire scalar
shell.

The four distinguished shell modes and the three base generators are

```text
k_0=(15625,0),       k_1=(15000,4375),
k_2=(13175,8400),    k_3=(10296,11753),

p_1=(-625,4375),     p_2=(-1825,4025),    p_3=(-2879,3353),

|k_j|^2=R^2=25^6=244140625,
|p_l|^2=r^2=2*25^5=19531250.                              (B44.1)
```

Exact enumeration finds 52 modes on the scalar shell. Their same-shell graph consists of the
positive and negative four-vertex paths plus 44 isolated vertices. All `52*6=312` base/scalar
source edges are active. They produce 304 outputs: 296 unique outputs and eight double
collisions. Four double collisions stay on the scalar shell. The other four form the Hermitian
pairs of

```text
m_02=(13800,4025),       m_13=(12121,7728),
|m_02|^2-R^2=|m_13|^2-R^2=Delta=-37500000.                (B44.2)
```

There are no other collisions on the complete shell. The six positive permutations of
`p_1,p_2,p_3` are the six shortest words from `k_0` to `k_3`. Only the ordered word remains on the
scalar shell at both intermediate steps; the other five pass through the two modes in (B44.2) or
through gaps `-70437500`. No signed word of length one or two reaches the terminal.

Launch the scalar only at the Hermitian pair `+-k_0`. Direct differentiation of the actual
unit-viscosity Navier--Stokes system gives

```text
hat b(k_3,0)=partial_t hat b(k_3,0)=partial_t^2 hat b(k_3,0)=0,

partial_t^3 hat b(k_3,0)
 =-i*1399087414360046386718750*a_1a_2a_3 z_0.             (B44.3)
```

The regression reconstructs every one of the six nonzero path products separately, their two
intermediate modes and radial gaps, their exact sum, and equality of that sum with the directly
computed third time jet. Thus the obstruction below does not come from losing the depth-three
terminal mechanism.

For general Hermitian scalar amplitudes `z_0,...,z_3`, write

```text
q_j=4r^2 sum_l |a_l|^2 det(p_l,k_j)^2,

h_02=2 Delta det(p_2,k_0)det(p_1,k_2)a_1a_2,
h_13=2 Delta det(p_3,k_1)det(p_2,k_3)a_2a_3.
```

Every phase-dependent term lies in one of two Hermitian blocks:

```text
Q_chain
 =sum_(j=0)^3 q_j|z_j|^2
  +2 Re(h_02 z_0 conjugate(z_2)+h_13 z_1 conjugate(z_3)). (B44.4)
```

Their determinant floors are strictly positive because

```text
q_0q_2-|h_02|^2
 >=4[4(r^2)^2-Delta^2]
     |a_1a_2 det(p_2,k_0)det(p_1,k_2)|^2>0,

q_1q_3-|h_13|^2
 >=4[4(r^2)^2-Delta^2]
     |a_2a_3 det(p_3,k_1)det(p_2,k_3)|^2>0,

4(r^2)^2-Delta^2=119628906250000.                         (B44.5)
```

The other 44 shell modes have only unique children, so each contributes a positive diagonal
term. Consequently

```text
boxed:
Q(b)>0 for every nonzero real scalar b supported on |k|^2=25^6.          (B44.6)
```

This holds for arbitrary nonzero complex phases and magnitudes of all three base coefficients,
not only rational or real samples. The canonical real-base matrix has two identical nontrivial
principal determinants

```text
316897*370625-105800^2=106256310625>0.                    (B44.7)
```

The cubic-return form is not identically zero. For example, the exact witness
`(z_0,z_1,z_2,z_3)=(1,i,1,1)` has

```text
Q=3262067184448242187500000,
N=523902960684288024902343750000000,
C=6639388707733154296875000000000.                        (B44.8)
```

What fails is balance: (B44.6) makes the `Q=0` cone contain only the zero scalar, so this complete
depth-three Cayley shell cannot be combined with B43's favorable second-jet mechanism.

An implementation reconstruction and two independent exact reviews checked the 52-mode shell,
all 312 active edges, all output multiplicities, arbitrary-phase block formula, determinant
floors, canonical `Q,N,C` matrices, off-shell shortcuts, and the actual terminal jet. The first
review found two low auditability defects: the path component was imprecisely called launch
support, and the test froze only the total third jet rather than all six contributions. Both were
repaired. The final hostile review independently summed the six products and reported no finding.

The theorem checkpoint is `9ebd95fc9e5800ced5ea46e6e4c82937044967c4`. The focused B44 module
returns `14 passed`; B41+B44 returns `36 passed`; B29--B44 returns `186 passed`. Final artifact
hashes are

```text
1a7349cbcbb69bca26d30347dad9ac2db39da7af6f89206acb96f868bd664927  proof
54307474ece65c76820809f0006be7536b8c417aa84be3edc09cd1b7d3914b7e  test
```

B44 closes this complete planar one-shell Cayley geometry. It does not cover other shell ratios,
other base supports, scalar data on multiple radii, a genuinely three-dimensional helical base,
or time-dependent preparation. It gives no prescribed centered window, critical Morrey record,
continuation theorem, global regularity, finite-time blowup, or Clay problem solution.

### Breakthrough-44 integrated replay

The theorem checkpoint is `9ebd95fc9e5800ced5ea46e6e4c82937044967c4`. The manifest contains 92
test modules and 787 collected tests. One pinned-venv pytest process per sorted module ran under
32-way concurrency; every process exited zero, giving

```text
786 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 111
tracked Python files; `git diff --check` was clean. The format diagnostic preserved the exact
38-file historical baseline and reported 73 already-formatted files. The seven-, eight-, nine-,
and ten-representative native verifiers all rebuilt under C++20/OpenMP with strict warnings,
shadow warnings, and warnings as errors.

The unrelated untracked Pydantic inventory remains byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

The next attempt cannot obtain balance by adding a branching vertex inside the same planar
one-shell class: exact circle-line geometry gives same-shell degree at most two and output
multiplicity at most two. Every off-diagonal `Q` collision also places its two scalar seeds on a
nonzero two-step transport route. That proof-ready reduction still leaves one planar loophole: a
close balancing pair may lie at least three steps from a different terminal along a longer path or
cycle. Multiple scalar shells and genuinely 3D helical transport are the other exact frontiers.

### Breakthrough-45 planar one-shell collision geometry cannot branch

B44 closed one Cayley shell but did not explain why branching searches kept failing. The planar
one-shell geometry itself supplies the explanation. Let the actual Hermitian base support lie on
`|p|=r>0`, and let the real scalar lie on the strictly higher shell `|k|=R>r`. An edge is active
only when its exact Fourier coupling is nonzero.

A same-shell step obeys

```text
|k+p|^2=|k|^2
 iff k dot p=-r^2/2.                                      (B45.1)
```

For fixed `k`, the admissible base steps are the intersection of the radius-`r` circle with an
affine line. There are at most two. Hermitian symmetry and divergence freedom make every active
same-shell edge reversible, so the induced scalar-shell graph is an undirected union of isolated
vertices, paths, and cycles. It has no branching vertex.

The dual argument controls first children. Every representation `m=k+p` satisfies

```text
m dot p=(|m|^2+r^2-R^2)/2.                               (B45.2)
```

For `m!=0`, another circle-line intersection gives at most two representations. The case `m=0`
would force `R=r` and is excluded. Hence every first-generation output has source multiplicity at
most two.

If the two active representations are

```text
m=k+p=l+q,
```

then the incoming edge `l->m` forces the reverse edge `m->l` through `-q`, because

```text
v_(-q) dot m
 =conjugate(v_q) dot (l+q)
 =conjugate(v_q dot l)!=0.                               (B45.3)
```

Together with `k->m`, every off-diagonal collision therefore exhibits a complete nonzero-coupling
route `k->m->l` of length two. This is a distance statement in the complete graph; `m` may be off
the scalar shell.

The signed first-jet form is

```text
Q=(Ab,(H-R^2)Ab)
 =sum_m (|m|^2-R^2)|hat(Ab)(m)|^2.                       (B45.4)
```

Assume no distinct active scalar seeds collide at a nonzero-gap first output. Same-shell
collisions have zero weight in (B45.4), while every other output is diagonal. Pairing both signs
of each Hermitian base and scalar mode gives the exact identity

```text
boxed:
Q=4r^2 sum_(k in S_+) |b_k|^2
          sum_(p in P_+) |v_p dot k|^2 >=0.              (B45.5)
```

Equality holds exactly when `Ab=0`. This qualification is essential: an occupied scalar parallel
to a shear is transport-inactive and contributes zero. Since

```text
C=3((H-R^2)Ab,A^2b)!=0
```

implies `Ab!=0`, equations (B45.4)--(B45.5) prove

```text
boxed:
Q=0 and C!=0 require an active nonzero-gap collision,
and its two scalar seeds have complete coupling distance at most two. (B45.6)
```

The B42 balanced packet is an exact positive control. Its inward double output `(-5,0)` links
`(-8,-1)` and `(-8,1)` by the two-step route through that output, with both couplings nonzero.
Thus B45 does not deny phase balance; it locates the close collision that every such balance must
contain.

The scope stops after the fixed-shell first map. With base `+-(1,0),+-(0,1)` and scalar seed
`(1,1)`, the off-shell child `(2,1)` has four active outgoing children. This exact counterexample
prevents reading B45 as a degree-two theorem for the full iterated off-shell graph.

The companion exact census checks 650 nonempty integer shell pairs with `r^2<=40` and
`r^2<R^2<=100`; it attains degree two and multiplicity two but never exceeds either. This finite
census is a falsifier, while (B45.1)--(B45.3) are the arbitrary-shell proof. Two independent
hostile reviews checked the minimal hypotheses, raw-versus-active multiplicity, zero-coupling
kernel, reverse-edge sign, Hermitian factor `4r^2`, B42 positive control, and iterated-graph
counterexample. Both sealed the final artifacts with no finding.

The theorem checkpoint is `378234753872671227fbf4250c7890dddc120080`. The focused module returns
`13 passed`; B42+B45 returns `30 passed`; B41--B45 returns `75 passed`; B29--B45 returns
`199 passed`. Final artifact hashes are

```text
56cb0d9a34f66f0f6fbfd48f807b886343e5eb7a7f39901e7599514ee45738dd  proof
13f1ce15814726645d847fc12b4275e122d8022fa206e710629c6e6b1eff35a9  test
```

B45 eliminates same-shell and first-generation collision branching as a planar one-shell balance
strategy. It does not exclude a close balancing pair located at least three steps from a separate
terminal on a longer path or cycle, branching in later off-shell generations, multiple scalar
shells, or genuinely 3D helical transport. It proves no centered-P1 estimate, critical Morrey
record, continuation theorem, global regularity, finite-time blowup, or Clay problem solution.

### Breakthrough-45 integrated replay

The theorem checkpoint is `378234753872671227fbf4250c7890dddc120080`. The manifest contains 93
test modules and 800 collected tests. One pinned-venv pytest process per sorted module ran under
32-way concurrency; every process exited zero, giving

```text
799 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 112
tracked Python files; `git diff --check` was clean. The format diagnostic preserved the exact
38-file historical baseline and reported 74 already-formatted files. The seven-, eight-, nine-,
and ten-representative native verifiers all rebuilt under C++20/OpenMP with strict warnings,
shadow warnings, and warnings as errors. The unrelated untracked Pydantic inventory remains exact
at SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### Breakthrough-46 dilated phase balance launches a depth-three terminal

The [exact construction](proofs/dilated-phase-balanced-depth-three-launch.md) combines the
favorable B43 balance packet with the longer-path loophole left by B45. Set

```text
L=13^3=2197,       r_L^2=10L^2,       R_L^2=65L^2.       (B46.1)
```

The two original base representatives are `(-6591,-2197)` and `(-6591,2197)`. Add the three
same-radius chords

```text
p_1=(6929,507),       p_2=(6201,3133),       p_3=(4519,5277). (B46.2)
```

They continue the rational rotation orbit from the occupied scalar seed
`k_0=(-2197,-17576)` to the new terminal `k_3=(15452,-8659)`. The complete graph uses all ten
signed base generators, starts from all ten signed scalar seeds, and permits every off-shell
intermediate. Its exact layers through depth three contain `10,92,420,1298` vertices. The
terminal first appears at depth three, only from `k_0`, along exactly the six permutations of
`p_1,p_2,p_3`. Their determinant products have one sign and sum to

```text
S_3=-5854395978333711339781250!=0.                       (B46.3)
```

The companion 13-adic argument proves the lower bound without trusting the census: modulo 13,
then after successive divisions by 13, every path of length at most three must use each new chord
once. The non-isolated reachable same-shell subgraph is exactly the five-vertex path and its
Hermitian conjugate; the other six initial scalar seeds are isolated. The unrestricted off-shell
enumeration is what excludes hidden shortcuts.

Vary all three chord amplitudes by `epsilon` and set the first original base weight to
`alpha=1+epsilon/100`. Exact convolution gives

```text
Q(epsilon)=L_1 epsilon+L_2 epsilon^2,
L_1=-2223918127881909406519104,
L_2=185423461874885313607677802874/25.                   (B46.4)
```

The nonzero root is

```text
epsilon=1193187184800/3979371285238477,
alpha  =3979383217110325/3979371285238477.               (B46.5)
```

At that root, `Q=0`, `C>0`, and

```text
N/C=2882783756305190502406842533532083
    /47886539195910189265474702135410,
60<N/C<61.                                               (B46.6)
```

Choose base strength `rho=61`, scalar scale `lambda=1/100`, and cutoff `q=4L=8788`. Every base
mode lies below the cutoff, every scalar mode lies above it, and the least first-child squared
radius is `116214709>q^2`. The exact launch ledger has strict `eta=1` P2 and

```text
T=T'=0,       T''>0,
F_q=F_q'=F_q''=0,
B_q''>0,      J_q''>0,      lim Gamma_q>1.              (B46.7)
```

The actual Navier--Stokes terminal derivatives satisfy

```text
hat b(k_3,0)=hat b'(k_3,0)=hat b''(k_3,0)=0,

hat b'''(k_3,0)
 =-361174701282394473114860580687516733852244864981809236480000000000
   /63014919439496274627661627440563270266423237333 !=0. (B46.8)
```

The regression reconstructs this coefficient both with the passive-scalar recurrence and the
full vector Navier--Stokes derivative engine. It also freezes the complete signed BFS, all six
shortest words, the 16 directed same-shell edges, every first-generation collision, all 28 child
radii, the conic root, operator threshold, and launch ledger. Two independent exact replays and
two final hostile reviews found no defect after tightening the 13-adic wording and hardening the
full-vector, collision-multiplicity, and same-shell-graph checks.

The theorem checkpoint is `5fcd822188b0087b3b78c7b0383d89fa66cac3cf`. The focused module
returns `11 passed`; B29--B46 returns `210 passed`. Final artifact hashes are

```text
6f08a5f2ebef5779c92b0320c5c20b38729fe62bcdb2c8c84d30ef988f2af4aa  proof
f53441007a8da9d70661044e1552e9b4bd9d7981e0c60f7664440143d89d3e29  test
```

### Breakthrough-46 integrated replay

The manifest contains 94 test modules and 811 collected tests. One pinned-venv pytest process per
sorted module ran under 32-way concurrency; every process exited zero, giving

```text
810 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 113
Python files; `git diff --check` and the tracked diff audit were clean. The format diagnostic
preserved the exact 38-file historical baseline and reported 75 already-formatted files. The
seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under C++20/OpenMP
with strict warnings, shadow warnings, and warnings as errors. The unrelated untracked Pydantic
inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B46 is the first exact packet in this program to combine phase balance, positive launch second
jets, a clean P2 cutoff, and an actual nonzero terminal jet at complete distance three. Taylor's
theorem supplies only a datum-dependent punctured forward interval. There is no proved universal
multiple of `q^(-2)`, no uniform-in-depth construction, and no centered-P1, critical Morrey,
continuation, global-regularity, finite-time-blowup, or Clay conclusion.

### Breakthrough-47 exact Wiener residence for the B46 packet

The [Wiener majorant theorem](proofs/b46-wiener-residence-majorant.md) replaces B46's qualitative
Taylor interval by an explicit rational one. It uses the exact 2D3C structure, not a hypothetical
three-dimensional regularity bound. In parabolic time `s=L^2t`, the horizontal base is
`rho exp(-10s)v_0`, and the vertical component satisfies a global linear advection--diffusion
equation.

For `0<=m<=8`, define

```text
W_m(b)=sum_k (1+|k|_1/L)^m |hat b(k)|.                   (B47.1)
```

The five signed base pairs give an exact rational operator constant `C_m`. Coefficientwise
differentiation, diffusion, and a completed square yield

```text
dW_m/ds <= (rho^2 C_m^2/2)W_m.                           (B47.2)
```

At order eight,

```text
C_8=4610905229871564200813590345629610014194118300
    /983161492595855356299763814281675299001,

W_8(b_0)=6879890176/25.                                  (B47.3)
```

On the exact moment window `S_mom=1/(4rho^2C_8^2)`, every lower moment is strictly below
`2W_8(b_0)`. A derivative-loss recursion then bounds `partial_s^j b` for `j<=3` whenever
`r+2j<=8`. The proof applies the moment estimate first to Fourier--Galerkin scalar equations and
passes it to the actual solution by compactness and Fatou; it never assumes that the launch
support remains finite.

Avoid quotient differentiation by setting

```text
G=2TE_q-F_qX,              H_gamma=PG-X^2T,
M_P2=q^2X-P.                                             (B47.4)
```

Here `G=XB_q`, while `H_gamma>0` is exactly the division-free form of `Gamma>1` when `T>0`.
Exact third-derivative majorants and the B46 second jets give five rational window constraints.
Their decimal orientations are

```text
moment       3.054623348424e-18,
T            6.277723000527e-31,
G            7.439973068403e-37,
H_gamma      8.836845724235e-52,
P2           2.084664909400e-10.                         (B47.5)
```

The gamma constraint is the minimum. The simple exact subwindow

```text
S_*=10^(-52),             tau_*=S_*/L^2                 (B47.6)
```

therefore satisfies, for every `0<t<=tau_*`,

```text
T>0,       B_q>0,       J_q>0,
Gamma>1,   q^2X-P>0.                                    (B47.7)
```

The explicit fixed-packet parabolic residence is

```text
q^2 tau_*=16S_*=1.6e-51.                                (B47.8)
```

The first implementation was independently re-derived. Hostile review then found one omitted
physical-scaling display: the normalized scalar contributions to `X` and `P` require factors
`L^2` and `L^4`. The executable certificate already used those factors; the proof was repaired,
and both final reviews sealed the result.

The theorem checkpoint is `ef6757da121c82fe48944b92b31760b58638afb6`. The focused module
returns `5 passed`; B46+B47 returns `16 passed`; B29--B47 returns `215 passed`. Final artifact
hashes are

```text
05603146afa9a021ece0a1134d241fea1a49fc29d2f80f468f77c1d6a546062c  proof
b7fabdd1f6603023bb8ded33283bb947d31e0796ad2265789d8bf68f1bde7622  test
```

### Breakthrough-47 integrated replay

The manifest contains 95 test modules and 816 collected tests. The 32-way isolated-module replay
gave `815 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 114 Python
files; the tracked diff audit was clean. The format diagnostic preserved the exact 38-file
historical baseline and reported 76 already-formatted files. All four finite-support native
verifiers rebuilt under strict C++20/OpenMP warning flags. The protected inventory remains exact
at SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B47 closes the missing quantitative residence question for this one exact packet, but the bound
is extremely small and gamma-limited. It is not a centered window, a neighborhood-uniform
estimate, a uniform-depth construction, P1, a critical Morrey estimate, continuation, blowup,
global regularity, or a Clay solution.

### Breakthrough-48 exact scalar-scale optimization

The [scalar-scale theorem](proofs/b46-scalar-scale-residence-optimization.md) optimizes the full
B47 five-window certificate over the common nonzero scalar multiplier. Write `y=lambda^2`. The
balance `Q=0`, the ratio `N/C`, the complete support graph, depth-three distance, and terminal
noncancellation are invariant under this rescaling. The strict P2 domain is exact:

```text
z=c_z y,

c_z=2201120019783493430492263817854531
    /43755909113197163310188838438387777777962,

0<z<6/49.                                                (B48.1)
```

Reconstructing every B47 launch jet and Wiener majorant as a polynomial in `y` gives the gamma
launch and third-derivative bound in the form

```text
H_2(y)=A y^2-B y^3,
H_3^*(y)=y(C+D y+E y^2),               A,B,C,D,E>0.      (B48.2)
```

Consequently the gamma window is

```text
W_gamma(y)=(3/2)y(A-B y)/(C+D y+E y^2),                 (B48.3)
```

and the sign of its derivative is the strictly decreasing quadratic

```text
AC-2BC y-(AE+BD)y^2.                                    (B48.4)
```

It has one positive root. Exact rational evaluation brackets the corresponding scale by

```text
3372442388789/10^17 < lambda_* < 337244238879/10^16,

lambda_*=0.0000337244238878922002... .                  (B48.5)
```

The full certificate is pointwise at most its gamma window. At the unique gamma maximizer, exact
bracket comparisons put the moment, stretching, signal, and P2 windows strictly above gamma.
Thus the same point globally maximizes the minimum of all five B47 windows; this is not merely a
one-factor optimization.

Use the nearby rational scale

```text
lambda_c=4215553/125000000000.                           (B48.6)
```

The five exact windows have decimal orientations

```text
moment       3.054623348424e-18,
stretching   6.277723000527e-31,
signal       5.879852195442e-32,
gamma        9.631009114675e-48,
P2           1.827130576603e-5.                         (B48.7)
```

Gamma remains active. The exact promoted subwindow

```text
S_*=L^2tau_*=9e-48,
q^2tau_*=16S_*=1.44e-46                                 (B48.8)
```

is therefore admissible and is exactly 90,000 times B47's promoted residence. For every
`0<t<=tau_*`, the same fixed packet has `T,B_q,J_q>0`, `Gamma>1`, and strict P2, and its actual
depth-three terminal jet remains nonzero.

Hostile review found that the first regression helper accepted every strict-P2 scale while
hardcoding gamma as active and the candidate-specific promoted residence. The theorem was
unaffected, but the helper was repaired to select the exact minimum deterministically. Exact
regressions now cover `lambda=10^-20`, where gamma is active with a much smaller residence, and a
high-denominator rational immediately below the P2 boundary, where P2 is active. A wording repair
also separates strict P2, which permits `z=0`, from the imposed positive nonzero scalar domain.
Both final reviews report no finding.

The theorem checkpoint is `fc7a53743cecf030a09507410e09df89404ce8ef`. The focused module
returns `8 passed`; B46+B47+B48 returns `24 passed`. Final artifact hashes are

```text
0afdff1354ab94ec1f9fa40a1f678b1937e730d22e1585f9dfa4e9f9c5fe5aba  proof
7ce296294988e14d8716609bc9d2c64d6c36103215ccdc1c226a414c1d948a23  test
```

### Breakthrough-48 integrated replay

The manifest contains 96 test modules and 824 collected tests. The 32-way isolated-module replay
gave `823 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 115 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 77 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B48 proves the best scalar scale for this conservative fixed-packet `W_8` certificate and makes
its promoted residence 90,000 times larger. The interval is still extremely small, fixed-depth,
and uncentered. It is not an optimization of the true PDE lifespan, a neighborhood-uniform
estimate, P1, a critical Morrey bound, a continuation theorem, global regularity, finite-time
blowup, or a Clay problem solution.

### Breakthrough-49 paired `W_5` residence

The [paired Wiener theorem](proofs/b46-paired-wiener-five-residence.md) removes the largest loss in
B47: bounding each scalar time jet separately before the two Fourier factors are matched. Write

```text
w(k)=1+|k|_1/L.
```

A scalar jet word is recorded by a shift `delta`, coefficient cap `c`, and source degree `d`.
Heat and one signed base transport mode act by

```text
H:(delta,c,d)
  ->(delta,c w(delta)^2,d+2),

A_p:(delta,c,d)
  ->(delta+p,
     c rho |a_p| (|p|_infinity/L) w(delta),
     d+1).                                               (B49.1)
```

The exact absolute word recurrence is

```text
J_(j+1)=H J_j
        +sum_(r=0)^j binom(j,r)10^r A J_(j-r).           (B49.2)
```

Its word counts through order three are `1,11,131,1561`. When two word outputs match, their source
modes differ by `Delta=delta_1-delta_2`. If `d_1+d_2<=10`, exact weight transfer gives

```text
w(ell)^d1 w(m)^d2
 <=w(Delta)^max(d1-5,d2-5,0) w(ell)^5w(m)^5.            (B49.3)
```

Thus the whole paired sum is controlled by `W_5(b)^2`, even though either individual jet may
require more than five weights. This holds for arbitrary current Fourier support, not merely the
finite launch support.

The complete degree ledger at derivative order three is

```text
E_b       6,
X_b       8,
P_b      10,
T_b       9,
F_q^b     7.                                             (B49.4)
```

Five weights per factor therefore close every term. The exact inputs are

```text
C_5=3478251570000666067523451972047100
    /92711730937442656803838901437,

W_5(b_0)/|lambda|=23171968.                              (B49.5)
```

The same Fourier--Galerkin, compactness, and Fatou argument as B47 propagates
`W_5(b(s))<2W_5(b_0)` on the rational moment window. No unresolved three-dimensional regularity
input enters because the B46 trajectory is exactly 2D3C and its vertical component solves a
linear advection--diffusion equation.

Reconstructing all five residence windows as exact functions of `y=lambda^2` and re-optimizing
gives the unique positive-scale bracket

```text
2195537685739679/10^17
 <lambda_*
 <2195537685739680/10^17,

lambda_*=0.02195537685739679049... .                    (B49.6)
```

Exact monotonic bounds on the other four windows and an interval upper bound on gamma prove that
this also maximizes the full five-window minimum, not only gamma. Use the nearby rational

```text
lambda=11/500.                                           (B49.7)
```

Its window orientations are

```text
moment       4.773399001554e-14,
stretching   3.214049630263e-20,
signal       5.247898199063e-21,
gamma        2.422024725476e-31,
P2           6.011721236689e-5.                         (B49.8)
```

Gamma is active. The exact subwindow

```text
S_*=L^2tau_*=121/(5*10^32)=2.42e-31,
q^2tau_*=16S_*=3.872e-30                                (B49.9)
```

proves `T,B_q,J_q>0`, `Gamma>1`, and strict P2 throughout the punctured interval. It is exactly

```text
242000000000000000/9
```

times B48's promoted parabolic residence, about `2.6889e16`.

The regression applies every signed word to the exact B46 scalar and agrees through third order
with the independent full-vector Navier--Stokes derivative engine. It freezes the ten signed base
modes, word counts, degrees, shifts, every `E/X/P/T/F/G/H` derivative bound, P2, and the depth-three
terminal: orders zero through two vanish, and exactly six third-order words sum to the known
nonzero coefficient.

Hostile review found three low proof-boundary issues. Endpoint gamma values did not bound the
interior maximum, the `W_4` example omitted its `L^4` normalization label, and optimizer uniqueness
was stated over real rather than positive scale. The final proof uses an exact cross-endpoint
interval bound, states the example for normalized `L^(-4)P_b'''`, and restricts uniqueness to
positive scale. Both final reviews then reported no finding.

The theorem checkpoint is `d83f12cc33c12d8902ec3bef569d27a6e9636a3a`. The focused module
returns `12 passed`; B46--B49 returns `36 passed`. Final artifact hashes are

```text
c30ba06cc5dba3689b91c3596ede9233d9f35ab8ecfb2295aef0d2c187809dbe  proof
133fbf8b7aea46747025deca5dbc0132753fe19dd3928b8e86c1813ca92ee0de  test
```

### Breakthrough-49 integrated replay

The manifest contains 97 test modules and 836 collected tests. The 32-way isolated-module replay
gave `835 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 116 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 78 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

The normalized heat contribution to `P_b'''` shows that `W_4` cannot close this statewise
pairwise architecture uniformly: a high-frequency Hermitian pair can keep `W_4` bounded while the
pairing grows quadratically. This does not exclude an orbit-specific proof using launch
vanishing, time weights, cancellation, or positive-time smoothing. B49 remains a fixed-packet,
fixed-depth, uncentered 2D3C residence theorem. It is not P1, a critical Morrey estimate, a
continuation theorem, global regularity, finite-time blowup, or a Clay problem solution.

### Breakthrough-50 time-weighted `W_4` residence

The [time-weighted Wiener theorem](proofs/b46-time-weighted-wiener-four-residence.md) uses the
launch zeros that the B49 statewise `P'''` estimate discarded. In normalized time `s=L^2t`, set

```text
H=-Delta/L^2,       A=-v dot grad/L^2.
```

For the physical stretching functional, self-adjointness of `H` and skew-adjointness of `A` give
the exact normalized identity

```text
L^(-4)T=<Hb,Ab>=(1/2)<b,[H,A]b>.                       (B50.1)
```

If a positive finite-shift word has shift `delta`, coefficient `c`, and source degree `d`, then
the one-shell relation `|p|^2/L^2=10` bounds the commutator heat gap by

```text
|h(ell+delta+p)-h(ell+delta)|
 <=10+2(|p|_infinity/L)w(delta)w(ell).                  (B50.2)
```

The two commutator branches therefore have degrees `d+1` and `d+2`. Through time order three the
paired degree ledger becomes

```text
E_q       6,
X         8,
F_q       7,
T         8,
P, j<=1   6.                                             (B50.3)
```

Thus `W_4` closes every derivative actually used. The proof never asks for the statewise
`P'''` bound that B49 showed cannot be controlled by `W_4`.

Write

```text
G=2TE_q-F_qX,       H_gamma=PG-X^2T.
```

At launch, `T=T'=G=G'=H_gamma=H_gamma'=0`, while their second derivatives are positive. Exact
third-derivative bounds `M_T,M_G` and first-derivative bounds `M_P,M_X` give

```text
T=T_2s^2/2+r_T,       |r_T|<=M_Ts^3/6,
G=G_2s^2/2+r_G,       |r_G|<=M_Gs^3/6,

C_H=
  [M_PG_2+M_X(2X_0+M_XS_0)T_2]/2
 +[(P_0+M_PS_0)M_G+(X_0+M_XS_0)^2M_T]/6.              (B50.4)
```

Consequently

```text
H_gamma(s)>=H_2s^2/2-C_Hs^3,
S_H=H_2/(4C_H),       S_adm=min(S_0,S_H),
```

so `H_gamma>=H_2s^2/4>0` on the punctured `S_adm` window. At the candidate below, exact
comparison gives `S_H<S_0`, hence `S_adm=S_H`. This retains the quadratic time weight instead of
replacing it with a uniform product bound.

At the exact candidate `lambda=20`, the rational windows have decimal orientations

```text
moment       1.193380023133e-12,
stretching   3.590032798271e-19,
signal       2.065104295523e-23,
P2           8.024090247942e-9,
H_gamma      1.869553027930e-27.                       (B50.5)
```

Every exact fraction is strictly above the promoted subwindow

```text
S_*=L^2tau_*=10^-27,
q^2tau_*=16S_*=1.6e-26.                                (B50.6)
```

This is exactly `500000/121`, about `4132.23`, times B49's promoted parabolic residence. On the
whole punctured interval the fixed smooth 2D3C trajectory has `T,B_q,J_q>0`, `Gamma>1`, strict
P2, and the same nonzero depth-three terminal jet. The choice `lambda=20` is a proved candidate,
not a claimed global optimizer of this architecture or of the PDE behavior.

The first independent run caught a nonexistent Gaussian-norm helper before the artifact was
sealed. Hostile review then found that the proof initially omitted `L^(-4)` in (B50.1); the code
had retained the physical `L^4` factor. It also found two low anti-regression gaps: the arbitrary-
support commutator test sampled only `delta=0`, and decimal tolerance could hide the two smallest
terms in `C_H`. The final regression literally replays a nonzero shift, proves the delta weights
are essential, reconstructs all four positive `C_H` terms as exact fractions from independent
signed launch jets, and rejects either microscopic variation-term deletion. Both final hostile
reviews are clean.

The theorem checkpoint is `b83490f989502264350bba356d483083c230479f`. The focused module
returns `13 passed`; B46--B50 returns `49 passed`. Final artifact hashes are

```text
3d6a6a9f9f6c24b4c4539aec968c30b11221b6a07068463260e75fdcc1364048  proof
5f46bcf27380e56dd70b0c860550e445aeef4a2fd3757fe3ff437111251d1652  test
```

### Breakthrough-50 integrated replay

The manifest contains 98 test modules and 849 collected tests. The 32-way isolated-module replay
gave `848 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 117 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 79 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B50 proves a stronger residence certificate for one explicitly reconstructed globally smooth
2D3C orbit. It remains fixed-packet, fixed-depth, forward-only, and uncentered. It is not a P1 or
critical Morrey estimate, a neighborhood theorem, a continuation criterion for arbitrary 3D
data, global regularity, finite-time blowup, or a solution of the Clay problem.

### Breakthrough-51 sixth-order Hilbert-tail residence

The [sixth-order tail theorem](proofs/b46-sixth-order-h2-tail-residence.md) replaces B50's uniform
third-derivative majorant by an exact degree-six center plus a cutoff-independent Hilbert error
radius. Keep the B46 packet at `lambda=20`, write `s=L^2t`, and freeze

```text
H=-Delta/L^2,       A=-rho v_0 dot grad/L^2,
b_s=-Hb+exp(-10s)Ab.                                      (B51.1)
```

The exact Taylor recurrence

```text
b_(n+1)=-Hb_n+sum_(r=0)^n binom(n,r)(-10)^r A b_(n-r)     (B51.2)
```

produces complete support counts `10,102,522,1820,4944,11300,22808` through order six. For
`p_6=sum_(j=0)^6 b_js^j/j!`, the residual coefficients of orders zero through five vanish
fieldwise and the order-six coefficient is nonzero. The weighted Fourier `l1` calculation gives
an exact upper oracle

```text
||(I+H)R_6(s)||_2<=K_Rs^6,

K_R=sum_(j=6)^12 |R_j|_(B,1)S_*^(j-6)
    +(10^7/7!)S_*sum_(j=0)^6 |A(b_j/j!)|_(B,1)S_*^j.      (B51.3)
```

This coefficient norm is not the propagated norm. With `e=b-p_6` and
`Y=||(I+H)e||_2`, skew-adjointness cancels the unbounded transport term in Hilbert space and the
finite-shift commutator gives

```text
Y'<=C_commY+K_Rs^6,

C_A=2914123758954015132/3979371285238477,
C_comm=64109877011300435304/3979371285238477,
C_grow=C_A^2/2+C_comm,
Y(s)<=K_Rs^7/[7(1-C_growS_*)].                           (B51.4)
```

The bounds are uniform over arbitrary Fourier support. Fourier--Galerkin truncation, the uniform
`H^2` estimate, weak compactness, uniqueness of the prescribed linear parabolic scalar, and Fatou
pass the estimate to the actual infinite-support orbit.

The exact stretching identity in these fixed-`A` variables is

```text
L^(-4)T=(exp(-10s)/2)<b,[H,A]b>.                         (B51.5)
```

Hilbert product expansion transfers the radius to `E_q,X,P,T,F_q`, then to
`G=2TE_q-F_qX`, `H_gamma=PG-X^2T`, and `M_P2=q^2X-P`. Every cross term is retained. Factoring the
two exact launch zeros from `T,F_q,G,H_gamma`, 512 rational slabs enclose the degree-twelve center
polynomials and the decreasing exponentials by odd/even alternating Taylor bounds. The exact
certificate has no failed slab at

```text
S_*=1/1250000000=8e-10,
q^2tau_*=16S_*=1/78125000=1.28e-8.                      (B51.6)
```

Thus, for the actual smooth orbit and every `0<s<=S_*`, `T,G,H_gamma,M_P2` are strictly positive;
equivalently `B_q>0` and `Gamma>1` as well. This improves B50's normalized and parabolic residence
by exactly `8e17`. It reaches about `98.5%` of the separate formal sixth-order `H_gamma` root, but
that root remains heuristic and is not part of the theorem.

The proof bundle was not sealed at its first green run. One Pydantic serialization issue was
repaired before promotion. Hostile review then found that the fixed-`A` display had omitted the
factor `exp(-10s)` in (B51.5); the executable bound was already conservative because it used
`exp(-10s)<=1`. A second audit identified three false-positive openings in the harness: it did not
validate the exact growth denominator and integrated error coefficient, did not independently
lock the exponential residual tail, and did not mutation-test exponential parity or upper-slab
error evaluation. The final model rejects all of those mutations, rejects any failed slab or
nonpositive margin, and both independent final reviews are clean.

The theorem checkpoint is `939421fa59d18acd0a38952862882ac26d9ef14e`. The focused module
returns `13 passed`. Final artifact hashes are

```text
9056d140099af5e3dae0c1e4ac735e1cba211b56cae370b23d273087ebc4ea48  proof
03dcd90cf766d7b57cad4aa19e0a7fab0779cd0d929c2633f637c4f967822633  test
```

### Breakthrough-51 integrated replay

The manifest contains 99 test modules and 862 collected tests. The 32-way isolated-module replay
gave `861 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 118 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 80 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B51 is a rigorous large improvement for one explicit globally smooth 2D3C orbit, and for that
orbit it controls the infinite Fourier tail rather than a finite Taylor polynomial alone. It is
still fixed-packet, fixed-depth, forward-only, and uncentered. It is not a P1 or critical Morrey
estimate, a neighborhood theorem, a continuation criterion for arbitrary 3D data, global
regularity, finite-time blowup, or a solution of the Clay problem. The next exact question is
whether the same enclosure can certify the nearby sign reversal of `H_gamma`; that would delimit
this fixed orbit before returning to a uniform family or centered-history mechanism.

### Breakthrough-52 exact `H_gamma` sign-reversal bracket

The [sign-reversal theorem](proofs/b46-hgamma-sign-reversal-bracket.md) reuses the B51 sixth-order
center but recomputes every tail quantity at one longer common horizon

```text
S_H=19/20000000000=9.5e-10.                              (B52.1)
```

For any exact slab `[a,b]` inside this horizon, let

```text
theta=C_grow S_H,
K_Y=K_R(S_H)/[7(1-theta)],
D=2C_p(S_H)K_Y b^5+K_Y^2b^12.                           (B52.2)
```

The primitive full-error radii are

```text
dE=b^2D/2,          dX=L^2b^2D,       dP=L^4b^2D,
dT=L^4C_commD/2,    dF=L^2C_AD.                         (B52.3)
```

Here `dE,dX,dP` are unquotiented, while `dT,dF` bound the `s^-2` quotients. The complete six-term
signal radius and five-group gamma radius from B51 then give the two-sided enclosure

```text
H_gamma/s^2 in [H_c^--dH,H_c^++dH].                    (B52.4)
```

All horizon-dependent residual, center-cap, denominator, and error constants are recomputed at
`S_H`; reusing the shorter B51 ledger beyond `8e-10` is explicitly rejected.

The exact rational points

```text
s_-=81190939107588203/10^26,
s_+=81190939107588209/10^26                             (B52.5)
```

have distance exactly `6e-26`. The actual full-error comparisons prove

```text
H_gamma(s_-)/s_-^2 > 4e44,
H_gamma(s_+)/s_+^2 < -8e44.                             (B52.6)
```

On the entire point bracket, exact lower enclosures keep `X,P,T,G` and P2 positive. Smoothness
therefore forces at least one actual zero of `H_gamma` in `(s_-,s_+)`, equivalently at least one
passage of `Gamma=PG/(X^2T)` from above one to below one. The theorem makes no uniqueness or
first-root claim.

A separate nonzero-width slab is certified:

```text
s in [13/16000000000,4063/5000000000000]
     =[8.125e-10,8.126e-10].                            (B52.7)
```

Throughout that slab, `T,G,P2>0` and

```text
H_gamma/s^2 < -2e58,
B_q>0,             0<Gamma<1.                           (B52.8)
```

The complete gamma tail error is about `1.04217e45`, about `4.43e-14` of the least
center negativity. A wider independent slab `[8.15e-10,8.151e-10]` also has a strict negative
upper enclosure. Wide unsplit intervals can fail from Horner dependency; that is an enclosure
resolution issue, not evidence that the diagnostic recovers between the certified slabs.

Three independent exact scouts reproduced the reversal before promotion. The final Pydantic
certificate does not trust detached signs: it recomputes every horizon component, center interval,
and error ledger; binds the exact points, width, bracket, slab, and common horizon; and rejects
stale B51 constants, reversed geometry, omitted gamma radii, missing nonlinear cross terms, and
wrong exponential parity. Both final hostile reviews returned `PROMOTABLE` on the frozen bytes.

The theorem checkpoint is `daf36887a273a4ccc6c07248772d0ec44929155b`. The focused module
returns `10 passed`. Final artifact hashes are

```text
c9637680d65966c5cdfe67abe35b4f6e97dd48d37512800de8b421a0716ab9fd  proof
5be939ef31d614abf0ee584761b21126be87acb06b5e4e2df7be1b42f705fe36  test
```

### Breakthrough-52 integrated replay

The manifest contains 100 test modules and 872 collected tests. The 32-way isolated-module replay
gave `871 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 119 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 81 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B52 rigorously resolves the heuristic B51 horizon for one explicit smooth 2D3C orbit: its
`Gamma>1` phase is transient and a later exact slab has `0<Gamma<1`. This is not singular behavior;
the orbit is globally smooth. The result is no centered P1 estimate, no genuinely-3D neighborhood
theorem, no arbitrary-data continuation criterion, no blowup result, and no solution of the Clay
problem. The next bounded question is whether quantitative short-time stability transfers this
wide sign change to an explicit open neighborhood containing genuinely three-dimensional data.

### Breakthrough-53 genuinely three-dimensional sign-reversal neighborhood

The [open-neighborhood theorem](proofs/b46-genuinely-3d-sign-reversal-neighborhood.md) transfers
the separated B52 signs from the invariant 2D3C orbit to a nonempty open ball consisting entirely
of genuinely three-dimensional initial data. It uses the physical scaled Hilbert norm

```text
R_L(f)=||(I-Delta/L^2)f||_2,             L=2197.             (B53.1)
```

The exact max-shell count and Fourier weight inequality give

```text
sum_k (1+|k|^2/L^2)^(-2)
 <=32L^3+12L^2+20L/3+1<582583^2,
C_L=582583,                  C_N=5C_L/2.                    (B53.2)
```

For the scaled velocity `v=u/L`, put `H=-Delta/L^2`, `B=I+H`, and
`R=||B(v-v_46)||_2`. The endpoint identity

```text
||B^(3/2)W||_2^2=R^2+||H^(1/2)BW||_2^2                    (B53.3)
```

closes the difference estimate without a false low-frequency spectral gap. The complete base cap
and growth ledger are

```text
M_0=77rho+(C_p+K_Y S_H^7)/L,
A=C_N(2M_0+1),                  K=A+A^2/2,
N=ceil(KS_H)=93452058075.                                  (B53.4)
```

Every horizon-dependent quantity is recomputed at `S_H=9.5e-10`. Since `e<4`, the exact symbolic
initial radius

```text
eta_H=2^(-110),
delta_0=2^(-(2N+111))                                      (B53.5)
```

gives `R_L(u(s)-u_46(s))<2^(-111)<eta_H` through the whole common horizon. The denominator of
`delta_0` is intentionally represented by its exponent rather than materialized.

The physical diagnostic transfer retains every nonlinear term. If `eta=R_L(u-u_46)`, set

```text
r_2=2U_H eta+eta^2,
r_3=3U_H^2 eta+3U_H eta^2+eta^3,
dE=r_2/2,       dX=L^2r_2,       dP=L^4r_2,
dT=L^3C_Lr_3,   dF=LC_Lr_3.                                 (B53.6)
```

The six-term signal, five-term gamma, and two-term P2 ledgers then prove exactly that `2^-100`
fails the negative `H_gamma` margin, `2^-101` is the first passing dyadic in that search, and the
promoted `2^-110` radius passes every sign. At the promoted radius, the active negative-slab gamma
error is less than `2e-3` of the base margin.

To make the neighborhood genuinely three-dimensional rather than merely include 3D members, add
the exact transverse shear on the Hermitian modes `+-(0,0,1)` with amplitude

```text
eta_3=delta_0 L^2/[8(L^2+1)].                              (B53.7)
```

The modes `p_-=(-3L,-L,0)`, `p_+=(-3L,L,0)`, and `k_3=(0,0,1)` satisfy

```text
det(p_-,p_+,k_3)=-6L^2.                                    (B53.8)
```

The ball of physical `R_L` radius `eta_3/4` around the perturbed center has positive distance from
every rotated planar Fourier-support subspace, remains inside the base-centered `delta_0` ball,
and has a nonzero exact mixed nonlinear interaction on 20 modes.

Consequently every mean-zero divergence-free datum in that open ball has a unique strong solution
through `S_H`, satisfies `Gamma>1` at `s=1/(2e9)`, and satisfies `0<Gamma<1` throughout
`[8.125e-10,8.126e-10]`. Continuity forces an intervening zero of the division-free `H_gamma`.
The current ledger does not keep `T>0` on the entire bridge, so it makes no `Gamma=1` crossing
claim.

The theorem checkpoint is `53db54b6107cab6deab8db41240491022067a860`. Two independent hostile
reviews returned `PROMOTABLE` after the exact models were hardened against synchronized term and
margin forgery. The focused module returns `8 passed`. Frozen hashes are

```text
62859050218c1d248db270e44cd3a7f5bb8406aae30d1e5881f52207317140a7  proof
d768eb6ba76e45791ab87e9717a8108e7b324162f32c627fbec44f2fc1ce0d57  test
```

### Breakthrough-53 integrated replay

The manifest contains 101 test modules and 880 collected tests. The 32-way isolated-module replay
gave `879 passed, 1 expected skip`. Repository Ruff passed; strict mypy passed all 120 Python
files; `git diff --check` was clean. The format diagnostic preserved the exact 38-file historical
baseline and reported 82 already-formatted files. All four finite-support native verifiers rebuilt
under strict C++20/OpenMP warning flags. The protected inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B53 is a real open-set theorem for genuinely three-dimensional strong solutions, but only on an
extremely short interval and only for two separated diagnostic observations. It proves no P1 or
critical Morrey estimate, no persistence or arbitrary-data continuation criterion, no blowup or
global regularity, and no solution of the Clay problem. The next exact question is whether a
subdivided bridge enclosure can retain `T>0` between the two observations and thereby certify an
actual continuous `Gamma=1` passage for the whole open ball.

### Breakthrough-54 genuine Gamma-one passage on the three-dimensional ball

The [bridge theorem](proofs/b46-genuinely-3d-gamma-one-bridge.md) closes the only missing
denominator in B53. Throughout this result, a datum in the B53 open ball means a real mean-zero
divergence-free datum in that relative `H^2` ball. The ball, topology, center, radius, and common
strong-solution horizon are unchanged.

The complete bridge unexpectedly closes as one exact rational slab:

```text
I=[a,b]=[1/2000000000,13/16000000000].                     (B54.1)
```

Recomputing the B52 sixth-order center and its common-horizon tail on this entire slab gives the
deliberately simple exact lower orientations

```text
X_46^- >3*10^19,             (T_46/s^2)^- >4*10^26.       (B54.2)
```

The B53 state radius `eta=2^-110` gives the physical primitive errors

```text
dX<1/10^19,                  dT<1/500.                     (B54.3)
```

The second error is for physical `T`, while B52 encloses `T/s^2`. Since `s>=a`, the correct
transfer uses the left endpoint square:

```text
T(u(s)) >=a^2 (T_46/s^2)^- -dT,
X(u(s)) >3*10^19-1/10^19>0,
T(u(s)) >10^8-1/500=49999999999/500>0.                    (B54.4)
```

Subtracting `dT` directly from the quotient or using `b^2` as a lower endpoint would be invalid;
the executable certificate rejects the latter mutation. The exact base and transferred rational
strings are additionally locked by SHA-256:

```text
8ef2c98182c34a80097bd9bb25da8688fd96f42276c08a9bbbfeff7297595899  base X lower
c5bcb9b011514c3f5b63d084853ccede72b6d9e2dd3c0ef2ed334cf4ec7c77e7  base T/s^2 lower
d51d8fc965a62cd2a990a0d48e6cf6ecdc436be18b9e349731c0713573d954ac  transferred X lower
2b072140955332f9ae2df8679c8af8fe1c5f26fcbb8ba642d51f3f2702ddeb8a  transferred T lower
```

B53 supplies strict `H_gamma>0` at the left endpoint and strict `H_gamma<0` at the right
endpoint. The strong solution and its `H^2` diagnostics are continuous, and (B54.4) keeps the
denominator `X^2T` strictly positive on the connected bridge. Therefore

```text
Gamma-1=H_gamma/(X^2T)
```

is continuous and changes sign. For every datum in the open ball there exists a
datum-dependent `s_*(u_0)` strictly between the endpoints with `Gamma(s_*(u_0))=1`. This is not a
common crossing time, uniqueness, monotonicity, or first-crossing theorem. No bridge-wide `G` or
P2 sign is needed; at a crossing, `PG=X^2T` and positivity of `P,X,T` imply `G>0`.

The frozen Pydantic certificate reconstructs the B52 and B53 source enclosures rather than
trusting detached margins. Its mutations reject synchronized margin forgery, a right-endpoint
square, the stale exponent 109, a wrong slab count, forged minima, and forged endpoint signs.
Three independent hostile reviews rederived the scaling and interval arithmetic, checked the
relative-phase-space quantifiers and scope, and attacked the certificate. All three returned
`PROMOTABLE` on the frozen bytes.

The theorem checkpoint is `94a6ada1db7fa5d4c917866c1707215ac41bfec5`. The focused module
returns `6 passed`. Frozen artifact hashes are

```text
43ed4dbf4f54bdfaac019e3ead062efa4b027bd7dc40a89072349c7be3b9b6de  proof
48951ddf103907464d523decb4e8f2eddd3b1fc194339157113fac1e8d66e2b4  test
```

### Breakthrough-54 integrated replay

The manifest contains 102 test modules and 886 collected tests. The 32-way isolated-module replay
gave `885 passed, 1 expected skip`. The adjacent B52--B54 replay gave `24 passed`. Repository Ruff
passed; strict mypy passed all 121 Python files; `git diff --check` was clean. The format diagnostic
preserved the exact 38-file historical baseline and reported 83 already-formatted files. All four
finite-support native verifiers rebuilt under strict C++20/OpenMP warning flags.

The general scanner parsed 121 files, 2,783 functions, and reported 123 annotation review sites;
the two added sites are fully annotated Pydantic validators and the scanner flags them because it
does not recognize their return annotation. The Pydantic scanner parsed 121 files, 168 models,
and 1,159 fields, with the same three pre-existing review findings: two unrelated experimental
`model_construct` calls and the deliberately required nullable B51 `failed_slab` field. The final
scanner outputs were written to temporary paths. The protected inventory remains byte-identical at
SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

Under the repository evidence taxonomy, B54 is an E5 continuum theorem on the stated short
interval. It proves a literal `Gamma=1` passage for every admissible datum in one extremely small
open ball consisting entirely of genuinely three-dimensional data. It does not prove P1, a
critical Morrey estimate, long-time persistence, an arbitrary-data continuation criterion,
singularity, blowup, global regularity, or the Clay problem. Positive distance from every rotated
planar Fourier-support subspace also does not prove exclusion from every other symmetric or
perturbative globally regular class.

The next exact target is a quantitatively three-dimensional center rather than an infinitesimal
transfer from a 2D3C orbit: choose a fixed rational transverse amplitude independent of the B53
stability radius, prove a predeclared positive relative distance from every planar support
subspace, and construct its full mixed-mode Taylor and tail ledger. Only after that direct center
has an exact `Gamma=1` passage should it be recentered into a new open ball.

### Breakthrough-55 fixed-amplitude genuinely three-dimensional passage

The [fixed-center commutator theorem](proofs/b46-fixed-center-h2-commutator.md) and
[sixth-order passage theorem](proofs/b46-fixed-center-sixth-order-passage.md) complete that target
without using B53's microscopic shear. The physical datum adds the Hermitian shear at
`+-(0,0,1)` with the ordinary rational amplitude `A=1`. Exact support geometry gives

```text
dist_RL(u_*, union_P X_P)^2/R_L(u_*)^2 > 10^-14,
dist_RL(u_*, union_P X_P)^2
 =46596189552200/23298085122481>2.                       (B55.1)
```

The datum has 22 occupied modes and 40 nonzero mixed planar--transverse interactions. Its complete
three-dimensional Taylor recurrence has exact support sequence

```text
22, 154, 970, 4912, 20246, 70040, 209004.                (B55.2)
```

This is a direct evolution of every mixed mode, not a perturbative transfer from the planar B46
orbit.

The main analytic repair is a finite-center `H^2` commutator. With `v=u/L`, `s=L^2t`,
`H=-Delta/L^2`, `B=I+H`, and `Q=-(1/L)P(a dot grad b)`, the complete linearization satisfies

```text
|Re <Be,B{Q(p,e)+Q(e,p)}>| <= C_mix[p] ||Be||_2^2.       (B55.3)
```

Only the first transport term cancels; `Q(e,p)` is retained. A hostile audit caught and repaired
an omitted `L^-1` in the draft curl identity, and the executable proof contains a nonzero exact
commutator replay. For the sixth-order center, termwise upward rational moment rounding at scale
`10^-40` gives

```text
sup C_mix[p6] <100891,
sup ||B(v-p6)||_2 <1.346e-36,
sup R_L(u-Lp6) <2.957e-33.                               (B55.4)
```

The bound is cutoff-independent. The projected residual only improves it in Galerkin systems;
uniform `L^infinity H^2` and `L^2 H^3`, lower semicontinuity, local uniqueness, and the `H^2`
continuation alternative pass it to the actual strong solution.

Exact low-degree primitives plus rigorous Wiener majorants for every omitted quadratic degree
7--12 and cubic degree 7--18 certify

```text
s=1/2000000000:
  4.3761e42 < H_gamma < 4.3808e42,

s=13/16000000000:
 -2.3088e40 < H_gamma < -1.8467e40,

1/2000000000 <= s <= 13/16000000000:
  X>3.4677e19,  P>1.6740e27,  T>1.0467e8,
  G>7.5182e19,  P2>1.0041e27.                            (B55.5)
```

Thus the fixed center itself has a literal continuous `Gamma=1` passage. In the open-ball
corollary, datum means a real mean-zero divergence-free `H^2` datum and the ball is relative to
that phase space in `R_L`. The diagnostic transfer
ledger then searches dyadic physical trajectory radii without importing B53's choice. The largest
passing radius is `eta=2^-106`; `2^-105` fails. Decomposing the exact center orbit as `p6+e0`
keeps the stability growth linear in the finite-center moment and proves

```text
aS<9.585e-5,
R_L(u_0-u_*) < eta(1-aS) >1.2324e-32                    (B55.6)
```

implies the complete endpoint and positive-bridge ledger. By (B55.1), every initial datum in this
new open ball has positive distance from every planar Fourier-support subspace. The stability
exponent 106 replaces B53's generic
Gronwall exponent near `2*93452058075`; it is not merely a fixed-amplitude center with the old
infinitesimal radius hidden underneath.

The canonical JSON artifact is a scalar certificate, not the sole evidence. A committed full
replay rebuilds all seven exact fields with up to 32 cores, checks their canonical digests, and
byte-compares the artifact. The fast Pydantic replay independently reconstructs residuals,
primitive intervals, every `G,H_gamma,P2` product, the maximal dyadic target, and the open-ball
radius. The runner fails closed on invalid Gronwall denominators, negative radii, reversed
intervals, or any lost sign.

B55 remains a local theorem on a time interval already controlled by strong local well-posedness.
It proves no P1 or critical Morrey estimate, no long-time persistence, no arbitrary-data
continuation criterion, no singularity or blowup result, no global regularity, and no solution of
the Clay problem.

### Breakthrough-55 integrated replay

The theorem checkpoint is `5015d6e97817c407e45f2f89c1cafe8e704f6629`. The frozen artifact
hashes are

```text
fc87f8fc64d36ddb8a1b41059c687868986d9335656e69c988f2471efd67e679  commutator proof
b120cc9bea962d0721af6034e3781eb1528599c2f60212fcaa7774d591a8b133  commutator test
17afc015eb92c0066423d0e15b5a3f6d5e98a26fd11d16b70507173a22cb9aed  passage proof
e7259df9b8e9865194d57656690e785e8ae3453aa5c07c166eb4a53df3cffdd9  full generator
c144e3d192c2ac5296899a62aca85f90ee28a1c88283d6e3074d135e80385dc4  passage test
9d36c00fd54bbf4e605e4ea20e5de3f9a519ce10eb6d022a9471f567fcfaab8d  certificate
```

The focused B55 pair returns `11 passed`; the adjacent B51--B55 replay returns `35 passed`. The
complete manifest has 104 test modules and 897 collected tests. The established 32-way
one-module-per-process replay gives `896 passed, 1 expected skip`, with every process exiting zero.
Ruff is clean, strict mypy passes 124 Python files, `git diff --check` is clean, and the format
diagnostic preserves the exact 38-file historical baseline with 86 files already formatted. All
four native verifiers rebuild under strict C++20/OpenMP warnings-as-errors. The README audit
returns `PASS`.

The general scanner parses 124 Python files and 2,855 functions, with 129 annotation review sites.
The Pydantic scanner parses 124 files, 172 models, and 1,208 fields; its three findings are the
same two unrelated experimental `model_construct` calls and the deliberately nullable B51
`failed_slab`. Scanner outputs were redirected to `/tmp`. The protected unrelated inventory
remains byte-exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

Three independent hostile reviews rederived the analytic, diagnostic, and certificate layers.
Each ran a full no-write 32-core replay from the frozen generator, rebuilt the 209,004-mode sixth
coefficient, and byte-matched the 661,614-byte certificate. All three returned `PROMOTABLE` after
the `L^-1`, fail-open, and relative-phase-space repairs described above.

### Breakthrough-56 periodic dilation is a family, not a recurrence

The [periodic-dilation theorem](proofs/b55-periodic-dilation-recurrence-obstruction.md) tests the
first proposed route out of B55's local interval. For every integer `m>=1`, the same-torus unit-
viscosity covering symmetry is

```text
u^(m)(x,t)=m u(mx,m^2t),       L_m=mL,       q_m=mq.       (B56.1)
```

At corresponding times, exact Fourier relabeling gives

```text
E_m=m^2E,       X_m=m^4X,       P_m=m^6P,
T_m=m^6T,       F_m=m^4F,       G_m=m^8G,
H_gamma,m=m^14H_gamma,          P2_m=m^6P2,
Gamma_m=Gamma.                                                (B56.2)
```

Thus B55 generates infinitely many distinct smooth same-torus solutions with the same normalized
passage and physical bridge times divided by `m^2`. With `R_(mL)(D_mf)=mR_L(f)`, the normalized
Taylor recurrence, 209,004-mode support count, commutator moment, residual, tail, and relative
planar distance are conjugate rather than recomputed.

The open ball has a crucial qualifier. Dilation maps it exactly onto a relative ball in the proper
closed Fourier subspace supported on `m Z^3`. It is not a scale-invariant full-phase-space ball.
For arbitrary off-sublattice perturbations, the full-lattice algebra constant must be recomputed at
`mL`; it grows like `m^(3/2)`.

Critical amplitude is rigid. Substitution of `a u(nx,bt)` produces residual coefficients `b-n^2`
and `an-b`. The B55 launch has 22 modes while its nonlinearity has 136, including 132 modes outside
the launch support. An explicit off-support coefficient first forces `an=b`; a nonzero heat mode
then forces `b=n^2`, hence `a=n`. Attenuating the dilates does not preserve the unit-viscosity B55
orbit.

This rigidity exposes two exact finite-energy obstructions. A state return

```text
u(T,x)=m u(0,mx),       m>1,                               (B56.3)
```

would increase kinetic energy by `m^2`, contradicting viscous decay. Quantitatively, entering the
scale-`m` launch ball costs a state energy floor proportional to `m^2`. Stronger still, the inflated
B55 bridge retains

```text
X>3*10^19,       Delta t=1/15445788800000000.              (B56.4)
```

Every complete scale-`m` bridge therefore dissipates more than `1942m^2`; the frozen certificate's
actual lower endpoint gives about `2245.1217m^2`. Pairwise disjoint passages of one finite-energy
solution must satisfy `1942 sum m_j^2<E(0)`, so there cannot be infinitely many certified B55
bridges even at repeated bounded scales.

Spectral superposition does not decouple the packets. The exact scale pairs `(2,3)`, `(3,5)`, and
`(5,7)` have disjoint launch supports but each produces 360 nonzero mixed modes. Natural critical
copies also have squared homogeneous `H^r` cost proportional to `m^(2r+2)`, already nonsummable in
kinetic energy.

The theorem checkpoint is `f1b449336f95482b6ea22ba6b2fe7fa6e2ef6b02`. The proof and executable
hashes are

```text
f495e4f0a7d8a80a082795b94a061aa284899d00f4b9fbe2172ea271afc18728  proof
d76a84cedc28b2d86506e2e421ddca298844d3152e4ff159a0fc6ec0f0bcbfbb  test
```

The focused module gives 9 passes and the B55--B56 gate gives 20. Two repaired hostile reviews
returned `PROMOTABLE` after requiring the exact off-support witness and fail-closed reconstruction
of every base/scaled ledger.

B56 is a no-go theorem for recurrence through the exact periodic B55 mechanism. It does not rule
out every multiscale flow, an attenuated composite center proved directly, or arbitrary
`Gamma=1` events. It proves no P1 estimate, continuation criterion, singularity, blowup, global
regularity, or Clay result.

### Breakthrough-56 integrated replay

Collection finds 105 test modules and 906 tests. The established 32-way one-module-per-process
replay gives `905 passed, 1 expected skip`; the slowest exact module completes in 748.95 seconds.
Ruff is clean, strict mypy passes 125 Python files, and `git diff --check` is clean. The diagnostic
format endpoint preserves the exact 38-file historical baseline with 87 files already formatted.
All four native verifiers rebuild under strict C++20/OpenMP warnings-as-errors, and the README
audit returns `PASS`.

The general scanner parses 125 Python files and 2,881 functions, with 133 annotation review sites.
The Pydantic scanner parses 125 files, 176 models, and 1,244 fields; its three findings remain the
same two unrelated experimental `model_construct` calls and the deliberately nullable B51
`failed_slab`. Both scanner outputs are under `/tmp`. The protected unrelated inventory remains
byte-exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### Breakthrough-57 direct attenuated two-scale center

The direct-composite route left open by B56 is now an exact theorem packet. Freeze

```text
U_0=u_*+(1/9)D_2u_*,       L_c=4394,
q_1=8788,                   q_2=17576.                    (B57.1)
```

The datum has 44 Fourier modes. Exact convolution produces 358 nonzero mixed nonlinear modes, so
this is one genuinely coupled solution rather than a sum of independently evolved B55 copies.
The natural amplitude `a=1` misses the relative high-center B55 ball by more than 32 decimal
orders and has negative low-cutoff P2. For the entire one-parameter launch family, the exact low-
cutoff P2 threshold is

```text
a^2 < theta_P2=0.015619237119300617... .                  (B57.2)
```

Thus the predeclared `a=1/9` passes and `a=1/8` fails. At `a=1/9`, both cutoffs have
`T=F=G=H_gamma=0` at launch, positive `T'`, `G'`, `H_gamma'`, negative `F'`, and strict P2.
Because `Gamma` is `0/0` at launch, this proves only a positive punctured-interval orientation,
not a launch-time value or crossing.

The exact normalized Taylor recurrence through order four has support ledger

```text
44, 658, 7478, 58142, 341258.                             (B57.3)
```

Its five canonical field digests and complete Wiener ledger are frozen in the certificate. At
the original slow horizon `H=13/4,000,000,000`, the full-lattice constant is `1,647,721` and the
correct linear finite-center cap gives

```text
C_mix=54241.42899286054...,
D=0.9998237145432732...,
Y_4=1.964767816469118...e-24 <1/16,477,210.                (B57.4)
```

A hostile review caught a draft that had squared the finite-center coefficient. The promoted
certificate reconstructs the corrected linear formula
`C_mix=2 sum_(n=0)^4 M_(3,n)H^n` from the frozen Wiener table and rejects synchronized mutations.

Exact diagnostic remainders then disprove the inherited B55 down-crossing schedule. On the full
predeclared high window `[5e-10,8.125e-10]` and low window `[2e-9,3.25e-9]`, respectively, `X`, `P`,
`T`, `G`, `H_gamma`, and P2 remain strictly positive. In particular, the right endpoints satisfy

```text
6.362939862e59 < H_gamma,q2 < 6.362939864e59,
4.940677067e60 < H_gamma,q1 < 4.940677142e60.             (B57.5)
```

Therefore both windows have `Gamma>1`, but neither contains the proposed down-crossing. This
rules out that schedule; it does not rule out a later crossing.

The theorem checkpoints are `1f19243`, `89395b1`, and `e9ba7d1`. The principal frozen hashes are

```text
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097  launch proof
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d  launch test
42451755ee0aac6691fc996a9a7869eee251fd57c50e06cf192cdf77aa60139e  quartic certificate
22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555  diagnostic certificate
```

The clean 32-worker field replay took `453.716985699255` seconds and observed peak aggregate PSS
`27,596,119,040` bytes. The diagnostic replay took `470.880510953255` seconds and observed peak
aggregate PSS `18,193,119,232` bytes. Two independent hostile reviews of each promoted layer
returned `PROMOTABLE` after the coefficient repair.

### Breakthrough-58 simultaneous supercriticality at two cutoffs

The sealed B57 fields and primitive ledgers extend without another Fourier recurrence. At the
predeclared horizon `S=1/100,000,000`, recomputation gives

```text
C_mix(S)=54241.48779334941...,
D(S)=0.9994575826220665...,
Y_4(S)=5.42068110544246e-22 <1/16,477,210.                 (B58.1)
```

The actual strong solution is therefore controlled through `S`. The high-cutoff bridge
`[5e-10,S]` and low-cutoff bridge `[2e-9,S]` both retain strict positivity of `X`, `P`, `T`, `G`,
`H_gamma`, and P2. Their intersection proves

```text
Gamma_(q1)(s)>1 and Gamma_(q2)(s)>1
for every 1/500,000,000 <=s<=1/100,000,000.               (B58.2)
```

This is simultaneous scale-indexed supercritical efficiency along the same exact genuinely
three-dimensional solution. The complete bridge lower bounds include

```text
high: T>4.7270522893e16, H_gamma>3.8997382263e59,
low:  T>1.9204446432e17, H_gamma>3.0390742146e60.          (B58.3)
```

The theorem commit is `5802748`. The proof and executable hashes are

```text
df244ca09434fb682fb9524f1f29d0d6c378a7116a0d10d8bc565084472ced13  proof
a6e255b7876b487d2cc3109fe21915ff1942440f7244559bae4f41f12eb11e6a  test
```

Two final hostile reviews independently returned `PROMOTABLE`. The next obstruction is scalar
enclosure sharpness, not field generation: the quartic center's `H_gamma` remains positive much
farther, but the rigorous global-Wiener `T` enclosure loses its sign before `s=10^-7`. A mode-aware
targeted remainder, or a higher Taylor order only for the scalar diagnostic ledger, is the next
falsifiable step.

B57--B58 are center-only local theorems. They prove no `Gamma=1` crossing, recurrence, open ball,
P1 or critical Morrey estimate, arbitrary-data continuation criterion, singularity or blowup,
global regularity, or solution of the Clay problem.

### Breakthrough-57--58 integrated replay

The adjacent B55--B58 semantic gate returns `32 passed`; the B57--B58 subset independently returns
`23 passed`. Collection finds 929 tests. These focused validators replay the exact scalar and
certificate relations without regenerating the two expensive Fourier artifacts. The committed
32-core regeneration records remain the evidence for the full 341,258-mode field and diagnostic
ledgers.

Targeted Ruff is clean, strict mypy passes 131 Python files, `git diff --check` is clean, and the
README audit returns `PASS`. All six documented proof, test, and certificate hashes match the
current bytes. The protected unrelated inventory remains byte-exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### Breakthrough-59 adaptive exact interval partition

The first post-B58 attempt changed the time geometry rather than the field estimate. Replacing one
long bridge by eight exact rational slabs,

```text
[2,10], [10,20], [20,30], [30,40], [40,50], [50,52], [52,54], [54,55] ns,
```

retains strict positivity of `X`, `P`, `T`, `G`, `H_gamma`, and P2 for both cutoffs throughout
`[2e-9,55e-9]`. The next slab `[55e-9,56e-9]` fails only the high-cutoff `T` enclosure. This is a
certificate boundary, not evidence that the true diagnostic changes sign.

The theorem commit is `31b2ef3`. The proof and executable hashes are

```text
250dcbcb2fae58052316db13d4234c6fb805375c1148bf8d7cb5d08d6991d2ac  proof
9d523d0e3be40b1ff113b34364d97e816ce61c5779a03bab9d52d2acde2faf9b  test
```

### Breakthrough-60 Hilbert-dual stretching transfer

The global Wiener estimate discarded the direction and frequency distribution of the tail. B60
instead computes the direct `L2` Riesz covector of the launch stretching derivative and transfers
the tail in the adapted Hilbert norm. The exact covector has 606 nonzero modes, is checked on all
1,852 real Hermitian divergence-free tangent directions, vanishes outside the complete support,
and has the strict integer norm ceiling

```text
K_S <= 7,099,878,220,263.
```

For normalized tail radius `Y`, center Wiener displacement `Z`, launch size `A_0`, dilation `L`,
and full-lattice constant `C_lat`, the promoted bound is

```text
L^3 K_S Y + L^6 C_lat(6 A_0 Z Y + 3 Z^2 Y
                       + 3(A_0+Z)Y^2 + Y^3).              (B60.1)
```

It closes both cutoffs through `1e-7`, turning B59's `T` failure into a removable artifact. The
theorem commit is `dbb417c`; its proof and executable hashes are

```text
ca02b1d62e14f53eada30a24c9715e33ebfdd69e8814b4015ce2fefb0a0cf83d  proof
5b28fd6d82a9fe758ed475484d89c28994deb606c0987536b93c7524f1f47e62  test
```

### Breakthrough-61 adaptive Hilbert two-cutoff window

Applying the B60 transfer on seven further exact slabs extends the common theorem window to

```text
[2e-9,331e-9].                                             (B61.1)
```

Both cutoff charts retain `X`, `P`, `T`, `G`, `H_gamma`, and P2 on the whole slab union. On the
rejected `[331e-9,332e-9]` slab, only the high-cutoff `G` and `H_gamma` intervals straddle zero;
high `X/P/T/P2` and every low-cutoff quantity remain positive. The theorem commit is `a46dc54`.

```text
b8adf55ed02008bcf716f7cbae4cf918e1e5503542790a2fb2a73990caeada43  proof
e6f384181e4173b086f08483107176494e4463977fa3b83835824a35dabf90e0  test
```

### Breakthrough-62 cutoff-flux Hilbert transfer

B62 computes the exact derivative covector of
`Phi_q(v)=<P_q v,P_q N(v)>_L2` separately at both cutoffs, with the sharp projection convention
`|k|^2<=q^2`. The high gradient has 204 nonzero modes, digest `e9aca3b4...`, and strict ceiling
`840,547`; the low gradient has 224 nonzero modes, digest `cc83c93...`, and strict ceiling
`5,271,167`. No actual launch mode lies on either equality shell, and a synthetic equality-shell
test freezes the convention.

The targeted flux transfer is

```text
L^3 K_F,q Y + L^4 C_lat(6 A_0 Z Y + 3 Z^2 Y
                         + 3(A_0+Z)Y^2 + Y^3).             (B62.1)
```

Eight adaptive slabs certify the common interval `[2e-9,527.775e-9]`. The rejected
`[527.775e-9,527.776e-9]` slab loses only `T`; all other quantities in both charts remain positive.
The theorem commit is `5621246`.

```text
840ea924ef50a633837e4fa1481068114fceaaacbfc97d8a3af388ca55078994  proof
44c7684bd444343c56b591eda6230c44d32bdf22c32e959f21f1f0dcd27c70d5  test
```

### Breakthrough-63 affine stretching covector

B63 keeps the first time variation of the stretching derivative rather than freezing it at launch.
The exact coefficient field `c_1` has 658 modes. The full direct-`L2` covector representing
`D^2S(c_0)[c_1,e]` has 9,634 nonzero Hermitian modes over 5,214 representatives, digest
`a1ecf9e457bed3c74ead028eeb3ec457cf42e8a5a9c852c91e5f7b1dd4ceadd8`, and strict adapted-norm
ceiling

```text
K_1 <= 2,399,724,417,342,327.
```

The transfer becomes

```text
L^3(K_S+sK_1)Y + L^6 C_lat(6 A_0 Z_ge2 Y + 3 Z^2 Y
                            + 3(A_0+Z)Y^2 + Y^3).          (B63.1)
```

Eight exact slabs extend the common window to `[2e-9,2.147184e-6]`. On the next one-picosecond
slab, only `T` straddles zero. The theorem commit is `1fe2040`; two hostile reviews independently
replayed the formula, norm, schedule, and boundary and returned `PROMOTABLE`.

```text
3ae3ca456b62e1e4f05c1a9fbb57d1ef18c0ab7f0446e55cf8a6634b90241b72  proof
9c391384890758bae49a419e0eed5da63f46723a733db41f57102b87847b9203  test
```

An independently replayed scalar Taylor-order attempt was also recorded as negative evidence. Its
exact fifth- and sixth-order contractions do not sharpen the rigorous transfer: the scalar Wiener
majorants erase the phase and direction responsible for the cancellation. A useful higher-order
Duhamel route therefore needs a vector residual or adjoint-directional certificate, not merely more
scalar moments.

### Breakthrough-64 quadratic stretching covector

B64 extracts the complete coefficient of `s^2` in the stretching derivative,

```text
g_2[e]=D^2S(c_0)[c_2,e]+DS(c_1)[e].                       (B64.1)
```

The direct-`L2` pair formula was derived independently before implementation; an early micro-scout
that divided by `|k|^2` was rejected because it represented a different Riesz geometry. The
corrected exhaustive contraction covers 329,032 mixed `c_0,c_2` pairs and 216,811 unordered
`c_1,c_1` pairs. After projection and exact cancellation it has 76,722 signed nonzero modes,
39,855 complete support representatives, and digest

```text
091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07.
```

The executable proves the zero-output sum vanishes, Hermitian symmetry and incompressibility hold,
an independent small witness agrees coefficient by coefficient, 24 large-field actions agree with
the stock operators, and a second 191-task partition reproduces the field exactly. A separate
hostile audit then reproduced it serially and again with 257 partitions.

The adapted exact norm has digest
`055c1a55fb3a8a4b23b35f8fbf05fb6d8ef80bdd53921701967afcbbc51f468c` and strict ceiling

```text
K_2 < 1,204,482,949,799,544,753.                           (B64.2)
```

Writing `z_1=M_(2,1)s`, `Z_ge2=sum_(n=2)^4 M_(2,n)s^n`, and
`Z_ge3=sum_(n=3)^4 M_(2,n)s^n`, the promoted stretching transfer is

```text
L^3(K_0+sK_1+s^2K_2)Y
 +L^6 C_lat(6A_0Z_ge3Y+6z_1Z_ge2Y+3Z_ge2^2Y
             +3(A_0+Z)Y^2+Y^3).                          (B64.3)
```

Eight gap-free exact slabs extend the common two-cutoff theorem window to

```text
[2e-9,2.158282e-6].                                       (B64.4)
```

The final accepted high-cutoff `H_gamma` lower bound is `2.8621823174e57`. On the adjacent
`[2.158282e-6,2.158283e-6]` slab, only the high-cutoff `H_gamma` enclosure straddles zero; high
`X/P/T/G/P2` and every low-cutoff quantity remain positive. This is enclosure insufficiency only.

The theorem commit is `c142fb5`. The proof and executable hashes are

```text
430798fe306e78ca59e0294bfcf6afffbfa124fbe744710a46473292e72e3265  proof
d8e5c21d0bc4a04747c6e36a9bf8188ba8242a2661b8e0f3b18218226054180a  test
```

The focused module returns `7 passed in 400.74s`; Ruff, formatting, strict mypy over 137 files,
and diff checks pass. The independent hostile scout and implementation reviews both returned
`PROMOTABLE`. B64 remains a fixed-datum local theorem. It proves no crossing, recurrence,
open-ball transfer, arbitrary-data continuation, singularity, global regularity, or Clay result.

### Breakthrough-65 exact vertex enclosure for `H_gamma`

B64's rejected slab used ordinary interval composition for

```text
H_gamma(E,X,P,T,F)=2EPT-PFX-X^2T.                          (B65.1)
```

That evaluation repeats the same primitive intervals and loses dependency. B65 observes that when
the already-certified stretching floor satisfies `T_->0`, (B65.1) is concave in `X`. Its minimum
in `X` is therefore at an endpoint; after choosing that endpoint it is separately affine in
`E,P,T,F`. Sequential endpoint replacement proves that the exact minimum over the five-dimensional
primitive box occurs among its 32 vertices.

The validator reconstructs all 32 exact `Fraction` values for both cutoffs on four gap-free slabs,

```text
[2158282,2158298], [2158298,2158303],
[2158303,2158304], [2158304,2158305] ps.
```

This extends the common theorem window to

```text
[2e-9,2.158305e-6].                                       (B65.2)
```

The final high-cutoff vertex lower is `1.2731187169003182e55`, with digest
`c71a8c3be1eee7b931b0e1c35fd4de28f8e8c3e7f52ac2c0fcc932dc7679a5f3`; the low lower remains
`1.5907724320344004e63`. The adjacent `[2.158305e-6,2.158306e-6]` slab loses only the high
vertex lower. High `X/P/T/G/P2` and every low-cutoff gate remain positive.

B65 also freezes the degenerate high-cutoff primitive box at the rejected right endpoint. Its
vertex minimum is `-3.2241025752138036e57`, digest
`5931cbca79f2cedc70cbcd6cf065f94027405e4536a84fcee2e9fa8703e06bb0`. Any slab ending at that
point under the same independent-primitive-box construction contains this degenerate box, so no
repartition of the same enclosure can prove a positive lower there. This is a certificate-method
barrier, not an actual negative `H_gamma` value and not an optimal-horizon theorem.

The obstruction is quantitatively concentrated in the high-cutoff flux radius: `99.990162%` is
the nonlinear transfer, and `99.987486%` of its normalized cubic remainder is the `6A_0ZY` term.
The next falsifiable route is therefore the affine cutoff-flux covector
`DF_q(c_0)[e]+sD^2F_q(c_0)[c_1,e]`, not another interval partition.

The theorem commit is `69d1247`. The proof and executable hashes are

```text
b93d9875fe07ea9383c308c40d4cef3fd33cee644b5b6d4c93a556b641bd5a8d  proof
03b0a573ca26426ec29c4750674af7d9ae83d4b7a8f1cdf313c6575511963011  test
```

The five computational/certificate tests pass in `394.15s`, and the final proof regression passes
after a wording-only repair. A fresh combined replay from the committed B64--B65 bytes returns
`13 passed in 407.09s`. Ruff, formatting, strict mypy over 138 files, collection of 973 tests,
diff checks, and the README audit pass. An independent exact reconstruction matches all eight
accepted digests, the rejected and terminal-box digests, and the flux decomposition. B65 remains
local and fixed-datum and proves no crossing, recurrence, open-ball theorem, arbitrary-data
continuation, blowup, global regularity, or Clay solution.

### Breakthrough-66 affine cutoff-flux covector

B66 retains the first temporal variation of the cutoff-flux derivative. For
`F_q(v)=<P_qv,P_qN(v)>_L2`, with the sharp convention `|k|^2<=q^2`, the new direct-`L2`
covector represents

```text
D^2F_q(c_0)[c_1,e].                                       (B66.1)
```

The exhaustive construction covers all 5,214 representative modes and 20,856 real transverse
directions. A separate closed-mask pair formula, an exact small witness whose covector has support
20, 32 large-field stock actions, zero-mode cancellation, Hermitian and divergence-free checks,
and a 191-task replay independently constrain the result. The exact high/low ledgers are

```text
q=17576: support 5,046, digest 3bc97e37976dcde29fac7c3e7f014def1ca0bfa91e63ea9e6c7b40409c5da05e,
         K_(F,1)<251,775,060,
q=8788:  support 3,734, digest f5382ef9be71e1d62b6425262ed539987dde10f0d5ec863844f685d1f38bf2ec,
         K_(F,1)<516,260,860.                              (B66.2)
```

Writing `Z_ge2=sum_(n=2)^4 M_(2,n)s^n`, the refined physical flux radius is

```text
epsilon_(F,q)
 =L^3(K_(F,0,q)+sK_(F,1,q))Y
  +L^4C_lat(6A_0Z_ge2Y+3Z^2Y+3(A_0+Z)Y^2+Y^3).           (B66.3)
```

At the old B65 boundary this radius is more than 1,388 times smaller than the previous one. Ten
gap-free exact slabs extend the common two-cutoff theorem window to

```text
[2e-9,3.604849e-6].                                       (B66.4)
```

On every accepted slab, `T_->0`, so the B65 32-vertex `H_gamma` lemma applies and both charts keep
`X`, `P`, `T`, `G`, `H_gamma`, and P2 strictly positive. The final common `T` lower is
`8.98160676939706641e12`. On the adjacent picosecond and at its right-endpoint point box, `X`,
`P`, `G`, and P2 remain positive but the `T` interval straddles zero. The vertex lemma is therefore
inapplicable there: `H_gamma` is unassessed, and the boundary is only a failure of this
independent-box certificate to prove `T>0`.

The raw window scout had evaluated rejected/point vertices despite that missing premise, and a
separate boundary helper failed before producing an audit because of a strict unequal-length zip.
Those defects are recorded and quarantined; neither is theorem evidence. The committed executable
rebuilds the accepted slabs and endpoint primitive boxes independently.

The theorem commit is `7b75dec`. The proof and executable hashes are

```text
2742fa6a270dedaf17cfeefeed29b2aa5ed6259cf497bea4762f8e7b167cf168  proof
bcf55044f8c18d388b59a49d8c2b050960b498b2cf856164c9fe1967f7fe1c72  test
```

An independent frozen-byte replay returns `7 passed in 506.43s` and a `PROMOTABLE` review. Ruff,
formatting, strict mypy, diff checks, and the protected inventory check pass. B66 is still one
fixed-datum local theorem. It proves no crossing, recurrence, open-ball theorem, P1 or critical
Morrey estimate, arbitrary-data continuation, blowup, global regularity, or Clay solution.

### Breakthrough-67 cubic stretching covector

B67 extracts the next exact stretching coefficient. If `S` is the cubic stretching primitive and
`c_j` are the sealed normalized Taylor coefficients, the new direct-`L2` covector represents

```text
g_3[e]=D^2S(c_0)[c_3,e]+D^2S(c_1)[c_2,e].                (B67.1)
```

The two terms have unit coefficients: `D^2S` already contains both mixed orders. The exhaustive
construction visits `7,478,772` ordered pairs, accounts for 702 zero-output records, and covers a
complete 437,880-mode signed convolution envelope. Exact cancellation leaves 430,358 signed
nonzero modes with digest

```text
6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb.
```

Every realized mode lies inside the complete envelope; the two supports are not claimed equal.
Hermitian, transverse, zero-vector, small-witness, interpolation, and 24 stock-action checks pass.
Independent 128-task and 191-task partitions produce identical fields and norm rationals. The
adapted norm has strict ceiling

```text
K_3 < 793,324,980,405,253,813,937.                        (B67.2)
```

Writing `z_j=M_(2,j)s^j` and `Z_ge_j=sum_(n=j)^4 z_n`, the refined stretching remainder is

```text
R_3=6A_0Z_ge4Y+6z_1Z_ge3Y+3Z_ge2^2Y+3(A_0+Z)Y^2+Y^3,
epsilon_T=L^3(K_0+sK_1+s^2K_2+s^3K_3)Y+L^6C_lat R_3.    (B67.3)
```

At the right endpoint `3.604850e-6` of B66's rejected adjacent slab, the exact removed nonlinear
radius exceeds the new cubic Hilbert radius by more than `1e11`; the positive improvement digest is
`d402c8357b013353435bd4104fa2717f0c41e0358bdd19cf579838bb9fe11bb5`.

Seven contiguous exact slabs extend both cutoff charts to

```text
[2e-9,3.637404e-6].                                       (B67.4)
```

On every accepted slab, `X`, `P`, `T`, `G`, `H_gamma`, and P2 have positive exact lower bounds and
the `T_->0` premise is checked before invoking the B65 vertex lemma. On the adjacent slab and its
right-endpoint point box, `X`, `P`, `G`, and P2 remain positive but `T` straddles zero. Those models
contain no vertex ledger: `H_gamma` is unassessed, not negative.

The theorem commit is `132aae3`. The proof and executable hashes are

```text
8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862  proof
1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4  test
```

Two author runs each returned seven mathematical/certificate passes and one harness-only failure:
an over-specific Pydantic error-message regex. The frozen correction changes only those expectations.
The independent final-byte replay returns `8 passed in 2543.16s (42:23)`, with proof, test, and
protected-inventory hashes identical before and after, and a `PROMOTABLE` hostile review. Ruff,
formatting, strict mypy across 140 files, diff checks, and collection of 988 tests pass.

B67 also freezes only a support inventory for the proposed order-four covector: `81,236,769` raw
pair records, 932,105 representative envelope modes, and no `g_4` or horizon result. Hermitian
reduction would leave `40,616,164` representative nonzero pair evaluations plus a separate 4,441
record zero pass. A hostile architecture review corrected the canonical streaming order to negative
conjugates in reverse first, then representatives forward, and rejected the preliminary 70.3 GiB
figure as a memory bound. At the B67 checkpoint the next authorized step was a bounded staged
one-/four-/eight-worker bucket pilot with measured PSS/RSS, IPC, projection, big-integer, and
scratch peaks. The one-worker phase is recorded below; later scales and a full 12-worker `g_4` run
remain separately gated.

B67 is a fixed-datum finite local two-cutoff theorem. It proves no crossing, recurrence, open-ball
theorem, P1 or critical Morrey estimate, arbitrary-data continuation, blowup, global regularity, or
Clay solution.

### B68 Phase-1 exact bucket and capacity certificate

B68 Phase 1 executes the first bounded order-four pilot without constructing the full field. It
reproduces the sealed `c_0,...,c_4` supports and digests, proves that the separate 4,441-record zero
pass cancels exactly, constructs the complete 932,105-mode representative envelope, and records a
gap-free 114-bucket density table with exact component sums
`(7,507,654,19,128,389,13,980,121)`.

The predeclared first, last, median, and two densest remaining buckets contain 2,018,260 pair
records. Their 38,886 projected representative records have five independently reproduced signed
digests and exact adapted norms. The raw ledger has 1,247 events and digest
`91a89eb09095de6ff2ed79a0c2f0fa6246b56d69f015f860cc991e8c3cde1029`; the compact certificate
and exact executed source are archived in
[the B68 Phase-1 record](proofs/b68-g4-phase1-one-worker-pilot.md).

The cold one-process run reached peak tree RSS `1,910,538,240` bytes and PSS `1,898,954,752`
bytes, never fell below `117,790,478,336` bytes `MemAvailable`, used no additional swap, and wrote
at most `108,546,698` scratch bytes. A frozen hostile audit validates the hashes, telemetry,
selection, artifacts, and protected worktree and returns GO; the focused suite gives
`19 passed in 0.92s`.

This is one measured capacity point, not a worker-scaling law. Its in-process telemetry had a
maximum `3.669620175`-second sample gap. Phase 2 may be designed as a genuine four-worker replay
with an external fail-closed supervisor, but it may not run until that new frozen design receives
separate hostile approval. Eight workers, all 114 buckets, and a new horizon remain unauthorized.

B68 Phase 1 is not the full `g_4` covector, a new time-horizon theorem, global regularity, or a
Clay solution.

### Breakthrough-68 analytic quartic stretching transfer

B68 avoids the 81-million-record full `g_4` contraction. For signed input modes `p,q`, put
`a=|p|_2/L_c`, `b=|q|_2/L_c`, and `r=|p+q|_2/L_c`. A complete three-term case split for the direct
stretching Hessian proves

```text
|D^2S(A)[B,e]|
 <=L_c^3 M_2(A)M_2(B)||(I+Lambda/L_c^2)e||_2.            (B68.1)
```

The proof includes the complex cross-product bound, transverse projection, exact zero-mode
cancellation, both Hermitian signs, and the full signed Wiener aggregation. The diagonal identity
`DS(v)[e]=D^2S(v)[v,e]/2` then gives

```text
Q4_plain=2M_0M_4+2M_1M_3+M_2^2,
Q4_tri=3Q4_plain,
Kbar_4=(1/2)L_c^3Q4_plain=(1/6)L_c^3Q4_tri.              (B68.2)
```

The exact B57 moments give a lattice-threshold-to-`Kbar_4` ratio of `9,886,326`. Applying the same
pair estimate to every unextracted finite-center one-tail term yields

```text
epsilon_T^B68
 =L_c^3 sum_(j=0)^3 s^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(s)Y+C_lat(3P(s)Y^2+Y^3)].           (B68.3)
```

Here `C_lat` remains on the two-tail and three-tail terms: the adapted `l2` tail is never promoted
to a Wiener `l1` input. The executable separately expands the quartic-only remainder and checks
the exact B67-minus-B68 identity. Every energy, enstrophy, palinstrophy, and cutoff-flux transfer
entry is unchanged from B67.

Twenty-one gap-free exact slabs extend both cutoff charts to

```text
[2e-9,3.637481262365085e-6].                              (B68.4)
```

Every accepted slab and the terminal point box have strictly positive exact lower bounds for
`X`, `P`, `T`, `G`, `H_gamma`, and P2. On the next `1e-21` slab, `X`, `P`, `G`, and P2 remain
positive but `T` straddles zero, so `H_gamma` is unassessed. The next point has a negative `T`
lower endpoint; that is an enclosure failure, not proof of the opposite sign. The endpoint is
maximal only on the frozen `1e-21` grid and for this enclosure method.

The complete argument is in
[`proofs/b68-analytic-quartic-stretching-two-cutoff-window.md`](proofs/b68-analytic-quartic-stretching-two-cutoff-window.md),
and its transitive executable certificate is
[`tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py`](tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py).
Their frozen hashes are

```text
8c5281dd5ad0098a76328e5274dc9934bfe73154f859937504e725f10aafc079  proof
0eacbeb1052e818b33f60e720e3c337e6a1a777e5178119b18d130e5c7bed7bd  test
```

Two independent frozen-byte hostile reviews returned GO. The final transitive replay returned
`6 passed in 2534.46s (42:14)` with exit status zero, no swap activity, and identical proof/test
hashes before and after. Repository-wide Ruff linting and strict mypy pass; the B68 executable
also passes Ruff's formatting check. The repository-wide formatting gate remains baseline-red on
38 unrelated pre-existing files.

The Phase-1 bucket pilot remains valid optional cross-check and capacity evidence, but a full
`g_4` field is no longer a dependency of this theorem. B68 is still a fixed-datum finite local
two-cutoff theorem. It proves no crossing, recurrence, open-ball theorem, P1 or critical Morrey
estimate, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

### Breakthrough-69 mixed Hilbert tail transfer

B69 adapts both infinite-dimensional slots of the stretching Hessian while keeping only the finite
center in a Wiener moment. For `a=|p|_2/L_c`, `b=|q|_2/L_c`, `r=|p+q|_2/L_c`, and the B68
three-term numerator `N`, the normalized multiplier satisfies

```text
N/[(1+r^2)(1+b^2)] <= (1+a)^2,

|D^2S(A)[B,e]|
 <=L_c^3 M_2(A)||B||_B||e||_B.                          (B69.1)
```

The three multiplier terms are bounded by `a^2`, `a+1/2`, and `a+1/2`. For each fixed signed
center mode, `q -> p+q` is an `l2` isometry; Cauchy--Schwarz, Minkowski, complex cross-product and
projection bounds, exact zero-mode cancellation, Hermitian completion, and finite-Fourier density
then prove (B69.1) for arbitrary adapted-Hilbert `B,e`. No Wiener norm is assigned to the tail.

Cubic homogeneity also replaces the old finite-center degree-five-and-higher stretching remainder:

```text
rho_T^B69(b)
 =(L_c^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5) M_i M_j M_k b^(i+j+k).    (B69.2)
```

This is an ordered 90-of-125 triple sum. The exact degrees zero through four remain unchanged, and
`1/6` is the sole polarization factor. The mixed Taylor transfer becomes

```text
epsilon_T^B69
 =L_c^3 sum_(j=0)^3 b^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(b)Y+(1/2)P(b)Y^2+C_lat Y^3],        (B69.3)

epsilon_T^B69
 =epsilon_T^B68-L_c^6(3C_lat-1/2)P(b)Y^2.               (B69.4)
```

The sole `1/2` on the center-two-tail term comes from the exact cubic Taylor identity. `C_lat`
remains on the pure three-tail term and nowhere else is silently removed.

One gap-free exact slab extends the B68 endpoint to

```text
[3.637481262365085e-6,5.967410282212458e-6],

common window: [2e-9,5.967410282212458e-6].              (B69.5)
```

Both cutoff charts have strictly positive exact `X`, `P`, `T`, `G`, `H_gamma`, and P2 margins on
the slab and terminal point box. At the next frozen `1e-21` grid point,
`5.967410282212459e-6`, the raw bootstrap denominator remains positive but the tail reaches the
locked threshold `1/16477210`. That point fails only the B57 dynamic-tail bootstrap. No primitive
box or `H_gamma` vertex is constructed there, so there is no opposite-sign or continuum-optimality
claim.

The complete argument is in
[`proofs/b69-mixed-hilbert-tail-two-cutoff-window.md`](proofs/b69-mixed-hilbert-tail-two-cutoff-window.md),
and its transitive executable certificate is
[`tests/test_b69_mixed_hilbert_tail_two_cutoff_window.py`](tests/test_b69_mixed_hilbert_tail_two_cutoff_window.py).
Their frozen hashes are

```text
af7136b879d71147bdf06ef692c42fb6629902243a9b8203f494871f73fa7107  proof
c736e247a83de503b7f4ffe179d53294fac5bd72e37a837e1d092304e821bfed  test
```

Two independent frozen-byte reviewers returned GO before and after the final run. The single full
transitive replay returned `7 passed in 2525.73s (42:05)` with exit status zero. GNU `time -v`
recorded `42:58.81` wrapper wall time, `6,361,424` KiB maximum command RSS, and zero swaps; the RSS
figure is not an aggregate process-tree RSS or PSS measurement. Proof and test hashes were
identical before and after. The post-run cheap checks returned `2 passed, 5 deselected in 0.23s`;
seven tests collect; repository Ruff, focused formatting, strict mypy across 142 Python files, and
tracked diff checks pass. Separate no-index whitespace checks cover the two initially untracked B69
artifacts.

B69 is one fixed-datum local two-cutoff certificate. It proves no crossing, recurrence, open-ball
theorem, P1 or critical Morrey estimate, arbitrary-data continuation, blowup exclusion, global
regularity, or Clay solution.

### Breakthrough-70 sharp low-branch tail closure

B70 replaces B57's coarse scalar bootstrap while retaining B69's sealed finite-center and
two-cutoff diagnostic machinery. For Taylor coefficient `c_n` with support count `S_n`, it first
uses the rounding-safe lower moments

```text
L_(j,n)=max(0,M_(j,n)-S_n/10^40),
kappa_n=2M_(3,n)-(11/2)L_(2,n)+9M_(1,n)-(11/2)L_(0,n).  (B70.1)
```

The normalized quadratic term already contains `L_c^-1`. Its ordered residual therefore has the
factor-one bound

```text
rho_d=1_(d=4)M_(4,4)+sum_(i+j=d)M_(2,i)M_(3,j),         (B70.2)
```

with no extra symmetry factor and no second division by `L_c`. The zero-output projector is used
through its contractive identity convention rather than deleting that mode.

With `mu(s)=sum_n kappa_n s^n`, the executable integrates the coefficients exactly:

```text
I_mu(H)=sum_(n=0)^4 kappa_n H^(n+1)/(n+1),
F(H)=sum_(d=4)^8 rho_d H^(d+1)/(d+1),
p_H(R)=F(H)-[1-I_mu(H)]R+C_N H R^2.                     (B70.3)
```

An exact 256-step rational bracket selects the low Riccati branch and checks `R<2/C_N`,
`p_H(R)<0`, and positive retained dissipation. The regularized `Y_epsilon` estimate and compactness
then recover the same bound for the sealed strong solution.

Twenty gap-free exact slabs extend both cutoff charts to

```text
[2e-9,8.387602469384266e-6].                             (B70.4)
```

Every accepted slab and the terminal point box have positive exact lower enclosures for
`X/P/T/G/H_gamma/P2` on both charts. At the next `1e-21` grid point, every low-cutoff enclosure and
the high-cutoff `X/P/T/G/P2` enclosures remain positive; only the high-cutoff `H_gamma` lower
enclosure fails. This is failure of that enclosure on the frozen grid, not an opposite-sign or
continuum-optimality theorem.

The complete argument is in
[`proofs/b70-sharp-tail-two-cutoff-window.md`](proofs/b70-sharp-tail-two-cutoff-window.md), and its
transitive executable certificate is
[`tests/test_b70_sharp_tail_two_cutoff_window.py`](tests/test_b70_sharp_tail_two_cutoff_window.py).
Their frozen hashes are

```text
20f4ba2f5dfa8cdd111251b04e7a4f30c65881ad5f7ea6c7bdb91b97a4b774bf  proof
16f26be68445ddb63250e505fe38875503bc94c1d06a3c3af9176f7f0378f9f5  test
```

The sole full transitive replay launched at `2026-08-28T11:17:29Z`; the first post-exit timestamp
was `12:00:48Z`. That `43:19` observation span is not command runtime. Pytest returned
`7 passed in 2530.98s (42:10)` with exit status zero. GNU `time -v` recorded `43:03.03` wrapper
wall time, `6,318,348` KiB maximum command RSS, and zero swaps; the RSS figure is neither aggregate
process-tree RSS nor PSS. Proof and test hashes were unchanged across the run. Post-run verification
returned `6 passed, 1 deselected in 19.66s`, collected seven B70 tests, and passed repository Ruff,
the focused formatting gate, canonical strict mypy across 143 Python files, tracked diff checks, and
the protected-inventory hash check.

B70 is a fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or P1
result, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

### Breakthrough-71 quadratic cutoff-flux extraction

B71 attacks the exact B70 boundary failure rather than refining its already-positive tail radius.
At the rejected B70 point, the high-chart `H_gamma` box lost positivity by only `28.4992...` flux
units while its flux-transfer radius exceeded `5.27e16`. More than `99.6%` of the nonlinear flux
radius came from the previously unextracted degree-two one-tail terms. B71 reconstructs the exact
cutoff-flux coefficient

```text
g_(F,2,q)[e]=D^3F_q[c_0,c_2,e]+(1/2)D^3F_q[c_1,c_1,e].    (B71.1)
```

The `1/2` is essential. A closed-mask contraction visits all `329,032` mixed `c_0,c_2` pairs and
`216,811` unordered `c_1,c_1` pairs. Deterministic 128- and 191-task partitions produce identical
complete covectors. The high/low signed supports and strict adapted-Hilbert norm ceilings are

```text
q=17576: support 56,926, Kbar_(F,2,q)=35,901,329,212,
q= 8788: support 41,726, Kbar_(F,2,q)=99,004,916,149.      (B71.2)
```

An exact cutoff-2 witness checks 100 complete directions and rejects the wrong self-pair factor.
Twenty-four full-field interior/equality directions and four outside-envelope directions also
agree with an independent stock convolution. Equality-shell inclusion, exterior exclusion,
zero-mode cancellation, Hermitian symmetry, divergence freedom, and complete-support containment
are fail-closed.

Writing `z_n=M_(2,n)b^n`, `Z=z_1+z_2+z_3+z_4`, and `Z_ge3=z_3+z_4`, the remaining flux radius is

```text
R_2=6A_0 Z_ge3 Y+3(Z^2-z_1^2)Y+3(A_0+Z)Y^2+Y^3,
epsilon_(F,q)=L_c^3(Kbar_F0+bKbar_F1+b^2Kbar_F2)Y+L_c^4 C_lat R_2. (B71.3)
```

The executable proves the exact old-minus-new identity, so no degree-two term is dropped. One
exact slab extends the common fixed-datum two-cutoff window to

```text
[2e-9,1.1230100968053876e-5].                             (B71.4)
```

The inherited six `X/P/T/G/H_gamma/P2` gates remain positive on the full common union. On the new
B71 slab, the additional sign-cone prerequisites `2E_-P_--X_+^2>0` and `F_q^+<0` also hold, and
all 32 B65 corners are independently positive. At the adjacent `1e-21` grid point, the exact
Riccati polynomial is positive at `R_cap=2/C_N` while negative at its later convex vertex. The low
root is therefore above the positive-dissipation cap. Diagnostics are deliberately not evaluated
there; this is a radius-cap enclosure failure, not an opposite-sign theorem.

The complete argument is
[`proofs/b71-quadratic-flux-two-cutoff-window.md`](proofs/b71-quadratic-flux-two-cutoff-window.md),
with transitive executable
[`tests/test_b71_quadratic_flux_two_cutoff_window.py`](tests/test_b71_quadratic_flux_two_cutoff_window.py).
Their frozen hashes are

```text
1caad9af6057e55af6a34a85a09745afa2467c098d79bb789250fd2496f51c44  proof
96c8b53fb19fb26e4a48514a8c6cea6ab083a20cd5f62fa4216f59a902ee1a67  test
```

Two independent final-byte reviews returned GO. The sole full transitive replay launched at
`2026-08-28T13:08:32Z`; the first post-exit timestamp was `13:55:23Z`. That `46:51` observation
span is not command runtime. Pytest returned `8 passed in 2741.41s (45:41)`, exit zero. GNU
`time -v` recorded `46:34.21` wrapper wall, `6,349,212` KiB maximum command RSS, `228%` CPU, and
zero swaps; the RSS is neither aggregate process-tree RSS nor PSS. Proof/test and protected
inventory hashes were unchanged. Post-run verification returned `3 passed, 5 deselected in
2.05s`, collected eight tests, and passed repository Ruff, focused formatting, canonical strict
mypy across 144 Python files, tracked diff checks, and the strict README audit.

B71 is one fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or
P1 result, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

### Breakthrough-72 rational lattice-shell radius

B72 returns to the B71 successor's positive-dissipation radius cap. The inherited full-lattice
product bound first rounded the square root of the shell sum to the integer `1,647,721`. At the
fixed dilation `L_c=4394`, the exact shell ledger instead gives

```text
S_L=8,144,950,666,843/3,
C_L^*=6,590,883/4,
(C_L^*)^2-S_L=5,489,579/48>0.                            (B72.1)
```

Thus Cauchy--Schwarz convolution and the unchanged weight/projector estimate permit

```text
C_N^*=(5/2)C_L^*=32,954,415/8,                           (B72.2)
```

exactly `5/8` below B70's integer-ceiling constant. B72 replaces only the nonlinear constant in
the state-error energy estimate. It conservatively retains the old integer `C_lat=1,647,721` in
every stretching and flux transfer box.

With B70's sealed `I_mu` and `F`, the new exact low-root polynomial is

```text
p_H^*(R)=F(H)-[1-I_mu(H)]R+C_N^* H R^2.                 (B72.3)
```

The 256-step rational bracket checks `p_H^*(R)<0`, `R<2/C_N^*`, and positive retained
dissipation. Every radius-dependent energy, enstrophy, palinstrophy, stretching, and B71 quadratic
flux transfer is recomputed at that radius. One exact joined slab extends the common window to

```text
[2e-9,1.1230101277635185e-5].                            (B72.4)
```

Both charts retain positive `X/P/T/G/H_gamma/P2` gates, the B71 `D_->0` and `F_q^+<0` sign-cone
conditions, and all 32 positive corners on the extension. The endpoint radius is approximately
`4.8551916336551566e-7`; its retained dissipation is the exact positive value represented by
`1.3670149817635374e-17`. At the adjacent `1e-21` grid point, the polynomial is negative at its
later convex vertex but positive at `2/C_N^*`. Diagnostics are not evaluated there, so this is
only a positive-dissipation radius-cap failure on the frozen grid.

The complete argument is
[`proofs/b72-rational-shell-radius-window.md`](proofs/b72-rational-shell-radius-window.md), with
transitive executable
[`tests/test_b72_rational_shell_radius_window.py`](tests/test_b72_rational_shell_radius_window.py).
Their frozen hashes are

```text
512ffe8f5a9c300565b0b9d732d8c31b1b34fb9a174eb75863d1eb2a93ed52c5  proof
948c2d3368d0b657ba52971f85d295bd9bb08285d181cb806c7539a6631510c0  test
```

Two independent exact-byte reviews returned GO. The sole full transitive replay launched at
`2026-08-28T14:17:46Z` and the wrapper ended at `15:04:53Z`. Pytest returned
`7 passed in 2771.24s (46:11)`, exit zero. GNU `time -v` recorded `47:07.18` wrapper wall time,
`217%` CPU, `6,331,716` KiB maximum command RSS, and zero swaps. The RSS is command maximum RSS,
not aggregate process-tree RSS or PSS. Proof and test hashes were unchanged. Post-run focused
verification returned `6 passed, 1 deselected in 3.18s`, collected seven tests, passed Ruff and
focused formatting, passed canonical strict mypy across 146 Python files, tracked diff checks, and
the strict README audit, and preserved the protected inventory hash.

B72 is one fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or
P1 result, arbitrary-data continuation, blowup exclusion, parameter optimality, global regularity,
or Clay solution.

### Breakthrough-73 parameterized coercivity

B73 observes that B70's symmetric Young split is sufficient but not forced. For rational
`lambda>=1`, set `beta=1/(2lambda)` and `alpha=(lambda+lambda^-1)/2`. The exact identity

```text
[alpha+x^2/(2lambda)]^2-(1+x^2)
 =(x^2-(lambda^2-1))^2/(4lambda^2)>=0                  (B73.1)
```

gives

```text
sqrt(Y^2+Z^2)<=alpha Y+beta Z^2/Y.
```

B73 freezes the non-optimized rational choice

```text
lambda=100/61,       beta=61/200,       alpha=13,721/12,200. (B73.2)
```

The B72 energy inequality therefore becomes

```text
(1/2)(Y^2)' +(1-C_N^*beta Y)Z^2
 <=mu(s)Y^2+C_N^*alpha Y^3+d(s)Y,

p_(H,beta)(R)=F(H)-[1-I_mu(H)]R+C_N^*alpha H R^2.       (B73.3)
```

The exact bracket requires `p_(H,beta)(R)<0`, `R<1/(C_N^*beta)`, and positive retained
coercivity. The B70 regularized first-exit and compactness passage survives with fixed positive
`beta`. B73 then recomputes all five radius-dependent primitive transfers, retaining B71's exact
quadratic flux covector and the conservative integer transfer constant.

The deterministic tick rule

```text
t_i=a+floor((b-a)i/128),       0<=i<=128                (B73.4)
```

produces 128 nonempty, exactly joined slabs and extends the common two-cutoff interval to

```text
[2e-9,1.2278119742045931e-5].                           (B73.5)
```

This is a `9.332226...%` extension over B72. Both charts pass all eight extension gates and all 32
corners on every slab. Even on the terminal slab, the high-chart stretching lower enclosure is
approximately `2.0316e17`. The endpoint radius is approximately `7.9593305469756646e-7`, with
exact positive retained coercivity represented by `2.6696522985555088e-16`.

At the adjacent `1e-21` grid point, integrated mixing remains below one and the parameterized
polynomial is negative at its convex vertex but positive at `1/(C_N^*beta)`. The low root is above
the positive-dissipation radius cap. Diagnostics are deliberately not evaluated there. The fixed
parameter is not claimed optimal; this is a grid boundary for this certificate only.

The complete argument is
[`proofs/b73-parameterized-coercivity-window.md`](proofs/b73-parameterized-coercivity-window.md),
with transitive executable
[`tests/test_b73_parameterized_coercivity_window.py`](tests/test_b73_parameterized_coercivity_window.py).
Their frozen hashes are

```text
92fafa371d6807a4ec052ead99c4964853cb9e955990ce68a25ac63178615d2d  proof
0baaa50b620df767ee7bc89cf6283e332bbd62796d7186777b3dacce6f3bfe29  test
```

Two independent exact-byte reviews returned GO for one full transitive replay.

That replay started at `2026-08-28T14:48:14Z`; the wrapper end marker was
`2026-08-28T15:37:49Z`. Pytest returned `7 passed in 2921.81s (0:48:41)`. The
`/usr/bin/time -v` wrapper exited zero after `49:34.97`, using `6032.62` user seconds, `240.20`
system seconds, `210%` CPU, `6,393,288 KiB` maximum command RSS, and zero swaps. The RSS figure is
not aggregate process-tree RSS or PSS. The proof and test hashes above and the hash of the
pre-existing unrelated untracked `pydantic_inventory.json`,
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`, were unchanged.
Post-run verification returned `6 passed, 1 deselected in 120.10s`, collected seven tests, passed
repository Ruff and focused formatting, and passed canonical strict mypy across 146 Python files.

B73 is one fixed-datum, fixed-parameter local two-cutoff theorem. It proves no crossing,
recurrence, open-ball or P1 result, arbitrary-data continuation, blowup exclusion, parameter or
continuum optimality, global regularity, or Clay solution.

### Breakthrough-74 signed joint-Gram window on a genuinely three-dimensional datum

B74 replaces one triangle inequality in B73 by the exact signed Gram matrix of the launch and
affine stretching covectors. On the adapted space with

```text
W=I+Lambda/L_c^2,       ||e||_B=||We||_2,
```

the compatible Riesz representatives are

```text
u_0(k)=L_c^2|k|^2/(L_c^2+|k|^2) grad_E S(c_0)(k),
u_1(k)=L_c^2/(L_c^2+|k|^2) g_1(k).                     (B74.1)
```

The extra `|k|^2` in `u_0` is required because B60 begins with the enstrophy Riesz gradient;
B63's `g_1` is already the direct L2 covector. Full signed Hermitian Parseval summation gives

```text
q(s)=||u_0+s u_1||_2^2=n_0+2cs+n_1s^2,
|DS(c_0)[e]+sD^2S(c_0)[c_1,e]|<=sqrt(q(s))||We||_2.    (B74.2)
```

The exact cross term is negative. Its fraction digest is
`0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba`; the full Gram triple digest
is `12f7870fc7371a0e01461ded07ada4610e25abe61bbb6121f1a276500c86c09f`, and the positive determinant
digest is `d2e4eb6bddb642e9d3bc2b5ee032d171c2a3ef7a9187ebe9160dd5c4f8bf8bff`. The executable reconstructs
the same 596-digit-over-569-digit cross term by both the complete 9,634-mode B63 covector and a
direct six-placement Hessian action on `W^-1u_0`.

The turning point `-c/n_1=3.8665949034333194...e-4` lies beyond the entire B74 range. Thus `q` is
decreasing on every new slab. The code first takes the mathematically general
`max(q(a),q(b))`, then proves the left endpoint is active. Exact strict square brackets give the
three joint ceilings

```text
7,096,087,710,390,
7,096,087,084,441,
7,096,086,959,876.                                      (B74.3)
```

Only B73's `K_0+sK_1` triangle term is replaced. The `b^2K_2`, `b^3K_3`, analytic `Q_>3`,
two-tail, three-tail, flux, and generic formulas are retained and rebuilt at the new radius, so
no Taylor term is dropped or counted twice.

B74 freezes

```text
beta=6093/20000,
lambda=10000/6093,
alpha=137,124,649/121,860,000.                           (B74.4)
```

The B73 square identity and regularized compactness passage remain valid. A 256-step rational
low-root bracket retains exact positive dimension-uniform dissipation. Three joined slabs extend
the common two-chart interval to

```text
[1/500,000,000,12,280,647,058,036,572/10^21].           (B74.5)
```

Both charts pass all eight extension gates and all 32 B65 corners on every new slab. The ordered
margin and corner digests are
`45be5a92c97c9fa9f392314f0b644899ae3131780545cca60b7f9c6fc0b926df` and
`f82e6f1b02063fa3a77ffa5923de4b4f9b1d01f38d47de5019a20228e5778824`. The endpoint radius is
approximately `7.9684746982687618e-7`; its exact positive retained dissipation is approximately
`2.9747601350517985e-17` and has digest
`60391d02415afb249b846d335bc9229af7285a76ced61d12cb8bafb88dc5aac0`.

At the adjacent `10^-21` grid point, integrated mixing is still below one, the scalar polynomial
is negative at its convex vertex, the positive-dissipation cap precedes that vertex, and the
polynomial is positive at the cap. Its cap digest is
`900bb75e7e3c85c216be1d58825925066a86e7548b4585eaccc8b3288e76ec9d`. Diagnostics are not evaluated
there. This is only a fixed-beta rational-grid radius-cap boundary.

The datum in this chain is the normalized B56/B57 44-mode field, digest
`2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608`, not the earlier invariant
2D3C datum. Its modes `(-6591,-2197,0)`, `(-6591,2197,0)`, and `(0,0,1)` have determinant
`-28,960,854`. Complete normal enumeration gives a strictly positive relative adapted squared
distance from every rotated planar Fourier-support space. At `(0,0,1)`, the coefficient and its
curl are not collinear, excluding Beltrami and modewise pure-helical data. The normalized
cross-scale field

```text
N(c_0)-N(u_low)-N(u_high)
```

has 358 nonzero modes and digest
`ce3b12c9871c32918473ed11d9ff3bf01f0f74f8e03497428883149de0448df6`, proving the two scale packets
are dynamically coupled. These facts exclude rotated 2D/2D3C, Beltrami, pure-helical, and
dynamically decoupled descriptions. They do not classify the datum against every quantitative
near-2D, small-data, perturbative, or symmetry-based regularity class.

The complete argument is
[`proofs/b74-joint-gram-parameter-window.md`](proofs/b74-joint-gram-parameter-window.md), with
transitive executable
[`tests/test_b74_joint_gram_parameter_window.py`](tests/test_b74_joint_gram_parameter_window.py).
Their frozen hashes are

```text
f9553803ee2140c1f0ba3e13ade68b01499151c74d0e8cfbb18513a36caa26e2  proof
f1d85e0dca6d3173736d371908763fb4290f634b47d12a9aa5e63aa1f1941a4b  test
```

The initial red test used the inherited triangle implementation and failed because it returned
`7.129342324007...e12` instead of the first signed-Gram ceiling `7.096087710390e12`. Two
independent final-byte reviews returned GO only after correcting four audit findings: the common
interval starts at `2e-9`, the planar number is a relative squared-distance ratio, the B55 helper
bytes require direct source locks, and dynamic coupling requires the actual cross-scale remainder
rather than a low-packet nonlinear witness.

The corrected nondeferred packet returned `7 passed, 1 deselected in 209.86s`; GNU `time -v`
recorded `3:30.16` wrapper wall, `145,860 KiB` maximum command RSS, `268%` CPU, and zero swaps.
The sole full transitive replay returned `8 passed in 2826.27s (0:47:06)`, exit zero. Its wrapper
recorded `47:58.50` wall, `6004.20` user seconds, `298.20` system seconds, `218%` CPU,
`6,463,964 KiB` maximum command RSS, and zero swaps. Repository Ruff, focused formatting,
canonical strict mypy across 147 Python files, exact-byte hash checks, and tracked diff checks
passed on the frozen candidate.

B74 is one explicitly genuinely three-dimensional, fixed-datum, fixed-parameter local two-cutoff
theorem. It is not a theorem for arbitrary smooth data, does not continue this datum globally,
does not exclude blowup, proves no parameter or continuum optimum, proves no global regularity
theorem, and is not a Clay Millennium problem solution.

### Breakthrough-75 exact local-tube window

B75 removes two avoidable losses from B74's scalar closure.  Starting from the locked Galerkin
error inequality, put `x=Z/Y`, `theta=C_N^*Y`, and `w=sqrt(1+x^2)`.  The nonlinear term and the
full dissipation combine through the exact identity

```text
theta w-(w^2-1)=1+theta^2/4-(w-theta/2)^2.              (B75.1)
```

Maximization over `w>=1` gives the sharp scalar envelope

```text
Phi_C(Y)=C Y^2,                       CY<=2,
         Y+(C^2/4)Y^3,               CY>=2.             (B75.2)
```

This is also the exact envelope of the complete B73 Young-parameter family.  Retuning a fixed or
horizon-dependent parameter cannot improve it without new information beyond the same `Y,Z`
inequality.

Instead of charging one terminal radius over the whole time integral, B75 constructs a finite
local supersolution.  At

```text
H_*=12,281,092,031,359,765/10^21,
N=256,       Q=10^40,       t_i=iH_*/N,                 (B75.3)
```

the executable chooses `R_i` as the first `Q^-1` lattice point satisfying

```text
R_i-R_(i-1)-(H_*/N)[mu(t_i)R_i+d(t_i)+Phi_C(R_i)]>0.   (B75.4)
```

Every row has an exact lower nonpositive neighbor, positive residual, positive root-direction
slope, and a branch bracket that does not cross `CR=2`.  Rows 1--250 are quadratic and rows
251--256 are cubic.  The terminal radius is

```text
R_*=1359875459941971152611828327992623
    /2500000000000000000000000000000000000000
   =5.439501839767885...e-7.                            (B75.5)
```

Its digest is `701b623f969c28d3062cc0203fecf35f7194b5510c79bd5113d283cf5e83144f`.
The ordered row and strict-margin digests are
`5cdb8e7d64272f8a25a2788cf8ef214c65996a9033d846101ff56ddfae8847cb` and
`4934cb2a232882a59dd59abae84c1ea31de18e63fec15bf1871854621a100fc3`.

The division-free proof uses `R_epsilon=sqrt(Y^2+epsilon^2)`.  The first strict row margin absorbs
the initial `epsilon`, and rowwise first-exit induction proves the tube.  Because the cubic branch
uses only nonnegative, not strictly positive, boundary dissipation, B75 then returns to the
original squared inequality and proves the dimension-uniform posterior estimate

```text
(1/2)(Y^2)' +(1/2)Z^2
 <=mu Y^2+C Y^3+(C^2/2)Y^4+dY.                          (B75.6)
```

Thus Galerkin compactness is recovered after the tube without assuming a pointwise `Z` bound or a
tail Wiener norm.

The single terminal radius is supplied to every unchanged B74 transfer formula.  Eighteen exact,
gap-free slabs extend the common two-chart interval to

```text
[1/500,000,000,12,281,092,031,359,765/10^21].           (B75.7)
```

Both charts pass all eight gates and all 32 B65 corners on every slab.  The ordered schedule
margin and corner digests are
`a16427b67e88a5d4bb4321702a70a1ad335b13fad73fe4fe473c57dedf2878a3` and
`3b321c83415e0fda8465fd4e86ae09c7a1df3c26ce705dc63e169f49e6beb508`.
The smallest accepted exact schedule margin is approximately `4.00609e4`.

At the adjacent `10^-21` grid point, B75 independently rebuilds all 256 tube rows.  It assesses
only the two chart copies of the `T` lower enclosure; they are equal and negative, approximately
`-1.2833171e5`, with common exact-fraction digest
`bc323df469ed4c09ae993ee35fe56bbcd94e28c8a28c8fbd9c7e571cc1aa1855`.
Every other adjacent gate, `H_gamma` vertex, and corner is explicitly unassessed.  This is failure
of the frozen grid/tube/enclosure construction, not an opposite-sign result or a continuum
maximum.

The complete argument is
[`proofs/b75-local-tube-window.md`](proofs/b75-local-tube-window.md), with executable
[`tests/test_b75_local_tube_window.py`](tests/test_b75_local_tube_window.py).  Their frozen hashes
are

```text
8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de  proof
0f03e1fd4fb88f7e71df2102c46a5d6860b2a31bc5b6115d92c30a2c2298997b  test
```

The final frozen nondeferred packet returned `7 passed, 1 deselected in 21.38s`; GNU `time -v`
recorded `21.60s` wrapper wall, `160,032 KiB` maximum RSS, `108%` CPU, and zero swaps.  Ruff,
focused formatting, canonical strict mypy across 148 Python files, and diff checks passed.  An
independent exact implementation reproduced the 256 rows, 18 slabs, endpoint, and narrow adjacent
failure and returned exact-byte GO for one full transitive replay.

That sole full replay returned `8 passed in 2866.21s (0:47:46)`, exit zero.  The GNU `time -v`
wrapper exited zero after `48:38.38`, using `5888.90` user seconds, `159.62` system seconds,
`207%` CPU, `6,520,184 KiB` maximum command RSS, and zero swaps.  The RSS value is the wrapper's
maximum command RSS, not aggregate process-tree RSS or PSS.

B75 is one fixed-datum, fixed-ledger local two-cutoff theorem.  It does not continue the datum
globally, prove an invariant neighborhood or arbitrary-data result, exclude blowup, optimize over
row counts, grids, norms, transfers, or continuum time, prove global regularity, or solve the Clay
Millennium problem.

### Breakthrough-76 mean-zero multiplier-gap window

B76 uses a lattice fact that the earlier mixed adapted-Hilbert estimate did not exploit: every
mode in each coefficient of the sealed finite Taylor center is nonzero.  With `L_c=4394`, write

```text
a=|p|_2/L_c,  b=|q|_2/L_c,  r=|p+q|_2/L_c,
N=a|r^2-b^2|+b|r^2-a^2|+r|a^2-b^2|.
```

The first multiplier term obeys the sharper estimate

```text
a^2(r+b)/[(1+r^2)(1+b^2)] <= 3a^2/4,
```

because `s/(1+s^2/2)<3/4`; the exact certificate records the positive quadratic minimum
`min_(s>=0)(3s^2-8s+6)=2/3`.  The other two B69 terms remain bounded by `a+1/2` each.  If
`x=|p|_1/L_c`, then `x>=1/L_c` for every retained center mode, and therefore

```text
N/[(1+r^2)(1+b^2)]
 <=3a^2/4+2a+1
 <=[1-1/(4(L_c+1)^2)](1+x)^2,

kappa=77,264,099/77,264,100.                            (B76.1)
```

This gap is unavailable for `p=0`.  B76 consequently applies it only to the sealed mean-zero
finite center.  The specialized mixed estimate is

```text
|D^2S(A)[B,e]|<=kappa L_c^3 M_2(A)||B||_B||e||_B.       (B76.2)
```

All `c_0,...,c_4` are mean-zero, so the same factor applies to every one of the 90 ordered terms
in B69's degree-five-and-higher finite-center stretching remainder.  B76 multiplies only that
remainder by `kappa`.  Every B75 state transfer, flux transfer, joint-Gram term, `K_2`, `K_3`,
center-two-tail term, and lattice-three-tail term is unchanged.  At the new endpoint the old
high remainder, new high remainder, and exact improvement have digests
`79dc5ece5fd8b76a4038c60a85f70d5c114fe4c006eb2e2da731b64f90dd90bf`,
`feb1a1c8bb93ad6c6de8b6fd2277e3d232a4bff3e6e659c8fc7731f57e2e9ab0`, and
`8325b77913ce32d8a4a904b3b085d2f91f0330bf183daea0550ac6b0eb235919`.

Rebuilding the exact 256-row local tube at the new horizon gives terminal radius

```text
217580077151863075181595819407433
/400000000000000000000000000000000000000.              (B76.3)
```

Eleven gap-free slabs, one uniform terminal radius, both charts, all eight gates, and all 32 B65
corners per chart/slab extend the common interval to

```text
[1/500,000,000,12,281,092,071,034,950/10^21].           (B76.4)
```

The terminal-radius, row, schedule-margin, and schedule-corner digests are respectively
`345b506f97226c9123bd965387777d5191a9030bf9bec8576e2249b0c353337a`,
`7a61e28a7ffb4d5a5bf1be50c2fd96dedf91e05f69b44b86bcba4b5cd40e216c`,
`8b3e69a022d7ee4baa2af265ca2e1bd69e3a3f585683135b9d5ca68e5ed40992`, and
`2a88045d310702ad55852d5d2b8d2092fa12452b56693ff1c3f792ebcbc9bc60`.

The adjacent-width slab ending one `10^-21` tick later has a negative `T` lower enclosure, while
the point box at that same adjacent horizon has a positive `T` lower enclosure.  The next point
box has a negative `T` lower enclosure.  Each point uses its own independently rebuilt tube.
Only these three `T` lower enclosures are classified; all other adjacent gates and corners are
unassessed.  Thus the boundary is an interval-enclosure limitation, not a claim that the exact
diagnostic changes sign or that the endpoint is continuum-optimal.  Hostile review caught and
removed stale internal `REJECTED` names for the positive adjacent point before the final freeze.

The complete proof is
[`proofs/b76-mean-zero-multiplier-gap-window.md`](proofs/b76-mean-zero-multiplier-gap-window.md),
with transitive executable
[`tests/test_b76_mean_zero_multiplier_gap_window.py`](tests/test_b76_mean_zero_multiplier_gap_window.py).
Their frozen hashes are

```text
c5ae9717fdc0f62b6f0d72d83d91a0d9ff92025e69670dbf01225aba8f643f19  proof
23fb116ef5cf31be5df62718f994f5693752e5a17954dd0f7be5a2f40b7b9014  test
```

Two independent final-byte reviews returned GO.  The final nondeferred gate returned
`6 passed, 1 deselected in 60.50s`; its GNU `time -v` wrapper used `1:02.62`, `560,624 KiB`
maximum command RSS, and zero swaps.  The sole full transitive replay returned
`7 passed in 2893.03s (0:48:13)`, exit zero.  Its wrapper exited zero after `49:05.09`, with
`5959.77` user seconds, `188.66` system seconds, `208%` CPU, `6,513,004 KiB` maximum command RSS,
and zero swaps.  Repository Ruff, focused formatting, canonical strict mypy across 149 files,
seven-test collection, frozen hashes, and diff checks passed after the replay.

B76 is a stronger exact local theorem for the same explicitly genuinely three-dimensional fixed
datum.  It proves no crossing, recurrence, invariant neighborhood, arbitrary-data continuation,
blowup exclusion, grid or continuum optimum, global regularity theorem, or Clay Millennium
problem solution.

### Breakthrough-77 full four-covector Gram window

B77 replaces the complete degree-zero-through-three one-tail stretching bracket by one compatible
four-vector Gram norm.  With the adapted `L2` Riesz representers

```text
U(s)=u_0+s u_1+s^2 u_2+s^3 u_3,
q(s)=||U(s)||_2^2,
```

Cauchy--Schwarz gives `|sum_(j=0)^3 s^j ell_j(e)|<=sqrt(q(s))||e||_B`.  Exact reconstruction of
the ten upper-triangular Gram entries has digest
`0afec5ddea7922ba87b6e88071f296c25fa47cf07e253d00c9c032cf6271af07`; the resulting sextic
coefficient digest is `e9eec1ed2f6ecf696075c5b033cdc9af3fc31ae6ba53e42d4978c008cbbf28cc`.
All six exact quintic Bernstein coefficients for `q'` are negative on the promoted slab, so its
left endpoint is the rigorous supremum point and the exact square-root ceiling is
`7,096,044,103,136`.

Only B75's entire `g_0`-through-`g_3` linear stretching bracket is replaced.  The `Q_>3`,
center-two-tail, lattice-three-tail, generic, flux, B76 high-remainder, and local-tube terms remain
unchanged.  Rebuilding the exact 256-row tube at the right endpoint and evaluating both charts
proves all 16 ordered gate margins and all 64 B65 corners strictly positive on

```text
[12,281,092,071,034,950/10^21,
 12,281,092,071,034,951/10^21].
```

The margin and corner digests are
`4fa51192ebe9cc66dfc90ae8fdb103a4a57f2d8e7c2a434ad1f1dc81140611c4` and
`003ca434c6a2f58814a6ba76a1499ab1697b9fabd3d61e3a1b0e3676d5623872`.  The smallest of those
80 exact values is approximately `1.042174203328395e13`.  This is a directly certified one-tick
extension, not an endpoint-maximality claim.

The complete proof is
[`proofs/b77-full-gram-one-tick-window.md`](proofs/b77-full-gram-one-tick-window.md), with
fail-closed executable
[`tests/test_b77_full_gram_one_tick_window.py`](tests/test_b77_full_gram_one_tick_window.py).
Their frozen hashes are

```text
bffcef57a970752ca6826aa45f32faf4e33d7822fb73decd1e7f736ae7f07b8c  proof
0d4cf284e51aff26e3aca9b8680792d8ccceabe642f6c1975be650db94716065  test
```

Stable-byte hostile review returned GO.  The final nondeferred packet returned
`6 passed, 2 deselected in 676.28s`; GNU `time -v` recorded `11:34.71` wrapper wall,
`1,508,312 KiB` maximum command RSS, and zero swaps.  A separate 12-worker direct action replay
reproduced the expensive `G_23` entry exactly in `28:31.68`, with digest
`199002474c3e0d46ae4c753fa40508d933579f1dae24cc0278e57ad127fb49e5` and no normalization or
factor discrepancy.  The sole full transitive replay returned
`8 passed in 4851.89s (1:20:51)`; its GNU `time -v` wrapper exited zero after `1:21:47`, used
`16,516.75` user seconds, `182.46` system seconds, `340%` CPU, `7,073,404 KiB` maximum command
RSS, and zero swaps.  The RSS figure is command maximum RSS, not aggregate process-tree RSS or
PSS.

B77 remains one fixed-datum, fixed-grid local theorem.  It proves no crossing, recurrence,
invariant neighborhood, arbitrary-data continuation, blowup exclusion, grid or continuum
optimum, global regularity theorem, or Clay Millennium problem solution.

### Breakthrough-78 fixed-radius full-Gram window

B78 turns the wider B77 point scout into a gap-free interval theorem.  The exact sextic
`q(s)=||u_0+s u_1+s^2u_2+s^3u_3||_2^2` is decreasing on the containing interval
`[1/500,000,000,13/1,000,000]`: all six exact Bernstein coefficients of `q'` are negative, with
digest `9ed20507a56f1005825b84a0fd46ad828c3f9e8831ffffe4375f037211d1db59`.

One canonical 256-row B75 tube is rebuilt at

```text
H_*=12,281,092,098,032,386/10^21,
R_*=2719750994688587632043889877154947
    /5000000000000000000000000000000000000000.
```

Its radius digest is `b5a92f42fbfc86b33811fa39ad7b65a939045db348ae6aae57215e2f680bf66a`.
The same radius is used on every proposal.  Eleven initial geometric proposals and exact midpoint
refinement of three failed parent enclosures produce 14 accepted, contiguous slabs in 17
evaluations.  The accepted ledger contains 224 ordered gate margins, 896 B65 corners, 140
transfer values, and 70 B76-high values.  The margin and corner digests are
`5d5bc9c28f47c229612fbfb4b0dcff2d1cafdd0c7b77efbac74314effd96c4a1` and
`a491b4f7b875b4d2acbc8f3aec55c0324b4f7834ddce07b9c8d69acd1659ff8d`; the smallest accepted
value is approximately `3.4312097284378186e4`.

The three rejected parents stop at a strictly negative high-chart `T` lower enclosure before the
B65 vertex step.  Their `H_gamma` values and corners are unassessed.  In particular, the rejected
two-tick terminal parent splits into two passing one-tick children.  At the adjacent grid point,
an independently rebuilt tube gives two equal negative chart `T` lower enclosures, with pair
digest `7ca6b7f535a72711c76cceec2c4ddf586314b8fc2279bb62417d63dd02da7891`; all other adjacent gates
and corners are unassessed.  These are interval-enclosure facts, not point-sign, monotonicity, or
endpoint-maximality claims.

The complete proof is
[`proofs/b78-full-gram-fixed-radius-window.md`](proofs/b78-full-gram-fixed-radius-window.md), with
fail-closed executable
[`tests/test_b78_full_gram_fixed_radius_window.py`](tests/test_b78_full_gram_fixed_radius_window.py).
Their frozen hashes are

```text
d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47  proof
378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350  test
```

The frozen nondeferred replay returned `7 passed, 1 deselected in 1243.02s`; its wrapper used
`20:58.52`, `172%` CPU, `1,852,196 KiB` maximum command RSS, and zero swaps.  Stable-byte hostile
review returned GO.  Ruff, focused formatting, strict mypy across 151 Python files, eight-test
collection, schema checks, and diff checks passed.  The expensive B77 deferred chain was not
duplicated in this replay; B78 locks the exact B77 proof and executable bytes whose full transitive
replay is recorded above.

B78 remains one fixed-datum, fixed-grid local theorem.  It proves no crossing, recurrence,
invariant neighborhood, arbitrary-data continuation, blowup exclusion, grid or continuum
optimum, global regularity theorem, or Clay Millennium problem solution.

### Breakthrough-79 mode-weighted high window

B79 retains the exact B76 pointwise multiplier

```text
g(x)=1+2x+3x^2/4,  x=|p|_1/L,
```

inside the finite-center Minkowski sum instead of replacing it immediately by the uniform
mean-zero factor `kappa(1+x)^2`.  For the directly reconstructed fields it defines

```text
A_i=W_i  for i=0,1,2,3,
A_4=kappa M_4.
```

The last line is a fallback upper bound using the transitive `c_4` mean-zero lock; B79 does not
claim to have reconstructed `W_4`.  The four exact weighted moment digests are
`6c342ba4f5b504518781bcc02ba0f567735622405a09044c17a6e55cd2b8e949`,
`8f15083d9221369e73c6747ec1cbe98643ec1cbde253eea33190e4c187f86240`,
`49dc30473b994f5f2ce49b8da15a0656cb07fe3d21eb7a51790dd30f60c2ed8a`, and
`f982ac1024e080379ad5414dbed92d6aae7988b33dad48d01a2f9e7c65f64a23`.

Only the degree-five-and-higher finite-center contribution to the `T` high remainder changes.
The exact ordered cubic identity keeps all 90 records and its sole factor `1/6`:

```text
rho_T(b)=(L^6/6) sum_(i+j+k>=5) A_i M_j M_k b^(i+j+k).
```

The other four high entries, transfers, full-Gram bound, flux bound, generic bounds, and tube
recurrence are unchanged.  One canonical 256-row tube at `1/80,000` is reused on a deterministic
21-domain gap-free schedule from the B78 endpoint through

```text
12,500,000,000,000,000/10^21 = 1/80,000.
```

All 336 ordered margins and 1,344 B65 corners are strictly positive.  Their digests are
`bff700cd451c3471604dbd45fac42d3fa9fc82c88b99799c3f027d3a1b35d007` and
`67418c880b6aefbd22e12bc1b8091404dd8e26b0cf0a79af606b08fcee7b0af2`; the minimum is
approximately `6.482365735214108e16` at high-chart `-F`.  An independent tube at
`13/1,000,000` assesses only the two equal negative chart-`T` lower enclosures.  It assesses no
other gate, `H_gamma` value, or corner and proves no endpoint maximality, point monotonicity, or
absence of later reentry.

The complete proof is
[`proofs/b79-mode-weighted-high-window.md`](proofs/b79-mode-weighted-high-window.md), with
fail-closed executable
[`tests/test_b79_mode_weighted_high_window.py`](tests/test_b79_mode_weighted_high_window.py).
Their frozen hashes are

```text
f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109  proof
8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a  test
```

The frozen nondeferred replay returned `8 passed, 1 deselected in 1568.91s`; its wrapper used
`26:24.50`, `157%` CPU, `2,201,024 KiB` maximum command RSS, and zero swaps.  Stable-byte hostile
review returned GO.  Ruff, focused formatting, canonical strict mypy across 152 Python files,
nine-test collection, proof-record checks, schema checks, and diff checks passed.  The single full
transitive replay returned `9 passed in 5827.93s (1:37:07)`; its wrapper exited zero after
`1:37:59`, used `17,703.70` user seconds, `181.27` system seconds, `304%` CPU, `6,918,700 KiB`
maximum command RSS, and zero swaps.

B79 remains one fixed-datum, fixed-grid local theorem.  It proves no cyclic self-map, invariant
neighborhood, arbitrary-data continuation, blowup exclusion, endpoint optimum, global regularity
theorem, or Clay Millennium problem solution.

### Breakthrough-80 symmetric mode-weighted window

B80 uses the full symmetry of the cubic polarization without changing B79's ordered expansion.
For each of the same 90 degree-five-and-higher records it replaces the one-sided bound by

```text
min(A_i M_j M_k, A_j M_i M_k, A_k M_i M_j).
```

These are three upper bounds on the same symmetric trilinear scalar, not three new summands.
Therefore all 90 ordered records and the sole `1/6` remain unchanged; no factor `3` or `1/3` is
introduced.  Fifty-one records improve and 39 remain equal.  The ordered-record and
degree-coefficient digests are
`3d7b10544a0c35a5f7c05d3e547a36fc08f67c836d3ca54075efe6de91072eb1` and
`6a9f07a88de2b2ba64f57c4cf4b278e19506890cb88045852f72a6ca7cffe54d`.
At the B79 endpoint this reduces the stretching-high enclosure by approximately
`5.606344624234903%`; the exact recovery digest is
`d490c9fa28b869ee93cecc925331fc4337e2959edecd7c08f3b1c1f746ca0dbb`.

One independently rebuilt 256-row target tube certifies a deterministic gap-free schedule from
`1/80,000` through

```text
12,877,599,369,500,853/10^21.
```

Twenty-one initial proposals and one midpoint split for each of two rejected high-chart-`T`
parents produce 23 accepted domains in 25 evaluations.  The accepted ledger contains 368 ordered
margins and 1,472 B65 corners, all strictly positive.  Their digests are
`ef106c10887812adf306a25d78fefaa4040b1655f90e5051ceea4aa419ee479f` and
`be59b8e71335eb1462ca618eb95e71e34ecc907ae1eba0fd0466655dc0d5a31a`.

The next degenerate grid point passes, but its preceding one-tick interval fails at high-chart
`T`.  That interval stops before every later gate and B65 call.  Point and nonzero-width interval
enclosures are different objects, so this is not a contradiction and proves no maximality,
point- or enclosure-monotonicity, or absence of later reentry.

The complete proof is
[`proofs/b80-symmetric-mode-weighted-window.md`](proofs/b80-symmetric-mode-weighted-window.md),
with fail-closed executable
[`tests/test_b80_symmetric_mode_weighted_window.py`](tests/test_b80_symmetric_mode_weighted_window.py).
Their frozen hashes are

```text
20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835  proof
c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22  test
```

After correcting a strict serialized-round-trip harness defect, the nondeferred replay returned
`6 passed, 1 deselected in 2426.53s`; its wrapper used `40:43.05`, `138%` CPU, `3,459,392 KiB`
maximum command RSS, and zero swaps.  Stable-byte hostile review returned GO.  Ruff, formatting,
canonical strict mypy across 153 Python files, source locks, schema checks, and diff checks passed.
The single full transitive replay returned `7 passed in 6739.87s (1:52:19)`; its wrapper exited
zero after `1:53:08`, used `18,770.20` user seconds, `335.84` system seconds, `281%` CPU,
`8,708,124 KiB` maximum command RSS, and zero swaps.

B80 remains one fixed-datum, fixed-grid local theorem.  It proves no cyclic self-map, invariant
neighborhood, arbitrary-data continuation, blowup exclusion, endpoint optimum, global regularity
theorem, or Clay Millennium problem solution.

### B87 recentered heat-shear basin and bridge frontier

B81--B86 showed that extending the B80 scalar tube or blindly closing finite linearized blocks is
not a scalable global mechanism.  B87 therefore changes the terminal question.  Given a smooth
time `delta`, horizontally average the state and reset the center to the exact heat evolution of
that mean:

```text
h=M_xy u(delta),
S_h(tau)=exp(tau partial_zz)h,
w(0)=(I-M_xy)u(delta).
```

Incompressibility and zero spatial mean make `h` a two-component horizontal shear.  Its
self-advection vanishes.  Later Reynolds-stress corrections to the horizontal mean are not
discarded or assumed absent; they remain inside `w`.

For

```text
X=||grad w||_2^2,
D=||Delta w||_2^2,
a_h=||partial_z S_h||_infinity+(1/2)||partial_zz S_h||_infinity,
```

direct integration by parts and the published cubic enstrophy estimate give, with
`theta=2/5`,

```text
X'+(6/5)D <= 2a_h X+[3375/(256pi^4)]X^3.
```

The resulting Bernoulli comparison is a genuine global continuation basin.  The permanent proof
and exact replay are
[`proofs/b87-explicit-heat-shear-h1-basin.md`](proofs/b87-explicit-heat-shear-h1-basin.md) and
[`tests/test_b87_explicit_heat_shear_h1_basin.py`](tests/test_b87_explicit_heat_shear_h1_basin.py).
For the original four slow modes,

```text
S(t,z)=2e^(-t)cos(z)e_1+(4/9)e^(-4t)cos(2z)e_1,
```

a completely rational sufficient gate is

```text
||grad[u(delta)-S(delta)]||_2^4 < 9/1280000.
```

The focused exact replay returned `4 passed in 0.14s`.  The frozen proof and executable hashes
are

```text
d40b6f8cff6d8384224ed94a4fcd79fab81aceeabddca20c071e332ada3687ac  proof
b8fe832dfaa63b2134797cfabc7f10480fc45696158b41f1848c6f9fea7aefcc  test
```

This proves the basin, not entry of the frozen B56 datum into it.  The independent normalization
and lattice audit is
[`research/b87-duhamel-normalization-and-lattice-audit.md`](research/b87-duhamel-normalization-and-lattice-audit.md).
It records the correct side-`2pi` coefficient-space small-data gate

```text
27pi^2 ||u||_2^2 ||curl u||_2^2 < 1
```

at unit viscosity.  B57/B80's cutoff kinetic-energy row cannot be substituted for total kinetic
energy, and raw coefficient sums cannot be inserted into the volume-integrated criterion without
the torus-volume factors.  The current Phase-0 diagnostic restores those factors correctly.

The exact launch and all reconstructed coefficients through `c_4` lie in the invariant horizontal
lattice

```text
Lambda=span_Z{(-46,9),(9,46)},
|k_h|^2=2197(a^2+b^2).
```

The abstract nonzero-horizontal gap is `2197`, while the smallest occupied B80-center horizontal
shell is `186745`.  This does not make the original heat shear autonomous: exact second
differentiation produces a nonzero horizontal-mean forcing term.

The same lattice gives an exact quotient cell with periods
`(2pi/sqrt(2197),2pi/sqrt(2197),2pi)`.  A source-locked audit of the Iftimie--Raugel thin-domain
theorems found no applicable stated corollary: in either genuinely thin direction the nonmean
`H^(1/2)` norm is at least `2.4883678300e7`, while the required small constants are not explicit,
and neither mean thin-component condition vanishes.  This closes that shortcut only; it does not
exclude a new explicit anisotropic estimate.  The audit is
[`research/b87-thin-domain-applicability-audit.md`](research/b87-thin-domain-applicability-audit.md),
SHA-256 `b9f9a1f09c43b90f4ad94367aa3c044490e8af68e460f38803000c2195217562`.

Two binary64 sparse all-pairs pilots were deliberately stopped by their frozen resource gates.
Attempt 1 retained 7,212 modes against a 6,000-mode cap.  Attempt 2 required 88,774,084 coarse
pairs and 72,590,400 tight pairs, each above the 64,000,000-pair cap.  Neither branch reached its
shared first checkpoint, so there is no trajectory, refinement, or basin-entry result.  Their
permanent truth-boundary record is
[`research/b87-phase0-endpoint-and-sparse-budget-failure.md`](research/b87-phase0-endpoint-and-sparse-budget-failure.md).

The next bridge must start from the exact 44-mode launch with zero incoming numerical error and
use transformed lattice coordinates `a,b in [-754,754]`, strict one-third dealiasing, and separate
enclosures of `M_xy u(delta)` and `||(I-M_xy)u(delta)||_H1`.  A third quadratic all-pairs run is
not the selected route.

B87 is not a global theorem for the frozen datum and not a Clay result.  The missing statement is
a gap-free, outward-rounded finite-time bridge that proves the recentered terminal inequality.

### B88 transformed-lattice kernel preflight

B88 Phase 1A tested the proposed dense representation before taking a time step.  It embedded the
exact 44-mode launch on a `2304 x 2304 x 24` grid in transformed coordinates, retained the strict
mask

```text
abs(a)<768, abs(b)<768, abs(m)<8,
```

and evaluated the rotational nonlinearity exactly once with the physical wave vector
`k=a(-46,9,0)+b(9,46,0)+m(0,0,1)`.  The result was compared against an independent exact sparse
convolution on every retained mode.  The terminal outcome was `KernelPass`:

```text
launch modes                                      44
exact nonlinear modes                            622
strict-retained exact nonlinear modes            542
full retained relative L2 error   1.5469831984645824e-15
wrong-coordinate Leray forgery error     1.0459805191713887
wall / peak RSS / swaps             22.48 s / 10.608 GiB / 0
```

The negative control is essential: projecting with `(a,b,m)` instead of the physical wave vector
fails by order one.  Strict pair-sum checks found no alias into the retained mask, and the output
Hermitian, mean, and divergence residuals passed their frozen binary64 gates.

The permanent report and frozen executed script are
[`research/b88-transformed-fft-preflight-report.md`](research/b88-transformed-fft-preflight-report.md)
and
[`research/b88-transformed-fft-preflight.py.txt`](research/b88-transformed-fft-preflight.py.txt),
with hashes

```text
3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad  report
d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889  executed script
```

An independent replay from the promoted script returned exit zero with identical exact and
floating digests and identical comparison metrics; it used `22.31 s`, `11,122,396 KiB` maximum
RSS, and zero swaps.

This pass validates the retained nonlinear kernel, not a time integrator and not the full PDE.
The minimal grid omits 80 exact first-generation modes.  Their exact-support diagnostic fractions
are about `1.39e-5` in squared `L2`, `1.59e-4` in squared `H1`, and `1.67e-2` in `A1`; the smallest
omitted physical squared wave number is `1,399,774,610`.  A bridge must enlarge the representation
or rigorously charge this tail, then enclose time discretization and roundoff through the B87 gate.

Two independent analytic simplifications were also tested and rejected.  Dynamic horizontal-mean
energy plus the invariant gap `2197` loses the required absorption by factors `85.528` to
`5.866e6`; its exact useful decay inequality does not close the mean-slope bootstrap.  A scalar
Fourier--Wiener route has exact fail-safe `A^-1` lower bound `109.4684` against the classical `<1`
gate, and its heat-sensitive cross majorant is already above `20.855` where closure requires below
`1/2`.  The permanent audits are
[`research/b88a-dynamic-mean-gap-audit.md`](research/b88a-dynamic-mean-gap-audit.md) and
[`research/b88b-fourier-semigroup-majorant-audit.md`](research/b88b-fourier-semigroup-majorant-audit.md),
with hashes

```text
1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002  dynamic-gap audit
a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939  Wiener audit
```

Both audits select the same narrower route: treat the 40 planar modes as an independently global
2D3C background, treat the four shear modes by exact heat flow, and validate the genuinely 3D
cross remainder with mode-resolved vertical-block propagators.  Replacing that propagator by a
scalar absolute-value exponential is the quantified failure, not the underlying split.

### B88 Phase 1B validates the split kernels but rejects the first bridge contract

Exact sparse replay gives

```text
B(U0,U0)=B(P0,P0)+B(P0,S0)+B(S0,P0),
support P0/S0/P-P/cross = 40/4/462/160,
B(S0,S0)=0.
```

Every one of the 80 first-generation modes omitted by the Phase 1A grid belongs to the global
`k_z=0` 2D3C subsystem.  Two independent planar preflights retain and reproduce all 462 `P-P`
modes:

| grid | full relative `L2` error | wall | peak RSS | swap |
| --- | ---: | ---: | ---: | ---: |
| `3200^2` | `1.6799681064088197e-15` | `2.52 s` | `1,220,368 KiB` | 0 |
| `4096^2` | `1.8114466759551714e-15` | `3.48 s` | `1,942,100 KiB` | 0 |

The first fine-grid cross attempt failed its binary64 gate because it computed the enormous
irrelevant `P-P` background and only afterward projected to nonzero vertical grades.  The failed
packet and its missing-raw-metrics schema defect are preserved.  A new frozen packet instead
computed the cross term directly,

```text
Q(P0,S0)=P0 x curl(S0)+S0 x curl(P0),
```

on `2560^2 x 30`.  It returned `KernelPass` on all 160 exact cross modes and the complete retained
exact-zero complement:

```text
full relative L2 error        3.6522790967169153e-16
maximum per-mode relative     4.302241917517908e-15
Hermitian error               0
relative divergence           6.183131404218938e-18
wrong-projector forgery       0.6414430902829802
wall / peak RSS / swap        21.55 s / 14,326,604 KiB / 0
```

The complete permanent record is
[`research/b88-phase1b-split-route-audit.md`](research/b88-phase1b-split-route-audit.md).
The executed planar and cross scripts and reports are linked there with hashes.

This is a kernel result, not a trajectory result.  The first proposed validated bridge was
independently reviewed from mathematical and computational sides and both verdicts were
`REVISE`.  Among the blocking defects:

- B87's physical `H1` fourth power carries `(2pi)^6` relative to a coefficient-space ledger;
- the direct endpoint error in the planar solution was absent from the terminal radius;
- the actual SciPy backend is compiled DUCC, not the proposed pocketfft source audit;
- full zero-padded fine `R-R` and `P-R` products exceed the 64-GiB lifecycle;
- the changing analytic weight, planar-to-remainder transfer, infinite tails, and checkpoint
  lifetime were not executable contracts.

No time integration was accepted from that design.

### B89 selects exact residual arithmetic, not exact all-step integration

B89 tested a different arithmetic boundary.  A dyadic center can have its complex cross-curl
computed exactly by integer mixed-radix NTTs, signed CRT reconstruction, and an exact integer
Leray numerator

```text
|k|^2 c-k(k dot c).
```

This removes floating-transform uncertainty from a frozen finite center.  Independent checking
verified twelve near-31-bit primes and exact-order roots for transform orders `2304`, `4096`, and
`7680`; a separate order-`3200` family exists.  Twelve primes provide a 372-bit product, but every
stage must still prove the exact uniqueness condition

```text
product(primes used)>2*coefficient_bound.
```

The mathematical audit returned `GO` for an exact-center spatial-kernel prototype and `NO-GO` for
any trajectory claim without quantization, time-residual, set-propagation, tail, and B87 closure.
The computational audit returned `REVISE`: a local exact `4096^2` roundtrip reached about
`3.61e9` butterflies per second, but replacing every ETD2 nonlinear evaluation with twelve-prime
NTT/CRT work projects to at least `14.25` transform-only hours before CRT and tail work.

The selected B89 route is therefore hybrid:

1. use fast floating solvers only to construct candidate paths;
2. freeze a piecewise time reconstruction and dyadically quantize it with explicit error;
3. evaluate selected residual nodes by exact NTT/CRT;
4. bound the residual between nodes and propagate a rigorous solution set;
5. close the analytic infinite tail and only then test the physical B87 gate.

The permanent audits are
[`research/b89-ntt-mathematical-route-audit.md`](research/b89-ntt-mathematical-route-audit.md)
and
[`research/b89-ntt-computational-feasibility.md`](research/b89-ntt-computational-feasibility.md),
with hashes

```text
f8bdf9c0f6c4c10554f9cbffc894e5f3eb4b7ce43f0d01c5c9694ec3669ad589  mathematical audit
eb81570259071c4b11d852f5dc87e2e4b0b8ce5d90097f24211de69781ee54d8  computational audit
```

The primary verified-convolution and rigorous-integration sources are linked and line-indexed in
[`sources/README.md`](sources/README.md).  B89 is a concrete, falsifiable repair of the finite
residual arithmetic.  It is not yet a finite-time enclosure, a proof for the frozen datum, or a
solution of the general Navier--Stokes problem.

### B90 rejects coefficient pruning and isolates a sign-aware sparse experiment

B90 asked whether the heat layer makes the finite-time bridge sparse enough to validate without a
full fine-grid trajectory.  The answer is time-dependent.  Exact Taylor supports grow

```text
44 -> 658 -> 7,478 -> 58,142 -> 341,258.
```

More importantly, high frequencies can nearly cancel into a weakly damped low output.  One exact
second-order output has transformed mode `(7,8,0)` and physical horizontal square `248,261`, even
though its parent-radius ratio is only about `0.01406`.  Over the remaining `10^-6` heat layer its
heat factor is about `0.780`.  Parent frequency, coefficient size, and radial shell alone are
therefore unsound pruning criteria.

The binary64 survivor scouts quantify when useful sparsity appears.  In an analytic `A1`
first-Picard diagnostic, retaining all but `10^-9` of the mass needs 622 modes at `10^-9` but only
26 at `10^-6`.  One more instantaneous nonlinear screen needs 16,328 of 89,045 candidate output
coordinates at `10^-9`, but 79 at `10^-6`.  Only 66,916 of those candidate coordinates are
bitwise nonzero at `10^-9`; the symbolic residual support has not been certified.  These are
center-selection diagnostics, not tail certificates.

The route verdict is:

- `NO-GO` for direct coefficient-thresholded all-pairs sparsity, pure support closure, or radial
  shell pruning without sign and output geometry;
- `GO` for freezing exactly one bounded first-slab ledger, then running an experiment that
  partitions the complete pair domain, evaluates the dangerous low-output corridor explicitly,
  charges every other block through a heat-weighted Duhamel bound, and propagates the discarded
  set as a dynamical analytic tail.

The route caps wall time at 300 seconds, RSS at 16 GiB, branch nodes at two million, directed leaf
pairs at twenty million, retained outputs at 100,000, and process swap at zero.  Its analytic
weight, shell boundaries, budget allocation, deterministic branch order, interval backend, and
self-map coefficients are not frozen yet, so the present state is `SparseLedgerIncomplete`.
Only after that immutable ledger is hashed may a strict tail self-map and independent replay return
`SparseOneSlabPass`; hitting a cap or failing closure is then a recorded no-go for that frozen
configuration.

The permanent design audit is
[`research/b90-sparse-heat-weighted-route.md`](research/b90-sparse-heat-weighted-route.md), SHA-256

```text
bc5c79fc6224e009a9743d6608f7a47eeb43b2033e12a23f520d783ca9902c8c.
```

An independent hostile review corrected the sign of the displayed first-slab PDE residual.  The
original expression was its negative, the forcing in the error equation.  Absolute tail bounds
were unchanged, but the correction is necessary for a signed replay ledger.  The six executed
scout and dependency sources are archived beside the report with their original hashes.  The full
[`research/b90-hostile-review.md`](research/b90-hostile-review.md) has SHA-256
`6c03e1859fc10961e870c433fb51b2c8be0a26ec6a9ed9d0f76426c785caba45` and also records the
coordinate-count and incomplete-ledger corrections.

B90 does not validate a time slab.  It identifies the smallest falsifiable sparse experiment and
selects a hybrid architecture: structured convolution for the early planar 2D3C background,
output-driven sparse treatment for the initially zero three-dimensional remainder and late
survivors, exact residual checkpoints where useful, and analytic tail propagation everywhere.
No global theorem for the datum or arbitrary data follows.

### B91 excludes the nondecreasing scalar Wiener ladder

B91 closes the scalar fallback left open by B90.  For the unweighted absolute heat-Wiener cross
gain `J(t)`, exact rational estimates give

```text
J(t)>(4/5)sqrt(t)(A0-t A2).
```

The right side is strictly increasing across all eleven B90 horizons.  At the smallest horizon
`1/1024000000000`, it is already greater than `1/2`, so the sufficient gate `2J<1` fails before
any residual, interval, roundoff, or tail budget is chosen.  The
[`B91 proof`](proofs/b91-scalar-wiener-ladder-no-go.md) excludes only unweighted or
nondecreasing scalar absolute majorants.  It is not a lower bound on the signed linearized
propagator and does not exclude a decreasing analytic radius or a mode-resolved estimate.

### B92 spends analytic radius and certifies a full-PDE first slab

B92 takes the route B91 leaves open.  On

```text
h=1/1024000000000,
rho(t)=100000000(h-t),
```

pairing the rotational nonlinearity before estimating it places the derivative on the physical
output mode.  The decreasing radius supplies an additional factor
`exp[-100000000(t-s)|k|]`.  A continuous-frequency estimate and exact rational witnesses prove

```text
beta < 9/200000000.
```

The canonical 44-mode B56 datum is reconstructed after import and locked by digest.  Upward
rational square-root and exponential enclosures give its initial weighted Wiener norm below
`5,000,000`.  With the first-Picard center `c=H+B(H,H)`, the exact dimensionless gates are

```text
z < 9/40,
defect ratio       7209/64000,
self-map upper         189/512 < 2/5,
contraction upper      117/160 < 1.
```

Banach's theorem therefore constructs a solution of the full infinite-dimensional periodic mild
equation through `h`; this is not a Galerkin statement.  A short-subinterval Volterra argument
gives uniqueness in the complete variable-weight Wiener space.  The exact endpoint exceeds B80's
audited physical endpoint by

```text
459778714365319/1485172000000000000000000000,
```

about `3.09579438856e-13`, or a factor about `1.46415` in certified time.

The permanent theorem and fail-closed executable are
[`proofs/b92-decreasing-radius-first-slab.md`](proofs/b92-decreasing-radius-first-slab.md) and
[`tests/test_b92_decreasing_radius_first_slab.py`](tests/test_b92_decreasing_radius_first_slab.py).
Independent reconstruction caught and corrected one reporting defect before freeze: all 658
center modes are nonzero, while 654 are non-shear modes with nonzero horizontal wave number.  The
final hostile review is [`research/b92-final-certificate-review.md`](research/b92-final-certificate-review.md).

B92 is an explicit fixed-datum local theorem.  Its declared analytic radius is zero at `h`, so it
does not prove a second slab, B87 basin entry, global continuation for this datum, arbitrary-data
regularity, or the Clay Millennium problem.  B93 below replaces that exhausted-radius choice with
a strict positive terminal radius and a second theorem.

### B93 retains analytic radius and glues a generic second slab

B93 strengthens B92 without computing a trajectory endpoint.  On the first slab it changes only
the radius floor:

```text
rho1(t)=1/100000+100000000(h1-t).
```

The positive floor contributes a nonpositive triangle-defect term to the convolution weight, so
the bilinear cap remains `9/200000000`.  The larger initial weighted launch is reconstructed with
exact upward arithmetic:

```text
A1_up = 5330978.7872520545... < 5330979 < 16000000/3.
```

With `z1=6/25` and error ratio `x1=1/2`, the new exact gates are

```text
self-map upper       15207/31250,
self-map margin        209/15625,
contraction upper        522/625,
contraction margin       103/625.
```

The actual infinite-dimensional endpoint at `h1` therefore has analytic radius `1/100000` and
weighted coefficient norm below `9,280,000`.  That norm—not a fabricated finite Fourier
endpoint—is the initial condition for a generic second fixed point with

```text
h2=1/15000000000000,
alpha2=150000000,
beta2<1/40000000,
z2<29/125,
x2=1/2.
```

Its self-map and contraction margins are respectively `281569/7812500` and `3068/15625`.
Semigroup gluing gives one full mild solution through

```text
h1+h2=2003/1920000000000000
     =1.0432291666666666...e-12.
```

The [`B93 proof`](proofs/b93-positive-terminal-radius-two-slab.md),
[`fail-closed certificate`](tests/test_b93_positive_terminal_radius_two_slab.py), and
[`final hostile review`](research/b93-final-certificate-review.md) also record a shorter alternative
that ends with radius `1/200000`; it is an alternative second slab, not a third slab.

B93 is still a local theorem for one frozen datum.  It proves no third slab, optimal horizon, B87
entry, global continuation, arbitrary-data regularity, singularity exclusion, or Clay solution.
The next route must use dissipation or signed/mode-resolved geometry to prevent analytic-radius
consumption and scalar norm inflation from simply repeating.

### B94 closes the repeated scalar route; B95 proves a non-scalar global basin

The reviewed B94 recurrence now rules out the entire declared retained-radius scalar policy, not
just one frozen schedule.  Every finite or countable chain in the rational split/log plus
first-Picard contract satisfies

```text
sum_j h_j < 1/4176000000000.
```

This is more than `4,176,000` times short of `10^-6`.  It is a certificate-route no-go, not a
Navier--Stokes lifespan bound, and remains recorded in reviewed scratch artifacts pending a
separate permanent packet.

B95 changes the state variables.  In the exact rank-three lattice

```text
Gamma=span_Z{(-46,9,0),(9,46,0),(0,0,1)},
```

write `u=S+q`, where `S` is the horizontal mean shear, and define

```text
A=sum_m |S_(0,0,m)|,
D=sum_m |m| |S_(0,0,m)|,
R=sum_(k_h!=0)|q_k|.
```

The invariant horizontal gap is exactly `2197`.  Finite-cutoff upper-Dini inequalities, an
epsilon first-exit argument, and a uniform Wiener restart prove the conditional global gate

```text
A0<=3,       D0<=4,       R0<=4.
```

With `c=1/2`, the bootstrap has exact strict margin `34859/2324426`, keeps
`A<=101/23`, `D<=132`, and decays `R` at rate at least `2197/2`.  The total Wiener norm stays below
`193/23`; the common restart `h_*=1/1000` has squared margin `20503/132250`.

The permanent [`B95 proof`](proofs/b95-lattice-shear-wiener-basin.md),
[`strict certificate`](tests/test_b95_lattice_shear_wiener_basin.py), and
[`final hostile review`](research/b95-final-certificate-review.md) have hashes

```text
29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e  proof
7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04  test
014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8  review
```

Independent replay reconstructed the `44/4/40` launch split, lattice index and gap, launch shear
values `22/9` and `26/9`, every rational gate, and all seven mutation tests.  B95 is a genuine
global continuation theorem for data already inside this lattice-supported basin.  It does not
show that B56 or B93 enters the basin and is not an arbitrary-data or Clay theorem.

### B96 certifies the first-Picard entry frontier, not entry

The exact heat-plus-first-Duhamel center `c=H+D1` has no `D1` shear modes.  The permanent
executable reconstructs the 44-mode launch and all 630 nonzero first-Duhamel rate groups, then
uses directed 90-digit exponentials and rational upward square-root ceilings.  At

```text
t_*=3/10000000
```

it gives the rigorous center caps

```text
A(c(t_*))<5/2,       D(c(t_*))<3,       R(c(t_*))<12/5.
```

Consequently the full B56 solution would enter B95 if a validated bridge proved the complete
endpoint remainder bounds

```text
A(u-c)<=1/2,       D(u-c)<=1,       R(u-c)<=8/5.
```

At `T=10^-6`, the same permanent replay gives

```text
R(c(T))<8.758214e-8<10^-6.
```

The general B95 gate therefore permits the larger complete-remainder box

```text
A(u-c)<=3,       D(u-c)<=10,       R(u-c)<=3,
```

with exact strict margin
`37562558481480713/1743319500000000000`.  This later target is conditional on the displayed
remainder box; the small finite center is not the trajectory.

Two further exact facts constrain a validator.  On the complete non-horizontal lattice,

```text
R(f)<||f||_H2/63.
```

The primitive horizontal shell is absent from the formal Taylor coefficients `c0,...,c6`.
It first appears at `c7` as the nonzero Hermitian pair `(9,46,0)` and `(-9,-46,0)`.  Its isolated
formal contribution is about `0.0215286` at `3e-7` and `98.4392` at `10^-6`, but no Taylor
convergence or tail bound is known, so neither value is an actual-solution estimate.

The permanent [`B96 proof`](proofs/b96-first-picard-entry-frontier.md),
[`fail-closed executable`](tests/test_b96_first_picard_entry_frontier.py), and
[`final hostile review`](research/b96-final-certificate-review.md) have hashes

```text
c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4  proof
08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b  test
d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a  review
```

The accepted [`planar candidate audit`](research/b96-planar-candidate-timestep-failure.md) also
records why the first dense ETD2 schedule was rejected: its initial nonlinear kernel matched the
462 exact planar outputs, but the run had an integer-overflow defect and then a timestep failure;
it produced no terminal enclosure or theorem.

B96 has a strict non-entry verdict.  Second and higher Duhamel terms, the infinite Fourier tail,
and all trajectory approximation errors remain unenclosed.  B93 reaches only
`2003/1920000000000000`, earlier than `t_*` by the exact factor `576000000/2003`.  No B56
continuation, arbitrary-data regularity, blowup statement, or Clay solution follows.

### B106 certifies an intermediate conditional handoff frontier

The permanent B106 replay reconstructs two directed enclosures of the same 658-mode finite
first-Picard center `c=H+D1`:

```text
T35=7/20000000:
  A(c)<22/9,  D(c)<26/9,  R(c)<13/25

T4=1/2500000:
  A(c)<22/9,  D(c)<26/9,  R(c)<7/50.
```

The B95 bootstrap gate reduces exactly to

```text
G(c0)=c0+(A+R)/23+2D/2197+(6429/1162213)R^2/c0,
```

where `c0` is the scalar B95 bootstrap parameter, not the finite center.  The preferred
balanced complete-remainder boxes and their exact margins are

| time | required `(A(w),D(w),R(w))` | total corner `(A,D,R)` | `c0` | `1-G(c0)` |
| --- | --- | --- | --- | --- |
| `T35` | `(3,10,82/25)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T4` | `(3,10,183/50)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T35` | `(1/2,1,97/25)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |
| `T4` | `(1/2,1,213/50)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |

Two optional aggressive total targets also pass: `(49/9,116/9,39/10)` at `c0=29/100`
with margin `18798071/10111253100`, and `(53/18,35/9,9/2)` at `c0=1/3` with margin
`15829/4648852`.  Their thinner margins make them optional validator targets, not preferred
assumptions.

The permanent [proof](proofs/b106-intermediate-handoff-frontier.md),
[exact executable](tests/test_b106_intermediate_handoff_frontier.py), and
[accepted hostile review](research/b106-final-certificate-review.md) have hashes

```text
22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea  proof
994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6  test
b4b31467db9a0e913e28d8ecccac2d237fb8d9cd1db88ec2fe2004651210ae07  review
```

The focused permanent replay passed 16 tests; the locked B92/B93/B95/B96/B106 suite passed 41.
Ruff check/format and canonical mypy across 160 files passed.  The pre-promotion hostile replay
independently rejected all six targeted mutations and returned `ACCEPT` with no actionable
finding.

B106 proves the finite centers and the conditional B95 implications only.  It proves none of the
complete remainder boxes, no solution trajectory through either endpoint, no actual B95 entry,
no global continuation of B56, and no arbitrary-data or Clay statement.  The displayed formal
`c7` values remain non-trajectory diagnostics without a Taylor convergence or remainder bound.

### B107 proves exact forced projections into the B85 critical records

The permanent B107 executable splits the exact physical B56 launch as

```text
U0=P0+S0,       support(U0,P0,S0)=(44,40,4),
F=DN(P0)S0=2Q(P0,S0),
A=-Lambda+DN(U0).
```

Using the complete 44-mode operator at every step, it reconstructs

```text
support(F,AF,A^2F,A^3F)=(160,3156,35962,263050)
```

and freezes all four exact field digests.  For the four dominant basis-1 phase records reported
inside B85's 2,264-dimensional critical component, the selected coordinate is exactly zero in
`F`, `AF`, and `A^2F`, then nonzero in `A^3F`:

| mode | selected phase | depth-three sign |
| --- | --- | ---: |
| `(6841,-7022,-4)` | imaginary | positive |
| `(6841,-7022,+4)` | imaginary | negative |
| `(250,-4825,-4)` | real | negative |
| `(250,-4825,+4)` | real | positive |

The modes themselves occur at depth two only in the opposite phase, so support alone gives the
wrong minimal selected-coordinate depth.

The normalization is exact.  With `U=L v`, `s=L^2t`, and `L=4394`,

```text
A_phys=L^2 A_norm,
F_phys=L^3 F_norm,
A_phys^j F_phys=L^(2j+3) A_norm^j F_norm>0,   j=0,1,2,3.
```

Thus physical and normalized coordinates have the same zero/nonzero status.  This does not
transfer a gain estimate without transforming time and input/output norms.

The permanent [proof](proofs/b107-forced-critical-reachability.md),
[exact executable](tests/test_b107_forced_critical_reachability.py), and
[accepted hostile review](research/b107-final-certificate-review.md) have hashes

```text
dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f  proof
67b747b4f86ce40c02e5567b4525e2b88e5a754e24c5b031e828a0fde103130e  test
3526ddaebace8273796cd6dcb3bcbca6cf867f9cd55dda69e1190b7552fea0ef  review
```

The final focused replay passed 6 tests; the locked B95/B96/B106/B107 chain passed 34.  Ruff
check/format, Python compilation, and canonical mypy across 161 files passed.  The independent
hostile probe rebuilt the complete chain in a separate process, rejected all eight mutations,
and returned `ACCEPT` with no actionable finding.

“Reaches an axis” means only that its coordinate projection in `A^3F` is nonzero.  B107 does
not put any coordinate unit vector in `span{F,AF,A^2F,A^3F}`, prove overlap with B85's floating
Ritz eigenvector, bound a forced-response gain, locate full-operator spectrum, prove instability,
enclose a trajectory, establish B95 entry or continuation, or make an arbitrary-data or Clay
statement.

### B105 certifies the frozen planar strain grid and high-frequency cutoff

The permanent B105 packet reconstructs the exact 40-mode planar part of the B56 launch as 20
Hermitian pairs.  Exact Machin/arctangent and Taylor enclosures generate the primitive 4096th-root
intervals; signed-integer recurrence and coefficient arithmetic then certify all `4096^2` grid
points without an FFT or numerical eigensolver.  Directed Sylvester bounds prove

```text
max_j lambda_max(S(2 pi j/4096)) < 5897600840,
```

where `S=Sym(grad P0)`.  Exact Hessian interpolation gives

```text
sup_y lambda_max(S(y))
  < 40734836836859210822981511/6710886400000000
  = 6069963699.111224...,

77910^2+2-sup_y lambda_max(S(y))
  > 29547286401977018489/6710886400000000.
```

The same continuum cap gives a negative `K=77909` margin, so `77910` is the smallest cutoff
certified by this interpolation.  This minimality is for the frozen B105 bound, not for the PDE's
true spectrum.

The permanent [proof](proofs/b105-validated-strain-grid-lemma.md),
[C++ scanner](research/b105-validated-strain-grid.cpp),
[fail-closed executable](tests/test_b105_validated_strain_grid.py), and
[accepted hostile review](research/b105-final-certificate-review.md) have hashes

```text
1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e  proof
bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62  C++
94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d  test
4d6f6f942570740d0e6bf2a0139277e60936c58308be5d48b9abb39c49f3c206  review
```

The accepted scratch report, source, wrapper, hostile review, and hostile probe are separately
frozen at `e20fed90...`, `bf05e0ba...`, `07ec9006...`, `2c97a77a...`, and `5bda1452...`.
The permanent test does not trust scratch binaries: it compiles the permanent C++ source into a
fresh temporary directory as release and UBSan builds, runs both complete scans, and requires a
source-identical `-mlong-double-64` build to reject before scanning.  The focused replay passed 31
tests; the locked B92/B93/B95/B96/B106/B107/B105 chain passed 78.  Ruff check/format, Python
compilation, canonical mypy across 162 source files, and diff checks passed.

The floating step is conditional on the observed and runtime-gated x86-64 GNU/Linux/GCC extended
`long double` environment and the locked operation sequence; another platform must rebuild and
rerun every gate.  B105 is an isolated frozen high-horizontal-frequency coercivity lemma.  It
does not close the finite transition band or Schur coupling, validate an evolving trajectory,
prove B95 entry or continuation, establish arbitrary-data regularity, or make a Clay claim.

### B109 freezes an exact-memory route without promoting a finite compression

The independently accepted [B109 route](research/b109-reachable-memory-kernel-route.md) replaces
the invalid reading of a noninvariant Krylov compression as a closed dynamical system.  For a
fixed physical-`L2` projection `P`, `Q=I-P`, and a common-domain nonautonomous family with the
declared complement evolution and admissible return, exact elimination gives

```text
M(t,s)=P A(t)Q U_Q(t,s)Q A(s)P.
```

This makes forward leakage, complement propagation, and return separate proof obligations.  It
also corrects three scope errors before execution: the four B107 records are scalar-functional
identities on the first leakage, B102R is a planar-only implementation precedent rather than the
full-launch successor, and a horizontal cutoff must be supplemented by vertical and mean tails.

The only authorized B109 computation is a frozen autonomous K3/K4 diagnostic with fixed physical
input, residual output, times `T35,T4`, cumulative process-tree resources, atomic partitions, and
fail-closed statuses.  Even `AutonomousLedgerComplete` records data only; it cannot establish the
nonautonomous memory norm or a PDE gain.  The accepted route and hostile review hashes are

```text
41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a  route
1e8a005b724e9bd97fe292dfc527a784e54dd85859cb577d6c73c11da1ccf72b  review.
```

No B109 executable has run, no memory kernel has been bounded, and no trajectory or B95-entry
claim follows.

### B110 gives the vertical tail a finite-propagation theorem design

The [B110 vertical-grade route](research/b110-vertical-grade-lieb-robinson-route.md) uses the exact
bandwidth-two support of the B106 center.  In a genuinely bounded block system, reaching grades
outside `|m|<=M` from `|m|<=m0` requires at least

```text
N=ceil((M-m0+1)/2)
```

grade-changing interactions, so the Dyson tail begins at order `N`.  The actual B106 application
cannot use that bounded formula directly: exact B96 reconstruction gives 160 nonzero-grade `D1`
rows, and 80 have nonzero vertical velocity, producing an unbounded `|m|` derivative.  The
accepted correction uses the interaction estimate

```text
||B_r(t)V(t,s)|| <= kappa_r (t-s)^(-1/2) exp(omega(t-s)),
```

whose order-`j` tail carries `Gamma(j/2+1)` instead of `j!`.  One-sided off-diagonal weights and
the symmetric convolution algebra have distinct outward constants.  The unknown nonlinear term
`Q(w,w)` is not treated as finitely supported.

The accepted design and permanent review hashes are

```text
1de304de1ffa8bb7a1acbaa5e910ec8607c4147bc190bcf5c1b5fb024e62b080  route
9a762685705e0476a05cf344b6994c88d7129247918e251905ebd99dbd81ef0e  review.
```

B110 supplies a proof-valid analytic owner for a possible vertical tail, not its application
constants.  The horizontal closure, portals, nonautonomous gain, nonlinear radii polynomial,
complete B106 endpoint box, trajectory, B95 entry, and global question remain open.

### B111 retains transport cancellation and confines the derivative to a boundary shell

The accepted [B111 boundary-flux route](research/b111-vertical-boundary-flux-route.md) sharpens
the B110 fallback.  For a periodic divergence-free center `a`, a vertical-tail field `q` obeys

```text
Re <q,(a dot grad)q>_L2=0.
```

If `a` has vertical bandwidth `b=2`, projection above grade `M` gives the exact portal identity

```text
Q_M(a dot grad)P_M=Q_M(a dot grad)B_(M,2),
B_(M,2): M-2<|m|<=M.
```

Thus the unbounded vertical transport derivative cancels inside the full tail and acts on only
two finite boundary shells when entering from below.  After separately charging stretching,
forcing, and every high-horizontal portal, the linearized tail hierarchy is

```text
D^+e_M <= -delta_M e_M+c_M e_(M-2)+h_M+f_M,
delta_M=inf_t[(M+1)^2-s_a(t)].
```

Its finite-horizon transfer factor is
`eta_M c_M`, where `eta_M=(1-exp(-delta_M T))/delta_M`.  At fixed horizontal cutoff and uniform
center bounds, `c_M=O(M)`, `delta_M=M^2+O(M)`, and `eta_M c_M=O(1/M)`; iterating vertical shells
therefore gives factorial homogeneous decay without assigning a bounded norm to the original
`|m|` multiplier.

The accepted route and permanent review hashes are

```text
beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf  route
9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab  review.
```

The first B111 whole-slab scalar coefficient was evaluated after this design and failed: its
absolute center enclosure made `delta_100000<0`.  B113 then replaced that coarse cap by an exact
signed sector witness and proved that the obstruction is real for the unweighted tail form at
one frozen time.  No tail product, complementary portal, nonlinear shell flux, mixed radii
closure, or complete B106 endpoint trace has been proved.

### B113 certifies an exact positive vertical-tail numerical-range direction

The permanent [B113 lemma](proofs/b113-exact-tail-wavepacket-growth.md) fixes the B96 center at

```text
t*=1/168575810,
M=100000,
K_h=77910.
```

It represents an explicit real divergence-free Fourier polynomial without materializing its
`14174214` modes.  The positive cluster uses transformed horizontal indices in `[-768,768]^2`,
vertical grades `{100001,100002,100003}`, and polarization

```text
d_p=(V1,V2,-(p_h dot V)/m),
V=(58240399,664117652).
```

Hermitian reflection gives the negative cluster.  The exact support gates are

```text
min |m|=100001>100000,
max |p_h|^2=2591686656<77910^2=6069968100.
```

The finite center has vertical bandwidth two and cannot couple the two clusters.  Exact box
moments own energy, dissipation, and every retained convolution pair.  A self-contained rational
interval engine encloses all heat, Duhamel, sine, and cosine factors after the permanent
certificate verifies 15 source locks and reconstructs the 44 launch modes, 630 rate groups, and
658 center modes.  It proves the strict form inequality

```text
-||grad q||_2^2-Re<q,(q dot grad)a(t*)>
  >3000000000 ||q||_2^2.
```

The exact generator lower floor is `3629766261`; the excess over the locked three-billion gate
has floor `629766261`.  The displayed diagnostic quotient decomposition is

```text
stretching / energy  >14509530893.596037...,
dissipation / energy  =10879764632.378330...,
generator / energy    > 3629766261.217706... .
```

The exact rational comparison, not these decimals, owns the pass.  The permanent proof,
[executable certificate](tests/test_b113_exact_tail_wavepacket_growth.py), and
[independent hostile review](research/b113-final-certificate-review.md) have hashes

```text
b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde  proof
bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446  test
488cf3672335744b5cc161e7127a08d2a0fde165fd1bc201a014a901f7dad129  review.
```

The focused permanent replay passed 33 tests under a 24-GiB address-space cap and 1800-second
alarm, with about 241 MiB maximum RSS and zero swap.  Ruff, formatting, canonical strict mypy,
source-lock reconstruction, deterministic resource-excluding digests, mutation rejection, and
diff checks passed independently.

B113 proves instantaneous positive numerical range for the frozen linearization about the finite
first-Picard center.  It does not prove an eigenvalue, propagator growth on an interval,
reachability of the direction, nonlinear growth, a trajectory enclosure, B95 entry,
continuation, blowup, arbitrary-data or global regularity, or a Clay result.  Its immediate
architectural consequence is narrower: B111 cannot use uniform unweighted tail contraction at
`M=100000`; the next bridge must move the cutoff, use transient/non-normal evolution control, or
change the storage functional.

### B114 restores a small boundary coefficient by using the exact crossing support

The permanent [B114 lemma](proofs/b114-anisotropic-vertical-portal.md) takes the static-cutoff
branch forced by B113, but removes a major false loss in the original B111 portal coefficient.
Write the complete B96 center as `a=a_0+a_x`, where `a_0` has vertical grade zero.  Convolution,
differentiation, and Leray projection all preserve vertical grade for `a_0`, so it cannot carry a
field from `|m|<=M` to `|m|>M`.  Only the four nonzero center grades can cross.

The exact B96 reconstruction finds four crossing heat-shear modes and 160 crossing D1 rate rows,
40 at each of `{-2,-1,1,2}`.  Separating horizontal and vertical velocity gives the complete
whole-slab caps

```text
A_h,x  approximately 798.0212397524436,
A_3,x  approximately   0.4861329874533,
G_x    approximately 7702446.083924841.
```

For low-horizontal boundary input, discrete Young convolution and Leray contraction then give

```text
c_M=K_h A_h,x+M A_3,x+G_x,
K_h=77910.
```

The internal form still charges the complete center.  B114 independently reconstructs the coarse
negative-strain cap from B105, planar heat change, all shear rows, and all 630 D1 groups.  At the
predeclared cutoff `M=500000`, exact rational arithmetic proves

```text
signed-strain cap   approximately 200897433410.02875,
delta_M             approximately  49103566590.97126,
c_M                 approximately     70119347.36676,
delta_M-700 c_M     approximately     20023434.23619 >0,
c_M/delta_M         approximately 0.0014279888863 <1/700.
```

Thus the B111 one-shell linear transfer factor satisfies `eta_M c_M<1/700` on the whole slab.
The pass uses exact fractions; the decimals only display scale.  The proof,
[executable certificate](tests/test_b114_anisotropic_vertical_portal.py), and
[independent hostile review](research/b114-anisotropic-vertical-portal-review.md) have hashes

```text
d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf  proof
2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6  test
8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4  review.
```

The repaired permanent packet passed 12 focused tests, Ruff, formatting, Python compilation,
strict mypy over 164 source files, source/proof-lock reconstruction, one-field mutation rejection,
and diff checks.  The adjacent B95/B96/B105/B106/B107/B113/B114 replay passed 110 tests in about
three minutes with about 1.19 GiB maximum RSS and zero swap.

B114 proves one linear low-horizontal vertical-boundary coefficient.  It does not bound the input
shell, iterate the ladder, own either high-horizontal portal, bound the B109 return memory, include
the residual or nonlinear term, enclose a trajectory, close B106, enter B95, prove continuation,
or prove a Clay result.  Its main architectural advance is that the displaced band no longer pays
for the enormous grade-zero planar velocity at every vertical boundary.

### B115 certifies the complete homogeneous even-cutoff ladder

The permanent [B115 lemma](proofs/b115-homogeneous-even-cutoff-ladder.md) uses the exact B114 caps
in the homogeneous part of the B111 recursion.  With

```text
c(M)=B+A_3 M,
delta(M)=(M+1)^2-S_bar,
theta(M)=c(M)/delta(M),
```

it proves algebraically that `theta(M)` is strictly decreasing once the ladder starts.  The exact
identity is

```text
c(M)delta(M+1)-c(M+1)delta(M)
 =B(2M+3)+A_3(M^2+M-1+S_bar)>0.
```

For `M_0=448292`, the 25,854 factors at the even cutoffs `448294,...,500000`
split into five exact threshold bands:

```text
39 factors       <1,
313 factors      <1/2,
3485 factors     <1/10,
22006 factors    <1/100,
11 factors       <1/700.
```

Therefore

```text
product theta(M)<1/[2^313 7^11 10^47519]<10^-47622.
```

The last comparison is the exact integer inequality `2^313 7^11>10^103`.  An independent full
25,854-factor rational reconstruction gave the stronger audit bracket
`10^-62135<=P<10^-62134`, but the short band proof owns the promoted theorem.

The [executable certificate](tests/test_b115_homogeneous_even_cutoff_ladder.py) locks the B114 and
B111 inputs, the source and constant digests, all threshold predecessors, every band endpoint and
count, the recurrence indexing, the inhomogeneous source formula, and the truth boundary.  The
permanent artifacts have hashes

```text
c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2  proof
5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924  test
7c41b37f596ba386c7b8a2cf5b3314b68c3c35545ed52abdb6b7c8bfd4979c9f  review.
```

Independent replay passed 33 B114/B115 tests, Ruff, formatting, strict mypy over 165 files, exact
full-product reconstruction, and diff checks.  B115 certifies only the coefficient multiplying
`E_448292` in the homogeneous ladder.  It does not bound that base shell or any source inserted
along the ladder; the high-horizontal portals and return, B109 memory, residual, nonlinear term,
endpoint map, B95 entry, continuation, trajectory, and Clay problem remain open.

### B116 removes the prescribed defect from every high vertical shell

The permanent [B116 lemma](proofs/b116-first-picard-defect-support.md) reconstructs the exact
first-Picard defect

```text
g=Q(H+D1,H+D1)-Q(H,H)
 =Q(H,D1)+Q(D1,H)+Q(D1,D1)
```

in the canonical basis `t^d exp(-r t)`.  It retains all 160 resonant
`t exp(-mu t)` branches and checks the direct and expanded formulas before taking supports.  The
complete exact defect has 246,460 symbolic rows on 48,828 spatial modes, with vertical grades
only in `{-4,...,4}`.  Therefore, for B114's strict projection onto `|k_3|>M`,

```text
Q_M g(t)=0 for every integer M>=4 and every t>=0.
```

The cutoff is support-sharp: independent reconstruction found 728 spatial modes at each of
grades `-4` and `+4`, so `Q_3 g` contains 1,456 modes.  Exact aggregation also gives

```text
D1(0)=0,  g(0)=0,  a(0)=U0,  w(0)=0.
```

The defect is not wholly low-horizontal.  Its strict B114 split contains 245,652 low rows and
808 high rows; all high rows have vertical grade `+-1` or `+-2` and polynomial degree one.  This
is an exact analytic source ledger, not a pointwise lower bound.

The [executable certificate](tests/test_b116_first_picard_defect_support.py) reconstructs all eight
ledgers, Hermitian symmetry, transversality, mean zero, rate and degree partitions, the horizontal
split, initial cancellation, proof lock, frozen mathematical digest, and mutation gates.  The
permanent proof, test, and [independent hostile review](research/b116-first-picard-defect-support-review.md)
have hashes

```text
eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266  proof
983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d  test
3ccaf70887138843543685b59f3977506aa34139c59f556edb32230da5800ee4  review.
```

Independent replay passed 25 focused tests in 84.34 seconds with about 1.36 GiB maximum RSS and
zero swap.  Ruff, formatting, compilation, canonical strict mypy over 166 files, stable hashes,
source locks, mutation rejection, and diff checks passed.

B116 eliminates only the prescribed defect from the high vertical ladder.  It does not bound the
base shell, the state-dependent nonlinear term, the all-horizontal boundary graph, B109 memory,
an endpoint box, a trajectory, continuation, arbitrary-data regularity, or the Clay problem.

### B117 replaces the infinite horizontal portal by an all-horizontal relative form

The permanent [B117 lemma](proofs/b117-all-horizontal-vertical-boundary-graph.md) corrects the
representation used by the earlier split hierarchy.  Let `Q_M` project onto `|k_3|>M` over every
horizontal mode.  Grade-zero center rows preserve vertical grade, so their boundary crossing is
exactly zero, while their transport inside `Q_M` is skew.  The separately directed horizontal
`L2` maps are neither needed nor bounded: the exact launch row

```text
s=(17576,2197,0),  a_s=(0,0,700)
```

produces two-sided crossing amplitudes `700|N|` because

```text
|4s_h|^2=5019881360<77910^2<7843564625=|5s_h|^2.
```

Only the nonzero center grades cross the vertical boundary.  Exact ownership reconstructs 160 D1
rate rows and four heat-shear rows, with the D1 rows split 40 at each of `{-2,-1,1,2}`.  Replacing
component-box caps by outward Euclidean caps gives approximately

```text
A_h<631.405449413293,
A_3<0.486132987454,
G<4816168.37538235.
```

At `M=448292`, the crude component-box Schur gate fails exactly.  The corrected boundary graph
splits orthogonally into a finite low-horizontal sector and an infinite high-horizontal ray.  Exact
rational gates prove

```text
beta_L<4/5,
beta_H<1/50,
beta_L+beta_H<41/50<1.
```

Thus, for the full mode-dependent dissipative form

```text
D_S(f)=sum_k (|k_h|^2+k_3^2-S_bar)|f_k|^2,
```

the complete nonzero-grade boundary operator satisfies

```text
2|Re<q,L_(a_x)p>|<(41/50)[D_S(p)+D_S(q)].
```

The [executable certificate](tests/test_b117_all_horizontal_vertical_boundary_graph.py) locks the
proof and eight predecessor artifacts, reconstructs the support ownership, exact cap digest,
two-sided no-go witness, distinct boundary/tail diagonals, crude failure, both strict relative
gates, proof lock, mathematical digest, mutations, and nonclaims.  The proof, test, and
[independent hostile review](research/b117-all-horizontal-vertical-boundary-graph-review.md) have
hashes

```text
4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0  proof
ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560  test
2103bb31dda6e948e91558d4dca5ea93524530b81f71d69da0249013d3da3c55  review.
```

Independent adjacent replay passed 59 tests in 4.18 seconds with 109,040 KiB maximum RSS and zero
swap.  Ruff, formatting, compilation, strict mypy over 167 files, source locks, exact rational
reconstruction, mutation rejection, and diff checks passed.

B117 closes one complete linear relative-form interface.  It does not yet supply the adjacent
block-energy recurrence, a nonlinear/global graph radius, an inhomogeneous ladder, an endpoint
box, a trajectory, continuation, arbitrary-data regularity, or the Clay result.

### B118 turns the relative form into a complete adjacent-shell contraction

The permanent [B118 lemma](proofs/b118-all-horizontal-block-energy-ladder.md) propagates B117's
all-horizontal form over the actual even cutoffs

```text
M_j=448292+2j,       1<=j<=25854,       M_25854=500000.
```

It first repairs a subtle indexing issue: the first step is
`Q_448292 -> Q_448294`, so the B117 gate evaluated at `448292` cannot simply be reused without
showing both normalized gates decrease.  Exact differentiation proves

```text
H_L(M)=2A[M^4-(S_bar-1)^2]+4BM[M^2-(S_bar+1)]>0,
H_H(M)/2=(B-A)(M+1)-AC>0.
```

Thus the low and infinite high-horizontal gates remain below `4/5` and `1/50` at every one of
the 25,854 actual steps.  With

```text
X_j^2=integral D_S(Q_(M_j)w),
Y_j^2=integral D_S(B_(M_j,2)w),
```

the diagonal shell identity and one factor-of-two audit give

```text
X_(j-1)^2=X_j^2+Y_j^2,
X_j^2<=(41/59)Y_j^2,
X_j^2<=(41/100)X_(j-1)^2.
```

The human exact block `41^31<10^50` proves universal bounds

```text
X_25854^2<=10^-10008 X_0^2,
X_25854  <=10^-5004  X_0.
```

The contraction coefficients are strictly smaller than the displayed powers; the state
inequalities are strict when `X_0>0` and correctly become equality for the zero solution.

B118 also proves the sharp local dual-source recurrence

```text
X_j<=Z_j/2+sqrt[(41/100)X_(j-1)^2+Z_j^2/4]
```

and rejects charging the nested sources `Q_(M_j)f` as though they were disjoint.  Its exact
output-shell decomposition gives a conditional `J_ell` entry formula, but it does not certify
those entry gains.

The [executable certificate](tests/test_b118_all_horizontal_block_energy_ladder.py) locks the
proof and four upstream artifacts, scans all cutoffs, reconstructs every ratio and decimal
exponent, owns the zero-solution boundary, enforces unique equation labels `1,...,34`, and rejects
source and truth-boundary mutations.  The final proof, test, and
[independent hostile review](research/b118-all-horizontal-block-energy-ladder-review.md) have
hashes

```text
388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922  proof
bef4c38a5faf7765a42b322a12e266054c5ddd3d4dfc0c4c4ef02dc33a2c6503  test
94fad2a994ef83e7987e34d64a1c6a1cafd670de4406866b2a92d3572909e06b  review.
```

Hostile review found and forced repairs for a false strict `0<0` product and a duplicate equation
label before returning GO.  Final replay passed 33 focused and 92 adjacent tests, the independent
25,854-cutoff scan, Ruff, formatting, and canonical strict mypy.

B118 is a homogeneous linear ladder plus conditional source algebra.  It does not bound `X_0`,
certify any `J`-entry gain, close the nonlinear correction, fit a B106 endpoint box, enter B95,
construct a trajectory, prove continuation or global regularity, or solve the Clay problem.

### B119 isolates the nonlinear energy source and a graph-space route

The permanent [B119 Gate-A lemma](proofs/b119-nonlinear-projection-graph.md) proves that for every
real physical-`L2` orthogonal Fourier projection `R` commuting with Leray, with `q=Rw`,

```text
Re<q,P[(w dot grad)w]>
 =Re<q,P[(w dot grad)(I-R)w]>.
```

This is an energy-pairing cancellation, not equality of projected source norms.  An exact
six-mode oracle is nonvacuous for both `Q_0` and the literal staggered `R_2`: internal rows have
absolute pairing sum `16` while their signed sum is zero.

A separate exact B95-lattice family proves why no directed scalar `L2` replacement is possible.
Its output horizontal square stays `2197`, while the globally normalized real Hermitian portal
ratio is

```text
|u_n|/sqrt(2),       |u_n|^2=(4394/1099)n^2+2197,
```

and therefore diverges.

For the anisotropic graph weights

```text
Omega(k)=(1+|k_3|)^s exp(sigma|k_3|),
||v||_X^2=sum Omega(k)^2(1+|k|^2)^2|v_k|^2,
||f||_Y^2=sum Omega(k)^2(1+|k|^2)|f_k|^2,
```

max-norm shell counting gives `C_Gamma^2<53`, hence `C_Gamma<8`, and exact convolution algebra
gives

```text
||P[(v dot grad)w]||_Y<32||v||_X||w||_X.
```

For every integer cutoff `M>=2`, the projection-complement source consequently obeys

```text
||R_M P[(w dot grad)(I-R_M)w]||_2
 <32 M^-s exp[-sigma(M-1)]||w||_X^2.
```

A separately proved global `X` radius would own all three B95 Wiener correction traces.  B119
does not prove that radius.  In fact it reconstructs the exact B56 launch graph norm and proves

```text
8T||a(0)||_(X_0)>170000000,
```

so the crude unsigned heat/Neumann majorant is decisively impossible.  This rejects that proof
route, not the true signed evolution.

The [executable certificate](tests/test_b119_nonlinear_projection_graph.py) locks thirteen direct
inputs, exact Gaussian/Leray arithmetic, both Fourier oracles, the real Hermitian normalization,
the integer-cutoff domain, the graph constants, the B56 fraction, and every nonclaim.  Its first
hostile review withheld promotion because the exact helper was not source-locked and the cutoff
quantifier admitted noninteger `M`; both were repaired and mutation-owned.  The final proof, test,
and [independent hostile review](research/b119-nonlinear-projection-graph-review.md) have hashes

```text
5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81  proof
f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4  test
6927fc7ac1e42f8227853d74b1a70a0f9428d2602973343774b8bdf825ad9ca4  review.
```

Final rereview passed 33 focused and 78 adjacent tests, Ruff, formatting, compilation, strict
mypy over 169 files, exact-helper and stable-byte checks.

B119 closes the equal-weight nonlinear projection algebra and supplies a proof-valid tail-source
coefficient conditional on a graph radius.  It does not construct the signed nonautonomous
`Y -> X` gain or radius, certify the B118 entry terms, fit the endpoint, construct the B56
trajectory, prove arbitrary-data regularity, or solve the Clay problem.

### B120 certifies signed low-grade entry into the extreme vertical tail

The permanent [B120 lemma](proofs/b120-low-grade-source-entry-ladder.md) closes the base-entry
quantity left open by B118 for a zero-initial signed linear response with source supported in
`|k_3|<=4`.  It replaces B114's whole-slab strain supremum by a termwise exact time integral over
the frozen planar launch, planar heat change, four shear rows, and all 630 D1 rate groups.  Exact
rational arithmetic gives

```text
integral_0^T s(t)dt<18000,
J_0=X_0<10^9003 G,
G=sup_(0<=t<=T)||f(t)||_2.
```

The global entry uses physical-`L2` transport skewness and the signed energy inequality; it does
not use an unsigned Neumann norm of the center.  The cutoff-dependent B117 factors are then
recomputed rather than replaced by B118's uniform `41/100` bound.  Directed rational lower
brackets for both denominator square roots give the complete census

```text
r(M)<1/2     at 25854 cutoffs, first M=448294,
r(M)<1/10    at 25729 cutoffs, first M=448544,
r(M)<1/100   at 23256 cutoffs, first M=453490.
```

The disjoint partition `125+2473+23256=25854` proves the squared product

```text
product_j r(M_j)<10^-49022.
```

For `G>0`, combining the entry and ladder gives

```text
X_500000<10^-15508 G,
||Q_500000 v(T)||_2<10^-15507 G.
```

The endpoint factor two is retained explicitly.  For `G=0`, uniqueness gives the zero solution
and all universal inequalities are correctly non-strict.  Hostile review caught the original
false strict state inequalities before freeze and required this repair.

The [executable certificate](tests/test_b120_low_grade_source_entry_ladder.py) locks eleven proof
and test sources, reconstructs the integrated-strain digest, scans all 25,854 cutoffs, checks both
neighbors of every rational square-root bracket, owns the source and zero-state boundaries,
enforces unique equation labels `1,...,28`, and rejects material mutations.  The final proof,
test, and [independent hostile review](research/b120-low-grade-source-entry-ladder-review.md) have
hashes

```text
46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab  proof
06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750  test
7aeb2386e256d733e8e3420fe452af554c65848494ea02ee39b302ab1ae125ad  review.
```

The mathematical digest is
`5991e00dbe690c9d568b8202caf6eebee87306985348fe3e31d07f5c85560cb6`.
Independent adjacent replay passed 173 tests; the root focused replay passed 44 tests in 91.74
seconds with 1,425,644 KiB maximum RSS and zero swap.  Ruff, formatting, compilation, strict mypy
over 171 files, stable-byte checks, exact reconstruction, and mutation rejection passed.

B120 owns the extreme-tail response only in terms of `G`.  It does not bound the prescribed
defect's source size, control the low-vertical response, validate a state-dependent nonlinear
source, construct the B119 graph radius, fit a B106 endpoint box, enter B95, certify a trajectory
or continuation theorem, prove arbitrary-data regularity, or solve the Clay problem.

### B121 proves that the first-Picard positive scalar route cannot close

The permanent [B121 no-go theorem](proofs/b121-first-picard-positive-majorant-no-go.md) audits the
standard positive Kato/Wiener fixed point around the B96 center `a=H+D1`.  One exact heat-only
mode gives strict lower bounds

```text
L(T35)>85.018,       L(T4)>85.171,
```

while a strict positive scalar radii polynomial requires `L<1`.  The proof handles the boundary
correctly: `L>1` makes the polynomial positive for every positive radius, whereas `L=1` gives
only nonnegativity and no strict negative margin.  Hostile review found and forced that repair
before promotion.

An independent directed Duhamel reconstruction retains every signed component cancellation in
the prescribed first-Picard defect and nevertheless proves for its isolated heat response `y`

```text
R(y(T35))>15048,       R(y(T4))>12317.
```

One mode alone exceeds `1694` and `1460`, far above the corresponding B106 remainder budgets.
These are not lower bounds for the actual nonlinear remainder: the omitted signed linearized and
nonlinear terms may cancel them.

The complete 246,460-row defect also satisfies `G_coefficient<10^19` and unnormalized physical
`G<10^20`.  Conditional on every other B120 hypothesis, this would imply only the extreme-tail
bound `||Q_500000 v(T4)||_2<10^-15487`; B121 does not identify `v` with the nonlinear correction.

The [executable certificate](tests/test_b121_first_picard_positive_majorant_no_go.py) and
[independent hostile review](research/b121-first-picard-positive-majorant-no-go-review.md) have
hashes

```text
0aa2860133723ea3407dbaf60058a54c6223ddb625f0a62821d8eb9889dd4867  proof
7d3a4d44fdaefd64e4ff0f7c0bbe40ecc9067377d2e1cf31fa6ca37368cc0d6e  test
709babe4cabdcf3db4923f82f0c4ce65b64ac57fd668d23cbbf1cb0cd66d3a4a  historical review with correction banner.
```

The mathematical digest is
`e8aeef5d025a9ab98b964f8e47fcfd0c0ea4a6e47e42b86de7e6de1805797a70`.
The B145 audit found that the original magnitude replay used ambient-context
`abs(Decimal)` before 90-digit directed squaring. The corrected implementation
uses `copy_abs()`; printed endpoint digits and the digest changed, while the
no-go conclusion did not. The corrected focused suite passed 22 tests.

B121 rejects one unsigned scalar architecture, not the Navier--Stokes trajectory.  Signed
non-diagonal metrics, a 2D3C-plus-shear center, the B106 endpoint box, B95 entry, continuation,
arbitrary-data regularity, and the Clay problem remain open.

### B122 replaces the failed center by an exact triangular 2D3C/shear system

The permanent [B122 recenter theorem](proofs/b122-2d3c-linearized-shear-recenter.md) makes the
exact B56 split

```text
U0=P0+S0,       |supp U0|=44,       |supp P0|=40,       |supp S0|=4,
```

where `P0` has vertical grade zero and `S0` is the four-mode shear in grades `+-1,+-2`.  Let `p`
be the global 2D3C solution from `P0` and let `b` be the exact linearized response

```text
p_t=Delta p+Q(p,p),       b_t=Delta b+DN(p)b,
p(0)=P0,                  b(0)=S0.
```

The grade-zero base makes the linearized operator grade preserving, so `b` remains supported in
`{-2,-1,1,2}` and reality reduces storage to the positive grades.  The load-bearing convention is

```text
DN(p)b=P_L[p cross curl b+b cross curl p]
       =-P_L[(p dot grad)b+(b dot grad)p]
       =2Q(p,b).
```

For `c=p+b`, exact cancellation leaves

```text
c_t-Delta c-Q(c,c)=-Q(b,b),
w_t=Delta w+DN(c)w+Q(b,b)+Q(w,w),       w(0)=0.
```

The prescribed source is supported in vertical grades `-4,...,4` and is exactly zero at launch.
The shear's raw rotational convolution is nonzero on eight modes but purely longitudinal, so its
Leray projection—and only its Leray projection—is zero.

The [route record](research/b122-2d3c-linearized-shear-recenter-route.md),
[executable certificate](tests/test_b122_2d3c_linearized_shear_recenter.py), and
[independent hostile review](research/b122-final-certificate-review.md) have hashes

```text
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d  route
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82  proof
ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55  test
186d8b751f038cc162c39b5dce1c1274812a3f8b8cc0885a35dd21ebb592bcd2  review.
```

The mathematical digest is
`9c3c3a1c47f5930537e99b879275cfbf68e45b2ff3e79150de1ed1e1f56455ad`.
Independent review reconstructed the ordered `B` terms rather than relying on the certificate's
definition-level factor-two helper.  Focused replay passed 21 tests, adjacent replay passed 110,
and Ruff, formatting, compilation, strict mypy over 172 files, source locks, mutations, and stable
hashes passed.

B122 is an exact algebraic center, not a numerical or nonlinear bound.  The `p,b` trajectory,
size of `Q(b,b)`, signed nonautonomous correction gain, endpoint box, B95 entry, continuation,
arbitrary-data regularity, and the Clay problem remain open.

### B123 audits the published near-2D shortcuts

The permanent [B123 primary-source audit](research/b123-near-2d-theorem-applicability.md) checks
five near-two-dimensional/global-stability results against the exact B56 split.  No theorem in
that set supplies a complete direct global-strong certificate for the frozen datum.

Iftimie 1999, Theorem 2.2 is the closest structural match: it permits the exact three-component
2D base and anisotropic perturbation.  Its required gate is

```text
|S0| exp[(2 pi)^2 V0/C(delta)]<C(delta),
```

where `C(delta)` is not explicit.  The ordinary `L2(T2)` norm is unnormalized, so the
`(2 pi)^2` factor is load-bearing.  The applicability verdict is **UNDECIDABLE**, not failure.

Gallagher 1997, Theorem 2.3 can be rejected without guessing its positive displayed constant:

```text
||S0||_(H^(1/2))^2=3.049273344746169...,
sup_(C>0) C exp(-C V0)=1/(e V0)=4.8796551477679915e-13.
```

Its Theorem 2.1 is only a weak-solution stability estimate.  Ponce et al. 1994 uses the whole
space and a two-component base; Zadrzynska--Zajaczkowski 2014 likewise excludes the natural 2D3C
base; Chemin--Gallagher 2006 matches the split but leaves a nonexplicit constant and an
uncertified Besov interaction norm.

The audit and [post-repair hostile review](research/b123-near-2d-theorem-applicability-review.md)
have hashes

```text
fd0b00e9567652eea924bf79c343917ed67800926758a3af856eb90461913b34  audit
28f3f429f74064b07f571daff60be8a73f2107bf58a759f16b0e3d376e83be45  review.
```

The review replayed the exact B56 norms, primary-source locations, and byte-isolated normalization
repair before returning GO.  B123 is an applicability boundary, not a proof or disproof of the
B56 trajectory, an arbitrary-data theorem, or a Clay result.

The separate [B123-v1 triangular floating preflight](research/b123-v1-triangular-preflight-contract-retired.md)
is permanently **retired and must not be launched**.  Its required 1,621,086,750 checkpoint
coefficients need at least `48.312 GiB` in the mandated hexadecimal encoding before framing,
contradicting its `24 GiB` hard cap.  Its temporal normalization, provenance, payload grammar,
runtime environment, mixed-grade oracle, and FFT index map also remain incomplete.  More
importantly, the nonlinear `E_2` band center uses the same stored grade blocks while leaving only
grades `+-3,+-4` in its residual, so it scientifically supersedes the triangular run as the main
experiment.  The retired contract and [hostile review](research/b123-v1-triangular-preflight-contract-review.md)
have hashes

```text
99df1f275f38d6e6bcb6034d0bdd6152664342f3ab829cb1d69748fbe23d4ae7  retired contract
986307254bc6dc102fce439dcc5d8aee003006c51ebfce9053411bb07be03cb8  review.
```

### B124 rejects exact shear-coordinate conjugacy but preserves a phase preconditioner

The permanent [B124 geometry audit](research/b124-shear-geometry-route.md) tests whether the
large shear transport can be removed by the volume-preserving map

```text
Phi_t(y)=(y_1+a(t,y_3),y_2,y_3),       a_t=S,
```

together with the divergence-preserving Piola pushforward of the global 2D3C solution.  The map
does cancel the enormous `S dot grad p` phase term: for the exact B56 launch, the projected
coefficient-`L2` defect falls from about `8.856690265e9` to `1.636146083e3`, a reduction by
approximately `5.413e6`.

The same calculation proves why the transformation is not an exact Navier--Stokes conjugacy.
The mandatory Piola correction and vertical shear advection leave two copies of the same term:

```text
P_L R_geo(0)=P_L[2 p_3 S_0'(z)e_1] !=0.
```

An exact Fourier witness rules out hiding this defect in pressure.  More generally, horizontal
velocity modes force any scalar coordinate speed to equal the physical shear speed, while
disjoint passive-scalar modes then leave a nonzero residual.  No scalar periodic shear speed can
cancel both sectors for the frozen datum.  The physical-coordinate pullback also turns finite
vertical grade support into infinitely many sidebands.

The [exact diagnostic oracle](research/b124-shear-geometry-probe.py.txt) gives a 3,036-mode launch
time derivative of norm about `1.301282818e15`.  B122 instead has zero source at launch and a
360-mode first source derivative of norm about `1.321982116e14`.  The comparison is local and
does not bound either finite-time trajectory, but it rejects B124 as a replacement for B122.

The route, oracle, and [post-repair hostile review](research/b124-shear-geometry-review.md) have
hashes

```text
d8b3ccc608a70fa6c89b702bb929a1e9ed36a28535b278e371e6016404371e75  route
86bc72a9a0e3258f8f897f3dee28faa1505a1e09990ec3418923a1c532366a1e  oracle
5f35bd52c9ef8089eae00171b713e7742abd292c4968b27356f0054a11864ade  review.
```

Independent replay reproduced every exact digest and completed in 2.08 seconds with 106,032 KiB
maximum RSS and zero swap; the adjacent B122 certificate passed all 21 tests.  B124 is a
route-specific no-go and a numerical representation idea.  It proves no trajectory bound,
nonlinear radius, B106/B95 entry, continuation theorem, arbitrary-data regularity, or Clay result.

### B125 proves global smoothness of every fixed vertical-band projected center

The permanent [B125 theorem](proofs/b125-fixed-vertical-band-global-center.md) replaces the
triangular approximation by the exact output-projected equation

```text
c_t=Delta c+E_K Q(c,c),        E_Kc_0=c_0,
```

where `E_K` retains the finitely many vertical grades `|k_3|<=K` but does not truncate horizontal
Fourier support.  For every fixed integer `K>=0` and every smooth periodic divergence-free datum
in that band, this equation has a unique global smooth solution.

The mechanism is a genuinely anisotropic one.  Projection self-adjointness preserves the exact
energy identity.  A self-contained slice argument gives, with `N=2K+1` and
`C_*=7744/49`,

```text
||F||_4^4 <= C_* N ||F||_2^2(||F||_2^2+||grad_h F||_2^2),

integral_0^infinity ||c||_4^4 dt
 <= (3/4) C_* N ||c_0||_2^4.
```

Testing against `-Delta c` then closes

```text
sup_(t>=0)||grad c(t)||_2^2
 <= ||grad c_0||_2^2
    exp[(81/32)C_*^2(2K+1)^2||c_0||_2^4].
```

Horizontal Galerkin approximation, `L_infinity H1 intersect L2 H2` compactness, an explicit
difference estimate, and two-dimensional parabolic bootstrapping make this an existence proof,
not an a priori estimate that assumes the desired solution.  The constant is deliberately not
uniform in `K`: an exact Dirichlet-kernel family forces the fixed-band `L4` constant to grow at
least linearly in `2K+1`, so this unsigned proof cannot be passed to `K=infinity`.

For B56 the smallest containing band is `K=2`.  Its full-equation source is exactly

```text
g_2=(I-E_2)Q(c_2,c_2),
supp_3 g_2 subset {-4,-3,3,4},
g_2(0)=0.
```

Exact reconstruction gives 160 nonzero modes in `g_2'(0)` and
`||g_2'(0)||_2=3.115743836367038e13`.  The `K=3` source derivative has 80 modes in grades
`+-4`; for `K=4` the first source derivative is zero.  These are launch Taylor facts, not
later-time estimates.

The permanent proof, [strict executable](tests/test_b125_fixed_vertical_band_global_center.py),
and [independent hostile review](research/b125-fixed-vertical-band-global-center-review.md) have
hashes

```text
8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd  proof
b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577  test
c63962b5e28262f621845b8ac8cb15513f7025cee3b4ebd46ded6a68d04eb853  review.
```

Root replay passed 18 focused and 44 adjacent tests, Ruff, formatting, and strict mypy over 173
files.  Independent replay used 98,504 KiB maximum RSS and zero swap for the focused certificate
and returned GO after re-deriving the projection, normalized-measure constants, noncircular
construction, exact source signs and oracles, and cutoff obstruction.

B125 is a theorem for a modified, output-projected system.  It does not identify `c_2` with the
unprojected B56 solution, bound the later source, close the correction equation, produce a
cutoff-uniform strong estimate, prove arbitrary-data regularity, or solve the Clay problem.

### B126 closes the global energy-level source audit and proves where it stops

The permanent [B126 source and relative-energy audit](research/b126-fixed-band-source-relative-energy.md)
starts from the global B125 center and proves an unconditional estimate for its full-equation
source.  With `N=2K+1`, `M=||c_0||_2`, and the B125 constant `C_L`,

```text
g_K=(I-E_K)Q(c_K,c_K),

integral_0^infinity ||g_K||_(H^-1)^2 dt
 <=(3/4)C_L(2K+1)M^4.
```

For `K=2`, the right side is `(15/4)C_LM^4`.  B125's global `H1` and `L2H2`
bounds also imply `g_2 in L2_tL2_x`, although with an exponentially worse explicit constant.
The exterior grades are exactly orthogonal to the retained center, and source pairing gains

```text
|<g_K,w>|<=||g_K||_2||grad w||_2/(K+1),
```

so the exact `K=2` factor is `1/3`.

For every Leray--Hopf solution `u` of the full equation with the same datum, `w=u-c_K` satisfies
a rigorous global relative-energy inequality.  It yields finite
`L_infinity_tL2_x intersect L2_tH1_x` distance from the center, but no strong correction.  In
fact, the separate energy inequalities already give the sharper unconditional bounds

```text
ess sup ||u-c_K||_2^2<=4M^2,
integral_0^infinity ||grad(u-c_K)||_2^2dt<=2M^2.
```

The grade gap cannot be promoted to permanent damping.  One interaction with the grade-two
center permits `3+(-2)=1`, `3+(-1)=2`, and `4+(-2)=2`; opposite exterior grades can also return to
zero through `Q(w,w)`.  Independent exact rational replay confirmed this is an actual B56 launch
mechanism, not only formal grade arithmetic: one exterior direction produces retained grades
`+-1,+-2` with squared norm `170/81`.

The audit and [independent hostile review](research/b126-fixed-band-source-relative-energy-review.md)
have hashes

```text
1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31  audit
c5f126889388ac89e6e72450c616085b34d2cc2d94abc42eb89c5714fa5b8c75  review.
```

The review re-derived every contraction, constant, sign, weak relative-energy passage, and
Gronwall factor and returned GO.  B126 proves that ordinary relative energy reaches only the
already-known three-dimensional energy class.  It proves no source smallness, strong correction,
Leray uniqueness, B56 continuation, arbitrary-data theorem, or Clay result.

### B129 rules out unequal global two-weight storage and freezes a strong-metric gate

The permanent [B129 dynamic-storage route](research/b129-dynamic-storage-route.md) starts from
the B125 correction equation and keeps every metric-derivative, source, and cubic term in the
exact storage identity.  A bounded scalar integrating factor exists, but is algebraically just
B126's energy Gronwall estimate and gains no strong regularity.

An independently reconstructed Hermitian, divergence-free six-mode triad gives

```text
<E_2w,E_2Q(w,w)>=2,
<(I-E_2)w,(I-E_2)Q(w,w)>=-2.
```

Consequently the nonlinear production for `S=aE_2+b(I-E_2)` is exactly
`2(a-b)lambda^3`.  For an inequality required for every state and every real amplitude, while
all other state terms are at most quadratic and the prescribed source term is linear, this
forces `a=b`.  This is an exact no-go only for that global quadratic two-weight class; it does
not exclude a local ball, nonquadratic functional, or general Euler-invariant metric.

The Feshbach/Riccati graph algebra is also exact.  The Euclidean graph energy changes the linear
geometry but pays an explicit cubic defect; physical-energy pullback cancels the cubic term but
is physical energy again.  B129 therefore freezes a falsifiable `H1/H2` invariant-radius packet
with an explicit dissipation constant `kappa_D`, cubic bound, source-dual bound, strict radius,
and outward slab-endpoint conversion.  None of those full-space bounds is claimed to pass.

The route, [independent rereview](research/b129-dynamic-storage-route-review.md), and
[strict executable](tests/test_b129_dynamic_storage_route.py) have hashes

```text
6a347ceea7c6abf7ab06fa7daab5417ab139d544f3defa56d91c8382bae33297  route
6d0ccce16833ac4a67931905cb7c09c216879920b33f6033e766bfcc32fcc705  review
9ce2aab0765c9e2376a5fe092fb236b320307e1c9195ef0b127ab25ff532bca7  test
```

The repaired exact-byte rereview returned GO.  B129 proves a route theorem and a precise
obstruction, not the existence of a successful strong metric.  It proves no strong or unique
B125 correction, B56 continuation, Fourier-tail closure, cutoff-uniform estimate,
arbitrary-data regularity, blowup, or Clay Millennium solution.

### B128 validates an a posteriori route but not an executable certificate

The permanent [B128 a posteriori audit](research/b128-aposteriori-strong-solution-audit.md)
checks whether a finite reconstruction guided by the global B125 center can certify a full
three-dimensional strong solution without first proving equality with that center.  The
analytic answer is **GO**.  Dashti--Robinson Theorem 6.1 can use the total full-equation
residual

```text
r_v=v_t-Delta v-Q(v,v)
```

and only the directed integrals `E1=int||r_v||_H1`, `I4=int||v||_H1^4`, and
`I12=int||v||_H1||v||_H2` in its scalar gate.  The residual may simultaneously charge the
vertical projection defect, horizontal truncation, time reconstruction, and arithmetic
enclosure.  A strict pass would prove a strong solution through the chosen finite time, but its
`H1` error alone does not provide the B95 endpoint coordinates.

The audit also verifies the constant-bearing Morosi--Pizzocchero `n=3` comparison and the
homogeneous B56-lattice endpoint conversions.  An `H2` or `H3` error relative to `v_B127` must
be combined with rigorous `A,D,R` bounds for that same reconstruction and inserted directly
into the exact B95 function.  It cannot be relabelled as a B106 remainder error; the literal
B106 route additionally needs a bound on `v_B127-(H+D1)`.

The current status is **NOT EXECUTABLE**.  B127-v2 contains no exact dyadic `C1` reconstruction,
full doubled-Minkowski residual proof, outward Sobolev range integration, directed
transcendental evaluation, or validated Riccati comparison.  B128 therefore requires a new
byte-locked B127-v3/B128 validator contract and fresh capacity preflight before any run.  Whether
such a validator passes either endpoint is **UNDECIDABLE**.

Stable hashes are

```text
caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a  audit
e812d6f9823d93077a4d82da0789f2a7c4be3520f04feb358d2e209ece163f8e  review
5e8da4fafcf71c5ed9802bc07ecc029be719719416df9173e684dd0b4becb652  repair ledger (scratch only)
```

The [independent exact-byte rereview](research/b128-aposteriori-strong-solution-audit-review.md)
returned GO for the audit and design, with the classification above unchanged.  No Python
certificate was added: this is an audit-only artifact, and the outward validator it specifies
does not yet exist.  B128 proves no gate pass, B95 entry, B56 continuation, arbitrary-data
regularity, blowup, global-regularity theorem, or Clay Millennium solution.

### B131 rejects the exact first-Picard center for both audited criteria

The permanent [B131 theorem](proofs/b131-b96-direct-aposteriori-no-go.md) applies the B128
criteria directly to the exact finite B96 center `v=H+D^(1)`.  Its full-equation residual has
246,460 exact polynomial-exponential rows.  One fixed scalar channel at
`k=(-13182,4394,0)` satisfies, with exact rational constants,

```text
f(0)=0,    f'(0)=A>0,    sup_[0,T3]|f''|<=M,
delta=A/(2M)<10^-9,
int_0^T3 ||r_v||_H1 dt >=13895*A*delta^2/4>1.
```

The Dashti--Robinson threshold is below `1/50` at `T3`, `T35`, `T4`, and `T6`, so `DR1`
rigorously fails at all four endpoints.  The same channel makes the least B128-normalized
Morosi--Pizzocchero order-three equality control exceed `13895^2/2` before `10^-9`; its quadratic
comparison blows up before `4.453e-9<T3`.  Thus `MP3` also rigorously fails for this center.

Stable hashes are

```text
714faa1c0394d1d355839c61ad5c0a8323c85e1b2dc318063b1e36ddac5555d0  proof
25c64684227948b5cd851cffc9b63e89d55d91fdb9d1e8b7043f9b63be2af322  review
e3d9c39434c6d8da94bbb943e0a123201479104440b55da0d49d3c81ee358201  test
b40409f8fefdea6b09d8c1fe025c76403e10c42f6635b7086e96948ade3f70ec  mathematical digest
```

Independent hostile review returned GO.  The strict certificate reconstructs the exact fixed
channel, source and row locks, all directed comparisons, and mutation negatives.  B131 is a
no-go only for `H+D^(1)` with B128's frozen sufficient constants.  It does not classify the
distinct B125 projected center, a more accurate reconstruction, the existence or regularity of
the exact solution, B95 entry, continuation, arbitrary-data regularity, singularity, blowup, or
the Clay Millennium problem.

### B130 certifies the rigorous-integrator boundary and a matrix-free route

The permanent [B130 audit](research/b130-linearized-rigorous-integrator-audit.md) compares two
primary computer-assisted proof frameworks against the exact B56 geometry and resource envelope.
Neither published theorem applies verbatim to three-dimensional vector velocity with Hermitian
Fourier coefficients, incompressibility, Leray projection, and one output derivative. Those
finite-fiber extensions remain theorem obligations.

Two implementation branches are now rejected exactly. The 40 signed nonhorizontal launch modes
generate the primitive horizontal lattice, but every unimodular basis has launch half-width at
least 754. A fully resident dense-binary64 scalar inverse at that width requires at least
37.7266 TiB; five vertical grades require 0.9211 PiB. This is a no-go only for the declared
resident dense representation, not streamed, implicit, factorized, or hierarchical certificates.
The source-faithful narrow Cadiot--Lessard rectangle is independently rejected because its first
radius starts above `640/9` and the published scalar restart radius cannot decrease.

The Duchesne--Lessard--Takayasu small-core architecture is not resource-falsified, but its simple
one-slab absolute tail bound is larger than `10^1195` at `T35` and `10^1276` at `T4`. An adaptive
schedule retaining heat damping, all finite-tail couplings, and transient growth is still
undecided. B113 forbids replacing that work with a uniformly contractive tail at its frozen
cutoff.

B130 also proves an exact mild-error identity

```text
(I-K_c)e=g+B(e,e)
```

and a conditional matrix-free radii packet. Exact launch word sets show that primitive horizontal
axes first occur at depths eight and ten. A useful certificate must retain signed transition
delay and a core/tail evolution bound; collapsing all modes into one positive scalar norm loses
the mechanism.

Stable hashes are

```text
21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943  audit
900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c  review
7b0d44d3f9b77ea44f1177844ec2dd1fbea26f0b2db5bea63c4923f78290fff2  test
12b2e48eb252ef61cdadbc42b794911651e68f1e90717a1781388bccf5c918e2  mathematical digest
```

Independent hostile review returned GO. Root replay passed 22 focused tests in 4.47 seconds with
291,992 KiB maximum RSS and zero swap; an independent adjacent run passed 83 tests. Ruff,
formatting, strict local mypy, scanners, and diff checks were clean. B130 proves no residual
radius, trajectory, endpoint, B95 entry, B56 continuation, arbitrary-data regularity, blowup, or
Clay Millennium solution.

### B132 rejects both audited positive-norm criteria for the exact `K=2` center

The permanent [B132 theorem](proofs/b132-b125-c2-aposteriori-no-go.md) rebuilds
the B128 Dashti--Robinson and Morosi--Pizzocchero tests for the distinct global
B125 projected center `c_2`; it does not transfer B131's first-Picard result.

An exact launch calculation selects the exterior-source channel
`(6591,2197,3)`, component one real, with positive `g_2'(0)`. A rigorous local
`W_5` bootstrap controls `g_2''` on a rational interval of length about
`1.172885e-96` and gives

```text
E1(T)>1.8546022927e-176>10^-200
```

at every requested endpoint. Independently, the center coefficient
`(6591,-2197,0)`, component one real `-402051`, persists above half magnitude
through about `3.807271e-11`. Its exact lower contribution makes the DR1
exponent enormous, so the strict threshold lies below the positive source
lower bound. DR1 therefore fails at `T3`, `T35`, `T4`, and `T6`.

The same two independent channels seed and amplify the least B128-normalized
MP3 equality control. Exact scalar comparison forces its blow-up before
`3.807272e-11<T3`; MP3 therefore cannot certify any of the four endpoints.

Stable hashes are

```text
2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299  proof
e24b3bcebf3f4e6ced56ee248c7cc75fa58f21fe78e992c873b92b8a45812b8c  review
0a1eb7fb23b95e46357633f96329adbd1fcf80828245a648503778aed0fdf108  test
8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed  mathematical digest
```

Independent hostile review returned GO. Root replay passed 10 focused tests in
52.84 seconds with 279,092 KiB maximum RSS and zero swap; an independent
adjacent run passed 30 tests. Ruff, formatting, strict local mypy, scanners,
and diff checks were clean. B132 is a no-go only for these two sufficient
criteria, this center, and B128's constants. It proves no statement about the
existence, regularity, singularity, or blow-up of the full solution, no B95
entry, no arbitrary-data theorem, and no Clay Millennium solution.

### B133 certifies the graph-localization boundary without a Carleman overclaim

The permanent [B133 route](research/b133-cayley-graph-agmon-route.md) keeps the
minimal launch-word geometry that scalar positive norms discard. If `ell(a,b)`
is word length in the 40 signed nonhorizontal launch generators, the exact
primitive depths `ell(0,+-1)=8` and `ell(+-1,0)=10` imply

```text
Lambda_h(a,b)=2197(a^2+b^2)>=(2197/200)ell(a,b)^2.
```

A genuinely finite center core is therefore finite range in word/vertical
grade, while Stokes grows quadratically in word distance. B125 does not prove
that the exact `c_2(t)` has finite horizontal support, so an analytic center
tail must be proved and charged rather than silently discarded.

The graph conjugation estimate is now stated only for `theta>=0` between
declared weighted derivative-lost spaces `X_(theta,1)->X_(theta,0)`, conditional
on an explicit physical block-Schur majorant. It is not an unweighted `L2`
contractivity claim and must tolerate B113's transient-growth witness.

The original scratch's unconditional diagonal-Carleman no-go was rejected and
removed. Factorial weights follow only if one first proves the missing physical
Hermitian/Leray tensor-block lower bound `||C_n||>=cn`; algebraic multiplicity
alone is insufficient. B133 records that conditional implication and its
counterexamples, not the missing NSE lower bound.

Stable hashes are

```text
2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9  route
bc8bae407f2429873e766d612a4e6542e0942744a5342f0b22f6e2883a0e40f1  review
8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2  test
```

Fresh hostile rereview returned GO after all three overclaims were repaired.
Root replay passed 19 focused tests in 7.14 seconds with 323,200 KiB maximum RSS
and zero swap; the independent adjacent selection passed five tests. Ruff,
formatting, strict local mypy, scanners, and diff checks were clean. B133 proves
no center-tail bound, propagator estimate, nonlinear radius, B56 trajectory,
B95 entry, arbitrary-data theorem, or Clay Millennium solution.

### B134 proves exact residual squaring for continuous Newton recentering

The permanent [B134 theorem](proofs/b134-continuous-newton-recenter.md) changes
the center rather than feeding B132's large exterior source into another
positive norm. For

```text
F(v)=v_t-Delta v-Q(v,v),
DF(v_n)h_n=-F(v_n),       h_n(0)=0,       v_(n+1)=v_n+h_n,
```

exact bilinearity gives

```text
F(v_(n+1))=-Q(h_n,h_n).
```

Starting from the global B125 center, residual launch orders therefore improve
at least as `1,4,10,22,46,...`, with `q_n=3*2^n-2`. The first improvement is
exact. A self-contained Gaussian-rational reconstruction gives

```text
G_1=g_2'(0):       160 modes, grades {-4,-3,3,4},
Q(G_1,G_1):       6350 modes, grades {-8,-7,-6,-1,0,1,6,7,8},
digest:           140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68,
mean mode:        exact zero.
```

Thus the first Newton-corrected residual begins exactly at order four. Its
return to grades `-1,0,1` is retained explicitly; no exterior-gap shortcut is
claimed.

B134 also proves the correctly typed conditional convergence gate. Let `Z` be
a complete zero-trace correction space, `A=v_0+Z` the affine fixed-datum path
space, and `Y` the residual space. If the quadratic map has norm `beta`, every
`DF(v_n):Z->Y` has a right inverse bounded by `R`, and
`theta=beta R^2||F(v_0)||_Y<1`, then the residuals decay at least as
`theta^(2^n)/(beta R^2)` and the centers converge in `A` to a zero of `F`.
No such common B56 inverse bound is asserted.

Stable hashes are

```text
4907dc0c5a500ea570739644ea53999825cea5349e896a99810dd6325c1a056b  proof
06bcfcf06c5572df4596b007bccf919ba8a5b1fd5e9953e6a8144f3fc3aab1d0  review
9c6f9a6140719d2348ece40cc56d06c315a4b056b2b3b2b26409d4dadcbcd38c  test
30616b0ee5e47d58c1fd8afaa6599a464ec1db252845b16e4362c4a6160d1e0e  mathematical digest
```

Repaired hostile rereview returned GO. Root replay passed four focused tests in
2.41 seconds with 66,396 KiB maximum RSS and zero swap; independent adjacency
passed 67 tests. Ruff, formatting, strict local mypy, scanners, and diff checks
were clean. B92--B93 remain the actual certified full-PDE horizon at exactly
`2003/1920000000000000`; B134 has not extended it. It proves no correction
size, common inverse bound, Newton convergence for B56, B95 entry,
arbitrary-data theorem, or Clay Millennium solution.

### B135 freezes the smallest signed first-Newton certificate design

The permanent [B135 design](research/b135-signed-newton-core-preflight-design.md)
turns B134's missing first right inverse into a bounded three-block experiment
on the exact slab `0<=t<=10^-12`. The signed core is selected before any
response is observed: the strongest exact `G_1` channel and all one-launch-hop
ancestors give 90 signed modes, 45 Hermitian pairs, and 180 real transverse
degrees of freedom. The 9,776 finite-near modes and the analytic remote tail
remain separate owners.

The linearized equation is split into core `P`, finite-near `N`, and remote
tail `T`. Its base evolution retains the exact signed `P` propagator and heat
on `N,T`; every remaining interaction is assigned once to a complete nine-block
matrix. Directed enclosures `D,E` give `M=DE`. Strict positivity of all seven
principal minors of `I-M` yields the conservative simultaneous-time bound

```text
R0=1^T (I-M)^(-1) D 1.
```

An exact launch witness proves that the remote-to-core block is genuinely
nonzero. The tail input `(-129,73,7)` transported by the vertical center mode
`(0,0,-2)` reaches the signed-core output `(-129,73,5)` with frame coefficient
`-4394/3`. Thus no core-tail direction or diagonal residual block may be
silently omitted.

Stable hashes are

```text
cc2e47b9e87fe6764e3fb204ae813ea4c81a15e2efee665309466147886e994a  design
9b0ba1e707ce2e088f9eea84acd9adbfd837bce6e38e9214707d74cb58b1496e  review
```

Independent exact-byte rereview returned GO after six fail-closed revisions.
The design includes 29 executed-operation mutation witnesses but deliberately
contains no implementation, interval trajectory, benchmark, or scientific
pass. A new exact-byte implementation contract must freeze source, schema,
fixture, operation-manifest, runner, and watchdog bytes before allocation.
B135 proves no right-inverse bound, correction, Newton convergence, endpoint,
arbitrary-data theorem, or Clay Millennium solution.

### B136 separates executable preflight work from the missing infinite-tail theorem

The permanent [B136 boundary](research/b136-exact-byte-feasibility-and-infinite-tail-boundary.md)
audits whether implementing B135 would be sufficient to launch a meaningful
certificate. Three independent read-only passes reached two different results.

First, the finite substrate is reproducible and implementable. An independent
exact replay matched all 20 source locks, `U0/C1/G1`, all six mode-set counts
and digests, the 45 Hermitian pairs and 180 real transverse degrees of freedom,
and the exact remote-to-core frame coefficient `-4394/3`. Every mutation
M01--M29 has an independent executed-operation or strict-boundary witness that
can run before the interval solver exists.

Second, a successful finite-core run would still not certify the exact
infinite-dimensional correction. B125's exact projected center has finite
vertical grade but infinite horizontal Fourier support. B135 does not yet give
a computable outward bound for that tail, the nonautonomous nine-block portal
operators, or the high-high-to-low nonlinear return. Its finite matrices cannot
be identified with the full operator until that analytic bridge is proved.

The next proof target is therefore an explicit weighted-Wiener analytic-tail
and nonautonomous portal lemma, or an equivalent total-residual a posteriori
theorem for a finite center. The exact-byte implementation remains planned
behind that theorem boundary. B136 contains no scientific trajectory, right
inverse, Newton step, continuation result, arbitrary-data theorem, or Clay
Millennium solution.

Stable hashes are

```text
d2189cda77a8fa561d56b6a0d520ee346e7a586d504cc83097e52baa8b7e9d13  boundary
c118ce895c4af9861b314064a5eeba61be4dee8e67db452d8eb79a52b85e1cd1  review
b6d70d7f7d294227547efe8307624878aab38c653fb8901c4822ab19ba07fc43  Python findings
f2919680168db632233fad30e0f0e04cacb0af93478ae875a52e227a9010bbfd  Python design
```

### B137 proves an exact finite-ancestry analytic tail for the projected center

The permanent [B137 theorem](proofs/b137-projected-center-finite-ancestry-tail.md)
closes B136's first infinite-dimensional gap on the exact slab
`0<=t<=10^-12`. It expands the B125 projected center into homogeneous binary
trees with exactly `n` launch leaves and majorizes them in the B135 weighted
Wiener algebra by

```text
partial_t Y=D(Y^2),
Y=s Phi_t(Y),
y_n(t)=(1/n)[u^(n-1)]Phi_t(u)^n.
```

Exact rational evaluation of the first twenty coefficients and a geometric
Cayley remainder give

```text
sup_t ||c2(t)||_W < 2222670,
sup_t ||1_{ell>=3}c2(t)||_W < 4453.
```

The proof supplies the functional bridge that the arithmetic alone cannot:
submultiplicativity, the constant-one map `Q:W x W->W_-1`, finite-tree
coefficient domination, uniform convergence, absolute convergence of the
quadratic double series, termwise Duhamel integration, a positive horizontal
analytic strip, and uniqueness identification with the exact B125 solution.
Consequently the ordinary heat-Volterra perturbation by the remote center is
strictly below `0.008906`.

Three independent read-only reviews returned GO. The exact replay parsed the
frozen B134 rows without importing B137 and matched all twenty coefficients,
seven exact tail fractions, and every digest. Hostile review removed one
unreconstructed hard-coded field and repaired the zero-mode metric inequality
before sealing.

Stable hashes are

```text
f111030046c4ddb35d18198c6036a789a4600029460ec2026386db6abaffed7a  proof
8ed94e3f9fa869e31583ea92d4cb9f188688b5a06a4084a7cfad260daac38662  review
7f3c4078b09a65badacc18f89bb65ba6614bd284cb2393e42c7cb600e2340b50  implementation
8de00f370b6f8e35f5dbf6e78399e8dc0d10a38a26b8cc451f6307c9eb0d1404  test
a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c  mathematical payload
```

B137 does not yet control B135's signed propagator, all nine block gains, or
high-high-to-low return. It proves no full-equation correction, Newton radius,
endpoint extension, arbitrary-data theorem, or Clay Millennium solution.

### B138 closes a full infinite-dimensional correction radius on the short slab

The permanent [B138 theorem](proofs/b138-projected-center-correction-radius.md)
refines B137 by signed vertical grade. Exact Laurent--Lagrange coefficients,
with the complete unresolved tree remainder charged separately to every
retained grade, give

```text
C_2=C_-2 <0.737,
C_1=C_-1 <2.143,
C_0<2222664.
```

The six ordered grade pairs leaving `[-2,2]` then yield the exact projected
center source bound

```text
||(I-E2)Q(c2,c2)||_(C_tW_-1)
 <7.400204412932 <8.
```

B138 also constructs the complete causal nonautonomous mild solution operator
around exact `c2`, not a finite matrix approximation. Keeping the ordered
weakly singular Volterra convolutions gives

```text
||S||_(C_tW_-1 -> C_tW)
 <285311670611/5593532203008
 <0.051008.
```

The correction map `w=S[g2+Q(w,w)]` is a strict contraction on the radius
`2/3` ball. Adding the projected-center and correction equations therefore
constructs the full `C([0,10^-12];W)` three-dimensional Navier--Stokes mild
solution for exact B56 `U0`, with classical smoothness and an unquantified
positive continuation beyond the slab endpoint.

Three independent read-only reviews returned GO after two real repairs: an
early inverse bound divided by an upper argument in the wrong direction, and
the first linear-uniqueness sentence omitted its inhomogeneous bridge. Both are
explicitly corrected in the sealed proof.

Stable hashes are

```text
5025a351e6995636e0e5c30183e9220b5ae8dde96777be28a722d27b658ce738  proof
a9eb42804a3aeb77252ffe285b0e63e1719ae3f1ae4ce6297d849dc84d6df7d2  review
0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3  implementation
8633a14e2faeff615e9e13945b8aa7fb42524d77e07919478f532e791f67c3bf  test
e366f3cb6795f8146dbb5da7183f9f610e143d5d719a66e811dfb4e438cd2879  Python findings
f1aba20be4b99aa42b72b35ec10804345ea102ccc63ce1a200edf0c677fd9b0b  Python design
6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f  mathematical payload
```

B138 is not a new existence horizon: `10^-12` is slightly shorter than the
already certified B92--B93 time `2003/1920000000000000`. It proves no global
continuation, arbitrary-data theorem, blowup exclusion, or Clay Millennium
solution. Exact rescaling to `1.08*10^-12` is the next packet because its
preliminary outward constants still close and that endpoint would exceed B92.

### B139 gives the first certified extension beyond the B92--B93 endpoint

The permanent [B139 theorem](proofs/b139-extended-correction-horizon.md)
rebuilds the B137 positive tree and B138 correction radius at

```text
T=27/(25*10^12)=1.08*10^-12.
```

Every resolved `n`-leaf coefficient has exact time degree `n-1`, so its
positive majorant rescales by `(27/25)^(n-1)`. The unresolved tail is not
scaled as a completed remainder: it is recomputed with the new Cayley ratio
and denominator. Exact arithmetic gives

```text
q_T=22286863418517/50000000000000<1,
sup_t ||c2(t)||_W <2230000,
||(I-E2)Q(c2,c2)||_(C_tW_-1) <15/2.
```

With the enlarged center bound and endpoint, the complete ordered Volterra
series satisfies

```text
||S||
 <62677227400499224206027/514202991054653751296000
 <61/500<1/8.
```

The correction map closes on the radius `5/4` ball: the simplified self-map,
contraction, and discriminant margins are respectively `15/128`, `11/16`, and
`1/32`. Hence the exact B56 datum has a unique analytic, classically smooth
full three-dimensional mild solution through `T`.

This is the first new explicit horizon in the B125--B139 route because

```text
T-2003/1920000000000000
 =353/9600000000000000>0.
```

Three independent exact-byte reviews returned GO. One replay rebuilt all 20
ungraded and all 100 grade-resolved Laurent coefficients directly at `T`
without importing B139, reconstructed the 214,425-byte payload, and matched
every digest. The functional and hostile reviews found no theorem-level or
severity-ranked defect. The adjacent B125/B133/B134/B137/B138/B139 selection
passed 53 tests in 23.20 seconds with 364,064 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed. Both deterministic scanners
parsed 185 Python files without errors; their 415 general and 159 Pydantic
review findings are unchanged baseline categories.

Stable hashes are

```text
4970de279dbd2f9df8c4ffe16d89a9ecfff7bd13f677df1e938884e4af1f9c47  proof
de49a99f758274b3e1af5db234ea80121cd48df8c5b35967860eea755f6aaf62  review
d8dfd3705c2cbff09d8ca720d2d7c1a862508350e618655e2263ad206251112f  implementation
8139cdfb69d3bdfcfae39352b95d528afcde0218043c1108049f069f443a2571  test
33764eabfdfbbe304abcfa95ab7ea29bb916766a3cfc704b2ea911d17f7da22b  Python findings
169884c671049569ce5c851d737ea9312d27aed0a9fb2cffc496cbcbe854eb67  Python design
d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3  mathematical payload
```

B139 is a finite, datum-specific continuation certificate. It does not give a
uniform step that can be iterated indefinitely, arbitrary-data regularity,
exclusion of every finite-time singularity, or the Clay Millennium solution.
The next attempt tests a sharper rational exponential estimate at
`T=1.10*10^-12` before attacking a reusable continuation mechanism.

### B140 sharpens the direct-from-zero horizon to `1.10*10^-12`

The permanent [B140 theorem](proofs/b140-sharper-correction-horizon.md)
rebuilds the complete B137--B139 construction at

```text
T=11/(10*10^12)=1.10*10^-12.
```

The newly recomputed Cayley tail, all 120 total and grade-resolved
coefficients, and all six ordered exterior pairs give

```text
q_tree<23/50,
sup_t||c2(t)||_W<2231500,
||g2||_(C_tW_-1)<61/8<8.
```

The key improvement is to split the Volterra exponential at a fractional
power rather than round its exponent to the next integer:

```text
q_V^2<203/16=12+11/16,
exp(11/16)<2361/1184<2,
||S||<2(87/32)^12/2231500<117/800.
```

That strict inverse cap closes the full correction on the radius `3/2` ball.
The transparent self-map, contraction, and discriminant margins are
`3/3200`, `449/800`, and `6311/20000`. The resulting full solution is unique
in `C([0,T];W)`, spatially analytic, and classically smooth.

B140 extends B139 by exactly `1/50000000000000` and B92--B93 by
`109/1920000000000000`. Three independent exact-byte reviews returned GO.
The exact replay reconstructed the 312,979-byte ledger without importing B140
and matched every component digest. Hostile review rejected nine mutation
families. The adjacent B125/B133/B134/B137/B138/B139/B140 selection passed 57
tests in 28.08 seconds with 366,704 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 187 source files. Both scanners
parsed all 187 files without errors; the unchanged baseline remains 415
general and 159 Pydantic review findings.

Stable hashes are

```text
33bb3ffa7024dc3a989446c2a6a69ea8307469115dd76d49c7c341ca7a89a74d  proof
fc2c644907d79342b0cefe4438b6039dde09666e287610b1ad466da0841a5d01  review
a317e4300a892ef4ed4aef937835ce99198a277c0d1bd0a0fe1b4e8db8f9f35b  implementation
3365f4f21e982a42a3158eba508beeb47d9f54805f678909ce004c451fcf74d7  test
e650dd91f590612fa7fd20c42c2c4111e77965a97ef4d8b4857a27fc79b8daa5  Python findings
75b3a222051ea0a8a0be2941cbd05498bac417ce0d2e0f49f7b2ae6ec028cc80  Python design
f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed  mathematical payload
```

B140 remains a direct-from-zero, datum-specific slab theorem. It is not a
restart mechanism or a global theorem. B141 now replaces rescaling with a
general weighted-Wiener endpoint restart: preliminary exact analysis gives a
new step `delta=1/(16M^2)` whenever `||v||_W<M`.

### B141 proves a reusable explicit endpoint restart

The permanent [B141 theorem](proofs/b141-endpoint-restart.md) changes the
construction rather than rescaling B137 again. For any mean-zero, Hermitian,
transverse endpoint datum `v in W` with `||v||_W<M`, set

```text
delta=1/(16M^2).
```

On the `C([0,delta];W)` ball of radius `2M`, the heat-Duhamel mild map has
common nonlinear gain `L` satisfying

```text
L^2=2/e<14/19<49/64,
L<7/8.
```

It maps strictly into the smaller radius `15M/8` and contracts by less than
`7/8`. Strong heat continuity, the `W x W -> W_-1` bilinear bound, and B138's
zero-trace heat-Duhamel map make this a complete fixed-point theorem. Short
Volterra subintervals give uniqueness beyond the ball, and semigroup splitting
glues a restart to the entire earlier Duhamel history.

For B140,

```text
||u(T)||_W<2231500+3/2<2231502=:M,
delta=1/79673618816064,
T+delta
 =13850153234011/12449002940010000000000000
 =1.112551205968297...*10^-12.
```

Three independent exact-byte reviews returned GO. Exact replay reconstructed
the 12-line scalar oracle and the 314,829-byte mathematical ledger without
importing B141. Hostile review found no severity-ranked issue and rejected the
duration, `4M`, smoothing, ball, join, and nested-payload mutations. The
adjacent B125--B141 selection passed 61 tests in 32.82 seconds with 368,204 KiB
maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 189 source files. Both scanners
parsed all 189 files without errors and retained the unchanged 415 general and
159 Pydantic baseline review findings.

Stable hashes are

```text
937c46d1e142e40dff37fe42ee61ea86e6f72c9b2fb088335aa9a6a75a216f46  proof
05c94f03690a2df5814b2c51d32f324e49c4d22c4369cd11cb87527fb92f04d2  review
10d2c52e3276713f30daceed0848bf38cb66f56c24758b6e5c6fe47dedd8cd13  implementation
9c0c111781915aa5929641b5aa21217a306af922923cce9bace717ad9f807420  test
bf0467f17bb3f8a465a620ee0202ed74ee2d8aead41499d3ee066004ec7fa665  Python findings
75b44de112668208b7a9570f90e76f3af278567bf5dec3dabb8373a313648d53  Python design
39cc8fd8eccde9109d2f455e7ff0e2f127a465ea078b91e1400cefcfcb532c24  restart oracle
d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0  mathematical payload
```

B141 is reusable but not global. The safe update `M_(n+1)=2M_n` produces
steps `delta_n=delta_0/4^n`, whose guaranteed sum is finite. Even the sharper
`15M/8` update stays geometric. The next problem is therefore precise:
control endpoint norm growth strongly enough that `sum_n 1/M_n^2` diverges,
or bridge the B56 trajectory into the already proved B95 global lattice basin.

### B142 closes every scalar self-map restart and excludes current B95 entry

The permanent [B142 theorem](proofs/b142-restart-basin-boundary.md) proves a
universal obstruction for the current weighted-Wiener scalar restart
architecture. On an arbitrary fixed-point ball of radius `a_n M_n`, put

```text
A_n=sqrt(2delta_n/e),
s_n=A_n a_n^2 M_n.
```

Self-mapping and contraction require `a_n>=1+s_n` and `a_n>2s_n`. If the
next cap uses only the scalar conclusion `M_(n+1)>=(1+s_n)M_n`, exact
two-regime algebra gives

```text
sum_n delta_n<e/(16M_0^2)<87/(512M_0^2).
```

This covers adaptive ball radii, gains, steps, and larger propagated caps.
For the B140 cap `M_0=2231502`, the total additional guaranteed time is less
than `29/849851934038016`, so this entire architecture remains below

```text
4706235973837/4149667646670000000000000
 =1.134123591226307...*10^-12.
```

B142 also proves that neither current endpoint is in B95's global lattice
basin. The occupied nonhorizontal mode `k=(6591,2197,0)` obeys the exact
outward bounds

```text
|u_k(T_B140)|
 >55739687232997627/165000000000
 >337000,

|u_k(T_B141)|
 >13081415315929362377020803721
  /38893926345120000000000
 >335000.
```

Every B95 gate necessarily has total nonhorizontal Wiener mass `R<23`.
Because the selected coefficient is part of `R`, both endpoints are excluded.

Three exact-byte reviewers returned GO after producing two real proof
repairs: arbitrary scalar ball radii had to be included, and the strict datum
cap permits the boundary choice `a=1+s`. Exact replay reconstructed the
668-byte selected-mode oracle and 316,636-byte nested mathematical ledger
without importing B142. The B125--B142 adjacent selection passed 66 tests in
41.59 seconds with 370,012 KiB maximum RSS and zero swap. Repository-wide
Ruff and strict mypy passed on 191 source files. Both scanners parsed all 191
files without errors and retained the unchanged 415 general and 159 Pydantic
baseline review findings; the owned B142 paths produced none.

Stable hashes are

```text
66e227854ec9f1e68e723b7863c347f8863bd0cdcc327977a7bd46a4bc50726a  proof
e7051b62d440b4e057a40c950628d9e33306ad74e348a46e5251dd014bd7590c  review
9da5565075440bdffad6adea8b9a717d6889ee6a4a6bc9589b8509b480f62807  implementation
08e21f259ba6ae16e60f6006f8e3d325a2fa569672017cfa126e7fd2f9bb0aba  test
aeaa640df53d3d18c3235dc5565e339d1d725e3d77036d06863496594937450c  Python findings
cb3f822604cdfa4a5b9b90c6b4da0618c25bdef82ae4984036b3722151b68fd1  Python design
eff6027e158a0b72dcab71a611c6ed43e4db8515dcd04552c4afef0b039f4b3f  selected-mode oracle
4866daf664d79976132b3fa0faae0318fab836711a5ed9cdfdd26d295ad90a01  mathematical payload
```

B142 is a proof-architecture no-go, not a PDE no-go or a global theorem. A
successful next step must use sharper endpoint information from dissipation,
cancellation, signed mode dynamics, or a stronger function space. The next
active target is an existence-and-remainder bridge to the B106 time
`T_4=1/2500000`, where a sufficiently small horizontally resolved remainder
would enter B95.

### B143 isolates the exact resonance boundary and the surviving heat gain

The permanent [B143 theorem](proofs/b143-resonance-boundary.md) reconstructs
every nonzero unordered quadratic launch row. The 40-mode planar field has 480
nonresonant rows, with

```text
min |delta|=48268090.
```

The full 44-mode datum has 640 rows. Exactly 160 are resonant; every one is a
planar-shear interaction, their outputs are unique, and their aggregate is
exactly `DN(P0)S0`. The other 480 rows are byte-for-byte the planar payload.
Thus the B122 linearized shear evolution absorbs every launch resonance.

That large phase gap does not propagate. On the invariant Gamma lattice,

```text
delta=2[2197(ac+bd)+mn].
```

Pairs with B122 grades `m,n in {-2,-1,1,2}` can never be exactly resonant,
but their sharp mismatch floor is only two. The actual first B122 source jet

```text
d/dt Q(b,b)(0)=DN(S0)DN(P0)S0
```

contains 640 nonzero typed rows with exact absolute mismatch census

```text
|delta|=2:160,       |delta|=4:320,       |delta|=8:160.
```

They aggregate to the sealed 360-mode B125 source derivative. This rules out
any proof that propagates the launch-only `48268090` or `2197` divisor through
the generated tree.

The surviving mechanism is the complete heat divided difference

```text
J_t(mu,r)=integral_0^t exp[-mu(t-s)]exp[-rs] ds,
J_t(mu,r)<=min(1/max(mu,r),1/[e min(mu,r)]),
```

which remains regular at `mu=r`. For an actual mismatch-two source row, exact
rational arithmetic gives

```text
|k| sup_t J_t(mu,r)
 <1930/36201069
 <1333/25000000.
```

B143 also proves the exact B122 normal-form identity. It moves `Q(b,b)` into
a free-heat boundary term but necessarily leaves both cubic terms. A separate
conditional theorem now states the complete arbitrary-center obligation:
bounded causal signed core, analytic tail, every portal, vector radii
contraction, and signed endpoint evaluation of
`v(T4)-a_B106(T4)+h(T4)` before applying the B106 `A/D/R` box.

Three final exact-byte reviewers returned GO after catching substantive
repairs: the arbitrary-center affine endpoint was initially omitted, the
causal mild-space hypotheses were incomplete, a witness-only kernel bound was
worded too broadly, and the source-row serialization convention needed to be
separated from the unordered launch convention. Independent replay reproduced
the 112,768-byte source-jet payload and the 3,915-byte mathematical certificate.

The focused suite passed six tests. The B95/B106/B116/B121/B122/B125/B143
adjacency suite passed 114 tests in 192.77 seconds with 1,431,504 KiB maximum
RSS and zero swap. Repository-wide Ruff and strict mypy passed on 193 Python
files. Both deterministic scanners parsed all 193 files without errors; the
unchanged baseline remains 415 general and 159 Pydantic review findings, with
zero findings on the owned B143 paths.

Stable hashes are

```text
c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4  proof
ccdaa4b880263dc4ae73e84bb40490212ee959be7055eb8c75b680cf453f7e02  review
2697fd057914b55183e697f44ee3ca1b0dd9c6035e0f4ec3f97129f847bb58a2  implementation
2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3  test
681784a75aaae50c9923dcf6d87d8fb6dabd67957fc5d23b6d6150ff9d327b7d  Python findings
685ee54e1c05a2edbedb72b32a653abf6311923e87899dd51f840d525c256ff4  Python design
23e32c05cbffaa3eac41cc4659a8a66e4b7c40e2305e4e6dd9bb194097180d86  mathematical payload
```

B143 is not existence through `T4`, B95 entry, global continuation, or a
solution of the three-dimensional Navier--Stokes regularity problem. B144 now
owns the first quantitative signed-core preflight: it must use full parabolic
divided differences, keep mismatch-two/four/eight rows signed, and reject the
architecture early unless the B121 witness can fit inside the total endpoint
budget after a rigorous omitted-tail allowance.

### B144 proves the first signed feedback enlarges the critical prefix

The permanent [B144 theorem](proofs/b144-first-feedback.md) reconstructs the
first two terms of the exact nonautonomous Volterra series around the B96
center `a=H+D1`:

```text
y0=K g,
y1=K[Q(a,y0)+Q(y0,a)].
```

At the B121 critical mode `k0=(-338,1690,0)` and `T4=1/2500000`, complete
target-derived ancestry, exact Gaussian-rational aggregation, and 90-digit
directed endpoint arithmetic prove

```text
|y0_k0(T4)|       in [1460.51424901047936348646...059,
                      1460.51424901047936348646...081],

|y1_k0(T4)|       in [2765.11606896399867277583...353,
                      2765.11606896399867277583...465],

|(y0+y1)_k0(T4)|  in [2841.75810647345933572239...710,
                      2841.75810647345933572239...994].
```

The first signed feedback rotates the complex transverse coefficient and
strictly increases its magnitude. It does not produce the cancellation hoped
for after B121. The complete one-step reverse reach has 491 source modes,
4,788 source rows, 21,484 nonzero ordered interactions, 369 aggregated target
forcing rows, and 487 exact feedback-response rows. The source realizes the
B143 mismatch-two boundary at forcing rate `2970346` versus output rate
`2970344`.

Hermitian symmetry gives a rigorous necessary condition. If the actual B106
endpoint gate `R(w(T4))<213/50` holds, then each coefficient in the `+/-k0`
pair must have magnitude below `213/100`. Hence the still-omitted quantity

```text
h1=w-y0-y1
```

would have to satisfy

```text
|h1_k0(T4)|>2839.62810647345933572239....
```

This is a necessary cancellation amount conditional on B106 entry, not a
lower bound on the actual omitted response.

B144 also proves the causal theorem needed to make a finite signed prefix
rigorous. After diagonal block inversion, the core obeys `x_C=d+Mx_C`. If
the two cross propagators have half-order heat kernels with constants `a,b`,
then time ordering gives

```text
||M^n d||<=D (abT)^n/n!,
```

and the omitted chain is bounded by the corresponding exponential tail,
without requiring `abT<1`. No finite portal constants or nonlinear radius are
yet certified for the current trajectory.

B144 therefore falsifies only early cancellation at the first linear layer.
Higher signed linear layers and `Q(w,w)` can still cancel the prefix. It is
not a full linear inverse, nonlinear endpoint enclosure, `T4` trajectory,
B95 entry, global theorem, or solution of the Navier--Stokes regularity
problem. The next packet evaluates the already computed second signed layer
and couples finite prefixes to explicit analytic-tail and nonlinear
allowances.

The B145 audit later found that B144 inherited the same ambient-context
`abs(Decimal)` defect as B121. The corrected implementation uses
`copy_abs()` and an explicit context for the exponential argument. Exact
symbolic fields and component-interval digests are unchanged; corrected
magnitudes still prove first-layer growth. The focused suite now passes five
tests. The corrected adjacent chain through B144 passes 120 tests in 236.46
seconds. Repository-wide Ruff lint and strict mypy pass; a repository-wide
format check retains an unrelated 40-file baseline. Stable corrected hashes
are

```text
bf4df71398357ab92074e991ee216ff9b6f459665f92d2786c3bc85e1e9e4fc6  proof
67bfc01560842983f23500fd5d4f43683f26c9c49002124361075eaac0df9c08  historical review with correction banner
01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9  implementation
47e594551ca015b3b615a258accbf6cd9033f989f9dec26401015c74896e58c0  test
cb5c1d9ff8a8fdb91b05de9b6be3a89a53a09cfd9fb8630bd09acdbb9b006a85  Python findings
4865030a0c68af1b900898a5f08600ee2195f3f34449a123bf862efb3c18e995  Python design
6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416  shared types
51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8  mathematical payload
```

### B145 proves the second signed feedback also enlarges the critical prefix

The permanent [B145 theorem](proofs/b145-second-feedback.md) applies one more
complete nonautonomous Volterra layer,

```text
y2=K[Q(a,y1)+Q(y1,a)].
```

It derives separate reverse ancestry for both target signs, retains all 1,316
intermediate work ledgers, and requires exact normalized Hermitian equality,
transversality, signed component overlap, magnitude overlap, exact
combined-forcing equality, and separate 150-digit direct-kernel checks. At the
same critical mode and time it proves

```text
|y2_k0(T4)|
 in [1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827349424,
     1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827382084],

|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
```

Finite substitution gives the exact identity

```text
h2=w-y0-y1-y2=L^3w+(I+L+L^2)N(w)
```

without assuming convergence of the linear series. Conditional B106 entry
would require `h2` to cancel more than `1145512.189710405243...` at this one
coefficient. B145 does not bound either term on the right, so this is not a
contradiction and does not classify the actual trajectory.

The first apparent B145 seal was withdrawn after independent signed intervals
failed to overlap. The audit traced this to ambient-context unary negation and
the inherited B121/B144 absolute-value defect. The corrected path uses
`copy_negate()` and `copy_abs()`; independently computed positive and
normalized-negative magnitude intervals are now exactly equal. The immutable
focused replay passed all seven tests in 381.42 seconds with 1,618,136 KiB
maximum RSS and zero swap. Independent hostile review returned GO for the
finite theorem and NO-GO for any full-response or regularity promotion. Both
deterministic scanners parsed all 197 Python files without error and retained
the existing 415 general and 159 Pydantic review sites.

Stable hashes are

```text
b1afbc073e8fe18189598fc83cd158ad089dde7d6a594852a6dcfea49b70b3ff  proof
ac0724c0bbda35170960d5b86e6b9e37cceaa69f46e5c6ca554151cdf4c6bcf2  review
ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3  implementation
2cbb84b9df47a28384ea460ee64bd91075988b56ce2f34722e23af9ea13707f5  test
53b38890ae24f75998a8a52077bb320c6e0b35b50387aabff68ee59f9ff39087  Python findings
f56386a84afbb6fd810eabfb3633593992c786ced3bdafb6787b3cd603f69ad3  Python design
00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1  mathematical payload
```

B145 is an exact finite-prefix theorem for one frozen datum. It proves no
omitted linear allowance, nonlinear radius, B106 endpoint box, existence
through `T4`, B95 entry, continuation, global regularity, or Clay solution.
The next packet must bound every term in
`L^3w+(I+L+L^2)N(w)` or rigorously identify the first inequality that cannot
fit the million-scale cancellation obligation.

### B146 proves a universal projected portal for the frozen datum

The permanent [B146 theorem](proofs/b146-tail-allowance.md) first closes a
basic analytic gap: the complete linear Volterra series around the B96 center
converges in coefficient Wiener norm, and the omitted tail after B145 is
finite. Its global positive majorant is astronomically too large to classify
the endpoint, so finiteness alone is not the breakthrough.

The stronger result uses the fixed Fourier coefficient and the Leray energy
inequality. For every real mean-zero periodic Leray--Hopf solution with the
frozen B56 datum, at `k0=(-338,1690,0)` and `T4=1/2500000`, exact arithmetic
proves

```text
|u_k0(T4)|<76692557/125=613540.456.
```

The proof removes the two zero convolution indices and obtains

```text
|Q(u,u)_k0|<=sqrt(|k0|^2)(E-|u_k0|^2).
```

Combining its backward logistic history with the weighted energy inequality
gives a strictly increasing twenty-term rational obstruction. The exact sign
at `76692557/125` is positive. The comparison window is justified by the
earlier static Hermitian cap, not by the dynamic cap being proved.

The exact B145 center vanishes at both target signs, so `w_k0=u_k0`. Finite
coefficientwise substitution then identifies the actual omitted response

```text
h2=w-y0-y1-y2=L^3w+(I+L+L^2)N(w)
```

for every such energy solution and proves the strict annulus

```text
531973.863710405243950686846825286317...<|h2_k0(T4)|
<1759054.775710405243950686846825286317....
```

Transversality provides genuine signed information:

```text
Im h2_x(T4)>519767.385291931040653096966348126558...,
Im h2_y(T4)>103953.477058386208130619393269625311....
```

Thus every Leray--Hopf solution must generate a large later response pointing
into a specific halfspace. This does not separate the later linear and
nonlinear pieces or prove the B106 box.

Hostile review found and repaired three material certificate defects: a
circular ramp-window gate, copied rather than attached B145 prefix evidence,
and an unexecuted word-two witness. The final builder strictly revalidates a
full B145 certificate and reconstructs mean zero, Hermitian symmetry, both
absent target signs, target Gamma coordinate `(14,34)`, shortest word radius
two, both ordered witnesses, the unique unordered physical pair, and digest
`c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51`.

The final focused replay passed 11 tests in 436.43 seconds; timed wall was
7:20.89 with 1,894,132 KiB peak RSS. The 28-file source-lock gate, repository
Ruff, strict mypy, both deterministic scanners, and diff checks passed. An
optional full repository test run reached 45% without failure but was stopped
after an unusually long silent historical test; it is not reported as a full
suite pass. The mathematical payload is

```text
31a928d3d6efb0b06c40fa5feffd98d513833f90012336261e753dc0d6372476.
```

B146 is not a strong-solution or uniqueness theorem, B106 entry, B95 entry,
continuation, global regularity, arbitrary-data regularity, or a solution of
the Clay problem.

### B147 rejects the scalar energy-adjoint dual

B146's strict target-coefficient disk is support-optimal after imposing
transversality: adverse transverse coefficients approach the exact support
value only about `7.302e-10` below the rational cap. Another projection of
that same disk cannot materially improve it.

The [B147 theorem](proofs/b147-signed-energy-adjoint-obstruction.md) changes
lenses. A backward heat covector representing
`-Im u_k0,x`, combined with a nonnegative energy multiplier, converts the
weak equation and Leray energy inequality into a time-dependent quadratic
Rayleigh envelope. An exact envelope `beta` would prove

```text
-Im u_k0,x(T4)<=beta(T4)||U0||_2^2.
```

The gate fires on one genuine Hermitian quartet. Exact B144 bilinear replay at

```text
p=(0,0,1),
k0-p=(-338,1690,-1)
```

gives

```text
Lambda_*(q,beta)>=(845/2)q-2970346 beta.
```

A separate unit-mode field gives `Lambda_*>=-2 beta`. Exact comparison and
the attached B146 launch-energy bracket prove

```text
beta(T4)||U0||_2^2>17872450.66338059...,
```

while improvement requires less than
`150406478727049/250000000=601625.914908196`. Thus every certificate enforcing
the fixed backward-heat target covector plus scalar total-energy universal
full-state Rayleigh comparison is rigorously rejected.

The physical Hermitian normalization matters: independent complex pair
variables are outward for an upper envelope but cannot be used as a lower
witness. B147 does not reject reachable-set estimates for the frozen datum,
time-dependent multimode covectors, matrix- or mode-weighted energies, extra
moments, or trajectory-local phase control. It proves no stronger signed
endpoint statement and no regularity result.

The final predecessor-backed mathematical and mutation gate passed five tests
in 437.96 seconds. The separate 17-file transitive source-lock gate passed in
0.36 seconds. Repository Ruff, owned formatting, strict mypy across 201 Python
files, both deterministic scanners, and diff checks passed. Independent
hostile review returned GO after repairing the physical-Hermitian factor,
reachable-set scope, positive initial multiplier, predecessor attachment,
mutation coverage, and source locks. The mathematical digest is

```text
6126b1d59f7466f4d5a48896820d8d0cf4476ca04093547e5505fc9d3a03d894.
```

### B148 certifies the first degree-three storage boundary

The [B148 theorem](proofs/b148-degree-three-storage-boundary.md) adds the exact
quadratic normal form for the B147 pair. Its coefficient

```text
g(s)=[exp(-lambda s)-exp(-(lambda+2)s)]/2
```

cancels that pair on the complete transverse fiber and vanishes at both dual
endpoints for the frozen launch.

The nonlinear derivative creates `g DB2[Q]`. A physical Hermitian cubic
witness at amplitude `251` has

```text
E=748538569376,
D=1111710395503716112,
R3=235787819431140989267840.
```

Any scalar total-energy multiplier accompanying this selected pair storage
and enforcing a universal full-state comparison must cost more than
`841120699.0879885...`, while improvement over B146 requires less than
`601625.914908196`. This rejects the exact selected-pair quadratic storage
plus scalar-energy ansatz. It does not reject other quadratic storages,
multiple pair blocks, extra moments, or reachable-set estimates.

Hostile review then exposed the full cubic boundary. For every nonzero integer
`n`, `DB2[Q]` contains a nonzero Hermitian contribution with heat rate

```text
A_n=lambda+2n^2+2n+2=A_(-n-1).
```

The proposed `h` cancels the selected `n=1,-2` heat block, but the `n=2`
block has a different rate. One scalar `h` therefore cannot close the
complete infinite family. If the same `h` were attached to that second block,
its ODE residual would be `-8h`; in the actual finite selected-orbit storage,
the omitted block remains with coefficient `g`. This distinction is frozen in
the executable certificate.

The mathematical digest is

```text
8011956bdada857d597f809eee39a94c3887ae7413faf23547123944bbe7fc7e.
```

The final root predecessor-backed mathematical and mutation gate passed six
tests in 436.15 seconds with the source-lock test deselected. Independent
hostile review passed the current seven-test file in 456.46 seconds and
returned mathematical GO. Repository Ruff lint, B148-owned formatting, strict
mypy across 203 Python files, both deterministic scanners, and diff checks
passed; the scanners retained the existing 415/159 review baselines and found
zero B148-owned sites. The separate 24-file populated source-lock gate passed
in 0.33 seconds.

B148 proves no complete cubic-tail bound, degree-three improvement,
trajectory, endpoint entry, continuation, global regularity, arbitrary-data
result, or Clay solution.

### B149 certifies an infinite one-dimensional normal form and its quartic obstruction

The [B149 theorem](proofs/b149-infinite-normal-form-quartic-obstruction.md)
does not truncate B148's explicit cubic chain. For every nonzero integer `n`,
it solves

```text
h_n'+A_n h_n=g,
A_n=lambda+2n^2+2n+2,
h_n(0)=0.
```

The exact nonresonant and `n=-1` resonant formulas obey

```text
0<=h_n(s)<T4/A_n<=T4/n^2.
```

An exact symmetrized Fourier identity gives the uniform complete-orbit tensor
cap

```text
M3=4*1724^2=11888704.
```

Cauchy--Schwarz then proves absolute endpoint convergence on `L2`. Three
weighted coefficient bounds prove

```text
H0<T4,
H1<2T4,
Hs<2T4,
|sum h_n DC_n[Q]|<5 M3 T4 E^2.
```

Heat-rate truncations and coefficientwise absolute continuity pass the finite
Fourier-cylinder chain rules to every Leray--Hopf solution. Thus the explicit
one-dimensional B148 cubic family really is cancelled by a legal infinite
energy-space storage; this is no longer a conditional formal series.

The next nonlinear derivative creates an exact quartic ladder. A physical
four-mode Hermitian field at amplitude `251` has

```text
E=748538569376,
D=1111712266850139552,
R4/(h1 E)=234848425728228076960,
2D/E=2970354.
```

All 16 ordered raw interactions were summed. Only `+/-r2` and `+/-r4` are
nonzero, and an exhaustive derivative-slot audit leaves only the selected
`n=1` contribution. Every scalar total-energy multiplier enforcing the
corresponding universal full-state comparison must cost more than
`17593352937.6080...`, again far above B146's complete improvement budget
`601625.914908196`.

Independent hostile review reconstructed every exact constant and returned
mathematical GO after requiring the tensor/truncation theorem, complete raw
quadratic output audit, and witness-energy crosslink. The mathematical digest
is

```text
60c9abfc936a37ccb15eef40ec1b6bb927dadcd4254004b1a873bf96703264d2.
```

The complete predecessor-backed mathematical, mutation, and populated
31-file source-lock replay passed all seven tests in 433.72 seconds. B149 does
not own the other full-lattice cubic families, prove a degree-four or
generating-function improvement, control the reachable set, enter B106 or
B95, prove continuation/global regularity, cover arbitrary data, or solve the
Clay problem. Repository Ruff lint, B149-owned formatting, and strict mypy
across 205 Python files passed. Both deterministic scanners parsed all 205
files without error, retained the historical 415 general and 159 Pydantic
review sites, and found zero B149-owned sites.

### B150 resums the apparent all-degree obstruction into a contractive Fock ladder

The [B150 theorem](proofs/b150-fock-ladder-resummation.md) changes the object
of study. B149 followed only repeated `+e` insertions. B150 restores both
Hermitian directions on the target horizontal fiber. With

```text
r_d=k0-d e,
x=(a dot u_e)/lambda,
c_d=(b dot u_r_d)/lambda,
```

the complete selected chain is exactly

```text
c_d'=-(lambda+d^2)c_d
     -i lambda[x c_(d+1)+conj(x)c_(d-1)]
     +R_d.
```

Both shift coefficients are `-i lambda`. Fourier transform in `d` therefore
turns the entire ladder into heat plus a purely imaginary potential:

```text
C_t=C_theta_theta-lambda C
    -i lambda[x e^(-i theta)+conj(x)e^(i theta)]C+R.
```

For `R=0`, this is contractive for every prescribed low-mode history,
without smallness:

```text
||C(t)||_2<=exp[-lambda(t-s)]||C(s)||_2.
```

The backward target observable has an exact bivariate Fock expansion over the
counts of the two shifts. Its coefficient recurrence is

```text
f_pq'+[lambda+(p-q)^2+p+q]f_pq
=f_(p-1,q)+f_(p,q-1).
```

The first monotone coefficients are exactly B148's `g` and B149's `h`.
Factorial total-degree decay makes the complete series and its derivatives
entire on the energy ball. Triangular finite-cylinder limits prove the exact
full-solution defect identity

```text
dV/dt=D_xV[F_e]+D_cV[R].
```

This is a genuine reversal of the one-sided picture. Exact analysis proves
the bidirectional generator is skew apart from heat. Independent numerical
stress tests on 1024 chain modes found forward/adjoint norms about `0.29773`,
below the analytic heat ceiling `0.304788...`; restoring backtracking reduced
the one-sided dual norm by about `4.2e128`. The numerics corroborate but are
not used by the theorem.

B150 also corrects another tempting extrapolation. The earlier two-mode
witness has an exact upper bound `U_D` with

```text
U_1142^2>X_*^2,
U_1143^2<X_*^2,
```

and it decreases afterward. The first comparison is inconclusive; the second
proves that witness cannot force the B146 budget at degree 1143 or later.
Algebraic nonclosure at every finite degree is therefore not the same as a
quantitative obstruction at every degree.

Independent hostile review returned mathematical GO. The digest is

```text
94da4415d6e633eefc0dc5815ab670ac960ea53379b09e83d990f77a01621ecf.
```

The complete predecessor-backed mathematical, mutation, and populated
38-file source-lock replay passed all nine tests in 439.45 seconds. B150 does
not bound the signed off-ladder defect below the B146 budget, prove a target
endpoint, enter B106 or B95, prove continuation or global regularity, cover
arbitrary data, or solve the Clay problem. Repository Ruff, B150-owned
formatting, and strict mypy across 207 Python files passed. Both deterministic
scanners parsed all 207 files without error, retained the historical 415
general and 159 Pydantic review sites, and found zero B150-owned sites.

### B151 isolates the actual residual and obstructs universal scalar energy

The [B151 theorem](proofs/b151-off-ladder-fock-obstruction.md) replaces the
state-only Fock derivative by the adjoint of the complete chain propagator
driven by the actual low-mode history. Since the frozen launch has no target
horizontal-fiber coefficient, this gives the exact residual-only identity

```text
-Im u_k0,x(T4)
=integral_0^T4 Re sum_d conj(psi_d(t))R_d(t) dt.
```

The unknown low forcing is inside the propagator; it has not been discarded.
This reduces the remaining positive problem to a signed support estimate for
the off-ladder residual on a frozen-datum reachable set.

A weighted-`l1` Dyson estimate with `2I<849` makes the infinite residual
pairing and finite-cylinder passage rigorous. This large factor is used only
for legality; it is not treated as a competitive endpoint estimate, and B151
does not assert `R in L1_t l2_d`.

A universal full-energy comparison cannot provide that estimate. The exact
Hermitian quartet

```text
2e+(k0-2e)=k0
```

lies in the B56 invariant Gamma lattice. It has `x=0`, `c_2=1`, `F_e=0`, and
`R_0=R_4=-i lambda`. Every positive Fock degree vanishes algebraically, while

```text
D_xV[F_e]+D_cV[R]
=5019881360 exp(-lambda s).
```

Its physical ratios are

```text
defect/E=845/2,
2D/E=lambda+8.
```

Exact reverse-time comparison forces a scalar-energy cost greater than
`17872450.663246896...`, exceeding the complete B146 improvement budget
`601625.914908196` by a factor greater than `29.7`. Merely imposing the
invariant lattice therefore does not repair the universal comparison.

The correct next gate is reachability-sensitive. A nondissipative support
rate must satisfy

```text
integral_0^T4 m(t)_+ dt
<150406478727049/188476237182250000000,
```

or a dissipative envelope must satisfy `beta(T4)*868277^2<X_*`. Neither gate
is proved. The adverse quartet is not claimed reachable from B56, so B151 does
not reject reachable-set or mode-weighted comparisons. It proves no endpoint
entry, continuation, global regularity, arbitrary-data theorem, singularity,
or Clay solution.

Three independent exact audits returned mathematical GO after replacing an
initial off-lattice witness with the final in-lattice quartet and freezing the
complete four-output census. The final predecessor-backed replay passed all
eight tests in 437.50 seconds, including 45 unique source locks. Repository
Ruff lint, B151-owned formatting, and strict mypy across 209 Python files
passed. Both deterministic scanners parsed all 209 files without error,
retained the historical 415/159 review baselines, and found zero B151-owned
sites. The mathematical digest is

```text
ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4.
```

### B152 certifies the reachable Fock-jet boundary

The [B152 theorem](proofs/b152-reachable-fock-jet-boundary.md) replaces the
universal B151 witness by exact launch-reachability information. The declared
depth-five target core contains the 44 launch modes and 22 Hermitian chain
modes. Its 66-mode support, all 330 internal ordered interactions, and the
first three complete material fields are reconstructed rather than sampled:

```text
J1:   658 rows,
J2:  7478 rows,
J3: 58142 rows.
```

At `r2=k0-2e`, the second material jet is

```text
J2_r2=A2*(1,-5,-4394).
```

This vector is exactly orthogonal to both `r2` and the dangerous polarization
`b=(1690,338,0)`. Hence the chain coordinate satisfies

```text
c2(0)=c2'(0)=c2''(0)=0,
c2'''(0)=i*A3.
```

Two independent exact paths, direct convolution and the chain ODE, agree on
the complete launch jet

```text
R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3),
C1>0, C2<0, B2>0.
```

The complete imaginary quadratic coefficient has favorable degree-zero dual
sign. No remainder bounds the `O(t^3)` term, so this is not a sign theorem on
any positive interval.

B152 separately enumerates the unique nonvertical launch pair

```text
alpha=(6591,2197,0),
beta=(-6929,-507,0),
alpha+beta=k0.
```

With the required `-2e` leaf, exactly two shear-first trees reach `r2`. Their
complete degree-three homogeneous row resums to

```text
A2 exp(-L*t)
   [1-exp(-delta*t)*(1+delta*t)]/delta^2
   *(1,-5,-4394).
```

It remains `b`-orthogonal for all time. Pairing it with the degree-one `2e`
row gives one selected degree-four residual that is positive imaginary for
every `t>0`, hence favorable for the degree-zero dual. The certificate keeps
the complete degree-four homogeneous sum unsigned.

A 66-mode long-double scout gave nominal `2I=0.0002703999459200072`, far
inside the proposed action gate. Its signed integral changed sign under
refinement, and floating arithmetic made the exactly zero initial integrand
about `9.17e-9`; the integral is explicitly rejected as evidence.

Hostile review returned REVISE when an unfrozen degree-six scratch result was
included in the proven boundary. That claim was removed from the theorem and
retained only as open preflight reconnaissance. Fresh review returned GO for
the narrower executable result. The definitive predecessor-backed replay
passed all six tests in 485.32 seconds, with populated transitive source locks,
Ruff, strict mypy, and owned scanner gates green. The mathematical digest is

```text
18257b3fb7a9415ebb0819536a12581b38783125a36d5f398fcda9b22db5a6fc.
```

B152 proves no action bound, rational reachable tube, tail envelope, complete
interval residual sign, target endpoint, B106 or B95 entry, lifespan through
`T4`, continuation, global or arbitrary-data regularity, singularity, or Clay
solution.

### B153 exposes Young order loss and preserves launch order

The [B153 boundary](research/b153-jet-closed-heat-corrector-preflight.md),
[executable](src/ns_persistence/certification/jet_closed_heat_corrector_boundary.py),
and [tests](tests/test_b153_jet_closed_heat_corrector_boundary.py)
stress-test the scalar tail proposed after B152. The exact 66-mode launch
nonlinearity has 622 rows: 8 remain in the center and 614 are omitted. The
omitted `H^-1` forcing square is strictly between

```text
6.679367744153563e21 and 6.679367744153565e21.
```

Multiplying that single launch value by `T4` exceeds the entire launch-energy
cap by a factor greater than 3500. This is a frozen-launch scale diagnostic,
not the integral of a time-resolved envelope: it does not retire every
66-mode-plus-scalar-tail representation.

The repair keeps the unsquared cross term. For tail amplitude
`r=||(I-P)u||_2`, the epsilon-regularized square-root argument gives the
distributional inequality

```text
r' <= C_P(Pu)_+ r + ||(I-P)Q(Pu,Pu)||_2,
r(0)=0.
```

Unlike pointwise Young relaxation, this retains the exact delayed onset. A
center containing material jets through order `m` has tail amplitude
`O(t^(m+1))` at launch. The B151-compatible first-jet support contains 680
modes; its first omitted material layer contains 6810 rows. Their exact
modewise heat response is

```text
Y1_k(t)=S1_k[|k|^2 t-1+exp(-|k|^2 t)]/|k|^4.
```

The first candidate was therefore 680 dynamic modes plus this finite heat
corrector, followed by a remainder-amplitude inequality. B154 now rejects it
as a small-`L2` remainder center at the full horizon. B153 executably
reconstructs the forcing and support ledgers and proves the launch-order
identities and legal BV amplitude inequality. After hostile review repaired
standalone fraction/digest validation, all five focused tests passed in
541.23 seconds, with 1,906,252 KB peak RSS. Ruff, formatting, strict mypy, and
source locks passed. The mathematical digest is

```text
134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e.
```

B153 does not prove a time-resolved Young-envelope failure, the directed remainder
tube, complete B151 residual budget, target endpoint, lifespan, uniqueness,
continuation, global or arbitrary-data regularity, singularity, or a Clay
solution.

### B154 rejects the frozen Taylor corrector as a small remainder center

The [B154 proof](proofs/b154-nonautonomous-affine-response-boundary.md),
[executable](src/ns_persistence/certification/nonautonomous_affine_response_boundary.py),
and [tests](tests/test_b154_nonautonomous_affine_response_boundary.py) test the
proposed `Y1` corrector at the full horizon rather than only at its launch jet.
For the single mode

```text
k*=(-13182,0,0),  |k*|^2=173765124,
```

the exact `S1` coefficient and the elementary heat-kernel lower bound

```text
K_a(T4)>(a*T4-1)/a^2
```

give `||Y1(T4)||_2>1800000000`. Exact replay of the complete 44-mode launch
proves

```text
868276^2 < ||U0||_2^2 < 868277^2.
```

The Leray--Hopf energy inequality therefore puts every actual tail below
`868277`, so `h=Y1+rho` forces

```text
||rho(T4)||_2>1799131723.
```

This rejects a small-`L2` remainder centered at the frozen Taylor forcing; it
does not reject the exact heat kernel or the actual tail. Independent 90- and
60-digit diagnostics put the full corrector norm near `3.0363843158e9`, with
about 74.37 percent of its square concentrated in the grade-zero Hermitian
pair `+/-(13182,0,0)`. Those full-norm values are numerical reconnaissance.

B154 reconstructs the complete 6,810-row `S1` field from the sealed B153/B56
sources before extracting the selected coefficient. Hostile review required
the executable to derive the launch-energy cap rather than store it as an
assumption, and required direct B56/B96 provenance locks. The corrected six
focused tests passed in 598.49 seconds, wall time 10:03.08, with 1,904,904 KB
peak RSS. Ruff, formatting, strict mypy, scanners, source locks, and coordinated
mutation tests passed. The mathematical digest is

```text
8c1e882449b3f09dea50680874ac4b9f666fd072cddbb521909d626e17b1eb83.
```

The next representation evolves the center and absorbs its complete signed
affine response. Two centers will be compared under one target-adjoint gate:
the 680-mode Galerkin center and the sealed B122
2D3C-plus-linearized-shear center. The latter owns the complete planar
evolution responsible for the dominant failed-corrector pair. Neither center
has a directed trajectory, affine response, nonlinear remainder, endpoint
budget, lifespan, uniqueness, continuation, global or arbitrary-data
regularity result, singularity result, or Clay solution.

### B155 freezes the two-center adjoint scout before large allocation

The [B155 contract](research/b155-two-center-adjoint-scout-contract.md) and
[hostile review](research/b155-two-center-adjoint-scout-contract-review.md)
compare the 680-mode projected center and the B122 triangular center under the
same exact terminal covector. Both routes measure

```text
[g,u(T4)]_R=-Im u_(k0,x)(T4)
```

and separate the signed center, affine response, and nonlinear actual-history
terms before any outer bound. The projected adjoint already has 136,181 modes
and 24,750,210 edges at depth two. The B122 route is more structured and
absorbs the pure-planar second jet responsible for the dominant B154 failed-
corrector pair, so it remains the primary candidate.

Hostile review reproduced the signs, counts, transformed lattice, strict
`N>2262` dealiasing floor, B122 defect grades, ETDRK2 formulas, and adjoint
identity. It also forced executable definitions for pruning, zero-mode
handling, FFT indexing, every diagnostic norm, three-grid time refinement,
and the non-circular floating uncertainty ledger. The reviewed contract SHA is

```text
af2ff15006508ab68c5243ba0227f752353b63f44ec4dd713c32aaadf493c34e.
```

The optional degree-20 shear-amplitude grid route stops before allocation: its
base coefficient storage alone needs at least 104.18 GiB on the smallest legal
grid, exceeding the 80 GiB process cap before workspaces or checkpoints. No
heavy B155 run has occurred. A 16-step resource pilot is the next executable
gate. B155 proves no center or adjoint enclosure, nonlinear remainder budget,
endpoint, lifespan, uniqueness, continuation, global or arbitrary-data
regularity, singularity, or Clay result.

### B156 changes the proof object to one spacetime zero

The [B156 preflight](research/b156-spacetime-radii-polynomial-preflight.md) and
[hostile review](research/b156-spacetime-radii-polynomial-preflight-review.md)
replace local tail/history estimates by a Newton--Kantorovich problem for the
complete B122 variables

```text
X=(p,b,v),       u=p+b+v.
```

The three mild operator rows sum exactly to the physical Navier--Stokes mild
equation from the B56 datum. A certified zero would therefore construct a
strong solution rather than assume the unknown three-dimensional history. The
first falsifiable theorem gate is an injective approximate inverse with

```text
Z_lin<1.
```

Only after that gate may the packet attempt exact `Y`, `Z_2`, discriminant,
radii-polynomial, and terminal-dual bounds. The terminal dual preserves the
signed target residual instead of replacing it by a full-state norm.

Independent review reproduced the operator signs, exact B122 lattice, Wiener
heat-Duhamel constants, conservative radii polynomial, terminal covector and
dual factor, weak--strong quantifier chain, all source hashes, and resource
arithmetic. The reviewed preflight SHA is

```text
a78f621079993d6e75aaa845ca93f4e25f25e73e4402c3fe4be76636c0d9286b.
```

At `N=2304`, one active 330-plane slab block occupies about 26.10 GiB. The
preflight permits only two full blocks total; three would consume 78.31 GiB
before FFT workspaces and violate the 80-GiB process gate. No `Z_lin`, radii,
solution, endpoint, or continuation result exists yet. Even a complete B156
pass would concern one explicit datum on one finite interval, not arbitrary
data, global regularity, or the Clay problem.

### B157 makes the B122 preallocation and dataflow gate executable

The [B157 design](research/b157-python-design.md),
[findings](research/b157-python-findings.md), and
[hostile review](research/b157-b122-spacetime-resource-pilot-review.md) bind the
exact B122 launch, lattice, heat rates, and terminal covector to a bounded
executable pilot. The canonical mathematical digest is

```text
41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9.
```

An independent direct coefficient convolution and NumPy pseudospectral
calculation agree on the deliberately small `N=6` mixed-grade rotational
kernel with maximum absolute error `7.940933880509066e-23` and relative
`L^2` error `1.1271531020704296e-22`. The 16-step ETDRK2 center, tangent, and
dense-transpose replay has packed real dimension 162 and terminal/initial
pairings

```text
-9.49665849310885e-06,
-9.496658493108838e-06,
```

whose absolute defect is `1.1858461261560205e-20`. Because the reverse map is
literally the transpose of the dense forward Jacobian assembled by basis
application, this is an algebraic wiring test, not validation of the missing
physical matrix-free adjoint.

The exact raw-array arithmetic is 3,057,647,616 bytes at `(N,M)=(2304,4)` and
7,247,757,312 bytes at `(3072,6)`. These figures exclude FFT workspaces,
stages, checkpoints, allocator overhead, and backend effects. Only the
before/after process-tree endpoints are sampled; no continuous peak is
claimed. The public schema admits only `(grid_size,step_count)=(6,16)`, and
even an unchecked forged configuration is strictly revalidated before source
replay, `/proc` access, or array allocation.

Hostile review first rejected vacuous mutations, fabricable pairing and kernel
scalars, incomplete transitive source locks, host-dependent process evidence,
and the misleading peak label. A second rejection found an unchecked
`model_copy` route to an `N=64` dense Jacobian, fourteen omitted local imports,
and an unintended live `/proc` mutation test. The repaired packet closes all
of those seams, reconstructs the complete 25-module local import manifest, and
passes 12 focused tests. No physical `N=2304` or `N=3072` grid was allocated.

B157 proves a bounded preallocation/dataflow certificate only. It proves no
physical backend or adjoint, trajectory, inverse, residual enclosure, signed
endpoint, lifespan, uniqueness, continuation, arbitrary-data/global
regularity, singularity, or Clay result.

### B158 rules out a finite single-profile certificate atlas

The exact [B158 bubble-tree boundary](proofs/b158-bubble-tree-atlas-boundary.md)
and [independent review](proofs/b158-bubble-tree-atlas-boundary-review.md)
test whether the super-Osgood concentration route can be compactified into
finitely many local B156 charts. At a dangerous time the critical
normalization gives

```text
E(V)=1/2,                 D(V)=1,
V_tau=-nu Lambda V+alpha Q(V,V),
alpha^4=8E^3/D.
```

The dimensionless coefficient `alpha` is not controlled by this
normalization. If `alpha` diverges, nonlinear time converts the limit equation
to Euler:

```text
V_sigma=Q(V,V)-(nu/alpha)Lambda V.
```

Thus a heat-based B156 inverse cannot simply be extended to the compactified
endpoint.

Two exact constructions independently obstruct single-profile compactness.
Separated equal bubbles retain fixed enstrophy and dissipation mass outside
every recentered ball. A two-scale field satisfies

```text
E(v_lambda)=1/2,
S(v_lambda)^4/D(v_lambda)^3
  ->(1-vartheta)^3 S_1^4/D_1^3>0,
```

while one fixed enstrophy component escapes every common scale. The
unconditional residue is only local weak `H^1` and strong `L^p`, `p<6`,
compactness—not the global strong Wiener/hybrid compactness B156 requires.

B158 also isolates the exact contact functional. With

```text
C_0=gamma L E_0/nu^2,
Psi=A mathfrak Q/(E')^2,
mathcal D=A-C_0[1+log(E/E_0)],
```

one has

```text
mathcal D'=(E'/E)(Psi-C_0).
```

Consequently, a compact complete profile-tree space together with a robust
upper-semicontinuous margin `Psi<C_0` would exclude first logarithmic-barrier
crossings and promote the existing Osgood criterion to global continuation
for one datum. This is a conditional finite-cover theorem; the required
profile-tree compactification and defect estimate are not known.

The first exact falsification gate is therefore a two-profile contact state
and the division-free defect

```text
G=C_0(E')^2-A mathfrak Q.
```

One admissible state with `G<=0` would refute the stronger all-state barrier
inequality, but not the reachable-first-contact theorem and not regularity.
The reviewed source SHA is
`2f9071e12263787e4a39104666eb91a0ab928a29367432b71f336ecec20fa9d5`.
B158 proves no compactification, favorable defect, global or arbitrary-data
regularity theorem, blowup theorem, novelty claim, or Clay solution.

### B159 disproves the all-state favorable contact inequality

The exact [B159 design](research/b159-python-design.md),
[findings](research/b159-python-findings.md),
[executable](src/ns_persistence/experiments/two_profile_contact_defect_gate.py),
[tests](tests/test_b159_two_profile_contact_defect_gate.py), and
[independent promotion review](research/b159-two-profile-contact-defect-gate-review.md)
turn the B158 contact functional into a falsifiable finite-Fourier theorem. For
any smooth instantaneous state with `E'>0`, define

```text
K=gamma E^3/E',                 gamma=27/(8 pi^4),
Q=E E''-2(E')^2.
```

If `K>1`, there is a unique `r>1` solving

```text
r/(1+log r)=K.
```

Then `E0=E/r` is an algebraically admissible logarithmic contact. At that
contact the division-free defect has the sign of

```text
(E')^2-(1+log r)Q.
```

Thus `Q>(E')^2` forces a strict adverse defect. B159 constructs two exact
states with this property. The primary translated/dilated mixture has 16
Hermitian modes, 84 nonzero projected nonlinear modes, and

```text
(e,s,d;q4,q3,q2)
=(72,728/125,11096/25;5349056/3125,-4528/25,17808/5).
```

At amplitude `c=1600`, rational bounds on
`rho=(2 pi)^(-3/2)` prove positive production, `K>1`, and

```text
Q-(E')^2
>1600^4(769573298112/625)
>0.
```

Directed rational enclosures then give a unique contact root near
`2.2152434147e16` and a strictly negative defect. A separate exact control
shows that the unmixed eight-mode base profile at `c=400` is already adverse,
so two-profile mixing is not necessary. The independently audited mathematical
digest is

```text
f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6.
```

The hostile audit initially rejected an ambiguous field that could be read as
proving nonreachability. The repaired certificate says
`reachability_proved=false`: reachability is unknown. This distinction is the
remaining theorem boundary. `E0=E/r` was assigned algebraically; no
Navier--Stokes history from that initial enstrophy to either state has been
constructed, and no first contact has been realized. B159 therefore refutes
only the stronger all-state favorable-defect assertion. It proves no
reachable-contact counterexample, trajectory, endpoint, continuation,
blowup, global or arbitrary-data regularity theorem, novelty claim, or Clay
solution.

### B160 replaces instantaneous defect by reachable-contact action

The exact [B160 design](research/b160-python-design.md),
[findings](research/b160-python-findings.md),
[executable](src/ns_persistence/experiments/reachable_contact_action_scout.py),
[tests](tests/test_b160_reachable_contact_action_scout.py), and
[independent promotion review](research/b160-reachable-contact-action-scout-review.md)
move the contact question from state space to trajectory space. On one smooth
positive-production arc, define

```text
R=E'>0,
sigma=log(E/E0),
q=(E E''-2R^2)/R^2,
K=gamma E^3/(nu^3 R),
zeta=sigma-log(1+sigma)-log K.
```

Then

```text
d log K/d sigma=1-q,
d zeta/d sigma=q-1/(1+sigma),
zeta(sigma)=integral_0^sigma[q(s)-1/(1+s)]ds-log K0.
```

A first upward logarithmic-barrier contact on that arc is therefore an exact
accumulated-action event, not an instantaneous favorable-sign theorem.

B160 also reconstructs the complete canonical cubic material jet from 18
signed Fourier modes. The nonlinear/right-hand-side/second/third material
supports contain `54/54/198/492` nonzero modes, and exact reduction in
`Q(sqrt(73))` gives

```text
Ebar      =(59+7sqrt(73))/2,
Rbar      =(226+26sqrt(73))/9,
Ebar''    =(40720+4784sqrt(73))/81,
Ebar'''   =-(28173736+3299336sqrt(73))/1215,
q(0)      =(73+7sqrt(73))/6,
q_sigma(0)=-(444751+51883sqrt(73))/360.
```

The inverse-saturation level is derived, rather than inserted:

```text
K0/pi^2=216 Ebar^3/Rbar=454653+53217sqrt(73).
```

The bounded observational rows at `N=14,26`, `dt=2e-4`, and 200 steps record
maximum action about `0.15337` against the required `log K0=16.00993...`.
All 201 sampled states had positive production, but no continuous sign claim
between samples is made. The final mathematical and review digests are

```text
3bf17e8a8013fed749712fd99c035c16c516e4f843d25b5ef3b12959462fdd23,
6965f5f9b6207e4caf7260a92e112706342b98e4608bf687a526a0eef1956de0.
```

Hostile review rejected earlier bytes for nonreproducible floating digests, a
self-certified `K0`, an unreachable event-bracketing branch, and wording that
confused sampled positivity with continuous positivity. The repaired packet
passes fresh default-versus-one-thread digest replay. Its exact theorem does
not enclose the numerical trajectory, control later positive-production arcs,
prove or exclude reachable contact, establish continuation or regularity, or
solve the Clay problem.

### B161 desingularizes the production-threshold launch

The exact [B161 design](research/b161-python-design.md),
[findings](research/b161-python-findings.md),
[executable](src/ns_persistence/experiments/threshold_surface_shooting.py),
[tests](tests/test_b161_threshold_surface_shooting.py), and
[independent promotion review](research/b161-threshold-surface-shooting-review.md)
replace the singular inverse-saturation coordinate at `R=E'=0` by

```text
b=nu^3 R/[gamma E0 E^2(1+sigma)],
M=(1+sigma)[E E''-2R^2]-R^2.
```

Direct differentiation, without division by `R`, gives

```text
b_dot=nu^3 M/[gamma E0 E^3(1+sigma)^2].
```

At a threshold launch with `E=E0` and `R=0`, this specializes to

```text
b=0,
b_dot=nu^3 E''/(gamma E0^3).
```

Thus positive `E''` gives dynamical crossing into the positive-production
side, while zeros of `M` locate stationary points of `b`. A zero of `M` is not
automatically an extremum.

The two B159 profiles give exact transverse threshold seeds. With
`R(c)=rho s c^3-nu d c^2`, their data are

```text
base:     rho c*/nu=19,
          E''(c*)/(nu^2 c*^2)=576416>0;

mixture:  rho c*/nu=6935/91,
          E''(c*)/(nu^2 c*^2)=10279747048864/1035125>0.
```

The nonzero radial derivative `dR/dc|c*=nu d c*>0` proves that `R=0` is a
local regular hypersurface near each seed. Separately,
`dR(u(t))/dt|t=0=E''(c*)>0` proves transversality of the actual local
Navier--Stokes trajectory. The finite initial support need not be invariant.
Viscosity scaling preserves `sigma,b` while `Q,M` scale as `nu^6`; same-torus
integer dilation instead gives `b_n(t)=n^-6 b(n^2t)`.

The bounded observational matrix uses both profiles, `N=14,26`,
`dt=1e-4,5e-5`, and `T=0.01`. The base maximum sampled `b` lies between
`2.4109e-11` and `2.4355e-11`; the mixture maximum lies between
`3.7940e-13` and `4.2200e-13`. Every row has one sampled `M=0` bracket and no
sampled `b=1` bracket. These are discrete Galerkin observations, not
continuous event enclosures.

Hostile review rejected the first frozen candidate for a missing `nu^2`, an
undefined scaling symbol, a missing integer dilation qualifier, conflated
regular-value and dynamical directions, a public cache that bypassed repeated
source-lock checks, and raw within-bucket mutations that retained the same
digest. The repaired packet revalidates locks on every public build and stores
only canonical five-significant-digit observations. All three former
falsifiers now fail closed. Independent final-byte mathematical and
implementation reviews returned GO; the final mathematical and certificate
digests are

```text
4b2aa724823be32a5df58b34724fef6a3e71aacbf1bc0d363a2ed929a1c4f136,
d6ad0adb09982e0baf016d2be2c4632e13ac7bcdbe7b857912629eaf644e829e.
```

B161 proves local threshold geometry for two explicit smooth seeds. It proves
no continuous first-arc maximum, reachable contact or exclusion, trajectory
tube, endpoint, continuation, blowup, global or arbitrary-data regularity,
novelty claim, or Clay solution.

### B164 stops the first stationary-branch certificate at its tail gate

The [B164 preflight](research/b164-stationary-branch-preflight.md) and
[frozen evidence](research/runs/b164-stationary-branch/README.md) continue the
nested quotient-shape reconnaissance through bandwidth four. The active B4
optimization uses `364` representative modes and `1,456` real coordinates;
the complete check uses every one of the `2,456` representatives and `9,824`
real directions through B8.

Two dual norms are reported and must remain distinct:

```text
E*: g/[sqrt(2)|k|],    dual to the H1 enstrophy norm;
X*: g/[sqrt(2)|k|^2], dual to X=H2 and hence H^-2.
```

At the frozen B4 endpoint, strict N26 gives complete quotient residuals

```text
E* = 0.008275848435533521,
X* = 0.001464688696908179.
```

N32 agrees to roundoff. The complete `E*` residual has fallen along the
nested caps as

```text
B1  3.394997953281811
B2  0.6389711377771883
B3  0.07836373692239479
B4  0.008275848435533521
```

and the B5--B8 shell residues decay rapidly. A short, gauge-removed H2
Lanczos sample found only negative Ritz values, stable under step halving, but
it does not prove finite-block invertibility.

The continuum gate fails before promotion. Reconstructing from the rounded
observational sample `M_v=0.498493` and the frozen `D,S`, the coarse tail
factor

```text
q_c(K)=4 D M_v/(3 S K^2)
```

satisfies `q_c(5)=2.068588291945582>1`. These displayed values are not rigorous
constants. Therefore the present B4-block/B5-tail certificate is a hard
**STOP**. Pre-inflation values below one at B8/B9 are not a tail proof. A
future attempt must rigorously control a signed B5--B8 collar or enlarge the
interval-inverted low block and then prove a strict inflated contraction.

B164 is numerical reconnaissance. It proves no stationary shape, inverse,
tail enclosure, contact, continuation, regularity, blowup, or Clay result.

### B165 leaves the global strict-excess sign open

The [B165 global-sign preflight](research/b165-global-sign-preflight.md) and
[frozen evidence](research/runs/b165-global-sign/README.md) compare the local
periodic cap branch near `d=1.3945860458743784` with a deterministic
large-box Euclidean candidate search. The N20/N26 cap rows agree at

```text
Phi_cap = 6.6649491557e-9
```

to `1.26e-19` absolute drift. The side-`8pi` compact-potential candidates
increase across N48/N64/N80/N96 to

```text
Phi_R3,candidate = 3.6085565649e-9.
```

The cap candidate is about `1.847` times larger. This comparison is strictly
one-sided: every Euclidean row is a floating lower-bound candidate for
`C_R3/8`, never an upper bound. The N96 candidate still sharpens in scale,
and a matched-spacing side-`10pi` check differs from side `8pi` by `2.29%`.
Therefore B165 proves neither `Phi_T(d)>C_R3/8` nor the opposite inequality.
It does not prove a finite cap maximum, strict excess, global attainment,
stationarity, continuation, regularity, blowup, or a Clay result.

### B166 resolves the floating stationary branch to the numerical floor

The [B166 radial-Newton preflight](research/b166-radial-newton-stationary-preflight.md)
and [frozen evidence](research/runs/b166-radial-newton/README.md) replace
thousands of directional derivatives by an analytic field-level Hessian
action. Nested radial solves then give complete `X*` residuals

```text
rho8   1.3670368088427847e-5
rho16  8.708719587109944e-13
rho32  8.714354866713440e-13
```

with only `1.872077442240985e-15` outside the rho32 block. The conservative
floating tail factors fall from `0.9405458271` at rho8 to `0.2351367962` at
rho16 and `0.05878419904` at rho32. Six 45-step Lanczos rows sample the same
negative interval near `[-8.4758,-0.59325]`, but they do not enclose it.

The post-Newton residual changes the radii-polynomial scale: even the coarse
global third-derivative estimate has a positive floating discriminant. This
is a feasibility observation, not a proof. The canonical rho16-to-rho32
chain now uses one promoted driver under a frozen one-thread environment and
a 41-file source snapshot; robust fresh derivative replay replaces brittle
last-bit assertions. B166 certifies no inverse,
stationary point, local maximum, sharp constant, trajectory statement,
regularity theorem, blowup result, or Clay-problem solution. Further floating
radial nesting is stopped in favor of directed residual, coercivity, tail,
Ward-matrix, and radii enclosures.

### B167 isolates a fixed-slice/radii certificate with explicit blockers

The [B167 fixed-slice preflight](research/b167-fixed-slice-radii-preflight.md)
and [frozen evidence](research/runs/b167-fixed-slice/README.md) use the repaired
canonical B166 center. The rho12 low block has `14244` real coordinates and a
`14240`-dimensional fixed slice. A floating dense Cholesky calculation passes
at low coercivity `0.5`, while a separate target-`0.1` residual audit retains
about `0.03061` before any input-Hessian error.

The low--tail cross is finite at the rho12 surrogate: the rho24 container
splits into `14244` low and `101248` collar coordinates. Forty power steps give
`0.05273416337017357`, explicitly a lower estimate and not an upper bound. The
floating analytic tail constant is `1.0651251324742954`. Together with only
hypothetical directed premises `cL=0.1` and `beta<=0.2`, the center-transferred
coercivity would be `0.055550459961255155`, and the corrected radii
discriminant would be `0.9986234069377617`.

Those premises are not certified. B167 records every missing directed gate:
low entries and factorization, the cross upper norm, tail multiplier, center
transfer, full residual, a forced regularity bootstrap, and the Ward matrix.
It proves no stationary point,
local or global maximum, sharp constant, trajectory statement, regularity
theorem, blowup result, or Clay-problem solution.

### B168 starts the directed certificate with conservative slack

The [B168 implementation contract](research/b168-directed-fixed-slice-certificate-plan.md)
replaces the knife-edge planning constants by `cL>=0.15` and `beta<=0.15`,
uses four fixed coordinate borders, centers the affine slice at the canonical
rho32 witness, and retains the complete `DS tensor DS` low--collar term. The
fixed-coordinate scouts give low edge `0.3343177996180045` and cross lower
estimate `0.05274460177541757`.

The borders are identified by mode and component, not by portable integers.
Their rho12 indices `0,90,1745,1744` become
`0,250,12817,12816` in the rho32 ordering.

Using the deliberately coarse tail target `cT>=0.44`, the rho12 Schur gap is
`0.0863735395497493`. Exact algebraic normalization of the frozen dyadic
rho32 and rho12 vectors has the proof target `epsilon<1.905e-9`. Stable
directed evaluation targets `K3<2439000` and transfer `<93/20000`, leaving a
coercivity target above `0.0817`. The
[B168 directed multiplier component](research/b168-directed-tail-multiplier.md)
now proves by a fixed-point `24^3` scan, with no FFT, that
`M<=47638013/45200000`. Its exact margin below `53803/50000` is
`999899/45200000`. This multiplier input is certified. B170 now also certifies
the `D,S,e` boxes, exact center transfer, and raw Ward rank. B174 now certifies
pure-tail coercivity at v12. B171 certifies the exact restricted residual and
B172 certifies the rho12 low block. B173 now closes the low--collar cross, and
B175 assembles these inputs into one exact full stationary-shape root. Global
maximality and every Navier--Stokes trajectory or regularity conclusion remain
open.

### B169 closes the forced regularity bootstrap without a Ward premise

The [B169 forced-regularity proof](proofs/b169-forced-stationary-shape-regularity.md)
shows that an `H2` constrained shape satisfying
`D log Theta(w)=ell`, with `ell in E*`, lies in `H3`. Its exact bound is

```text
||Lambda w||E <= (D/6)[4 C_S(w)/|S| + 3 sqrt(2e)/e + ||ell||E*].
```

For the four fixed unit-mode rows, `||B'lambda||E*=|lambda|2`; a separate
bound for `lambda` uses only `H2` quantities. Translation Ward identities may
therefore be invoked after the bootstrap without circularly assuming full
stationarity. This is an analytic implication only: B169 certifies no root,
Ward invertibility, local maximum, trajectory theorem, regularity theorem, or
Clay-problem solution.

### B170 certifies the exact canonical-center bridge

The [B170 center-bridge proof](proofs/b170-canonical-center-bridge.md) replaces
the rounded rho16-to-rho12 comparison by exact algebraic normalization of the
frozen binary64 dyadics. It proves

```text
epsilon < 381/200000000000 = 1.905e-9,
1.194789 <= e12 <= 1.194791,
3.332931 <= D12 <= 3.332934,
10709/250000 <= S12 <= 42837/1000000.
```

The stretching interval comes from a direct checked-integer ordered triad
scan of `50,722,884` candidate pairs, not an FFT. Stable rational transfer
arithmetic gives `K3<2439000` and `K3 epsilon<93/20000`. Exact LDL
factorization of the raw four-row Ward Gram matrix proves its smallest
singular value is greater than `1/2`.

Independent replay regenerated the coefficient table and certificate
byte-for-byte, audited the int128 range, and returned GO. The sealed commit is
`bcd080a`, tagged `breakthrough-170-canonical-center-bridge`. This is an exact
finite bridge only: B170 certifies no complete residual, low or collar
coercivity, stationary root, local maximum, trajectory statement, regularity
theorem, or Clay-problem solution.

### B171 certifies the complete finite restricted residual

The [B171 proof](proofs/b171-exact-restricted-residual.md) evaluates the
gradient at the exact algebraic rho32 center without an FFT. Its direct
OpenMP/quadmath driver scans `291,384,900` ordered candidate pairs and
constructs all `66,606` residual representatives. After deleting the four
semantic rho32 slice rows `0,250,12817,12816`, the three nested directed
passes prove

```text
P96   deltaK in [8.246610439299246e-13, 8.725075643405317e-13],
P112  deltaK in [8.274182452221384e-13, 8.690660388996138e-13],
P128  deltaK in [8.274182823705650e-13, 8.690659932494512e-13].
```

Every one of the `266,424` derivative-coordinate intervals nests across the
three precisions, and the Euler plus three translation Ward intervals contain
zero. Hostile review independently reconstructed every P128 row with exact
fractions and audited the repaired Hermitian fold and global binary128 error
majorants. Commit `4f9e844`, tag
`breakthrough-171-exact-restricted-residual`, seal only this finite
fixed-slice residual. They do not certify an inverse, Hessian coercivity,
stationary root, maximality, Navier--Stokes regularity, or the Clay problem.

### B172 closes the fixed-slice low-block gate

The [B172 proof](proofs/b172-exact-low-block-coercivity.md) splits the exact
rho12 center as `v_<6+v_>=6`. Exact coefficient summation proves
`A1(v_>=6)<S/500`, so the omitted stretching-Hessian tail costs less than
`6/125`. A direct interval assembly retains every full-center low-rank term on
the `14,240`-dimensional fixed slice. Source-owned binary64 Cholesky of the
`1/4`-shifted midpoint, with a directed input and backward-error ledger,
proves the head is greater than `1/5`. Hence

```text
cL > 1/5-6/125 = 19/125 = 0.152 > 3/20.
```

Hostile review required two repairs before seal: the diagonal
`3/(e|k|^2)` factor is now formed by directed division, and the evidence test
independently hard-locks the complete artifact set instead of trusting the
summary's own list. Strict release and UBSan runs emit identical certificate
bytes. Commit `8d54046`, tag `breakthrough-172-low-block-coercivity`, seal
only the fixed-v12 low block. The collar cross, full root, maximality,
Navier--Stokes regularity, and Clay problem remain open.

### B174 closes the pure-tail coercivity gate

The [B174 proof](proofs/b174-exact-tail-coercivity.md) combines the exact B168
multiplier bound with the B170 `e,D,S` boxes. For directions supported on
`|k|>=12`, support orthogonality gives `De[t]=DD[t]=0`. The correct lower-bound
order first groups

```text
(3/e-8M/S) ||t||E^2.
```

Its exact worst endpoint is

```text
C_lo = -280956994951415/1445836900547 < 0.
```

Only after proving that sign may the tail weight be applied, with its
inequality reversed by the negative coefficient. The resulting exact bound is

```text
cT >= 5792443723355714785/12850343904767239728
   = 0.4507617668665525... > 11/25.
```

Hostile review rejected the first packet for applying the positive enstrophy
term separately in the wrong direction. The repaired grouped-coefficient
ledger and new mutations received GO. Commit `8209834`, tag
`breakthrough-174-pure-tail-coercivity`, seal only this fixed-v12 analytic
tail statement. B173 and B175 close the collar and root gates separately; no
global maximality, Navier--Stokes trajectory, regularity, or Clay conclusion
follows.

### B173 closes the exact low--collar cross gate

The [B173 proof](proofs/b173-exact-low-collar-cross.md) couples the `14,240`
free rho12 coordinates to the `101,248`-coordinate collar. Its sparse direct
driver enumerates `885,033` block adjacencies and encloses `14,160,528`
interval entries. The exact ledger is

```text
head cross                         < 29/200,
omitted 6<=|k|<12 center tail      <  1/250,
retained +4 DS_L tensor DS_T/S^2  <  1/1000,
total                              <  3/20.
```

Positive pivots belong only to the computed rounded Schur witness. The exact
transfer statement is the weaker and sufficient

```text
K0 >= -(5038957/2^60) I,
||C0|| < 101/1000.
```

Hostile review removed every claim that exact `K0` or `H0` positivity had
been proved. Strict release and UBSan scans were byte-identical. Commit
`e6209fe`, tag `breakthrough-173-low-collar-cross`, seal the cross bound only.

### B175 proves one exact full stationary shape

The [B175 proof](proofs/b175-exact-stationary-shape-root.md) assembles the
sealed B168--B174 gates on one consistent `X=dot H2` fixed slice. At the exact
rho12 center, the low, cross, and tail constants are

```text
cL=19/125,   beta<=3/20,   cT>=11/25.
```

The comparison matrix has determinant `2219/50000` and smallest eigenvalue
greater than `11/125`. Subtracting the B170 center transfer exactly once gives
`c0=1667/20000`. With the B171 restricted residual below `1e-12` and the
enlarged-ball bound `K3<2439000`, the exact radii polynomial has a root below

```text
r0=3/250000000000.
```

It therefore proves a unique `h in K` in that certified ball such that, for
`w=v32+h`,

```text
D log Theta(w)|K=0,
-D2 log Theta(w)[k,k]
  > (20830183/250000000)||k||X^2,   k in K.
```

B169 first upgrades the constrained equation from `H2` to `H3`. Only then are
the translation Ward identities used. The B170 raw Ward gap survives the
actual-root perturbation, eliminates all four multipliers, and proves

```text
D log Theta(w)=0 in X*.
```

The author replay and a separate hostile audit rebuilt the certificate and
summary byte-for-byte; `79` focused and `257` adjacent tests passed, with two
explicit heavy dependency replays skipped because their sealed hashes were
validated. Commit `657983b`, tag
`breakthrough-175-stationary-shape-root`, seal this continuum variational
theorem. It is not yet a quotient-local or global maximality theorem, a steady
Navier--Stokes solution, a trajectory statement, an NSE regularity theorem,
or a solution of the Clay problem.

### B176 promotes the fixed slice to a strict quotient-local maximum

The [B176 proof](proofs/b176-quotient-local-maximum.md) avoids the false claim
that translations act `C1` from `H2` to itself. It applies the implicit
function theorem only to the four finite Fourier observations

```text
Psi(u,s,y)=B(exp(s) tau_y u)-B(w),
```

which are analytic on `H2 x R4`. B175's actual-root Ward matrix is their
parameter Jacobian and is invertible, so every nearby orbit has a unique small
representative in `w+K`.

Replaying the complete third-derivative ledger at
`R'=959/500000000000` gives

```text
K3(R') < 2438940.7674490716 < 2439000.
```

For `k in K` with `||k||X<=10^-12`, the transported Hessian coercivity is
greater than `83318293/10^9>1/13`. Full criticality and Taylor's integral
remainder therefore prove

```text
log Theta(w+k)
  <= log Theta(w)-(1/26)||k||X^2.
```

Consequently `[w]` is a strict local maximum of `log Theta` and `Theta`
modulo positive amplitudes and translations. The same finite-observable slice,
B175 `H3` regularity, and fixed-slice coercivity prove

```text
ker D2 log Theta(w)
 = span{w,partial_1 w,partial_2 w,partial_3 w}.
```

Hostile review found and repaired one provenance gap before seal: B176's new
`R'` replay now directly hash-locks both helper sources it executes, rather
than trusting nested historical strings. The final adjacent gate passed `145`
tests. Commit `f307dfa`, tag `breakthrough-176-quotient-local-maximum`, seal
only this local quotient theorem. Global maximality, a sharp constant, NSE
trajectory control, regularity, and the Clay problem remain open.

### B177 rules out an amplitude--translation fixed-shape NSE orbit

The [B177 proof](proofs/b177-fixed-shape-nse-no-go.md) separates variational
stationarity from dynamics. If a nonzero, mean-zero periodic `H2` field has an
unforced viscous NSE trajectory

```text
u(t,x)=a(t)w(x-q(t)),   a(t)>0,
```

then kinetic energy forces

```text
a'/a=-nu ||grad w||2^2/||w||2^2.
```

Comparing two times, without assuming constant `q'`, forces the Euler
nonlinearity into a translation tangent. Fourier real/imaginary separation
then proves that every occupied coefficient of `w` must lie on one Laplacian
shell.

Exact rho32 reconstruction finds two coordinates of the B175 center whose
normalized `X`-coordinate squares are

```text
(1,0,0), component 0:   0.41138682696819445... > 1/5,
(1,-1,0), component 2:  0.22276542080920070... > 1/5.
```

They lie on shells `1` and `2`. Since the B175 root radius squared is strictly
less than `1/5`, neither coordinate can vanish at the exact root. Thus the
B175 root cannot generate any unforced viscous amplitude-plus-translation
fixed-shape trajectory. An independent clean-room replay recovered all
`68,529` rho32 representatives, the semantic indices, normalization, and
coordinate squares; `208` adjacent tests passed. Commit `7931c11`, tag
`breakthrough-177-fixed-shape-nse-no-go`, seal this narrow no-go theorem. It
does not exclude general shape-changing NSE evolution, prove regularity or
blowup, or solve the Clay problem.

### B178 certifies instantaneous NSE transversality

The [B178 proof](proofs/b178-instantaneous-nse-transversality.md) asks the
stronger instantaneous question left open by B177. On six semantic real
Fourier rows it forms the matrix with columns

```text
N(vtilde), vtilde, partial_1 vtilde, partial_2 vtilde,
partial_3 vtilde, Lambda vtilde,
```

where `vtilde=sqrt((2pi)^3) v32`. A direct signed convolution reconstructs all
`17,070` occupied signed center modes and the selected nonlinear coordinates.
Outward rational interval runs at 128, 160, and 192 bits nest entrywise. Exact
interval `LDL^T` proves

```text
M(v32)^T M(v32)-(1/625)I > 0,
sigma_min(M(v32))>1/25.
```

The infinite-dimensional root transfer uses coefficient-sequence norms with
an explicit final Parseval conversion. The exact lattice sum satisfies
`A4<2023/72`, so the nonlinear column drifts by less than `20r`; the five
linear columns jointly drift by less than `2r`. Hence the complete matrix
drift is below `22r<27r`, and at the B175 root

```text
sigma_min(M(w))
 > 1/25-27*(3/250000000000)
 > 1/26.
```

The physical scaling vector is
`(a/sqrt(V),-alpha,c1,c2,c3,-nu)`. Therefore, for every `nu>0`,

```text
inf_(a,alpha,c)
 ||a N(w)-nu Lambda w-alpha w+c dot grad w||L2 > nu/26.
```

Two pre-promotion reviews caught and repaired wrapper defects: the five
linear columns require `sqrt(3)`, not `sqrt(2)`, and the drift must be stated
in unitary coefficient-sequence norms before returning to physical `L2`.
The final direct verifier rebuilt byte-for-byte; `245` adjacent tests passed.
Commit `4f5602d`, tag
`breakthrough-178-instantaneous-nse-transversality`, seal this exact
instantaneous non-tangency theorem. It does not control a short-time or global
trajectory, prove regularity or blowup, or solve the Clay problem.

### B179 turns transversality into exact initial NSE curvature

The [B179 proof](proofs/b179-initial-nse-curvature.md) first uses the full B175
stationarity equation, not merely fixed-slice criticality. If
`omega=curl w`, exact differentiation and integration by parts give

```text
F_S(w)
 = curl((omega dot grad)w)
   + curl((grad w)^T omega)
   - div(omega tensor omega),

Lambda^2 w
 = (2D/(3S)) Pi_0 F_S(w) - (D/(2e)) Lambda w.
```

Here `Pi_0` is the mean-zero solenoidal Fourier projection with its zero mode
set explicitly to zero. Starting from the noncircular B169 conclusion
`w in H3`, the right-hand side maps `H^s` to `H^(s-2)` for every integer
`s>=3`; mean-zero elliptic inversion gains four derivatives. Thus
`H^s -> H^(s+2)`, so the exact root lies in every finite Sobolev space and is
spatially smooth. No analytic radius or analyticity is claimed.

For the smooth local projected NSE solution from `u(0)=A w`, set

```text
r=A N(w)-nu Lambda w.
```

Scale invariance cancels the amplitude factors in the Hessian. Decomposing
`r=k+gamma` under the B176 direct sum `X=K direct_sum G_w`, B178 with its
nonlinear coefficient chosen as `a=A` gives

```text
nu/26 < dist_L2(r,G_w) <= ||k||L2 <= ||k||X.
```

B176 fixed-slice coercivity therefore proves the exact right curvature

```text
d2/dt2 log Theta(u(t))|_(0+)
 < -(20830183/169000000000) nu^2.
```

After a nonquantitative interval shrink preserving positive stretching,

```text
log Theta(u(t))
 < log Theta(Aw) - (20830183/676000000000) nu^2 t^2,
```

and a coarser continuity estimate gives the stronger convenient bound
`log Theta(u(t))<log Theta(Aw)-nu^2 t^2/17576` on a possibly smaller interval.

The first hostile audit found a real test defect: strict validation of decoded
JSON rejected a list-to-tuple conversion before the forged proof field was
reached, so mutation tests could pass for the wrong reason. The repaired suite
crosses the real JSON boundary, validates an unmodified control, and checks
representative error locations. The final independent gate passed `82`
focused and `229` adjacent tests; certificate and summary rebuild
byte-for-byte. Commit `6120f2d`, tag
`breakthrough-179-initial-nse-curvature`, seal spatial smoothness and strict
local descent only. There is no explicit lifespan, global trajectory control,
continuation theorem, blowup result, general regularity proof, or Clay
solution.

### B180 exposes an adverse algebraic contact and its reference gap

The [B180 proof](proofs/b180-state-reference-contact-obstruction.md) tests the
exact B175 shape against the logarithmic efficiency barrier. Exact B168,
B170, and B175 bounds give

```text
0<Theta(w)<1/51200<1.
```

On the positive-production amplitude ray,

```text
c_theta=4 nu D/(3S),
theta(cw)=Theta(w)(4x-3)/x^4,   x=c/c_theta.
```

The unique ray maximum is `x=1`. Full B175 stationarity transfers exactly as

```text
D log theta(c_theta w)=(1/c_theta)D log Theta(w)=0.
```

Let `u_*=c_theta w`. Since `0<Theta(w)<1`, there is a unique implicit
`z_*>0` satisfying

```text
(1+z_*) exp(-z_*)=Theta(w).
```

With `E_ref=E(u_*)exp(-z_*)`, this state is an exact algebraic contact for the
reference barrier. Writing `Acal=L nu E'/E^2` and
`F=Acal-C0(1+log(E/E_ref))`, the contact has

```text
F(0)=0,
F'(0)=Acal_* z_*/(1+z_*) E'_*/E_*>0.
```

Equivalently, for `Q=E E''-2(E')^2` and
`G=C0(E')^2-Acal Q`, material stationarity gives `Q_*=(E'_*)^2` and

```text
G(u_*)=-C0 z_* (E'_*)^2<0.
```

No `E''` convolution is needed. The limitation is exact and load-bearing:
`E_ref<E(u_*)`, so it is not the actual initial enstrophy of the solution
launched at `u_*`. B180 refutes only an all-state, all-reference instantaneous
sign claim; it does not certify a canonical first contact.

Two independent reviews caught provenance failures before seal. Local replay
schemas replaced transitive historical certificate imports, then a fresh
`python -B -m` audit exposed fourteen eager package-initializer modules. The
final packet byte-locks that complete execution closure and proves it from a
fresh subprocess. The final gates passed `84` focused and `280` adjacent
tests. Commit `9112e09`, tag
`breakthrough-180-state-reference-contact-obstruction`, seal this algebraic
no-go only. It proves no trajectory reachability, global barrier, continuation,
blowup, regularity, or Clay result.

### B181 proves the B180 contact is forward-unreachable

The [B181 proof](proofs/b181-kinetic-contact-exclusion.md) replaces the
qualitative reachability gap by an exact full-PDE exclusion. For a smooth
mean-zero solution of the unforced NSE on the side-`2pi` torus, let

```text
H=(1/2)||u||L2^2,
E=(1/2)||curl u||L2^2,
D=(u,Lambda u)_E.
```

Energy decay, Poincare, and Fourier Cauchy--Schwarz give

```text
H(t)<=H(0)<=E0,
(2E)^2<=2 H D,
r=E/E0<=E/H<=D/(2E).
```

For the canonical logarithmic gap,

```text
F/C0=theta r-(1+z),   z=log r.
```

Thus every forward state with `z>=0` and `F>=0` must satisfy

```text
1+z<=theta r<=theta E/H<=theta D/(2E).
```

At the exact B175 root, B170/B175/B180 imply

```text
D(w)<(2+10^-8)^2<5,
e(w)>1,
D(w)/(2e(w))<5/2,
Theta(w)<1/51200.
```

Amplitude and translation preserve `D/(2E)`. On the part of the ray below the
production threshold, `theta<=0` makes `F<0` directly. Above the threshold,
`0<theta<1/51200`, so a canonical contact would force

```text
1<=theta D/(2E)<1/20480<1,
```

an exact contradiction. Hence every forward-reachable point on the entire
positive-amplitude/translation orbit of `w` with `E>=E0` satisfies `F<0`.

For the B180 algebraic pair, the contradiction is even wider:

```text
required E_*/E_ref > 51200,
forward-reachable E_*/E_ref < 5/2.
```

The final packet uses local B180 replay schemas, independently locks the eager
fourteen-file package execution closure, and tests the literal fresh
`python -B -m` build path. Two independent reviews passed `21` focused,
`105` B180--B181 adjacent, and `205` broader dependency tests. Commit
`1724501`, tag `breakthrough-181-kinetic-contact-exclusion`, seal the exact
orbit reachability no-go. It does not prove a universal barrier, exclude other
shapes, control global solutions, prove blowup or regularity, or solve the Clay
problem.

### B182 constructs a kinetically compatible algebraic contact

The [B182 proof](proofs/b182-one-peak-periodized-gaussian-ray-optimum.md)
escapes the B175 kinetic obstruction with critical concentration. Its
load-bearing existence core starts with the sealed compactly supported smooth
divergence-free profile having `E=e>0`, `S=s>0`, and `D=d>0`. Placing

```text
V_lambda(x)=lambda^(1/2)W(lambda(x-x0))
```

inside one torus chart gives no image error and the exact scaling

```text
E=e,  D=lambda^2 d,  S=lambda^(3/2)s,
Xi_D=lambda^2 pi^4s^4/(64e^4d^2).
```

Hence a sufficiently concentrated single-chart bubble has `Xi_D>1` exactly.

The concrete witness uses

```text
A=-(0,x^3z^2,x^3y^3z^2)exp(-|x|^2),  W=curl A,
lambda=10000000,
A_lambda=lambda^(-1/2)sum_m A(lambda(x-x0+2pi m)).
```

Exact polynomial Gaussian calculus reconstructs all four Euclidean moments.
Fully rational quadratic and cubic lattice-tail estimates bound the complete
infinite periodization, not a finite image cutoff. The shell proof retains the
negative power after `exp(-T)<=40!/T^40` and applies the correctly oriented
integral test. It proves two-sided one-percent bounds for `H`, `E`, `D`, and
`S`, leading to

```text
Xi_D>1,
Xi_H=Theta E/H>136,
10^-14<Theta<1.
```

Let `z_*>0` be the unique root of
`(1+z_*)exp(-z_*)=Theta`. Exact exponential-series arithmetic gives
`z_*<100`. At the ray optimum, setting `E_ref=E_*exp(-z_*)` produces

```text
F=0,
E_ref/H_*=Xi_H/(1+z_*)>136/101>1.
```

Unlike the B175/B180 contact, this static pair is compatible with the actual
kinetic-energy budget. “One-peak” means one periodized Euclidean packet per
fundamental cell; it is not a unique-spatial-maximum theorem. The nonzero
`k=(1,0,0)` coefficient excludes only isotropic replication `U(nx)`, not
anisotropic smaller cells.

The packet uses local B181 replay schemas, locks the complete fourteen-module
eager execution closure, promotes B182 separately, and tests a literal fresh
`python -B -m` build. It certifies no forward preimage, reachability,
trajectory, first contact, `F'` sign, continuation, blowup, regularity, or Clay
solution.

### B183 sharpens the B182 semigroup-range frontier

The [B183 proof](proofs/b183-b182-semigroup-range-frontier.md) puts the B182
terminal-value question in exact critical variables. The target has the form

```text
u_*(x)=nu lambda U_lambda(lambda(x-x0)),
sigma=nu lambda^2(t_*-t),
v_sigma+Delta v=P(v dot grad v).
```

The explicit Gaussian Fourier transform proves the sharp **linear** statement

```text
exp(-sigma Delta)U_lambda is in L2 iff 0<=sigma<1/4.
```

At `sigma=1/4`, an explicit coordinate-axis coefficient loses its Gaussian
decay and grows polynomially; beyond the endpoint it grows exponentially.
This is not a nonlinear backward theorem. The fixed Gaussian weight fails the
convolution-algebra test because

```text
exp(a|p+q|^2)/(exp(a|p|^2)exp(a|q|^2))=exp(2a p dot q)
```

is unbounded.

B183 also strengthens the contact gap to

```text
32<z_*<100,
E_ref/E_*<2^(-32),
1-E_ref/E_*>1-2^(-32).
```

The endpoint backward logarithmic enstrophy slope lies between
`-88672546/8625771` and `-9657406/977781`. Its frozen-slope time lies between
`3.11` and `3.24`, but the comparison with the linear radius is diagnostic
only.

Two invariant-family results close quantifier loopholes. A heat/shear or
Beltrami ray realizes an actual first upward contact with its actual launch
enstrophy at `z=-3/2`, but only with negative production. For a 2D3C
trajectory, the necessary `Xi_H` gate over every passive-scalar amplitude is
decided by one explicit quadratic. Replaying the B51--B52 Hilbert enclosure
then proves on the full common horizon

```text
P_b>540000000000000000000,
T_b<1000000,
E'(a,s)<0 for every finite scalar amplitude a>=0.
```

Thus B46 cannot realize the dangerous contact on that certified slab; its
all-amplitude `Xi_H` supremum is zero, approached from below. B183 neither
constructs nor excludes a forward preimage for B182 and makes no continuation,
blowup, arbitrary-data regularity, or Clay claim.

The final certificate has mathematical digest
`f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8`.
The frozen source, proof, test, and summary hashes are respectively
`7c71e771745be9f513f4aede380890d13e73cf30f00a664d94d56f2740bb1e26`,
`32c524045c4fadbe15ea05c1c3bb6b4b0d12829653d32955ee2fc8f6104ac801`,
`5ed89ff6c89e23f2f066db7820f993bfc9d2d61ad73c563fb5abdb4aceaf6d25`,
and `b1a88b728dc26c85d22ce204d1136a96ca6daf92542b5fcee9bf34421263ab97`.
The standalone verifier rehashes all six B183 artifacts and all 33 declared
dependencies, then binds the summary to the parsed certificate. The final
focused and adjacent gates passed `19` and `89` tests in `111.61` and `180.36`
seconds; Ruff, formatting, and strict mypy were clean. Three hostile audits
returned GO after earlier reviews forced repairs to the concentration claim,
frozen-slope direction, NSE Gaussian witness, and transitive provenance
closure.

### B184 excludes B182 as the first nonnegative-gap contact

The [B184 proof](proofs/b184-b182-accumulated-kinetic-first-contact-exclusion.md)
introduces a threshold-regular kinetic-fuel clock. For a smooth mean-zero
solution, let

```text
sigma=log(E/E0),
b=nu^3 E'/[gamma E0 E^2(1+sigma)],
kappa=gamma E0[H(t0)-H(t)]/(2nu^4),
Y=log(1+sigma),
```

where `t0` is the last time before a candidate first contact at which `E=E0`.
The exact energy identity gives

```text
kappa'=gamma E0 E/nu^3>0,
dY/dkappa=b.
```

This coordinate divides by neither `E'` nor `E E''-2(E')^2`, so it remains
valid through production sign changes. Before a first nonnegative-gap contact,
`F<=0` and `sigma>=0`, hence `b<=1`. Integration and Poincare yield the general
necessary condition

```text
log(1+sigma_*)
 <=kappa_*
 <=gamma E0 H(t0)/(2nu^4)
 <=gamma(E0/nu^2)^2/2.
```

At the B182 ray optimum, exact cancellation gives

```text
E_ref/nu^2=pi^4 S(V)^2/[18 E(V)^2 D(V)(1+z_*)].
```

The B182 moment enclosures and B183's certified `z_*>32` premise reduce this
to the exact rational bound

```text
E_ref/nu^2
 <6141946279742773657600000000000
  /1531093146204250943738539293717
 <5.
```

Since `gamma<1/24`, the available kinetic fuel is below `25/48<1`. But
`z_*>32` requires `log(1+z_*)>log(33)>3`. Therefore the B182 state/reference
pair cannot be the first nonnegative-gap contact of a smooth forward
trajectory launched with enstrophy `E_ref`.

This is a first-contact exclusion, not a forward-range theorem. Any B182
preimage would have to contain a strictly earlier `F=0` contact, possibly at
launch. B184 neither constructs nor excludes that trajectory and proves no
arbitrary first-contact theorem, continuation, blowup, regularity, or Clay
result.

The final certificate's mathematical digest is
`31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89`.
The frozen source, proof, test, and summary hashes are respectively
`0e9e8d09406d8f3e41aba2495be8b7c0919c9cf2d3815dd21247fa922877fde4`,
`10c2a9ff6374371d64fa2f0af7a8078078b2e937fb44eb423206ae0298898e14`,
`76476d96aaf492a5462560d691e572e8a9429cc110488b83186be798d705eb9f`,
and `7a2aee2edadc68855b3581350ab372b5f48e8cf545384f45ae1e3541981018b1`.
The standalone verifier rehashes all six B184 artifacts and twelve direct
dependencies, then invokes B183's verifier for its full 33-path closure. The
final focused and B181--B184 adjacent gates passed `15` and `81` tests; Ruff,
formatting, and strict mypy were clean. Three independent audits returned GO
after repairs to the Euler-number notation and recursive provenance boundary.

### B185 screens the B184 fuel coordinate on a genuine 3D low-mode family

The [B185 executable](src/ns_persistence/experiments/genuine_3d_accumulated_action_search.py),
[tests](tests/test_b185_genuine_3d_accumulated_action_search.py), and
[research record](research/b185-genuine-3d-kinetic-fuel-contact-search.md)
turn B184's necessary earlier-contact condition into a deterministic numerical
screen. The family is a connected, rank-three, five-triad ladder with eight
representative modes. Every launch is normalized to

```text
0.1<=E0/nu^2<U,
U=6141946279742773657600000000000
  /1531093146204250943738539293717.
```

The normalized gap `g=F/C0` is sampled globally, including when `E<E0`.
The accumulated variables `b,kappa,Y,J=Y-kappa` are evaluated separately on
nonnegative-`sigma` excursions and reset after the latest interpolated return
through `E=E0`. Negative-production detours do not stop the integration.

For 64 deterministic launches at `N=20`, `dt=5e-4`, and `T=0.02`, no sampled
global or nonnegative-`sigma` contact occurred. No trajectory returned to
`E=E0` or entered `sigma>0`. The least negative global gap was
`-14.265078659415183`, attained at launch by candidate 63, and even its best
post-launch gap gain was negative, `-0.0003429095738116672`. Four `N=26` and
half-timestep refinements agreed to roundoff, with edge enstrophy below
`8.40e-21`; a one-worker replay reproduced every candidate, refinement,
ranking, and truth payload exactly apart from the declared worker count.

This is negative low-bandwidth reconnaissance, not a finite-family no-go or a
trajectory enclosure. It cannot exclude a contact between samples, in a
higher-bandwidth family, or in the full PDE. It proves no continuation,
blowup, regularity, or Clay result. Its concrete consequence is strategic:
stop expanding this low-mode ladder and test the static
stretching-to-dissipation threshold that concentration must overcome. The
frozen horizon is only `tau=nu*T=2e-4`, and each random shape was paired with
one `rho`; the next gate must analytically optimize `rho` per shape and run a
meaningfully longer viscosity-scaled horizon.

The frozen source, test, and data hashes are respectively
`42679908ada3ad65870a6b3576e26d37d8eb4d4de189fef0c475c912ba108b66`,
`4525ab52a91752a56dce58879479b46222b6bc68f0e487575c6692258aaa7b11`,
and `bcb700f39735a9f4a38cb34ab24c688b88f25c6c32519f47cfb50ee37226d155`.
The focused and adjacent gate passed 44 tests; Ruff and strict mypy were clean.

### B186 solves the fixed-shape launch amplitude exactly

The [B186 certificate](src/ns_persistence/certification/fixed_shape_launch_gap_optimizer.py),
[tests](tests/test_b186_fixed_shape_launch_gap_optimizer.py), and
[research record](research/b186-fixed-shape-launch-gap-optimizer.md) remove
B185's one-`rho`-per-shape confounder. For a fixed oriented shape with

```text
E(cw)=c^2e,
E'(cw)=c^3s-nu c^2d,
rho=E(cw)/nu^2,
```

the launch gap and its positive-stretching optimizer are

```text
g(rho)=[s sqrt(rho)-d sqrt(e)]/[gamma e^(3/2)rho^2]-1,
rho_theta=16ed^2/(9s^2).
```

Exact `Fraction` comparisons classify `s<=0`, an attained interior maximum,
and an unattained strict-upper-boundary supremum. In particular,
`rho_theta=U` belongs to the boundary branch because the admissible domain is
`0<rho<U`. The generally irrational boundary gap is not misrepresented as a
rational; its sign is decided exactly from

```text
s^2U-e[d+gamma e U^2]^2.
```

The observational replay reconstructs both orientations of every B185 ray,
decouples amplitude from shape index, and checks direct diagnostics at
`nu=0.01` and `nu=1`. All 64 recorded binary64 coefficient tuples lie in the
strict-upper-boundary branch and have negative exact boundary sign. Candidate
24 is best, with estimated supremum `-12.522875221810313`; the largest
analytic/direct and cross-viscosity discrepancies are respectively
`2.14e-14` and `1.43e-14` after outward rounding.

The symbolic fixed-shape calculus is exact. The 64-shape conclusion remains
observational because its Fourier coefficients lack rigorous interval
enclosures. B186 is launch-only: it proves no dynamics, trajectory
reachability, contact ordering, continuation, blowup, regularity, or Clay
result.

The frozen source, test, and pilot hashes are respectively
`11ffa0318de1f89cdc18c7fa4bdb9e1f8669e68325369da87d0ba86ada19c27e`,
`c0e5b3f4d838b3c41c351fa5ac744b93f0f878a131df970ec493e32b401a370c`,
and `7d61dd24cdefdedb38b5249aaca63047e2fd379898c0301fbf81e4d7caebd664`.
The focused and adjacent B185--B186 gates passed 17 and 25 tests; Ruff,
formatting, and strict mypy were clean, and the checked-in pilot is
hash-locked, strict-validated, and rebuilt byte-identically. The final repair
also rejects coordinated gap/error and sign-provenance forgeries.

### B187 forces every smooth B182 preimage through a near-saturation portal

The [B187 proof](proofs/b187-b182-near-saturation-final-arc-portal.md),
[certificate](src/ns_persistence/certification/b182_near_saturation_portal.py),
and [research record](research/b187-b182-near-saturation-portal.md) turn
B184's unspecified earlier-contact alternative into an exact local portal.
For an assumed smooth B182 preimage, let `t0` be the last time at which
`E(t0)=E_ref`. Then `sigma>0` on `(t0,T]` and the instantaneous cubic barrier
gives `F(t0)<=0`.

If `F(t0)=0`, the contact is already `(sigma,theta)=(0,1)`. Otherwise, let
`tau` be the first later zero of `F`. On `[t0,tau]` one has exactly the local
hypotheses needed by the B184 clock: `sigma>=0` and `F<=0`. No global
first-contact premise and no division by `E'` are used. The final-arc bound is

```text
log(1+sigma(tau))
 <=gamma E_ref[H(t0)-H(tau)]/(2nu^4)
 <=gamma(E_ref/nu^2)^2/2.
```

After invoking B184's standalone verifier and inheriting its exact reference
bound, rational arithmetic gives

```text
E_ref/nu^2<U<1003/250,
pi>157/50,
gamma(E_ref/nu^2)^2/2
 <679056075/2430292804<9/32.
```

The elementary estimate
`exp(x)<=1+x+(x^2/2)/(1-x/3)` for `0<=x<3` then proves that `tau` cannot be
the B182 terminal contact and that every assumed smooth preimage has an
earlier contact satisfying

```text
F(tau)=0,
0<=sigma(tau)<1/3,
theta(tau)>64/67>19/20,
tau<T.
```

This is a necessary portal theorem, not preimage existence or exclusion. It
constructs no trajectory and proves no continuation, blowup, regularity, or
Clay result.

The mathematical digest is
`c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed`.
The frozen source, proof, test, certificate, and summary hashes are
respectively
`2d20cfcf8268293bf9880ff026e00fb0a3ce7602cdac709dab7f015fbdbbb651`,
`2acbf30521fcac08bd4afa0ffb26cc7e0cb600ca2d910957e46648bb6826a8a5`,
`233902d4a0aa7b984c3bf5c573825b91bd63304223979941a848e8e9b4010038`,
`5944000439d14318b2c7b5b400d1526a891fdf58d70e09e4771cef4d5cad1fa2`,
and `472d310666993148ff92b5d8b70c16fc45937e6c05f966b60ed0d45531458d95`.
The focused and adjacent B184--B187 gates passed 10 and 25 tests; Ruff,
formatting, strict mypy, fresh-module certificate replay, and summary replay
were clean. An independent frozen-byte hostile audit returned GO.

### B188 records a repaired two-shell portal-deficit smoke test

The [B188 scout](src/ns_persistence/experiments/portal_shell_deficit_scout.py),
[tests](tests/test_b188_portal_shell_deficit_scout.py), and
[research record](research/b188-portal-shell-deficit-scout.md) implement the
finite numerical falsification attempt proposed after B187. The corrected
portal cap is

```text
rho<(67/48)U,
```

because `rho/rho_0=exp(sigma)`; the rejected `4U/3` linearization is not used.
Each deterministic Hermitian two-shell candidate records direct diagnostics,
its B186 fixed-ray launch supremum, and

```text
Lambda=|S|/[(2^(5/4)/pi)E^(3/4)D^(3/4)].
```

The checked-in pilot contains exactly 12 baseline candidates and 12 `N=26`
refinements across shells `{1,2,4}`, `|k|^2<=6`, and `|k|^2<=12`, with
assigned `x=D/(2E)` in `[1,2.0703]`. There were no near-hit `N=32` rechecks.
The largest observed ratio was `0.001143691210856328`; the largest launch
supremum estimate was `-1.8406261371544361`. Neither falsification flag fired.

Those small values do not establish a Fourier deficit. This is one phase and
helicity draw at each of 12 two-shell points, not an optimization of the
high-dimensional shell space; it has no tail estimate and no broad negative
meaning. B189 supersedes it analytically.

The repaired report reconstructs every embedded refinement field and binds
its stage, index, grid, diagnostics, baseline row, flags, and all-measurement
extrema. A frozen hostile audit rejected nested-diagnostic, coordinated
baseline, flag-only, summary-extremum, and row-swap forgeries. Fresh serial
replay matched the checked-in report byte-for-byte; a two-worker replay
matched after normalizing only the declared worker count. The focused gate
passed 11 tests; Ruff, formatting, and strict mypy were clean.

The frozen source, test, research, evidence README, and pilot hashes are
respectively
`266a347884bea66a74f05bfac7ee6bf1345ccc1edd2f80d8d57bf1dba7e3c28f`,
`157512d3d1c51cc6c679ccd7a4bf5c449379cf0ae22d2ee7257ef182b34879d7`,
`91054872fbeec03dc244de24511d00ba140eed6c5731f873ba86dd87a82d0b5a`,
`4308b8e3701f85e4fbf64344f038eef232219e353719b4d69365405c4c2b8314`,
and `a1607d428d605b162ff70f8e3bf85adc4dff8c7bef219e71dcdcddfa7b1a7819`.
B188 proves no finite-shell bound, portal exclusion, trajectory statement,
continuation, regularity, blowup, or Clay result.

### B189 excludes every smooth B182 preimage at the centered portal

The [B189 proof](proofs/b189-b182-centered-laplacian-agmon-portal-exclusion.md),
[certificate](src/ns_persistence/certification/b182_centered_laplacian_agmon_portal_exclusion.py),
and [research record](research/b189-b182-centered-laplacian-agmon-portal-exclusion.md)
close the B187 alternative. Use the NSE convention

```text
A=-Delta,
N=-P[(u dot grad)u],
E'=S-nu D,
S=<Au,N>.
```

Energy cancellation permits the exact orthogonal centering

```text
alpha=E/H,
S=<(A-alpha)u,N>,
||(A-alpha)u||_2^2=D-2E^2/H.
```

Lu Lu--Doering's published scalar periodic Agmon estimate, followed by the
local fixed-direction extension `e=u(x)/|u(x)|`, gives no `sqrt(3)` loss and
yields

```text
Lambda=|S|/[(2^(5/4)/pi)E^(3/4)D^(3/4)],
Lambda^2<=1-(E/H)/x,
x=D/(2E).
```

The external paper is cited by DOI `10.1512/iumj.2008.57.3716`; its bytes are
not vendored, so the certificate states this premise rather than pretending to
rehash it. The centering, vector extension, normalization, and all finite
comparisons are written locally.

B187 gives `rho=E/nu^2<67201/12000<6` and `theta>19/20`. The ordinary cubic
barrier first implies

```text
x<16rho^2/pi^4<64/9.
```

Poincare then gives

```text
Lambda^4<(55/64)^2=3025/4096<19/20.
```

But exact one-variable optimization gives

```text
theta<=sup_(q>0)[4Lambda q^(3/4)-3q]=Lambda^4,
```

contradicting the B187 portal. An independent sign-barrier derivation reaches
the same conclusion without that optimization. If `E'>0`, set
`t=x/(E/H)>1` and `p=EH/nu^4`. Then

```text
p>(pi^4/16)t^3/(t-1)^2>=27pi^4/64>2187/64,
```

whereas the portal and `E/H>=1` give

```text
p<=rho^2<(67201/12000)^2<2187/64.
```

Therefore no smooth, mean-zero, unforced periodic 3D NSE preimage satisfying
the precise B182 hypothesis exists. This closes only the B182 construction's
forward-range branch. It does not exclude arbitrary trajectories, establish
arbitrary-data continuation, rule out blowup, or solve the Clay problem.

The mathematical digest is
`f9756471f74dd6c24fc19838586a5f0f19b4d43395546a97206a13b53bfc8424`.
The frozen source, proof, test, certificate, and summary hashes are
respectively
`0c3b625b9899ec667c74755951564a5b38eae9911ab115efb023f9bd1cbeb22c`,
`3c591a560b5100e95379a66cf25bb59d2a7311d9b9d4c0d3e0bdb563a9c98275`,
`9262aa7d1ac1a0581f8dafb4ed62da871e738752c0409a0acab58f6f931a83c3`,
`34478583a20e517bc3ed1f0fc6087349bdd0a818e8e70ab39e09e9e41d562cfe`,
and `241b93f4c88df3b3625d89eb0383b819941ee3e96d890704d55d968692b322f3`.
The B184--B189 adjacent gate passed 36 tests; Ruff, formatting, strict mypy,
fresh certificate replay, and fresh summary replay were clean. A frozen-byte
hostile audit independently re-derived both routes and returned GO after
coordinated dependency, sign, constant, and truth-inflation forgeries were
rejected.

### B190 optimizes the centered product and certifies strict small data

The [B190 proof](proofs/b190-centered-product-envelope-small-data.md),
[certificate](src/ns_persistence/certification/centered_product_envelope.py),
and [research record](research/b190-centered-product-envelope-small-data.md)
optimize B189's centered estimate at an arbitrary nonzero smooth state. Put

```text
p=EH/nu^4,
rho=E/nu^2,
alpha=E/H,
x=D/(2E),
X=81rho^2/(16pi^4),
delta=alpha/X=16pi^4/(81p),
q=x/X.
```

The centered Agmon estimate reduces exactly to

```text
theta<=Phi_delta(q)=4q^(1/4)sqrt(q-delta)-3q,
q>=delta.
```

Its unique maximizer is parameterized by `0<y<1`:

```text
delta=(y+2)^4(1-y)/(81y^2),
q_*=(y+2)^4/(81y^2),
M(p)=(y+2)^3(3y-2)/(27y^2),
p=16pi^4y^2/[(y+2)^4(1-y)].
```

The stationary map is strictly monotone, so `theta<=M(p)` is the full scalar
envelope of this estimate. At `y=2/3`, exact substitution gives

```text
p=27pi^4/64,
M(p)=0.
```

Therefore `E'<=0` whenever `EH/nu^4<=27pi^4/64`. The kinetic clock

```text
tau=-(1/2)log(H/H(0)),
tau'=nu E/H
```

obeys the exact coupled law

```text
dp/dtau=p[gamma p theta-2].
```

At the envelope optimizer,

```text
gamma p M(p)=2(3y-2)/[(y+2)(1-y)].
```

The comparison coefficient changes sign at
`y0=2(sqrt(2)-1)`, where exact quadratic-field arithmetic gives
`p=pi^4` and `M=16/27`. Thus `p<=pi^4` is forward invariant, and every
strict datum

```text
E(0)H(0)<pi^4nu^4
```

is driven into the no-growth region in finite kinetic time. If a finite
maximal smooth interval ended first, then the kinetic clock would remain
bounded, `H` would stay away from zero, and `E=nu^4p/H` would remain bounded,
contradicting the strong-solution continuation criterion. After entry,
`p` remains in the invariant region and `E` is nonincreasing. The zero datum
is dispatched separately. The equality endpoint is not claimed.

This is a strict small-data continuation theorem. It is not a new all-data
result. As `p` tends to infinity, `delta` tends to zero, `y` and `M(p)` tend
to one, the optimizing dissipation scale tends to infinity, and the centered
loss disappears. Hence this centered scalar comparison alone cannot produce
a uniform all-data deficit. No saturating NSE fields or blowup are constructed.

The mathematical digest is
`1bccfb3138791535a39a3bb5df1777bb475bffd470ed35019e0de77f63317615`.
Frozen source, proof, research, evidence README, certificate, summary, and
test hashes are

```text
ae9f43bd3961d6f87167338575c56b79e12db0194b3af13f624c6766372b3368
89f2164dca233cc163c2429d028740c7c260307c5f942d04848e14a3ad7267c8
991bbab46d79475c9469f61891fc1e2d1b49841daeb688bafcece765b90d5d2b
f11e11ae4e9ab85b11adc2afc65c878e6d128b2dbb0987f8427efda338e078ab
bcf065dbbf27b392db1c0597791f368ee68fa742b4b67a458ee7df050d203d5c
908fa746489acd911c21b69f0a886ce73c802dc05951df474eb6139e5f8da059
6a485b6354fdef55bf6a22d5ec9b517addbc5c5fa321fe02dece8805b909f9f2
```

The focused and adjacent B184--B190 gates passed 21 and 57 tests; Ruff,
formatting, strict mypy, fresh certificate replay, and fresh summary replay
were clean. A frozen-byte hostile audit re-derived the optimizer, thresholds,
continuation argument, B187 corollary, and high-product limit and returned GO.
The published Lu Lu--Doering Agmon inequality remains an explicit external
premise whose source bytes are not vendored. B190 proves no equality-endpoint,
unrestricted-data, blowup, or Clay result.

### B191 incompressibility depletion closes the B190 small-data endpoint

The [B191 certificate](src/ns_persistence/certification/centered_incompressibility_depletion.py)
uses a fixed-direction split at a velocity maximum. The same scalar Agmon
premise as B190, together with incompressibility of the split, proves the
nonsharp but exact uniform deficit

```text
|S| <= (49/50)(2^(5/4)/pi)E^(3/4)D^(3/4)sqrt(1-alpha/x).
```

Its generalized product envelope has no-growth and invariant thresholds

```text
EH/nu^4 <= 10546875*pi^4/23059204,
EH/nu^4 <= 6250000*pi^4/5764801,
```

respectively. The centered inequality is strict only when `x>alpha`; when
`x=alpha`, `S=0` and `theta=-3delta` lies strictly below its interior optimized
envelope. That case split moves the second equality endpoint immediately into
the strict region, so the closed second class continues globally. The constant
is not claimed sharp.

At high product the generalized envelope tends to `(49/50)^4`, while its
scalar comparison remains eventually positive. B191 is not an all-data
continuation theorem and constructs neither a saturating field nor a blowup
solution. It makes no regularity or Clay claim.

### B192 isolates a time-integrated centered-transfer route

For `L=-Delta` and `N=-P[(u dot grad)u]=P(u cross omega)`, define

```text
x=D/(2E),
V=<Lu,L^2u>/D-D/(2E),
C=2<L^2u,N>/D-<Lu,N>/E.
```

Then the exact identity

```text
d(log x)/dt=C-2nu V
```

shows what a genuinely nonlocal replacement for the exhausted scalar route
would need to control. A history estimate with coefficient strictly below two,
an initial-data term, and an energy-integrable remainder would bound `x` and
then `E`. The centered action writes `C` as the interaction between
`(L-x)u` and the nonlinear term after removing its radial component. Standard
paraproduct control loses half a derivative and does not close this estimate.

The [B192 scout](src/ns_persistence/experiments/centered_transfer_localization_scout.py)
then tests the periodized B182 Gaussian with strict `abs(k_i)<N/3`
dealiasing and direct nonlinear recomputation. At `lambda=1.5`, the
`N=32` and `N=48` centered-flux ratios are `20.25095629548931` and
`20.214614196162895`; image radii one and two agree bitwise at `N=48`.
This is numerical localization reconnaissance, not a continuum theorem or a
trajectory result.

### B193 sharpens the certified depletion factor

The [B193 certificate](src/ns_persistence/certification/sharpened_incompressibility_depletion.py)
replaces B191's `49/50` by `97/100` using exact rational comparisons. With
`k=97/100`, `d=1-k^4`, and `e=1-k^2`, the near-saturation branch has
`r<=d` and

```text
rs<=r(d-r)/(1-r)<=e^2,
e^2-r(d-r)/(1-r)=(r-e)^2/(1-r).
```

The remaining branch is strictly below `k` after rational square-root
enclosures. This improves the exact no-growth and closed-continuation
thresholds to

```text
EH/nu^4 <= 42187500*pi^4/88529281,
EH/nu^4 <= 100000000*pi^4/88529281.
```

The endpoint split remains essential: the centered inequality is globally
non-strict, while `x=alpha` lies strictly below the optimized product envelope.
The constant is certified but not claimed sharp. The high-product comparison
still points outward, so this remains a small-data theorem rather than an
all-data result.

### B194 rules out the Euclidean pointwise centered-absorption route

The [B194 certificate](src/ns_persistence/certification/euclidean_centered_transfer_no_go.py)
reconstructs B182's polynomial--Gaussian field and evaluates the next two
moments exactly:

```text
Q3=<LW,L^2W>=24430743/32768 (pi/2)^(3/2),
T =<L^2W,P(W cross curl W)>=238/243 (pi/3)^(3/2).
```

At the ray-optimal amplitude this gives

```text
R_flux=C/V=245792366147836/12159142090485>20.
```

For the critically scaled Euclidean family
`u_Lambda=nu Lambda c_theta W(Lambda x)`, `R_flux/nu` is scale invariant
while `E/(nu^2 V)` decays like `1/Lambda`. Consequently no fixed finite
`C1>=0` and `0<epsilon<2` can make

```text
C <=(2-epsilon)nu V+C1 E/nu
```

uniform on that family. This is an exact static Euclidean no-go. It does not
exclude a history estimate with an initial-data constant, and by itself it
does not transfer the obstruction to the periodic image sum or to an NSE
trajectory. It proves neither singularity nor global regularity.

### B195 transfers the static no-go to an exact periodic family

The [B195 certificate](src/ns_persistence/certification/periodic_centered_transfer_no_go.py)
adds the two missing image-tail estimates. It writes
`Q3=||curl(LW)||_2^2` as a quadratic image sum and expands `T` as the full
three-image interaction of `L^2W`, `W`, and `curl W`. Keeping all three image
indices is essential; periodizing the already multiplied Euclidean
nonlinearity would omit cross-image terms.

At every real `Lambda>=10^7`, exact order-40 Gaussian bounds put
`E,D,S,Q3,T` within one percent of their scaled Euclidean main terms. Exact
interval arithmetic then gives, for every `nu>0`,

```text
R_flux/nu
  >25871698395126722996/1631989514019511665
  >15>2.
```

Moreover, `E_star/(nu^2 V_star)<Kbar/Lambda` on the ray. Therefore every
fixed finite `C1>=0` and `0<epsilon<2` fails the periodic pointwise estimate

```text
C <=(2-epsilon)nu V+C1 E/nu
```

on all sufficiently concentrated family members. B195 is an exact periodic
static-family theorem, not a claim that an NSE trajectory visits the family.
It does not refute a selected-episode or time-integrated estimate.

### B196 follows the obstruction for a short resolved time

The [B196 scout](src/ns_persistence/experiments/centered_transfer_trajectory_scout.py)
advances the B192 state at `lambda=1.5`, `N=48`, and `nu=1` to
`t=5e-4` with strict-dealiased Cox--Matthews ETDRK2. The `dt=5e-6` and
`dt=2.5e-6` final values are

```text
R_flux:             29.07842510       29.08310707
C-2nu V:          1257.0753401      1257.1035414
integral excess:     0.4410103748      0.4410025813
x:                  52.86046731       52.85788088
```

The relative timestep differences are below `1.7e-4`, and the exact identity
defect

```text
log(x_final/x_initial)-integral(C-2nu V)
```

drops from `5.47e-5` to `1.36e-5`. However, the fine final near-cutoff
enstrophy fraction is `0.01313`. An `N=64` repeat is therefore required before
any spatial-convergence claim. B196 is finite-discretization reconnaissance,
not a trajectory-limit theorem. Its evidence model reconstructs every stored
trapezoidal recurrence, endpoint log change, and identity residual and requires
strict residual reduction; those checks were added after two hostile audit
failures caught forgeable/self-consistent evidence fields.

### The history question is an exact spectral-centroid budget

For raw Fourier coefficients let
`p_k=c_T|omega_hat_k|^2/(2E)` and `lambda_k=|k|^2`, where `c_T` is the
Parseval factor (`1` for orthonormal coefficients and the torus volume for
the raw convention). Then

```text
x=sum lambda_k p_k,
xV=sum (lambda_k-x)^2 p_k,
d(log x)/dt=C-2nu V.
```

Thus coefficient two is structural. Using `H'=-2nu E`, the B192 history
proposal is exactly equivalent to

```text
log(x(b)/x(a))+epsilon nu integral_a^b V dt
  <= C1[H(a)-H(b)]/(2nu^2).
```

Spectral Shannon entropy and Mellin curvature do not control this quantity:
explicit one- and two-shell shear solutions give the necessary counterexamples.
A possible remaining mechanism is a trajectory-selected Fisher-action bound,
but B194/B195 critical scaling rules out its uniform statewise version. This
two-time budget, with independently selected episode endpoints, is the next
falsifiable theorem gate.

### B197--B200 resolve the short trajectory through N80

The [B197 scout](src/ns_persistence/experiments/centered_transfer_spatial_refinement_scout.py)
first repeated B196 at `N=64`, with `dt=2.5e-6` and `1.25e-6`. Its temporal,
CFL, strict-mask, and one-percent edge gates passed, but the N48/N64 spatial
comparison failed the declared five-percent threshold: `R_flux` differed by
`11.7343%`, the excess by `14.8788%`, its integral by `7.1049%`, and `x` by
`3.3170%`. This proved that the temporally stable N48 derivative diagnostics
were underresolved.

The [B200 refinement](src/ns_persistence/experiments/centered_transfer_n80_refinement_scout.py)
then pinned B197 commit `511c541` and its N64 pilot and ran `N=80` at the
matched and halved timesteps `1.25e-6` and `6.25e-7`. The N80 identity
residual decreased from `4.5908155e-6` to `1.1458493e-6`. The refined N64/N80
differences were

```text
R_flux            4.7079 percent
C-2nu V           4.6264 percent
integral          1.4441 percent
E                 0.0220 percent
x                 0.6929 percent
```

and the maximum N80 outer-band enstrophy fraction was `0.04114%`. Thus the
declared N64/N80 gate passes, narrowly on the first two quantities. B200 is
checkpointed at commit `56a99de` after a full 527.70-second byte replay and an
independent hostile GO. Neither B197 nor B200 is a spatial convergence
theorem; the next numerical ladder must move to higher resolution or an
actual first doubling before making a trajectory-limit inference.

### B198 certifies the spectral Fisher toll

The [B198 certificate](src/ns_persistence/certification/spectral_fisher_action_continuation.py)
uses

```text
p_k=c_T |omega_hat_k|^2/(2E),
j_k=c_T Re(conj(omega_hat_k) dot curl(N)_hat_k)/E-(S/E)p_k.
```

The Parseval factor is load-bearing: the first packet omitted it and was
rejected. With `I_N=sum j_k^2/p_k`, exact moment and time
Cauchy--Schwarz give, for every endpoint rise `x(b)=q x(a)`,

```text
(1/nu) integral_a^b I_N/x dt >=8 log q,
x(t)<=x(0) exp(Fisher[0,t]/8).
```

Finite total Fisher action is therefore a sufficient `H1` continuation
hypothesis. Critical scaling between scaled domains leaves the toll invariant,
while normalized kinetic loss shrinks; kinetic energy alone cannot pay for a
fixed-ratio critical episode. B198 is sealed at commit `76fb2c3` and tag
`breakthrough-198-spectral-fisher-action-continuation`. It does not prove that
the Fisher action is finite for arbitrary data.

### B199 removes absolute helicity as a local cascade charge

The [B199 proof](proofs/b199-absolute-helicity-centered-action-no-go.md)
constructs an exact 3--4--5 2D3C triad. At amplitude
`a/nu=60825/2512`, its positive absolute-helicity derivative vanishes while

```text
(log x)'/nu=50902024032/962027077>0.
```

The associated trajectory is globally smooth, so both the absolute-helicity
endpoint change and its total variation are quadratic in short time while
`log x` rises linearly. No finite multiple of either quantity can pay for the
local rise. Keeping every nonlinear pair-sum output gives the exact centered
action

```text
A_c=33748603978/2179113880625.
```

The general modewise comparison

```text
I_N/x <=4E A_c
```

then implies the lower toll `(1/nu) integral E A_c dt>=2 log 2` for every
completed upward doubling. This is a lower cost, not a cumulative upper
budget. B199 is sealed at commit `3093822` and tag
`breakthrough-199-absolute-helicity-centered-action-no-go`.

### B201 exposes the exact projective square

Let

```text
phi=u/sqrt(2E),  n=N-(S/(2E))u,  m=Lu-xu,
A_c=(n,Ln)/(DE),  J=(1/nu) integral E A_c dt.
```

The [B201 certificate](src/ns_persistence/certification/projective_square_identity.py)
proves

```text
E A_c/nu
  =2 d(log x)/dt+||n-2nu m||_H1^2/(nu D),
J[a,b]=2 log(x(b)/x(a))+R[a,b],   R>=0.
```

Thus an upward factor `q` pays `J>=2 log q`, directly and without the B198
Cauchy loss, and finite total `J` conditionally continues the strong solution.
An abstract two-shell projective path attains coefficient two but is not an
NSE trajectory. An exact decaying two-shell NSE shear has `J=0` while its
positive projective speed and spectral variance cancel against decreasing
`log x`; unsigned path length cannot replace the signed identity.

The first hostile audit found that B201 named a B198/B199 comparison without
locking those dependencies. Schema v2 now defines the Fourier current and
derives `I_N/x<=4E A_c` internally; an artifact-only copied-root replay and a
second hostile audit pass. B201 is sealed at commit `04c90a7` and tag
`breakthrough-201-projective-square-identity`. It supplies no upper bound on
`J` for arbitrary trajectories.

### B202 searches the equality manifold

The [B202 proof](proofs/b202-instantaneous-residual-gap-reconnaissance.md)
identifies

```text
rho=C^2/(4 E A_c V)
```

as the squared `H1` angle between the centered nonlinearity and `(L-x)u`, so
`0<=rho<=1`. Equality with `C>0` is exactly

```text
N=beta(L-E/H)u,   beta>0.
```

Such a nondegenerate equality state has strict enstrophy production and must
use both curl chiralities; planar two-dimensional, zero-stretching, and
strictly homochiral fields cannot saturate. A hypothetical uniform
`rho<=kappa<1` would improve the upward toll to `2 log(q)/kappa`.

The deterministic 512-shape, eight-restart, 512-step search found best
`rho=0.44710800655332616`, below its declared `0.9` gate. At the tuned ray its
B201 residual/log-rise ratio is `2.473192093824564`. This is a bounded search
failure, not a universal gap. The first evidence packet omitted the B185
helper executed by its B196 replay; the repaired six-dependency copied-root
tests reject deletion and byte mutation before replay. B202 is checkpointed
at commit `e9728e2`.

### B203 adds exact energy--helicity residual constraints

For `b=C/(2V)` and `r=n-bm`, put

```text
lambda=E/H,  A=D-2E^2/H,  y=(L-lambda)u,
K=(u,omega), M=(Lu,omega), Gamma=M-lambda K,
z=omega-(K/(2H))u.
```

Euler energy and helicity orthogonality give

```text
||r||_H1^2=DE A_c(1-rho),
(r,y)=S-bA,
(r,z)=-b Gamma.
```

If `G_ij=(f_i,L^-1 f_j)` for `(f_1,f_2)=(y,z)` and
`v=(S-bA,-b Gamma)`, the [B203 certificate](src/ns_persistence/certification/euler_invariant_residual_gap.py)
proves the singular-safe bound

```text
DE A_c(1-rho)>=v^T G^+ v.
```

Therefore `S<=0` or `Gamma!=0` forces a strict, computable state-dependent
gap. Strictly homochiral multishell states have `Gamma!=0`. The exact
mixed-helicity witness has `rho=175/303` and saturates the Gram lower bound at
`512/21`; it is an algebraic witness, not an asserted NSE convolution state.
B203 is sealed at commit `ab2719a` and tag
`breakthrough-203-euler-invariant-residual-gap`. The bound can degenerate
along sequences and gives neither a uniform gap nor an upper action budget.

### B204 excludes every nontrivial finite-support equality interval

Assume the B201 equality `n=2nu m` persists on a nonempty open NSE interval.
The [B204 certificate](src/ns_persistence/certification/finite_support_equality_interval_rigidity.py)
first uses Euler energy orthogonality to obtain

```text
N=2nu(L-E/H)u,
u_t=nu(L-2E/H)u.
```

At a base time `t0`, with `v=u(t0)`, `w=exp(nu L(t-t0))v`, and
`A=(w,w)`, this integrates exactly to

```text
u(t)=[A(t0)/A(t)]w(t).
```

Fourier support, phase, and polarization are therefore fixed, while relative
shell weights run by normalized reverse heat. Substituting this representation
back into the quadratic nonlinearity and grouping equal exponential rates
gives the full, untruncated identity

```text
sum_{p+q=k, mu_p+mu_q=sigma} B_k(v_p,v_q)
 = (2nu/A0)v_k sum_{mu_k+2r=sigma}(mu_k-r)a_r.
```

It holds at occupied and absent outputs. If finite support occupies lowest and
highest shells `m<M`, the right side at a lowest occupied output contains the
nonzero rate `m+2M`, while every quadratic input rate is at most `2M`. This is
impossible. Hence a finite-support equality interval lies on one shell; the
equality equation then forces `N=0` and ordinary heat decay. The theorem does
not assert that every arbitrary single-shell field has zero nonlinearity.

For infinite support the same representation yields positive exponential
moments and the necessary shellwise helicity law `h_r=c a_r`. There is no
highest shell, however, and nearly opposite high modes can feed the missing
low-output rates. B204 is sealed at commit `83c4e7a` and tag
`breakthrough-204-finite-support-equality-interval-rigidity` after 16 focused,
57 adjacent, copied-root, static, and independent hostile checks. It proves no
instantaneous gap or infinite-support rigidity.

### B205 tests exact low-rate prefixes without truncating the PDE

For each rate cutoff `Sigma`, the
[B205 scout](src/ns_persistence/experiments/equality_interval_prefix_feasibility_scout.py)
retains every ordered Fourier coefficient equation whose exponential rate is
at most `Sigma`. All contributing input modes then lie in the stored prefix;
the unresolved infinite tail enters only through the positive scalar `A_tail`
inside `A0`. This is a necessary full-PDE prefix, not a Galerkin closure and
not a constructed tail.

After two discarded design-stage parameterizations, the frozen gauge fixes
one lowest-mode polarization coordinate, searches viscosity, and imposes
nondegenerate shell-one and shell-two mass targets. Four deterministic
18-step restarts at each cutoff gave

```text
Sigma   combined residual       maximum coefficient residual
5       4.1924544334709106e-7   6.321805248867444e-6
6       5.121699805848787e-6    8.984777141628047e-5
```

Both fail the declared `1e-7` gate, and grouped and independent dense
ordered-pair recomputations agree exactly. Both optima hit the lower viscosity
boundary `exp(-4)` and assign most mass to the unresolved tail. The result is
therefore only a bounded numerical NO-GO for this gauge, mass slice, box, and
restart budget. It does not prove that an exact prefix or infinite equality
tail is impossible.

### B206 forces superalgebraic depletion of any equality tail

Fix a lowest occupied mode `k0` on shell `m`. At every occupied shell `r>m`,
the full equality-rate equation requires a selected high--high-to--low pair.
Its geometry is

```text
|2p-k0|^2=m+4r.
```

Ordered symmetrization reduces the apparent high derivative to
`2 sqrt(m)`, while the number of admissible pairs is controlled by the
three-square representation count. The
[B206 certificate](src/ns_persistence/certification/equality_tail_depletion.py)
therefore proves a selected-pair product lower bound with coefficient

```text
2nu c_T |v_k0|/(A0 sqrt(m)).
```

Combining this recurrence with the positive exponential moment and iterating
on the geometry-controlled high inputs yields, at the same exponential
weight,

```text
a_r=O_N(r^-N exp(-2 eta r))
```

for every `N`. The abstract sequence `exp(-2 eta r-sqrt(r))` shows that the
terminal decay and shellwise-helicity conditions alone still do not force
finite support; it violates the recurrence and is not an NSE counterexample.
A direct high-output copy gives no further gain.

B206 is sealed at commit `2f45c41` and tag
`breakthrough-206-equality-tail-depletion` after 24 focused, 40 adjacent,
copied-root, exact-reconstruction, static, and proof checks. The open gate is
compatibility of the complete vector recurrence across all outputs. No
infinite-support rigidity, continuation, or all-data regularity theorem has
been proved.

### B207 finds a singular range obstruction at a multishell shear

For

```text
v0=(cos z+cos 2z)e1,
F(v,beta)=N(v)-beta(L-E/H)v,
```

let `Pi0` be the full average over `x` and `y`. The
[B207 certificate](src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py)
proves on the full PDE that

```text
Pi0 DN(v0)h=0,
g0=(L-5/2)v0!=0.
```

Consequently `g0` is outside the range of `DN(v0)`, and every `C1` solution
curve through `(v0,0)` has `beta'(0)=0`. The full derivative is not
surjective; it retains an infinite-dimensional cokernel, so a standard
implicit-function theorem does not construct a branch. In a precise local
Sobolev neighborhood, horizontal-frequency conservation also gives

```text
|beta| <= C ||(I-Pi0)(v-v0)||_(H^(s+2))^2.
```

An exact rational Fourier witness makes the projected quadratic forcing equal
to `g0`, but the same witness has `DN(v0)h!=0`; it is not a branch tangent.
B207 was first sealed at `073589a`. A later cross-packet audit required the
production CLI itself to bind the generator source, not merely an external
test. The hardened packet is commit `ec7b179`, tag
`breakthrough-207-shear-bifurcation-obstruction-v2`, after 28 focused and 90
adjacent tests and final hostile GO. It proves no nonzero branch or uniform
residual gap.

### B208 pushes the same obstruction through cubic order

The [B208 proof](proofs/b208-shear-kernel-rigidity.md) classifies the complete
linearized kernel for the specified shear. Every nonzero streamwise Fourier
block is trivial. The surviving kernel is exactly

```text
h=(H(y,z),G(z),0).
```

The proof treats both simple zeros of `f=cos z+cos 2z` and its double zero at
`z=pi`, then closes the Rayleigh equation by a weighted periodic energy
identity. Because `Pi0` is the full `x,y` average,

```text
Pi0 N(h)=0.
```

For a second-order coefficient `k`, the range equation gives
`f' k3=-G partial_y H`. Averaging before dividing by `f'` yields

```text
Pi0 B(h,k)=0
```

even at the zeros of `f'`. Therefore every `C2` branch has
`beta'(0)=beta''(0)=0`, and every `C3` branch also has `beta'''(0)=0`.
The first unexcluded Taylor equation is quartic:

```text
Pi0(N(k)+B(h,ell))=d g0.
```

B208 is sealed at commit `e5a9941` and tag
`breakthrough-208-shear-kernel-taylor-obstruction` after 22 focused and 85
adjacent tests, copied-root source-mutation rejection, root replay, and
independent mathematical GO. It is a finite-order necessary obstruction, not
an all-orders branch exclusion.

### B209 excludes every local real-analytic nonzero-beta branch

B209 replaces further Taylor expansion by the exact 2D3C invariants. For an
`x`-independent field `v=(U,q)`, the equation splits as

```text
-q dot grad U=beta(L-lambda)U,
-P2(q dot grad q)=beta(L-lambda)q.
```

Pairing the planar equation with both `q` and `Lq` shows that, when
`beta!=0` and `q!=0`,

```text
Lq=lambda q.
```

This forces only `q`, not the full field, onto one planar shell. If `q=0`,
nonzero beta instead forces `U` onto one shell. The planar spectrum consists
of sums of two integer squares; shell three is absent. Since
`lambda(v0)=5/2`, no `x`-independent nonzero-beta state can lie in the maximal
local spectral gap

```text
2<lambda<4.
```

The [B209 certificate](src/ns_persistence/certification/shear_analytic_branch_rigidity.py)
proves the nonzero-streamwise kernel theorem internally. Coefficient induction
then makes every Banach-norm real-analytic branch through `v0`
`x`-independent, so the spectral gap forces `beta` to vanish identically
near the base. For a `C-infinity` branch every streamwise jet and every beta
derivative vanishes, but a genuinely flat branch remains possible.

B209 is sealed at commit `0df178a` and tag
`breakthrough-209-analytic-shear-branch-rigidity` after production source
binding, 35 focused and 62 adjacent tests, and final hostile GO. It gives no
uniform neighborhood over growing Fourier support, no flat-smooth exclusion,
no continuation theorem, and no all-data regularity result.

### B210 isolates the shear from nonzero-beta roots in every fixed finite mode set

Fix a finite Hermitian Fourier set `K` containing the support of `v0`, and
let `J=K union (K+K)`. With

```text
H=(v,v),    D=(v,Lv),    lambda=D/H,
```

the full, untruncated eigenstate equation for a field supported in `K` is
equivalent on `H>0` to the finite real polynomial system

```text
H N_k-beta(H |k|^2-D)v_k=0    for k in K,
H N_k=0                        for nonzero k in (K+K)\K.
```

The second line retains every generated output absent from `K`; this is not a
Galerkin projection. Modes outside `J` vanish identically, and `N_0=0` by
periodic incompressibility. The cleared system has degree at most four.

If nonzero-beta roots in this fixed `K` accumulated at `(v0,0)`, the
real-algebraic curve-selection lemma would produce a real-analytic solution
arc through that point. The finite Fourier embedding makes it Banach-norm
analytic, so B209 forces beta to vanish identically and gives a contradiction.
Thus a `K`-dependent neighborhood of `(v0,0)` contains no nonzero-beta exact
root. The external premise is John Milnor, *Singular Points of Complex
Hypersurfaces*, section 3, Lemma 3.1, DOI
[`10.1515/9781400881819-004`](https://doi.org/10.1515/9781400881819-004).

It follows that any convergent sequence of finite-support nonzero-beta roots
approaching the shear must have maximum active Fourier shell tending to
infinity. B210 is sealed at commit `c383908` and tag
`breakthrough-210-finite-mode-eigenstate-isolation` after 32 focused and 117
combined B207--B210 tests, static checks, production and isolated verifier
replays, provenance attacks, primary-source inspection, and independent
hostile GO.

The radius is not uniform in `K`, and the theorem gives no lower bound on the
mass escaping to high frequency. It does not exclude an infinite-support
root or flat smooth branch, does not control a Navier--Stokes trajectory, and
does not prove global regularity. The next falsifiable gate is a quantitative
high-frequency estimate strong enough to make the fixed-mode radii uniform
or to force a nonvanishing escaping tail.

### B211 solves the horizontal gate but proves that it cannot close the escape

For `S=Pi_h v` and `r=(I-Pi_h)v`, horizontal-frequency conservation gives

```text
Pi_h N(v)=Pi_h N(r).
```

Pairing an exact stationary root with
`g0=(L-5/2)v0` first yields a quadratic bound in the nonhorizontal tail.
Compactness, the B208 kernel classification, and the exact scalar equation
then sharpen every convergent nonzero-`beta` root sequence to

```text
beta_j / ||r_j||_X^2 -> 0.
```

This is stronger than the first projection estimate, but it does not exclude
frequency escape. B211 constructs two explicit Hermitian high-frequency
pairs whose amplitudes and horizontal shear solve the complete horizontal
projection exactly while approaching `v0`. The same exact convolution
enumeration finds a nonzero output at `(N,N,-2N)`, so the construction is not
a root. Toroidal packets at the double zero of the shear also prove that the
streamwise linearization has no uniform inverse in the relevant Sobolev
scale; compactness gives the same obstruction abstractly.

B211 is sealed at commit `6ca1a2e` and tag
`breakthrough-211-horizontal-gate-escape-no-go`. Its result is an exact
projection theorem, an exact non-root family, and a superquadratic necessary
condition. It does not exclude infinite-support roots or flat smooth
branches.

### B212 selects a compensated stress estimate numerically

B212 represents each streamwise Fourier block in an orthonormal
divergence-free toroidal/poloidal basis and computes the finite-dimensional
quotient

```text
|ell Pi_h N(h)| / (||h||_L2 ||DN(v0)h||_Hs).
```

Every shifted vertical output is retained. The deterministic scan covers
`xi=1,2,4`, `eta=0,1,2,4,8,16,32`, and cutoffs through `N=128`, with the
critical `(xi,eta)=(1,0)` ladder extended to `N=512`. The `H1` lower witness
continues rising to `1.266360731`, while the `H2` witness stabilizes at
`0.310968495`. An independent physical reconstruction matches the Fourier
stress to relative error `1.84e-16`.

This is numerical reconnaissance, not a uniform estimate. It is checkpointed
at `3620a3b` and only selects the analytic target `s>3/2` pursued next.

### B213 proves the frequency-uniform compensated shear-stress estimate

Let `A=DN(v0)`, let `Pi_h h=0`, and take `s>3/2`. B213 proves

```text
|<Pi_h N(h),g0>| <= C_s ||h||_L2 ||Ah||_Hs.
```

The constant is independent of horizontal frequency, vertical cutoff, and
critical-layer width. The proof does not invert `A`. It rewrites the
phase-current term with the meromorphic multiplier

```text
p=(g0-3)/f.
```

The apparent double pole at `z=pi` cancels exactly. At each remaining simple
pole the Rayleigh residual has zero trace, so a one-dimensional Hardy estimate
closes the pairing. Horizontal-frequency factors from current, curl, and
block energy cancel exactly; the `xi=0` blocks are handled separately.

For a nearby exact stationary root, with `S=Pi_h v`, `r=(I-Pi_h)v`, and
`X=H^(s+2)`, the theorem gives

```text
|beta| <= C_s ||r||_X^2 (||S-v0||_X+||r||_X)
       <= C_s ||v-v0||_X^3.
```

B213 is sealed at commit `87c0e40` and tag
`breakthrough-213-compensated-shear-stress` after exact certificate replay,
strict static checks, adjacent tests, and independent hostile review. It is a
stationary-root estimate, not a trajectory theorem.

### B214 improves cubic tangency to a uniform qualitative supercubic modulus

Write `delta=||v-v0||_X` for an exact nearby root. Removing the exact B208
kernel from a normalized nonhorizontal perturbation and using Rellich
compactness defines a modulus `omega_s(t)->0`. A direct scalar polarization,
not an unavailable graph inverse, combines the B213 diagonal estimate with
the exact root equation to prove

```text
|beta| <= C_s delta^3 (omega_s(C_s delta)+delta^2)=o(delta^3).
```

The little-`o` is uniform over all exact roots in a shrinking ball. A hostile
review caught and removed an invalid intermediate graph-factor assumption;
the sealed proof controls the mixed term directly through its critical-root
Hardy cancellation. B211 double-zero layers show that the generic compactness
modulus cannot have a linear bound, so this argument supplies no explicit
power above three.

B214 is sealed at commit `ebd6aad` and tag
`breakthrough-214-supercubic-stationary-root-modulus`. It proves neither a
quartic estimate nor local root isolation.

### B215 shows why smooth jets alone cannot promote supercubic to quartic

B215 constructs an exact abstract polynomial model with an injective
nonclosed-range linearization. It simultaneously has flat fixed smooth
`beta` jets, isolation on every fixed finite support, a compensated diagonal
estimate, and frequency-escaping exact roots with cubic-size `beta`. The
model is not a Navier--Stokes counterexample; it proves that those logical
ingredients alone do not imply a uniform quartic bound.

On the PDE side, an exact moving-shear spectral crossing and an exact
nonconstant `beta=0` Euler family survive, while a tempting mixed high-`y`
jet fails its cubic curl equation. B215 is checkpointed at `8a85f57`. It is
consistent with B214's PDE-specific `o(delta^3)` theorem and proves no PDE
sharpness statement.

### B216 isolates two quartic gates and excludes the simplest critical packets

B216 proves the scalar weighted Hardy estimate

```text
|integral g0' u v| <= C_s ||f u||_Hs ||f v||_Hs,  s>3/2,
```

and derives exact block trace identities. A quartic stationary-root bound
would follow from two stronger estimates recorded as `(D)` and `(M)`: a
stress-square estimate for the nonkernel component and a root-compatible
mixed estimate. Neither estimate is proved.

An independent scaling analysis then eliminates the standard simple-root,
double-root, and mixed critical-layer packets as saturators: their
stress-to-double-residual ratios vanish like `eps^(2s-3)`. A hostile review
repaired the tangent-kernel channel by retaining its Wronskian contribution;
that contribution also decays. The no-go is restricted to the displayed
packet families and distinct horizontal conjugate pairs.

### B217 solves the forced planar equation but exposes the returned leakage

For a streamwise-zero planar field `q`, pairing the exact forced equation with
both `q` and `Lq` gives

```text
(Rq,(L-lambda)q)=beta ||(L-lambda)q||_2^2.
```

Near `lambda=5/2`, the missing shell `3` gives an explicit spectral gap of at
least `7/81`. B217 also constructs an exact opposite-streamwise pair whose
quadratic interaction produces the aligned planar forcing required by this
identity. That witness solves only the projected planar equation: its
streamwise equation and newly generated harmonics do not vanish. A minimal
two-harmonic internal correction leaks to the next planar shell; external
blocks can in principle cancel it, so no finite-chain impossibility is
claimed.

B216 and B217 are checkpointed together at `fc90f4d`. They replace a vague
quartic goal with explicit, falsifiable stress and leakage equations. No
quartic theorem, stationary root, or global-regularity result follows.

### B218 finds a quartic stress threat and its larger uncanceled equation

B218 chooses the opposite-streamwise blocks `(1,1)` and `(-1,1)` with exact
phases and a common even layer at the double zero `z=pi`. Their only raw
quadratic outputs are the planar blocks `(0,2)` and the streamwise blocks
`(2,0)`, plus conjugates. Applying the full Leray multipliers and solving the
forced planar equation gives two exact low-mode coefficients:

```text
stress coefficient             12/25 + 6/11 = 282/275,
returned eta=2 coefficient    -8/25 + 4/11 = 12/275.
```

Thus the projected scalar stress can have formal quartic size without the
square suppression conjectured in B216. With

```text
tau=delta, beta=delta^4, eps=delta^(1/2),
mu=delta^((5-s)/2),  3/2<s<=3,
```

the scalar ledger closes at order `delta^4`. The full equation does not: the
base-shear interaction with the induced planar response returns an
`eta=2` residual of order `delta^3`. At `s=3` it ties the original linear
residual; below `s=3` it is strictly larger. The parity-correct `eta=4`
planar leakage is only neutral, not divergent.

Every convolution coefficient, Leray multiplier, parity gain, and exponent
was independently re-derived before checkpoint. B218 is a scoped formal
threat to a naive quartic proof, not a stationary root or counterexample.

### B219 proves one cancellation no-go and maps the first leakage cascade

Adding a bounded horizontal-average shear `(U,G,0)` to the B218 pair changes
the two same-block residual multipliers to

```text
f+delta(U+G),
f+delta(U-G).
```

Exact simultaneous cancellation forces `G=0` and `U=-f/delta`, an order-one
change of the base profile. Localizing that correction near the layer makes
its `H^(s+2)` norm diverge. A weighted least-squares calculation leaves the
strict positive remainder

```text
(9/2)(I4-I2^2/I0)>0.
```

Therefore no bounded shear of this displayed form cancels the B218 input
residual.

The independent leakage calculation cancels the first `xi=2` output with a
poloidal correction `c2=(i w'/2,0,w)e^(2ix)`. Its exact curl equation is

```text
R2 w=f(w''-4w)-f''w=-g'.
```

The local layer inverse has the expected four-power loss. Seed-correction
interactions return `xi=+-1` and generate `xi=+-3`; correction self-
interaction generates a generally nonzero `xi=4` output, while its `xi=0`
part is a vertical gradient killed by Leray projection. In the quartic ledger
the streamwise amplitude ratio is

```text
rho=mu eps^(s-1/2)=delta^(9/4),
```

so that part of the cascade is power-contracting. The planar `eta=4`
correction satisfies only `nu4<=nu` across `3/2<s<=3`; it is neutral and can
be comparable under a stated low-high Wronskian nondegeneracy.

B218 and both B219 records are checkpointed at `b40d8c9` after separate
hostile audits. The global periodic determinant for the `R2` inverse, the
infinite streamwise and planar closures, and the fatal returned `eta=2`
equation remain open. No quartic theorem, root, trajectory estimate, or Clay
claim is obtained.

### B220 closes three minimal eta-two cancellation routes

The first route uses the exact B208 kernel. Write the B218 planar response as

```text
q=(Psi' cos2y, 2 Psi sin2y)
```

and add `U4=K(z)cos4y e1`. Exact cancellation of the returned `eta=2`
equation is equivalent to

```text
(Psi^2 K)'=2 f' Psi^2.
```

At the double zero this forces

```text
K(pi)=K'(pi)=0,  K''(pi)=-3,
```

so the required scalar is order one and cannot be a small stationary-root
correction. There is also a global obstruction: periodic smoothness requires
`integral_0^pi f'Psi^2=0`. After source-mass normalization, the narrow-layer
response converges in `H2` to an explicit rational-coefficient sine series.
An exact mode-80 rational sum is greater than `7/1000`, and a rigorous
`n^-3` tail estimate changes it by less than `10^-5`. The moment is therefore
strictly nonzero for all sufficiently narrow layers. This excludes the
single `eta=4` kernel correction, not coupled kernel harmonics.

The second route asks whether Fourier algebra itself protects the
`12/275` coefficient. It does not. Three reality-completed toroidal lines
produce the exact pure streamwise target

```text
N_raw(0,2)=8 alpha gamma e1.
```

Choosing `8 alpha gamma=-F_epsilon` cancels the whole returned profile while
leaving the planar `eta=2` force, and hence the `282/275` scalar-stress
channel, unchanged at that quadratic order. Exact purity, however, forces
both diagonal `(2,2)` and `(2,-2)` outputs at one half of the target
amplitude. Leray never kills these companions. A hostile audit caught and
repaired a narrower statement: raw `(2,0)` and `(0,4)` self-outputs are
killed when `gamma` is constant and survive only through nonzero vertical
modes.

For a common shrinking double-root profile, the fixed-mode efficiency is

```text
rho^(2s+4) / rho^(s+7/2)=rho^(s+1/2)->0.
```

Thus a target with natural `Y` size `delta^3` has too small a fixed mode,
while matching the exact `12/275` fixed mode creates a larger high-frequency
residual. The more general common-layer factorization also has incompatible
state-size and input-equation inequalities throughout `3/2<s<=3`.

All three B220 records are checkpointed at `27f33a8` after independent exact
convolution, rational-sum, scaling, and hostile audits. They prove that the
fatal coefficient is algebraically cancellable but not closed by the
smallest kernel or common-layer toroidal repairs. Distinct vertical profiles,
poloidal modes, larger support, and infinite coupled corrections remain open.
No root, quartic theorem, trajectory estimate, or regularity conclusion is
obtained.

### B221 replaces the finite toroidal search by three structural theorems

For a fixed horizontal toroidal block with vertical profile `u`, the exact
linearization is `Au=-i xi f u`. Two fractional Hardy divisions at the
double zero of `f`, one division at its simple zeros, and ordinary division
elsewhere prove

```text
||u||H^(s-2) <= C_s ||f u||Hs,  s>3/2.
```

Interpolating with the `H^(s+2)` state norm shows that if two arbitrary
profiles are individually `O(delta)` in `X` and their linearized residuals
are individually `O(delta^2)`, then every fixed vertical coefficient of
their product is bounded by

```text
O(delta^(3+s/2)),  3/2<s<2,
O(delta^4),        s>=2.
```

Both are `o(delta^3)`. This closes the different-width, different-center,
different-shape passive-profile loophole for any fixed finite set of
horizontal blocks. It does not apply when other interactions actively
cancel the new input-block residuals.

A separate exact pair formula for arbitrary toroidal profiles is

```text
R_pq=-i det(p,q)/(|p||q|) J(q-p) g_p g_q.
```

Full three-dimensional Leray kills a nonparallel pair exactly when
`|p|=|q|` and the profile product is vertically constant. A generic exposed
functional selects a unique nonparallel outer pair whose sum lies outside
both the input support and the `(0,+-2)` target; no other convolution can
cancel it. Hence every finite symmetric spanning packet with one common
real nonconstant vertical profile has a forbidden outer output. The
unrestricted statement is false: collinear supports, one-circle constant
profiles, and disjoint vertical supports give exact null packets. A hostile
audit repaired the load-bearing reality convention to
`g_(-k)=-conjugate(g_k)` because the chosen toroidal polarization changes
sign under `k->-k`.

Finally, for a common nonconstant vertical factor, a determinant-rank
argument classifies every finite horizontal field whose projected quadratic
output is only a pure `(0,2)e1` harmonic. Three-dimensional Leray first
forces raw closure. The only possible horizontal form is

```text
U=(u(y),c),  -(U dot grad)U=-c u'(y)e1.
```

Excluding the horizontal-zero transverse drift forces `c=0` and zero output.
Allowing it gives the unique drift-plus-shear escape; a nonzero vertical mean
and the full mean-zero phase space remove that escape.

The six B221 records are checkpointed at `2f36976` after independent Hardy,
Fourier, Leray, reality, rank, counterexample, and scope audits. They rule out
finite common-profile closure and passive distinct-profile repair, not active
same-block cancellation, poloidal modes, growing frequency/count, or infinite
support.

### B222 excludes the unique horizontal-drift escape for the B218 stress channel

B221's only common-profile algebraic escape is a real horizontal-average
transverse drift `G(z)e2` advecting a streamwise `eta=2` shear. In complex
coefficients, write the streamwise kernel as `H e^(2iy)e1` and the vertical
planar response as `Q(z)e^(2iy)`. The drift contributes exactly

```text
-2 i G H e^(2iy)e1.
```

Canceling the base term `-f'Q` requires

```text
2 i G H + f' Q=0.
```

Because `G` and `f'` are real, `Q/H` is purely imaginary. Hence
`Re(conjugate(H)Q)=0` pointwise: the drift can cancel only the phase-
quadrature component and necessarily annihilates the same `h,Q` scalar-
stress density. It cannot retain the phase-aligned `282/275` channel.

The mean-zero phase space supplies an independent obstruction. Since the
drift is constant in `x,y`, it must satisfy `G_hat(0)=0`. The existing B218
kernel is independent of `z`, so the drift interaction has zero vertical
mean, whereas the failed coefficient has the eventually nonzero
`12/275` vertical mean.

If both exact constraints are formally ignored, the correction has compatible
state size; geometry, not power counting, is the obstruction. Its first
interaction supports were mapped exactly. A hostile audit repaired one
non-load-bearing overclaim: the available planar estimate is only an upper
bound above beta scale and proves neither nonvanishing nor the need for a new
correction.

B222 is checkpointed at `0eb1f2d` after exact phase, mean, support, exponent,
and repaired-scope review. It excludes the real drift acting on the existing
B218 channel, not a larger multi-channel kernel or poloidal construction.

### B223 finds an exact full-profile Wronskian escape

B222's symplectic obstruction survives arbitrary vertical dependence. For
every transverse harmonic, if

```text
D_m=f'Q_m+i m G H_m,
```

with real `G`, then

```text
Re(conjugate(H_m)D_m)=f' Re(conjugate(H_m)Q_m).
```

Thus any collection of harmonics cancelled only by the same real drift has
zero stress density. The full horizontal-average identity is

```text
rho=<H q3>_y,
Pi_(x,y) B(H e1,q)=-rho' e1,
<-rho',g0>=<rho,g0'>.
```

The first off-diagonal channel escapes this obstruction. For planar harmonic
`p` and streamwise harmonic `r`, the exact streamwise coefficient at `p+r`
is

```text
C_(p,r)=Q_p H_r'-(r/p)Q_p' H_r.
```

Let `F` be any smooth real periodic target with nonzero vertical mean. Choose
`A,B>0` with `AB=|mean(F)|`, set `theta'=-F/(AB)`, and define

```text
H_1=A cos(theta+theta0),
Q_1=B sin(theta+theta0).
```

The phase winds once, so both coefficients are periodic, and

```text
Q_1 H_1'-Q_1' H_1=F.
```

The free `theta0` can always make the new channel's `g0` stress exactly zero.
Applied to the real B218 returned profile, this cancels the whole declared
`eta=2` coefficient while preserving the original nonzero `282/275` scalar
channel. This is a genuine algebraic escape from B222, not merely
coefficient-level cancellation.

It is not a root. The corrector opens a real aligned `eta=1` equation which a
real drift cannot cancel, a horizontal-average range equation, and mixed
shells through `eta=4`. Only the product `AB` is fixed; hostile audit removed
an invalid balanced-amplitude barrier. Rebalancing leaves the entire
`3/2<s<=3` state ledger live.

B223 is checkpointed at `9ec7e31`. The frozen proof and research hashes are

```text
e2a426cf6f099584e0b3afb5b2847bca88b7993663e1429e9c37e35a2fc286e2
2f7bf08dfe4178c4a608e43c93febd43305ec3218c705cffd7b28e1be4dcb2cf
```

No finite or infinite closure, stationary root, quartic theorem, trajectory
estimate, regularity result, or Clay claim follows.

### B224 transfers the unbalanced defect from eta one to eta three

For the existing B218 `eta=2` pair, write its real coefficients as
`H_2=h`, `Q_2=q`. Write the B223 corrector as `H_1=U`, `Q_1=W`. The exact
real mixed residuals are

```text
E_1=f'W+qU'+(1/2)q'U+2hW',
E_3=   qU'-(1/2)q'U-2hW'.
```

The cancellation terms disappear on addition:

```text
E_1+E_3=f'W+2qU'.
```

The winding-one B223 family has uniform compact-profile lower bounds for
both `||f' sin(theta)||L2` and `||cos(theta)||L2`. Since `X` dominates `L2`,
the state ball gives `A<=C delta`. The Wronskian product
`AB asymp delta^3` then gives `B>=c delta^2`. Meanwhile the B218 response
obeys

```text
||q||X<=C nu,
nu=delta^((11/2-s)/2),
nu A/B<=C delta^((7/2-s)/2)->0
```

uniformly for `3/2<s<=3`. Therefore

```text
max(||E_1||Y,||E_3||Y)>=c B>=c delta^2.
```

If the leading `eta=1` equation is cancelled, `eta=3` inherits a comparable
residual. An explicit smooth periodic profile with zero-mean Wronskian target
cancels both equations, so this is not a universal algebraic invariant. The
B218 scale and nonzero-mean winding hypotheses are load-bearing.

B224 is checkpointed at `46eb1b6`. The frozen proof and research hashes are

```text
b17e092604e74d87b9676ea37ac63e13d6454864f44a0c72a168b64ce3892d76
cfae8390b7bd5c31018997d4bd4f4dc8555d0667cad8df01e7c78b82c81fddb2
```

The result covers only the existing B218 `eta=2` channel and B223 `eta=1`
Wronskian channel. A new `eta=3` state or another source remains open.

### B225 finds a critical-root pole in the minimal odd-shell chain

The smallest response to B224 is a planar `eta=3` coefficient. In centered
coordinates, the normalized point-layer B218 response is

```text
q_0(x)=sum_(n>=1) 2n sin(nx)/[(n^2+4)(2n^2+3)].
```

Partial fractions give the closed form

```text
q_0(x)=(pi/5)[
  sinh(sqrt(3/2)(pi-x))/sinh(sqrt(3/2)pi)
 -sinh(2(pi-x))/sinh(2pi)
].
```

Its exact mean is `<f'q_0>=-3/550`. At the simple roots
`x=+-alpha`, `alpha=acos(1/4)`, monotonicity of the two hyperbolic quotients
proves `q_0(alpha)>0` and `q_0'(alpha)<0`. Parity makes
`theta0=+-pi/4` exact stress-zero phases, and for either phase at least one
of `W(alpha),W(-alpha)` is nonzero.

The first planar compensator is smooth:

```text
Q_3=-W(1-2q_0^2/B^2).
```

Its interaction with the constant `eta=2` kernel reopens `eta=1` and creates
the equal opposite `eta=5` output:

```text
T_1=(2h/3)Q_3',
T_5=-(2h/3)Q_3'.
```

At least one simple critical root satisfies

```text
Q_3'=4W q_0 q_0'/B^2 != 0.
```

Thus the sequential base inverse

```text
Q_5=(2h/(3f'))Q_3'
```

has a simple pole and is not an `X` state. More generally, with
`J_m=(2h/m)Q_m'`, the odd chain satisfies the exact discrete flux identity

```text
T_n=J_(n+2)-J_(n-2),
sum_(1<=n<=N, n odd) T_n=J_N+J_(N+2).
```

The finite-width even packet converges to `q_0` in `C1`, so the nonzero trace
and pole persist for every sufficiently narrow layer.

B225 is checkpointed at `fdc3e57`. The frozen proof and research hashes are

```text
f7f829e8538c43290cedd5e60989bbfcb3bbf1d247a85519b3d99bc9958da94d
e68674ecf49402152f3e8f9221da37a3ad8119b7ebeb02f44a79217854ee09c0
```

This no-go applies only to the minimal sequential planar odd chain.
Simultaneous streamwise kernels, trace-cancelling multichannel systems,
additional horizontal blocks, and larger or infinite closures remain open.
It is not a stationary root, quartic theorem, trajectory estimate,
regularity result, or Clay claim.

### B226 finds a fourth-order resonance in the eta-four kernel rescue

B225's `eta=5` streamwise source can be attacked without the singular planar
base inverse by adding a streamwise `eta=4` kernel coefficient `H_4`. With

```text
Q_3=-W R,  R=1-2q^2/B^2,
```

the exact cancellation equation is

```text
W H_4'-4W'H_4=(2h/3)Q_3'.
```

At a simple zero of `W`, use `w=W` and expand
`R=sum r_n w^n`, `H_4=sum c_n w^n`. The equation becomes

```text
(n-4)c_n=-(2h/3)(n+1)r_n.
```

Therefore smooth local solvability is conditional on `r_4=0`. If
`r_4!=0`, every local solution contains the forced term

```text
-(10h/3) r_4 w^4 log|w|.
```

The invariant trace and its amplitude scaling are

```text
r_4=-(1/(12B^2))[D_W^4(q^2)]_(W=0),
D_W=(W')^(-1)d/dz,
r_4=-(1/(12B^6))[partial_y^4(q^2)]_(y=0),  y=+-W/B.
```

A cutoff `w^4 log|w|` lies in `H^t` exactly when `t<9/2`. Since
`X=H^(s+2)`, a certified nonzero `r_4` would exclude this rescue only for
`s>=5/2`; it is not an `X` obstruction for `3/2<s<5/2`. Floating evaluation
of the two point-layer stress phases gives positive values approximately
`0.00247860` and `0.000245136` at `B=1`, but these are numerical
reconnaissance without interval-certified signs or finite-width persistence.
Constant `R` gives the exact smooth counterexample
`H_4=hR/6+C W^4`, so no universal resonance statement is available.

B226 is checkpointed at `798e45f`. The frozen proof and research hashes are

```text
14fa0a331a74febb153f48bbec94de58aaca21795833978ea09fb6b22ef3efce
25ba16e5d6efef6df4536f02ffe9b2a11fd06e2ddd0f28662749965ad379d791
```

The low-regularity logarithmic rescue remains open. A planar `Q_5` beta term
does not enter the streamwise `eta=5` component, but a streamwise `H_5` beta
term or other nonlinear multichannel sources can change the compatibility
condition and also remain open. This is a local conditional resonance
theorem, not a stationary root, quartic theorem, branch, trajectory,
regularity result, or Clay claim.

### B227 certifies both point-layer resonance signs

B227 replaces B226's floating `r_4` reconnaissance with directed rational
interval arithmetic. For the two exact stress-zero phases, the simple zeros
and `B=1` resonance coefficients are

```text
theta0=+pi/4:
  x in [0.22810110266, 0.22810110267]
  r_4 in [0.002478604839379260, 0.002478604855009362]

theta0=-pi/4:
  x in [0.34872505512, 0.34872505513]
  r_4 in [0.000245136166646167, 0.000245136167601065]
```

The phase derivatives are strictly negative on the displayed intervals, so
both zeros are unique there and simple. The scaling
`r_4(B)=B^(-6)r_4(1)` preserves positivity for every `B>0`.

The finite-width conclusion is profilewise. For each fixed nonzero smooth
compactly supported even B218 layer shape `rho`, local periodic convolution
gives `C4` convergence near the two roots. There is an existential
`epsilon0(rho)>0` such that both continued finite-width roots have positive
`r_4` for `0<epsilon<epsilon0(rho)`. No uniform width threshold over the
whole admissible profile class is claimed.

B227 is checkpointed at `4a4ec4f`. By itself it certifies the B226 local
trace; it does not close other shells or a larger simultaneous system.

### B229 removes the low-s logarithm from the minimal exact-root closure

B229 supplies the root-level regularity correction to B226/B227. If

```text
N(v)=beta(L-lambda(v))v,
beta!=0,
v in H^(s+2),  s>3/2,
```

then `N(v) in H^(s+1)`, periodic ellipticity gives `v in H^(s+3)`, and
iteration gives `v in C-infinity`. The constants need not be uniform as
`beta` tends to zero.

Consequently the B227 positive trace excludes the minimal `Q3/H4` rescue for
every `s>3/2`, even though the isolated `W^4 log|W|` term belongs to
`H^(s+2)` below `s=5/2`. This conclusion is conditional on the displayed
`Q3/H4` terms being the complete streamwise `eta=5` equation. A streamwise
`H5`, another nonlinear `eta=5` source, or a simultaneous closure changes
the equation.

B229 is checkpointed at `f63295a`. It is a smooth-bootstrap corollary for
nonzero-beta exact roots in the minimal ansatz, not an isolation theorem or
a statement about trajectories.

### B228 restores H5 and regularizes the local scalar resonance

B228 adds the missing streamwise `eta=5` coefficient `J=H5` alongside
`K=H4`. The beta-complete scalar equation is

```text
W K'-4W'K-(2h/3)Q_3'+beta[-J''+(25-lambda)J]=0.
```

For `beta!=0` and `lambda<25`, the direct choice `K=0` is a smooth periodic
escape, but the fixed-profile lower bound `||Q_3'||Hs>=kappa B` gives

```text
||J||H^(s+2) >= c |h| B/|beta| >= c delta^(-1),
```

so direct inversion is far outside the `O(delta)` state ball.

The cheaper repair uses the exact normalized coordinate
`y=sigma W/B` at one simple zero. With

```text
tilde_r_4=(1/4!) partial_y^4 R(0)=B^4 r_4,
c_y=-(10h/3)tilde_r_4
   =(5h q_low^2/(18B^2)) partial_y^4(bar(q)^2)(0),
```

the divided resonant operator is exactly `y partial_y-4`. Cut off the full
`c_y y^4 log|y|` term at width `ell=sqrt(|beta|)` and assign only its smooth
localized defect to `H5`. Returning to the original equation multiplies the
defect by `W'=sigma B y'`, so

```text
||H5_ell||H^(s+2)
  <= C B |c_y| |beta|^(-1) ell^(9/2-s).
```

On the B218 ledger, `q_low asymp delta^3`, `|c_y|<=C delta^3`, and
`B<=C delta<1`. The constructed `H4` cost is

```text
O(delta^3),                         3/2<s<5/2,
O(delta^3 sqrt(log(1/delta))),      s=5/2,
O(delta^(8-2s)),                    5/2<s<=3.
```

The `H5` cost has the additional factor `B`, so the same displayed bounds
are safe for the pair. This is an upper construction on one chosen local
chart. It does not construct a periodic `H4` across all zeros or settle
global monodromy.

The smallest simultaneous adjacent system is

```text
W K'+4W'K+qJ'+(5/2)q'J=0,
W K'-4W'K-(2h/3)Q_3'+beta[-J''+(25-lambda)J]=0,
qK'-2q'K+WJ'-5W'J=0.
```

At a simple `W` zero, put `p=W'`, `p2=W''`, `a=q`, `b=q'`, and `c2=q''`.
The exact necessary trace is

```text
(-4p-beta A_K)K+beta(25-lambda-A_J)J=(2h/3)Q_3',
A_K=4(pb-a p2)/a^2,
A_J=[-25p^2+(35/4)b^2-(5/2)a c2]/a^2.
```

Generically this is one affine line of point traces, not a local point
obstruction. Interval compatibility of the first-order `eta=3,6` flow is
still open, as are the generated `eta=1,2,4,7,8` equations and the beta
equation for `H4` at `eta=4`.

B228 is checkpointed at `bdd7218`. The logical order is B227 certification,
B229's minimal-root smoothness boundary, then B228's larger beta-complete
escape. None constructs a stationary root, controls a trajectory, proves a
regularity theorem, or makes a Clay claim.

### B230 excludes the canonical local H4/H5 source span

B230 converts B228's interval-solvability question into an exact
differential-observability test. With

```text
S=W/B, Q=q/B, Y=(H4,H5)^T,
A=[[S,Q],[Q,S]],
C=[[4S',(5/2)Q'],[-2Q',-5S']],
```

the adjacent `eta=3,6` equations are `A Y'+C Y=0`. Where
`S^2-Q^2!=0`, put `M=-A^(-1)C`. The normalized `eta=5` equation is one
scalar row `L0 Y=hF`, and differentiation along `Y'=M Y` gives

```text
L_(n+1)=L_n'+L_n M.
```

For the exact canonical point

```text
delta=1/100, B=delta^2, q_low=delta^3,
beta=delta^4, lambda=5/2, h!=0,
```

directed rational intervals certify that the augmented determinant with
columns `(H4,H5,F)` is

```text
theta0=+pi/4:
  D in [-1.115973671809223e26,-1.115973662064855e26]
theta0=-pi/4:
  D in [-2.593367076796474e27,-2.593367062193080e27].
```

The physical determinant is `h B^3 D`. Both intervals exclude zero, and
the adjacent derivative determinant is strictly negative across each whole
certified root bracket. Therefore no smooth local pair `(H4,H5)` solves the
displayed simultaneous `eta=3,5,6` system near either root at this parameter
point.

Strict nonvanishing persists in an unspecified open neighborhood of the
normalized parameter triple. Because only fourth `z`-jets enter, B227's
local `C4` convergence also gives profilewise persistence for every fixed
sufficiently narrow admissible B218 layer. No numerical parameter box or
uniform width threshold is claimed.

B230 is checkpointed at `2b7e5bf`. Its mathematical payload digest is
`08a9b184e61e9fba61b58413e3318010a1987a12772a864bfdc79a643d488158`.
It closes only the local two-response source-span test. The other generated
shells, global periodicity and monodromy, stationary-root isolation,
trajectories, Navier--Stokes regularity, and the Clay problem remain open.

### B231 identifies the first exact defeater of the B230 annihilator

The signed maximal minors of B230's rows give the exact scalar annihilator

```text
T12 f-T02 f'+T01 f''=0,
Tij=det(Li,Lj),
```

for both fundamental responses. Applied to the source, its left side is
exactly B230's nonzero augmented determinant. This is a local
differential-observability certificate, not a global Fredholm theorem.

Admitting the single streamwise coefficient `P=H3` changes the simultaneous
subsystem to

```text
W K'+4W'K+qJ'+(5/2)q'J+beta D3 P=0,
W K'-4W'K-(2h/3)Q3'+qP'-(3/2)q'P+beta D5 J=0,
qK'-2q'K+WJ'-5W'J+Q3P'-Q3'P=0.
```

For the state `(K,J,J',P,P')`, the coefficient matrix of
`(K',J'',P'')` at a B227 zero is `diag(q,-beta,-beta)`. Its determinant is
`q beta^2!=0`. Therefore the enlarged `eta=3,5,6` subsystem is a regular
five-dimensional affine local IVP and has a unique smooth local solution for
every initial trace. No `H6` is needed to defeat B230's two-response
compatibility condition.

B231 is checkpointed at `3eaafb9`. This local escape contains
`beta^(-1)` costs and supplies no uniform `X` bound. It also opens the
`eta=0,1,2,4` equations. It is not a periodic closure, stationary root,
trajectory theorem, regularity proof, or Clay solution.

### B232 rules out universal nonconstant diagonal shell telescopes

The complete `xi=0` streamwise cascade is planar transport
`A_qH=q dot grad H`. Its block from shell `n` to `n+p` is

```text
Q_p partial_z-(n/p)Q_p'.
```

For a real self-adjoint diagonal multiplier `W=diag(w_n)`, universal
vanishing of `Re<W H,A_q H>` is equivalent to `[W,A_q]=0`. Each active
planar harmonic forces `w_(n+p)=w_n`; the active `p=1` channel therefore
forces every weight to be constant. No nonconstant Sobolev, polynomial,
exponential, or alternating diagonal weight universally telescopes this
cascade.

The surviving constant weight gives ordinary `L2` energy. Its finite-shell
remainder is the exact boundary flux

```text
Phi_N=Re<P_N H,A_q(I-P_N)H>,
```

which tends to zero under the current Sobolev decay. For a homogeneous
streamwise equation the beta term yields only the Rayleigh quotient for
`lambda`; for the source-driven returned block, the external source pairing
remains and must be controlled separately.

B232 also identifies why B225's linear shell telescope is exceptional. A
variable streamwise coefficient adds the non-telescoping term
`H_r'(Q_(n-r)+Q_(n+r))`; its cancellation condition is incompatible with
the difference-flux condition except for zero connected weights. A
profile-dependent linear weight is exactly a solution of the full periodic
adjoint PDE, not a shell recurrence.

B232 is checkpointed at `6df83cc`. It rules out one broad shell-weight idea,
not the periodic adjoint/resolvent route, a stationary root, trajectory
control, regularity, or a Clay conclusion.

### B233 reduces the full periodic adjoint to an exact eight-mode core

For a frozen smooth real periodic divergence-free planar profile, the forward
streamwise operator and its Fredholm adjoint are

```text
P_beta=A_q+beta(-Delta-lambda),
L_beta=-A_q+beta(-Delta-lambda).
```

At `lambda=5/2`, project onto the eight signed modes with
`0<|k|^2<5/2`. Every complementary mode has Laplace eigenvalue at least four,
so the compressed infinite tail

```text
B=Q L_beta Q
```

has exact accretivity `3 beta/2` and

```text
||B^-1|| <= 2/(3 beta).
```

With `M=P L_beta P` and `K=Q A_q P`, the exact finite Feshbach operator is

```text
F=M+K* B^-1 K.
```

Its kernel is isomorphic to the full adjoint kernel, and it is invertible
exactly when the full adjoint is invertible. For a finite-rank tail response
`Y_N`, define

```text
E_N=K-B Y_N,
F_N=M+K*Y_N.
```

Then the full infinite-dimensional defect obeys

```text
||F-F_N|| <= ||K|| ||E_N||/(beta gamma),
gamma=3/2.
```

Thus a directed singular-value lower bound for `F_N` exceeding this defect is
a complete zero-resolvent certificate. A nonzero finite determinant alone is
not.

The physical real low space has dimension eight, split into five cosine and
three sine dimensions; the cosine block includes the `y`-mean shell. At the
canonical scaling, advection begins at `delta^2` while ellipticity begins at
`delta^4`, so an unsigned beta-dominant Neumann series is not available.

Both hostile reviews ultimately returned `GO` after three fail-closed repairs:
the Fredholm pairing was encoded as a solvability condition rather than an
unconditional implication, zero canonical scaling was rejected, and the
real/smooth/periodic/reflection hypotheses were frozen in the payload. The
mathematical digest is
`e74d797a5726f39e584e6167a7178cb1015a9ee9c796142faed450d559b09957`.

B233 does not select the smooth finite-width layer or provide its global
Fourier tails, so it does not decide the current adjoint kernel or external
source pairing. The next explicit gate is a periodic heat-kernel layer with
multiplier `exp(-t n^2)`, followed by a signed Feshbach reconnaissance and, if
the margin is favorable, directed tail certification. No planar closure,
stationary root, trajectory, regularity theorem, or Clay conclusion follows.

### B234 instantiates the adjoint gate and finds cutoff instability

B234 selects the explicit entire periodic profile

```text
q_t(x)=sum_(n>=1) 2n exp(-t n^2)
       /[(n^2+4)(2n^2+3)] sin(nx),
t=1/100.
```

Its winding mass is exactly

```text
M_t=exp(-4t)/22-exp(-t)/25>0,
```

because `exp(3/100)<100/97<25/22`. Thus the normalized phase has exact
mean winding `-1`. Gaussian decay and complex-strip estimates give explicit
exponential majorants for every vertical Fourier coefficient of the three
profile components.

This is a widened analytic ansatz, not the compact B218 layer. At width
`epsilon=1/10`, every compact normalized B218 layer has first multiplier at
least `199/200`, while the heat multiplier is below `100/101`. B227's compact
layer persistence theorem is therefore not applied.

The binary64 scout assembles B233's signed adjoint matrix on full complex
mean-zero rectangles. Doubling the vertical sampling grid from 2048 to 4096
changes the initial Feshbach matrices by at most `1.2e-13` relatively, but the
cutoff ladder is unstable. The smallest Feshbach singular values are

```text
(3,16)  3.885206742e-10
(4,24)  6.189583189e-8
(5,32)  4.993887366e-9
(6,40)  8.985714081e-8
(7,48)  2.697385284e-9
(8,56)  5.283679369e-8
(9,64)  1.226220935e-9.
```

The late odd rectangles `(5,32)`, `(7,48)`, `(9,64)` also have decreasing
near-null response boundary fractions `0.105917`, `0.0270417`, `0.00926405`.
However, `(3,16)` breaks monotonicity of the complete odd sequence, both
rectangle dimensions were co-varied, and boundary energy is not the exterior
residual in B233's theorem. No parity or adjoint-kernel conclusion follows.

Two hostile reviews initially returned `REVISE`. The mathematical repair
removed the false parity/monotonicity interpretation. The implementation
repair separated the aggregate response from the actual smallest-right-
singular-vector response, added independent signed-entry, mode-order, and
Schur-sign tests, and replayed all three reports completely. Both rereviews
returned `GO`. Thirteen B234 tests passed in 215.13 seconds; Ruff, formatting,
strict mypy, repository scanners, and `git diff --check` were clean on the
B234 surface.

The next falsifiable gate separates `Ny` and `Nz`, reconstructs the near-null
vector in exact reflection blocks, and computes the full first-omitted-shell
and analytic vertical-tail residual. B234 proves no adjoint kernel, source
incompatibility, planar closure, stationary root, trajectory control,
Navier--Stokes regularity, or Clay solution.

### B235 computes the actual near-null exterior residual

B235 fixes the quantity omitted by B234. For finite high projection `R_N`,

```text
Z_N=(R_N L R_N)^(-1) R_N L P,
F_N=P L P-P L R_N Z_N,
u_N=x_N-Z_N x_N.
```

The minus sign cancels the finite high equation. For a unit smallest right
singular vector `x_N`, the exact residual identity is

```text
||L u_N||2^2
=||F_N x_N||2^2
 +||T_N(L_QP-L_QQ Z_N)x_N||2^2,
```

plus the measured numerical solve term. Horizontal bandwidth three restricts
the omitted horizontal action to exactly three shells. The infinite vertical
tail remains a separate analytic-enclosure problem.

The binary64 scout separates the cutoffs: `Ny=5,...,9` at fixed `Nz=64`, and
`Nz=32,40,48,56,64` at fixed `Ny=9`. The finite singular values are between
`1e-9` and `1e-8`, but the normalized FFT-resolved residuals are between
`2.13e-4` and `3.27e-4`. Exterior/interior ratios range from `4.80e3` to
`2.07e5`. The tested finite vectors are therefore exterior-residual dominated,
not full-operator near-kernel certificates at these cutoffs.

The vertical sweep approaches a plateau. The first and third outgoing
horizontal shells dominate. The odd fixed-`Nz` subsequence still decreases:

```text
Ny=5  3.272e-4
Ny=7  2.601e-4
Ny=9  2.129e-4.
```

Three points do not prove a vanishing sequence or a positive floor. The next
reconnaissance is restricted to the odd block at `Ny=11,13`, followed by grid
8192 only if the trend survives.

B235 also records the missing cross factor in B233's invertibility gate. At
`(9,64)`, the FFT-resolved values give

```text
||K||                         3.1861e-3
||E_N||                       1.8984e-2
||K||||E_N||/[beta*(3/2)]     4.0324e3
sigma_min(F_N)                1.2262e-9
proxy/margin                  3.29e12.
```

Thus the direct invertibility certificate is not numerically plausible on
these cutoffs. These are nondirected FFT-grid values, not proof bounds.

Independent reviews caught and repaired three numerical overstatements, two
design-contract mismatches, seven incomplete validator annotations, and an
underconstrained coefficient schema. Final rereviews returned `GO`; 10 focused
tests passed in both root and independent replays. Ruff, formatting, strict
mypy, scanners, and `git diff --check` are clean on B235.

B235 decides neither invertibility nor a kernel. It proves no source
incompatibility, planar closure, stationary root, trajectory control,
Navier--Stokes regularity, or Clay solution.

### B236 extends the coherent odd residual trend to Ny=13

B236 tests the only numerical pattern left live by B235. It holds `Nz=64`,
assembles `(13,64)` once, and principal-slices the odd-reflection rows at
`Ny=9,11,13`. The full 4096-grid normalized residuals are

```text
Ny=9   2.1291133888e-4
Ny=11  1.7962486693e-4
Ny=13  1.5591218773e-4.
```

The new ratios are `0.8436604` and `0.8679878`. The absolute overlaps of the
successive eight-dimensional low vectors are `0.9999195860` and
`0.9999973532`; the nonadjacent overlap is `0.9999080089`. Thus the decreasing
residual remains attached to one coherent low direction on the tested rows.

The improvement is horizontal. The horizontal exterior residual decreases
from `2.0847e-4` to `1.4857e-4`, while the vertical collar stays near
`4e-5` and rises slightly to `4.7294e-5`. The finite Feshbach singular value
also increases to `8.5339e-9`; only the exterior-dominated full residual
improves. Fixed `Nz=64` is now the limiting numerical direction.

The `(9,64)` row exactly reproduces sealed B235 output. Both hostile reviews
returned `GO` after one wording repair and completion of the run findings.
Four B236 tests and the 14-test adjacent B235+B236 suite pass; Ruff, formatting,
strict mypy, scanners, and `git diff --check` are clean on B236.

The next falsifiable gate is the same three rows on a vertical grid of 8192,
not another horizontal extension. B236 has only finite binary64 values and no
outward analytic tail. It proves no kernel, source incompatibility, stationary
root, trajectory control, Navier--Stokes regularity, or Clay solution.

### B237 rules out 4096-grid sensitivity on the tested rows

B237 repeats B236's `Ny=9,11,13`, `Nz=64` candidates on an 8192-point vertical
grid. Before execution, it froze `1e-8` pass thresholds for total and vertical
residual changes, low/high overlap defects, and newly resolved energy.

The largest relative changes are

```text
total residual       3.67e-13
vertical residual    4.19e-12
low/high overlap     within 1.12e-15 of one.
```

The exact signed frequencies added by grid doubling are

```text
-4096,...,-2049 and 2048,...,4095.
```

Their residual energy fraction is only `6.78e-25` through `7.60e-25`. Shared
profile coefficients agree within `6.25e-16` relatively. All three odd rows
and their decreasing totals are stable far inside the frozen thresholds.

B235's strict 4096 configuration remains unchanged. A read-only five-property
protocol exposes only its residual kernel to B237; a raw B235 configuration
changed to 8192 is still rejected, and all sealed B235/B236 replays pass.

Both hostile reviews returned final `GO` after completing the run findings and
correcting one prose order-of-magnitude statement. Six B237 tests and the
20-test adjacent B235--B237 suite pass; Ruff, formatting, strict mypy, scanners,
and `git diff --check` are clean.

B237 removes sampling-grid sensitivity as an explanation for these finite
values. It does not bound the Fourier complement beyond grid 8192 or prove an
infinite cutoff limit. The next gate separates `Nz` at `Ny=13`; no kernel,
source, root, trajectory, regularity, or Clay conclusion follows.

### B238 lowers the vertical collar but exposes a horizontal rebound

B238 holds `Ny=13`, uses grid 8192, and increases
`Nz=64,80,96,112,128`. The vertical exterior residual decreases monotonically

```text
4.7294e-5, 3.7444e-5, 3.1892e-5, 2.2193e-5, 1.3637e-5.
```

The final vertical ratio is `0.28835`. Candidate coherence remains strong:
low overlaps exceed `0.99957`, nested full overlaps exceed `0.99922`, and
newly admitted shell energy is below `1.10e-5`.

The horizontal exterior simultaneously increases. Total residuals are

```text
1.559122e-4, 1.547048e-4, 1.545984e-4, 1.540136e-4, 1.557772e-4.
```

The minimum occurs at `Nz=112`; the last step rebounds by `1.145%`. The final
total is only `0.0866%` below baseline. The predeclared B238 gate passes, but
vertical refinement alone does not give a decreasing total sequence.

B238 assembles `(13,128)` once and directly reuses its 734 MiB maximum matrix.
The `(13,64)` row is bound to sealed B237 by frozen payload and row digests.
Both hostile reviews returned final `GO` after four fail-closed repairs. Six
B238 tests and the 26-test adjacent B235--B238 suite pass; static, typing,
scanner, and diff gates are clean.

The next finite gate alternates directions by increasing `Ny` at fixed
`Nz=128`. An outward analytic profile-tail enclosure is also feasible, with a
direct Gaussian specialization only for `Q2`; nonlinear `Q1,Q3` need strip or
convolution majorants. B238 proves no joint limit, kernel, source, root,
trajectory, regularity result, or Clay solution.

### B239 proves the unseen analytic vertical tail is below 1e-152

B239 converts B234's strip majorants into an exact rational theorem without a
transcendental interval library. For the infinite analytic heat profile and
every nonzero input supported in |n|<=13, |m|<=128,

~~~text
||1_{s>=4096 or s<=-4097} L_beta u||2 / ||u||2
    < 5773 / 10^156
    < 1 / 10^152.
~~~

The signed NumPy grid is asymmetric. The first positive omitted profile shift
is 3968; the first negative absolute shift is 3969. Both are retained in the
exact geometric moments. Coarse rational bounds

~~~text
M_t > 1/250, Q_rho < 1/4, F_rho < 31/10, C_rho < 20
~~~

already close the theorem by more than 148 orders of magnitude relative to
the B238 residual scale. The result applies to every vector in the support
rectangle, so no B238 binary64 candidate coefficient is a premise.

The operator boundary matters. B238 constructs its response with a 96-term
profile sampled in binary64 and acted on by a cyclic DFT. B239 certifies the
outside-grid action of the infinite analytic profile. It does not enclose the
retained-grid difference among those operators and therefore does not turn
the B238 residual into a full analytic residual certificate.

The hostile review returned GO. Ten focused tests and the 63-test adjacent
B233--B239 suite pass. Repository Ruff lint and strict mypy pass; focused
B239 formatting is clean; both deterministic scanners have zero B239
findings. The current Ruff reports 40 unrelated historical files it would
reformat, and B239 leaves them untouched.

The next proof gate is a directed retained-grid operator comparison. The next
finite reconnaissance gate remains a horizontal extension at Nz=128. B239
proves no cofinal sequence, adjoint kernel, source incompatibility, stationary
root, trajectory control, global regularity, or Clay solution.

### B240 restores horizontal decay on the coherent odd branch

B240 holds `Nz=128` and extends the same odd reflection branch through
`Ny=(13,15,17)`. Its pilot-informed frozen gate passes. The normalized total
residual falls

~~~text
1.5577719246e-4
1.3689438486e-4
1.2210010015e-4.
~~~

Relative to the sealed B238 `(13,128)` row, the final horizontal and total
ratios are 0.776741 and 0.783812. The vertical collar ratio is 1.429398, so
the improvement is not uniform in direction: horizontal leakage falls while
vertical leakage rises. Both consecutive horizontal and total ratios remain
below the frozen 0.95 limit, the odd candidate stays phase-coherent, and the
selected singular gap remains above 11.84.

The maximum `(17,128)` matrix is assembled once; the two smaller problems are
principal slices. A fresh independent replay matched the persisted report
SHA-256
`1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc`.
Seventeen focused B239--B240 tests and the 23-test adjacent B238--B240 suite
pass; Ruff lint, focused formatting, strict mypy, both deterministic scanners,
and the diff gate are clean.

B239's exact rational tail formula is recomputed at `Ny=17` and remains below
`1e-152`, so all three B240 supports retain the exact infinite-analytic
outside-grid theorem. It still does not enclose the retained-grid difference
between the sampled 96-term cyclic DFT action and the infinite analytic
operator.

The next alternating finite gate holds `Ny=17` and increases `Nz` to test
whether the enlarged vertical collar falls without returning the total. The
parallel proof gate is the retained-grid operator comparison. B240 establishes
neither a cofinal limit nor a kernel, source obstruction, stationary root,
trajectory estimate, regularity theorem, or Clay solution.

### B241 falsifies the naïve monotone alternating ladder

B241 holds `Ny=17` and freezes the equal-step schedule
`Nz=(128,160,192,224)`. Every row remains on the reliable odd branch, but the
normalized total residual sequence is

~~~text
1.2210010015e-4
1.2078146190e-4
1.1932236240e-4
1.2036224270e-4.
~~~

The last step rebounds by 0.8715%. The final vertical ratio is 0.762678, but
horizontal leakage returns and the final total ratio is only 0.985767,
missing the frozen 0.98 endpoint gate. The last low/high/full overlaps remain
0.999925, 0.999284, and 0.999843; the in-block gap is 14.59 and the
opposite-parity minimum ratio is 16.85. This is a coherent finite-window
rebound, not an obvious reflection-branch switch.

The schedule was chosen after reconnaissance and frozen before canonical
replay. It is deliberately recorded as
`FINITE_VERTICAL_EXTENSION_FALSIFIED`. Selecting the decreasing sparse prefix
through `Nz=192` would hide both this reversal and the earlier step-16
rebound. B241 therefore ends the alternating-rectangle route as positive
evidence until an actual envelope or compactness theorem exists.

B239's exact tail formula is repaired to derive its signed omitted shifts from
the actual vertical support. At `(Ny,Nz)=(17,224)`, the starts are 3872 and
3873 and exact rational arithmetic proves the infinite analytic outside-grid
action is below `1e-148`. The retained-grid sampled-to-analytic difference
remains open.

The canonical report SHA-256 is
`0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f`.
Twenty focused tests and the 26-test adjacent B239--B241 suite pass;
repository lint, focused formatting, strict typing, both deterministic
scanners, and the diff gate are clean. The active proof target is now the
retained-grid coefficient enclosure. B241 proves no full analytic residual,
cofinal sequence, kernel, source obstruction, stationary root, trajectory
bound, regularity theorem, or Clay solution.

### B242 closes the retained analytic-to-cyclic operator bridge

B242 replaces the remaining profile-comparison assumption with directed
arithmetic. For every vector supported in `|n|<=17, |m|<=224`, it proves

~~~text
||P_G L_infinity - C_bin|| / ||u||
    < 4.297597233539493e-12
    < 1e-8.
~~~

Here `C_bin` is an exact algebraic cyclic operator: the sealed B234 binary64
profile coefficients and `beta` are interpreted as exact dyadic inputs, while
transport multipliers and operator action are exact. It is not B241's
floating-point matrix assembly or FFT action.

The dominant `4.297597213539492e-12` term comes from an outward fixed-point
8192-point FFT at integer scale `1e30`. Exact rational secondary terms bound
infinite-to-96 heat truncation by `2.646691e-41`, wrapped cyclic alias by
`2.227805e-148`, and the binary `beta` discrepancy by `1.055805e-20`.
The convolution census covers all 8,640 physical shifts in `[-4320,4319]`;
448 cyclic representatives near Nyquist are deliberately counted twice.
The `+4096` endpoint maps to `-4096`, and the wrapped derivative multiplier
retains its mandatory 8192 correction.

The canonical payload SHA-256 is
`2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5`;
the report SHA-256 is
`ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7`.
Ten focused tests pass, including exact artifact replay, a normalized FFT
sentinel, the 8,640-shift multiplicity census, and co-tampering rejection.
The 36-test adjacent suite, repository Ruff, strict mypy, focused formatting,
and both deterministic scanners pass with zero B242 findings. Two independent
final hostile rereviews return `GO`.

Together with B239, B242 shows that analytic truncation, sampling alias, and
stored profile coefficients are not the source of B241's `1.2036e-4`
residual: the bridge is smaller by more than 28 million. The remaining gate is
a directed replay of the sealed candidate action and norm, including
multiplier and complex-accumulation rounding. B242 proves no full analytic
candidate residual, vanishing sequence, kernel, source obstruction,
stationary root, trajectory bound, regularity theorem, or Clay solution.

### B243 certifies that the sealed candidate is not a kernel vector

B243 removes the last binary64 arithmetic premise from B241's final residual.
For the unique sealed `Ny=17, Nz=224` candidate interpreted as an exact dyadic
vector, directed fixed-point arithmetic proves

~~~text
1.2036223840735629500950779166e-4
<= ||L_infinity u_*|| / ||u_*||
<= 1.20362247002550763808e-4.
~~~

The candidate has 15,714 coefficients, 15,266 nonzero entries, and exact norm
between `1.071061433440496667163143` and
`1.071061433440496667163144`. The action replay performs 117 directed
8192-point transforms and hashes all 335,872 output intervals, including the
preprojection mean. Its cyclic normalized-residual width is only `1.719e-21`.

Exact lower and upper squared energies reconstruct the interior/horizontal/
vertical partition, all three outgoing horizontal shells, and the inherited
Nyquist edge. B242 expands the retained interval by
`4.297597233539493e-12`; B239's orthogonal outside-grid tail is below
`1e-148`. The final lower endpoint remains strictly above `1e-4`.

The canonical payload SHA-256 is
`c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8`;
the report SHA-256 is
`f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9`.
Nine focused tests and the 45-test adjacent B239--B243 suite pass, including
exact replay, independent FFT and schoolbook transport sentinels, partition
identities, and co-tampering rejection. Repository Ruff, strict mypy, focused
formatting, both scanners, and the diff gate are clean for B243. Two
independent production reviews return final `GO` after documentation-truth
repairs; exact details are recorded in the B243 findings and hostile review.

This proves that one exact candidate is not an adjoint-kernel vector. It does
not provide a uniform lower bound over other vectors, prove kernel absence,
construct a cofinal sequence, produce a stationary root, control a
trajectory, establish Navier--Stokes regularity, or solve the Clay problem.

### B244 proves a dual-weighted theorem but falsifies the sealed preflight

B244 replaces B233's one-sided Schur error with a primal-dual identity. For
full primal and adjoint-high-block residual operators `R` and `R_dagger`, the
corrected finite operator satisfies exactly

~~~text
F - F_pd = R_dagger^* B^-1 R.
~~~

Besides the global product bound, high-block accretivity proves the stronger
diffusion-weighted theorem

~~~text
||F-F_pd||
<= beta^-1 ||D_Q^-1/2 R_dagger|| ||D_Q^-1/2 R||.
~~~

The sealed `(17,224)` binary64 preflight includes all eight primal and dual
columns, horizontal padding through `|n|=20`, and the full signed 8192 grid.
Its retained solves have residuals near `1.5e-15`, but that square-only number
is false evidence: exterior residual operator norms are about `0.0054`.

The corrected finite margin is `1.890250530004722e-8`. Stacking the retained
and padded exterior rows gives a sampled-model global proxy of
`1929.1183402357296`. Diffusion weights improve the sampled-model proxy to
`0.7412742052956819`, still 39,215,659 times the sampled finite margin. The
profile, action, SVDs, and margin are nondirected binary64 values, so these are
not bounds in either direction for the analytic theorem quantities. They only
reject the current numerical preflight. The canonical verdict is
`PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED`.

The payload SHA-256 is
`2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd`;
the report SHA-256 is
`95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1`.
Eight focused tests and the 106-test B233--B244 chain pass, including
independent complex-matrix reconstruction of both exact theorems. Repository
Ruff, strict mypy, both deterministic scanners, and diff checks are clean.
Two independent stable-v3 exact-byte reviews return final `GO` after the sign,
sampled-norm, analytic-bound, and wording repairs recorded in the B244 hostile
review.

Horizontal weighted residuals dominate the vertical boundary. The next route
is reproducible structured horizontal continuation, not another dense
rectangle. B244 does not direct the analytic residuals or singular values,
decide the kernel or source compatibility, produce a stationary root, control
a trajectory, prove regularity, or solve the Clay problem.

### B245 proves block-LDU scaling and rejects one tested horizontal ladder

B245 exploits the exact horizontal shift set `+/-1,+/-2,+/-3`. Centered
width-three horizontal groups make every finite B233 high compression exactly
block tridiagonal. Every block Schur pivot inherits the exact accretivity
floor

~~~text
Re <x,S_j x> >= 3 beta / 2 ||x||^2,
~~~

so the block-LDU recursion exists and `||S_j^-1|| <= 2/(3 beta)`. The same
factors solve the genuine adjoint system in reversed conjugate-transpose
order.

The permanent implementation matches a small original dense assembly with
zero observed defect in all retained and cross blocks. At B244's `(17,224)`
support it reproduces the corrected margin within `2.5e-21`, including the
full padded exterior action. It then reaches a 116,282-dimensional high block:

~~~text
Ny    corrected margin       weighted proxy       proxy / margin
17    1.8902505300e-8        7.4127420530e-1       3.921565917e7
33    4.9759564650e-8        4.9690624389e-2       9.986145325e5
65    7.5241604129e-8        8.9657021769e-3       1.191588388e5
129   7.5656317760e-8        3.6410886531e-3       4.812669663e4
~~~

The sampled horizontal boundary error collapses, but the finite margin rises
and plateaus rather than approaching zero. Across these four fixed-`Nz=224`
rows, B244's apparent near-null does not persist. Behavior beyond the tested
ladder is not decided. The verdict is
`TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING`.

The source, payload, and report SHA-256 values are
`cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85`,
`df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af`,
and `4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a`.
The stable-v2 canonical build completed in 80.86 seconds with 16,852,548 KiB
peak RSS. Nine focused tests and the 115-test B233--B245 chain pass; detailed
resource measurements and final review evidence are recorded in the findings.

At Ny=129 the weighted vertical exterior exceeds the horizontal exterior by
more than seven. The next bounded experiment is vertical continuation with a
grid-doubling sentinel, not additional horizontal brute force. All B245
continuation values remain nondirected binary64 reconnaissance. B245 proves no
infinite-cutoff limit, analytic sufficient gate, adjoint kernel, stationary
root, trajectory estimate, regularity theorem, or Clay solution.

### B246 proves compact Galerkin convergence and an ideal-sampling tail no-go

B246 changes coordinates before spending further on the vertical ladder. On
B233's high space define

~~~text
T = D_Q^(-1/2) Q A_q Q D_Q^(-1/2).
~~~

For every smooth real divergence-free profile in B233's abstract class, `T`
is compact and skew-adjoint. The high block becomes

~~~text
B = D_Q^(1/2) (beta I-T) D_Q^(1/2).
~~~

The exact normalized primal and adjoint Galerkin equations give full weighted
residual bounds `delta_primal` and `delta_dual`. Combining them with B244 proves
the finite directed gate

~~~text
delta_dual * delta_primal < beta * mu
~~~

where `mu` is a directed corrected-Schur singular-margin lower bound. This
strict inequality implies invertibility of the exact Feshbach operator and the
full B233 adjoint. Compactness proves that the corrected Galerkin Schur
operators converge in norm along jointly exhausting Fourier rectangles. It
does not provide a computable rate.

A fixed-`Ny` vertical ladder is not jointly exhausting. B246 also proves a
stronger idealized interface obstruction. At the exact nodes
`z_j=2*pi*j/8192`, the smooth divergence-free perturbation

~~~text
delta_Q = cos(y) sin(8192 z),
delta_V = -8192 sin(y) cos(8192 z)
~~~

leaves every ideal exact `Q` sample and its exact DFT unchanged, but sends low
mode `(1,0)` to analytic exterior mode `(0,8192)` with magnitude `2048`. Its
diffusion-weighted magnitude remains strictly above `1/4`. Thus ideal exact
uniform samples alone cannot bound the analytic tail over B233's full smooth
coefficient class. B234's binary64 nodes do not make this witness bitwise
invisible; their maximum perturbation sample is about `5.63e-12`. This no-go
does not diagnose the intended B234 formula or prove unchanged runtime bytes;
it proves that the formula's complete Fourier tail must be certified directly.

The final sealed B245 row would require comparable weighted residual bounds
below `2.7505693548740213e-8`. Its nondirected sampled vertical components are
about 216 and 220 times that scale, and the horizontal-only sampled product is
still 744.5 times the finite margin. Three larger old-scout rows were retained
only as disposable resource reconnaissance; their weighted proxy plateaued
near `1.4e-3` and none enters the B246 certificate.

The B246 source, payload, and report SHA-256 values are
`09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131`,
`a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5`,
and `6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4`.
Twelve repaired focused tests, repository Ruff, focused formatting, and strict
mypy over 355 source and test files pass. The B233--B246 transitive suite passes
127 tests in 225.54 seconds (`3:45.86` wall time), with 19,534,572 KiB maximum
RSS and zero process swaps. Both independent final hostile rereviews returned
`GO` with no actionable finding after repairing the initial binary64-scope,
norm-domain, dependency, and cotamper defects.

B246 proves no directed current-profile tail or margin, gate closure, kernel
decision, source compatibility, stationary root, trajectory control,
Navier--Stokes regularity, or Clay solution.

### B247 proves a one-sided normal-energy lower certificate and finds a sampled candidate

B247 changes the finite gate again. With B246's compact skew-adjoint normalized
transport `T`, normalized source `f`, and

~~~text
H = beta^2 I + T* T,
~~~

the exact Feshbach operator satisfies

~~~text
Herm(F) = beta [D_P + f* H^-1 f].
~~~

For any finite injective trial map `V`, define

~~~text
M_V = beta^2 V*V + (TV)*(TV),
L_V = beta [D_P + (V*f)* M_V^-1 (V*f)].
~~~

Then `L_V <= Herm(F)` in Loewner order, and nested trial spaces produce
monotonically increasing lower matrices. A directed proof that one finite
`L_V` is strictly positive proves invertibility of the exact B233 Feshbach
operator and full adjoint. Unlike the B246 residual-product gate, B247 does not
need the full high-to-high norm `||E_N T Pi_N||`; it needs only finitely many
column Grams and analytic tails of the chosen action columns.

The exact normal residual is

~~~text
R_V = f - H V M_V^-1 V* f.
~~~

For a weak low direction `c` and optimized response `v`, its targeted column is

~~~text
r = f c - beta^2 v + T(Tv).
~~~

Appending this column and jointly reoptimizing all eight right-hand sides gives
a positive-semidefinite Schur gain. The artifact includes a rational sentinel
showing that the plus sign is forced and that ordinary first-order Galerkin can
decrease from `1` to `2/5`. With a low term `-1/2`, the truncated calculation
falsely reports `+1/2` while the exact value is `-1/10`.

A binary64 scout at the sealed B245 cutoff `(129,224)` used a 152-column
transport-Krylov trial space and five one-column residual enrichments. Its
sampled minimum eigenvalue increased through

~~~text
-3.58672274e-9
-2.74763272e-9
-1.94023735e-9
-1.14505948e-9
-4.56190991e-10
+1.39342520e-10
~~~

so the sampled candidate crossed positive at 157 columns. The run took 291.13
seconds wall time, used 56,037,468 KiB peak RSS, and reported zero process swap.

That crossing is not a proof or independently replayable evidence: the 56 GB
trial basis was not persisted. The scout is nondirected binary64 and restricts
output to its sampled modes between the two transport actions, omitting the
exterior-reentry term. The exact artifact freezes this limitation. The next
gate is a conditioned finite basis with directed `V*V`, `V*f`, and complete
`(TV)*(TV)` Grams, including analytic coefficient tails, followed by directed
LDL or Cholesky of the final eight-dimensional lower matrix.

The B247 proof, source, payload, and report SHA-256 values are
`323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5`,
`4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17`,
`b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61`,
and `94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529`.
Eleven focused tests pass. The stable B233--B247 chain passes 138 tests in
219.17 seconds (`3:39.49` wall time), with 19,545,404 KiB peak RSS and zero
process swap. Repository Ruff, focused formatting, strict mypy over 357 source
and test files, both deterministic scanners, report replay, and diff checks
pass. Both independent final hostile rereviews return `GO` with no actionable
issue.

B247 proves no directed current-profile positivity, kernel decision, source
compatibility, stationary root, trajectory control, Navier--Stokes regularity,
or Clay solution.

### B248 separates cyclic wrap from the true action and preserves a compact sampled candidate

B248 proves the exact correction required when B247's action Gram is computed
with a cyclic vertical convolution.  If

~~~text
Y_c = T_cyclic V,
D   = P_S T_infinity V - Y_c,
W   = (I-P_S) T_infinity V,
~~~

then

~~~text
(T_infinity V)*(T_infinity V)
 = Y_c*Y_c + Y_c*D + D*Y_c + D*D + W*W.
~~~

The exterior Gram `W*W` is positive semidefinite, but the retained correction
is indefinite in general.  An exact rational length-two convolution sentinel
has correction `[[0,-1],[-1,0]]`, with eigenvalues `-1,+1`.  Consequently the
cyclic Gram and true integer-lattice Gram have no automatic Loewner order.

For an expanded true output window, a directed tail bound
`||W_R||<=epsilon_R` gives

~~~text
M_infinity = beta^2 V*V + (T_infinity V)*(T_infinity V),
M_minus <= M_infinity <= M_plus = M_minus + epsilon_R^2 I.
~~~

Define the exact finite-trial matrix

~~~text
L_(V,infinity) = beta[D_P+C_V* M_infinity^-1 C_V].
~~~

Because inversion reverses Loewner order, the usable B247 lower certificate is

~~~text
beta[D_P+C_V* M_plus^-1 C_V]
    <= L_(V,infinity)
    <= Herm(F).
~~~

The corresponding `M_minus` expression upper-bounds only
`L_(V,infinity)`, not the full `Herm(F)`.

The proof freezes the `+i` Fourier convention for B246's normalized
`T=D_Q^-1/2 A_q D_Q^-1/2`; B233's adjoint transport `-T` has the global `-i`
factor.

Two nondirected binary64 falsifiers then survived.  First, replacing cyclic
placement by full integer-frequency placement on the 153-column trial changed
the sampled lower minimum only from `1.35639077508740517e-10` to
`1.35639077534777216e-10`.  Second, hard-truncating the trial itself to
`|m|<=512` left 271,616 active rows and produced

~~~text
compact true-Z metric spectrum  [0.984603717235040143,
                                  1.01582251943540913]
compact lower minimum            1.35639077534495768e-10
source-cross change norm         3.06808685982528185e-19.
~~~

The compact run took 369.63 seconds wall time, used 56,037,836 KiB peak RSS,
and reported zero process swap.  These values use a finite lift of the sealed
binary DFT coefficients; the scratch basis and action are not persisted and
the calculation is not directed.  The exact B248 theorem, not the sampled
positivity, is sealed by the artifact.

The B248 proof, source, payload, and report SHA-256 values are
`017b0ff8e1acc619429b06a7fd5222dfe84321a62aff632a7c625bf80bd40c9d`,
`424740e9fc534a7ea133bccc45cd16f272829e017ccd268f9fe63bbbf3d7e083`,
`3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa`,
and `2ed9940cfaef5772d0d8f7142a1aa2896c10ee950ba3ef0d53aef010695ebb33`.
Eleven focused tests, the 44-test B239/B242/B247/B248 chain, and the final
149-test B233--B248 chain pass.  The last run took 215.27 seconds
(`3:35.60` wall), used 19,540,532 KiB peak RSS, and reported zero process
swap.  Ruff, focused format, strict mypy over 359 source and test files,
scoped deterministic scanners, report replay, and diff checks pass.  The
final independent hostile rereview returned `GO` after two
earlier `NO-GO` findings forced the theorem to define both the exact
finite-trial metric `M_infinity` and the finite-trial lower matrix
`L_(V,infinity)` explicitly, rather than leaving either open to a stronger
full-operator interpretation.

B248 proves no directed positivity for the intended analytic profile, kernel
decision, source compatibility, stationary root, trajectory control,
Navier--Stokes regularity, or Clay solution.

### B249 preflight moves the obstruction from analytic tails to finite arithmetic

The compact support makes B239/B242-style analytic control applicable again.
With profile shifts restricted to `|j|<=768`, the sampled compact lower
minimum is `1.35639077534516990e-10`.  Directed B242 coefficient intervals and
B239 tail moments, evaluated on the measured basis-weighted norms, give the
prospective analytic-profile allowances

~~~text
||Delta T V||                    6.612100396172156e-8
||Delta M||                      1.332841072040734e-7
||Delta C||                      7.118317056793267e-8
final lower-matrix perturbation  2.819438229766502e-13.
~~~

The last number consumes about `0.208%` of the sampled positive margin.  This
is not yet a directed result because the inserted basis norms are binary64.
It is a strong preflight: after reserving half the observed margin, finite
Gram, solve, and eigenvalue enclosure retain an additive budget of
`6.753759494427124e-11`.

The next gate at that point was therefore to freeze one exact dyadic compact
trial and direct `V*V`, the weighted basis Grams, `(T V)*(T V)`, `V*f`, the
solve residual, and the final eight-dimensional eigenvalue.  A source-only block-Krylov detour was
also tested; at its last completed displayed 166-column row, three eigenvalues
remained negative near `-2.71e-9,-2.43e-9,-2.19e-9`, so the problem-specific
primal/dual seed remains the shortest route.  That interrupted scout is
negative reconnaissance, not a no-go theorem.

### B249 freezes a fresh exact-dyadic trial which survives its own replay

The historical B248 basis was not reconstructible from its summary NPZ, so
B249 makes no unchanged-byte claim about it.  A fresh 153-column trial was
rounded first to complex64 and then to block-scaled int16 numerators with
power-of-two exponents.  The selected archive includes the actual ordered
mode list and is 86,628,830 bytes with SHA-256
`cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688`.
The complex64 predecessor was not persisted; its measured transition to the
int16 archive is explicitly unsealed historical reconnaissance, not
repository-replayable certificate evidence.
Its validator proves that all decoded components are dyadic and that its
271,616 unique ambient rows equal the complete high-space rectangle
`|n|<=132, |m|<=512`.  Exactly 215,072 rows are nonzero; the other 56,544
ambient rows are exact zeros.  The trial support is therefore contained in,
not equal to, the rectangle.

Storing the unnormalized trial `U` changes the finite metric to the
square-root-free form

~~~text
M_U = beta^2 U*D_Q U + (A_q U)*D_Q^-1(A_q U),
C_U = U*K.
~~~

The repository-owned nondirected replay derives the source again from sealed
B233/B234/B235/B241/B245 source bytes and the sealed B245 report/payload, uses
the finite profile head `|j|<=768`, and evaluates every high row in the exact
output-support enclosure `|n|<=135, |m|<=1280`.  It finds

~~~text
metric spectrum          [0.978904333744135, 1.0231588314618807]
metric Gershgorin floor   0.8224523960614185
source-cross norm         13.80460875143927
lower minimum             1.3245012774002082e-10
candidate survival gate   1.2e-10 (PASS).
~~~

The updated prospective analytic error is
`2.860933637114044e-13`, about `0.216%` of the sampled margin, leaving
`6.593897050629901e-11` in the half-margin finite-arithmetic reserve.  These
figures still use nondirected basis norms.  B251 subsequently found that this
historical preflight used `E_(3,1)/30` where the transport multiplier requires
`E_(3,1)/3`.  The B249 archive and exact replay are unaffected; the old
analytic allowance is superseded by the corrected B251 record below.

The B249 proof, source, test, trial, payload, and report SHA-256 values are
`ab9d0ac9c11dc4a7e55a3e8643acae26f8dde8d5033732936d15bfd73b86966c`,
`028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f`,
`d6339373911b43b25a76b4c9e792fc710f4bd816aee504e3f3cf69e65f695a0f`,
`cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688`,
`071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7`,
and `c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043`.
Nine focused tests, including the full replay, pass in 28.42 seconds with
8,947,140 KiB peak RSS and zero process swap.  Ruff, focused formatting,
strict mypy, report replay, and diff checks pass.
An independent hostile rereview returned GO after reproducing the support and
dependency identities.  The complete B233--B249 chain passes all 158 tests in
235.93 seconds (`3:56.28` wall), with 19,547,720 KiB peak RSS and zero process
swap.

B249 proves exact archive identity, dyadic entries, the ambient mode census,
and support containment.  It does not
direct the finite Grams, prove exact trial injectivity or current-profile
positivity, decide the adjoint kernel, control a trajectory, prove
Navier--Stokes regularity, or solve the Clay problem.  The active gate at that
checkpoint was the outward finite Gram and final LDL certificate on these
exact bytes.

### B250 proves exact trial coercivity without interval eigensolvers

B250 closes the first half of B249's finite-arithmetic gate.  A frozen 153 by
153 row minor has nonzero determinant in the Gaussian finite fields at
`p=65519,65479,99991`, proving exact column rank 153.  Independently, signed
int64 block products followed by Python-integer dyadic accumulation construct
the four basis Grams exactly:

~~~text
G_0 = U^* U,
G_n = (nU)^* (nU),
G_m = (mU)^* (mU),
G_D = U^* D_Q U = G_n + G_m - (5/2)G_0.
~~~

The direct `2D_Q` replay equals the three-Gram identity entry for entry.  A
worst-case bound of `4,917,567,943,581,990,912 < 2^63-1` covers every int64
product, partial dot sum, real addition, and imaginary cross-difference.  The
common `2^-125` canonical hashes for `G_0,G_n,G_m,G_D` are

~~~text
769b9265eaccffc9aab80dd5cbfd4b3eafc0ea911fe35d22b8633c59c7710d09
72170439b19630e5587495ef57b2deca19b0d24101e0501d906f7cb4ff0be52d
cce7db0c65395cef4b78b447748c452a7b444f0d49e4a8b599a2a9a20d522c1a
f4d9e41ebfd42a2157d78f7f8bafbe8200232efe9c131923a0271c9aed2e4e8c.
~~~

A persisted Gaussian-dyadic preconditioner `P` then gives exact congruences

~~~text
B = P^* G_D P,
S = P^* P.
~~~

Integer Gershgorin bounds give

~~~text
lambda_min(B) >= L 2^-189,
||P||^2 <= U_P 2^-64,
L = 17111592783167941954347941144978797875555805246539583500703585424,
U_P = 18446744540326797869.
~~~

Since `L>0`, `P` is invertible, and exact integer comparison proves

~~~text
lambda_min(U^* D_Q U) >= L/(U_P 2^125) > 21,808,271.
~~~

This supplies both exact injectivity and a quantitative weighted-Gram floor.
Two independent hostile reviews returned GO; one used Python-integer
sentinels and the other recomputed all matrices under a separate 997-row
subchunk schedule.  Eleven focused tests pass in 13.25 seconds, the adjacent
B249--B250 gate passes all 20 tests in 42.83 seconds, and the full B233--B250
chain passes all 169 tests in 251.57 seconds (4:11.94 wall), with 19,539,164
KiB peak resident memory and zero swaps.  Strict mypy passes across 363
source files.  Proof, source, test, preconditioner, payload, and report hashes
are
`e787429616854d3534d72deba1b66408a81b0b82886f3aa4310fd5b3384a52f1`,
`3ee1d64a9cd3aaf1c9b5c3d6a9a1921a1c0707f08f7556d1d4c1309012095b93`,
`df9efe0858c46161683752ea1ba2807d4ed11b74ccea456ab75cb39ecc32baf5`,
`97f7b50bed70ba01a19cafc408021b18482d1b14f65db4957a599e6ba11ac972`,
`6d1eb6934adad9b50449566cbd5c1ebad5e69e081afc3c714796cb48c32e9336`,
and `4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef`.

B250 does not direct the finite-head action Gram or source cross, certify the
solve or final 8 by 8 lower matrix, decide the full adjoint kernel, or prove
Navier--Stokes regularity.  The active B251 gate is the exact/directed
finite-head action and source reduction on the now-coercive trial.

### B251 removes the large inverse and certifies the exact source cross

B251 observes that the normal-energy inverse is unnecessary once any response
is frozen.  For `H=beta^2 I+T^*T`, every map `g` satisfies

~~~text
f^*H^-1f >= f^*g+g^*f-g^*Hg.
~~~

With the B249 trial `U`, any frozen `X`, `Y=UX`, and `C=U^*K`, this gives

~~~text
L_X = beta[D_P+C^*X+X^*C
           -beta^2 Y^*D_QY
           -(A_qY)^*D_Q^-1(A_qY)]
      <= Herm(F).
~~~

The inequality needs neither a 153 by 153 directed inverse nor trial
injectivity.  A directed proof that this 8 by 8 `L_X` is positive would prove
invertibility of the current-profile adjoint through B247/B233, but B251 does
not yet prove that positivity.

The response is frozen as a 153 by 8 exact Gaussian-dyadic array.  B251
reconstructs the complete binary-head source cross `C_J=U^*K_J` as Gaussian
rationals with common profile exponent `-141` and denominator six.  Runtime
checks cover 49,152 source incidences, 49,128 nonzero incidences, 9,216 unique
archive rows, all 3,081 profile coefficients, trial exponents `-62..-22`, and
maximum real/imaginary numerator widths 201/203 bits.  Independent row-first
enumeration reproduced the canonical hash
`398c6229079a697809788985421c78d79bc97dde33185499b0c4264fb2723fe1`.

B251 also records and independently replays the B249 analytic-preflight
correction:

~~~text
sum_p E_(p,1)/p
  = 1452846842291267 / (375 * 10^27)
  = 3.874258246110045e-15,
corrected old-style fixed-X allowance = 3.4701763554824944e-13.
~~~

The old `/30` aggregate is strictly smaller and invalid.  The preferred B252
bridge will recompute the `513` and `768` windows directly on `Y=UX`, including
separate sample, omitted-tail, heat, and alias ledgers.

An 80-bit long-double pilot reduced the active action from 106,185,366 to
5,552,176 complex entries, a factor of 19.125.  Its final center minimum is
`1.3245012774007055e-10`, and its displayed action and diffusion radii scale to
about `8.35e-17` and `2.17e-23`.  Because two small reductions used bounded
BLAS and the endpoint path has not been audited operation by operation, these
numbers are feasibility evidence only.

B251's focused 15-test gate passes in 22.96 seconds (`23.18` wall), with
518,852 KiB peak RSS and zero swaps.  It includes an exact rational completion
sentinel, sign and adjoint-orientation sentinels, source inventory/hash replay,
an independent B242 interval reconstruction of the corrected first moments,
response bit-tampering rejection, frozen-payload cotampering rejection, and
negative truth-boundary checks.  Proof, source, test, response, payload, and
report hashes are
`6b257ac55cc25a626180d19f60f520dd5e1fb1d38ca8378e24439380aa1e36e7`,
`2a8342fc1dc7ba4cdf98c3655d6562544c9b4a5bc2aa8b70f47aaa74b601d9b1`,
`a087b6a1c87ea7ad0c1798cd1f3efe9f759da06f31821331554aa66292cd87ea`,
`0896af337bd5b1251b9f9f6b7394673414a95fccf21a097f7237345dd5d82118`,
`1c3aecd5b47a03a5f490e04541bde862040ba0304bb6712841b4e7546ce9bbac`,
and `3472e1fb96c11cd29d38da61df35cedefd66d9e408d209e9eddf7bba78c98150`.
The adjacent B249--B251 gate passes 35 tests in 58.47 seconds (`58.70` wall),
with 8,948,920 KiB peak RSS and zero swaps.  The full B233--B251 chain passes
184 tests in 269.00 seconds (`4:29.56` wall), averages 1,420% CPU, reaches
19,548,612 KiB peak RSS, and uses zero swaps.  Ruff and formatting pass for
the focused files, strict mypy passes across 365 source files, report replay is
byte-identical, and `git diff --check` is clean.  Two independent hostile
reviews returned GO; each rechecked the completion orientation and one
independently rebuilt the archive-row-first source cross.

B251 does not direct the finite action Gram, certify the analytic-profile
bridge, prove the final lower matrix positive, decide the adjoint kernel,
construct a stationary root, control a trajectory, prove Navier--Stokes
regularity, or solve the Clay problem.  B252's fail-closed acceptance target is
an exact preconditioned Gershgorin bound `lambda_min(L_X)>=g_B/u_P>=1e-10`;
budget bookkeeping and a floating eigenvalue cannot substitute for it.

### B252 proves the current-profile adjoint is invertible

B252 closes B251's directed endpoint gate for the one frozen exact response.
It combines four independently checkable pieces:

~~~text
R_J = C_J^* X                         exact Gaussian rational
D_Y = X^* (U^* D_Q U) X               exact, common exponent -275
N_J = (A_JY)^* D_Q^-1 (A_JY)          directed long-double intervals
epsilon_an                            exact rational analytic allowance.
~~~

The action calculation uses a handwritten 4,096-point radix-two interval FFT,
the stride-two B242 root table, explicit pairwise reductions, and the exact
scaled identity

~~~text
6 A_ell Y = i[6 q_ell*(mY) - (6n/ell)(j q_ell)*Y].
~~~

It contains no NumPy FFT, solve, eigensolver, BLAS reduction, or matrix
multiplication.  The 1,025-term response and 1,537-term profile head have
linear-convolution length 2,561, below the 4,096 transform length.  The active
output census is 694,022.  Exact B250 diffusion contraction is independently
contained by a separate endpoint replay and has canonical digest
`412089f8a282028d02b4d0e89cac09e87aa4aa2f418844c8314cb9280ece6fc7`.

The analytic bridge recomputes the action window `|j|<=768` and source window
`|j|<=513` directly.  It separates sampled-coefficient, heat-truncation,
cyclic-alias, and omitted-action-tail errors; the action tail starts at 769,
the source has no omitted tail, and the planar divisors are exactly `1,2,3`.
Direct endpoint Grams give

~~~text
||Y||                         <= 4.844521331247645e6
||mY||                        <= 1.3204686974236417e8
||nY||                        <= 4.2104360364248745e7
||D_Q^-1/2 A_JY||             <= 1.410338731360858e1
eta                           <= 2.739410731061432e-7
kappa                         <= 3.830514947581480e-15
epsilon_an                    <= 7.764108208033155e-14.
~~~

The final Hermitian interval is rounded outward to an exact dyadic hull at
exponent `-100`, whose canonical SHA-256 is
`f90d2a9b48c093eedc45c7dffa34ff844f18aec46f0139efb0310823795253fb`.
For the frozen Gaussian-dyadic preconditioner `P`, exact Python-integer
congruence and Gershgorin arithmetic give

~~~text
g = 193460646476343800501910129205097504416
u = 1152921511389654708
lambda_min(L_X) >= (g/u) 2^-100
                = 1.3237114512680098e-10.
~~~

The hard comparison is

~~~text
10^10 g - u 2^100
 = 473104818834304794112941110193121150570550689792 > 0,
~~~

so the certified surplus above `1e-10` is about
`3.237114512680099e-11`.  The finite-action rowwise width contribution is at
most `2.616077412240311e-17`, and the exact diffusion and source contribute no
arithmetic width.  These budgets are diagnostics; only the integer comparison
accepts the theorem.

The strengthened-truth production replay completed in 8:44.39 wall time with
8,465,300 KiB peak RSS and zero swaps.  Proof, source, test, preconditioner,
final hull, payload, and report SHA-256 values are

~~~text
3d2403c44c05c7926e4d44553fc7bb3abd0540e42b92b99f01dba6818bec78b1
6aeac28d30970dcd31a50b7e20700fabf97eaa33b1b71ff5351ea3a6de7b19cd
97eee63ebd084830ed368761c0f1e829affce72477b5b34536f0db64d26bf8e0
1078e5c486721df949fac86dd48115615af96d5525fab34934c06140b90c0652
f90d2a9b48c093eedc45c7dffa34ff844f18aec46f0139efb0310823795253fb
ccd4e5c0b76cc547b8609c48eb2fb84e5e15db2dd537705557af7772b0e8fd3a
2c44c842ac946e84ba97158bc3ee247ccab0edad04a3c3f39edf834d9a74a661.
~~~

The final truth-bound focused replay passed all 17 tests in 8:44.64 wall time
with 8,479,668 KiB peak RSS and zero swaps.

B252 is a real local theorem advance: the current-profile adjoint is
invertible.  Since `P_beta=L_beta*`, every mean-zero `L2` source is compatible
with the frozen forward streamwise equation, and the smooth B233 exterior
source has a unique `H2` response.  B252 does not compute or enclose that
response, construct the coupled stationary root, control a trajectory, prove
regularity, or solve the Clay problem.  The next gate is an explicit inverse
bound and rigorous response enclosure, followed by the remaining stationary
residual.

### B253a certifies the frozen streamwise L2 inverse constant

B253a turns B252's qualitative inverse into a universal quantitative bound.
It constructs the exact cyclic `8 by 8` Gram of `K_bin=Q A_q P` from the
sealed B234 dyadic coefficient arrays.  The mean and eight low output rows are
removed, all retained-row collisions are accumulated, and the Nyquist edges
use B242's signed wrapping.  The exact Gram digest is
`4178631a8a6e50a5e60d09b1420feb617719fb6125cf0e6135d55bee8fdc6168`.

The minimal `2^-100` dyadic square-root bracket, B242 retained bridge, and B239
exterior bridge give

~~~text
||K_bin|| <= 0.003453862079463207...
||K||     <= 0.003453862083760804... < 1/200.
~~~

Combining this with B252's exact Feshbach floor and B233's
`||B^-1||<=200000000/3`, the symmetric block inverse majorant gives

~~~text
||P_beta^-1||_(L2 -> L2) <= 4.00530899192453e20 < 1e21.
~~~

The report enforces the bridge `<5e-12`, coupling `<1/200`, and inverse
`<1e21` gates by exact rational comparisons.  The final replay passes 10 tests
in 9.18 seconds with 200,860 KiB peak RSS and zero swaps.  An independent
hostile review found and caused correction of a retained Nyquist-wrap defect;
the corrected bytes received GO.

B253a does not certify the sharper weighted Gram or an `H2` inverse bound.  It
does not freeze a source, enclose a response, solve the other stationary
equations, construct a stationary root, control a trajectory, prove
regularity, or solve the Clay problem.  Those truth fields remain false.

### B254 certifies the frozen streamwise L2-to-H2 inverse

B254 replaces B253a's spectral-gap relaxation with the exact cyclic weighted
Gram `K_bin^* D_Q^-1 K_bin`. The row census reconstructs the B253a unweighted
Gram before applying the retained output weight. Exact rational accumulation,
Gershgorin, and a minimal dyadic root give

~~~text
||D_Q^-1/2 K_bin|| <= 0.00015430355511051753...
c_+                    <= 0.00015430355861949097... < 1/4000.
~~~

The coefficient proof uses a square-root-free binary head through vertical
frequency 768 and B252's separately sealed sample, heat, alias, and analytic
tail moments. It yields

~~~text
q_+ >= ||Q||_infinity+||V||_infinity,
q_+ <= 0.0395414020622155... < 1/25.
~~~

A direct forward-block argument for `P_beta=L_beta*`, rather than an adjoint
shortcut, then proves under the norm `||u||_H2=||(I-Delta)u||_2` that

~~~text
||P_beta^-1||_(L2 -> H2)
 <= 9.483868568882066e24... < 1e25.
~~~

The exact weighted Gram, payload, and report hashes are
`1e16927be360c84b4a5eabc38587331ee65aba8411f17f9d9ffade24c5348a96`,
`771048e00482886226ccc538d2157f568fb2a526fe8b623ed7f9378a48956a46`,
and `89e8921227ee3ed64e9ddf4a4a882b2f038e2eda5de684e5917f8bebbbf5f48e`.
The final focused gate passes 16 tests in 34.87 seconds with 248,204 KiB peak
RSS and zero swaps. Hostile review caught an adjoint-sign typo in the first proof
draft; the implementation and Gram were already correct, and the proof-bound
hash chain was regenerated after the correction. Two independent final
rereviews returned GO.

B254 still does not freeze a source, enclose a particular response, solve the
other stationary equations, construct a stationary root, control a
trajectory, prove regularity, or solve the Clay problem. The next gate is a
source-bound dyadic response enclosure and complete stationary residual.

### B255 exposes the correction/full-field residual mismatch

B255 performs the source audit that must precede the expensive directed
response enclosure. In the centered coordinate, with
`f=-cos(z)+cos(2z)`, the exact change `G=f+H` gives

~~~text
P_beta H=-f'Q  if and only if  P_beta G=beta Df,
Df=(3/2)(cos(z)+cos(2z)).
~~~

At `beta=10^-8`, the new source has only the four modes `(0,+-1)` and
`(0,+-2)`, every coefficient is exactly `3/400000000`, and its normalized
`L2` norm is exactly `3/200000000=1.5e-8`.

The recentering reveals that the B233 correction ledger and the full-field
ledger are different:

~~~text
N_str-beta D(G-f) = beta Df-P_beta G,
N_str-beta DG      = -P_beta G.
~~~

Thus an exact B233 forced response leaves the explicit full-field residual
`-beta Df`. More strongly, for the fixed complete B234 planar profile,
`beta=10^-8`, `lambda=5/2`, and arbitrary mean-zero `G in H2(T2)`, the
`x`-independent streamwise stationary equation is `P_beta G=0`. B252/B254
invertibility forces `G=0`. No nonzero streamwise field in this complete
fixed-profile 2D3C class satisfies that equation.

This does not exclude a changed planar profile/operator, the state-dependent
spectral value, or `x`-dependent interactions that force the zero-`x`
streamwise projection. Seven focused tests pass; exact payload and report
hashes are `1c4029c18e2f09138f82c8a9f8fd91e127ad681c056b970536e1f3e426d9eebe`
and `3e0ecf98aeb35463e2a7ba1eefc81360dd1ef47a462688e12049c8339c34dfba`.
Two independent hostile reviews returned final GO after one caused the scope
boundary to be sharpened.

B255 does not enclose the complete stationary response, close the larger
state, solve the planar equations, construct a stationary root, control a
trajectory, prove regularity, solve the Clay problem, or assert novelty. The
next gate is a complete stationary residual ledger before any further
high-precision inverse solve.

### B256 certifies the horizontal-mean source obstruction

B256 derives the exact zero-streamwise-frequency equation for
`v=G e1+q+w`, with `Pi_x w=0`:

~~~text
P_0 G = R_w+beta(lambda(v)-5/2)G,
R_w=(Pi_x N(w))_1=-Pi_x(w.grad(w1)).
~~~

For the B233/B255 centered response, stationarity requires
`R_w+beta(lambda(v)-5/2)G=beta D_0f`. Incompressibility reduces the fully
horizontal mean of this missing source to one correlation:

~~~text
Pi_(x,y)R_w=-d_z Pi_(x,y)(w1*w3),
Pi_(x,y)(w1*w3)=-(3beta/2)sin(z)-(3beta/4)sin(2z)+constant.
~~~

The B218+B220 packet plus B219's conditional selected-support ledger has no
fully horizontal mean streamwise output. B217's exact Rayleigh estimate also
bounds the state-dependent spectral correction. In the B214 `1/10` ball,

~~~text
||Pi_(x,y) R_str||_2 >= 1693|beta|/1620.
~~~

At `beta=10^-8`, the lower bound is exactly
`1693/162000000000>10^-8`. This excludes the centered response with that
audited support union, not arbitrary poloidal extensions. Seven focused tests
and the 30-test B254--B256 adjacent chain pass. Exact payload and report
hashes are `4afcf0db0df79ea574a46bf9e3cf16732f47e57bfc8266fcdb98a868d8dcdb67`
and `05986c347205007f7be2627102316cb871baeaa9c4f03b52fb6ba1fb9aabb355`.
Two independent hostile reviewers returned GO on the final proof-bound bytes.

B256 does not construct the required poloidal flux, solve a stationary root,
control a trajectory, prove regularity, solve the Clay problem, or assert
novelty. B257 will first factor the exact target correlation with a real
divergence-free poloidal field and enumerate every resulting quadratic shell
before any closure claim.

### B257 constructs the support-minimal poloidal source

B257 turns B256's missing-source condition into a finite Wronskian
factorization. At fixed `lambda=5/2`, the real streamfunction

~~~text
A   = 3*sqrt(3)/40000,
psi = A*(2*cos(x)-(1/3)*cos(x+z)+sin(x+z)+(2/9)*sin(x+2z)),
w   = (partial_z psi,0,-partial_x psi)
~~~

has exactly six signed Fourier modes, is divergence-free, and satisfies

~~~text
Pi_(x,y)(w1*w3)
 = -49*beta/48-(3beta/2)sin(z)-(3beta/4)sin(2z),
-d_z Pi_(x,y)(w1*w3)=beta D_0f.
~~~

Exact rational convolution leaves the four desired zero-horizontal source
modes and six collateral `(xi,m)=(2,1),(2,2),(2,3)` modes with their
conjugates. Every coefficient is frozen in the report. A difference-set
argument using canonical `xi>0` reality representatives proves that six
signed modes are minimal among finite real fields with `Pi_x w=0` that
produce both target frequencies.

The same certificate proves the bare field is not stationary: its exact
linearized coefficient at `(1,0,4)` is
`i*sqrt(3)*(-4,0,1)/4080000`, while neither its self-interaction nor any
scalar Fourier multiplier of the field reaches that mode. Eight focused tests
pass; exact payload and report hashes are
`9351d3aa74e3b7b3bb2d8cbaf8f85da73da2646b0fda0b694718a963207bd00e`
and `91ffe2c819e1e541d7b53f81fd9eb85f267dd6904bc79c689d0cbf915762d8d4`.
Two independent hostile reviewers returned GO after correcting the
fixed-spectral-value scope and the minimality representative convention.

B257 does not construct the state-dependent spectral correction, close the
collateral or planar equations, construct a stationary root, control a
trajectory, prove regularity, solve the Clay problem, or assert novelty. The
next gate is the exact `xi=+-1` linearized ledger and a leading-order
compatibility test before any further inverse solve.

### B258 excludes pure vertical carrier escape for the three-mode factorizer

Status: proven (ansatz-scoped). Applies to Clay case: none.

B258 tests the simplest frequency-escape response to B210: translate the
support-minimal three-positive-mode factorizer to vertical levels
`M,M+1,M+2` while retaining the exact frequency-one and frequency-two flux.
The frequency-two coefficient fixes the endpoint product, while the two
unique extreme modes of `DN(f e1)w` give the exact carrier-uniform bound

~~~text
max(E_minus,E_plus)
  >= 3*sqrt(abs(beta))/(8*85^(1/4)).
~~~

The integer minimum follows from an exact polynomial factorization and occurs
at `M=-2,0`. At `beta=10^-8`, the edge is strictly greater than `3/248000`,
more than `50000/31>1600` times the target source coefficient. Therefore a
pure vertical translation cannot make the flux-normalized absolute linearized
residual tend to zero.

This theorem requires three nonzero positive representatives in the common
`(xi,eta)=(1,0)` block, nonzero flux at frequencies one and two, and no other
nonzero vertical flux frequency. It is not an operator-ratio or coercivity
bound and does not exclude growing tails, other horizontal carriers,
critical-layer localization, the `|xi|=2` resonances, or additional fields.
Eight focused tests and the 46-test B254--B258 chain pass. Exact payload and
report hashes are
`f4d67df97a48343de1bbb4e2e2cf3c1a49d36806b800f7f219bc02c1a9c20953`
and `b093ee2de96db2ad79249b1308ade53ed3f4227c7afd17ef51511a3264ba94fe`.
Hostile review corrected the support scope, norm language, relaxation
sharpness, and the final asymptotic notation before the proof-bound package
was accepted.

B258 does not construct or exclude a full stationary root, control a
trajectory, prove regularity, solve the Clay problem, or assert novelty. B259
will derive the exact `c=0` Rayleigh current identity for the actual
`F=N-beta(L-lambda)v` convention and test it first on the neutral Kolmogorov
mode. No all-support shell-escape claim is permitted without a quantitative
fourth-order estimate.

### B259 certifies the one-pair Rayleigh current balance and ends the B-series

Status: proven (ansatz-scoped). Applies to Clay case: none.

B259 fixes one `y`-independent, zero-`e2` poloidal Hermitian pair

~~~text
psi=phi(z)e^(iax)+conjugate(phi(z))e^(-iax),
w=(partial_z psi,0,-partial_x psi),
D_a=partial_z^2-a^2,
R_a phi=f D_a phi-f'' phi.
~~~

For the actual state-dependent Rayleigh quotient and repository sign
convention, the positive block and horizontal mean give

~~~text
i a R_a phi=beta(D_a+lambda(v))D_a phi,
2a J'=beta(-f''-lambda(v)f),
J=Im(phi' conjugate(phi)).
~~~

For `beta!=0`, exact cancellation without division by `f` yields the pointwise
necessary condition

~~~text
2 Re(((D_a+lambda)D_a phi) conjugate(phi))=f(f''+lambda f).
~~~

Its integral is exactly the definition of the state-dependent Rayleigh
quotient, so it supplies no frozen-`lambda` `a=2` exclusion or low-mode energy
fraction bound. For `f=-cos(z)+cos(2z)`, however, exact frequency-three and
frequency-four arithmetic proves that no isolated-pair root with
`diameter(support(phi))<=2` exists when `a!=0` and `beta!=0`. The theorem does
not claim the `beta=0` case or allow compensating horizontal blocks.

The shell-one Kolmogorov control `f=sin(z)`, `a=1`, constant nonzero `phi`
passes the full projected stationary equation at its endogenous `lambda=1` for
every `beta`; an external `Lambda=2` sentinel fails. The proof also separates
the doubled-block Wronskian equation and the classical/piecewise-`C2` exact-
kernel boundary from the unresolved near-kernel problem. No unspecified lower-
regularity product is claimed.

The final v2 packet passes 12 focused tests and the 58-test B254--B259 chain,
plus Ruff, formatting, strict mypy, byte-identical replay, and tamper rejection.
The exact plan, proof, source, test, payload, and report hashes are recorded in
`research/runs/b259-rayleigh-current-balance/README.md`.

B259 is terminal. There is no B260. It does not include cross-block fields,
solve the isolated-pair equations, control a trajectory, prove a three-
dimensional Navier--Stokes statement, or solve the Clay problem. The active
program is now the unmodified, time-dependent three-dimensional equation under
the scope and falsifier rules in `research/clay-program-charter.md`. G1
production attempt A2 passed the full internal Taylor-Green
identity/refinement calibration at E2 on revision `66788ae`; its Clay door is
`none`.

G2 Gate 8A v3 subsequently passed on source revision `c5d3785`. Its external
report SHA-256 is
`0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39`,
and its embedded payload SHA-256 is
`a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec`.
Two independent post-production audits regenerated all four fixtures and all
22 terminals byte-for-byte, rebuilt the 69-row ledger, rehashed every artifact,
and independently reconstructed the passing verdict. This certifies only the
implemented discrete tangent and terminal-enstrophy directional derivative on
the two frozen fixtures at E2. It is not a G2 optimizer or scaling result and
its Clay door is `none`. The detailed record is
`research/g2-gate8a-v3-production.md`.

G2 Gate 8B v1 then implemented the separately preregistered reverse-stage
adjoint and fixed-enstrophy projected-manifold gradient check on production
source commit `d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8`. Its one authorized
production command returned exit code `0`, but both postproduction audits found
that the published canonical checkpoint cannot pass the unmodified public
replay. The retained final Git snapshot names four files below the historical
private staging directory, while canonical replay excludes only the marker and
published checkpoint. The source-state comparison therefore rejects four
recorded staging entries against an empty live remainder before numerical
reconstruction.

Gate 8B v1 is classified `infrastructure_invalid`, not passed. A
diagnostic-only replay added the exact validated, live-absent historical
staging prefix to the shared exclusion tuple and reconstructed every archive,
all 3,209 mandatory gates, the 3,346-row ledger, and the payload without
finding a second defect; that diagnostic cannot replace the registered public
replay or test a recreated staging path. The six production artifacts (the
marker plus five checkpoint files) and authorization tag are preserved
unchanged; their identities are recorded in
`research/g2-gate8b-v1-production-invalid.md`. No optimizer output is
authorized by v1.

G2 Gate 8B v2 repaired only that replay boundary under new one-shot identities.
Its production source is commit
`d927028206d40d1b5bd4e9fe533cf9e6eefbfe65`; final-literals file and payload
SHA-256 values are
`3631c4584c204f1f4049912ce4c726bbfb6a3c5e21ccea1a3e0676cfe790e2d9`
and `bcb5a6408a4bcd725da6469f6a852392a521c68de862df16c45b3a75a8f6b2f9`.
The authorization manifest SHA-256 is
`26b0742a8969d6c9359924893e06b8af69fd2ace4b5b5fc8923fc0b115f9861f`,
and annotated tag object `161a3187f0074d5a3223c7928389f8a994cb3f62`
binds the exact 77-path source closure to that commit.

The exact production command ran once and returned exit code `0`. The retained
report has SHA-256
`756ed0a746a9d9f1379036d79e3150a493e11520195e4e90d370e4aec2f72267`,
embedded payload SHA-256
`0a18cd8db215495e50fead0a1a408401233aa0f94bb39dd6979f5ee7bb25da5b`,
all 21 component verdicts true, and aggregate status `passed`. Two independent
auditors then invoked the unmodified public replay once each. Both returned
exit code `0` and left all six retained files, both authorization refs, Git
objects, status bytes, staging state, and the canonical pycache absence
unchanged. Gate 8B v2 therefore passes only as E2 calibration of the frozen
finite-dimensional discrete adjoint and fixed-enstrophy manifold-gradient
graph. It does not certify an optimizer, stationary point, scaling law,
continuum theorem, or Clay result; its Clay door is `none`. The detailed record
is `research/g2-gate8b-v2-production.md`. The next executable step is a new
preregistered optimizer protocol. No optimizer output has been inspected or is
authorized without that plan.
