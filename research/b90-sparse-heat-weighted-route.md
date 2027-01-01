# B90: adaptive sparse heat-weighted validated-convolution route

Date: 2026-08-29

## Verdict

**NO-GO for another coefficient-thresholded, direct all-pairs sparse
integrator.  GO for freezing one bounded sign-aware
survivor-graph/branch-and-bound ledger and then running that immutable
experiment, preferably as a hybrid with dense or NTT convolution for the early
2D3C background.  The ledger is not yet complete.**

The finite-order center diagnostics become sparse in proof-relevant weighted
norms near `10^-6`, but not throughout the dangerous early interaction layer.
No exact datum trajectory is enclosed there.  The key observations are:

- the exact first Taylor supports grow
  `44, 658, 7,478, 58,142, 341,258`;
- the previous sparse ETD2 pilot reached 8,520 retained modes after one tight
  step and then required 72,590,400 ordered pairs;
- the first-Picard scout stores 878 nonmean dictionary coordinates, while the
  exact grouped center has 654 nonzero nonmean modal functions; at
  `10^-9` a floating analytic-`A1` diagnostic needs all 654 to leave a
  relative tail near `10^-12`;
- one further instantaneous nonlinear evaluation visits 89,045 candidate
  output coordinates, 66,916 of which are bitwise nonzero at `10^-9`, and
  needs about 27,540 for the same diagnostic relative mass;
- by `10^-6`, those corresponding counts fall to 58 and 161.

Thus diagnostic coefficient sparsity is a **late-time property** in these
finite-order screens.  A viable sparse proof
must survive the early layer without enumerating every pair, and every pruned
pair block must enter an a posteriori residual/tail radius.  The strongest
design is an output-aware, heat-weighted branch tree that splits the
high-high-near-cancellation corridor exactly and bounds the far-output blocks
collectively.  Pure support closure, pure Duhamel-tree expansion, and radial
shell pruning without angular/sign information are not viable.

This report designs a falsifiable experiment.  It proves no validated time
slab, no entry into B87, no continuation theorem for the datum, no arbitrary
data result, and no Clay result.

An independent hostile review of the original scratch report returned
`REVISE`, SHA-256
`6c03e1859fc10961e870c433fb51b2c8be0a26ec6a9ed9d0f76426c785caba45`.
The permanent copy is [`b90-hostile-review.md`](b90-hostile-review.md).  This
revision corrects the residual sign, distinguishes stored coordinates from
nonzero support, removes two unreplayed minimum-shell claims, and makes the
missing immutable experiment ledger an explicit blocker.  No B90 experiment
may run or return `SparseOneSlabPass` until that ledger is frozen.

## Frozen evidence

Repository sources:

```text
proofs/b57-two-scale-p4-tail.md
  e58b85c816e17f1c3d823558c1f73895fc6dcfe89614b5ab7e29efdc1daf96e6
research/b87-phase0-endpoint-and-sparse-budget-failure.md
  c61ed2d8b214e7e422489bb510825e35a50857456ac572b58bd2faf99bb4fd2f
research/b85-one-hop-closure-spectral-frontier.md
  4a0dd59025b4076fd5993c85972ca2542b12e24141a59d33bc75f25d2c957b0d
research/b88-transformed-fft-preflight-report.md
  3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad
research/b88a-dynamic-mean-gap-audit.md
  1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002
research/b88b-fourier-semigroup-majorant-audit.md
  a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939
```

Prior scratch diagnostics:

```text
/tmp/b88_sparse_survivor_probe.py
  cc83803eff85acfb05cb86efc8e1c35a597f176335dbaf06f91566847ef53b21
/tmp/b88_root_first_picard.py
  012aedbcdf004b8cd2192f469dd134d3028803d723e5eb087df3fc3b5fd3a639
/tmp/b88_root_cross_picard.py
  cd8fd9af8b2a2e998b0148a2e5e8d6acb607cac76bc27619b87aa911589077b0
```

New bounded scouts:

```text
/tmp/b90_first_picard_wiener_scout.py
  446b8ef229b560e1c634a3e4ed93a0e85762d7343c4776a9b1aac36c1fa7188d
  wall 0.27 s; max RSS 63,552 KiB; swaps 0
  output digest b6f81f23895addaad60850a890950e75b39c298536d5840e9c7b70dd66d11905

/tmp/b90_low_generation_support_scout.py
  9819377b219edc73048db9a95717b11420eb7913bf3532b22c90951ec0ad529e
  wall 1.28 s; max RSS 90,640 KiB; swaps 0
  output digest 2c037be57683925ed9c4ccc266efb8d323c14c8608e1873d1599733c7a5b1386

/tmp/b90_second_nonlinear_survivor_scout.py
  c889d677abf05ca60e7145c7cc1ce4b783916c0eb076d1e15cf19e3ce751d91e
  wall 2.85 s; max RSS 166,868 KiB; swaps 0
  output digest 013049caf8ee2d32a62eb45e01734adaed6c38c965055ab892c99e5d7c4a2846
```

Byte-for-byte permanent copies of the three scouts and their three scratch
dependencies are archived as:

```text
research/b88-root-first-picard.py.txt
research/b88-root-cross-picard.py.txt
research/b88-sparse-survivor-probe.py.txt
research/b90-first-picard-wiener-scout.py.txt
research/b90-low-generation-support-scout.py.txt
research/b90-second-nonlinear-survivor-scout.py.txt
```

The archived B90 scripts retain the executed `/tmp` import boundary.  A replay
must first copy the three archived B88 dependencies back to their displayed
scratch names; this preserves both executed bytes and self-contained source
evidence.

The new scouts use binary64 for magnitudes and time exponentials.  The low
support scout reconstructs exact `c0,c1,c2` supports and digests, but its
displayed cancellation ratio contains a square root and is diagnostic.  None
of these outputs is a validated trajectory or pruning certificate.

## 1. What the existing evidence actually says

### 1.1 Exact local support growth

The sealed recurrence gives:

| coefficient | exact support | minimum nonzero horizontal square |
| --- | ---: | ---: |
| `c0` | 44 | 48,268,090 |
| `c1` | 658 | 15,223,013 |
| `c2` | 7,478 | 248,261 |
| `c3` | 58,142 | not reconstructed in B90 |
| `c4` | 341,258 | not reconstructed in B90 |

The support sequence is evidence about interaction branching near the launch,
not a usable Taylor approximation at `10^-6`.  In normalized B57 variables,
`s=L_c^2 t`; at `t=10^-6`, `s` is about `19.3`, far outside the sealed local
Taylor window.

The first exact low horizontal `c2` modes are

```text
physical (-250,431,0), transformed (7,8,0), |k_h|^2=248261,
physical ( 250,-431,0), transformed (-7,-8,0), |k_h|^2=248261.
```

Their support parents can have output-to-parent-radius ratio only
`0.0140608678...`.  This is a concrete high-high near-cancellation generation.
Over a remaining time `10^-6`, the output heat factor is approximately
`exp(-0.248261)=0.780156`.  By contrast, the launch minimum gives
`exp(-48.26809)=1.09e-21`.  The exact `c3,c4` support counts are sealed by B57,
but B90 does not retain a locked replay of their minimum horizontal shells and
therefore makes no such minimum-shell claim.

Therefore it is invalid to prune a pair merely because both parents are high
frequency.  A late-generated low sum can survive.  The brancher must use the
output sum geometry and the **time of generation**.

### 1.2 First-Picard concentration

The original planar survivor probe found 462 first planar Duhamel modes.  In
H1-squared mass, 103 modes carry 99.9999 percent at `10^-9`, and 10 do so at
`10^-6`.  That is useful center-selection evidence but H1-squared mass is not a
submultiplicative pruning norm.

The new scout instead used

```text
sum_k (1+|k|)|u_k|_2,
sum_k (1+|k|)exp(sqrt(t)|k|)|u_k|_2.                         (1)
```

on 878 stored non-horizontal dictionary coordinates of the full first-Picard
field.  Exact rate grouping leaves 654 nonzero nonmean modal functions; the
extra zero coordinates do not change any displayed weighted total or mass
count.  For the analytic version of (1):

| time | total diagnostic analytic `A1` | modes for `1-10^-6` | `1-10^-9` | `1-10^-12` |
| ---: | ---: | ---: | ---: | ---: |
| `10^-9` | `5.761906756224e10` | 404 | 622 | 654 |
| `3e-8` | `4.454904705398e10` | 178 | 351 | 438 |
| `10^-7` | `1.145820191658e9` | 87 | 196 | 253 |
| `3e-7` | `3.795866263826e5` | 71 | 102 | 112 |
| `10^-6` | `4.881599864565e-2` | 14 | 26 | 58 |

At `10^-9`, even a relative `10^-6` discard is an absolute diagnostic tail of
order `5.8e4`; such a number cannot simply be renamed a small validation
radius.  At `10^-6`, the same relative discard is about `4.9e-8`.  This is the
central late-versus-early distinction.

### 1.3 One more nonlinear generation

The new second screen evaluated the instantaneous rotational nonlinearity of
the 883-coordinate first-Picard dictionary.  The exact rate-group center has
658 nonzero modal functions.  The screen is not Duhamel-integrated and not an
interval computation; its 89,045 keys are candidate pair-sum coordinates, not
an exact support certificate.  At `10^-9`, 66,916 are bitwise nonzero; at
`10^-6`, 31,071 are bitwise nonzero, with heat underflow already present.
The mass diagnostics below are unchanged by zero keys:

| time | candidate output coordinates | coordinates above `10^-15` of maximum | coordinates for analytic `A1` mass `1-10^-6` / `1-10^-9` / `1-10^-12` |
| ---: | ---: | ---: | ---: |
| `10^-9` | 89,045 | 31,574 | 5,940 / 16,328 / 27,540 |
| `3e-8` | 89,045 | 17,922 | 2,559 / 7,942 / 15,461 |
| `10^-7` | 89,045 | 8,750 | 1,158 / 3,601 / 7,142 |
| `3e-7` | 89,045 | 3,312 | 625 / 1,644 / 2,837 |
| `10^-6` | 89,045 | 238 | 52 / 79 / 161 |

This agrees qualitatively with the failed sparse ETD pilot: direct all-pairs
work becomes prohibitive before the heat layer has collapsed, while a small
late survivor set is plausible.

### 1.4 What B85 does and does not imply

B85's exact action graph grew from 592 coordinates to 21,960 in one hop, then
exposed 367,524 next omitted coordinates, a factor about 16.7.  That is strong
evidence against blind support closure.  It is not a heat-weighted nonlinear
trajectory and therefore does not prove that a dissipative branch-and-bound
must fail.  The correct use of B85 here is as a mandatory warning: graph degree
alone is not a pruning criterion, and an unweighted closure expansion is not
scalable.

## 2. The split that the sparse validator should use

Retain the B88 decomposition under the rotational convention
`B(v,w)=P[v cross curl(w)]`:

```text
U=P+S+R,
P_t=Delta P+B(P,P),
S_t=Delta S,

R_t=Delta R+B(P,S)+B(S,P)
    +B(P+S,R)+B(R,P+S)+B(R,R).                              (2)
```

Here `P` is the exact invariant 2D3C background, `S` is the four-mode heat
shear, and `R(0)=0`.  Global existence of `P` is useful but does not validate
its Fourier trajectory or its forcing of `R`.

This split matters computationally:

- the enormous planar-planar response stays in a two-dimensional engine;
- the three-dimensional engine begins from zero and its initial cross forcing
  has only 160 exact modes;
- shear-shear is identically zero; and
- the small cross-to-planar first-Picard ratio is a diagnostic reason to keep
  separate `P` and `R` radii rather than merging all coefficients.

A sparse route starting from the 341,258-mode B80 endpoint repeats the failed
Phase-0 mistake.  Start from the exact 44-mode datum, so the incoming radius is
zero and the early center can be built from exact heat/Duhamel structure.

## 3. Rigorous survivor blocks

Use a time-dependent weighted Wiener norm, schematically

```text
omega_t(k)=(1+|k_h|+|m|)
             exp(rho(t)|k_h|+eta|m|),
rho(t)=min(rho_*,c_rho sqrt(t)).                             (3)
```

Every parameter and exponential must be outwardly enclosed.  The weight is
submultiplicative.  With Euclidean vector coefficients, cross product has
constant one and physical Leray projection is contractive.

Partition the represented modes into signed spatial boxes `A,B` in transformed
coordinates and time-amplitude bins.  For an interval center `c(s)`, define

```text
M_A(s)=sum_(p in A) omega_s(p)|c_p(s)|,
D_B(s)=sum_(q in B) omega_s(q)|q||c_q(s)|.                  (4)
```

For the output box `C=A+B`, define the exact/upward Duhamel multiplier

```text
g_(A,B)(s)
 =sup_(p in A,q in B)
   exp(-|p+q|^2(t1-s))
   omega_(t1)(p+q)/(omega_s(p)omega_s(q)),

U_(A,B)=integral_(t0)^t1 g_(A,B)(s)M_A(s)D_B(s) ds.          (5)
```

Then `U_(A,B)` bounds the entire directed block contribution to the endpoint
weighted norm.  The symmetric rotational term uses the separately computed
`U_(B,A)`; no factor is guessed.  Time-polynomial/Bernstein envelopes can make
(5) much sharper than replacing every factor by its slab maximum.

The branch rule is:

1. If `U_(A,B)` fits the preassigned residual budget, prune the whole block and
   add `U_(A,B)` to the exact discard ledger.
2. Otherwise split the box with the largest product mass or widest output
   geometry.
3. If `A+B` approaches the low-output corridor, split by sign/direction until
   the minimum `|p+q|^2` is sharp.  High-high opposite boxes may not use a
   high-output heat factor.
4. At singleton or small leaves, compute the signed complex/vector contribution
   exactly or by outward intervals and aggregate by output mode before deciding
   whether that output survives.

The complete Cartesian pair domain must be partitioned with neither holes nor
overlap.  Freeze a canonical tree digest.  Any unvisited branch is an error, not
an implicit zero.

### Why radial shells alone fail

Two large radial shells can sum to the primitive horizontal shell.  A radial
bound that assigns their product to a high output is false.  The shell system
must either include signed/angular subblocks or route the entire high-high
product to a worst-case low shell.  The latter is rigorous but likely recreates
the rejected scalar Wiener majorant.

## 4. The discarded set is a dynamical variable

Let `S_n` be retained center modes and let `T_j` be rigorous weighted radii on
the complement, split into sign-aware spatial/heat shells.  A valid slab has a
comparison inequality of the form

```text
T_j(t1)
 <=H_j T_j(t0)+D_j^(cc)+D_j^(time)+D_j^(round)
   +sum_(a,b) K_(j,a,b)
      [C_a T_b+T_a C_b+T_a T_b].                            (6)
```

`D_j^(cc)` contains every pruned center-center block from (5).  `C_a` is the
retained center mass, and all tail interactions remain present through (6).
The finite comparison system must be solved with outward intervals and a
strict self-map.  A mode discarded at one step is not forgotten; its future
descendants are covered by the center-tail and tail-tail terms.

This is the difference between validated pruning and the B87 Phase-0 ledger,
where `charged_to_validated_error_bound=false` was explicitly recorded.

The local full error radius must also satisfy the appropriate mild self-map,
for example

```text
R > E(h)r_n+d_center+d_prune+d_time+d_round
    +K_h(2M_cR+R^2),
K_h(2M_c+2R)<1.                                             (7)
```

Exact sparsity of the center helps only through the displayed finite terms; it
never deletes a term in (6)--(7).

## 5. Output-driven convolution is better than all-pairs enumeration

The late survivor count suggests an output-driven representation:

- keep a certified candidate output set `K_surv`;
- for each `k in K_surv`, enumerate only the intersection
  `{p in S: k-p in S}` and sum it with outward arithmetic;
- cover every other output through the canonical block tree (5);
- promote an output box when its upper bound exceeds the remaining discard
  budget.

This treats the dangerous cancellation corridor directly: small `k` is an
explicit target and its shifted intersections are evaluated, rather than found
by scanning every pair.  Far-output blocks receive strong heat damping and can
often be charged without leaves.

No output candidate may be selected only from a floating center and then called
complete.  Completeness comes from the branch-tree upper bounds on the
complement.

## 6. Time representation

### 6.1 First slab: exact heat plus first Duhamel

For the exact 44-mode launch, use

```text
H(t)=exp(t Delta)U0,
D1(t)=integral_0^t exp((t-s)Delta)B(H(s),H(s)) ds.           (8)
```

Every coefficient of (8) is a finite sum of divided exponentials.  Equal-rate
cases use `t exp(-lambda t)`.  Directed exponential intervals make this a
rigorous center without a time-stepping defect.  With the residual convention
used again in (10), its PDE residual is exactly

```text
r1=B(H,H)-B(H+D1,H+D1).                                    (9)
```

An independent hostile review caught the opposite sign in the original scout
report.  That expression was the forcing in the error equation, `-r1`, not the
residual convention declared here.  The correction changes no absolute
branch bound or self-map, but it is required for a signed leaf ledger and
replay.

Equation (9) is the smallest meaningful branch-and-bound target.  Its exact
rate-group representation has 658 nonzero center modes and generates an
89,045-coordinate candidate output graph.  A validator must derive the exact
symbolic residual support or bound the complete candidate graph; it may not
equate dictionary keys with nonzero modes.

### 6.2 Later slabs: Chebyshev-in-time residual

After the first slab, represent each retained mode by a modest-degree
Chebyshev polynomial on the slab and validate

```text
r=c'-Delta c-B(c,c)-forcing.                                (10)
```

The spatial survivor graph can be reused across all time coefficients; a pair
is located once, then its Chebyshev coefficient product is evaluated.  Convert
time polynomials to Bernstein form for interval extrema and integrate (5)
outwardly.  This can avoid repeated dense transforms at many ETD stages.

It does not avoid spatial completeness, time truncation, or wrapping.  The
Chebyshev tail, derivative residual, initial matching, and every nonlinear
branch still enter (6)--(7).

### 6.3 Why not a pure Duhamel tree

Two or three explicit trees may improve the center, but a pure tree proof
through `10^-6` has Catalan path growth, rapidly expanding Fourier support, and
cancellations between different trees.  Absolute branch bounds lose those
cancellations, while interval aggregation of all trees recreates the support
explosion.  Use a finite tree only as the center of a contraction, not as the
complete solution representation.

## 7. Smallest route experiment, pending an immutable ledger

Run one validation attempt from the exact datum, not from B80.

The ladder and resource caps below are frozen, but the mathematical experiment
is not executable yet.  The analytic-weight, shell, branch, interval, and
budget-allocation fields listed below remain unspecified.  The present B90
terminal state is `SparseLedgerIncomplete`, not a slab pass or failure.

### Frozen ladder

Try the deterministic slab ladder

```text
h_j=10^-9/2^j,       j=0,...,10,                             (11)
```

and stop at the first largest `h_j` that passes all gates.  Record every prior
failure.  After the complete ledger is frozen, failure of all eleven is
`SparseClosureFailure` for that configuration, not a PDE conclusion.

### Center and spaces

1. Split `P+S+R` exactly as in (2).
2. Build the exact rate-group interval center (8), retaining all 658 nonzero
   mathematical modes before proof-driven pruning; separately cover the
   complete candidate output graph.
3. Use (3) with the ledger's exact parameters.
4. Build sign-aware horizontal boxes in the exact lattice basis and separate
   vertical bands; preseed the low-output corridor from every exact output with
   transformed radius at most 32.

### Branch and validation gates

1. Reconstruct the exact launch and first nonlinear support/digests.
2. Prove the pair-tree partition of (9) is complete.
3. Refine until the total unexpanded block bound is at most
   `2^-40*max(1,||H+D1||)` or a resource cap is reached.
4. Aggregate leaf contributions by mode with directed arithmetic; charge every
   omitted output to (6).
5. Solve the shell comparison system and strict self-map (7).
6. Require Hermitian, mean, divergence, physical-projector, and transformed
   lattice checks.
7. Independently replay the tree, radii, and pass/fail margins from frozen
   bytes.

### Required immutable ledger before execution

Before any numerical branch is visited, freeze and hash one machine-readable
ledger containing:

1. exact rational/algebraic values or outward intervals for `rho_*`, `c_rho`,
   and `eta`;
2. every signed horizontal and vertical shell boundary, including ownership
   of boundary modes;
3. exact per-shell and global discard budgets whose sum is the branch target;
4. branch priority, split coordinate, deterministic tie breaks, maximum depth,
   and canonical traversal;
5. time-bin endpoints, exponential enclosure algorithm, working precision,
   quadrature rule, and Chebyshev/Bernstein degrees;
6. every coefficient in (6)--(7), including the two-time analytic-weight heat
   factor;
7. process `VmSwap=0`, thread count, allocation lifetime, serialization,
   digest, and synchronized-forgery rules; and
8. an exact center rate-group digest plus zero/cancellation forgeries that fail
   if stored dictionary coordinates are mistaken for mathematical support.

The ledger must be chosen without observing branch outcomes.  B90 supplies the
schema and bounded caps, not these values; selecting and auditing them is the
next research packet.

### Bounded resources

Predeclare:

```text
wall cap                         300 s
process RSS cap                   16 GiB
branch nodes                       2,000,000
exact leaf directed pairs         20,000,000
retained output modes                100,000
swap                                   0
```

These caps are deliberately below another unbounded sparse closure and far
below a 367,524-coordinate second-layer expansion.  Hitting a cap is a budget
outcome, not permission to change a threshold during the run.

### Terminal outcomes

- `SparseLedgerIncomplete`: any required immutable field above is absent;
- `SparseKernelMismatch`: source, lattice, pair partition, exact leaf,
  projection, Hermitian, mean, or divergence check fails.
- `SparseBudgetFailure`: a frozen wall/RSS/node/leaf/mode/swap cap fails.
- `SparseClosureFailure`: all blocks are charged but the tail comparison,
  self-map, or contraction is non-strict.
- `SparseOneSlabPass`: one exact interval slab passes (6)--(7) with a complete
  branch tree.

Only the last outcome, after the immutable ledger passes reconstruction,
licenses a multi-slab design.  It still does not prove a bridge to `10^-6`.

## 8. Can it beat dense or NTT convolution?

### Direct sparse: no

The observed 8,520-mode state already requires 72.6 million ordered pairs, and
the second-generation diagnostic has tens of thousands of early significant
outputs.  Another dictionary-based all-pairs engine will lose to structured
convolution and has already failed its resource gates.

### Branch-and-bound: plausible but unproved

At `10^-6`, the first- and second-generation diagnostic survivor counts are
only tens to hundreds.  If most far-output boxes close at an internal tree node,
the sparse method avoids allocating the `2304^2*24=127,401,984`-cell full 3D
grid.  The one-slab experiment measures exactly whether that happens.

### Strongest practical route: hybrid

The dominant background `P` is two-dimensional.  A dense or exact NTT
convolution for `P` during the early layer may be cheaper and simpler than
resolving its cancellation corridor with tens of thousands of sparse outputs.
Keep `R` sparse because it starts at zero and is vertically banded.  Switch `P`
to sparse output-driven convolution only after a predeclared weighted survivor
gate is met and the discarded complement is already enclosed by (6).

This hybrid uses the best property of each representation:

- structured convolution for the early wide planar graph;
- sparse exact outputs for the small 3D correction and late survivor set; and
- analytic shell bounds for everything not represented.

A performance claim requires matched validated implementations and resource
records.  The current floating FFT and sparse timings are not comparable proof
costs, and the NTT route adds multiple prime passes.

## 9. Path from one slab to `10^-6`

If `SparseOneSlabPass` is obtained:

1. validate a deterministic geometric schedule through `3e-9`, where the
   first-Picard response peaks;
2. recenter with Chebyshev slabs through `10^-7`, preserving all shell radii;
3. permit survivor-set contraction only when a frozen weighted tail gate passes;
4. continue to `3e-7` and `10^-6`, where the diagnostics predict strong
   compression;
5. reconstruct the actual horizontal mean shear and nonmean physical H1 norm;
6. apply the corrected B87 normalization, direct-`P` endpoint error, and
   vertical mean-tail requirements.

Every stage must have its own adjacent failure or bounded resource outcome.
No first-Picard decay curve may substitute for the validated nonlinear state.

## Final assessment

Adaptive sparsity is not a dead route, but the useful idea is **not** "keep the
largest coefficients."  It is:

> compute the signed low-output/cancellation corridor explicitly, bound the
> far-output Cartesian blocks with their Duhamel heat gain, and propagate every
> discarded block as a dynamical analytic tail.

The available numbers reject direct all-pairs sparsity and pure support closure.
They justify freezing exactly one bounded branch-and-bound experiment ledger,
then running it without parameter changes.  If that first slab cannot close
under the stated caps, the most defensible continuation is the B88 split with
structured convolution for `P`, not a larger sparse pair budget.
