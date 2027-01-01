# Research journal

## 2026-08-24 — Wave A starting checkpoint

### Question

Can the certified critical-efficiency mechanism be extended beyond its planar 2D3C invariant
class, and which exact necessary conditions would a genuine finite-time singularity have to meet?

### Repository state

- Branch: `main`
- Commit: `4fc64e96a5976b14a1678baddecc0751c4055e58`
- Annotated theorem tag: `breakthrough-2-certified-local-persistence`
- Previous mechanism tag: `breakthrough-1-heterochiral-triad`
- Preserved untracked paths at the start of Wave A:
  - Private research plan
  - `pydantic_inventory.json`
  - `src/ns_persistence/__pycache__/`
  - `uv.lock`

The dirty paths were not used as proof evidence and were not deleted, staged, or rewritten while
capturing this checkpoint.

### Environment

```text
Python 3.14.3
numpy 2.4.3
pydantic 2.12.5
pytest 9.0.2
ruff 0.15.7
mypy 1.19.1
```

The manifest permits Python `>=3.12`. The live virtual environment has no `pip` module, so package
versions were read with `importlib.metadata` rather than `pip freeze`.

### Reproduction gate

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -p no:cacheprovider tests -q
.venv/bin/ruff check --no-cache src tests
.venv/bin/mypy --cache-dir=/dev/null src tests
git diff --check
```

Observed before Wave A edits:

```text
31 passed in 12.97s
Ruff: All checks passed
mypy: Success, no issues in 17 source files
git diff --check: no output
```

### Starting theorem and boundary

At E5, the repository proves that the exact optimized heterochiral datum has
`E(t) > 0`, `Q(t) > 10`, `A(t) > 0`, and `A_dot(t) > 0` on `[0,10^-8]`. The MPP control inequality
includes the infinite Fourier tail. The datum is nevertheless planar: its wavevectors have
`k_z=0`, so the solution is a globally smooth 2D3C lift. This is neither generic regularity nor a
singularity result.

### Wave A hypotheses

1. Every isolated triad has wavevector-lattice rank at most two and therefore remains in a
   planar/2D3C invariant class, even if its velocity has three components or its support is a
   rotated plane with nonzero `k_z`.
2. The reciprocal identity `(1/E)'=-A/(L nu)` makes cumulative efficiency, rather than local sign,
   the exact scalar budget. Finite-time enstrophy blowup would additionally force `A` to be
   unbounded above because total enstrophy dissipation is time-integrable.
3. The smallest meaningful search seed is a connected pair of noncoplanar triads whose combined
   lattice rank is three.
4. The existing `10^-8` result might reach `10^-6` only through datum-specific exact residual and
   Lipschitz bounds; changing the endpoint under the current coarse constants fails.

### Wave A packets

- `wave-a-lattice`: exact lattice classifier, tests, and
  single-triad planarity proof.
- `wave-a-time`: independent exact attempt to extend the certified
  interval to `10^-6`.
- Primary worktree: evidence ledger and cumulative-efficiency/forced-exit theorem.
- Independent mathematical audit: assumptions, degenerate cases, normalization, and false
  implication search.

### Stop/go rule

Wave A succeeds only through exact proof margins. If the `10^-6` inequality does not close, the
first failed inequality is the result and the next attempt must improve the approximate solution;
no endpoint is extended from floating reconnaissance alone.

## 2026-08-24 — Wave A sealed checkpoint

### Outcome

Wave A closed three theorem-level questions without crossing the Clay truth boundary:

1. Every datum supported on one resonant triad and its conjugates evolves in an additive Fourier
   subgroup of rank at most two. This includes oblique supports with nonzero `k_z`; the intrinsic
   statement is reduction to the compact quotient torus, not rotation by an arbitrary Euclidean
   matrix. The resulting flow is a 2D Navier--Stokes system coupled to a passive scalar, with the
   rank-one and rank-zero degeneracies handled separately. This is an E0 algebraic theorem with
   exact executable lattice checks.
2. The critical-efficiency observable obeys exact reciprocal-enstrophy and logarithmic identities.
   A hypothetical finite-time strong-solution breakdown must consume the cumulative budget
   `integral A dt = L nu / E(s)`, must have `integral A E dt = infinity`, and must satisfy
   `limsup A = infinity`. A known global smooth trajectory with `A(0) > 0` cannot keep
   `A_dot >= 0` through `L nu/(A(0)E(0))`. These are E0 consequences of the smooth energy and
   enstrophy balances; they reformulate necessary behavior and do not prove regularity.
3. The existing datum-specific E5 continuum certificate extends from `[0,10^-8]` to
   `[0,10^-6]`. It still concerns the globally regular 2D3C datum and therefore does not establish
   anything outside that invariant class.

### Exact `10^-6` margins

The upgraded certificate uses exact `Fraction` arithmetic throughout the proof path:

```text
target endpoint                         1/1000000
||F(u0)||_H3^2 upper bound              18337/1000
||F(u0)||_H3 upper comparison           43/10
control radius                          R(t) = 6t
control-inequality time restriction     t < 1/900000
endpoint control margin                 6374812874927/3750000000000
H3 error upper bound                    3/500000
Q Lipschitz constant                    6758649/20
Q drift upper bound                     20275947/10000000
Q endpoint lower bound                  119724053/10000000
Q margin over 10                        19724053/10000000
```

The sparse residual replays all 36 ordered pairs of the six supported modes, retains all generated
Fourier modes, applies the exact Leray projection, and encloses every square root. The control
inequality accounts for the continuum tail; it is not a Galerkin-only certificate.

### Critical-efficiency implementation review

The first independent implementation review found two low-severity defects in the new endpoint
helpers: nonfinite or unrepresentable floating results were not rejected, and one edited file had
an extra trailing blank line. The first repair rejected overflow but exposed representable cases
where intermediate floating products or ratios underflowed before the final result. The final
repair performs the arithmetic with exact binary `Fraction.from_float` values and converts only the
mathematical result.

The independent retry reproduced and closed every finding:

```text
cumulative representable-underflow result       5e-201
weighted representable-underflow result          6.9e-322
crossing-time representable-underflow result     1.0
three unrepresentable-result cases               declared exception
focused efficiency tests                         9 passed
Ruff                                              passed
mypy                                              passed, 20 source files
diff check                                        passed
review verdict                                    no actionable findings
```

### Independent mathematical review

The single-triad theorem was checked for collinear and non-collinear supports, convolution closure,
pressure preservation, quotient geometry, and all nonzero `k_z` cases. An exhaustive exact check
over 19,683 ordered small-support triples found no rank or normal-vector defect.

The `10^-6` certificate was independently recomputed coefficient by coefficient. The reviewer
observed 19 generated output keys, 12 nonzero residual modes, and
`||F(u0)||_H3^2 = 18.32340636282862`, below the exact certificate upper bound
`18.336691592595987`. The cited a posteriori theorem and Sobolev constants, all endpoint
inequalities, and the final `Q` margin were checked. The verdict was `no actionable findings`.

### Static boundary scans

The Python inventory scanner parsed 20 files and 145 functions without parse errors. Its 18
`incomplete_annotations` review hints were the scanner's treatment of unannotated `self`
parameters, not missing public parameter or return annotations. The Pydantic boundary scanner
found 21 models, 129 fields, eight validation/serialization boundary calls, zero findings, and zero
parse errors. Scanner output is review evidence, not mathematical evidence.

The final integrated Wave A gate at commit `be986c7` produced:

```text
pytest -p no:cacheprovider tests -q             58 passed in 13.14s
ruff check --no-cache src tests                 all checks passed
mypy --cache-dir=/dev/null src tests            no issues in 20 source files
git diff --check                                no output
```

The preserved untracked `pydantic_inventory.json`, Python cache directories, and `uv.lock` remained
outside the commit and outside the proof evidence.

### Commits

```text
5161128 docs: plan genuinely three-dimensional research
efdfe11 feat: prove critical efficiency budget barriers
d03852e feat: add exact lattice planarity checks
6a40d58 docs: clarify oblique triad quotient reduction
ad82a68 feat: extend certified persistence interval
ecefc83 docs: record Wave A theorem scope
8f99c4c test: require extended Q margin
ce99daa fix: reject unrepresentable efficiency results
adb3296 fix: stabilize efficiency endpoint arithmetic
```

### Decision

The single-triad route is closed as a genuinely three-dimensional route. Wave B therefore begins
with the smallest connected two-triad support whose additive lattice has rank three. The next
theorem target is an exact local continuum certificate for such a datum; numerical search is only
candidate discovery and cannot be reported as a solution.

## 2026-08-24 — Wave B rank-three candidate checkpoint

### Contract integration

The minimal connected two-triad family was integrated in `ba2014d`; `1f58c56` repaired the
observed integration defect, the sorted public export list. The implementation enforces:

- exact rank three and absence of a common integer normal;
- connectivity through conjugate representatives;
- exact triad closure, nonzero support, and active bandwidth;
- deterministic helical signs, phases, and modal energy shares;
- Hermitian symmetry, divergence freedom, zero mean, and unit kinetic energy after construction;
- at least `0.05` of the energy outside the first triad's rank-two lattice; and
- `N>6b` for complete quadratic diagnostics.

The oblique negative test uses the plane `z=x+y`. Every representative mode has nonzero `k_z`,
but exact rank is two and the primitive normal is `(1,1,-1)`, so the model rejects it without a
coordinate-axis shortcut.

The integrated gate produced:

```text
pytest -p no:cacheprovider tests -q             80 passed in 11.83s
ruff check --no-cache src tests                 all checks passed after export-order repair
mypy --cache-dir=/dev/null src tests            no issues in 22 source files
git diff --check                                no output
```

### Proof-first candidate pivot

A deliberately small 144-point structured E1 scan found a candidate that met every planned local
sign and coarse continuum-margin gate. An independent experiment audit reproduced it at
`N=14,26,38` and identified a simpler neighboring datum: keep the exact shape parameters but freeze
the amplitude at the rational value `39/10` rather than certifying a floating optimizer root.

```text
energy outside base plane       1/20
vertical share of that energy   4/5
relative phase                  pi/2
new-mode helicities             (-,+)
amplitude                       39/10

K                               15.209999999999996
E                               17.721931902874022
E'                              0.44605769048024485
E''                             0.8469551774572877
Q                               14.611747053211495
A                               8.923778314080717e-5
A_dot                           1.6494867204309098e-4
||u_0||_1                       5.9534749353422205
||u_0||_3                       8.098583001997103
||u_0||_4                       10.284841130820682
||u_0||_5                       13.644038184430215
||F(u_0)||_3                    4.286403039092164
```

The displayed decimals are E1 floating reconnaissance, not proof intervals. Fieldwise values at
all three grids agreed to floating noise. The exact certificate targets suggested by these values
are `K=1521/100`, `||u_0||_1>5`, `||u_0||_3<9`, `||u_0||_4<11`,
`||u_0||_5<14`, `||F(u_0)||_3<43/10`, and `Q(0)>14`.

The planned `A>=4.48e-5` threshold was only a permissive gate. The actual planar reference has
`A approximately 8.97647e-5`, so this candidate does not improve the planar optimum in `A`; its
`A_dot` is modestly larger. Its significance, if exact certification closes, is persistence of the
same local sign mechanism outside the planar invariant class.

### Exact three-dimensional coupling check

The support contains `(1,0,0)`, `(0,1,0)`, and `(0,0,1)`, so its additive group is all of
`Z^3`. It is not invariant under any continuous translation direction. The mathematical audit also
checked dynamics rather than support alone. One cross-family output cancels at `(0,1,1)`, but the
mixed output at `(1,1,1)` has nonzero third component proportional to

```text
-sqrt(s)/3 - 1/6 - sqrt(2)/4
+ i (sqrt(s)/3 - 1/3 - sqrt(2)/4),    s=(sqrt(17)-1)/8.
```

The real part is strictly negative, so this interaction cannot vanish. Both triad planes are
dynamically coupled. This is E0 algebraic evidence; it does not imply blowup or global behavior.

### Experiment-contract corrections

The independent design audit found that T06 did not freeze parameter tables, an index codec,
optimizer tolerances, root order, or an executable persistence proxy. It also found an unreachable
T07 branch below the T05 minimum `0.05` fraction. The plan now freezes the 8,960 mixed-radix grid,
energy cap and tolerances, requires sorted roots and canonical process output, and treats the full
scan as secondary. It also distinguishes energy outside the chosen base plane from distance to
every possible planar lattice.

### Decision

Proceed directly through T08--T10: exact sparse algebra, an instantaneous rank-three certificate,
and the MPP continuum lift on `[0,10^-6]`. The 8,960 search remains useful for robustness and
optimization but cannot strengthen the theorem class enough to justify delaying the exact simple
datum. Until the Fraction-only replay and independent proof audit close, this is a promising E1
candidate and not a proved continuum result.

## 2026-08-24 — Wave B theorem checkpoint, review pending

### Exact qualitative theorem

Commit `1b1dcf7` records a second, deliberately simple rank-three witness in
`proofs/exact-rank-three-instantaneous.md`. Its five helical coefficients lie in
`Q(sqrt(2),i)`. Exact sparse convolution proves

```text
K/V                              5
E/V                              7
S/V                              sqrt(2)
D/V                              22
q4/V                             38 + (28/5)sqrt(2)
q3/V                             -10sqrt(2)
q2/V                             76
E'(0)/V                          sqrt(2) - 11/50 > 59/50
Q(0)/V^2                         262 - 109/2500 + (1969/50)sqrt(2) > 261
N_hat(0,1,1)                     (-i,0,0)
```

The support generates all of `Z^3`, has no common normal, occupies two curl shells with mixed
helicities, and produces the displayed cross-plane mode. Morosi--Pizzocchero local well-posedness
at Sobolev index eight and continuity of `E''` then give an unspecified `epsilon>0` on which the
continuum solution has `E,A,A_dot,Q>0`.

An independent adversarial reviewer rebuilt the entire convolution over `Q(sqrt(2),i)`. The replay
found exactly 30 nonzero nonlinear modes in 15 conjugate pairs, matched every quartic table row and
all five `N'_v[N(v)]` contributions, verified the Fourier-volume factors, and checked the cited
local-existence hypotheses. Its verdict was `no actionable findings`. This is an exact qualitative
local theorem, not an explicit-time certificate and not a global result.

### Explicit `[0,10^-6]` rank-three certificate

Commit `d07bcb8` integrates the Fraction-only certificate for the rational amplitude `39/10`
candidate. The certificate uses orthonormal Fourier coefficients, where the nonlinear convolution
has the exact `V^(-1/2)` factor. It evaluates all 100 ordered pairs of the ten initial modes,
retains 45 residual output modes including exact zeros, and evaluates 900 ordered pairs for the
linearized RHS, retaining 119 output modes.

The exact interval replay closes every intended inequality. Decimal renderings below are summaries
of rational endpoints, not inputs to the proof:

```text
K(phi)                                           1 exactly
K(u_0)                                           1521/100 exactly
H1 squared lower margin over 25                  10.44386380574806
H3 squared upper margin below 81                 15.41295335976358
H4 squared upper margin below 121                15.22204291377911
H5 squared upper margin below 196                9.840222021810158
residual H3 squared upper margin below 18.49     0.1167489864614335
E'(0) lower                                      0.4460576904802449
Q(0) lower margin over 14                        0.6117470532115138
A(0) lower                                       8.923778314080709e-5
A_dot(0) lower                                   1.64948672043091e-4
MPP linear-coefficient margin                    103/200 exactly
control supersolution margin                     6374812874927/3750000000000
control theorem time beyond target               1/9000000 exactly
H3 radius margin                                 499997/500000 exactly
Q(t) lower margin over 10 on [0,10^-6]           2.584152353211514
enstrophy lower bound                            6249985000009/500000000000
```

The exact path imports neither NumPy nor floating arithmetic. Separate NumPy oracles at
`N=14,26,38` reconstruct every initial and residual coefficient and independently recompute the
norms and diagnostics. The certificate uses the full continuum residual in the
Morosi--Pizzocchero control inequality; it does not prove a fixed Galerkin ODE and does not invoke
the former 2D3C global argument.

The integrated post-cherry-pick gate at `d07bcb8` produced:

```text
focused exact/sparse tests                        13 passed in 3.76s
full pytest suite                                 97 passed in 14.39s
Ruff                                              all checks passed
mypy                                              no issues in 27 source files
git diff --check                                  no output
```

### Contract repairs

The T05 adversarial review found that the general model accepted collinear or repeated closed
triples as interaction edges and that default JSON included strict-model computed fields which it
could not validate back. Commit `a44ee1a` now requires exact rank two for every triad edge, rejects
duplicates modulo permutation and simultaneous global sign, and makes derived evidence read-only
properties. Default network and family JSON round-trip through the strict Pydantic boundary.

### Promotion gate

The qualitative theorem is independently accepted. The explicit `[0,10^-6]` certificate is still
under two read-only final audits: one reconstructs the mathematics and primary-source implications;
the other attacks interval arithmetic, mutation coverage, serialization, and implementation
boundaries. Do not tag or describe the explicit theorem as sealed until both reports are reconciled
and the integrated gate is rerun.

Even if the final audits pass, this result proves only local sign persistence for one explicit
genuinely rank-three datum. It does not establish finite-time blowup, global regularity, a universal
a priori estimate, or a solution of the Clay problem.

### First explicit-certificate audit results

The mathematical audit independently reconstructed the datum and a 110-digit sparse oracle. All
1,044 real and imaginary scalar components across the initial, residual, and linearized fields lay
inside their Fraction enclosures. It found 32 actually nonzero residual coefficients and 104
actually nonzero linearized coefficients within the deliberately retained 45- and 119-mode output
sets. It rechecked the primary MPP, `K3`, and `G3` sources and returned `no actionable findings`.

The implementation audit nevertheless found a block-level evidence-binding defect. The arithmetic
was evaluated on the value returned by `exact_genuinely_3d_initial_velocity()`, while the reported
support, rank, connectivity, and off-plane fraction came from independent module constants. A
deliberate six-mode planar replacement still returned a certificate claiming the original ten-mode
rank-three support, with only 36 residual pairs. An added exact-zero mode likewise changed the
actual pair counts without changing reported topology.

The same audit found three additional contract defects:

1. `TARGET_TIME` was not explicitly required to be smaller than `CONTROL_THEOREM_TIME`.
2. Strict certificate models accepted reversed rational interval endpoints from JSON.
3. `SparseFieldEvaluation` stored a mutable dictionary inside a frozen model and duplicated its
   support, allowing the two to diverge; its tuple-keyed JSON could not round-trip.

These attacks do not change the independently reconstructed inequalities for the intended datum,
but they block promotion because the executable evidence could bind correct arithmetic to the
wrong field. WB-REPAIR-08 must derive and verify all topology and pair-count evidence from the
evaluated coefficients, bind them to the canonical datum, enforce the control interval inclusion,
validate interval ordering, and use a deeply immutable round-trippable sparse result. Every attack
must become a negative regression before the final audit retry.

## 2026-08-24 — Wave B repair and Wave C analytic checkpoint

### Explicit-certificate evidence binding

Commit `28aaaf6` repaired the first implementation audit. The certifier now derives the support,
rank, determinant witness, common-normal result, interaction connectivity, off-plane energy,
ordered-pair counts, and retained output supports from the field actually evaluated. It rejects a
planar replacement, omitted or added modes, exact-zero modes, coefficient and phase mutations,
reversed intervals, and an invalid target/control time relation. Sparse evaluation evidence is
deeply immutable and JSON-round-trippable.

A second adversarial pass found one remaining public-boundary defect: coherent edits to a saved
certificate could pass `GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json()`.
Commit `71ecaf3` adds a non-recursive Pydantic after-validator that reconstructs the private
canonical field and binds every persisted datum, topology, diagnostic, count, theorem constant,
time, derived margin, and strict inequality to a fresh exact replay. Four independent forgery
families now reject. The canonical JSON remains 54,828 bytes with SHA-256
`6a8da5d981935e78e5ec730da56d01cd0286d94b424111fb7aae86f01364ebf8`.

The primary tree after integration produced 125 passing tests. Promotion remains pending until a
new read-only adversarial review attacks the repaired serialized boundary and the repository-wide
lint, type, scanner, and proof gates are rerun.

### Osgood continuation criterion

Commit `8f3441f` proves a universal conditional theorem for every smooth periodic 3D solution. If
`g` is positive, continuous, nondecreasing, and

```text
integral^infinity d xi/[xi g(xi)] = infinity,
```

then `A_+(t)<=g(E(t))` implies

```text
F_g(E(t))-F_g(E(s)) <= [K(s)-K(t)]/(2 L nu^2),
F_g(r) = integral_E(0)^r d xi/[xi g(xi)].
```

The finite kinetic-energy budget bounds `F_g(E)` and therefore enstrophy globally. The logarithmic
case gives an exact double-exponential bound. This is an E0 continuation criterion, not an
unconditional estimate.

The same proof isolates a falsifiable barrier target. With the published cubic coefficient
`gamma=27/(8pi^4)` and `C0=gamma L E(0)/nu^2`, the additional inequality

```text
A Q <= C0 (E')^2
```

in the dangerous region would make `A<=C0[1+log(E/E(0))]` forward invariant and prove global
regularity. That inequality is unproved. Algebraically, where `A,E'>0`, its normalized left side is

```text
Q/(E')^2   = d(log A)/d(log E),
A Q/(E')^2 = dA/d(log E),
```

so the target is exactly a bound on the slope of efficiency against logarithmic enstrophy, not a
consequence hidden in the definitions. A scalar model with
`E=M(T-t)^(-alpha)`, `1/2<alpha<1`, satisfies the energy identity, finite enstrophy budget, cubic
growth bound, and positive `A`, `A_dot`, and `Q`, yet blows up. It proves that the existing scalar
identities cannot supply the missing Navier--Stokes structure.

### Globally smooth full-rank perturbation family

Commit `21b46c6` records the family

```text
u_0^epsilon = v_0 + 2 epsilon e_1 cos(x_3),    0<|epsilon|<epsilon_star,
```

where `v_0` is the exact certified 2D3C datum. Iftimie's near-two-dimensional theorem, in the
isotropic form recorded by Miller, supplies a positive but non-explicit `epsilon_star` and a unique
global smooth solution. For every nonzero parameter, the initial support contains an integer basis,
has no common normal, and generates the mixed mode

```text
partial_t u_hat(1,0,1)|_0
  = -i epsilon [4 nu(1+2s)/sqrt(s)] e_2.
```

Uniform `H3` stability of the strict base certificate gives `E>0`, `Q>10`, `A>0`, and
`A_dot>0` on `[0,10^-6]`. Continuity of the exact exit time gives the truthful alternative before
time 40: enstrophy reaches zero first, or `A_dot` becomes negative. This moves global evidence
outside the invariant 2D3C subspace, but only inside a known near-2D regularity class. Independent
mathematical review returned `no actionable findings` after re-deriving both Wave C proofs,
checking the Iftimie, Miller, and Ayala--Protas sources, and running 24 focused and 120 full tests
with clean Ruff, mypy, and diff gates.

### Next universal consequence

The Osgood theorem immediately suggests a stronger necessary blowup statement. If a finite-time
singularity existed, then for every positive nondecreasing Osgood function `g`,

```text
limsup_(t->T-) A_+(t)/g(E(t)) = infinity.
```

Otherwise a bound near `T`, combined with smooth compact-time bounds away from `T`, would invoke
the Osgood theorem and continue the solution. Finite products of iterated logarithms are explicit
examples. At this checkpoint the "super-Osgood spike" consequence had not yet passed an independent
proof audit and could not be promoted; the later section records its repair and final audit.

### Explicit open neighborhood of local rank-three persistence

Commit `13598bb` upgrades the isolated `39/10` datum to a closed homogeneous `H5` ball of exact
radius `delta=10^-6`. Direct determinant enumeration proves that the base field's exact distance
to the union of all real-normal planar Fourier-support subspaces is

```text
39/(10 sqrt(10)),       distance squared = 1521/1000.
```

Every field in the ball therefore remains more than `999999/1000000` away in `L2` from every
rotated 2D3C subspace. Exact Sobolev estimates give

```text
Lip_H5->H3(F) = 647/100,
Lip_H3(E')    = 1007/10,
Lip_H3(Q)     = 6758649/20.
```

The same constant-approximant MPP control function `Rbar(t)=6t` applies uniformly. The final exact
bound is

```text
Q(t) > 244924397/20000000
     = 10 + 44924397/20000000
```

on `[0,10^-6]`, with `E,A,A_dot>0` there as well. This is an explicit open set of genuinely
rank-three local behavior, not one Fourier polynomial. It proves neither global existence nor
blowup for that open set. Independent review returned `no actionable findings` after checking the
complete planar-union minimization, arbitrary infinite-support `H5` perturbations, every displayed
Sobolev constant and fraction, and all MPP existence and control hypotheses. The focused gate had
25 passing tests; the primary full gate had 130, with clean Ruff, mypy, and diff checks.

### Wave B final seal

The post-repair adversarial audit of `71ecaf3` returned `no actionable findings`. It mutated every
one of the 37 persisted certificate fields, reconstructed the original review-eleven forgery,
coherently altered timing and derived margins, attacked nested diagnostics and support counts, and
exercised the constructor, `model_validate`, `TypeAdapter.validate_python`, and
`model_validate_json` boundaries. All changed values rejected. Semantically equivalent rational
JSON validated to the canonical object, while the canonical payload retained SHA-256
`6a8da5d981935e78e5ec730da56d01cd0286d94b424111fb7aae86f01364ebf8`.

The primary tree at that audit had 130 passing tests with clean Ruff, mypy, and diff checks. The
mathematical audit and both implementation audits are now reconciled. The explicit
`[0,10^-6]` genuinely rank-three local continuum certificate is sealed at E5. Its scope remains
one datum and the stated interval; the separately audited open-neighborhood theorem extends the
same interval and signs to its explicit `H5` ball.

### Super-Osgood concentration and explicit small-data continuation

Commit `26edab1` proves the pending super-Osgood consequence and two additional concentration
statements. Under a hypothetical finite maximal time, `A_+/g(E)` has infinite limsup for every
positive nondecreasing Osgood control `g`; in particular it outruns every finite product of
iterated logarithms arbitrarily late. The cubic estimate and energy identity simultaneously force

```text
integral_0^T A_+ dt <= 27 L K0/(16 pi^4 nu^3) < infinity,
integral_0^T A_+ E dt = infinity.
```

For the finite dissipation measure `dmu=2nu E dt=-dK`, this means `A_+` lies outside every finite
`L^p(dmu)`, `1<=p<infinity`, even though it is integrable in ordinary time. Exact layer-cake
identities record the corresponding tail concentration.

The same calculation gives an unconditional strict small-data theorem for arbitrary smooth
periodic 3D data:

```text
E0 K0 < 16 pi^4 nu^4/27

implies

E(t) <= E0/[1-27 E0 K0/(16 pi^4 nu^4)]
```

for all time, hence global smooth continuation. The equality case is not claimed. This is a
standard-type small-data consequence of the published cubic estimate, not a novelty claim and not
regularity for unrestricted data. Independent review was active at this checkpoint; its finding,
repair, and final verdict are recorded immediately below.

The independent review of the initial proof found one missing normalization step: the published
cubic coefficient was quoted on the unit cube, while the theorem was stated for an arbitrary
periodic cube of side length `L`. Commit `79396eb` supplies the exact rescaling

```text
x=Ly,  t=L^2s,  v(y,s)=L u(Ly,L^2s),  q(y,s)=L^2p(Ly,L^2s).
```

Every PDE term acquires `L^3`, viscosity is unchanged, and

```text
K_v=K_u/L,  E_v=L E_u,  dE_v/ds=L^3 dE_u/dt.
```

The cubic inequality therefore cancels the same `L^3` on both sides. The products `E K` and the
efficiency `A` are invariant, so the strict threshold and all concentration conclusions transfer
without changing the coefficient. An exact `Fraction` regression checks every scaling exponent
and invariant. The focused review gate produced 18 passing tests and a clean diff; the independent
retry returned `no actionable findings`. The super-Osgood, concentration, and strict small-data
packet is now sealed at E0. It remains a necessary-blowup theorem plus a classical-size sufficient
regularity condition, not unrestricted three-dimensional regularity.

### Fixed-ray saturation and the first PDE-dependent obstruction

Commit `12c49b3` records the exact amplitude reduction. For a fixed shape with

```text
E(cv)=e c^2,       E'(cv)=S c^3-nu D c^2,
```

the normalized cubic saturation has its unique positive maximum at

```text
c_theta=4nuD/(3S),
theta_max=27S^4/(256 gamma e^3 D^3).
```

Both `theta_max` and the corresponding efficiency are viscosity independent. Integer spatial
dilation is again a negative route: at the reoptimized amplitude, `theta_max` scales as `n^-6`
and `A` as `n^-2`, while `Q/(E')^2` and `A_dot` are invariant.

The first draft introduced an enstrophy-Hilbert Riesz gradient of instantaneous production. The
independent audit correctly rejected that step: production was not shown to extend to a bounded
Fréchet functional on an open `H1` neighborhood. Commit `b47f7c5` removes the gradient entirely.
For smooth admissible fields, set `R=E'` and remove the radial part of the Navier--Stokes vector
field by `F_T=F-[R/(2E)]u`. Then `DE[F_T]=0`, and exact directional differentiation gives

```text
Q/(E')^2 = 1 + E DR(u)[F_T]/(E')^2.
```

This isolates the first term that the displayed radial identities do not evaluate; computing or
bounding it requires additional shape-dependent PDE information. At a constrained shape critical
point, `DR(u)[h]=0` for every admissible smooth tangent direction, so the logarithmic slope is
exactly one, not the decay toward zero needed for an Osgood envelope. The repair also adds the
independently recomputed exact field value
`Q/(E')^2=138+34sqrt(17)>278` for the heterochiral optimum; this shows that ray optimality need not
produce an inward slope, without claiming that the radial coefficients determine neither sign.
The next falsifiable quantity is

```text
d^2 log(theta)/dt^2 = E'''/E' - 5E''/E
```

at a stationary saturation shape. A nonnegative exact example would disprove uniform immediate
depletion; stable negativity would only motivate a quantitative rapid-exit lemma. It would not by
itself prove regularity. The final read-only retry confirmed that both audit findings were closed,
recomputed `138+34sqrt(17)`, ran nine focused tests, and returned `no actionable findings`.

### Explicit globally smooth rank-three datum and overlap null

Commit `af3c5db` scales the exact qualitative rank-three witness by `c=1/2000` at `nu=1/100`.
The support, determinant-one rank witness, lack of a common normal, and mixed nonlinear output are
unchanged except for the quadratic output scale. Exact values are

```text
K=pi^3/100000,
E=7pi^3/500000,
gamma E K/(2nu^4)=189pi^2/8000<1890/8000<1.
```

The strict small-data theorem therefore gives a unique global smooth solution and
`E(t)<7pi^3/381875` for all time. Exact signs go the other way from the dangerous local mechanism:

```text
E'(0)<0,
Q(0)/(nu^2 c^4 V^2)=-87069/200+(499/500)sqrt(2)<0.
```

The proof also gives the exact amplitude-ray overlap test. With `x=c/nu`, strict smallness is
`x<x_SD`, positive production is `S>0` and `x>D/S`, and `Q>0` is the positivity set of one exact
quadratic. After scaling `x=(D/S)t`, simultaneous overlap exists exactly when `R>1` and that
quadratic is positive somewhere on `1<t<R^(1/4)`. The current qualitative witness has
`R=1/(221371920pi^2)<1`.

A complete 8,960-shape scan of the minimal connected network found zero overlaps; its best
`R` was approximately `3.2948768258e-8`. A separate deterministic bandwidth-two scan of 4,096
shapes also found zero. These are E1 null results and cannot exclude other shapes. The exact
global datum is a theorem, but it lies in the strict small-data class and does not solve general
regularity. Its algebra, global implication, overlap criterion, and complete 8,960-shape E1 replay
passed an independent final artifact audit with `no actionable findings`.

### Historical truth boundary and then-next attempt

The general periodic three-dimensional problem was not solved at this checkpoint. This wave
contained three
different global statements, each with a restrictive quantifier: the exact 2D3C trajectory, a
non-explicit near-2D rank-three family, and one explicit strict-small-data rank-three datum. The
open `H5` positive-growth neighborhood is certified only through `10^-6`. None covers arbitrary
smooth divergence-free data, and no singular solution has been constructed.

The strongest exact universal bridge remained the Osgood barrier. Its missing term was localized
to `DR(u)[F_T]`, a tangential directional derivative of enstrophy production. The then-next attempt
was to seek stationary or certified near-stationary saturation shapes and compute the
complete-support third derivative needed for `d^2 log(theta)/dt^2`. The material-curvature wave
below pursued that target without finding a full stationary candidate. The route had a crisp
failure test: one exact
stationary candidate with nonnegative material curvature disproves uniform immediate depletion.

### Wave B--D integrated seal gate

The final pre-documentation tree was `b47f7c5`. The complete deterministic gate from the primary
checkout produced

```text
pytest -p no:cacheprovider tests -q             161 passed in 37.18s
ruff check --no-cache src tests                 all checks passed
mypy --cache-dir=/dev/null src tests            no issues in 32 source files
git diff --check                                no output
```

The Python inventory scanner parsed 32 files and 337 functions without parse errors. Its 31
`incomplete_annotations` entries are review locations, chiefly the scanner's treatment of model
methods and `self`; strict mypy independently passed. The Pydantic scanner inventoried 30 models,
201 fields, and 28 validation or serialization boundaries with zero findings and zero parse
errors. The scanner command was first invoked with an unsupported `--stdout` flag, exited with
usage status two, and was rerun with its documented `--json` form; this invocation error did not
run or alter project code.

The theorem-bearing commits added after the Wave A seal are

```text
1b1dcf7  docs: prove exact rank-three instantaneous growth
a44ee1a  fix: harden connected mode network contracts
d07bcb8  feat: certify genuinely rank-three persistence
28aaaf6  fix: bind rank-three certificate evidence
8f3441f  docs: prove Osgood efficiency criterion
21b46c6  docs: prove global rank-three perturbation family
71ecaf3  fix: verify serialized rank-three certificate
13598bb  docs: prove open rank-three persistence neighborhood
26edab1  docs: prove super-Osgood blowup concentration
79396eb  docs: justify cubic side-length scaling
12c49b3  docs: prove fixed-ray tangential obstruction
af3c5db  docs: prove explicit small global rank-three datum
b47f7c5  docs: repair tangential obstruction proof
```

Every material theorem packet received an independent mathematical or implementation audit, and
every reported finding was repaired and retried. The untracked `pydantic_inventory.json`, Python
cache directories, and `uv.lock` remained unstaged and outside the proof evidence. Test and scanner
execution refreshed the generated inventory and cache files during the wave; they are not claimed
to be byte-for-byte preserved. Hardware increased search and replay breadth; no computation was
treated as a substitute for a continuum inequality.

## Material-curvature and stationary-Hessian wave

Date: `2026-08-24`. Source state covered by the theorem and evaluator record:
`803fde7` through `e64d80c`.

### Complete third derivative and the stationary shortcut failure

At E0, commit `803fde7` records the complete material fields

```text
F=N(u)-nu Lambda u,
G=N'_u[F]-nu Lambda F,
H=2N(F)+N'_u[G]-nu Lambda G,
E'''=3(F,G)_E+(u,H)_E.
```

An initial bandwidth `b` can generate bandwidths two, three, and four in `F,G,H`; a strict-mask
FFT oracle must therefore use `N>12b`. For `R=E'>0`, direct differentiation gives the general
curvature

```text
C=E'''/R-(E''/R)^2-3E''/E+3(R/E)^2.
```

Material stationarity is `E E''=3R^2`, equivalently `Q=R^2`. Only under that condition does the
formula reduce to `E'''/R-5E''/E`. The exact error away from stationarity factors as

```text
C-[E'''/R-5E''/E]
  = -(E''/R-3R/E)(E''/R+R/E).
```

The two existing exact witnesses both have negative general curvature but strictly positive first
material derivative of `log theta`. They are not stationary. The positive root
`s_*=(-3+sqrt(73))/16` is a strict maximum inside the symmetric triad-ratio family, but its full
material slope is

```text
(364+44sqrt(73))nu/3 > 0.
```

The Navier--Stokes vector field leaves that family, so its negative curvature cannot be inserted
into the stationary shortcut.

The first proof audit found no algebraic error but rejected the original regression evidence: its
exact tests consumed the proof's convolution tables as inputs. Commit `a0def2f` adds a test-local
sparse oracle over exact quadratic number fields. Starting from the helical modal coefficients, it
independently constructs the Hermitian fields, curl, Leray projection, convolution, `N,N',F,G,H`,
and the five-mode tangent. The complete support counts are

```text
heterochiral: u=6,  F=12, G=30,  H=54,
rank three:   u=10, F=32, G=104, H=230,
```

with bandwidths `1,2,3,4` in both cases. It derives `DS/S=1`, `De=DD=0`, and hence
`D log Theta=4` for the five-mode tangent. The independent retry returned
`no actionable findings`.

### Family search and full-residual null

Commit `81928fb` adds the first E1 stationarity reconnaissance. It used `nu=0.01`, `L=2pi`, seed
`19033`, twelve random starts, the canonical connected-network start, 500 iterations, four workers,
one BLAS thread per worker, search grid `N=14`, refinement grids `14,26,38`, gradient tolerance
`1e-9`, and centered-difference step `1e-6`. The best five-mode point had

```text
theta_max                     = 1.566884030550918e-8,
family residual               = 6.024008626987146e-8,
complete bandwidth-2 residual = 21.289597143072907,
d/dt log theta                = 1.0592807929531591,
d^2/dt^2 log theta            = -1.4461636824109114.
```

The family residual is many orders of magnitude smaller than the full residual. This is an E1
null result: the candidate looks stationary only after omitting generated directions. Grids
`14,26,38` agreed to roundoff. Centered differences checked 16 sampled coordinates of the
248-coordinate analytic complete gradient and independently checked `E'''`. No finite residual is
promoted to an exact stationary point. The raw 500-iteration JSON report and its digest were not
retained; these decimals are reproducible E1 journal evidence, not a durable certificate artifact.

The first implementation audit found three evidence defects: the public `E'''` call had no
bandwidth/grid guard, reports omitted replayable provenance, and tests did not distinguish general
curvature from the invalid stationary shortcut. Commit `70b261a` repaired those sites. The
adversarial retry then found five deeper failures: loose run tolerances could hide bandwidth-three
input on `N=14`; NaN crossed the finite-return boundary; deterministic starts and termination could
be forged; a final accepted optimizer step could cross the tolerance after the last convergence
check; and the global absolute comparison allowed severe relative corruption of very small
positive `theta`.

Commit `f556f6f` uses an internal `64*machine-epsilon` relative support threshold, rejects
nonfinite input and output, deterministically replays every random and canonical start, checks the
post-budget endpoint, and compares positive saturation values relatively. The declared residual
limitation is that coefficients below the internal machine-scale threshold relative to the field
maximum are numerical zero. Coefficients at or below that threshold are treated as numerical zero.
Before the lifecycle repair, the measured live call took `90.54`
seconds because it ran the candidate search twice; independent sequential JSON replay took
`44.41` seconds.

Commit `4406653` separates trusted live construction from serialized validation. A live report
uses its already-generated candidates exactly once. JSON and ordinary Python payload validation
always replay sequentially, including inside daemon workers, while retaining the original worker
count as provenance. The final independent retry attacked the private validation context,
candidate and refinement corruption, daemon nesting, and worker metadata, then returned
`no actionable findings`.

### Finite-support Hessian tail

At E0, commit `1798e4f` derives the complete bilinear Hessian of `log Theta`. With

```text
M_v=||grad v||_(L-infinity,op)+2||curl v||_L-infinity,
```

the cubic part satisfies

```text
|D^2S(v)[h,g]| <= 2M_v||h||_E||g||_E.
```

For a finite-support shape and a strict physical cutoff containing the complete first-variation
support, the tail obeys

```text
H_v[t,t] <= -c_rho||t||_E^2,
c_rho=6rho^2/D+3/e-8M_v/S.
```

After quotienting amplitude and the actual translation span, a finite low Hessian bound `a>0`
and cross norm `beta` give strict full coercivity only when `a c_rho>beta^2`. The exact comparison
eigenvalue is

```text
mu=[a+c_rho-sqrt((a-c_rho)^2+4beta^2)]/2.
```

The proof also records why an outermost `2k` stationarity equation gives `0=0`: both the self-pair
and the remaining adjoint interaction are longitudinal and the Leray projection removes them.
Independent audit re-derived every constant, probed 10,000 random complex divergence-free
coefficients for that cancellation, and returned `no actionable findings`. The random probe was a
read-only reviewer check and has no repository artifact; the analytic cancellation is the E0
claim.

### General stationary-shape tail

At E0, commits `b7104b5` and `b1ffe3a` remove finite support. If `v in H2` is a full weak stationary shape,
the first variation gives

```text
|(h,Lambda v)_E|
  <= (D/6)[4C_S(v)/S+3||v||_E/e]||h||_E,

C_S(v)=2||curl v||_L4||grad v||_L4+||curl v||_L4^2.
```

The right side is finite by `H1->L4`. Distributional Fourier/Riesz duality therefore yields
`Lambda v in H1`, so `v in H3` and `M_v<infinity`. For a general infinite-support stationary shape,
the two positive rank-one tail corrections cannot be discarded. The corrected theorem is

```text
H_v[t,t] <= -c_rho^(infinity)||t||_E^2,

c_rho^(infinity)
  = 6rho^2/D+3/e-8M_v/S
    -3||P_(>=rho)v||_E^2/e^2
    -12||P_(>=rho)Lambda v||_E^2/D^2.
```

The tail norms vanish and the first term diverges, so this constant is positive at every
sufficiently large cutoff. The Hessian is treated as an unbounded quadratic form on the `H2` form
domain. For infinite support, the valid gauge-horizontal split enlarges the low space to

```text
K_rho=L_rho+G_v,
Q_rho=K_rho intersect G_v^(perp_E),
U_rho=K_rho^(perp_E).
```

The initial independent audit found no mathematical error but required narrower closing language,
an exact regression for this enlarged split, and owned-file formatting. Commit `b1ffe3a` repaired
all three; the retry returned `no actionable findings`. The theorem proves a finite nonnegative
co-index for each hypothetical full stationary shape. It does not prove that such a shape exists,
that its finite quotient Hessian is negative, or that a local maximum supplies a dynamical exit.

### Full-bandwidth attempt

Commit `68afdff` implements the E1 campaign on every Fourier mode in the bandwidth-one cube: 13
representative modes and 52 real transverse coordinates. Its complete first-variation residual has
bandwidth two, 62 representatives, and 248 coordinates. Bandwidth two would in turn have 248 shape
coordinates and a 1,456-coordinate complete residual through bandwidth four. This overdetermination
makes exact finite-support stationarity falsifiable but also makes a naive finite-difference
residual Jacobian too expensive.

The evaluator records the physical gauge Ward identities, enstrophy-dual restricted and complete
residuals, inner/outer residuals, and refinement agreement. Restricted `log Theta` maximization is
only a start generator; candidates are ranked by the complete residual. A read-only independent
audit checked all 248 analytic gradient coordinates by centered differences, with maximum absolute
discrepancy `3.73e-9`; the durable committed regression samples one inner and one outer coordinate.
The initial audits found correct mathematics but four evidence defects: malformed structure reached
expensive replay before rejection, the worker count looked more authenticated than it was, raw
translation identities omitted `2pi/L` away from the default box, and the daemon test had a
timing-sensitive timeout. Commit `4b34afd` repairs those defects. Two independent retries returned
`go`; one of them rejected 19 malformed report classes before the replay sentinel and checked the
physical translation identity at `L=4pi` to absolute discrepancy `1.00e-10`.

The sealed command was

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src \
.venv/bin/python -m ns_persistence.experiments.full_bandwidth_stationarity \
  --random-starts 126 --iterations 240 --workers 32 \
  > research/runs/t22-b1-128-starts.json
```

The sandbox first rejected process creation before any endpoint ran. The identical command was then
run with approved local process spawning and completed in approximately three minutes. The raw
438,002-byte artifact has SHA-256
`a456cafaaf6a55430aaf121bb430000861ca4b8c1bfd863530e33d90c62c02a0`. It retains seed `22051`,
126 random starts, both known starts, 240 iterations, `nu=0.01`, `L=2pi`, search grid `N=14`,
refinement grids `N=14,26,38`, and the explicit labels `E1` and `numerical_no_proof`. The requested
worker count is separately labeled unauthenticated execution metadata; the artifact alone cannot
prove how many processes executed it.

The best endpoint was random start 81, seed 22132. It stopped after 221 iterations on line-search
failure. Its restricted quotient residual is `6.79049430875077e-8`, while its complete quotient
dual-enstrophy residual is `3.39499795328181`. The quotient inner and outer pieces are respectively
`6.79049430875077e-8` and `3.394997953281809`, so the complete failure lies entirely in generated
outer modes to displayed precision. The maximum raw gauge defect is `6.44e-15`; kinetic energy is
`1.0000000000000002`. The complete residual is `3.394997953281812` at `N=26` and
`3.394997953281811` at `N=38`. The largest weighted coordinate is outer mode `(2,0,1)`, component
2, with signed value `-1.1592220636154777`.

Across all 128 endpoints the restricted residual ranges from `1.5090982008153866e-9` to
`2.8326844086313613e-7`, but the complete residual never falls below `3.39499795328181`. Thirty
endpoints meet the restricted tolerance, 73 exhaust the iteration budget, and 25 stop at line-search
failure. Many random starts and the embedded rank-three start converge to the same displayed
`log Theta=-16.00993328460008` and outer residual. This repeated collapse suggests a highly
symmetric restricted critical shape and motivates an exact outer-leakage classification.

The live constructor validates its own candidate and refinement objects against the values it just
computed. I extracted the displayed summary with `jq` and sealed the digest, but did not invoke the
ordinary persisted-model validator on this bulk JSON: that intentionally sequential deterministic
replay is benchmarked at approximately 79 minutes on this host. Instead, after the evaluator and
exact-orbit proofs passed independent review, I reran the identical 32-worker command to
`/tmp/t22-b1-128-starts-rerun.json`. Both files are exactly 438,002 bytes, both have SHA-256
`a456cafaaf6a55430aaf121bb430000861ca4b8c1bfd863530e33d90c62c02a0`, and `cmp -s` returned
success. This closes byte-for-byte deterministic same-code replay in the present environment; it
is not an independent implementation of the numerical evaluator.

This remains a numerical finite-search null. It does not prove a positive lower bound over the
compact bandwidth-one sphere. Promotion would require an interval or exact algebraic exclusion, or
a residual enclosure plus quotient Hessian gap, negative tail and cross constants satisfying the
strict Schur inequality, a Hessian Lipschitz bound, and a Newton--Kantorovich or radii-polynomial
proof of an exact stationary shape nearby. The following theorem attempt reversed the search and
asked whether extreme Fourier sums force every positive-production finite support to leak into an
outer first-variation mode. It closed the single-triad case below and exposed the precise Beltrami
obstruction to that general strategy.

### Exact cubic orbit extracted from the campaign

Commit `a970fc5` converts the repeated numerical endpoint into the E0 theorem in
`proofs/canonical-cubic-orbit.md`. Up to signed coordinate rotations and translations, the field is

```text
u_(a,b)=V^(-1/2)(
  2a cos(y)+4b sin(y)cos(z),
  2a cos(z)+4b cos(x)sin(z),
  2a cos(x)+4b sin(x)cos(y)
).
```

It has three axis pairs, six face-diagonal pairs, no body diagonals, and genuinely rank-three
support. Independent exact sparse convolution gives

```text
K=3a^2+6b^2,
E=3a^2+12b^2,
D=6a^2+48b^2,
S=12a^2b/sqrt(V).
```

With `K=1` and `r=a/b`, the reduced derivative is

```text
d log Theta/dr
  = 8/r - 6r/(r^2+4) - 6r/(r^2+8)
  = -4(r^4-6r^2-64)/(r(r^2+4)(r^2+8)).
```

The unique positive maximum in this two-amplitude family therefore has

```text
r^2=3+sqrt(73),
a^2=(29-sqrt(73))/72,
b^2=(sqrt(73)-5)/144.
```

The stronger statement is not inferred from symmetry. The test-local oracle independently builds
all signed Hermitian coefficients, curl, nonlinear convolution, and the linearized first variation
using `Fraction` polynomial arithmetic. After clearing positive denominators, all 52 real
bandwidth-one directional numerators vanish exactly in `Q(sqrt(73))`. Thus the field is an exact
stationary point of the complete bandwidth-one truncation.

It is also an exact Galerkin ghost. Twenty-four bandwidth-two outer representatives have nonzero
first variations and their enstrophy-dual squared quotient norm is

```text
rho_B2^2=(1457+133sqrt(73))/225 > 0,
rho_B2=3.394997953281813... .
```

The other 25 outer representatives vanish exactly. Because amplitude and translation gauges have
no outer components, raw and quotient residuals agree there. The exact radical reproduces the
sealed campaign value, but the statement that 127 floating endpoints lie on this orbit remains E1.
The theorem does not prove uniqueness among all bandwidth-one critical points, a global maximum,
or continuum stationarity.

### Single-triad obstruction and the failed convex-hull route

Commit `cdacf89`, with independent-oracle repair `e64d80c`, first proved the pure-helical E0
theorem in `proofs/single-triad-stationarity-obstruction.md`. T24 strengthens the exact-support
single-triad theorem to arbitrary mixed-helicity coefficients. For a noncollinear triad
`p+q+r=0`, each helical monomial factors into a nonzero geometry factor, its three modal
coefficients, and

```text
(lambda_p-lambda_q)(lambda_q-lambda_r)(lambda_r-lambda_p).
```

For a mixed unique pair with lengths `P,Q,d`, the two complex outer covectors have fixed-input
determinants proportional to

```text
P^2 Q d(P^2-Q^2)(P^2-d^2)(a_+-a_-)^2,
P Q^2 d(P^2-Q^2)(d^2-Q^2)(gamma-delta)^2.
```

The five exact branches are: both inputs planar when `P,Q,d` are pairwise distinct; only the
`p` input forced planar when `Q=d!=P`; only `q` forced planar when `P=d!=Q`; matching helical ratios
when `P=Q!=d`; and a zero block when `P=Q=d`. Propagating these branches around an exact-support
single triad forces all three coefficients planar unless all lengths are equal. Both cases have
zero stretching. Hence positive stretching and full stationarity cannot coexist for arbitrary
mixed-helicity coefficients on one exact triad.

Exact enumeration also finds 24 signed unique bandwidth-one outer modes of absolute type
`(1,2,2)`. Their three corner polarization lines are pairwise distinct, so a nonzero corner
coefficient can coexist with at most one adjacent face-diagonal coefficient under the outer
equations. The larger-support two-unique-difference corollary remains pure-helical.

This argument does not extend by simply taking the outermost convex face. The `2k` self-pair is
always killed by the Leray projection. More strongly, an equal-length, same-helicity exposed face
is a Beltrami field whose entire top generated layer has zero first variation. Adding a small such
face above the exact positive-stretching rank-three datum preserves positive total stretching while
leaving every maximal-layer equation identically zero. Lower cross-face equations may still fail,
so this is a counterexample to the proof method, not a fully stationary field.

The next open combinatorial step is a multiply represented outer mode, where phase-indefinite
quadratic terms can cancel. The theorem does not classify general finite support, prove global
regularity, or solve the Clay problem. The 52-variable bandwidth-one problem has 196 outer real
equations, 168 of them nonzero in an exact integer basis. A proposed low-degree certificate
`S=sum ell_a DS_a` fails exactly by Fourier-character support. The middle ansatz
`KS=sum p_a DS_a` is only numerically disfavored: its E1 relative least-squares residual is
`0.5931930130`, with no retained exact rank certificate. The larger proposed exact identity
`S^2=sum r_a DS_a`, with quartic multipliers, fails exactly because an unsupported monomial has
target coefficient four and coefficient zero in every multiplier column. Commit `b473d38` records
the minimal exact replay in `proofs/bandwidth-one-multiplier-ansatz-obstruction.md`; it checks all
282,280 character-compatible quartic-times-outer-quadratic products without materializing the full
matrix. Two cheap ideal-membership routes are therefore eliminated exactly and one is numerically
disfavored; none of these results implies that a full stationary bandwidth-one shape exists.

### T24 outer-system reduction and boundary reconnaissance

Commits `e2857b5` and `2b6a482` integrate two E0 results. The mixed-helicity
[single-triad proof](../proofs/single-triad-stationarity-obstruction.md), checked by its
[independent exact oracle](../tests/test_single_triad_stationarity_obstruction.py), proves that an
exact-support single triad cannot have both positive stretching and full stationarity. Its safe
bandwidth-one consequence is only that a nonzero corner coefficient can coexist with at most one
adjacent face diagonal under the unique outer equations. It does not classify multiply represented
outer modes or general finite support.

The [outer-system reduction](../proofs/bandwidth-one-outer-system-reduction.md), independently
reconstructed in its [exact test oracle](../tests/test_bandwidth_one_outer_system_reduction.py),
starts from 98 signed outer characters and 196 real outer quadratics. The character blocks have
total exact coefficient rank 168. All 24 signed unique blocks of absolute type `(1,2,2)` reduce by
explicit radical identities to the same three support alternatives. Their corner--face incidence
graph has 32 parity solutions; exhaustive Hermitian completion gives 378 valid support strata, 32
inclusion-maximal templates, and five proper-cube rotation orbits. One maximal orbit is face-only;
the other four are corner-bearing.

The stretching split has 24 axis--corner--face (ACF) triads and 12 axis--axis--face (AAF) triads.
The `(1,2,2)` outer equations annihilate the complete ACF sum. In a corner-free field, the unique
`(0,1,2)` blocks also annihilate every AAF term, proving the exact implication

```text
q_outer=0  implies  S=0                 (corner-free bandwidth one only).
```

An independent cross-review rebuilt the 98/196/168 inventory, all 24 radical transformations, the
378/32/5 support counts, and the 48 ACF and 12 AAF cancellations with separate graph and sparse-
convolution calculations; it found no actionable defect. The focused proof tests and adjacent
single-triad tests passed, and the combined integration gate reported 262 passing tests in
138.90 seconds. These are E0 statements only in their displayed finite-dimensional scopes. The
four corner-bearing maximal orbits remain unresolved, so there is no global bandwidth-one
promotion.

The follow-up E1 campaign used seed `240202`, 256 deterministic starts, 32 requested workers, 600
iterations, and stretching floors `10^-3` through `10^-6`. Its search script has SHA-256
`10fdf9ce221cca011452e290d785558d0d32c6981726dc5dfebbda9c97763df0`; the retained report has
SHA-256 `7068bfcdbf7b0e3f31ef831f278ef829c92b1c2dd50c03866e930478aeb572e1`. The best weighted
outer quotient residual `q/S` at each floor was:

| stretching floor | `q/S` | `q` | `S` |
| ---: | ---: | ---: | ---: |
| `10^-3` | `0.32451501032123287` | `3.2451501032123296e-4` | `1.0000000000000002e-3` |
| `10^-4` | `0.31447750290192167` | `3.1447750290192204e-5` | `1.0000000000000011e-4` |
| `10^-5` | `0.3124497395011507` | `3.124497395011518e-6` | `1.0000000000000035e-5` |
| `10^-6` | `0.3120197702839647` | `3.1201977029397927e-7` | `1.000000000032096e-6` |

Production cross-checks on `N=14,26,38` bounded the maximum kinetic-energy error by
`3.3306690738754696e-16`, absolute stretching error by `1.1275702593849246e-17`, outer-coordinate
error by `6.938893903907228e-17`, analytic-Jacobian error by `7.1605048279632655e-12`, and
stretching-gradient error by `3.2837656205320087e-12`. At the smallest floor the production
weighted outer residuals were respectively `3.1201977029407065e-7`,
`3.1201977029442613e-7`, and `3.120197702916229e-7`. A fresh replay reproduced the normalized
scientific payload bit for bit, with SHA-256
`d981a663fb0eb65a443aa2a54ebf1c7917dbd88bbd5ce4c60a322fc2bc9e901a`; command and resource
metadata were excluded from that comparison.

Up to proper-cube rotation, the best endpoints approach the zero-stretching face--axis base on
`(0,1,1)` and `(1,0,0)`, while the connecting `(1,1,1)` corner amplitude tends to zero. This is a
numerical limiting pattern, not a theorem or a positive residual lower bound.

The boundary calculation is now sealed as the E0
[zero-stretching boundary theorem](../proofs/bandwidth-one-zero-stretching-boundary.md), with its
independent exact oracle in
[`test_bandwidth_one_zero_stretching_boundary.py`](../tests/test_bandwidth_one_zero_stretching_boundary.py).
The committed oracle does not import the `/tmp` reconnaissance scripts or a generated tensor. It
reconstructs the Gaussian-integer Fourier contraction and all arithmetic in
`Q(sqrt(2),sqrt(3))`.

At the same face--axis base it proves `K=1`, `S=0`, and zero for all 248 bandwidth-two first
variations. The outer linearization has rank 38 and a complete 14-dimensional kernel; the
stretching Hessian restricted to that kernel vanishes. After eliminating the energy-tangent
coordinate, 26 nonzero second-order cokernel rows have exact quadratic rank 14. Their real zero
set is exactly five noncontained linear cones with dimensions `8,7,7,7,8` before
projectivization. One correction to the reconnaissance shorthand matters: the first eight-
dimensional cone is `x2=0,r=m=0`, with `x3` free; it is not the stronger condition `z=r=m=0`.

The cubic Lyapunov--Schmidt coefficient is zero on the first two cones and factors explicitly on
the remaining three. Exact fixed-fiber 55-dimensional positive-semidefinite KKT systems give

```text
C01: 197/2025,       C10: 197/2025,       C11 witness: 197/81
```

for the squared leading quotient after higher-order corrections are optimized over each displayed
fixed tangent vector. These values are not projective cone infima.

### T25 exact zero-stretching component and canonical quartic reduction

The next exact calculation closes the first quartic layer without producing a positive quotient.
An eight-variable Hermitian polynomial oracle proves coefficient by coefficient that every field
supported on `±(0,1,1)` and `±(1,0,0)` has

```text
q_outer=0,                         S=0.
```

The seven-dimensional `C00` cone is exactly the energy tangent to this full eight-dimensional
two-mode space at the base. This is an outer-system identity: inner bandwidth-one variations may
remain, so it is not full stationarity.

The order-three systems on `C_L` and `C00` reduce to 14 and 6 exact generators. On `C_L`, with
`x2=0` and `x3` free, their coefficient ranks are `5,4,0` on an open subset of `P^7`, a
`P^5` minus `P^3` stratum, and a `P^3`. On `C00` the ranks are `6,4,0`; its two complex block
determinants are exact sums of squares, and rank 2 cannot occur. Both systems have universal exact
kernel corrections.

After fixing those corrections and one declared order-three kernel correction, the same exact
elimination proves

```text
q_2=q_3=q_4=0,                     S_3=S_4=0
```

on both canonical lifts. The `C_L` order-five cokernel has two generators

```text
y0 y2 y3 H,                        y1 y2 y3 H,
```

where

```text
H=y0^2+y1^2+(1/2)y2^2+y3^2
  +(1/4)(y4^2+y5^2+y6^2+y7^2)+(1/8)(y4-y6)^2.
```

Thus `H` is positive definite and the canonical projective zero set is the union
`{y0=y1=0} union {y2=0} union {y3=0}`, of dimensions `5,6,6`. The first branch lies in the exact
two-mode component.

This order-five factor belongs to a selected canonical lift, not the saturated noncanonical
order-three/order-four kernel-fiber ideal. Higher selected cancellations and numerical runs do not
prove that every continuation has zero stretching. At this stage saturation of those fibers and
the global cubic comparison on `C01,C10,C11` remained open.

### T26--T28 localized prime jets, parity, and the rank-three outer component

The next oracle was implemented independently inside the committed test. It uses the same
Gaussian-integer convolution and exact `Q(sqrt(2),sqrt(3))` row elimination as T24--T25, but does
not import the reconnaissance scripts or their printed coefficient tables.

Call the genuine canonical order-five branches `Y2={y2=0}` and `Y3={y3=0}` and localize away
from `(y0,y1)=(0,0)`. The removed locus is only the tangent overlap with `C00`; its unsaturated
higher fibers remain separate. At compatibility orders four through nine, both localized branches
have 14 exact cokernel rows. Each saturated ideal is a five-generator prime graph ideal

```text
<G_n,c5,c6,c11,c12>,
```

where `G_n` is affine-linear in the fresh `c2` coordinate with nonzero constant coefficient. The
primary term counts and coefficients are

```text
n:            4             5              6              7
terms:        2             5             18             55
[c2]G_n:   sqrt(3)/4   -3sqrt(6)/8    3sqrt(3)/32   -3sqrt(6)/64

n:            8              9
terms:       170            470
[c2]G_n:  3sqrt(3)/128  -9sqrt(6)/1280.
```

Exact graph substitution kills all 14 rows at every listed order and leaves eight free kernel
coordinates per order. The compatible-data dimension through `q8` is therefore `7+6*8=55`.
This is not a conventional full degree-eight jet dimension: adjoining the fresh 13-dimensional
order-eight kernel gives 68. Through `q9` the compatible-data dimension is 63, while a full
degree-nine truncation with its fresh kernel would have dimension 76. Order ten is the first
unclosed compatibility equation.

The 170-term `G8` hashes are

```text
Y2 46c1540f98831ea1632e9333b3691abfd8c0ad1a6bb24b0df1bbcc040d8ac9e0
Y3 625c87d8c52277a3b34e0dbef538daa1ac0049121cb8fc684e3c1f3ad3046c92
```

and the 470-term `G9` hashes are

```text
Y2 ec3990bc310d12ff992b60b5782b80502e13452f367bbb6ffa3ee62becc67031
Y3 b32f058eba185139b1a9b2671732b3aeb92f3c2d042f8405cbe135b51a04ce6b
```

with the serialization defined in the proof. The test reconstructs and hashes the polynomials,
then checks their substitutions against the original rows; it does not merely compare one copied
printout to another.

A separate exact observation explains every stretching cancellation. All constructed coefficients
use active modes with `k_x+k_y` odd. Translation by `pi(1,1,0)` sends such a field to its negative.
Since stretching is translation invariant and cubic, it is identically zero on the entire parity
subspace. This is an all-orders numerator theorem, not an all-orders compatibility theorem.

Finally, the `Y2` tangent belongs to an exact eight-real-dimensional outer-system component `U`
supported on coordinates

```text
(0,1,-1):2,3,       (0,1,1):2,3,       (1,0,0):0,1,2,3.
```

Direct polynomial contraction gives `q_outer=0` and `S=0` on all of `U`. Its unit-energy tangent
at the base is exactly `Y2`. The three wave vectors have determinant of absolute value two, so
generic members have rank-three Fourier support. Active inner derivative rows remain nonzero, and
an explicit axis--face interaction generates a nonzero `(1,1,1)` velocity component. Thus `U` is
not dynamically invariant and is not full bandwidth-one stationarity.

These results still do not provide an induction for the prime graph pattern, convergence of a
formal curve, a neighborhood residual gap, a full bandwidth-one classification, a continuum
extremizer, regularity or blowup, or a solution of the Clay problem.

### T29--T30 global bandwidth-one outer-system no-go

The four corner-bearing maximal support orbits left open in T24 were resolved by exact support
propagation, and the coordinate boundaries were then exhausted rather than inferred from those
dense cells. The theorem now covers every real Hermitian divergence-free field supported on the
nonzero modes in `{-1,0,1}^3`:

```text
q_outer=0  implies  S=0                 (all bandwidth-one supports).
```

The proof still uses only the 196 first variations in the 98 absent modes through bandwidth two.
These are necessary outer equations, not the inner stationarity equations.

Starting from the sealed `(1,2,2)` real radical, the exact Hermitian support inventory is

```text
378=64 corner-free + 314 corner-bearing.
```

On each exact corner-bearing stratum, selected coefficient vectors are nonzero. Repeated exact
restriction of the outer rows eliminates 269 supports:

```text
two independent projective line constraints     144
nonzero scalar monomial                         103
incompatible bilinear projective lines           22
                                                  --
                                                  269
```

The propagation uses only primitive integer polynomials, exact two-by-two ranks, and nonzero
perfect-square left and right bilinear resultants. Opposite-mode line assignments are checked for
Hermitian compatibility at every step. It admits a nonaxial deduction only from a complete row
with no surviving axial monomial; mixed rows are never truncated by setting their axial terms to
zero. No floating-point threshold enters the classification.

All four previously open dense rotation types are infeasible. Three representatives have direct
nonzero scalar rows

```text
F4C8: 480 c_(-1,-1,1)c_(1,-1,1),
F6C4:  16 f_(-1,-1,0)c_(1,-1,1),
F6C6:  24 c_(-1,1,-1)c_(1,-1,-1).
```

For `F8C2`, two rows on the same selected face reduce to coefficient vectors `(11,-26)` and
`(1,-4)`, whose determinant is `-18`. The face would have to vanish, contradicting the stratum.

Exactly 45 supports survive propagation. Their 19 inclusion-maximal members form full proper-cube
rotation orbits of sizes 1, 6, and 12. Fifteen survivors have a structurally zero restricted cubic.
For the other 30, every nonaxial vector is on an exact rational line. The remaining outer rows give
signed-axis rank patterns, up to rotation,

```text
(2,2,2,2,1,1),       (2,2,2,2,1,1),       (2,2,2,2,2,2).
```

Substitution of the rank-two zeros and rank-one kernel lines into the independently reconstructed
184-term cubic gives the zero polynomial in every case. Thus `15+30=45`, closing every boundary
support as well as every dense support.

The committed test oracle derives the tensor, all outer rows, all 378 supports, every propagated
line, all rotation images, the axis ranks, and the final cubic reductions locally. It imports no
temporary artifact and adds no SymPy dependency. Its compact classification summary has SHA-256
`e4d04472751081c415890f23f5e9a9dcdc89d1acf8989445a71a7a5bc3f74167`.

An independent hostile reconstruction used a different integer transverse basis and reproduced
the `378/64/314`, `144/103/22`, `45/19`, and `15/30` counts, all rotation closures, and all final
cubic zeros. It found no actionable defect. This raises confidence in the finite polynomial
theorem but is not a proof-assistant formalization.

The exact boundary remains strict. This result does not classify the inner stationary equations,
does not extend to bandwidth two or arbitrary finite support, and gives no increasing-bandwidth or
continuum compactness estimate. It proves neither global regularity nor blowup and does not solve
the Clay Millennium problem. The next support-elimination problem begins at bandwidth two.

## 2026-08-25 — Bandwidth-two sparse-support checkpoint

### Generalized exposed-edge geometry and the five-representative theorem

All statements in this checkpoint use exact signed support `K=-K` and the complete potentially
nonzero absent set

```text
A(K)=(-(K+K)) minus (K union {0}).
```

The set includes holes inside `B_2`; checking only an exterior shell is insufficient. The outer
system means that both transverse components of `DS(u)` vanish at every character in `A(K)`. This
is a necessary subsystem of full stationarity, not the occupied-mode equations.

Commit `93add0d4ae0205bf46cd6bb0a7c0e2e80f996aac` first recorded the support-clean edge
obstruction. Commit `2c5322c97bd09bba8a05a9c318a539271db7ed69` repaired its fixed-ray
stationarity scope to require `S(v) != 0`. Commit
`098a5f9b9e28d61c941eef0442059c9943e86eb6` then promotes the generalized
[nearest-supported-point theorem](../proofs/finite-support-clean-edge-obstruction.md), whose proof
SHA-256 is `49e66d66dd895d4f2a0860e7cebf505e630b2e84594434b00884a3ac0a968d7b`.
Let `p` be a vertex of a full-dimensional centrally symmetric support polytope, let `E` be an
incident exposed edge, and let `q` be the nearest other supported point to `p` on `E`. An exposing
functional and minimal affine edge parameter prove that `p+q` is absent and `{p,q}` is its unique
unordered supported representation, even when other support points populate `E`.

If `|p|`, `|q|`, and `|p+q|` are pairwise distinct, the mixed-helicity block forces
`u_p in span_C{p,q}` under the actual-absent outer equations. Two incident generic edges with
nearest points `q,r` and `det(p,q,r)!=0` impose distinct radial planes and contradict exact
support. The vertex corollary is deliberately weaker than saying every full-dimensional vertex is
excluded: all generic incident-edge radial planes must coincide, while every remaining independent
direction must lie on a length-degenerate branch. Full-dimensionality supplies an independent
incident pair but does not guarantee that both edges are generic. An exact populated-edge witness
with squared-length triples `(4,2,10)` and determinant two verifies that support-cleanliness is not
required.

Commit `a8928c5703f968613f3c4931aa44db5ece278e86` proves the E0
[five-representative bandwidth-two theorem](../proofs/bandwidth-two-five-support-obstruction.md),
with proof SHA-256 `a677e6093e55e78d1d907dce37c6603e04912fb1e400751461bd7f901c8d8ff9`:

```text
DS|A(K)=0  implies  S=0
```

for every real Hermitian divergence-free exact support in `B_2` with at most five positive
representative modes. Of `C(62,5)=6,471,002` five-pair supports, 878,526 contain a noncollinear
triad and 5,592,476 do not. The contributing class splits into 771 all-even reductions, 874,503
immediate closures, and 3,252 raw survivors in 190 proper-cube orbits. The final orbit closure is

```text
all active triads zero                         50
distinct pair planes force a zero mode       140
unresolved                                     0
```

The same oracle independently reconstructs the dense exterior inventory. The full `B_2` cube has
62 positive representatives, 124 signed modes, and 248 Hermitian real coordinates. Its
`B_4\B_2` exterior has 302 positive representatives, 604 signed characters, and 1,208 real rows;
the exact complexified row rank is 1,180.

This census is not a dense no-go theorem. A separate local result fixes an explicit dense `B_1`
core with stripped cubic `S_tilde/i=7114`. Its `1,208 by 196` exterior-versus-shell Jacobian has a
nonzero 196-row minor modulo `1,000,000,007`, so the Jacobian is injective over the rationals and
reals. Norm equivalence and the quadratic remainder then prohibit sufficiently small nonzero shell
thickenings near that core. The core already has a nonzero actual-support shell row, so the result
is a local no-thickening obstruction, not an existence or classification claim.

### Six-representative closure and integrated seal

Commit `cf51bf2638a8ed7b01807c2922dafe80d1686f90` extends the E0 outer implication through six
positive representatives. The proof SHA-256 is
`393d3bfa268cf90bf670aa87d9e3c325fba77e5963e9292ea377cd850631ead4`.
The complete support universe is

```text
C(62,6)=61,474,519
15,678,039  contain a noncollinear triad
45,796,480  contain no noncollinear triad
```

The no-triad class has no nonzero incompressible stretching monomial. Constructive enumeration of
the triad-containing class gives

```text
     1,417  all-even bandwidth-one reductions
15,563,102  supports whose active triads close immediately
   113,520  raw survivors
     5,191  proper-cube survivor orbits
```

The orbit-size ledger is `3:4, 6:76, 12:801, 24:4,310`. Rebuilding the complete actual absent set
and every generic unique block on each orbit gives the first certificate split

```text
distinct pair planes force a zero mode     4,959
all active triads have zero stretching       222
initially unresolved                           10
```

Of the 4,959 conflict orbits, 4,939 also have the local populated-edge certificate; the other 20
need the general incidence graph. The ten provisional exceptions consist of nine rank-two
supports and one rank-three support. Exact restricted tensors close them as four identically zero
cubics, three singleton-row eliminations, two Hermitian magnitude cycles, and one rank-three sign
contradiction. The first-stage orbit ledger SHA-256 is
`d7cc918c5bd4bb3417cf003c989395b726b248db732634e56adf687d6df8f0e1`; the complete ten-orbit
certificate ledger SHA-256 is
`d38a57ed861ab6d99113fbd2b28448e55f8060c45b360cd10c5aabd1c733195e`.

Independent hostile enumeration and tensor checkers reproduced the six-pair census, orbit and
stabilizer ledger, actual-absent signs, first certificates, every restricted row, and every cubic
term. A separate integration review decoded both Hermitian cycles and the rank-three sign system
from the raw coordinate tables and reported no actionable finding. The five-pair and generalized
edge packets also received independent mathematical and code review before promotion.

The orchestrator's full integrated gate at this checkpoint reported `294 passed in 508.26s`, with
clean full-tree Ruff, mypy, and diff checks. This is orchestrator evidence; it is recorded here
rather than rerun as part of this documentation-only commit.

The truth boundary is unchanged. The support theorems are unconditional implications for the
defined `DS`-outer system. Their use as necessary conditions for stationarity of the fixed-ray
saturation functional requires `S(u) != 0`, especially the physical positive-production branch
`S(u)>0`; when `S=0`, the derivative of its `S^4` numerator vanishes without requiring `DS=0`.
None of these results supplies the inner stationary equations, a dense `B_2` classification,
arbitrary finite-support control, an increasing-bandwidth compactness estimate, regularity, or
blowup. No Clay-problem solution is claimed. Seven positive representatives are the next ongoing,
unpromoted frontier; no seven-pair candidate is recorded here as a theorem.

## 2026-08-25 — Seven-representative bandwidth-two checkpoint

### Exact theorem and support census

Commit `4ed547fd146969c22d11ece7d43d28f925d7960d` extends the E0 bandwidth-two
outer-system obstruction through seven positive Hermitian representatives. For every real
Hermitian divergence-free trigonometric polynomial with exact signed support `K=-K` contained in
`B_2` and at most seven positive representatives, the theorem is

```text
DS|A(K)=0  implies  S=0,

A(K)=(-(K+K)) minus (K union {0}).
```

The actual absent set includes holes inside `B_2`; the verifier does not replace it by an exterior
shell. The committed C++20/OpenMP verifier directly visits the complete seven-support universe:

```text
C(62,7)=491,796,152
292,938,609  contain no noncollinear triad
198,857,543  contain a noncollinear triad
      1,603  all-even triad-containing supports
196,201,108  supports whose active triads all close locally
  2,654,832  raw survivors
    113,595  proper-cube survivor orbits
```

There are 113 further all-even supports in the no-triad branch, giving all
`C(13,7)=1,716` all-even seven-subsets. The contributing all-even branch reduces to the sealed
bandwidth-one theorem. The proper-cube orbit ledger is

```text
orbit size  3:       8
orbit size  6:     270
orbit size 12:   5,535
orbit size 24: 107,782
```

Its weighted sum is exactly 2,654,832. The complete generic-pair incidence pass splits the 113,595
orbits as

```text
distinct pair planes force a zero mode      113,156
all active triads have zero stretching          407
provisional exceptions                            32
```

The rank split is 436 rank-two and 113,159 rank-three orbits. A convex-hull reconstruction gives
the local populated-exposed-edge certificate for 112,803 of the 113,156 conflicts; the remaining
353 require the general incidence graph. The deterministic 32-record frontier SHA-256 is

```text
65987e96cc350431355845405301c68b0a3f1174dd5c9605dd24cb378dadaafe
```

### Exact closure of the 32 exceptions

The frontier contains 29 rank-two and three rank-three proper-cube orbits. An independent Python
tensor engine reconstructs both transverse derivative components at every character in `A(K)` and
recovers stretching as one-third of the contracted first variation. It closes the rank-two cases
as

```text
 5  restricted stretching polynomials identically zero
24  singleton absent rows eliminate every stretching monomial
```

In each of the three rank-three cases, selected singleton rows force both transverse coordinates
of one supported mode to vanish, contradicting exact support. Across all 32 cases, the independent
engine reconstructs 626 nonzero restricted outer rows and 138 nonzero restricted stretching
terms, including Hermitian conjugate signs. The complete certificate serialization SHA-256 is

```text
2813e5c16a15cc0e80e6b772181dd276cda31521bb596e3192f789d85bd1cf18
```

The zero-coefficient branches reduce to the sealed six-representative theorem, and the all-even
branch reduces to the sealed bandwidth-one theorem. Together with the no-triad branch and direct
size-seven census, these dependencies cover every exact support size from zero through seven.

### Verification and review

The proof packet records three separate hostile reconstructions: a full C++ census, an independent
geometry/orbit audit, and an independent raw-tensor implementation. The committed verifier also
checks every weighted orbit identity and expected census count before emitting its deterministic
frontier. An independent code and mathematical review of the integrated packet reported no
actionable finding.

This documentation worktree reran the focused packet gate from commit `4ed547f`:

```text
pytest -p no:cacheprovider tests/test_bandwidth_two_seven_support_obstruction.py -q
    3 passed in 4.53s
ruff check --no-cache tests/test_bandwidth_two_seven_support_obstruction.py
    all checks passed
mypy --cache-dir=/tmp/ns-b2-seven-docs-mypy-cache tests/test_bandwidth_two_seven_support_obstruction.py
    no issues in 1 source file
two adjacent README/journal scope tests
    2 passed in 0.15s
README structural and local-target audit
    passed with no findings
git diff --check
    no output
```

The exact gate uses no NumPy or SciPy conclusion, imports no temporary artifact, and commits no
binary or giant discovery ledger.

### Truth boundary and next frontier

The theorem concerns only the defined absent-mode subsystem. Its use as a necessary stationarity
condition for the fixed-ray saturation functional requires `S(u) != 0`, especially the physical
branch `S(u)>0`; when `S=0`, differentiating the `S^4` numerator does not force `DS=0`.

Therefore no exact-support solution with `S!=0` exists inside `B_2` with seven or fewer positive
representatives. Eight positive representatives are the first unresolved sparse-support size.
This does not classify dense `B_2`, occupied-mode equations, full stationarity, arbitrary finite
support, continuum extremizers, or any increasing-bandwidth limit. It proves neither global
regularity nor blowup and does not solve the Clay Millennium problem.

## 2026-08-25 — Eight-representative bandwidth-two checkpoint

### Support-independent edge and shell theorem

Commit `95585bc57804d9af5ed7ac0ddfb50fb9c91d0b9e` strengthens the E0
[nearest-supported-point proof](../proofs/finite-support-clean-edge-obstruction.md), whose promoted
SHA-256 is `4084d29a590f329e71dad82b59510f253f15e3d4e0b27b8b29f5ee6bca8e9cfe`.
The algebraic step no longer needs all three lengths to be pairwise distinct. For any
noncollinear unique supported pair `{p,q}` producing an absent sum, the one-sided implication is

```text
|p| != |q| and |p| != |p+q|  implies  u_p in span_C{p,q}.
```

The symmetric implication at `q` uses only `|q|!=|p|` and `|q|!=|p+q|`. In particular, the first
conclusion remains valid when `|q|=|p+q|`; no helicity coordinate is divided out. A hostile
Cartesian expansion checks the formerly omitted squared-length triples `(4,2,2)` and `(2,4,2)`
directly from the fully symmetrized cubic tensor.

Combined with the nearest-point lemma for populated exposed edges, the one-sided result gives a
vertex-shell condition. At every vertex `p` of a rank-three `DS`-outer support, all `p`-generic
incident radial planes coincide, and some incident nearest supported point `q` must satisfy

```text
|p|=|q|  or  |p|=|p+q|.
```

For a corner `p=(+-2,+-2,+-2)` of `B_2`, the second alternative would require three integer
squares in `[0,4]` to sum to 12, which forces `q=0`. Since zero is excluded, every supported
corner vertex of a rank-three `DS`-outer support must have an incident nearest supported point on
the same length shell, hence another corner. This is a necessary support-incidence condition, not
a classification of bandwidth-two supports.

### Exact eight-representative theorem and census

Commit `cb3f0f37f2f424a2ed34f6f04de217df63f891e9` proves the E0
[eight-representative bandwidth-two theorem](../proofs/bandwidth-two-eight-support-obstruction.md),
whose proof SHA-256 is `8d2932e87cc201912205a151741f163ece5551a8ec335b10745a90deab96786a`.
For every real Hermitian divergence-free exact support `K=-K` in `B_2` with at most eight positive
representatives,

```text
DS|A(K)=0  implies  S=0,

A(K)=(-(K+K)) minus (K union {0}).
```

The committed direct C++20/OpenMP verifier visits the entire eight-support universe rather than a
triad-owned shard union:

```text
C(62,8)=3,381,098,545
1,907,446,919  contain a noncollinear signed triad
1,473,651,626  contain no noncollinear signed triad
   45,800,223  survive the first exact filter
    1,923,744  proper-cube survivor orbits
```

The proper-cube orbit sizes are `3:13`, `6:846`, `12:29,511`, and `24:1,893,374`; their weighted
sum is exactly 45,800,223. Rebuilding the complete actual absent set and generic unique-pair
incidence on every orbit gives

```text
1,923,347  distinct pair planes force a zero supported coefficient
      305  every active non-equal-shell triad has two planar endpoints
       92  provisional frontier orbits
1,923,744  total
```

The first two classes have zero stretching or contradict exact support. The first filter's 1,260
all-even triad-containing supports reduce to the sealed bandwidth-one theorem; the zero-coefficient
branches reduce to the sealed theorem through seven representatives.

### Exact closure of the 92-orbit frontier

An independent raw tensor engine reconstructs every actual-absent character, both transverse
rows, Hermitian conjugate signs, and the restricted stretching polynomial for all 92 frontier
orbits. It matches 1,746 nonzero restricted outer rows and 354 nonzero restricted stretching
monomials. The frontier contains 90 rank-two and two rank-three orbits, and closes exactly as

```text
17  rank-two restricted stretching polynomials vanish identically
70  rank-two cases close by Hermitian singleton propagation
 2  rank-three cases zero both coordinates of an exact-support mode
 3  rank-two residual systems have impossible squared-magnitude identities
92  total, all closed
```

The three residual systems reduce respectively to

```text
768 |t|^2 = -99 |v|^2,
256 |t|^2 = -35 |v|^2,
(1216/40) |alpha|^2 = -17.
```

Their zero branches are checked separately and also kill every stretching monomial. The sealed
certificate hashes are

```text
684a37819c3c5b19777f8fd968cbf940db64c8ae3c40b6b830550e00dae31f07  92-orbit frontier
b6eda84779a4dfe36cb9fc39e489ace0e0ae9def83437cc3e01c7074397debfc  tensor serialization
e0fdeb055d1a2eaa37e5893befacac859d44f591613f26189e5af650169e948a  residual-cycle serialization
8645bc1d3a5fb0fdba30ea98baacfae42f3f512bba2a4194f0bfc19ff4e57a0a  raw-survivor stream
10cacf4faec34535d99bc4fe6420ebce7c8320014047fbe9ee4780f514b7be0a  primary/hostile orbit pairs
```

### Independent review and sanitizer gate

An independent mathematical and code review reproduced the complete census, actual-absent sets,
proper-cube canonicalization, orbit weighting, all 92 tensor certificates, both exact-support
contradictions, and the signs and zero branches of the three residual systems. It reported no
actionable finding. The bounded review recorded

```text
focused exact gate                         3 passed in 88.42s
maximum resident set                      519,208 KiB
Ruff and mypy                             passed
C++20/OpenMP with strict -Werror          passed
full exhaustive UBSan/bounds run          passed in 2:55.10
UBSan frontier SHA-256                    684a37819c...dae31f07
```

The sanitizer run reproduced the deterministic frontier byte-for-byte. The bounded reviewer did
not rerun the full repository suite. The committed verifier uses 64-bit masks and global counters,
thread-local OpenMP accumulation, and no floating-point conclusion. It has no runtime dependency
on the external discovery artifacts and commits neither a binary nor the 45.8-million-record raw
survivor stream.

### Truth boundary and unpromoted size-nine reconnaissance (historical)

The theorem is exact but finite-dimensional. It concerns only the complete absent-mode `DS`
subsystem for exact support in `B_2`. Its implication for stationarity of the fixed-ray saturation
functional requires `S(u)!=0`, especially the physical branch `S(u)>0`; the `S=0` branch does not
force `DS=0`. It supplies no occupied-mode classification, dense `B_2` theorem, arbitrary
finite-support estimate, continuum compactness argument, or dynamical control. It proves neither
global regularity nor blowup and does not solve the Clay Millennium problem.

At that checkpoint, nine positive representatives were the first unresolved support size. A
direct exact raw-filter census had completed outside the promoted repository certificate:

```text
C(62,9)=20,286,591,270
  612,378,243  raw first-filter survivors
  612,142,827  have at least one size-eight raw-survivor parent
      235,416  have no such parent
```

These size-nine counts are work in progress only. They have not yet been promoted into a
repository-native deterministic gate, reduced to proper-cube orbits, classified by the complete
outer equations, or independently reviewed as a theorem. No size-nine exclusion is claimed.

This was the correct boundary immediately after the eight-representative checkpoint. It is
superseded by the independently reviewed size-nine result below and is retained to preserve the
chronology of the audit trail.

## 2026-08-25 — Rank-three nine-representative bandwidth-two checkpoint

### Exact theorem and unchanged variational scope

Commit `772b920` promotes source commit `51b5e265` and proves the E0
[rank-three nine-representative theorem](../proofs/bandwidth-two-nine-rank-three-obstruction.md).
For a real Hermitian divergence-free exact support `K=-K` in `B_2`, if `K` has at most nine
positive Hermitian representatives and spans rank three, then

```text
DS|A(K)=0  implies  S=0,

A(K)=(-(K+K)) minus (K union {0}).
```

This is an exact statement about the complete actual-absent subsystem. Its application as a
necessary condition for stationarity of the fixed-ray saturation functional requires `S!=0`, in
particular the physical branch `S>0`. When `S=0`, the derivative of the `S^4` numerator vanishes
without forcing `DS=0`.

The result does not cover rank-two nine-representative supports. It does not classify occupied
equations, full stationarity, arbitrary rank-three size-ten supports, dense `B_2`, arbitrary
Fourier bandwidth, continuum extremizers, dynamics, regularity, or blowup. It is not a solution of
the Clay Millennium problem.

### Direct census, bounded generation, and proper-cube classification

The independent direct nine-loop census partitions the complete universe as

```text
C(62,9) = 20,286,591,270  total supports
          14,431,987,643  contain a noncollinear signed triad
           5,854,603,627  contain no noncollinear signed triad
                     712  are all-even and contain a triad
          13,819,608,688  are killed by the first exact triad filter
             612,378,243  survive that filter
```

The promoted verifier does not depend on that 20.286-billion loop. It freshly reconstructs the
45,800,223 raw size-eight parents in 1,923,744 proper-cube orbits, emits 103,882,176 extensions,
and obtains 25,573,784 distinct child orbits. A separate bounded-witness generator covers every
raw nine-support without a raw size-eight parent:

```text
   818,082  shield-option products
11,831,958  distinct generated candidates
   235,416  labeled raw survivors without a raw parent
     9,820  proper-cube no-parent orbits
```

Together the two paths reproduce the direct raw count and decompose it as

```text
612,142,827  raw labeled supports with a raw parent
    235,416  raw labeled supports without a raw parent
612,378,243  raw labeled supports
 25,583,604  proper-cube raw orbits.
```

The proper-cube orbit distribution is

```text
orbit size  3:         23
orbit size  4:         22
orbit size  6:      2,183
orbit size  8:          1
orbit size 12:    132,335
orbit size 24: 25,449,040.
```

Its weighted sum is exactly 612,378,243. Expanding all 24 rotations gives the independent
commutative fingerprint
`44db6883919d79979d850a781d65dfd15f249d4f9a30c31695cadf376c051d59`.

Reconstruction of every actual-absent output and generic unique-pair block yields

```text
rank two:             0 plane conflicts, 61 all-active-triads-zero, 125 frontier
rank three: 25,583,415 plane conflicts,  0 all-active-triads-zero,   3 frontier
overall:    25,583,415 plane conflicts, 61 all-active-triads-zero, 128 frontier.
```

The populated exposed-edge certificate already closes 25,543,624 of the conflict orbits. The
128 sorted frontier masks have orbit sizes `4:3`, `6:20`, and `12:105`, and SHA-256
`46de80f90792676ecf30ea30d8b1639df515b2d3101ac349af5c27f81ec6bbdb`.

### Tensor closure and exact rank-three endpoint

An independently written Python tensor engine reconstructs both transverse rows at every
actual-absent character, all six cubic variation placements, forced radial-plane bases,
Hermitian signs, and the restricted stretching polynomial. Across the 128 frontier records it
finds 4,412 nonzero restricted outer rows and 1,260 nonzero restricted stretching monomials:

```text
13  restricted stretching polynomials vanish identically
65  singleton propagation kills every stretching monomial
 3  exact-support contradictions
47  residual rank-two systems
```

The only rank-three records are sorted indices 124, 126, and 127. Records 124 and 127 force both
transverse coordinates of one supported mode to zero. Record 126 leaves a singleton outer row
whose two factors are nonzero by exact support. These are contradictions, closing the theorem.
All 47 unresolved tensor systems are rank two and are outside the rank-three statement. The exact
tensor serialization has SHA-256
`9c4fd6240ab1d3f504fd2401ec68c83520615b9da0cd4d8b8409f12edcc367ed`.

### Sharp rank-two outer counterexample

The same packet contains a nine-positive-representative field supported in the plane `x=0`.
Every one of its 18 signed coefficients is nonzero and transverse, so the support is exact and the
field is rank-two 2D3C. Its complete actual-absent set has 42 signed characters. Two independent
exact engines check

```text
 84  Cartesian complex transverse outer rows
 84  real Hermitian curl/convolution/Leray derivatives
168  exact absent-mode checks, all zero.
```

The physical stretching is

```text
S(u)  = -172,974,204,
S(-u) =  172,974,204.
```

The stripped cubic sum is `172,974,204 i`; restoring the Fourier curl factor multiplies by `i`
and gives the displayed negative physical sign. Global coefficient negation preserves the
quadratic outer equations and reverses the cubic sign.

This field is not a stationary extremizer. At the occupied Hermitian sine direction on `(0,0,1)`
with positive coefficient `(0,-i,0)`, exact differentiation gives

```text
DE=0,  DD=0,  DS=492,804.
```

Thus no two-multiplier equation `DS=lambda DE+mu DD` holds. The field is globally regular by
2D3C invariance; its role is only to prove that the unrestricted outer theorem through eight
representatives is sharp at nine. It is not blowup evidence.

The discovery counterexample serialization has SHA-256
`c2566771fccf06485bc812c01b82d70154f83d67fd874ee9d280a5f9cdcd1908`. An independently written
hostile source has SHA-256
`a9683e1f92cc43425ea7b6feb94e585f8975d42ed9c623cb821ffcf43a235db3`; the committed tests depend
on neither temporary artifact.

### Review and promoted verification

Independent mathematical and code review of `772b920` returned no actionable findings. The
reviewer reran the committed augmentation verifier from an empty frontier output in `114.62s` at
approximately `2.1 GiB` resident memory and reproduced the 128-record frontier hash. It did not
rerun the separate 20.286-billion-support hostile loop, but checked the exact source and output
hashes recorded in the proof:

```text
f05a5cccff7467d85e0124d9bfc33f47372e96cdb0e62760020c67b3dcd301ae  direct-census source
cd3c048591d0fcf649b6e371c40ad5fab03c86d07995fc6852a4f8ad63b77f46  direct-census output
```

The bounded verification record is

```text
focused exact gate                                      4 passed in 121.26s
C++20/OpenMP -Wall -Wextra -Wpedantic -Wshadow -Werror  passed
Ruff, mypy, and diff checks                             passed
independent review                                      no actionable findings
```

### Geometry of the rank-two outer component

Commit `21fe5d6` promotes source commit `7266c156` and proves the E0
[component theorem](../proofs/bandwidth-two-nine-component-obstruction.md) through the exact
counterexample. Generic unique-pair rows force six normal coordinates to zero. On the remaining
exact-support torus, the six positive-character binomials have the complete parametrization

```text
b   = i tau a^2,
c   = (16i tau/9)n conj(a),
f   = 2i tau ma,
g   = (22i tau/27)n^2,
h   = (16i tau/9)mn,
ell = i tau m^2,
```

where `(a,n,m)` lies in `(C without {0})^3`, `(p,d,e)` lies in `C^3`, and nonzero `tau` is real.
The inverse recovers `tau=-ib/a^2`, so this is a smooth birational real 13-dimensional component.
The exact real outer Jacobian at the integer point has rank 23 in 36 coefficient coordinates.

The full physical stretching formula is

```text
S = 2 Im[n(a conj(e) + p conj(m))]
    + (32 tau/9)|n|^2(|a|^2-|m|^2).
```

At the occupied mode `(0,0,2)`, the normal variation has

```text
DE_N=DD_N=0,
DS_N=(8 i tau/3) conj(m)n conj(a).
```

The `DS` covector is nowhere zero because `tau,m,n,a` are nonzero on the exact-support torus. It
rules out Euler--Lagrange stationarity of `theta_max` everywhere on this component where `S!=0`.
At `S=0`, differentiating the `S^4` numerator does not imply `DS=0`; the covector remains nonzero,
but no `theta_max` nonstationarity conclusion is drawn there. At the integer point the positive
and negative Hermitian characters combine to the physical unit derivative `DS=-1,314,144`.

The independent discovery artifacts are recorded only as provenance; the committed tests rebuild
the result exactly:

```text
5ffbb3a029c7f9f3516c6aaff8a942ea41e83736fe1a42ecb11e58cd69830651  component source
739d1bde7da762daad8561bce3253b522203aa07fce8269fc9884d50786a544d  component output
```

### Complete no-one-mode rank-three lift

There are exactly 50 positive off-plane representatives in `B_2`. Under the four-element proper-
cube stabilizer of the rank-two support they form 18 extension orbits, with sizes

```text
2 orbits of size 1, 8 of size 2, 8 of size 4.
```

Every extension has 80 signed actual-absent characters and 36 unique mixed signed outputs. For
each possible new mode, two pair blocks force the new coefficient into two radial planes whose
intersection is its wavevector line; incompressibility then forces that coefficient to zero. The
100 exact pair certificates cover all 50 modes and allow all nine old coefficients to vary.
Therefore no exact rank-three ten-representative outer solution is obtained by adjoining one
off-plane representative to this particular component.

This theorem is family-specific. It does not classify arbitrary rank-three size-ten supports and
is not evidence that the complete size-ten census will close. Its final discovery artifacts are

```text
a02607c7a78df30faafa273abff3bb7d870a4429af4a03f8202fc8efad7c9fc6  lift source
5241f26a0a70be580d9e357d1d58ba2f8ac269dccf2a0bb1ba7bbcf8ee2c5b99  lift output
```

Independent review of `21fe5d6` returned no actionable findings. It independently recovered the
rank-23 real Jacobian in 36 variables, checked two hostile component parameter points, and checked
all 50 lifts through 18 orbits, 100 selected pair certificates, and 400 exact Cartesian rows. The
bounded packet gate reported

```text
focused exact gate             5 passed in 0.85s
Ruff, mypy, and diff checks    passed
independent review             no actionable findings
```

### Method boundary and next frontier

The bounded-witness proof does not claim a parity-gated global minimal-seed bound of nine. Its
structural bound is ten because deleting a single odd representative can expose an all-even seed.
An auxiliary 35,035-support check found no exceptional deletion-minimal survivor, but it is not a
committed dependency and is not evidence for a stronger theorem.

At that checkpoint, the next finite frontier was arbitrary rank-three size-ten support in `B_2`.
Its exact census still had to handle multiply represented absent sums together with every other
surviving incidence pattern. The one-mode lift theorem closed only extensions of the displayed
nine-mode rank-two support and did not cover that census. Dense `B_2`, arbitrary bandwidth,
arbitrary finite support, occupied stationarity, continuum compactness and coercivity, dynamics,
regularity, blowup, and the Clay Millennium problem all remained open.

This was the correct boundary immediately after the rank-three size-nine checkpoint. It is
superseded by the repository-certified rank-three size-ten result below and is retained as a
chronological record.

## 2026-08-25 — Rank-three ten-representative bandwidth-two checkpoint

### Exact theorem and parity completeness

Commit `b718da9` promotes source commit `ce92118` and proves the E0
[rank-three ten-representative theorem](../proofs/bandwidth-two-ten-rank-three-obstruction.md).
For a real Hermitian divergence-free exact support `K=-K` contained in `B_2`, if `K` has at most
ten positive Hermitian representatives and spans rank three, then

```text
DS|A(K)=0  implies  S=0,

A(K)=(-(K+K)) minus (K union {0}).
```

The actual-absent set includes every hole reached by the quadratic convolution, not only an
exterior shell. The theorem is an exact finite-dimensional implication for this outer system.

The size-nine fixed-witness proof left one possible deletion-minimality loophole: a size-ten
support with nine all-even representatives and one parity-critical odd representative. The
committed verifier exhausts all

```text
C(13,9) * 49 = 35,035
```

such supports. Exactly 18,854 pass the complete raw predicate and zero are deletion-minimal.
Therefore every mixed-parity raw size-ten support has a raw size-nine parent. A one-parity active
support is all even and reduces to the sealed bandwidth-one theorem; no-triad and equal-shell
active-triad branches have zero stretching.

### External-memory census and exact classification

The verifier freshly reconstructs all 25,583,604 canonical raw size-nine parent orbits. Extending
each by its 53 missing representatives emits

```text
1,355,931,012  canonicalized occurrences
```

into 32 deterministic buckets. External sorting and deduplication produces

```text
272,834,323  canonical raw size-ten proper-cube orbits
6,541,777,383  weighted labeled raw size-ten supports.
```

The complete rank and outer-incidence cross-tab is

```text
                              conflict   all triads zero   frontier
rank two                             0                 3         58
rank three                 272,834,256                 1          5
overall                    272,834,256                 4         63.
```

Thus the raw orbit ranks are 61 rank two and 272,834,262 rank three. The unique rank-three
all-active-triads-zero support has canonical mask `1407392176685570`; an independent Python
classifier confirms its rank and the exact cancellation of every active stretching triad.

The 63 frontier orbits split as 58 rank two and five rank three. Their orbit sizes are `3:4`,
`4:1`, `6:16`, and `12:42`, for 616 labeled supports. The committed tensor engine reconstructs
3,168 nonzero restricted outer rows and 1,268 nonzero stretching monomials, with initial taxonomy

```text
 4  exact-support contradictions
24  propagation kills every stretching monomial
 2  restricted stretching polynomials vanish identically
33  residual cycles.
```

All 24 propagation closures, both identities, and 32 of the 33 initial residual cycles are rank
two. The five rank-three frontier records are indices 58 through 62. Indices 58 through 61 are
the four exact-support contradictions. For record 62, canonical mask `9051188446273544`, exact
support makes the amplitudes `I,J` nonzero and two complete absent-mode rows give

```text
J*(-544*f0 - 288*f1) = 0,
I*( -56*f0 -  72*f1) = 0.
```

The coefficient determinant is 23,040, so `f0=f1=0` at the occupied mode `(1,1,-2)`, contradicting
exact support. This closes all five rank-three frontier cases and proves the theorem through ten
positive representatives.

### Deterministic hashes, review, and reproduction

The decisive committed hashes and fingerprints are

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

The implementation exhaustive run completed in `1098.02s`. An independent review then performed
a fresh exhaustive run in `1073.03s`, reproduced the parity, parent, bucket, orbit, rank,
classification, frontier, and tensor evidence, and returned no actionable findings. The promoted
program uses no `/tmp` input or precomputed orbit ledger. Its exhaustive path writes about 13 GiB
of temporary bucket data; the lightweight path remains the default.

The focused rank-three gate on main reported

```text
pytest -q tests/test_bandwidth_two_ten_rank_three_obstruction.py
    5 passed, 1 skipped in 10.39s
```

The skipped case is the explicit exhaustive run, enabled with
`NS_RUN_SIZE_TEN_EXHAUSTIVE=1`. The source and promoted commits have identical proof-packet
content.

### Reviewed rank-two plane-basis reduction

Commit `4dfd98a` adds the reviewed
[plane-basis reduction](../proofs/bandwidth-two-ten-rank-two-frontier.md) for the 58 rank-two
frontier supports. If `n` is the primitive support-plane normal, every transverse coefficient is
written uniquely as

```text
u_k=A_k(n cross k)+B_k n.
```

This is an invertible coordinate change, not an ansatz. Reconstructing the same actual-absent
system in these coordinates sharpens the generic-basis split

```text
2 identically zero + 24 propagation closures + 32 residual cycles
```

to

```text
 2  stretching-identically-zero
51  propagation-kills-S
 5  residual systems.
```

The remaining canonical indices are `8, 17, 34, 44, 49`. All five supports are ten-point subsets
of the same 12-point ladder

```text
L(a,b)={a,2a} union {b+j a: -2<=j<=2} union {2b+j a: -2<=j<=2},
```

with `a=(0,0,1)`, either the axis step `b=(0,1,0)` or the face-diagonal step
`b=(1,-1,0)`, and one of three two-point hole templates. This geometry reduces the next exact
problem; it does not solve it.

The hostile reconstruction independently matched 1,746 nonzero outer rows, 616 stretching
monomials, 378 propagation steps, the `2+51+5` taxonomy, and all ladder/hole identities. It
reported no actionable findings. The complete canonical certificate SHA-256 is

```text
f27390c5bf01c7344d10418b9a8cd2f5a6c612394f42c54ce2c595e705ee36c3.
```

### Truth boundary before residual classification (historical)

At commit `4dfd98a`, the rank-three theorem through ten representatives was repository-certified
and the rank-two reduction proved `S=0` for 53 of its 58 frontier systems. The five rank-two
systems at indices `8,17,34,44,49` were unresolved at that checkpoint: neither a nonzero-
stretching solution nor an impossibility theorem had been certified for them.

The outer equations are only necessary for fixed-ray saturation stationarity when `S!=0`; they do
not include occupied-mode stationarity. Even a nonzero-`S` rank-two outer solution is an
instantaneous 2D3C datum, hence globally regular, not a singular trajectory. These finite results
provide no arbitrary-support, increasing-bandwidth, compactness, coercivity, or dynamical
estimate. They prove neither global regularity nor blowup and do not solve the Clay Millennium
problem.

This five-open boundary is superseded by the reviewed exact classification below and is retained
only to preserve the chronology of the checkpoint.

### Exact classification of the five rank-two residuals

Commit `2a3ea30` promotes source commit `05ae174` and extends the
[rank-two plane-basis certificate](../proofs/bandwidth-two-ten-rank-two-frontier.md). The source
and promoted commits contain identical proof and test blobs. A second exact-algebra pass gives

```text
indices 8,34,49   exact row-module certificates force S=0
index 44          exact support is impossible on the only nonzero-S rank locus
index 17          an explicit exact-support field has S nonzero.
```

Together with the `2+51+5` first-pass split, this completely classifies the 58 rank-two frontier
systems: 57 force `S=0` or exclude exact support on every nonzero branch, while index 17 permits
nonzero outer stretching.

For indices 8, 34, and 49, exact Cramer determinants place the stretching row in the polynomial
row module of the absent-mode matrix whenever the selected denominator is nonzero. The committed
certificate expands all 18 augmented determinants exactly. Every denominator-zero branch is then
covered without division: endpoint rows either kill the stretching polynomial, contradict exact
support, or reduce to explicit Laurent row-module identities. Therefore all three systems force
`S=0`.

For index 44, two exact 15-by-15 Fitting minors constrain the only possible nonzero branch to

```text
85w^2+152zy=0,       5x^2+7zY=0,
119 |w|^2=152 |x|^2.
```

After Fourier translation and amplitude normalization, the outer matrix splits into exact real
and imaginary sectors. Nonzero pivot determinants give ranks eight and seven, respectively, and
their displayed kernels zero every generic-forced coordinate. This contradicts exact support.
The complementary zero branch has identically zero stretching.

### Exact index-17 outer solution and occupied obstruction

The remaining axis-ladder system has an explicit ten-positive-representative field. Every one of
its 20 signed occupied Fourier coefficients is nonzero. Hermitian reconstruction gives

```text
 60  signed actual-absent characters
120  exact plane-basis absent covectors, all zero
120  independent real Hermitian Cartesian derivatives, all zero
```

The two normalizations agree after restoring the Fourier curl factor:

```text
S_stripped = -71 i/22,
S_physical =  71/22.
```

Thus index 17 is a genuine exact-support nonzero-stretching solution of the complete actual-absent
outer system. It is not stationary. At occupied mode `(0,1,0)`, the Hermitian direction with
positive coefficient `i(0,0,1)` satisfies

```text
DE=0,  DD=0,  DS=-71/22.
```

This directly violates the occupied Euler--Lagrange equation on the joint `E,D` tangent space.
All wavevectors have first coordinate zero, so the datum is 2D3C and globally regular by the
two-dimensional vorticity mechanism. It is neither blowup evidence nor a Clay counterexample.

### Review, hashes, and final size-ten boundary

The promoted proof and test SHA-256 values are

```text
9428991c52db6ce0a68eb4ee721cdfe0559340c2b9beaf1ac42d6d2aebd5de05  proof
10e27c0faf779ad386c862201c815f36e962df13498b1bee9d96dea5910a0bcb  test
```

Independent hostile review re-expanded the three Cramer denominators and all 18 augmented
determinants, checked every zero-factor branch, recomputed the index-44 Fitting minors and real/
imaginary sector pivots, and independently reconstructed the index-17 Cartesian outer rows,
physical stretching, and occupied derivative. It returned no actionable findings.

The focused and combined lightweight gates reported

```text
rank-two certificate                              10 passed
rank-three plus rank-two size-ten certificates    15 passed, 1 skipped
```

The one skipped test is the explicit exhaustive size-ten census, whose two prior complete runs
remain recorded above. The current lightweight tests read no temporary artifact or CAS cache.

The exact outer-system classification now closes every rank-three support with at most ten
representatives and every system on the exactly-ten rank-two frontier: rank three forces `S=0`;
57 of the 58 rank-two systems force `S=0` or exclude exact support; and index 17 has nonzero outer
`S` but fails occupied stationarity. That occupied direction excludes stationarity only for this
explicit field; it does not classify full occupied stationarity across all outer components or
supports. Nothing here controls eleven or more rank-three representatives, classifies every
smaller rank-two support, treats arbitrary bandwidth or Fourier tails, or supplies continuum
compactness, coercivity, or Navier--Stokes dynamics. It proves neither global regularity nor
blowup and does not solve the Clay Millennium problem.

## 2026-08-25 — Arbitrary-bandwidth rank-three four-representative checkpoint

### Exact theorem and analytic mechanism

The reviewed
[arbitrary-bandwidth proof](../proofs/arbitrary-bandwidth-four-support-obstruction.md) establishes
a support-size result with no Fourier-box assumption. Let `K=-K` be the finite exact nonzero
Fourier support of a real Hermitian, mean-zero, divergence-free trigonometric polynomial. If

```text
span_R(K)=R^3,
K has at most four positive Hermitian representative modes,
and both transverse components of DS vanish at every actual-absent character,
```

then `S=0`. Here the actual-absent set is

```text
A(K) = (-(K+K)) \ (K union {0}).
```

The proof splits the support geometry into three exact cases. With no noncollinear triad, every
stretching character vanishes. An equal-shell active triad vanishes because its helical
Vandermonde has a repeated curl eigenvalue. In every other active triad there is a difference
`p-q` for which `|p|`, `|q|`, and `|p-q|` are pairwise distinct.

The triad already uses three antipodal pairs. Rank three puts the only possible fourth pair
strictly outside its plane. The four-pair support lemma shows that this fourth pair cannot occupy
the selected planar difference or provide any second representation of it, including a
repeated-input representation: each alternative solves for the fourth mode in the triad plane.
The actual-absent difference is therefore unique. The two transverse `DS` rows put both endpoint
coefficients in the triad plane, and the exact two-planar-endpoint cancellation kills the entire
symmetrized triad contribution.

This is the first repository-certified arbitrary-Fourier-bandwidth outer obstruction in the
rank-three program. Its bandwidth quantifier comes from the linear-span argument, not from a
finite census.

### Hostile finite falsifiers

The committed regression independently enumerates every noncollinear signed triad support in
`B_2`, then adjoins every rank-raising representative in `B_3`:

```text
    534  noncollinear signed triad supports
 83,130  distinct rank-raising four-pair supports
 54,402  supports using a fourth representative outside B2.
```

For every support it reconstructs signed and repeated-input pair sums, checks that each triad
difference is actual-absent and uniquely represented, and checks that the fourth pair creates no
new noncollinear triad. A separate algebraic candidate superset has the exact inventory

```text
22,992  signed candidates in all
 6,408  already-supported old-mode occurrences
16,584  new signed occurrences
 8,292  new antipodal-pair occurrences
 5,940  new signed occurrences inside B3
 2,970  new antipodal pairs inside B3
    B6  maximum coordinate box reached by the full candidate set.
```

All candidates have zero determinant with the original triad plane. The finite oracle also checks
the two-planar-endpoint identity by exact integer contraction and all helicity signs on every
equal-shell triad. An independent hostile search over 100,000 huge-integer cases found no
counterexample to the additive support lemma. These are sign, representation, and tensor
falsifiers; none is substituted for the analytic arbitrary-bandwidth proof.

The proof records a useful failed route. A strictly convex prism has hull vertices on the two
squared shells 14 and 17 and defeats edge-only spherical propagation. Its full nonedge pair graph,
however, attaches the independent normals `(2,-3,12)` and `(7,2,-8)` to one supported mode and
rules out exact support. The prism refutes the edge-only argument; it is not an outer solution.

### Promotion, review, and verification

Commit `ce0f39a` promotes source commit `9810218` and contains the analytic theorem and exact
hostile regression. The first independent review returned revise. The exact candidate-inventory
repair was promoted as commit `9f23dcc` from source commit `958c851`; rereview returned no
actionable findings.

The focused theorem gate reported

```text
pytest -q tests/test_arbitrary_bandwidth_four_support_obstruction.py
    6 passed
```

An isolated full gate reported

```text
326 passed, 1 skipped, 1 deselected in 726.35s.
```

The deselected stale old-base README text contract predates this documentation checkpoint and is
baseline-only. It is not counted as proof or as a theorem failure.

### Exact boundary and next problem

The theorem assumes finite exact Hermitian rank-three support and at most four positive
representatives. It concludes `S=0` only from the actual-absent `DS` system. It does not supply
occupied-mode equations or classify full stationarity. It does not cover five or more positive
representatives, infinite Fourier tails, continuum extremizers, Navier--Stokes dynamics,
regularity, or blowup, and it does not solve the Clay Millennium problem.

The result complements the fixed-`B_2` size-ten checkpoint rather than replacing it. The new
proof removes the bandwidth bound through four representatives; the size-ten census reaches ten
representatives only inside `B_2`. The first arbitrary-bandwidth support size not covered by this
argument is five positive Hermitian representatives, where two modes beyond an active triad can
begin to provide rank-three additive protection.

## 2026-08-25 — Arbitrary-bandwidth rank-three five-representative checkpoint

### Exact theorem and protection taxonomy

The independently reviewed
[five-representative proof](../proofs/arbitrary-bandwidth-five-support-obstruction.md) proves the
outer obstruction at the next support size. Let `K=-K` be the finite exact nonzero support of a
real Hermitian, mean-zero, divergence-free trigonometric polynomial with real span three. If `K`
has exactly five positive Hermitian representative modes and both transverse components of `DS`
vanish at every actual-absent character, then

```text
S=0.
```

Combined with the four-representative theorem, this gives the same conclusion for at most five
positive representatives with no bound on their integer wave numbers.

The new analytic input is that every non-equal-shell triad has at least two generic differences.
For a generic difference `d=p-q`, the squared lengths of `p`, `q`, and `d` are pairwise distinct.
If `d` remains actual-absent and uniquely represented, its two transverse rows put both endpoint
coefficients in the triad plane, so the complete symmetrized contribution of that triad vanishes.
The only issue is therefore complete protection of `d` by the two extra antipodal pairs.

The proof gives an exhaustive two-branch taxonomy.

In the one-planar-protector branch, the protecting mode is, up to sign, one of

```text
p-q,  2p-q,  p-2q,  2p,  -2q,  or  (p-q)/2.
```

The other extra pair raises rank and supplies unique plus/minus blocks with every planar mode.
Those blocks force every planar mode off the rank raiser's shell to be collinear. Applying this
to the active triad leaves only the shell pattern `|p|^2=|r|^2!=|q|^2`. Direct substitution closes
four protectors immediately. The `-2q` escape either yields two generic unique blocks or would
require `|p cross q|^2=15(Q/2)^2`; the half-difference escape would require
`|p cross q|^2=15(P/4)^2`. In both cases the three-squares theorem excludes the required integer
vector after powers of four are removed.

In the two-off-plane-protector branch, independent sign choices give

```text
a+b=p-q.
```

Exact coordinates in the basis `a,p,q` show that the only induced nonzero pair collisions are the
protected difference, `a+q=p-b`, `a-p=-q-b`, and their antipodes. The other old differences
`p-r` and `q-r` remain actual-absent and uniquely represented. At least one is generic by the
two-difference lemma, so it forces two triad endpoints into the wave plane. Equal-shell triads
already have zero helical Vandermonde, while collinear closing triples have zero contraction by
divergence freedom. Thus every active contribution vanishes separately and `S=0`.

### Exact hostile evidence

The committed regression reconstructs signed support and every unordered pair sum, including
repeated inputs. Its pinned counts are

```text
102,048  ordered generic lattice triads with p,q in B3
 15,264  one-planar protector cores
 39,552  two-off-plane core occurrences from p,q in B1 and a in B2
 79,104  exact checks of the two remaining old differences.
```

An independent formal-basis calculation recovers exactly the two-off-plane collision list. These
bounded checks target sign, shell, occupation, and representation mistakes; the arbitrary-
bandwidth quantifier comes from the finite normal-form and integer-lattice proof.

The promoted proof and test SHA-256 values are

```text
d5c024f2ee083529c611b249413e75ac451a617a80a8821cca7611bc9d27d35b  proof
54df6f0d026dbd3c12c7ad02e03cb9dd249a70a4d8b9609401e178b3dd4047c5  test
```

Commit `11ca7ce` promotes source commit `aa875e9`. The two commits have identical proof and test
blobs.

### Independent review and gates

Independent hostile review reran the complete 29-test dependency chain spanning the single-triad,
clean-edge, arbitrary-four, and arbitrary-five packets. It also ran an independent 200,000-case
large-coordinate falsifier with tested values reaching `2,941,007,516,289`. Both passes returned
no actionable findings.

The committed five-representative packet contributes four tests. The independent chain reported

```text
29 passed.
```

### [Historical frontier] exact B2 six-pair protector triangle

The following geometry is exact and already closed by the
[bandwidth-two six-representative proof](../proofs/bandwidth-two-six-support-obstruction.md). Before
the arbitrary-bandwidth six-representative theorem below was established, its role was to identify
the first mechanism that the five-pair argument did not cover. It remains useful as a concrete
historical motivation, not as an outer survivor. Take the old triad

```text
p=(0,1,-1),  q=(-1,1,2),  r=(1,-2,-1)
```

and the three extra representatives

```text
a=(2,-1,-1),  b=(-1,1,-2),  c=(1,2,-1).
```

Their squared lengths are

```text
|p|^2=2,  |q|^2=|r|^2=|a|^2=|b|^2=|c|^2=6,
```

and the exact relations are

```text
a+b=p-q,  -a+c=p-r,  b+c=3p.
```

Thus both generic old differences are protected, while `q-r` is non-generic. The full signed
support has exactly four generic unique blocks, all with primitive normal `(1,-1,-1)`, so the
five-pair proof's second-old-difference and distinct-normal contradictions both fail. This is the
exact protector-triangle geometry in concrete `B_2` coordinates.

It is not an outer solution. In the existing six-representative certificate, the two non-generic
polarization rows at `(-2,0,2)` and `(2,-2,0)` force both transverse coordinates of the supported
coefficient at `a=(2,-1,-1)` to vanish, contradicting exact support. The arbitrary-bandwidth
theorem below now subsumes this example and closes every rank-three exact support through six
positive representatives. No exact nonzero-stretching six-pair outer survivor is established.

### Exact boundary

The promoted theorem concerns only finite exact Hermitian rank-three support with at most five
positive representatives and only the actual-absent `DS` system. It does not supply occupied-mode
equations or classify full stationarity. The six-representative checkpoint below closes the next
support size, but arbitrary finite size, infinite Fourier tails, continuum extremizers,
Navier--Stokes dynamics, regularity, and blowup remain open. Neither theorem solves the Clay
Millennium problem. The displayed `B_2` geometry and its outer contradiction are exact; its role is
now historical evidence for the protection mechanism that the six-pair proof had to classify. It
is not evidence that an outer solution exists.

## 2026-08-25 — Arbitrary-bandwidth rank-three six-representative checkpoint

### Exact theorem and scope

The independently reviewed
[six-representative proof](../proofs/arbitrary-bandwidth-six-support-obstruction.md) closes the next
finite exact-support size without a Fourier-box assumption. Let `K=-K` be the finite exact nonzero
Fourier support of a real Hermitian, mean-zero, divergence-free trigonometric polynomial. Define

```text
A(K) = (-(K+K)) \ (K union {0}).
```

If

```text
span_R(K)=R^3,
K has at most six positive antipodal representatives,
and both transverse components of DS vanish at every character in A(K),
```

then

```text
S=0.
```

There is no bound on the integer wave numbers. This is an outer necessary-system theorem for
exact finite support. It does not use a bounded Fourier search to supply the bandwidth quantifier.

### Four-way protection taxonomy

Fix a non-equal-shell active triad `p+q+r=0`. The two-generic-differences lemma supplies two
generic old differences, which may be labeled `p-q` and `p-r`. If either remains actual-absent and
uniquely represented, its transverse block puts two old coefficients in the triad plane and kills
the full symmetrized contribution. A surviving triad must therefore protect both differences with
the three remaining antipodal pairs.

Let `t` be the number of those three representatives in the triad plane. Occupied outputs,
old-plus-extra representations, extra-plus-extra representations, repeated inputs, and every sign
are retained in each case.

For `t=0`, each planar difference needs two off-plane inputs. Two distinct pairs drawn from three
extras share one input, and representative sign changes leave exactly two normal forms:

```text
same sign:      a+b=p-q,       a+c=p-r,
opposite sign:  a+b=p-q,      -a+c=p-r.
```

The same-sign core has `12` unique edges, `15` maximal compatible generic sets, and `39` terminal
Gram spaces, all of rank five. Exact positive-semidefinite functionals exclude `36`. The other
three are genuine positive-definite rays; exact integer realizations at scale six each have a
complete actual-absent singleton row with nonzero coefficient, so exact support is impossible.

The opposite-sign core has `15` unique edges, `14` maximal sets, and `24` terminals. Exact
positive-semidefinite functionals exclude `23`. The last terminal is a positive-definite five-shell
family. In its exact gauge, two complete tensor covectors on the coefficient at `a` are

```text
-(3/2)u z^2 x + K y=0,
-(3/2)u z^2 x - K y=0,
```

with determinant `+3u z^2 K`. Every factor is nonzero on the positive-definite range, so exact
support is contradicted.

For `t=1`, two off-plane extras can protect at most one selected planar difference. If they protect
one, the planar extra protecting the other is, up to sign, one of six exact forms. Their shell
tables contain `96` terminal spaces: `95` have exact positive-semidefinite separators and the
remaining Gram is singular.

The other possibility is that one planar extra protects both selected differences. The complete
signed protector intersection forces it to be `s=2p`. Before making any plane inference, write

```text
b=alpha a+beta p+gamma q,       alpha!=0.
```

An independent affine-object comparison includes all signed pair sums with repetition, every
supported output, and zero. It gives exactly

```text
175  parameter points,
 52  exact-support-valid points with alpha!=0 and gamma!=0,
 36  cross-collision points,
 16  repeated-input points.
```

All `36` collision points normalize into nine of the complete thirteen signed collision cores.
The `16` repeated points have `alpha` in `{+-2,+-1/2}` and reduce to four planar forms. Exact shell
tables exclude every one of their `176` terminal spaces.

Off the `175`-point arrangement, every required mixed character is absent and uniquely
represented. The proof first excludes `|a|^2=|p|^2` and `|b|^2=|p|^2`; it does not divide through
that shell. Opposite-pair blocks at `p+-a` and `p+-b` then force their planes to agree, so
`det(p,a,b)=0` and hence `gamma=0`.

### The continuous `beta=0` wall

On `gamma=0`, the additive arrangement has `63` rational points. A complete determinant audit
shows that `beta=0` is the only additional continuous locus on which radial planes coincide. This
locus is not handled by sampling. Write `b=alpha a`, where exact support requires
`alpha!=0,+-1`. In the quotient by the triad plane, the four signed off-plane scalars

```text
+1, -1, +alpha, -alpha
```

are distinct. Therefore every `x+-h` with `x` in `{a,b}` and `h` in `{q,r,2p}` is absent,
noncollinear, and uniquely represented. For each `x`, opposite-pair shell alternatives force its
squared length to equal at least two of the three planar squared lengths; otherwise two generic
planes make its exact-supported coefficient radial and divergence freedom kills it. The two
two-element shell sets intersect, so `|a|^2=|b|^2`. Since `b=alpha a`, this gives `alpha^2=1`,
contradicting exact support.

This parameter-free proof covers every rational `alpha!=0,+-1`, including every additive or pivot
exception. The twelve complementary intervals and eight valid breakpoints all reproduce the same
`(unique,maximal,terminal; PSD)=(19,15,22;22)` result, but that twenty-case table is only a hostile
check.

Away from `beta=0`, the generic chamber has `21` unique edges and `13` maximal compatible generic
sets. Opposite-pair norm propagation closes twelve sets. The thirteenth adds one old shell row and
forces

```text
|a|^2=|b|^2=|q|^2=|r|^2=|2p|^2=4|p|^2,
2p.q=-|p|^2.
```

The three-squares theorem excludes the resulting integer identity
`|p cross q|^2=15(|p|^2/2)^2`. The `24` valid noncollision special points contain `608` terminal
spaces, split into `596` exact positive-semidefinite exclusions and `12` copies of this lattice
obstruction. The thirteen cross-collision cores contain `276` terminals, split as `251+25` in the
same way.

### Two-planar mechanism census and axial ladder

For `t=2`, let `z` be the lone off-plane representative and `B=|z|^2`. Unique opposite-pair blocks
show that all planar support modes off the `B` shell are collinear. A non-equal-shell old triad
therefore has exactly two old modes on the `B` shell and one off-shell mode, and each planar extra
is either on the shell or collinear with that off-shell direction.

Normalize the old plane by

```text
u=(1,0),  v=(0,1),  w=(-1,-1),
|u|^2=|w|^2=B,  |v|^2=Q,  2u.v=-Q.
```

For each selected difference there are exactly `36` signed protection mechanisms: four occupied,
four repeated-input, `24` old-plus-extra, and four extra-plus-extra. The `1,296` ordered pairs give

```text
776  point solutions
512  inconsistent pairs
  4  fixed-first families
  4  fixed-second families.
```

The points collapse to `664` distinct ordered pairs. There are `464` exact-support-valid
certificates and `448` distinct valid points. Shell or collinearity compatibility leaves `24`
ordered points in two sign/relabel orbits, both with `B/Q=2/3`; the integer cross product would
again have squared length `15n^2`, so neither orbit exists on the lattice. The only one-free family
fixes one extra at `2v`.

Before enumerating the remaining extra, the proof establishes that both ladder targets require
protection. The characters `z+-2v` are unique. Unless `B=4Q`, which is lattice-impossible, one is
generic and puts the coefficient at `2v` in `span_C{z,v}`. An unprotected target among `2v-u` and
`2v-w` would put the same coefficient in the old plane, leaving only its radial line and
contradicting divergence freedom. The subsequent `20 by 20` paired table has only four consistent
pairs. Their support orbits are `2v` and `3v`; exact support excludes the duplicate `2v`, leaving
`3v`. Final generic blocks force `B=9Q`.

Thus the only non-lattice terminal is

```text
K=+-{p,q,r,-2q,3q,z},
|p|^2=|r|^2=|z|^2=B=9Q,  |q|^2=Q,  p.q=-Q/2.
```

Put `x=z.q` and `y=z.p`. Two exact stacked transverse blocks at `z+-p` have a nonzero coefficient
kernel precisely when

```text
(y^2-B^2/4)(x y+BQ/2)=0.
```

The corresponding `r` blocks require

```text
((x+y)^2-B^2/4)(BQ/2-x(x+y))=0.
```

In the normalized quotient ring, six of the fifteen stacked minors vanish identically and every
one of the nine cross-block minors is divisible by the first displayed product. The decisive
quotient is `72 sqrt(35) g^3`, with rank three exactly `g!=0`, so the factor condition is necessary
and sufficient. The `r` formula is its exact `p`--`r` image.

Taking both second factors gives a non-positive Gram. Taking one first and one second factor forces
an irrational value for the ratio of integer dot products. Taking both first factors leaves only
`x=0`, `y=+-B/2`. On that special locus, exact algebraic covectors at `p` and `r` force their
alternating amplitude determinant to vanish. The complete old-triad stretching matrix is a
nonzero geometric multiple of the same determinant, so the axial terminal has `S=0`.

For `t=3`, all representatives lie in the triad plane and the support cannot have real rank three.
Equal-shell active triads vanish by the helical Vandermonde; supports with no noncollinear active
triad have zero contraction by divergence freedom. This completes every branch.

### Promotion, hashes, and independent frozen reviews

The proof and test SHA-256 values at the promoted endpoint are

```text
99f3c793cad38266a678425b4efe1960c19f673c3b347f8398d37abba10675ec  proof
ed23164586f32e0182e65e1c362d5f628156a6fd5c8877a52af8d5a2a5d8109a  test
```

Four reviewed source commits were promoted to main:

| Source | Main | Content |
|---|---|---|
| `107dd87` | `d65472b` | Initial theorem, shell tables, and exact tensor regression |
| `4c1aef3` | `4549e30` | Same-sign rays, opposite-sign tensor, and two-planar audit repairs |
| `4b25f14` | `39293cb` | Parameter-free `beta=0` closure and hostile chamber manifest |
| `50cf656` | `59f77f3` | Full mixed-output arrangement, repeated cases, ladder bridge, and axial completeness |

After the final repair, three independent agents reviewed the exact frozen source commit
`50cf656`. All three returned no actionable findings.

1. The full-factor review independently regenerated the `175 -> 52 -> 36+16` arrangement, the
   `36 by 36` two-planar mechanism census, the ladder, and the general quotient-ring tensor. Its
   focused gate reported `20 passed in 294.77s`; the arbitrary-four/five dependency gate reported
   `10 passed in 2.25s`; diff checks were clean.
2. The tensor review independently reconstructed all three same-sign rays and singleton rows, the
   opposite-sign gauge and covectors, both axial signs, the special stretching matrix, and the
   integer row-module identity. Its gates reported `20 passed in 290.02s` and `10 passed in
   2.26s`, with clean Ruff, mypy, and diff checks.
3. The combinatorial review rebuilt the affine arrangement and protection mechanisms without
   importing the committed helpers. A second maximal-set and row-space implementation reproduced
   the same-sign, opposite-sign, and `beta=0` terminal digests. Its six-pair gate reported
   `20 passed in 290.56s`; the single-triad, clean-edge, arbitrary-four/five/six dependency chain
   reported `49 passed in 294.60s`; repository-wide Ruff, strict mypy across `57` source files,
   and diff checks were clean.

The final integrated main gate at `4673d09` reported
`356 passed, 1 skipped in 1037.46s (0:17:17)`. The sole skip is the explicit opt-in 13-GiB
exhaustive size-ten census and is not six-pair evidence. The remaining integrated gates were:

```text
.venv/bin/ruff check .                                                        clean
.venv/bin/mypy --no-incremental --cache-dir=/tmp/ns-mypy-4673d09 src tests    success, 57 files
strict C++20/OpenMP size-nine and size-ten builds                              clean
  flags: -Wall -Wextra -Wpedantic -Wshadow -Werror
git diff --check                                                               clean
```

The first parallel `uv run` Ruff and mypy attempts hit local uv-cache lock/read-only temporary-file
contention while the full pytest process owned the wrapper. The pinned direct executables then
passed, so this was runner contention rather than a failed code gate.

### Exact boundary and next problem

This checkpoint proves an arbitrary-integer-bandwidth implication only for finite exact Hermitian,
mean-zero, divergence-free support of real rank three with at most six positive antipodal
representatives. It uses only the actual-absent transverse `DS` equations and concludes only
`S=0`.

The occupied equations and full stationarity are not classified. Seven or more representatives,
arbitrary finite support size, infinite Fourier tails, continuum compactness and coercivity,
Navier--Stokes dynamics, regularity, and blowup remain open. No Clay-level quantifier has been
closed, and this checkpoint does not solve the Clay Millennium problem.

## 2026-08-25 — Compactness, pair-graph, and stretching-envelope checkpoint

### Conditional stationary-sequence compactness

The reviewed E0
[stationary-sequence packet](../proofs/stationary-sequence-compactness-tail.md) isolates a precise
finite-to-infinite bridge. For normalized real mean-zero divergence-free sequences with

```text
S_j>=s_0>0,       D_j<=D_0,       r(v_j)<=r_0,
```

where `r` is the full enstrophy-dual Euler--Lagrange residual, it proves the explicit bootstrap

```text
||v_j||_(dot H3) <= H_*
H_* = D_0/6 [r_0+12B_L^2D_0/s_0+6].
```

Consequently a subsequence converges strongly in `H2` and weakly in `H3`; if `r(v_j)->0`, the
limit is full stationary. The uniform Fourier tails are

```text
epsilon_1,j(rho)<=sqrt(D_0)/rho,       tau_2,j(rho)<=H_*/rho,
```

and absorption of the positive `DD` square gives

```text
c_*(rho)=3rho^2/D_0+6-8M_*/s_0-12D_0/rho^2.
```

For sufficiently large `rho`, every tail Hessian direction has quadratic form at most
`-c_*(rho)||t||_E^2`. Galerkin truncations of a full `H3` stationary shape converge in the full
dual residual, so excluding a scale-tight infinite-support shape requires a residual gap uniform
over Fourier degree and support cardinality. A positive pointwise residual for each finite support
does not suffice.

The hypotheses are essential. A separated-shell sequence shows that normalization and a stretching
floor do not control `D`. Exact integer dilation preserves full stationarity and the full residual
ratio while `D` grows like `n^2` and `Theta` decays like `n^-6`. Localized critical scaling keeps
`Theta` fixed while `D` again diverges. The latter profiles are not claimed stationary.

Source commit `84a50b8` was promoted as main commit `b259cf8`; the file blobs are identical.
Independent frozen review returned no actionable findings. Its focused and adjacent gate reported
`24 passed`, with clean Ruff and format checks, strict mypy across 58 files, and a clean diff check.
The final hashes are

```text
884d912f994870fcaae1ddc7f8b7e0511064ed3040947a0e83ff7200decfa7f4  proof
1d19e764d687011dd7ee1d377f816c0e52ca8b7da9efe90eb1f92e3789d66b83  test
```

This theorem assumes a full residual, positive stretching floor, and uniform `D` cap. The
actual-absent `DS` system supplies none of those uniformly and remains logically separate.

### Support-pair representation graph and sharp local core

The E0 [pair-graph packet](../proofs/support-pair-representation-graph.md) replaces exposed-edge
bookkeeping by complete unordered representation fibers, including repeated inputs. A singleton
actual-absent fiber attaches a directed plane label at each endpoint where the one-sided length
conditions hold. Two distinct labels at one exact-supported mode force its coefficient to zero.
If the labels instead place two endpoints of every non-equal-shell active triad in the triad plane,
then every such triad contribution vanishes and `S=0`.

The theorem has no support-size or Fourier-bandwidth bound, but its hypotheses need not hold. The
six-pair protector triangle is a genuine graph frontier that needs extra tensor rows. A separate
rank-two nine-pair outer solution has nonzero stretching, so rank three is indispensable to any
universal extension.

For one non-equal-shell active triad, retaining one occupation or alternate representation for
each generic difference produces a shielding core with at most nine antipodal pairs. The explicit
nine-pair construction has three disjoint alternate representations and loses a shield whenever
any one of its six protecting pairs is removed, so nine is sharp for this local statement.

The regression exhausts all `2^13=8,192` antipodal subsets of `B_1`. Exactly 5,784 rank-three
subsets contain a non-equal-shell active triad, and every one has a plane-label conflict. This is
bounded corroboration only. The theorem does not descend to the extracted shielding core:

```text
DS_K=0 does not imply DS_C_T=0.
```

Deleting modes removes terms from multiply represented rows and can make an occupied character
newly absent. A size-independent proof therefore needs representation-closed residual peeling,
not direct invocation of a small-support theorem on the core.

The first independent review of frozen source `eda6d66` found the theorem clean but reported two
Low record defects: the derivative row needed `-w`, not `w`, and the census wording described only
7,814 nontrivial subsets rather than the complete 8,192-subset loop. That review passed 26 focused
and adjacent tests in `125.10s`, with clean Ruff, strict mypy across 58 files, and diff checks.
Repair `6daa5af` corrected both records and was independently re-reviewed with no findings; its
focused gate reported `11 passed`. Main commits `85103c8` and `36b89b2` promote the initial packet
and repair. Final hashes are

```text
170f7bae9aad5d052ac96f9e3f573c97e86804a4d16ed6518975e23a7ea69c5f  proof
40235a7d3b64baa3959deaf36faa331025cd719902cb1844f123aa21ec421344  test
```

### Attained stretching envelope and finite-maximizer dichotomy

The E0 [variational packet](../proofs/stretching-envelope-variational-dichotomy.md) studies

```text
C(D_0)={v in H2_(sigma,0): ||v||_E=1, D(v)<=D_0},
M(D_0)=max_(v in C(D_0)) S(v).
```

Weak `H2` compactness, strong `H1`, and interpolated strong `L3` convergence prove attainment. The
set is empty below the Poincare floor, has maximum zero at the floor, and has a positive maximum
above it. Every positive maximizer saturates `D=D_0`.

Saturation uses a compactly supported positive-stretching bubble obtained from

```text
A(x,y,z)=-(0,x^3z^2,x^3y^3z^2) exp[-(x^2+y^2+z^2)],
W_infinity=curl A,
S(W_infinity)=185/7776 (pi/3)^(3/2)>0.
```

The exact moment calculation is independently reconstructed in the test. A localized copy makes
the cubic gain dominate the quadratic error while the perturbation tends to zero in `H2`, proving
that a maximizer cannot leave slack in the `D` cap. KKT then gives

```text
DS=alpha De+mu DD,       mu>=0,       alpha=3S-2mu D_0.
```

Set `Phi(d)=M(d)^4/d^3`. Every finite local maximum of `Phi`, whether smooth or nonsmooth, makes
every cap maximizer an `H2`-local maximum of `Theta` and hence full stationary. The one-sided
supporting slopes pin every KKT multiplier there to `mu=3M(d)/(4d)`. A finite global maximum gives
a global `Theta` maximizer. If the supremum is not attained at a finite cap, every maximizing cap
sequence has `d->infinity`. This proves only ultraviolet loss of the `H2` cap, not spatial
concentration or a limiting `R3` profile.

The first independent review of source `8e89a30` found a High conclusion defect: it incorrectly
allowed a nonsmooth finite local maximum to remain an escape route. Its 44-test gate was clean, so
the defect was in the argument, not an executable failure. Repair `98a3c58` added the direct
normalization proof, odd-stretching global comparison, Dini multiplier pinning, and sharp global
dichotomy. Independent re-review found no actionable issue; 46 tests passed in `3.01s`, with clean
Ruff, strict mypy, format, and diff checks. Main commits `fc2fb45` and `fe48523` promote the initial
packet and repair. Final hashes are

```text
d1217c83020ec91e55c8213c77373feeedfc9867021da412239a0e738674dbed  proof
0aca8bd215d75c176666b95c6cc6e0e245c56d1d29ae34a82fd770ce79cb6757  test
```

### Unpromoted E1 seven-pair matching reconnaissance

The following evidence is a worker report only. It has no tracked artifact in this repository and
was not independently reproduced for this checkpoint. It is not a theorem and must not be blended
with the already promoted fixed-`B_2` seven-representative theorem.

For the disjoint matching core

```text
a+b=p-q,       c+d=p-r,
```

a bounded exact search over `p,q,a,c in [-5,5]^3`, with `b,d` derived, reported 1,146 unique exact
supports. Of these, 972 had immediate plane conflicts and 174 were incidence frontiers. Every
frontier had `alpha=+-1` in the report's reduction and was closed by two rational covectors. The
search-manifest SHA-256 is

```text
1e9564d8eaec9bcba8477566b6dd985af24ad7f383c24a6fefa80580bc96b3
```

For equal-shell normal forms `c=-a+beta p`, the reported determinants, up to a common nonzero
factor, are

```text
beta=-2: t^2(2t-3)(t-4)(t-6)(t^2-5t-8)^2,
beta=-1: t^2(t+1)^2(t-1)(t-3)(t-4)^3,
beta= 1: t^5(t-1)^4,
```

with `t=B/P`. They are nonzero on the respective positive-definite intervals
`t>(5+sqrt(57))/2`, `t>4`, and `t>1`. The reported exact fixtures are

```text
beta=-2: P=2, B=74,
beta=-1: P=4, B=26,
beta= 1: P=4, B=54.
```

The normalized payload SHA-256 is

```text
6ddbbb0b636a68a3d986846256622d68355b1d0ca0e124349eaf301fef1e8020
```

The bounded search cannot prove the arbitrary-seven quantifier. Still unproved are a
parameter-free reduction of general `c=alpha a+beta p+gamma q`, the same-sign/opposite-sign plus
spare (`SS/OS+spare`) branches, star and path representation graphs, the `t=1/2` spare-breaking
case, and the `t=3` rank-raiser case. These are the exact open-core gaps, not clerical follow-ups.

### Next targets and unchanged truth boundary

The next two proof targets are:

1. a support-size-independent residual-peeling theorem for complete representation fibers in
   finite exact rank-three supports;
2. Aubin/profile compactness plus `R3` rigidity for stretching-envelope sequences with
   `d->infinity`.

The trajectory bridge is unchanged. Nothing yet proves that a dangerous or super-Osgood episode of
`A(t)=L nu E'(t)/E(t)^2` produces a small full dual residual. Even after near-stationarity, a
quotient-low Hessian gap, nonlinear remainder, and dynamical exit theorem are still required.

Immediately before this documentation checkpoint, the integrated focused and adjacent gate
reported `66 passed in 1.66s`; repository-wide Ruff was clean, strict mypy succeeded across 60
files, and the diff check was clean.

The post-documentation replay reported `66 passed in 1.74s`. The two README/journal-sensitive test
modules separately reported `32 passed`; the README structural and local-target audit
passed; Ruff was clean; strict mypy again succeeded across 60 files; and `git diff --check` was
clean. An additional full-tree `ruff format --check .` reported 25 pre-existing source/test files
that it would reformat. Neither documentation file was in that list, and no unrelated formatting
change was made.

These results and reconnaissance do not prove global regularity or blowup, and they do not solve
the Navier--Stokes Millennium problem.

## 2026-08-25 — Exact Euclidean ultraviolet-threshold checkpoint

### Conditional reduction promoted and repaired

The E0
[Euclidean reduction packet](../proofs/euclidean-profile-threshold-reduction.md) separates the
periodic high-dissipation problem from the Euclidean sharp constant

```text
C_R3 = sup {
    |S_R(W)|^4/[e_R(W)^3 D_R(W)^3] :
    0!=W in C_c^infinity(R3;R3), div W=0
}.
```

Calderon--Zygmund and Gagliardo--Nirenberg estimates prove finiteness, while the previously
constructed compact positive-stretching bubble proves positivity. Amplitude and critical spatial
scaling leave the quotient invariant. Because the periodic envelope is normalized by `e_T=1/2`,
the compact-bubble embedding gives

```text
liminf_(d->infinity) Phi_T(d) >= C_R3/8,
Phi_T(d)=M_T(d)^4/d^3.
```

The factor `1/8` is exact: it is the cube of the normalized enstrophy `1/2`.

Put

```text
A=C_R3^(1/4),       a=(C_R3/8)^(1/4)=A 2^(-3/4).
```

The packet proves that the exact periodic lower-order inequality

```text
|S_T(v)|
 <= A e_T(v)^(3/4)D_T(v)^(3/4)+B_L e_T(v)^(3/2)
```

holds if and only if

```text
sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity.
```

The constants translate as `K=B_L 2^(-3/2)` and `B_L=2^(3/2)K`, after taking the positive part
of the cap defect where needed. Separately,

```text
limsup_(d->infinity) Phi_T(d) <= C_R3/8
```

is equivalent to the epsilon-sharp family

```text
|S_T(v)|
 <= [A+epsilon]e_T(v)^(3/4)D_T(v)^(3/4)
    +B_(epsilon,L)e_T(v)^(3/2).
```

For cap maximizers with `d_n->infinity`, the exact expanding-torus normalization is

```text
lambda_n=sqrt(d_n),
V_n(y)=lambda_n^(-1/2)v_n(y/lambda_n),
e(V_n)=1/2,       D(V_n)=1,
S(V_n)=d_n^(-3/4)S(v_n),       Phi_T(d_n)=S(V_n)^4.
```

The packet then states a five-part profile-decomposition bridge whose algebra would imply the
upper threshold. That bridge is explicitly marked unproved: it requires simultaneous quadratic
decoupling, periodic-to-Euclidean Biot--Savart convergence, cubic decoupling, vanishing remainder
stretching, and solenoidal density. The proved reductions do not rely on pretending that those
requirements follow automatically from the cited scalar Sobolev profile results.

Main commit `4a08bf5` introduced the proof and structural regression. Independent frozen review
reported no mathematical finding. It did identify a Low test-coupling weakness: the regression
did not directly pin the two-way `B_L`/`K` normalization or the epsilon-Aubin normalized fourth
power. Main repair `46fed43` added those exact arithmetic checks and literal proof assertions.
The final promoted hashes, recomputed at main `e42ad14`, are

```text
22469240759703e14463592f3945830436f7310ca6fd11954558096b7dd5dc5b  proof
cd0b74662415d2b37c4f35bb6cc331e2b403a243f4f163c3c587f33e155cdabc  test
```

### Translated-seam theorem closes the scalar upper threshold

The E0
[translated-cutoff packet](../proofs/euclidean-threshold-translated-cutoff.md) proves the missing
upper bound directly, without assuming the profile bridge. Its normalized expanding-torus theorem
is

```text
e(V)<=1/2,       D(V)<=1

imply

|S(V)| <= A 2^(-3/4)+C ell^(-1/4)
```

for all sufficiently large torus sidelengths `ell`, with `C` independent of the normalized field
and `ell`.

The proof first uses a smooth low-frequency projector `P_lo` at physical frequency `eta`. Uniform
mean-zero torus Sobolev, periodic Mikhlin, and Calderon--Zygmund estimates give

```text
|S(V)-S(H)| <= C eta^(1/2),       H=(I-P_lo)V.
```

A sharp radial Fourier cutoff is deliberately avoided. With `Omega_h=curl H`, set

```text
B_h=(-Delta)^(-1)Omega_h,       curl B_h=H.
```

The sign follows from `curl curl H=-Delta H` for a divergence-free field. The high-frequency
support supplies uniform `H3` bounds on `B_h`, with only explicit powers of `eta^(-1)` and
`eta^(-2)` at the lower derivative orders.

For a translated periodic lift into one cell `Q_ell`, choose a cutoff `chi` which is one outside
an `R`-wide boundary layer and define

```text
W_z=curl(chi B_h(.+z)).
```

The field is compactly supported and solenoidal. Compact `H3` vector-potential mollification makes
the Euclidean sharp inequality applicable at `H2` regularity. The complete localization errors
are

```text
delta_e = (R eta)^(-1)+(R eta)^(-2),
delta_D = R^(-1)+R^(-2)eta^(-1)+R^(-3)eta^(-2),
delta_S = (R eta)^(-1)+(R eta)^(-2).
```

The leading cubic term is `chi^3 s_h`. Normalized translation averaging gives the exact identity

```text
average_z integral_(Q_ell) chi(y)^3 s_h(y+z)dy = m_3 S(H),
m_3=ell^(-3)integral_(Q_ell)chi^3dy,
(1-2R/ell)^3<=m_3<=1.
```

The cutoff must occupy almost the full cell. An `R`-sized bump would instead have
`m_3=O((R/ell)^3)` and division by its mass would destroy the bound. Averaging the signed leading
term first, followed by the average of the pointwise Euclidean absolute-value inequalities,
avoids any unsupported favorable-translation or convexity claim.

The consolidated estimate is

```text
|S(V)|
 <= A 2^(-3/4)
    +C[eta^(1/2)+R/ell
       +(R eta)^(-1)+(R eta)^(-2)
       +R^(-1)+R^(-2)eta^(-1)+R^(-3)eta^(-2)].
```

Choosing

```text
eta=ell^(-1/2),       R=ell^(3/4)
```

makes the seven displayed errors respectively

```text
ell^(-1/4), ell^(-1/4), ell^(-1/4), ell^(-1/2),
ell^(-3/4), ell^(-1), ell^(-5/4).
```

Returning through `ell=L sqrt(d)` therefore proves

```text
M_T(d) <= a d^(3/4)+C_L d^(5/8),
limsup_(d->infinity) Phi_T(d) <= C_R3/8.
```

Together with the compact-bubble lower bound, this closes the scalar limit exactly:

```text
lim_(d->infinity) Phi_T(d)=C_R3/8.
```

Main commit `eb96d84` introduced the theorem and exact structural regression. Independent review
reported no theorem defect and one Low test-coupling omission: the regression did not literally
pin the low-frequency estimate, signed averaging identity, and consolidated seven-term error
bound. Main repair `e42ad14` added those three assertions. The repaired endpoint hashes are

```text
0eab143ff77fb3acce5f8ee7ca829d42710b8b6e466472c6f0a86c859ce42e28  proof
3a5401ed848853e495847f1e6ffcd5723c022b81fa40d54f95926b044ed32847  test
```

The theorem's `C_L d^(5/8)` remainder is `o(d^(3/4))`, but it diverges. It does not imply the
`O(1)` bounded defect and does not prove a finite-cap maximizer or Euclidean extremizer rigidity.

### Seven-pair report status

The disjoint-matching seven-pair evidence in the preceding checkpoint remains an unpromoted E1
worker report. There is still no tracked proof packet for its arbitrary-bandwidth quantifier, and
its bounded search cannot supply one. This status is distinct from the already promoted
fixed-`B_2` seven-representative theorem. No additional seven-pair theorem is claimed here.

### Next targets and exact truth boundary

The scalar ultraviolet threshold is no longer a target. Its exact value is proved. The next
scale-free questions are stronger:

1. Prove or disprove the bounded defect

   ```text
   sup_d [M_T(d)-a d^(3/4)] < infinity,
   ```

   equivalently the sharp periodic inequality with an `e^(3/2)` lower-order term.
2. Establish Euclidean extremizer or near-extremizer rigidity sufficient to classify the shapes
   behind the scalar limit. The translated-seam theorem controls the value, not the profiles.

The trajectory bridge is separate. A dangerous or super-Osgood episode of
`A(t)=L nu E'(t)/E(t)^2` must first be shown to produce a small **full** dual residual. Even then,
one still needs quotient-low coercivity, a quantitative nonlinear remainder, and a dynamical exit
theorem. The actual-absent finite-support equations do not provide near-stationarity by themselves.

The representation-closed residual-peeling problem also remains open for arbitrary finite exact
support. The unpromoted seven-pair report does not close it.

Navier--Stokes global regularity and finite-time blowup remain unsolved. The exact scalar limit,
finite-support obstructions, stationary-sequence compactness theorem, and trajectory reductions do
not solve the Navier--Stokes Millennium problem.

### Documentation verification

The README/journal-sensitive modules reported

```text
32 passed in 20.95s.
```

The compactness, stretching-envelope, and two Euclidean-threshold modules reported `32 passed in
0.04s`; the support-pair graph module reported `11 passed in 0.60s`. Repository-wide Ruff was
clean, strict mypy succeeded across `62` source files, the README structural and local-target audit
reported no findings, and `git diff --check` was clean. No full repository test run was required
for this documentation-only checkpoint.

## 2026-08-25 — Sharp periodic lower-order inequality and bounded-defect checkpoint

### The bounded defect is proved

The reviewed E0
[Leray-localization packet](../proofs/euclidean-bounded-defect-leray-localization.md) strengthens
the exact scalar ultraviolet threshold to the sharp periodic lower-order inequality. Put

```text
A=C_R3^(1/4),       a=(C_R3/8)^(1/4)=A 2^(-3/4).
```

For every sidelength `ell>0` and every real mean-zero divergence-free
`V in H2(T_ell^3)`, the theorem proves

```text
|S_T(V)|
 <= A e_T(V)^(3/4)D_T(V)^(3/4)
    +B_* ell^(-3/2)e_T(V)^(3/2),
```

where `B_*` is dimensionless and independent of `ell` and `V`. On the fixed torus `T_L^3`, a cap
maximizer has `e_T=1/2`, `D_T=d`, and `S_T=M_T(d)`, so

```text
M_T(d)
 <= a d^(3/4)+2^(-3/2)B_* L^(-3/2),

sup_(d>=kappa_0^2) [M_T(d)-a d^(3/4)] < infinity.
```

The result is the `O(1)` cap defect that the preceding translated-seam theorem did not supply.
The equivalence constants are exact. If

```text
|S_T(V)|
 <= A e_T(V)^(3/4)D_T(V)^(3/4)+B_L e_T(V)^(3/2),
```

then the positive part `K_L` of the cap-defect supremum obeys

```text
K_L<=2^(-3/2)B_L.
```

Conversely, finite `K_L` gives the displayed periodic inequality with

```text
B_L=2^(3/2)K_L.
```

The converse follows by normalizing a nonzero field to enstrophy `1/2` and applying the cap bound
to both signs. No differentiability of `M` or `Phi` is used.

### Exact rate barrier for the old seam proof

The three dominant positive errors in the former translated-seam architecture are

```text
x=eta^(1/2),       y=R/ell,       z=(R eta)^(-1).
```

They satisfy `x^2 y z=ell^(-1)`. Therefore

```text
x+y+z
 >= x+2(yz)^(1/2)
 = x+2ell^(-1/2)x^(-1)
 >= 2sqrt(2)ell^(-1/4).
```

The exact minimum occurs at

```text
x=sqrt(2)ell^(-1/4),       y=z=2^(-1/2)ell^(-1/4).
```

Thus no reoptimization of those three estimates can beat the normalized `ell^(-1/4)` rate. An
`O(1)` fixed-torus cap defect requires `O(ell^(-3/2))` after the expanding-torus normalization.
The new proof changes the localization mechanism rather than claiming an unavailable cancellation
inside the old bounds.

### Projected-vorticity localization

Fix a nonnegative nonzero

```text
chi_0 in C_c^infinity((-1/2,1/2)^3),
chi_ell(y)=chi_0(y/ell),
m_3=integral chi_0^3>0.
```

For each periodic translation `z`, the proof sets

```text
f_z=chi_ell Omega(.+z),
Xi_z=P_R3 f_z,
W_z=curl(-Delta)^(-1)Xi_z.
```

Here `P_R3` is the Euclidean Leray projector. The cutoff vorticity is compactly supported `H1`
and `L1`; Leray projection is an exact `L2` and `H1` contraction. Its Biot--Savart velocity is
noncompact, but it lies in `H2(R3)`. At high frequency this follows from `Xi_z in H1`. Near zero,
compact support gives a bounded Fourier transform and

```text
integral_(|xi|<1)|xi|^(-2)d xi<infinity
```

in three dimensions. A separate density construction approximates any real solenoidal `H2`
velocity by real compactly supported smooth solenoidal fields: choose Hermitian smooth Fourier
approximants supported away from zero, apply the even real Leray multiplier, construct a Schwartz
vector potential, and cut that potential in physical space. This extends the defining Euclidean
sharp inequality to every `W_z` without treating the noncompact tail as compact.

### Quadratic mass cancellation and the `Q_z` term

Define

```text
E_z=(1/2)integral chi_ell^2|Omega_z|^2,
F_z=integral chi_ell^2|grad Omega_z|^2.
```

Leray contraction gives `e_R(W_z)<=E_z`. Expanding the dissipation and integrating its cross term
by parts gives the exact identity

```text
||grad(chi_ell Omega_z)||_2^2
 =F_z-integral chi_ell Delta chi_ell |Omega_z|^2,

Q_z=-integral chi_ell Delta chi_ell |Omega_z|^2.
```

The apparent `|grad chi_ell|^2|Omega_z|^2` term cancels exactly. With normalized Haar measure
`dmu_ell=ell^(-3)dz`, translation-space Young gives the fully normalized convolution estimate

```text
||C_(b,g)||_(L^(3/2)(dmu_ell))
 <= ell^(-2)||b||_(L^(3/2)(dy))||g||_(L1(dy)).
```

Since

```text
||chi_ell^2||_(L^(3/2))=ell^2m_3^(2/3),
||chi_ell Delta chi_ell||_(L^(3/2))=O(1),
```

the exact consequences are

```text
average_z E_z^(3/2)<=m_3 e_T^(3/2),
average_z F_z^(3/2)<=m_3 D_T^(3/2),
average_z |Q_z|^(3/2)<=C ell^(-3)e_T^(3/2).
```

Cauchy--Schwarz after the critical `3/4` powers therefore gives

```text
average_z e_R(W_z)^(3/4)D_R(W_z)^(3/4)
 <=m_3 e_T^(3/4)D_T^(3/4)+C ell^(-3/2)e_T^(3/2).
```

The same `m_3` multiplies the leading cubic average, so no almost-full-cell limit and no
`R/ell` division loss remain.

### Averaged cubic Fourier kernel

The packet fixes the transforms

```text
Omega_k=ell^(-3)integral_(Q_ell)e^(-iq_k.x)Omega(x)dx,
f_hat(xi)=integral_R3 e^(-ix.xi)f(x)dx,
f(x)=(2pi)^(-3)integral_R3 e^(ix.xi)f_hat(xi)dx.
```

The Euclidean cubic form therefore carries `(2pi)^(-6)`. Each of the three localized packet
transforms contributes `ell^3`, while the two continuous frequency changes contribute
`ell^(-6)`. Translation averaging selects exactly `k+l+m=0`, leaving the same `ell^3` prefactor
as the periodic Fourier cubic.

For

```text
h(p,q)=chi_0_hat(p)chi_0_hat(q)chi_0_hat(-p-q),
```

Fourier inversion gives the zeroth moment

```text
(2pi)^(-6)integral h(p,q)dpdq=m_3.
```

Every first moment vanishes separately:

```text
(2pi)^(-6)integral p_a h(p,q)dpdq
 =-i integral (partial_a chi_0)chi_0^2
 =-(i/3)integral partial_a(chi_0^3)=0,
```

and likewise for `q` and `-p-q`. For a nonzero periodic triad, let

```text
tau=min(|k|,|l|,|m|).
```

On the inner offset region, degree-zero Leray and Biot--Savart symbols have second derivatives
`O(tau^(-2))`. The linear Taylor term integrates to zero. On the outer region, the packet Fourier
weights are Schwartz; this handles offsets approaching continuous frequency zero without
differentiating a singular symbol. The exact coefficient remainder is therefore

```text
O(tau^(-2)).
```

After setting `alpha_k=ell^(3/2)Omega_k`, partition triads according to their least mode. Discrete
Cauchy--Schwarz gives

```text
sum_(k!=0)|k|^(-2)|alpha_k|
 <=(sum_(k!=0)|k|^(-4))^(1/2)||alpha||_(ell2).
```

The lattice sum converges in dimension three, so the complete averaged cubic error obeys

```text
|average_z S_R(W_z)-m_3 S_T(V)|
 <=C ell^(-3/2)||Omega||_2^3.
```

Combining this with the quadratic estimate and dividing by the fixed `m_3>0` proves the theorem.

### Promotion and review evidence

The pre-freeze conceptual audit found no theorem flaw. It requested one harmless but important
record tightening: the compact-solenoidal density construction must explicitly preserve
Hermitian symmetry and real approximants. That wording was incorporated before source freeze
`c614d44`; its six-test focused gate passed.

Independent frozen review of exact source commit `c614d44` returned no actionable findings. Its
focused and adjacent gate reported `19 passed in 0.03s`, including all seven new regressions.
Repository-wide Ruff was clean, strict mypy succeeded across `63` source files, and the diff check
was clean. Main commit `b2665e3` promotes the source packet with identical contents. The final
SHA-256 values are

```text
486e555085227b8a18334bbe6f9bcea045f45c482acc50a7d5d98db5cad4d718  proof
f8dc1f6b19805eafd870fb99d33bb808a179286980c27bdef271349db19d6b30  test
```

The structural regression reconstructs the old one-quarter exponent barrier, the
translation-Young mass, the `ell^(-2)` to `ell^(-3/2)` cutoff-error conversion, the
`(2pi)^(-6)` and `ell^9 ell^(-6)` Fourier factors, a finite packet's zeroth/first/second moments,
and the actual rational Leray--Biot--Savart kernel with its second-order dilation remainder.

### Revised frontier and exact truth boundary

Bounded defect is no longer an open scale-free target. The next shape-level target is Euclidean
extremizer and deficit rigidity: prove existence and classify extremizers, or establish a
quantitative stability theorem that converts the sharp deficit

```text
A e_R(W)^(3/4)D_R(W)^(3/4)-|S_R(W)|
```

into distance, modulo amplitude, translation, and critical scaling, from a controlled Euclidean
profile family. The sharp periodic lower-order inequality controls the value of ultraviolet cap
sequences but not their shapes. It does not imply a finite-cap maximum of `Phi`, a full stationary
shape, or Euclidean near-extremizer compactness.

The trajectory bridge remains separate and unchanged. Nothing proves that a dangerous or
super-Osgood episode of

```text
A(t)=L nu E'(t)/E(t)^2
```

produces a small **full** dual residual. Even with such near-stationarity, quotient-low coercivity,
a quantitative nonlinear remainder, and a dynamical exit theorem remain necessary.

The now-promoted arbitrary-bandwidth seven-pair theorem closes only its `t=0` disjoint-matching
normal form. The other seven-pair protector topologies and the support-size-independent
representation-closed residual-peeling problem remain open.

Navier--Stokes global regularity and finite-time blowup remain unsolved. This sharp variational
inequality does not control a Navier--Stokes trajectory and does not solve the Navier--Stokes Clay
Millennium problem.

### Documentation verification

The final documentation checkout passed the two documentation-sensitive regressions with
`32 passed in 20.82s` and the focused variational, threshold, bounded-defect, and support-frontier
regressions with `50 passed in 0.63s`. The README structural audit passed, repository-wide Ruff
was clean, strict mypy succeeded across `63` source files, and `git diff --check` was clean. No
full repository test suite was run for this documentation-only checkpoint.

## 2026-08-25 — Seven-representative disjoint-matching promotion

### Exact theorem and scope

Commits `161b4fa`, `484d0f2`, and `5bb5fee` promote the E0
[proof](../proofs/arbitrary-bandwidth-seven-disjoint-matching-obstruction.md) and exact structural
regression for one arbitrary-bandwidth seven-representative normal form. Let `K=-K` be the finite
exact nonzero Fourier support of a real Hermitian, mean-zero, divergence-free trigonometric
polynomial. Assume that `K` has seven positive antipodal representatives, spans `R^3`, contains a
noncollinear triad `p+q+r=0`, and has four distinct off-plane representatives satisfying

```text
a+b=p-q,                 c+d=p-r.
```

This is exactly the `t=0` disjoint-matching protector topology. If both transverse components of
`DS(u)` vanish at every actual-absent character, the theorem proves

```text
S(u)=0  or exact support is contradicted.
```

The statement is not the arbitrary-seven theorem. It does not cover `SS/OS+spare`, star/path,
`t=1/2` spare-breaking, or the `t=3` rank-raiser case.

### Finite arrangement and generic closure

In the formal basis `(a,p,q)`, write

```text
p=(0,1,0),       q=(0,0,1),       r=(0,-1,-1),
a=(1,0,0),       b=(-1,1,-1),
c=(alpha,beta,gamma),
d=(-alpha,2-beta,1-gamma),         alpha!=0.
```

Every signed supported mode is affine in `(alpha,beta,gamma)` with coefficient in
`{-1,0,1}`. Comparing every unordered signed pair sum, including repetitions, against every
other pair sum, every signed supported mode, and zero yields `331` raw parameter points. Exactly
`226` satisfy rank three and exact support. Away from that arrangement, every block used by the
argument is literally singleton and actual-absent.

The unprotected old difference `q-r` either gives a generic old-plane label that kills the active
triad, violates Gram positivity and the protector triangle inequalities, or leaves the equal-shell
relation `|q|^2=|r|^2`. For noncollinear cross pairs, the two-sided generic plane graph is
`K_(2,2)` with precisely the equal-input-shell edges removed. Connected-component planarity,
directed labels at `p`, exact shell equations, and Gram positivity close the cross-matched,
three-plus-one, and all-equal patterns off the arrangement. The endpoint-collinear loci reduce by
swaps to `c=lambda*a`; their three surviving shell patterns close by component planarity,
positive-definite Gram restrictions, and explicit determinant inequalities without dividing by a
variable factor.

### Exact finite closure and tensor certificate

At the 226 valid arrangement points, the regression reconstructs the complete signed support,
all unordered pair fibers with repetition, all noncollinear two-sided generic singleton edges,
every maximal compatible plane set, and all three nongeneric shell choices for each excluded
edge. It obtains

```text
11,590  maximal compatible plane sets,
   878  terminal Gram row spaces,
   864  spaces with exact nonzero positive-semidefinite separators,
    14  open spaces.
```

The normalized manifest has SHA-256
`d390e56db32ed424c3af2bc00039129c84327c2c61649e47e77d9e64d77859ec`. The 14 open spaces are
the locus `alpha=-1`, `gamma=0`, with seven listed `beta` values and their endpoint swaps. The
central `beta=3/2` branch is equal-shell and has zero stretching. Pair swap reduces the remaining
positive-definite cases to

```text
beta=-2: t>(5+sqrt(57))/2,
beta=-1: t>4,
beta= 1: t>1.
```

The repaired proof reconstructs four literal actual-absent singleton fibers and uses two of them
to put the coefficients at `b,d` on exact one-dimensional lines. At `r`, it then derives the two
complete symmetrized `DS` covectors by summing the stripped stretching tensor over all six
permutations. Their determinants, including normalization, have leading constants

```text
-135/2,                 -108,                 -54.
```

Every remaining determinant factor is nonzero on the appropriate positive-definite interval.
At `beta=-2,t=7`, one individual covector component vanishes, but the full determinant does not.
The two independent actual-absent equations therefore force both transverse coordinates of the
coefficient at `r` to vanish, contradicting exact support.

### Review history and frozen evidence

The initial independent exact-census review reported `1 passed in 498.66s` and found one High
omission: the first packet had not derived a first-principles `DS` tensor closure for the final 14
row spaces. Repair commit `484d0f2` added the literal fibers, all six tensor permutations, exact
covectors, and determinant identities. Its repair review reported `3 passed in 0.11s` and one Low
wording finding at `t=7`. Final repair `5bb5fee` made the exact distinction between a vanishing
component and a nonvanishing determinant. The final frozen review reported `1 passed in 0.03s`,
no actionable findings, and theorem-clean status only for the `t=0` disjoint-matching normal form.

The promoted SHA-256 values, independently recomputed after the final repair, are

```text
b8c0d604448346bfb769073a725a256c30428cc8423360e1dceddd7ecdd46490  proof
72e42c39fb0efa2833d2cdd1840143a4a55b3240f0cab08419d1f04cfc7064ca  test
```

### Remaining frontier

The `SS/OS+spare`, star/path, `t=1/2` spare-breaking, and `t=3` rank-raiser topologies remain
open. So do occupied equations, full stationarity, arbitrary finite support size, infinite Fourier
tails, the representation-closed residual-peeling problem, and every trajectory residual,
coercivity, nonlinear-remainder, and dynamical-exit bridge.

The separate scale-free frontier remains Euclidean extremizer existence/classification and
quantitative deficit rigidity. Navier--Stokes global regularity and finite-time blowup remain
unsolved. This narrow finite-support outer theorem does not solve the Navier--Stokes Clay
Millennium problem.

### Documentation verification

The amended checkout passed the documentation-sensitive regressions with `32 passed in 21.04s`,
the repaired seven-mode tensor regression with `1 passed in 0.15s`, and the focused variational,
threshold, bounded-defect, and support-frontier regressions with `50 passed in 0.62s`. The README
structural audit passed, repository-wide Ruff was clean, strict mypy succeeded across `64` source
files, and `git diff --check` was clean. An accidentally started exhaustive seven-mode census was
stopped before completion on explicit instruction and is not counted as a pass; the final
integrated gate owns that run. No full repository test suite was run for this documentation-only
amendment.

## 2026-08-25 — Final threshold endpoint seal

### Complete deterministic Python manifest

The sealed endpoint is main commit `c56819fcc3dcc68f8421915335ec1132b7009a66`. The endpoint test
manifest partitions all `46` modules matching `tests/test_*.py` into eight deterministic shards.
The sorted union of the shard manifests equals the sorted checkout glob, every module occurs in
exactly one shard, and no test module is omitted.

The initial parallel launch through `uv` executed **zero tests**. Each launcher stopped at the
local read-only cache-lock boundary before pytest collection. That attempt is neither a test
failure nor a pass and contributes no result to the endpoint totals.

The same eight-shard manifest was then replayed directly with the repository's pinned `.venv`.
Every shard exited zero, and the aggregate result was

```text
408 passed, 1 expected skip.
```

The single skip is the explicit opt-in size-ten exhaustive census guarded by
`NS_RUN_SIZE_TEN_EXHAUSTIVE=1`; its test describes the separate 15-minute, 13-GiB run and does
not execute in the ordinary suite. The two slow exact shards completed as

```text
arbitrary-seven final shard: 33 passed in 545.91s
arbitrary-six shard:         78 passed in 492.71s
```

These are direct pinned-environment results, not inferred totals and not a continuation of the
zero-test `uv` launch.

### Endpoint static and native gates

At the same endpoint, repository-wide Ruff was clean and strict mypy succeeded across all `64`
source files. `git diff --check` was clean. The size-nine and size-ten native verifiers both built
cleanly in strict C++20/OpenMP mode with warning-as-error coverage, including
`-Wall -Wextra -Wpedantic -Wshadow -Werror`.

This seal verifies that every committed Python test module belongs to the deterministic replay,
that every executed shard succeeded, and that the static and strict native compilation gates are
clean. It does not turn bounded enumeration, regression evidence, or the finite-support outer
theorems into a support-size-independent proof.

### Exact remaining bridges

The finite-support frontier remains the unproved representation-closed residual-peeling theorem.
For seven positive representatives, only the `t=0` disjoint-matching normal form is proved at
arbitrary bandwidth; `SS/OS+spare`, star/path, `t=1/2` spare-breaking, and the `t=3` rank-raiser
case remain open. Occupied equations, full stationarity, arbitrary finite support size, and
infinite Fourier tails remain uncontrolled.

The scale-free variational frontier is Euclidean extremizer existence/classification and
quantitative deficit rigidity. The sharp periodic inequality and `O(1)` cap defect control values,
not the shapes or compactness of near-extremizers, and do not produce a finite-cap stationary
maximizer.

The trajectory bridge is also open. Nothing proves that a dangerous or super-Osgood episode of

```text
A(t)=L nu E'(t)/E(t)^2
```

produces a small full dual residual. Even if near-stationarity were obtained, quotient-low
coercivity, a quantitative nonlinear remainder, and a dynamical exit theorem would still be
required.

Navier--Stokes global regularity and finite-time blowup remain unsolved. The endpoint is a sealed,
fully replayed evidence checkpoint; it is not a solution of the Navier--Stokes Clay Millennium
problem.

### Seal documentation gate

The journal-only seal passed the documentation-sensitive regressions with
`32 passed in 20.88s`. Repository-wide Ruff was clean, strict mypy succeeded across `64` source
files, and `git diff --check` was clean. No full suite or exhaustive census was rerun for this
documentation commit; the eight-shard endpoint replay recorded above is the sealed execution.

## 2026-08-25 — Euclidean attainment and dynamics-route correction

### Euclidean sharp-constant attainment

Commit `0c02a20` proves that `C_R3` is attained in the natural homogeneous velocity class and that
every maximizing sequence is compact in vorticity `H1`, modulo amplitude, translation, and
critical scaling. Normalize by

```text
||Omega_n||_2^2=||grad Omega_n||_2^2=1.
```

The one external theorem is Okumura's inhomogeneous Sobolev profile decomposition with
`m=1,p=2,N=3,q=3`. Its primary arXiv URL, verified TeX SHA, and exact source lines are pinned in
`sources/README.md`. The new proof derives the vector/solenoidal extension, separate `L2` and
gradient decoupling, cubic Biot--Savart decoupling, and strict equality analysis. Two profiles
would make the sharp chain strict, so exactly one consumes both norms and the translated sequence
converges strongly in `H1`.

The optimizer's Euler--Lagrange equation is

```text
P F(Omega_*)=(3s_*/2)(1-Delta)Omega_*.
```

It follows from the unconstrained derivative of the `C1` sharp quotient. An initial attempt to pin
the multipliers by differentiating the critical dilation at `H1` had a regularity gap; independent
review caught it before commit. The quotient derivative repairs the proof without presupposing a
dilation generator in `H1`. The equation controls zero frequency and puts the selected velocity
in inhomogeneous `H2`, although maximizing-sequence compactness remains valid only in the
homogeneous velocity topology.

The final independent review found no actionable issue. The adjacent gate passed `25 passed in
0.02s`; Ruff was clean, strict mypy succeeded over `65` files, and whitespace checks were clean.
The frozen proof, test, and source-index hashes are respectively

```text
a0dcb7ffe468d96e63aeef05fbe03395b8bd52abd3ddd6116e4ab3b62dcedb54
8633f50472aad2c7fa2205229896d7d6592c462b0247fffd7de0dd7257393695
547ddce5c1fc417661367c77b52cb40cf9b67d9c68a60fcc02407ae9eda792ba
```

This proves existence and a qualitative deficit modulus. It does not classify the optimizer set,
identify the full Hessian kernel, or prove a quadratic stability gap.

### Exact vanishing-saturation and ultraviolet first-contact branch

Commit `2fae5b9` adds two exact route obstructions. First, at any sublinear Osgood barrier contact,

```text
theta=[nu^2/(gamma L)]A/E ->0.
```

Second, the bounded-defect inequality gives

```text
D(v) >= [(A sqrt(2E)/(4Lnu)-b)/a]^(4/3).
```

Thus high-enstrophy first contacts simultaneously have vanishing saturation and ultraviolet
normalized scale. Hypothetical super-Osgood spike sequences also leave every fixed `D(v)` class,
although their saturation is not determined. The same packet proves the exact Hilbert projection
of the full residual onto the normalized material velocity. That scalar observation supplies a
lower bound on the dual norm, not an upper bound.

### Smooth-data state-only counterfamily

Commit `ab64769` proves that the missing full-residual bridge cannot be pointwise in the displayed
state variables. Two disjoint compact positive-stretching copies with amplitudes one and two have

```text
D log Theta(W)[h]=-16/15.
```

After critical concentration in one torus chart and amplitude multiplication by
`lambda^beta`, `1/2<beta<3/2`, the exact smooth periodic data satisfy

```text
D(v_lambda)->infinity,
theta_lambda->0,
r(v_lambda)>=delta>0,
limsup A_lambda/g(E_lambda)=infinity
```

for every positive nondecreasing Osgood control `g`. These are different initial data, each of
which launches a local smooth solution; they are not one trajectory and not a blowup construction.
They falsify a state-only inference from large `A` plus the sharp-inequality data to small full
residual, not a history-dependent alignment or exit theorem.

The same proof derives the exact cap-KKT residual factorization. Its first review found a genuine
zero-times-infinity mistake: zero multiplier mismatch makes the residual covector zero even if the
separate `H3` factor is unbounded. The final theorem uses an explicit three-way case split. Review
also narrowed one conclusion that had referred too broadly to all scalar criteria. After both
repairs, independent review returned no actionable findings. The focused-plus-adjacent gate passed
`62 passed in 0.03s`; Ruff was clean, strict mypy succeeded across `66` files, and whitespace
checks were clean. The final proof and test hashes are

```text
7ecc68b0d31e2dd499a4dbcd900dae6c49fce91e39f2bd942305b58f212489b5
7dc71672ddfaadc9fcc5c237c07d1ccbbbec61c24882dc14b4e6f2d8893cc8f0
```

### Revised frontier and truth boundary

The Euclidean existence question is closed. The next variational target is optimizer
classification and a uniform quadratic Hessian gap modulo all continuous symmetries. The dynamics
target is no longer a state-only trajectory-to-residual lemma: it must use history, alignment, or
rapid exit on an interval and must survive critical recentering on expanding domains.

Navier--Stokes global regularity and finite-time blowup remain unsolved. These results prove an
extremizer theorem and rule out a tempting proof route; they do not solve the Clay Millennium
problem.

## 2026-08-25 — Seven-mode SS/OS closure and the history-action barrier

### SS/OS+off-plane-spare discovery audit

The next arbitrary-bandwidth seven-pair shot treated the shared-protector cores

```text
SS: a+b=p-q,       a+c=p-r,
OS: a+b=p-q,      -a+c=p-r,
```

with one unused spare `d` outside the triad plane. The symbolic breaker derivation proved that an
old actual-absent fiber can change only when `d=+-s`, `d=+-s/2`, or `d=+-(s-z)`. After exact
support and off-plane filters, the sets have 85 SS and 93 OS points. Outside those sets, the old
six-pair equations and stretching are literally inherited from the sealed arbitrary-six theorem.

The finite shell/plane census produced 3,797 SS and 3,816 OS maximal compatible plane sets. These
reduce to 449 and 323 terminal Gram spaces, respectively; exact PSD row-space separators close
443 SS and 319 OS spaces. The ten open objects consist of six SS and four OS rank-five RREFs, so
each has a one-dimensional positive Gram ray.

The first arithmetic closure was rejected before commit. It had treated nonsquareness of the
normalized value `D_4(g)` as invariant under rescaling, although `D_4(lambda g)=lambda^3D_4(g)`.
Three SS rays were repaired by retaining the scale square class and reducing to rational norm
equations whose right sides have odd `3`-adic valuation. Two OS rays reduce to
`y^2+z^2=8/3` and fail by descent modulo three. More importantly, the OS ray

```text
d=(2,1,2),       g=(3,1,3,0,-5,-1),       D_4=8
```

has a genuine scale-two integer realization. The false arithmetic proof would have deleted it.
Its canonical support is

```text
{(0,1,-1),(1,-2,1),(1,1,-2),(1,1,2),
 (1,2,1),(2,-1,-1),(2,1,1)}.
```

Independent complete fiber enumeration found 14 signed modes, 105 unordered signed pairs with
repetition, 87 pair sums, and 74 signed actual-absent characters. Four generic singleton blocks
force the relevant endpoint coefficients into the plane normal to `(1,1,1)`. Two further literal
fibers give covectors `(-96,-24)` and `(-96,216)` at one target, with determinant `-23,040`.
A redundant target gives primitive equations

```text
delta_0+2delta_1=0,
9delta_0+2delta_1=0,
```

whose determinant is `-16`. Both closures contradict exact support under the stated absent-`DS`
hypothesis. A review of the standalone discovery certificate found one reporting defect: its
last line said only that exact support was contradicted, omitting the conditional `DS=0` premise.
The repository theorem never inherited that unconditional wording.

The common exceptional orbit closes by two more full tensor calculations. The OS covectors have
determinant `-2,211,840`; the SS equations at conjugate targets force mutually incompatible signs
unless the target coefficient vanishes.

### Frozen-review repairs

The first complete focused run exposed an orbit-normalization assertion while the file was being
edited. The failure came from a pre-patch process snapshot; coordinate swap followed by antipodal
recanonicalization repaired the third SS fixture. The clean rerun passed all six then-collected
cases. A root audit then noticed that the proof called the open objects rays without directly
asserting rank five. All ten RREFs were recomputed, each rank was confirmed, and commit `b999eef`
added the explicit nullity-one assertion.

Whole-packet hostile review still returned `revise`. Although the literal fixtures and tensor rows
were correct, the arbitrary-bandwidth quantifier lacked the bridge from every realization of a
Gram ray to its displayed fixture. It also found the surviving count printed as four instead of
five. Commit `155f3ff` repairs both. If

```text
B^T B=lambda g,       B_0^T B_0=lambda_0 g,
```

then determinant valuations show `lambda/lambda_0=s^2` with rational `s>0`, and
`O=s^(-1)BB_0^(-1)` is rational orthogonal. Hence `B=sOB_0`. The similarity bijects the full
signed/repeated pair ledger, preserves occupancy, absence, shell genericity, divergence,
Hermitian symmetry, and exact support, and multiplies every grouped stripped-tensor row by `s^3`.
The two cross-product orientation signs cancel even when `det(O)=-1`. A two-row determinant gains
only the nonzero factor `s^6`.

The repair regression applies this bridge to all five surviving rays. It checks scale three and
an improper orthogonal map, full fiber-ledger transport, shell scaling, determinant scaling, and
six-permutation tensor covariance. The independent rereview added rational `3-4-5` orthogonal
maps of both determinant signs at scale `7/3` and returned no actionable findings.

The promoted commits and final artifacts are

```text
9cb467d  proof: close seven-mode SS OS spare cases
b999eef  test: pin seven-mode Gram ray nullity
155f3ff  proof: bridge seven-mode Gram fixtures

d29b86e22cdfe96f39e28634c8994abd29635ab0db4de5ab88dee06bbaa9a1ca  proof
c56fc72c32947032f5e9908cfc22e261d527a744a497d53dde453e6e9d9bd56a  test
```

The final focused result was `7 passed in 331.65s`; arbitrary-six plus the disjoint-seven
dependency chain passed `22 passed in 795.87s`. Ruff, strict mypy, and diff checks were clean.
This closes only the SS/OS shared-protector forms with an off-plane spare. Planar spares,
star/path, `t=1/2`, and `t=3` remain open.

### Log-enstrophy history-action no-go

The separate trajectory attempt changed clocks to

```text
sigma=log(E/E_0).
```

On a positive-production interval, the exact identities are

```text
d sigma/dt=A E/(L nu),
-dK/d sigma=2L nu^2/A,
partial_sigma log Theta(v)=D log Theta(v)[v_sigma].
```

The first two show that high efficiency makes log-enstrophy time cheap in kinetic energy. The
third tests one material direction. Its exact Hilbert projection contains an uncontrolled
orthogonal residual term, and endpoint integration supplies a lower bound on residual-speed
action rather than an upper bound.

Commit `1e0737c` turns this into a narrow information theorem. The scalar history
`E=M(T-t)^(-alpha)`, `1/2<alpha<1`, obeys the energy equality and cubic estimate, has finite
kinetic loss and finite ordinary-time efficiency mass, but infinite log-enstrophy time and
eventual permanent violation of a logarithmic barrier. An exact `R3` Hilbert decoration keeps the
shape quotient constant along a rotating path, places residual magnitude `delta` entirely in the
unobserved direction, and has infinite residual action at finite sigma-clock kinetic cost. This
model satisfies the displayed scalar, ray, and material identities but is explicitly not a
Navier--Stokes trajectory.

The same note computes the two-copy quotient gap

```text
J(W)/J_* <= 9/5^(3/2),       81<125.
```

Thus even quantitative Euclidean optimizer compactness cannot receive every dangerous state
without first proving dynamical near-maximization. Independent review found the theorem sound and
identified weak direct coverage. The regression was strengthened to assert a nonzero Pythagorean
projection, the strict `x=2` ray inverse, linearly growing residual action, and the exact finite
cost `2Lnu^2/(pA_0)`. The adjacent gate passed `53 passed in 0.03s`; static checks were clean.

```text
294568141be40e579a926fecfc26ee08e61a8bcee6eb45c85e8f9dbfed51da18  proof
087661924f674cfb992aa689ee66dc01fa8085cd2bc13ebe46954adcc7746b08  test
```

### Revised exact frontier

There is still no Navier--Stokes or Clay solution. The finite-support frontier is now narrower,
not closed: planar-spare, star/path, `t=1/2`, `t=3`, occupied equations, arbitrary support size,
and infinite tails remain. The dynamics frontier is also sharper. Neither pointwise dangerous
states nor integration of the known material projection can produce stationarity or exit. The
smallest viable new input is a scale-uniform expanding-domain spacetime modulation/observability
theorem controlling the orthogonal residual or a coercive action, plus uniform exit,
overshoot, and re-entry control across both vanishing-ray-factor branches.

### Integrated endpoint replay

The theorem-and-documentation endpoint for this packet is
`817a7d1be219319d2a0e0de4e5b9e135a21b1d53`. Collection found exactly 442 tests across all 50
modules matching `tests/test_*.py`. The sorted manifest was replayed one module per pinned-venv
pytest process with eight concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 8 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The aggregate endpoint result is therefore

```text
441 passed, 1 expected skip.
```

The skip is the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as execution of
that 15-minute, 13-GiB certificate. The three longest arbitrary-bandwidth modules reported

```text
six-representative theorem:             20 passed in 413.17s
SS/OS+off-plane-spare seven theorem:     7 passed in 444.18s
disjoint-matching seven theorem:          2 passed in 611.01s
```

Repository-wide Ruff was clean, strict mypy succeeded across 68 source files, and
`git diff --check` was clean. The seven-, eight-, nine-, and ten-representative native verifiers
were also rebuilt at this endpoint with

```text
-std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and all four compilations exited zero. This replay verifies the committed finite theorems and
regressions. It does not execute the opt-in exhaustive size-ten census again and does not close
any of the mathematical scope boundaries stated above.

## 2026-08-25 — Autonomous endpoint dynamics and observability barriers

### Question and change of perspective

The next attempt did not add another scalar barrier. It asked whether the positive-production
Navier--Stokes equation itself could be quotiented by enstrophy amplitude and written as a closed
phase portrait. The hope was that either ray endpoint would then acquire a one-sided dynamical
law strong enough to force exit. In parallel, the attempt tested whether adding successively more
PDE-generated directions could recover the full sharp-quotient residual missed by the material
scalar.

This produced one exact trajectory reduction and several exact obstructions. The reduction is
genuine Navier--Stokes dynamics. The kinematic and abstract countermodels are explicitly not one
Navier--Stokes trajectory. The finite dynamic-frame and threshold-sign counterexamples are exact
smooth rank-three periodic states. None is a global-regularity proof or a blowup construction.

### The autonomous shape--ray system

Commit `81beb3a` starts with a smooth real mean-zero periodic solution on an interval where
`R=E'>0`. Set

```text
c=sqrt(2E),       v=u/c,       sigma=log(E/E_0),
S=(v,N(v))_E,     D=(v,Lambda v)_E,
x=3cS/(4nuD)>3/4.
```

Quadratic homogeneity gives the closed system

```text
v_sigma
 =2x N/[S(4x-3)]-3 Lambda v/[2D(4x-3)]-v/2,

x_sigma/x
 =1/2+DS[v_sigma]/S-DD[v_sigma]/D,

A(v,x)=3LS(v)^2(4x-3)/[4D(v)x^2].
```

The intrinsic tangent fields

```text
Y=N/(2S)-v/2,       Z=N/S-Lambda v/D
```

make the ray-endpoint geometry exact:

```text
v_sigma=Y+3Z/[2(4x-3)].
```

The `x->infinity` endpoint is normalized Euler shape flow. The `x->3/4+` endpoint is the
nonlinear--viscous mismatch direction after changing to a fast clock. A kinetic pairing produces
the strict PDE identity

```text
K(v)_sigma=-K(v)-3/[2D(v)(4x-3)],
```

and its exact integrating-factor budget. This is additional PDE information absent from the
earlier abstract Hilbert history model.

The first draft treated the endpoint only through the singular `sigma` clock. Review correctly
rejected using that clock at `R=0`. The repaired proof defines the palinstrophy clock directly in
physical time,

```text
d tau/dt=2nuD/3,       y=4x-3,       H=log(S/D),
B=DH[Y],               C=DH[Z],
```

and derives without dividing by `R`

```text
v_tau=yY+3Z/2,
y_tau=(y+3){y(1/2+B)+3C/2},
K_tau=-yK-3/(2D).
```

At the threshold,

```text
v_tau=3Z/2,       y_tau=9C/2,
E''=nu^2 c^2D^2 C.
```

Thus `C` is exactly the threshold-crossing scalar. The note also gives a correct first-event
exit dichotomy under a uniform negative bound on `C` and a bound on `B`; it does not assume those
bounds hold. The other endpoint is compactified by `r=1/x`:

```text
v_sigma=Y+3rZ/[2(4-3r)],
r_sigma=-r{1/2+B+[3r/(2(4-3r))]C}.
```

Energy dissipation and Fourier interpolation yield an independent universal necessary condition:
if a maximal periodic strong solution has finite terminal time, then

```text
K(v(t))->0,       D(v(t))->infinity.
```

The review history matters. One review repaired fixed-Sobolev-domain language and required the
maximal-strong qualifier. A later review caught both the threshold clock error and a missing
alternative allowing the smooth lifespan or an assumed bound to fail before exit. The final
packet passed independent review with no actionable findings.

```text
81beb3a3d798939fcf3881183e71e6f3aa3ecd37  commit
9c6966cdb775df8df1e5f19fa822b60add99c1d73f1a7b31c45520b1a5814fe8  proof
25b8ae4bcd1281313181c666a53d0e810b282387079c5cf35f5e30e50544184f  test
```

### Scalar, finite-jet, and two-direction limitations

Commit `5de34c1` first strengthened the history no-go without pretending its constructed path is a
solution. Along a genuine smooth normalized solution, with `P=N-sv`, `Z=Lambda v-dv`, and
`a=cs-nud`, it derives

```text
v_sigma=(cP-nuZ)/(2a),
k_sigma=-k-Lnu^2/(AE),
d_sigma=[c(P,Z)-nu||Z||_E^2]/a,
||v_sigma||_E^2=||cP-nuZ||_E^2/(4a^2).
```

A concentrating curve of smooth periodic rank-three states then satisfies the current scalar
balances, the energy equality, cubic control, normalized kinetic identity, `A~E^(1/4)`,
`theta->0`, `d~E`, and zero material residual projection while its residual-speed action is
infinite. It is not one PDE trajectory because it does not satisfy the full vector equation. Its
purpose is exact: any successful proof needs a full-vector modulation, commutator, or coercive
estimate not encoded in those scalar identities.

```text
5de34c1a5c35cd165f18ac247a1b3f0fe1e3dc61  commit
d916c3a67b89071f7fa8d91f07c30977e650b83acc50000c8c05b87281c308e4  proof
11e1a0a260d23866b2ef30ddeffb361c48369864b826f8882410da9712c47509  test
```

Commit `bbef543` asked whether differentiating the observed scalar repeatedly fixes that gap. On
an abstract `C^m` Hilbert sphere, for `V_1=v_sigma`, `V_(j+1)=nabla_sigma V_j`, `R_0=df`, and
`R_(k+1)=nabla_sigma R_k`, the exact hierarchy is

```text
d^n f/dsigma^n
 =sum_(k=0)^(n-1) binom(n-1,k) R_k[V_(n-k)].
```

The higher scalar jets mix the desired residual evaluations with covector jets. An exact `S^2`
model has `V_1,V_2` spanning the tangent plane, every raw scalar jet zero, and a nonzero residual
hidden by Hessian cancellation. The first Navier--Stokes statement was too broad: `D(v)` is an
`H2`-scale quantity, so `log Theta` is not `C^m` on the bare `H1` enstrophy sphere. Review caught
this. The final theorem is abstract and lists the stronger-manifold or enstrophy-dual extension
hypotheses required before it can be applied to the PDE.

```text
bbef54318a78305b1589fab07ae48700c8a395dc  commit
82bb0d3604f9bc1b8cd42f8eef5048d3c66d20448fb9110d3351bea79981e891  proof
ee1954776717d2168ba5779a2b7368899ad9d0c0f74b45d749e6ce8794ff6107  test
```

Commit `42c20df` then computes the exact missing component. On the smooth domain where the
enstrophy gradients exist, let `h=grad_E^T H`, `g=grad_E^T log Theta`,
`W=span{Y,Z}`, `G=Gram(Y,Z)`, `p=(B,C)`, and `s=(4,-2)`. Then

```text
g=4h+4Y-2Z,
P_W h=L G^dagger p,
P_W g=L G^dagger(4p+Gs),
||g||_E^2=(4p+Gs)^T G^dagger(4p+Gs)+16||P_(W^perp)h||_E^2.
```

An exact algebraic model on `S^3` holds `B=-1`, `C=1/2`, and `G=I` fixed while making the
orthogonal residual `4M e_3` arbitrary. The model is not a Navier--Stokes nonlinearity. It proves
that the two scalar endpoint coefficients cannot algebraically control the full residual without
new PDE structure.

```text
42c20df08f17b6473d4019061af42d23c7e10ddf  commit
d84a8753dce50d6a44de67b16fb70f7661b1edda96c63ceab95d7551cfec835a  proof
93503f4cabe4d405b262b332ee367e3bbbc7119585fa9a679fe3d0d69b3acbeb  test
```

### Frozen dynamic-frame obstruction

The next attempt used more than `Y,Z`. It formed a frozen-state quotient Krylov frame from the
ray-optimal shape field `X`, removing the amplitude and three translation gauges:

```text
H_0=P X,       H_(j+1)=P DX_v[H_j].
```

The numerical implementation evaluates the complete enstrophy-dual residual on a retained
doubled Fourier cube and verifies the support required by each derivative. Sixteen deterministic
bandwidth-one probes all retained a nonzero orthogonal fraction. Seed five, followed through six
directions at `N=26` and `N=38`, ended at `0.712500365391`. An independent bandwidth-two probe
ended at `0.717566232365` at both resolutions. These are E1 numerical observations.

Commits `f594625` and `1f0433d` promote an exact rational certificate. Its four positive
representatives have normalized-Parseval invariants

```text
(e,S,D)=(84,2,652).
```

The complete residual evaluation domain has 17 positive representatives and 68 real transverse
directions; the residual is nonzero on 13 representatives or 26 signed modes. Six exact rational
Krylov directions have signed support counts

```text
24, 60, 138, 274, 474, 754.
```

For every prefix of length one through six, the Gram matrix augmented by the full residual has
positive determinant. The exact ordered determinant packet has digest

```text
ebef2812cd39e542a4d3ccd126256d5660424134846f2fb5b836e73669a9221b.
```

The enstrophy-isometric dilation `U_n v=n^(-1)v(nx)` transports the entire obstruction to
arbitrarily large finite bandwidth. Hostile review independently checked `DX` by finite
differences, support and dealiasing, gauges, exact Gram determinants, dilation, and the sixteen
seed sweep. It found two record defects: a confused 17-versus-13 representative count and an
unstated normalized-Parseval convention. The repair states both counts and proves that switching
to volume-integrated pairing multiplies `(e,S,D)` by `V`, the residual representative by
`V^(-1)`, and `det Gamma_m` by `V^(m-1)` without changing any span conclusion. Final review was
clean.

```text
f594625429299a8026e0d6624434348c6ea3ad6f  implementation commit
1f0433d2cffd9b780e4c6dc8208232d55da6b4c5  review-repair commit
9d505f977a0049320c8d46ac3b0026a059c6f62e2f2e0d8466817646ae496d2d  proof
0294b16adb3face60522aa23765b86b37a5fc07dafec853d6f104368e2c8d55b  source
c8ea122bab56c923376b9a078367f14ff6e3bd07fd5a1adfbfed865350988205  test
```

This closes only the first six frozen directions. It does not rule out an infinite Krylov frame,
a time-dependent moving frame, a commutator estimate, or a spacetime residual-action bound.

### Exact sign-indefinite threshold family

Instead of assuming a sign from sampled generic fields, the attempt solved for a low-mode family
symbolically. Commit `e2bb7aa` reconstructs one four-representative Hermitian family
with parameter `delta!=0` and `x=delta^2`. Its support contains the coordinate axes and therefore
has rank three. Exact complete-support convolution gives

```text
(w,w)_E/V=204+2x,       S(w)/V=4,       D(w)/V=348+2x,
q4(w)/V=-144/5+212x,    q3(w)/V=-40,    q2(w)/V=1272+4x.
```

After enstrophy normalization,

```text
C(v_delta)=(x+102)P(x)/[10(x+174)^2],
P(x)=265x^3+92184x^2+8010532x-1100976,
P'(x)>0       for x>=0.
```

Two exact rational parameters prove both signs:

```text
delta=1/3: C=-140541283229/1988946090<0,
delta=1/2: C= 23752695041/77729440>0.
```

The regression retains all 24 nonlinear modes using `Fraction` arithmetic. Independent hostile
review rebuilt the nonlinear term with the alternate advective formula
`-P((u dot grad)u)`, enumerated all 33 pair sums, recomputed `DH[Z]` directly, and checked
normalization, homogeneity, Hermitian symmetry, transversality, rank, and the polynomial signs.
It returned no actionable findings.

```text
e2bb7aaac030c0dd1f867550e13e912f53fd1412  commit
a8d62b30f31ffbcaeb67e3a5d61d845425f3edeae192ba43adc27e2cb1f90c04  proof
7baf7452beb0ed78577e5f7d84b13c0efeb2f0e7fb31904cfeadd4b40df94a55  test
```

The result is stronger than the failed numerical sign conjecture and narrower than a trajectory
statement: `C` has no universal sign on smooth positive-stretching rank-three states. Therefore
the threshold cannot be classified as globally attracting or repelling by a pointwise sign
argument.

### Revised frontier and truth boundary

The exact autonomous reduction has converted the vague trajectory gap into two concrete endpoint
problems. The evidence now rules out closing them with any of the following alone:

1. the known scalar balances and cubic inequality;
2. finitely many raw material derivatives without covector-jet control;
3. only the two intrinsic projections `B=DH[Y]` and `C=DH[Z]`;
4. the first six frozen quotient-Krylov directions;
5. a universal pointwise sign of the threshold scalar `C`.

The smallest surviving target is a genuinely PDE-specific, scale-uniform full-vector theorem. It
could be an infinite moving-frame observability estimate, a commutator/modulation inequality
controlling `P_(span{Y,Z})^perp grad H`, or a coercive spacetime functional. It must interact with
the kinetic budget and both desingularized endpoint systems to give uniform exit, overshoot, and
re-entry control.

Navier--Stokes global regularity and finite-time blowup remain unsolved. The autonomous identities,
finite-frame theorem, and sign-indefinite family are exact advances, but no result here controls
all smooth three-dimensional trajectories for all time.

### Integrated endpoint replay

The theorem-and-documentation input checkpoint was
`131e7001bcd1f89077bbe00c103e281d1b45cf65`. Collection found exactly 476 tests in 56 modules
matching `tests/test_*.py`. The complete sorted manifest ran one module per pinned-venv pytest
process with eight concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 8 -n 1 .venv/bin/pytest -q
```

Every process exited zero, giving

```text
475 passed, 1 expected skip.
```

The skip is the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census. It is not counted as a new run of
the 15-minute, 13-GiB size-ten certificate. The three longest modules reported

```text
arbitrary-six theorem:                  20 passed in 503.13s
SS/OS+off-plane-spare seven theorem:     7 passed in 527.77s
disjoint-matching seven theorem:          2 passed in 709.05s
```

Before the full replay, the six new modules passed together as `34 passed in 143.63s`. Static and
native gates were then replayed independently:

```text
.venv/bin/ruff check src tests
rg --files src tests -g '*.py' | sort | xargs .venv/bin/mypy --strict
git diff --check
python3 .../design-project-readmes/scripts/audit_readme.py README.md --repo-root .
```

Ruff was clean, strict mypy reported no issues in 75 source files, the diff check was clean, and
the README audit found no structural or local-target issue. The bandwidth-two seven-, eight-,
nine-, and ten-representative verifier sources all rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and all four compilers exited zero. This endpoint replay validates the committed theorem packets
and their exact regressions. It does not rerun the opt-in exhaustive size-ten census, prove an
infinite-frame estimate, close either endpoint branch, or solve the Clay problem.

## 2026-08-25 — Local threshold trajectories and scalar cancellation classification

### From a statewise sign to an actual trajectory theorem

The sign-indefinite family initially established only that `C=DH[Z]` has both signs at admissible
states. Combining it with the nonsingular physical-time endpoint system gives more. For the
unnormalized four-representative field `w_delta`, put `x=delta^2`. Its per-volume invariants are

```text
(w,w)_E/V=204+2x,       S(w)/V=4,       D(w)/V=348+2x.
```

For `u_0=a w_delta`, the exact threshold amplitude is

```text
a_delta=nu D(w)/S(w)=nu(x+174)/2.
```

At this amplitude `E'(0)=0`. Differentiating the full PDE vector field once and using the sealed
`q4,q3,q2` values gives

```text
delta=1/3:
E''(0)=-[375514227437099/1180980]nu^4V<0,

delta=1/2:
E''(0)= [28213381479641/20480]nu^4V>0.
```

Smooth periodic local well-posedness therefore produces two actual forward trajectories. The
first immediately enters negative enstrophy production; the second immediately enters positive
production. No backward solution is used. The same nonsingular vector field gives genuine nearby
crossings: sufficiently small data with `y(0)=epsilon>0` near `delta=1/3` cross downward, and
data with `y(0)=-epsilon<0` near `delta=1/2` cross upward. With the sign preserved in a shrunken
neighborhood, the crossing-time bound is

```text
tau_cross<=4epsilon/[9|C(v_delta)|].
```

### Exact second-order tangential entry

The next question was whether every threshold contact must at least be transverse. Define

```text
J_C(v)=DC(v)[Z(v)].
```

At `y=0`, direct differentiation of the actual tau-time system gives

```text
C_tau=3J_C/2,
y_tau=9C/2,
y_tautau
 =(27/4)C^2+(27/2)C(1/2+B)+(27/4)J_C.
```

The exact regression reconstructs `J_C` from unrestricted Fourier convolution. For per-volume
pairing, `z=N(w)/S(w)-Lambda w/D(w)`, it differentiates `S,D,q4,q3,q2` in the direction `z`
using `N'_w` and `N''`, then applies the exact normalization

```text
J_C(v_delta)
 =(204+2x)^2 D_w{q4/S^2+q3/(SD)+q2/D^2}[z].
```

All volume factors and square roots cancel. The result is

```text
J_C(v_delta)=Q(x)/[150(x+174)^4],
```

with ascending coefficients

```text
81713233851769728,
550065995980724736,
-1985795799008313312,
-85174210501183872,
-1493157256184232,
-13752898826880,
-70323109658,
-189550160,
-210675.
```

The parameter mode is a shear, so its self-interaction vanishes. After clearing `D^4`, the raw
degree bound is 17 in `delta`; translation by `pi` in the third coordinate makes the scalar even,
so the degree is at most 16 in `delta` and eight in `x`. Nine exact rational-square evaluations
determine `Q`; four additional values and `x=4/9` are independent checks. The regression directly
recomputes the differentiated convolution at all fourteen values.

The earlier polynomial `P` for `C` is strictly increasing and has one root `x_*` in
`(1/9,1/4)`. Every coefficient of `Q` from degree two upward is negative, so `Q''<0` on the
nonnegative axis. Exact positive endpoint values and concavity give `Q(x_*)>0`. At the exact
algebraic datum `delta_*=sqrt(x_*)`, scaled to the threshold,

```text
y(0)=0,       y_tau(0)=0,
y_tautau(0)=(27/4)J_C(v_(delta_*))>0.
```

Taylor's theorem and the positive physical-to-tau clock imply forward quadratic entry into
positive production. This disproves universal nonzero transversality at the threshold. It is not
a later re-entry theorem because no backward trajectory is asserted.

### Dilation and vanishing normalized kinetic cost

For either rational base solution, integer Navier--Stokes scaling gives

```text
u_(delta,n)(t,x)=n u_delta(n^2t,nx).
```

The normalized shape is `U_n v=n^(-1)v(nx)`, the complete `y(tau)` path is unchanged, and

```text
D(U_n v)=n^2D(v),       C(U_n v)=C(v),
K(U_n v)=n^(-2)K(v).
```

Thus the same local threshold departure occurs at every integer bandwidth while its normalized
kinetic change over the corresponding tau segment tends to zero. This rules out a positive
scale-independent normalized kinetic toll derived only from the dilation-covariant endpoint
identities. It does not rule out a scale-invariant stronger norm or a global constraint coupling
multiple crossings.

The promoted trajectory commit and frozen hashes are

```text
aa0b3176f8b4fd89467db826cb860d679238864b  commit
4f4124773aa88b61be164250295bb8e78570e6aada91098f8cb36e397162874a  proof
b5c7361e94fa7568c5e99bf21323676bcc6a499937bbed90487f7899684c1ae5  test
```

### Complete cancellation classification in four scalar variables

The parallel attempt asked whether a nonlinear combination of `K,D,y,H` could cancel `B,C` and
expose a new Lyapunov functional. Put `q=grad_E^T log D=4Y-2Z` and

```text
J=log(y+3)-H=log(3c/nu).
```

The exact identities are

```text
v_tau=(y+3)Y-3q/4,
(log D)_tau=(q,v_tau),
J_tau=y/2.
```

For `F=Phi(K,D,y,H)`, the chain rule becomes

```text
F_tau
 =Phi_K[-yK-3/(2D)]+D Phi_D(q,v_tau)
  +[Phi_H+(y+3)Phi_y]H_tau+[y(y+3)/2]Phi_y.
```

The complete coefficientwise cancellation equation for `B,C` is

```text
Phi_H+(y+3)Phi_y=0.
```

Its characteristics prove `Phi=Psi(K,D,J)` on `y>-3`. If every remaining unclosed
shape-direction coefficient must cancel without any new relation for `(q,v_tau)`, then formally
`Psi_D=0`, leaving `Psi(K,J)`. In particular,

```text
K exp(2J)=9K(u)/nu^2
```

is only physical energy. The qualifier is essential: this is a classification of exact algebraic
cancellation from the current identities, not a proof that actual PDE values are freely
independent or that no special `D`-dependent functional can be closed by a new estimate.

Two exact rank-three states make natural failures concrete. At `y=0`,

```text
(log D)_tau=(3/2)D log D[Z].
```

The dynamic-frame witness and the `delta=1/3` threshold shape give

```text
D log D[Z]=-13104/26569,
D log D[Z]= 3378244/2455489,
```

respectively. Therefore `D^alpha exp(-pJ)`, `alpha!=0`, has both derivative signs at the
threshold.

More decisively, the complete residual at the rational dynamic-frame witness satisfies

```text
det Gram(Y_bar,Z_bar,g_w)
 =7203324519796608/664225>0,

||P_(span{Y_bar,Z_bar})^perp g_w||_E^2
 =24306650604/35895775>0.
```

This is an exact actual-PDE-admissible statewise obstruction, replacing the earlier abstract
`S^3` example. The first independent review found one proof-record gap: the Gram certificate used
an unnormalized residual while the gradient identity was stated on the normalized sphere. The
repair explicitly inserts

```text
g_w=lambda^(-1)g_v,
Y_bar=lambda Y(v),       Z_bar=lambda Z(v).
```

Final hostile review independently recomputed all fractions, the characteristic equation,
volume cancellation, degree/parity argument, local crossing quantifiers, dilation, and the Gram
bridge, then returned no actionable findings.

```text
d0e0556fc1c3dbc613bc17753ee851fcf0147dc7  commit
01fcf1eadd127cc4297770d8bb5b2d3a12965fecc4c151c714f972a45d538b74  proof
f0a7cb288ebcd719f7805fd401e2c34dfaf1035e9a2de85d6037dae68039f2c9  test
```

The focused promoted gate passed `8 passed`, the wider adjacent gate passed `14 passed`, Ruff was
clean, strict mypy succeeded across 77 Python files, and diff checks were clean.

### Revised exact frontier

The threshold is now known to admit forward exit, forward entry, and a quadratic tangential entry
inside one explicit rank-three finite Fourier family. Neither pointwise sign, nonzero
transversality, normalized kinetic crossing cost, nor an exact first-derivative functional of
`(K,D,y,H)` can supply the global mechanism.

The next full-vector target is the evolution of `h=grad_E^T H` and its component orthogonal to
`span{Y,Z}`. The prospective identity contains a genuine viscous term, but differentiating the
cubic stretching functional introduces `D^2S`, a Hessian--Laplacian commutator, and moving-frame
rotation terms at the same ultraviolet scaling as dissipation. These terms require their own
proof and regression before promotion. The goal is a scale-uniform absorption estimate; without
it there is still no global exit/re-entry control.

Navier--Stokes global regularity and finite-time blowup remain unsolved. These are exact local
trajectory and statewise no-go theorems, not a continuation theorem or a Clay solution.

### Integrated endpoint replay

The theorem-and-documentation input checkpoint was
`232900663c0cf4acfd9b46ea24c8ea5a9f594e8c`. Collection found exactly 484 tests in 58 modules.
The complete sorted manifest ran with one pinned-venv pytest process per module and eight
concurrent workers. Every process exited zero, giving

```text
483 passed, 1 expected skip.
```

The single skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not counted as
a new execution of the 15-minute, 13-GiB size-ten certificate. The longest modules reported

```text
arbitrary-six theorem:                  20 passed in 498.50s
SS/OS+off-plane-spare seven theorem:     7 passed in 524.51s
disjoint-matching seven theorem:          2 passed in 677.58s
```

The two new theorem modules passed `8 passed` in the final hostile review, and the wider adjacent
gate passed `14 passed`. Repository Ruff was clean, strict mypy reported no issues in 77 Python
files, diff checks were clean, and the README structural audit returned no findings. The seven-,
eight-, nine-, and ten-representative native verifiers all rebuilt under strict C++20/OpenMP flags
including `-Wshadow -Werror`.

This endpoint verifies the exact local trajectory crossings, degree-eight second-jet certificate,
scalar cancellation classification, both endpoint derivative signs, and the PDE-admissible Gram
obstruction together with the prior repository. It does not certify the numerical later
recrossing, rerun the opt-in exhaustive size-ten census, supply a global orthogonal-residual
estimate, or solve the Clay problem.

## 2026-08-25 — Moving normal-residual signs and quotient Lie flags

This working record continues the moving-gradient checkpoint documented later in this file. It is
kept at the preceding verified replay boundary rather than rewriting older journal history.

### Starting question

Breakthrough 19 left one sharply defined possibility. The full gradient energy was not coercive,
but its unobserved component

```text
h_perp=P_(span{Y,Z})^perp grad_E^T log(S/D)
```

might still have a favorable complete evolution after the Euler Hessian, Laplacian cross term,
stretching commutator, scalar normalization, moving frame, and translation connection were all
combined. The next attempt therefore asked two independent questions:

1. Does the fully differentiated `||h_perp||_E^2` have a universal pointwise sign?
2. Can exactness of `h=dH` expose new directions beyond `span{Y,Z}` without carrying the
   symmetric Hessian as an unknown scalar jet?

The first answer is no. The second answer is yes statewise, but not yet along one target
trajectory.

### Coordinate-free moving normal derivative

On a constant-rank stratum, let

```text
L(a,b)=aY+bZ,       G=L*L,
alpha=G^(-1)L*h,    P_W=LG^(-1)L*,
w=h_perp=(I-P_W)h.
```

Direct differentiation gives

```text
G_V=(nabla_VL)*L+L*(nabla_VL),

alpha_V
 =G^(-1){(nabla_VL)*h+L*nabla_Vh-G_V alpha},

nabla_Vw
 =nabla_Vh-(nabla_VL)alpha-L alpha_V.
```

Only the final pairing kills the coefficient derivative:

```text
(1/2)V||w||_E^2
 =(w,nabla_Vh-(nabla_VL)alpha)_E.                         (1)
```

In coordinate-free notation, with `P=P_W`, `Q=I-P`, `z=Ph`, and second fundamental form
`II_Vz=Q(nabla_VP)z`, the same identity is

```text
nabla_V^perp w=Qnabla_Vh-II_Vz,

(1/2)V||w||_E^2=(w,nabla_Vh)-(w,II_Vz).                  (2)
```

Gram whitening and parallel transport can remove internal skew rotation of a chosen frame, but
they do not change `P`, `nabla P`, or `II`. A scalar block energy

```text
E_gamma=(1/2)||w||^2+(gamma/2)||z||^2
```

cancels frame curvature only at `gamma=1`, which is the already obstructed full-gradient energy.
Its frozen-projector Laplacian cross term cancels only at `gamma=-1`, when the form is indefinite.
This rules out the natural whitening and positive scalar block-weight shortcuts, not every
operator-valued or history-dependent energy.

### The first conjecture failed honestly

For the palinstrophy-time velocity

```text
V_tau=yY+3Z/2,
```

linearity of (1) gives an exact affine rate at a fixed shape:

```text
R_v(y)=(1/2)d_tau||w||_E^2=A_vy+B_v.                     (3)
```

The two Breakthrough-19 Fourier witnesses both had negative rates throughout `y>-3`. A
deterministic scout then checked 377 admissible rank-three four-representative states and found
zero positive threshold rates. That was enough to treat universal decay as a candidate theorem,
but not enough to state it.

The broadened connected five- and six-representative search checked another 346 states and found
two positive threshold rates. Four nearby exact square-norm variants of the strongest candidate
were all positive. The conjecture was therefore stopped rather than promoted.

### Exact same-ray sign change

The negative certificate reuses the adverse four-representative shape `v_-` and gives

```text
det Gram(Y,Z)=3285/38,
||w||_E^2=742698/1387,

R_(v_-)(0)
 =-2579207330830482/913790275<0.                          (4)
```

The positive field has six positive representatives:

```text
(1,0,0) -> (0,3-3i,-1-3i),
(0,1,0) -> (-2-i,0,-2+i),
(1,1,0) -> (1+2i,-1-2i,-1),
(0,0,1) -> (-3+3i,0,0),
(1,2,0) -> (12-12i,-6+6i,6-4i),
(0,2,1) -> (10+5i,-2-i,4+2i),
```

with Hermitian conjugates. Its unnormalized invariants and normalized projection data are

```text
||w_+||_E^2=5776=76^2,       S(w_+)=312,       D(w_+)=28300,

S(v_+)=39/54872,       D(v_+)=7075/1444,

det Gram(Y,Z)=9012794877717/33837602500,

||h_perp||_E^2
 =13148209178917139618624639/349434746891794985850.
```

The affine coefficients satisfy

```text
B_(v_+)=R_(v_+)(0)
 =6591303944635969996254677302189477895271698775413
  /8949912919165809278273789368396291417500
 >0,

A_(v_+)
 =1164634440681032185579449902130802247511761281
  /4743770098497778769403068569821355875
 >0,

R_(v_+)(-3)
 =-94493386887605186481826048209221022928111
  /1604789836680259867002651850169677500
 <0.
```

Therefore the unique rational root lies in `(-3,0)`. The explicit physical value

```text
y=-29999/10000
```

lies below the root and gives a negative rate, while `y=0` gives the positive rate. Both are
positive-amplitude smooth initial data on the same shape ray because

```text
c=nuD(y+3)/(3S)>0.
```

The `tau` clock has positive physical-time orientation. Local smoothness and constant frame rank
therefore turn each strict initial rate into a short one-sided interval of the same direction.
There is no uniform interval, repeated-crossing theorem, or macroscopic persistence statement.

### A hostile support audit caught a real defect

The first executable certificate reconstructed `h` and the scalar rate on `K union (K+K)` and
called this the complete derivative domain. That was false. Since `Y,Z` themselves reach `2K`,
the Hessian action in `nabla_Vh` reaches

```text
K union supp(V) union (K+supp(V)) subset 3K.              (5)
```

Independent reconstruction found the exact omission:

```text
adverse:
41 positive generated representatives,
164 real Hessian directions,
80 signed nonzero derivative modes=32 old+48 restored;

positive:
80 positive generated representatives,
320 real Hessian directions,
156 signed nonzero derivative modes=56 old+100 restored.
```

Every restored mode pairs exactly to zero with `h_perp`, which is supported in the earlier dual
domain. This explains why all scalar rates were right while the completeness claim was wrong.
The repair reconstructs the full derivative fields, differentiates `G` and `alpha`, and proves
fieldwise equality between direct projector differentiation and (1). The hostile rereview returned
clean.

### Exactness exposes the first hidden direction

Let

```text
B=dH(Y),       C=dH(Z).
```

Because `dH` is exact and the Hessian is symmetric,

```text
Y(C)-Z(B)=dH([Y,Z]).                                     (6)
```

This cancellation recurses:

```text
b_[X,U]=X(b_U)-U(b_X),       b_X=dH(X).                   (7)
```

For a finite Lie frame with column map `L`, Gram matrix `G=L*L`, and observation vector
`b_i=dH(F_i)`, the exact projection is

```text
P_Fh=LG^dagger b,
||P_Fh||_E^2=b^TG^dagger b.                              (8)
```

For the actual endpoint fields, put

```text
p=N-Sv,       ell=Lambda v-Dv,
Y=p/(2S),     Z=p/S-ell/D.
```

After sphere, translation, and endpoint-plane projection, the first bracket satisfies

```text
Q_v[Y,Z]
 =[1/(2SD)]Q_v{DN_v[Lambda v]-Lambda N(v)}.               (9)
```

Thus the first new direction is exactly the normal Euler--Laplacian commutator.

### Amplitude polarization realizes both directions locally

At one normalized shape choose two physical amplitudes with `y_1!=y_2>-3`. For any
amplitude-independent shape scalar `f`, the two actual local solutions give

```text
f_tau^(i)=y_iY(f)+(3/2)Z(f).
```

Solving gives

```text
Y(f)=[f_tau^(1)-f_tau^(2)]/(y_1-y_2),

Z(f)=(2/3)[y_1f_tau^(2)-y_2f_tau^(1)]/(y_1-y_2).          (10)
```

For `y=0,1`, equations (6) and (10) yield

```text
dH([Y,Z])
 =C_tau^(1)-C_tau^(0)-(2/3)B_tau^(0).                    (11)
```

This uses genuine local solutions, but they are different solutions with different kinetic
energies. A recursive neighborhood-restart oracle can recover higher bracket observations
statewise. Two original time series cannot, and no present estimate transfers the auxiliary
derivatives back to one target trajectory.

### Exact quotient Lie flags

Recursive nested dual arithmetic constructs the Hall words

```text
W=[Y,Z],
U=[Y,W],       V=[Z,W],
A=[Y,U],       F=[Z,U]=[Y,V],       C_3=[Z,V].
```

The equality defining `F` is checked fieldwise from Jacobi. Every convolution-generated mode is
retained. The signed support counts through bracket depth three reach 136 on the adverse field and
142 on the comparator.

The first flag draft computed only ambient tangent ranks while the proof discussed the translation
quotient. Hostile review stopped promotion. The repair constructs

```text
(T_j(v))_hat(k)=i k_j v_hat(k),

R_v=P_v-T_v(T_v^*T_v)^(-1)T_v^*,

Q_v=R_v-P_(span{R_vY,R_vZ}),
```

and horizontally projects every Hall word before any Gram, rank, pairing, or residual claim. The
translation Gram determinants are

```text
det Gamma_-=23/648>0,
det Gamma_+=387/31250>0.
```

The exact quotient ranks at maximum bracket depths zero through three are

```text
adverse:     2,3,5,7,
comparator:  2,3,5,8.
```

The first bracket has nonzero pairing with the original quotient residual at both states. The
quotient residuals remain positive through depth three; at the endpoint they are

```text
adverse:
1692078098939498388009/6336758608753133545>0,

comparator:
113372716564268942864464400584482706268594417501861856
/17419689364767728778743405613630644519864546507513
>0.
```

Critical integer dilation conjugates the translation projector and transports every Lie word by
the same enstrophy isometry. All ranks, Grams, observations, and residuals above persist at
arbitrarily high finite bandwidth.

### What is and is not proved

The promoted result has two theorem-level conclusions:

1. the complete moving normal-residual energy has both signs on one physical rank-three shape
   ray, so it is not a universal pointwise Lyapunov quantity;
2. the translation-quotient Lie flag exposes new normal directions exactly and grows through the
   tested depths, but remains incomplete on both witnesses through bracket depth three.

The first result eliminates the unweighted moving-normal monotonicity route. The second opens a
different statewise observability route. It does not provide a cutoff-uniform flag rank, a lower
frame bound, tame control of higher bracket observations, an infinite-dimensional limit, or a way
to control one target solution from its amplitude ensemble.

The theorem commits and frozen hashes are

```text
60a701c  first-bracket theorem,
636017c  moving normal sign obstruction,
4acf35e  exact tangent flags through depth three,
4d4ea18  complete 3K derivative repair,
a591cd5  translation-quotient flag repair,

31083ed9a5492a255059f2a0fc0734b48964ba36a67b2da4ad1d941c0b6996b4  moving proof,
c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a  moving test,
74a94934b8723330b0916b36602b9c014cd1da5d12dcf3533dbdeb6d173f8be5  Lie proof,
78fc19ac56338c30d0303af35caf3029271abd55e865693050c321314d5666f8  Lie test.
```

The focused final gates were `18 passed` for the moving packet and its adjacent identities, and
`8 passed` for the exact quotient Lie module. Ruff, formatting, strict mypy, and diff checks were
clean. A repository-wide replay and final seal are still required after documentation.

This does not solve the Navier--Stokes regularity problem. No result here controls every smooth
three-dimensional trajectory for arbitrary time.

## 2026-08-25 — Moving-gradient law and exact absorption failure

### Why this attempt was different

The preceding endpoint ruled out scalar closure but left a full-vector possibility: evolve

```text
h=grad_E^T H,       H=log(S/D),
```

and use viscosity to damp the component missed by `span{Y,Z}`. This attempt did not begin by
estimating the scalar endpoint system again. It differentiated the shape-space covector itself,
kept the sphere and translation connections explicit, and asked whether the resulting
Hessian--Laplacian defect could be absorbed by its own viscous quadratic form.

The answer is now exact. The evolution identity is correct, but the naive raw-gradient
absorption step is false on an explicit smooth rank-three Fourier field.

### Exact gradient and commutator geometry

Let `s=grad_E S` and let `H_S=Ds` denote the enstrophy-Riesz Hessian when it exists. The tangent
gradients on `(v,v)_E=1` are

```text
h=s/S-2Lambda v/D-v,
q=2Lambda v/D-2v,
g=4h+q.
```

For a tangent direction `xi`, direct differentiation gives

```text
nabla_xi h
 =P_v{H_S[xi]/S-DS[xi]s/S^2
       -2Lambda xi/D+2DD[xi]Lambda v/D^2-xi}.
```

The cubic Hessian--Laplacian commutator is safest in weak form:

```text
(xi,K_S)_E
 =D^2S(v)[xi,Lambda v]-DS(v)[Lambda xi].
```

For a strong smooth representative, `K_S=H_S[Lambda v]-Lambda s`. Put

```text
ell=Lambda v-Dv,
kappa=3/(2D),
C_H=nabla_ell h-P_vLambda h.
```

Then the exact palinstrophy-time law is

```text
nabla_tau h+kappa P_vLambda h
 =(y+3)nabla_Yh-kappa C_H,
```

and

```text
C_H
 =P_v{K_S/S
      +[D/S-DS[Lambda v]/S^2]s
      +[2+4rho/D^2]Lambda v},

rho=||Lambda v||_E^2-D^2.
```

Every displayed term was reconstructed in the exact algebraic regression. Integer dilation
gives

```text
h(U_n v)=U_nh(v),
K_S(U_n v)=n^2U_nK_S(v),
C_H(U_n v)=n^2U_nC_H(v).
```

Thus diffusion and the complete defect have the same ultraviolet weight.

### Exact moving-frame and quotient energies

On a constant-rank stratum of `W=span{Y,Z}`, let `h_W` be the orthogonal projection and
`h_perp=h-h_W`. Differentiation of the projector gives

```text
(1/2)d||h_perp||_E^2/ds
 =(h_perp,nabla_s h)_E
  -(h_perp,(nabla_sL)alpha)_E.
```

The last term is frame rotation. In `tau` time, the complete law is

```text
(1/2)d||h_perp||_E^2/dtau
 =-[3/(2D)]||Lambda^(1/2)h_perp||_E^2
   -[3/(2D)](h_perp,Lambda h_W)_E
   +{y/2+3DS[Lambda v]/(2DS)}||h_perp||_E^2
   +((y+3)/(2S))(h_perp,J_v)_E
   -(3/(2DS))(h_perp,K_S)_E
   -(h_perp,(nabla_tauL)alpha)_E.
```

The translation quotient adds

```text
R_v(nabla_(V_s)Pi_v)Pi_vF_i.
```

Both the translation-orbit rank and the projected endpoint-frame rank must be constant. A
statewise Moore--Penrose inverse does not justify differentiating across a rank change.

### Failed countermodel and exact repair

The first algebraic `S^3` family held the state and first endpoint-frame jet fixed while varying
`D^2S`, but it accidentally had `h_perp=0`. It proved non-observability of the full vector
`nabla_tau h`, not the claimed orthogonal-energy derivative. Hostile review stopped promotion.

The repair fixes a nonzero rational `R` and varies rational `M` in

```text
N_(R,M)(x)
 =(x_0^2+x_0x_1-(3/2)x_0x_2+R x_0x_3+M x_2x_3,
   2x_0^2,0,0).
```

At `v=e_0`, the value and first derivative of `N`, both endpoint directions, their first moving
derivatives, `B,C`, and `H_tau` are independent of `M`, while

```text
h_perp=R e_3,
K_S=(21/2,-24,6,R-M),

(1/2)d||h_perp||^2/dtau
 =R(9R/4+3M/2).
```

The first varying jet is `D^2S`; global `N` and higher jets also vary and are not claimed fixed.
This is an exact algebraic first-jet no-go, not a Navier--Stokes counterexample.

The reviewed commit and hashes are

```text
2b1e024  commit
f5043d1285d24d99915a539ee2f441e94d51054ace5b8f1a084363ddb4fabc52  proof
5bb2bc08fddb58c1125bee49eb23d86808d72f3d999510f84d17b980ff34bdf0  test
```

### Exact PDE absorption obstruction

The decisive search evaluated the complete `C_H`, not `K_S` alone. The adverse Hermitian field
has positive representatives

```text
(1,0,0) -> (0,-1+i,-1+3i),
(0,1,0) -> (-1-3i,0,3+i),
(1,1,0) -> (0,0,-1-i),
(0,0,1) -> (-3+3i,3+3i,0),
```

with conjugates at negative modes. It has Fourier rank three and

```text
||w||_E^2=144,       S(w)=8,       D(w)=152,
||Lambda w||_E^2=168,       DS(w)[Lambda w]=32.
```

For `v=w/12`, the complete `K union (K+K)` domain has 17 positive representatives and 68 real
transverse directions. Exact triad closure proves every weak action outside that domain is zero.
The signed supports of `(s,K_S,h,C_H)` have sizes `(24,8,26,26)`. Fraction contraction gives

```text
||Lambda h||_2^2=34489603/6498,
(h,C_H)_E=-4041913613/617310,

(h,C_H)_E/||Lambda h||_2^2
 =-4041913613/3276512285<-1,

||Lambda h||_2^2+(h,C_H)_E
 =-42522296/34295<0.
```

Hence the complete raw-gradient viscous pair reverses sign. A second smooth four-representative
rank-three field gives the exact opposite ratio

```text
3140697811/12878393121>0.
```

The pairing is sign-indefinite. Integer dilation preserves the ratio and scales the adverse gap
by `n^2`, while `||h||_E^2` stays fixed. Therefore no finite lower-order term can repair a
universal relative estimate with coefficient `theta<=1`.

The adverse datum itself has

```text
det Gram(Y,Z)=3285/38,
||P_(span{Y,Z})^perp h||_E^2=742698/1387.
```

At the production threshold, however,

```text
Hess H[Y,h]=-701937066006/171475,
-(3/(2D)){||Lambda h||_2^2+(h,C_H)_E}
 =1148101992/651605>0,

(h,nabla_tau h)_E
 =-40004672252382/3258025<0.
```

Direct differentiation along `3Z/2` reproduces the total. The Euler Hessian dominates the
reversed viscous pair at this state. This prevents a stronger but false claim that the complete
gradient energy grows.

The reviewed commits and final frozen hashes are

```text
d5a5e75  principal-plus-defect obstruction
af58c7c  threshold cancellation and statewise W split
fac1d7e4695523d931a46be7404f8736c67d3409507816bf8f4d24cc2f519ec8  proof
9336265c46ae4c888c6f4260a5d021cef6510acf6bde61f3acb1ba4b3b149264  test
```

Independent reconstruction reproduced both fields, all 68 weak equations, every support count
and rational contraction, direct and expanded `C_H`, the complete threshold derivative, and
`n=3` dilation. The focused packet passed seven tests; the adjacent dynamics gate passed 32.
Ruff and strict mypy were clean.

### Revised exact frontier

Raw full-gradient absorption is now ruled out. The surviving route is a coupled theorem for the
moving `W`-orthogonal component, not an estimate of `C_H` in isolation. It must exploit the
complete cancellation pattern among Euler curvature, `Lambda h_W`, scalar normalization,
`K_S`, frame rotation, and the translation connection. A statewise nonzero `h_perp` and an
instantaneous adverse raw viscous pair do not provide that spacetime estimate.

No result in this packet controls every smooth trajectory for arbitrary time. Navier--Stokes
global regularity and finite-time blowup remain unsolved; this is an exact route-elimination and
geometric-evolution advance, not a continuation theorem or a Clay solution.

### Integrated endpoint replay

The theorem-and-documentation input checkpoint was

```text
0931556fcb7f80121b502357691fa388c15f4385.
```

Collection found exactly 498 tests across all 60 `tests/test_*.py` modules. The sorted manifest
ran one pinned-venv pytest process per module with twelve concurrent workers:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 12 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate is

```text
497 passed, 1 expected skip.
```

The skip remains the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a replay of that
15-minute, 13-GiB opt-in certificate. The longest modules were

```text
arbitrary-six theorem:                  20 passed in 511.85s
SS/OS+off-plane-spare seven theorem:     7 passed in 539.24s
disjoint-matching seven theorem:          2 passed in 721.72s
```

The new moving-gradient and Fourier modules passed `14 passed`; a wider theorem/documentation
gate passed `71 passed`. Repository-wide Ruff was clean, and strict mypy reported no issues in 79
Python files. The README structural audit initially parsed coefficient notation of the form
`[coefficient](pairing)` as two local Markdown links. Replacing that typography by ordinary
parenthesized multiplication left the identities unchanged, after which the audit passed with no
structural or local-target findings. `git diff --check` was clean.

The bandwidth-two seven-, eight-, nine-, and ten-representative verifier sources all rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This endpoint replay verifies the exact moving-gradient and
quotient geometry, repaired algebraic no-go, two PDE commutator witnesses, support completeness,
threshold cancellation, and dilation obstruction together with the entire prior repository. It
does not execute the exhaustive size-ten census again, prove the remaining coupled modulation
estimate, control every smooth trajectory, or solve the Clay problem.

## 2026-08-25 — Breakthrough 20 integrated seal

The final repository-wide replay began from the theorem-and-documentation input checkpoint

```text
d0346817ad8334b499ca23c09f8a1124137ba8d0.
```

Collection found 510 tests in 62 sorted `tests/test_*.py` modules. I used the available machine
without coupling module state by launching one pinned-venv pytest process per module and allowing
sixteen processes at once:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every process exited zero. The exact aggregate was

```text
509 passed, 1 expected skip.
```

The one skip is still the explicit `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census. I did not silently
count the prior 15-minute, 13-GiB exhaustive certificate as a fresh execution. The longest
modules under concurrent load were the disjoint-matching seven theorem (`2 passed in 708.55s`),
the SS/OS seven theorem (`7 passed in 565.67s`), arbitrary six (`20 passed in 527.88s`), the new
translation-quotient Lie theorem (`8 passed in 493.78s`), and the moving normal-residual theorem
(`4 passed in 328.59s`).

Ruff passed repository-wide. Strict mypy passed all 81 Python files. `git diff --check` passed.
The strict README audit returned an empty finding list. All four C++ finite-support verifiers
rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the repaired full-`3K` moving projector calculation,
the physical same-ray sign change, the exact translation quotient, amplitude polarization, and
the depth-three Hall flags together with the prior repository.

The scientific boundary is unchanged by the clean replay. Breakthrough 20 eliminates universal
unweighted pointwise moving-normal monotonicity and proves that low-depth quotient brackets expose
but do not exhaust the missing gradient. It does not give uniform flag completeness, a uniform
frame lower bound, one-trajectory observability, an integrated residual estimate, continuation,
blowup, or a solution of the Millennium problem. The annotated Breakthrough-20 tag is the
reproducible seal for this boundary.

## 2026-08-25 — Breakthrough 21: every monomial moving-normal weight fails

### Why this was the next honest attempt

Breakthrough 20 killed a universal sign for the unweighted residual
`||h_perp||_E^2`, but it did not kill the most obvious repair: multiply by scale-free powers of
the two endpoint invariants. I therefore tested the full real two-parameter family at once rather
than guessing a preferred exponent and searching for a favorable run.

For

```text
e=||h_perp||_E^2,
J_(p,q)=S^p D^q e,
```

the complete moving-projector identity gives

```text
C_0=2(h_perp,h_tau-L_tau alpha)_E,
C_p=e S_tau/S,
C_q=e D_tau/D,

(J_(p,q))_tau=S^pD^q(C_0+pC_p+qC_q).                  (B21.1)
```

Because `S,D>0`, every exact state contributes one affine half-plane condition in the real
`(p,q)` plane. This converts the universal functional search into a finite exact infeasibility
certificate if enough states can be found.

### Full-support reconstruction

The regression does not differentiate only on `K union (K+K)`. For every literal rational field
`w`, it forms the radical-free scaled fields

```text
h_bar=sqrt(Q_w)h,
Y_bar=sqrt(Q_w)Y,
Z_bar=sqrt(Q_w)Z,
```

and reconstructs the complete directional domain

```text
K union supp(V) union (K+supp(V)) subset 3K.           (B21.2)
```

It retains every restored derivative mode, verifies that no direct derivative mode lies outside
this domain, proves the restored modes pair exactly to zero with `h_perp`, and compares the full
direct `alpha_tau`/projector derivative with the shortened scalar formula. All arithmetic is
rational; no floating square root enters any asserted sign or inequality.

### The natural desingularization is sign-indefinite

The candidate

```text
F=(1/2)S^2e
```

has the exact positive derivative

```text
F_tau=124021795513/87723866400
```

at the existing four-representative witness. The new five-representative witness

```text
(1,0,0) -> (0,2-2i,-1-3i),
(0,1,0) -> (2+4i,0,4+2i),
(1,1,0) -> (-5-2i,5+2i,3-2i),
(0,0,1) -> (4+3i,1+i,0),
(0,2,1) -> (10,-4-3i,8+6i)
```

has `Q_w=2704`, `S(w)=4`, `D(w)=11988`, and

```text
F_tau
 =-800498865674245757518778733880153631
   /21333078106102388793317265340453800.
```

Its base/directional domains contain `25/66` positive representatives and `100/264` real
directions. The direct derivative has 128 signed modes, split `46+82`; the 82 restored modes have
zero residual pairing but are retained in the field identity.

### Five-state real half-plane contradiction

Five independent positive-production rank-three witnesses have the following raw and support
ledger:

```text
       Q_w    S(w)   D(w)   base  directional  derivative  restored
A      1250    396    4694    22       56          110         68
B      4740    190   22540    33       93          182        120
C       304     48     476    22       54          108         64
D     11726    180   57066    33       96          188        126
E       526    310     922    22       54          108         64
```

For all derivatives to be nonnegative, A and B force the exact upper bound

```text
q<=3.41584...,
```

while C and B force the exact lower bound `q>=38.1473...`. For all derivatives to be
nonpositive, reversing the inequalities from D and A forces `q>=5.32840...`, while reversing D
and E forces `q<=-50.1733...`. The proof records the four full rational thresholds, and the test
asserts them before exact cross multiplication. The decimal forms are never used as evidence.

It follows that every real `(p,q)` has a positive derivative on at least one certified state and
a negative derivative on at least one. This excludes the whole fixed monomial family, not merely
integer or rational exponents.

### Dilation and verification

Integer critical dilation leaves `C_0,C_p,C_q` invariant and gives

```text
J_(p,q)(U_n v)=n^(2q)J_(p,q)(v),
(J_(p,q))_tau(U_n v)=n^(2q)(J_(p,q))_tau(v).            (B21.3)
```

Thus the sign obstruction persists at arbitrary finite bandwidth. Only `q=0` is critical in
magnitude.

The promoted theorem commit is `00bcf74`. Frozen hashes are

```text
6a43dbf559d3352817f647ae2608bdd36e118f6117b6790f4e73e5338b14c86d  proof
139018f3b5124cdfbfc33e109fc66c5e89d79576a7460cce33e5ebba81958d8d  test
```

The focused exact module passed twice independently (`5 passed in 48.49s` and `5 passed in
48.07s`). Ruff and formatting were clean. Strict mypy passed 82 source files. Independent hostile
review re-derived the normalized scaling, both inequality systems and reversals, the full `3K`
support, moving frame, rank/positivity, and dilation without a blocker. Integrated replay and the
annotated seal remain to be run after this documentation checkpoint.

### Truth boundary and next experiment

This is an instantaneous statewise family obstruction. It does not couple different states along
one solution. For a general positive local weight `Phi(S,D)`, (B21.1) instead uses the variable
logarithmic slopes

```text
a=partial_(log S) log Phi,
b=partial_(log D) log Phi.
```

At distinct invariant points, arbitrary `C^1` interpolation can prescribe finitely many such
jets independently. The five monomial witnesses therefore do not by themselves obstruct every
nonlinear `Phi`. An independent search is testing exact collision fibers with identical `(S,D)`
and integrability cycles before any broader claim is made.

Nothing in Breakthrough 21 proves residual persistence, a spacetime estimate, continuation,
finite-time blowup, global regularity, or a solution of the Clay problem.

## 2026-08-25 — Breakthrough 21 integrated seal

The final repository-wide replay began from the theorem-and-documentation checkpoint

```text
ef4459202d9b4dc1501071439026b2d4dd63468d.
```

Collection found exactly 515 tests in 63 sorted `tests/test_*.py` modules. Sixteen independent
pinned-venv pytest processes ran the manifest:

```text
rg --files tests -g 'test_*.py' | sort | xargs -P 16 -n 1 .venv/bin/pytest -q
```

Every module process exited zero, giving

```text
514 passed, 1 expected skip.
```

The skip is still the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census, not a fresh execution of its
prior 15-minute, 13-GiB run. The new weighted normal-residual theorem passed `5 passed in 48.43s`
under contention. The longest historical modules were the disjoint-matching seven theorem
(`2 passed in 712.95s`), SS/OS seven (`7 passed in 578.88s`), arbitrary six (`20 passed in
516.89s`), and the translation-quotient Lie theorem (`8 passed in 507.31s`).

Repository-wide Ruff passed. Strict mypy passed 82 Python files. `git diff --check` passed, and the
strict README audit returned an empty finding list. The bandwidth-two seven-, eight-, nine-, and
ten-representative verifier sources all rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the exact two-sign `F_tau` certificate, all-real
monomial half-plane obstruction, full moving-projector reconstruction through the directional
`3K` domain, and dilation law together with the prior repository.

The theorem boundary remains statewise. The clean replay does not couple distinct invariant
points, constrain an arbitrary variable logarithmic gradient, prove macroscopic persistence,
produce a continuation theorem, construct blowup, prove global regularity, or solve the Clay
problem. The annotated Breakthrough-21 tag is the reproducible seal for that exact boundary.

## 2026-08-25 — Breakthrough 22: nonlinear log-gradient robustness

### General local-weight law

Breakthrough 21 used a constant logarithmic gradient `(p,q)`. To see exactly how much of that
argument survives for nonlinear weights, let `Phi:(0,infinity)^2->(0,infinity)` be `C^1` and set

```text
e=||h_perp||_E^2,
a=partial_(log S) log Phi,
b=partial_(log D) log Phi.
```

On a local constant-rank stratum of `span{Y,Z}`, the full moving-projector identity gives

```text
(d_tau(Phi e))/Phi=C_0+aC_p+bC_q,                      (B22.1)

C_0=2(h_perp,nabla_V h-(nabla_V L)alpha)_E,
C_p=e DS[V]/S,
C_q=e DD[V]/D.
```

The positive value of `Phi` does not affect the sign. The difference from a monomial is that
`(a,b)` can vary between invariant points.

### Positive Farkas margins

The exact B21 triples admit two strictly positive rational Farkas combinations. For witnesses
`A,B,C`, multipliers `lambda_A,lambda_B,lambda_C>0` satisfy

```text
sum lambda_i(C_(p,i),C_(q,i))=0,
kappa_ABC=sum lambda_i C_(0,i)<0.
```

For `D,A,E`, multipliers `mu_D,mu_A,mu_E>0` satisfy the same vector cancellation with

```text
kappa_DAE=sum mu_i C_(0,i)>0.
```

Let `M` be the corresponding positive weighted sum of `|C_p|+|C_q|`. Exact division gives
positive robustness radii with `delta_ABC<delta_DAE`. The smaller radius is

```text
delta_ABC
=180002803560193358467575701975823873475706323502252241375541089418162957896477464683265225452565821
 /15593074240384441530413751990051088436511323631555978324755908516577127824934971952837036074832885600
=0.01154376621218... .                                  (B22.2)
```

For the five logarithmic-gradient jets `g_i=(a_i,b_i)`, define their pairwise `l-infinity`
oscillation `omega`. Choose any jet as a common reference. Exact cancellation of the common part
and the dual `l1/l-infinity` estimate give

```text
sum_(A,B,C) lambda_i ell_i(g_i)
 <=kappa_ABC+omega M_ABC<0,

sum_(D,A,E) mu_i ell_i(g_i)
 >=kappa_DAE-omega M_DAE>0                              (B22.3)
```

whenever `omega<delta_ABC`. Hence one of `A,B,C` has negative derivative and one of `D,A,E`
has positive derivative. The common gradient can be arbitrarily large; only its variation across
the five points is controlled. Nonconstant nonlinear weights are included.

### Why the theorem stops short of arbitrary `C^1`

The exact normalized invariant ledger `(S_i^2,D_i)` is

```text
A: (19602/244140625, 2347/625),
B: (361/1064964240, 1127/237),
C: (9/109744, 119/76),
D: (4050/201539270647, 28533/5863),
E: (24025/36382894, 461/263).
```

These five points are distinct. In logarithmic coordinates, disjoint smooth cutoffs can assign an
arbitrary first jet at each point and `Phi=exp(f)` stays positive. Curl-freeness of a gradient
therefore imposes no constraint on finitely many separated jets. This is a proof of the argument's
logical boundary, not a construction of a universal one-sided weight.

### First exact same-invariant collision

To make the local weight use one common jet, I then tested four phase twists of the same
six-representative raw field. Only the final coefficient changes:

```text
(0,2,1) -> zeta(10+5i,-2-i,4+2i),
zeta in {1,-1,i,-i}.
```

All four fields have

```text
Q=5776,
S(w)=312,
D(w)=28300,
(S,D)=(39/54872,7075/1444).                            (B22.4)
```

Their exact nonlinear triples and normalized Gram determinants are pairwise distinct, so this is
not one state repeated by translation. Full threshold reconstruction nevertheless gives
`C_0>0,C_p<0,C_q<0` at every state. Consequently the common jet `(0,0)` makes all four brackets
positive, while the common jet `(3,0)` makes all four strictly negative. The four exact values of
`C_0+3C_p` are recorded and asserted in the proof packet. This collision has nonempty half-plane
intersections in both orientations and is not an arbitrary-weight obstruction.

### Dilation correction and verification

The coefficient triples are invariant under critical integer dilation, but a nonlinear weight's
jet is evaluated at `(S,n^2D)`. The first draft said covariance was required for sign preservation.
Hostile review correctly rejected necessity: covariance is sufficient, while other shifted jets
can preserve the bracket accidentally. The final statement is only that dilation does not preserve
the bracket in general and condition (B22.3) must be checked again at shifted points.

The promoted theorem commit is `c37ca86`. Frozen hashes are

```text
b1a61203f8595915a4e3aed88445615c76e2924d442cdb0b62a2f6bcc0b51dd7  proof
3c046761e54951e70b502491542acd2eca15e6e084ee21080d7c50db166b8084  test
```

The focused module passed independently as `5 passed in 91.86s`; the author run was `5 passed in
88.42s`, and the adjacent B21+B22 replay was `10 passed in 168.90s`. Ruff and formatting were
clean. Strict mypy passed 83 files. Hostile review independently checked the norm factors,
Farkas cancellations, exact radii, pairwise oscillation estimate, finite-jet interpolation,
phase collision, full `3K` support, and moving projector. After the dilation wording repair it
reported no remaining blocker.

Integrated replay and the annotated Breakthrough-22 seal remain pending after this documentation
checkpoint. No result here controls one trajectory for a positive time, excludes arbitrary
positive `C^1` weights, proves continuation, constructs blowup, proves global regularity, or
solves the Clay problem.

## 2026-08-25 — Breakthrough 22 integrated seal

The final repository-wide replay began from

```text
4dd474a0b2d8606f993ac8f9d9f687ad5df88417.
```

Collection found 520 tests in 64 sorted `tests/test_*.py` modules. Sixteen independent pinned-
venv pytest processes ran the manifest. Every process exited zero, giving

```text
519 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh run of its
prior 15-minute, 13-GiB certificate. The nonlinear-weight robustness module returned `5 passed in
88.20s` under contention. The longest historical modules were disjoint-matching seven (`2 passed
in 788.26s`), SS/OS seven (`7 passed in 615.98s`), arbitrary six (`20 passed in 569.53s`), and
the translation-quotient Lie theorem (`8 passed in 523.78s`).

Repository Ruff passed. Strict mypy passed 83 Python files. `git diff --check` passed, and the
strict README audit returned no finding. All four native finite-support verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the general local-weight law, exact robustness radius,
finite-jet interpolation boundary, same-invariant collision and its feasible common jets, full
directional `3K` reconstruction, and corrected nonlinear dilation statement together with the
prior repository.

The exact boundary remains below arbitrary positive `C^1` weights and far below trajectory
control. Nothing in this seal proves a spacetime estimate, continuation, blowup, global
regularity, or a Clay solution. The annotated Breakthrough-22 tag is the reproducible seal for
this result.

## 2026-08-26 — Breakthrough 23: arbitrary local `(S,D)` weights fail

### The quantifier that changed the problem

The near-monomial theorem allowed the logarithmic-gradient jet of `Phi` to vary. Distinct
invariant points could not constrain those jets, so the correct target was not a larger list of
unrelated states. It was a fiber: several dynamically distinct fields at exactly one `(S,D)`,
where every fixed weight must use one common jet.

Let `U` be an open subset of `(0,infinity)^2` containing the two invariant points below, and let
`Phi:U->(0,infinity)` be `C^1`. Here local means that the scalar depends only on the current
invariants `(S,D)`; it does not mean that the domain may omit one certified point. Put

```text
e=||h_perp||_E^2,
J_Phi=Phi(S,D)e,

(J_Phi)_tau/J_Phi=r_0+a r_S+b r_D,                    (B23.1)
r_0=e_tau/e,
r_S=S_tau/S,
r_D=D_tau/D,
a=partial_(log S)log Phi,
b=partial_(log D)log Phi.
```

Dividing by the positive state-dependent `e` is essential. The common-fiber Farkas circuits
cancel the reduced rates `r_S,r_D`; they do not cancel the raw B21 coefficients `C_p,C_q`.

### Fiber excluding universal nonnegativity

Three literal six-representative rank-three fields have the common raw invariants

```text
Q=13600,
S(w)=6052,
D(w)=63200,
```

and therefore the common normalized point

```text
S=89/(4000 sqrt(34)),
D=79/17.                                               (B23.2)
```

Their reduced jet coefficients are

```text
r_S=(-2279482988814,
      29889693741678,
      60255400385520)/10648540903,

r_D=(-833988/2777245,
      3199197/555449,
      12049458/2777245).
```

The primitive positive integer circuit is

```text
lambda^-=(33538326186808901482,
          1265874795627238386,
          640829432921631107).                         (B23.3)
```

Exact arithmetic gives

```text
sum lambda^- r_S=0,
sum lambda^- r_D=0,
sum lambda^- r_0<0.                                   (B23.4)
```

The last quantity is the exact fraction

```text
-1636739643172098098259870371980281481997069239195114141333064092240324013904259216807187468134357778263870858187875826750017791581531275734162524523
/13442874577105901678699854608522501475344025788820019081425609279237661718236306821896745744508172481324576930328714748833549306.
```

For any common jet `(a,b)`, the positive weighted sum of the three expressions in (B23.1) equals
this negative number. All three derivatives cannot be nonnegative. At least one is strictly
negative for every admissible `Phi`.

### Fiber excluding universal nonpositivity

A second triple has

```text
Q=13600,
S(w)=7176,
D(w)=63200,
S=897/(34000 sqrt(34)),
D=79/17.                                               (B23.5)
```

Its reduced jet coefficients are

```text
r_S=(240186506822069/63627675111,
     -14134624831279/63627675111,
      398906407627778/190883025333),

r_D=(10642833/9330295,
     -133739/287086,
      12226247/1866059).
```

The primitive positive circuit

```text
lambda^+=(5940121349321696440,
          275454665038717247478,
          18551053361294880027)                        (B23.6)
```

satisfies

```text
sum lambda^+ r_S=0,
sum lambda^+ r_D=0,
sum lambda^+ r_0>0.                                   (B23.7)
```

The positive margin is exactly

```text
13015093628471101490764543668101768171377031420821698066896645094804225454194185786424249817598958837621019690100843595351485924322701723156
/2948221029726515726943966467124551141448415724663688443911812023506016612225169219074669270663970681513320284432009175.
```

All three derivatives in this fiber cannot be nonpositive, so one is strictly positive for every
admissible `Phi`. Combining (B23.4) and (B23.7) proves both signs for the entire positive `C^1`
local `(S,D)` weight class.

### Complete Fourier and projector certificate

All six fields are encoded literally in the proof and executable regression. Each is Hermitian,
transverse, mean-zero, has six positive occupied representatives, lattice rank three, positive
stretching, positive residual energy, and a positive `Gram(Y,Z)` determinant. Their fields and
threshold velocities are pairwise distinct.

For every state the base domain has 29 positive representatives and 116 real directions. The
direction-dependent domain has 77 representatives and 308 directions. The direct derivative has
154 signed modes, split into 58 base and 96 restored modes. No derivative mode lies outside the
proved domain, every restored-mode pairing with `h_perp` is zero, and direct moving-projector
differentiation agrees as a field and scalar.

### Deterministic search provenance

The support used shells `1,2,5,6`. Two shell-energy variations were chosen to annihilate both the
raw norm and palinstrophy shell weights, preserving `Q=13600` and `D=63200` exactly while changing
higher dynamics. The initial `169*500=84,500` deterministic states produced 40,532 positive-
production states, 15,414 exact raw-`S` fibers, and the negative circuit. The widened
`169*2000=338,000` states produced 162,292 positive-production states, 24,568 exact raw-`S`
fibers, and five coefficient-cone candidates. Exactification rejected floating conditioning as
evidence and proved all five candidate margins positive; the first supplied (B23.5)--(B23.7).

These counts describe the bounded search only. The theorem needs only the six displayed fields
and exact rational replay; it does not assume the search exhausts Fourier space.

### Review, hashes, and truth boundary

The theorem commit is `3034350`. After a first review, the theorem was repaired to quantify one
open domain `U` containing both invariant points. Independent hostile review then reconstructed
all six fields from their literal coefficients, verified both normalized fibers, reduced-rate
triples, primitive multiplier gcds, exact signed margins, full support, and projector identities.
It reported no remaining blocker.

Frozen hashes are

```text
6167b59a27aeffbd56dd6af9ce2020a49c3e6efd454241f575dc2cf38d3fd371  proof
b5f1b0e3d8498264e9348cecc9e201a4b7ca21591f60e1637678e79cc96e6973  test
```

The focused module passed independently as `4 passed in 53.78s` and `4 passed in 54.18s`; the
adjacent B20+B21+B23 gate returned `13 passed in 135.32s`. Ruff and formatting were clean, and
strict mypy passed 84 source files.

This is the strongest local-weight route elimination so far, but it remains instantaneous and
statewise. It says nothing about weights using additional state variables, a nonlocal/history-
dependent functional, a growing frame, or the evolution of one solution over a positive interval.
It proves no continuation theorem, finite-time blowup, global regularity, or Clay solution.

Integrated repository replay and the annotated Breakthrough-23 seal remain pending after this
documentation checkpoint.

## 2026-08-26 — Breakthrough 23 integrated seal

The final repository-wide replay began from

```text
d28465489445e53d509217fbdc0fb6b4835c8108.
```

Collection found 524 tests in 65 sorted `tests/test_*.py` modules. Sixteen independent pinned-
venv pytest processes ran the manifest. Every process exited zero, giving

```text
523 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh execution of
its prior 15-minute, 13-GiB certificate. The arbitrary local-weight theorem returned `4 passed in
28.14s` under contention. The longest historical modules were disjoint-matching seven (`2 passed
in 706.40s`), SS/OS seven (`7 passed in 552.29s`), arbitrary six (`20 passed in 523.18s`), and
the translation-quotient Lie theorem (`8 passed in 493.99s`).

Repository Ruff passed. Strict mypy passed 84 Python files. `git diff --check` passed, and the
strict README audit returned no finding. All four native finite-support verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the two exact common invariant fibers, reduced common-
jet law, primitive positive circuits and opposite margins, complete six-state projector
reconstruction, and repaired open-domain quantifier together with the prior repository.

The exact theorem remains statewise. It eliminates every positive `C^1` weight depending only on
the current pair `(S,D)`, not weights using additional state coordinates, memory, nonlocal data,
or a growing frame. It proves no persistence, continuation, blowup, global regularity, or Clay
solution. The annotated Breakthrough-23 tag is the reproducible seal for this boundary.

## 2026-08-26 — Breakthrough 24: one-target material history jets

The previous endpoint and Lie-flag certificates compared directions available at one state, or
used amplitude polarization to expose separately frozen directions. The next attempt asked a
different question: does the changing direction of one actual target solution generate new
observable geometry without introducing an artificial control? It does, but only in two finite
dimensions at the current witnesses.

For the exact normalized shape--amplitude equations

```text
v_tau=V(v,y)=yY+3Z/2,
y_tau=(y+3){y(1/2+B)+3C/2},
```

the production threshold `y=0` gives `V=3Z/2` and `y_tau=9C/2`. With `R_v` the
translation-horizontal representative projector on the unit-enstrophy sphere, define the raw
material jets followed by base-point horizontalization:

```text
V_1=R_vV,
V_2=R_v nabla_VV
   =R_v{(9/2)CY+(9/4)nabla_ZZ}.                         (B24.1)
```

The theorem packet verifies (B24.1) by direct differentiation, by the displayed connection
formula, and with a recursive joint dual number seeded by both `V` and `y_tau`. The complete
direction-dependent support is retained before sphere and translation projection.

### Moving-projector repair

Hostile review identified the main geometric trap. The raw `V` is not horizontal at either
witness, so the covariant derivative of the moving horizontal lift is not (B24.1). Exact
translation equivariance instead gives

```text
R_v nabla_tau(R_vV)=R_vDV[(R_vV,y_tau)],                (B24.2)
```

and this differs fieldwise from `V_2` at both states. The first test version constructed the
right-hand side of (B24.2) but did not directly differentiate the moving projector. The repair
adds an independent exact path: it differentiates `T_v`, `Gamma_v=T_v^*T_v`,
`a=Gamma_v^(-1)T_v^*V`, the coefficient action, the sphere projection, and the final `R_v`.
It verifies (B24.2) fieldwise and verifies the nonzero difference from `V_2`.

The independent reviewer then replayed the repaired test and confirmed that the two sides are
implemented independently rather than sharing the asserted formula. It reported no actionable
finding.

### Corrected one-target history identity

Sphere-parallel transport the raw physical velocity back to a base time and only then apply the
fixed base projector:

```text
r(s)=Pi^S_(tau_0<-tau_0+s)V(tau_0+s),
q(s)=R_0r(s).
```

Metric compatibility gives `q(0)=V_1` and `q'(0)=V_2`. The actual scalar observation must be
corrected by the transported gradient evolution:

```text
m_tilde(s)
 =H_tau(tau_0+s)
  -(integral_0^s Pi^S nabla_Vh dr,r(s))_E
 =(h(tau_0),q(s))_E.                                  (B24.3)
```

This explicitly records why repeated raw time derivatives of `H` do not recover material-vector
observations: Hessian and higher covector jets enter. With

```text
G_T=integral_0^T q(s) tensor q(s) ds,
X=span{V_1,V_2},
```

the two-by-two moment expansion gives

```text
det_XG_T=det Gram(V_1,V_2) T^4/12+O(T^5).              (B24.4)
```

The coefficient `1/12` was independently rederived from the exact moment matrix. Positivity is
qualitative for each witness at sufficiently small time; no common numerical horizon is claimed.

### Exact witnesses

For the adverse Breakthrough-20 field,

```text
B=68273/38,
C=1296936/361,
y_tau=5836212/361,
|supp V|/|supp nabla_VV|=26/76,
det Gram(V_1,V_2)=89842110124528155852/2997383,
||P_X^perp h||_E^2=11446083519540271/23479691726135,
[T^4]det_XG_T=7486842510377346321/2997383.
```

For the opposite field,

```text
B=28766/33,
C=1900295/1089,
y_tau=1900295/242,
|supp V|/|supp nabla_VV|=26/80,
det Gram(V_1,V_2)
 =27374362437934976160330625/78005373952,
||P_X^perp h||_E^2
 =4139474415342434244092311085/394190819106263656708761,
[T^4]det_XG_T=27374362437934976160330625/936064487424.
```

There is no nonzero acceleration leakage outside
`K union supp(V) union (K+supp(V))`. Translation Gram determinants remain `23/648` and
`387/31250`. Critical dilation transports both jets exactly, preserves the scalar data, and was
replayed at `n=3`.

The strictly positive residuals are as important as the positive Gram determinants. One target's
acceleration generates a new quotient direction, but the first two material jets do not recover
the gradient. A single-vector history Gramian is trace class, so it cannot lower-bound the
identity on an infinite-dimensional tangent space. Any continuation route now needs both a
high-frequency tail theorem and uniform control of the correction in (B24.3).

The theorem was committed at `00eaaae`. Frozen hashes are

```text
86672bd77fdc399dd929dcc9b3ed8b607780ff39b35db39aad9253fe92b1613c  proof
3782614dbb7e018b1457766701e645b2ed42e326fa0ceb679d700f218916adfa  test
```

Focused replay returned `5 passed`. Ruff and formatting were clean, strict mypy passed 85 source
files, and `git diff --check` was clean. Integrated replay remains pending at this documentation
checkpoint.

### Bounded augmented-observable null and next attack

A separate deterministic exact search tested whether the B23 common-fiber proof could survive
one extra scalar observable. The full pool had 338,000 states, 162,292 with `S>0`, and 24,568
raw `(S,D)` fibers, with maximum multiplicity 43. After adjoining any one of

```text
e=||h_perp||_E^2,
B=dH(Y),
C=dH(Z),
det Gram(Y,Z),
```

or the pair `(B,C)`, there were zero repeated augmented fibers and maximum multiplicity one.
`B`, `C`, and the Gram determinant used two-prime exact rational fingerprints; `e` used a
`2^61-1` reconstruction of all 116 gradient/projector directions. Ten deterministic finalists
matched independent rational and modular computations. Exact equality would imply equality
modulo every valid prime, so distinct modular fingerprints certify exact inequality inside this
finite pool. They do not classify arbitrary Fourier space.

For a general extra observable `I`, the local-weight law is

```text
(Phi e)_tau/(Phi e)=r_0+a r_S+b r_D+gamma I_tau.        (B24.5)
```

The `I=e` route has a structural exception: `I_tau=e r_0`, so a positive Farkas circuit that
cancels `I_tau` also cancels the desired `r_0` margin; directly, `Phi=1/e` makes `Phi e`
constant. An unrestricted no-go theorem for weights allowed to use `e` would therefore be false.

The sharp next scalar is `C`, because at threshold `H_tau=3C/2`, its scale is critical, and its
first rate closes through `3K`. The exact search target is now a generic four-state common
`(S,D,C)` fiber with positive multipliers cancelling `(r_S,r_D,C_tau)` and retaining a strict
`r_0` margin, with a second opposite-orientation circuit. In parallel, the trajectory route must
seek a cutoff-uniform high-frequency tail plus correction estimate rather than mistake the
finite-dimensional Gramian for closure.

Nothing here establishes a uniform observation time, a cutoff-independent frame inequality,
control of the covector-jet correction, persistence, continuation, finite-time blowup, or global
regularity. Breakthrough 24 does not solve the Clay Millennium problem.

## 2026-08-26 — Breakthrough 24 integrated seal

The final repository-wide replay began from

```text
79f88fcd850919224e198279c1d65ca09333c29c.
```

Collection found 529 tests in 66 sorted `tests/test_*.py` modules. Sixteen independent
pinned-venv pytest processes ran the manifest. Every process exited zero, giving

```text
528 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh execution of
its prior 15-minute, 13-GiB certificate. The longest historical modules were disjoint-matching
seven (`2 passed in 704.22s`), SS/OS seven (`7 passed in 559.58s`), arbitrary six (`20 passed in
522.83s`), and the translation-quotient Lie theorem (`8 passed in 494.76s`).

Repository-wide Ruff lint passed. Strict mypy passed 85 Python files. `git diff --check` passed,
and the strict README audit returned no finding. The new B24 test passed focused Ruff formatting.
A wider diagnostic `ruff format --check .` identified 38 pre-existing files outside the B24
packet that would be reformatted; they were preserved, so the seal does not claim a clean
repository-wide formatting baseline. All four native finite-support verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the corrected one-target material history theorem,
including the independently differentiated moving-projector repair, two exact positive
two-direction Gram determinants, two exact positive unresolved residuals, support closure, and
critical-dilation transport together with the prior repository.

The result remains qualitative and finite-dimensional. It supplies neither a common observation
time nor a cutoff-independent lower frame bound, and it does not estimate the covector-jet
correction or the high-frequency tail. It proves no persistence, continuation, finite-time
blowup, global regularity, or Clay solution. The annotated Breakthrough-24 tag is the reproducible
seal for this boundary.

## 2026-08-26 — Breakthrough 25: history-tail and `C`-weight boundaries

Breakthrough 24 exposed two missing analytic inputs: ultraviolet compactness of the endpoint
residual and absorption of the transported covector-jet correction. This attempt attacked both
directly and separately tested whether adjoining the scalar `C=dH(Z)` rescues the common-fiber
local-weight obstruction.

### Rational ultraviolet countersequence

Starting from the adverse unit-enstrophy datum `w_0`, put

```text
alpha_N=(2N^4-1)/(2N^4+1),
a_N=2N/(2N^4+1),
v_N=alpha_N w_0+a_N(e^(iNx)+e^(-iNx))e_2.
```

Support separation proves exactly that `Q_N=1`, `S_N=alpha_N^3/216`, and
`D_N=alpha_N^2(19/18)+2N^4a_N^2`. The sequence converges strongly in `Hdot^2`, remains bounded
in `Hdot^3`, and is unbounded in every `Hdot^(3+sigma)`. Nevertheless the isolated high pair of
the endpoint residual satisfies

```text
||P_{+/-k_N}h_N||_E^2 -> 2592/361.
```

Thus no tail modulus based only on the present endpoint budgets and an `Hdot^3` bound can tend to
zero uniformly. The material covector jet has

```text
||P_{+/-k_N}A_N[V_N]||_E^2 ~18N^4/D_0^4,
(A_N[V_N],V_N)_E/N^2 ->-52488/6859.
```

Hostile review found that the initial proof ledger omitted twelve twice-high sidebands created by
`s'[V_N]`. The repaired proof partitions the full support into fixed, isolated, one-high, and
twice-high classes. The twelve sidebands are listed exactly, are disjoint from `V_N`, and hence
make zero contribution to the scalar pairing. Independent re-review returned no actionable
finding.

### Why a shorter history window does not absorb the correction

At each fixed Breakthrough-20 witness, write

```text
q(s)=V_1+sV_2+O(s^2),
b_perp=V_2-proj_(V_1)V_2,
gamma=(A[V],V)_E.
```

Exact moment expansion gives

```text
lambda_min(G_T|span{V_1,V_2})=||b_perp||_E^2 T^3/12+O(T^4),
||c||_(L^2(0,T))^2=gamma^2T^3/3+O(T^4).
```

Both exact `gamma` values are nonzero and both perpendicular norms are positive, so their norm
ratio tends to `2|gamma|/||b_perp||_E>0`. Small `T` by itself cannot perturbatively absorb the
correction in the weakest observed direction. This does not exclude a new sign identity or
structural spacetime estimate. The packet states a conditional closure inequality requiring all
three independent inputs: finite-frame coercivity, cutoff-uniform tail compactness, and
compatible correction control.

### Adding `C` collapses the common-fiber search

For a positive local weight `J_Phi=Phi(S,D,C)e`, the exact logarithmic rate is

```text
(J_Phi)_tau/J_Phi=r_0+a r_S+b r_D+c C_tau.
```

Direct differentiation through the complete Fourier domain gives `C_tau=(3/2)Z(C)`. The
kinematic identity

```text
r_S-r_D=(3/2)C
```

then proves that any finite common fiber with `C!=0` is feasible in both orientations by choosing
`Phi=(S/D)^t`; a Farkas obstruction is possible only on `C=0`. There the problem has only two
effective columns, `(r_S,C_tau)`, so a generic exact certificate requires three states.

An initial reviewer found two weaknesses in the algebraic witness: the interpolation sampled only
the apparent degree-six sector although the incidence bound is degree eight, and the normalized
`S^2` check did not exclude the opposite stretching branch. The repair uses 17 exact interpolation
points, proves all 12 coefficients above degree two vanish, checks three independent holdouts, and
records raw `(Q,S_raw)=(5776,312)` with normalized `S=39/54872>0`. Independent re-review returned
no actionable finding.

### Bounded exact search and next target

The frozen search at `b39257e67a92172191edb5df44c0e60e06dfa715` contains:

```text
phase/polarization states:       93,504
positive-stretching states:      46,622
exact common fibers/states:      268/550
four-shell fresh states:         676,000
exhaustive b/d codes:            524,288
phase circles/field evaluations: 4,900/78,400
```

The 268 exact fibers contain 259 with `C>0`, nine with `C<0`, and none with `C=0`. The fresh
four-shell and exhaustive polarization searches find no modular or exact `C=0` state. Exact phase
polynomials do produce two algebraic `C=0` crossings, but both reduced rate vectors have the same
negative orientation and cannot form a positive circuit. This is a bounded null, not a theorem
about all Fourier fields.

The theorem files were checkpointed at `1c9ed755d07d21475b2b2c02aaa4a2ebe7bdf954`. Frozen hashes
are

```text
05eadc60efc5583ff8e61102a60ace237494ae1f9eb51b291559069921e81dd9  history-tail proof
7eab9cc232524499462789347f199e714394a0405efebb495b4da1925600b08a  history-tail test
4f12a7df8e92c3cf87f9210fb9f585a1f991fc34112d14261f00d3e435f51b90  C-weight proof
d3fac9709d5d0c7d52754066bf55b8bed1ee0a70f4cd64ac25898475465dcfbb  C-weight test
```

Focused replay returned `6 passed` and `5 passed`; Ruff lint and focused format were clean, strict
mypy passed 87 source files, and `git diff --check` was clean. The next exact search should vary
shell energy rather than sample more phases, seeking `C=0`, fixed normalized `(S,D)`, and
variable-sign `r_D`. The analytic route must seek actual spacetime smoothing beyond the endpoint
budgets. No continuation, blowup, regularity theorem, or Clay solution has been proved. Integrated
replay remains pending at this documentation checkpoint.

## 2026-08-26 — Breakthrough 25 integrated seal

The final repository-wide replay began from

```text
d1097840f539df76d28249a5bb3d167667e9934b.
```

Collection found 540 tests in 68 sorted `tests/test_*.py` modules. Sixteen independent pinned-
venv pytest processes ran the manifest. Every process exited zero, giving

```text
539 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh execution of
its prior 15-minute, 13-GiB certificate. The longest historical modules were disjoint-matching
seven (`2 passed in 712.39s`), SS/OS seven (`7 passed in 567.32s`), arbitrary six (`20 passed in
519.91s`), and the translation-quotient Lie theorem (`8 passed in 476.17s`).

Repository-wide Ruff lint passed. Strict mypy passed 87 Python files. `git diff --check` passed,
and the strict README audit returned no finding. Both B25 tests passed focused Ruff formatting. A
wider diagnostic `ruff format --check .` identified the same 38 pre-existing files outside the
B25 packet; they were preserved, so this seal does not claim a clean repository-wide formatting
baseline. All four native finite-support verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the ultraviolet and correction boundary theorem, the
additional-`C` fiber reduction, the repaired exact support and interpolation ledgers, the frozen
bounded search evidence, and all prior repository regressions.

The new result is chiefly a rigorous narrowing: endpoint control through `Hdot^3` does not provide
the required residual compactness; shortening the local history window does not absorb the
covector correction by scale alone; and adding `C` moves every finite common-fiber weight
obstruction onto `C=0`. The next viable algebraic target is a shell-energy `C=0` family with
variable-sign reduced rate. The next viable analytic target is genuine trajectory-level
spacetime smoothing. Neither target is closed. No continuation, finite-time blowup, global
regularity, or Clay solution has been proved. The annotated Breakthrough-25 tag is the
reproducible seal for this boundary.

## 2026-08-26 — Breakthrough 26: parabolic heat absorption and shell geometry

Breakthrough 25 left three plausible responses to its ultraviolet countersequence: retain the
spectral correlation rather than split the correction by norms, replace the scalar residual norm
by a scale-critical shell envelope, or construct a `C=0` common fiber by moving energy between
shells. This attempt tested all three.

### Exact viscous clock and principal heat theorem

The change of variable

```text
dtheta/dtau=3/(2D)
```

is not an approximate frozen-dissipation clock. Since `dtau/dt=2nuD/3`, it gives exactly
`theta=nu(t-t_0)`. Expanding the normalized shape equation gives

```text
v_theta=-Lambda v+((y+3)D/(3S))N(v)-(yD/3)v.           (B26.1)
```

The high-frequency principal generator is therefore `-Lambda`. In an arbitrary real Hilbert
space, let `L` be nonnegative self-adjoint, let the spectral support of `g` lie in
`[K^2,infinity)`, and define

```text
phi(s)=(g,exp(-sL)g),
m_tilde=kappa phi(s),
c=kappa{phi(2s)-phi(s)}.
```

The infinite-time signal kernel is `I=1/(lambda+mu)`. The correction kernel is

```text
J=3/[2(lambda+mu)]-1/(lambda+2mu)-1/(2lambda+mu),
```

and exact subtraction gives

```text
I/6-J
 =(lambda-mu)^2/[3(lambda+mu)(lambda+2mu)(2lambda+mu)]>=0.  (B26.2)
```

After using the high spectral gap to recover the finite signal window, the theorem is

```text
||c||_L2(0,T)
 <=[6(1-exp(-2K^2T))]^(-1/2)||m_tilde||_L2(0,T).        (B26.3)
```

The factor is below one exactly when `K^2T>(1/2)log(6/5)`. Equality at infinite time holds for a
single spectral rate.

### Sharp B25 boundary layer and scalar-weight no-go

In the B25 isolated pair, the principal residual and velocity are related by the factor `D_N/2`
and evolve at rate `N^2`. Exact finite-`N` integration gives

```text
||m_tilde_N||_L2^2=8N^10a_N^4/D_N^2,
||c_N||_L2^2=(4/3)N^10a_N^4/D_N^2,
||c_N||_L2^2/||m_tilde_N||_L2^2=1/6.
```

Their rescaled limits are respectively `8/D_0^2` and `4/(3D_0^2)`. Parabolic decay therefore
neutralizes the endpoint growth while retaining a strict absorbable ratio.

Hostile review caught an initial overclaim: the first draft excluded only power and logarithmic
time weights but described every scalar weight. The repaired theorem proves the broad statement.
Writing `lambda_N=N^2`, the principal covector jet is

```text
||A_N(theta)||_E^2=b_N lambda_N^2 exp(-2lambda_N theta),
b_N>=8/9.
```

If a fixed positive measurable `w` gives a cutoff-uniform weighted bound `C`, then on
`I_N=[1/(2lambda_N),1/lambda_N]`,

```text
integral_(I_N)1/w >=1/(36C).
```

Taking dyadic `N=2^j` gives disjoint intervals accumulating at zero, so `1/w` is not locally
integrable. No fixed scalar weight can simultaneously control this jet family and support the
weighted Cauchy--Schwarz estimate for its Volterra primitive.

### Exact monotone-shell envelope obstruction

For the moving normal residual `r`, define its shell energy and rate by

```text
E_m=sum_(|k|^2=m)m|rhat(k)|^2,
C_m=2sum_(|k|^2=m)m Re(conj(rhat(k))rdot_hat(k)).
```

For a fixed state-independent positive nondecreasing `C^1` profile,

```text
F_psi=sum_m psi(m/D)E_m,
(F_psi)_tau=sum_m{psi(m/D)C_m-r_D(m/D)psi'(m/D)E_m}.    (B26.4)
```

The first two B23 states excluding universal nonnegativity have common raw
`(Q,S,D)=(13600,6052,63200)` and common normalized `D=79/17`. Their relative dissipation rates
are

```text
-833988/2777245<0,                3199197/555449>0.
```

Both residuals occupy the same 13 shells

```text
{1,2,3,4,5,6,8,9,10,11,13,14,21}.
```

Every residual energy is positive. All 13 `C_m` values are positive at the first state and
negative at the second, so both terms in (B26.4) reinforce the strict opposite orientations.
This exact orthant certificate defeats every profile in the stated class without pretending that
the profile values and derivatives are independent variables.

Hostile review repaired four scope defects before sealing: only the residual fields and nonzero
pairing ledgers share 13 shells, while `rdot` itself occupies 29 shells; arbitrary profile values
need not be rational even though every state-dependent certificate coefficient is; the profile is
fixed and state independent; and a constant profile may give equal rather than different shell
weights. Independent replay also checked critical dilation at `n=2` and rederived the full moving
projector derivative. No actionable finding remained.

### Spectator-shell search and next attack

The frozen search at `2ead8f0b0988a388d1c405ef234e53f5544f41aa` contains 265,632 systematic
field evaluations and 248 `C=0` brackets. Every bracket has `r_S<0`, with range approximately
`[-2.6751445390,-0.3460292995]`. A separate five-parameter Gauss--Newton common-fiber solve found
22 solutions with both signs of `C_tau`, but `r_S` remained in
`[-0.3600123,-0.3559174]`. The final B21-b source was rerun after its optional-argument change and
reproduced its 96,432-evaluation JSON byte-for-byte.

This is a bounded null on spectator-shell branches, not an impossibility theorem. The next exact
family must vary an active triad so that `S` and its material rate move. The surviving shell
functional frontier is off-diagonal, anisotropic, weighted-projector, or historical rather than a
fixed monotone diagonal profile.

The theorem checkpoint is `69c853dd2ff44b051e3ce19fa36fb2efd8b5eedf`. Frozen hashes are

```text
70fd952e1c37cd3f4d06b3724ad80848d42acb084a24780fd19b25bef46d6d77  heat proof
2ac1b73a78c5aacbeb2a65ccad063bdd8d8cbaabb60a4d958c135cfb7411b9e3  heat test
53607faaa50395c9b868481f485755488d3372fe9c559ed5dc64612d3fb0767b  shell proof
7c0a615c677a4026871f9828d1dbe67a08e99ed5e33ea5246b4c35311b35df67  shell test
```

Focused replay returned `8 passed` and `5 passed`; their combined run returned `13 passed in
40.14s`. Repository-wide Ruff lint, focused formatting, strict mypy across 89 files, and
`git diff --check` were clean. Integrated replay remains pending.

The heat theorem is a genuine spacetime mechanism, but only for the principal high-frequency
model. Its Navier--Stokes transfer still needs a prior smoothing age, relative high-symbol error
control, transport/projector commutators, a low-frame bound compatible with the tail, low/high
scalar-cancellation control, and a separate low-mode correction estimate. None is closed. No
continuation, finite-time blowup, global regularity, or Clay solution has been proved.

## 2026-08-26 — Breakthrough 26 integrated seal

The final repository-wide replay began from

```text
79ab6c7c98096e3212d014e4382cf94acca9b5df.
```

Collection found 553 tests in 70 sorted `tests/test_*.py` modules. Sixteen independent pinned-
venv pytest processes ran the manifest. Every process exited zero, giving

```text
552 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh execution of
its prior 15-minute, 13-GiB certificate. The longest historical modules were disjoint-matching
seven (`2 passed in 726.89s`), SS/OS seven (`7 passed in 560.18s`), arbitrary six (`20 passed in
532.84s`), and the translation-quotient Lie theorem (`8 passed in 471.34s`).

Repository-wide Ruff lint passed. Strict mypy passed 89 Python files. `git diff --check` passed,
and the strict README audit returned no finding. Both B26 tests passed focused Ruff formatting. A
wider diagnostic `ruff format --check .` identified the same 38 pre-existing files outside B26;
they were preserved, so this seal does not claim a clean repository-wide formatting baseline. All
four native finite-support verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. This seals the principal parabolic heat absorption theorem,
dyadic arbitrary-scalar-time-weight obstruction, monotone scale-critical shell-envelope
common-fiber obstruction, frozen spectator-shell null search, and all prior repository
regressions.

The positive content is exact but not yet nonlinear closure: spectral correlation gives a strict
ultraviolet correction margin that survives the B25 isolated sequence. The negative content
removes fixed scalar time weights, fixed monotone diagonal shell profiles, and spectator-only
shell transfers from the shortest plausible routes. The next analytic target is to prove that
Navier--Stokes high-symbol and transport errors fit inside the heat margin. The next algebraic
target must vary an active triad. Neither is closed. No continuation, finite-time blowup, global
regularity, or Clay solution has been proved. The annotated Breakthrough-26 tag is the
reproducible seal for this boundary.

## 2026-08-26 — Breakthrough 27: aggregate history and active-triad boundaries

Breakthrough 26 left two independent tasks: transfer the principal heat margin to the nonlinear
normalized trajectory, and vary an active resonance on the `C=0` common fiber. This attempt did
both, then tested whether symmetry-allowed off-diagonal kernels or a published escape-time scale
could bypass the remaining gap.

### Nonlinear annular transfer and its exact obstruction

On an annulus `K<=|k|<=2K`, write the exact transported B24 covector and base-horizontal velocity
as

```text
bar h_K=exp(-sLambda)g_K+r_K,
q_K=kappa exp(-sLambda)g_K+z_K,
T=c/K^2.
```

Direct expansion, rather than a direct covector Duhamel equation, gives

```text
||c_K||/||m_tilde_K||
 <=[rho(c)+C_c(3eta+eta^2)]/[1-C_c eta],
rho(c)=[6(1-exp(-2c))]^(-1/2),       C_c=exp(4c)/sqrt(c).
```

The strict condition is `C_c(4eta+eta^2)<1-rho(c)`. The raw principal history is better:
its norm ratio to the corrected principal signal lies sharply between `1/sqrt(2)` and `1` on
every finite positive window. No B26 lower time threshold is needed for that raw comparison.

The proof starts from the velocity equation

```text
v_theta+Lambda v=F(v,y)
```

and reconstructs

```text
h=-(2/D)Lambda v+L_h,              W=-Lambda v+F.
```

Under fixed chart bounds and a uniform `H^(3+sigma)` bound, the displayed one-mode Duhamel
integral produces absolute `Linf E/L2 E` errors `K^(-1-sigma)/K^(-2-sigma)`. The first review
found that the original regression encoded those exponents instead of integrating the semigroup,
and that the escape-time paragraph said its transport ratio could replace the full hypothesis.
The repair added the literal integral, a three-class paraproduct ledger, and the missing periodic
Besov/guard-band/reconstruction obligation. The re-review found the analytic constants and exact
certificate clean.

The first B23 common-fiber state gives the sharp source boundary. At the base time, both `h` and
`W` vanish above squared shell `21`. Their full normalized material derivatives have 26 signed
modes on eleven higher shells, with exact pairing

```text
1331487386163356112197071939840000
/6478882259436382570707933>0.
```

Critical dilation moves this effect to arbitrary frequency and multiplies the pairing by `n^6`,
but also grows `H^(3+sigma)` and shrinks the available prior age. This is not a counterexample to
the conditional theorem; it proves that absolute smoothing does not manufacture a relative
source-to-signal denominator.

### Additive direct-sum observability

The decisive analytic improvement was to stop dividing by the base annular norm. Let a finite
orthogonal direct sum have spectrum at most `K_*^2`, base norm `G`, absolute remainders `R,Z`, and
window `T=c/K_*^2`. Positivity of the ideal raw heat summands gives

```text
beta(c)=(1/2)sqrt(1-exp(-4c)),
||M_J^0||_L2>=kappa beta(c)G^2/K_*.
```

The complete error is exactly

```text
M_J-M_J^0=(a,z)+kappa(r,a)+(r,z),
```

so

```text
||M_J-M_J^0||_L2<=[(Z+kappa R)G+RZ]/K_*.
```

Quadratic inversion yields

```text
G <=[(Z+kappa R)
      +sqrt((Z+kappa R)^2+4kappa beta(c)(RZ+K_*||M_J||_L2))]
     /[2kappa beta(c)].
```

This removes every individual-shell and aggregate source-to-signal lower-envelope assumption.
It remains valid when some or all base high blocks vanish. For a complete orthogonal partition of
`|k|<=K_*`, `M_J` is exactly the transported base-horizontal low-pass scalar. Internal window
cancellation is therefore gone; comparison with the physical scalar has only two explicit
remainders:

```text
H_theta=M_J+Tail_>+Xi_tr/pr.
```

Hostile review re-derived every constant and found one test-coverage defect: the first physical-
history regression defined `Xi` as the missing difference and then checked the same rearrangement.
The repaired exact rational matrix test evaluates the correct operator order as `151/5` and two
incorrect orders as `-69/25` and `-1`, while independently recovering physical value `-48` from
`151/5-33-226/5`.

A rational-circle forced heat mode and the exact B23 certificate show why no universal relative
version can replace this additive theorem. These examples have zero base high signal and nonzero
generated high response. They do not defeat the additive inverse: when `G=0`, the inverse has
already recovered the desired base conclusion.

### Escape-time scale and symmetry classification

The primary Bradshaw--Grujic source has a subcritical lifetime proportional to
`M_B^(-2/(1-epsilon))` and an upper essential frequency proportional to
`M_B^(1/(1-epsilon))`. Their product is scale free. The first proof draft used the nominal cutoff;
review caught the Littlewood--Paley support edge. With

```text
j_0=ceil(J_high),             K_spec=2^(j_0-1),
```

the rigorous conservative product is

```text
K_spec^2(T_*/2)>=(c_1^2/8)c_0^(2/(1-epsilon)).
```

The constants can exceed the B26 heat threshold. The source is on `R^3`, controls velocity Besov
blocks, and supplies none of the normalized scalar-history or quotient estimates; the result is a
scale alignment, not a transfer theorem.

Separately, translation invariance was imposed on the most general fixed self-adjoint quadratic
kernel. The Fourier character identity forces `K(k,l)=0` whenever `k!=l`. Proper rotations leave
per-mode helical blocks `aP+bJ`, positivity is `a>=|b|`, reflection symmetry kills `b`, and strong
radial scale criticality returns the B26 scalar shell-multiplier class. Review caught an initially
circular reflection test; the final regression uses exact cross-product conjugation under one
proper rotation and one reflection. No actionable issue remained. State-dependent equivariant,
anisotropic, helical, weighted-projector, and historical operators survive this classification.

### Active two-resonance family

The six-mode B25 phase family was rescaled by real variables `x,y,z,a,u,b` while its twist phase
remained free. Enforcing common `q,S,D` gives

```text
u={39/(yz)+4x}/43,
a^2={145-56x^2-20y^2-33z^2}/36,
b^2={4671-11z^2-4120u^2}/1500,
(q,S,D)=(4816,312,23500).
```

Only the signed triad orbits `(-110,010,100)` and `(-120,010,110)` occur. They give

```text
S=-32xyz+344yzu,              T=-96xyz+1464yzu.
```

Elimination yields `Q=116920-132z^2` and `T=(57096+1728xyz)/43`. Admissibility gives
`|xyz|<2`, `z^2<5`, and `yzu>31/43`, so neither active triad vanishes. At `C=0`,

```text
r_S=r_D=3q(DT-SQ)/(S D^2)<-23935128/89740625<0.
```

This is an exact no-go for the complete scalar-rescaling family: all rate vectors lie in one
strict half-plane. It is not a global sign theorem for arbitrary phases or polarizations.

The first hostile review found four defects: `u` had not been proved nonzero; rational zero phase
was mislabeled as `C=0`; the executable test did not enumerate the complete signed triad orbit;
and a third resonance was called necessary outside the proved ansatz. All four were repaired.
The second review re-derived the inequalities and algebraic phase roots and found no theorem
defect. It did find two replay defects. The floating scouts put literal `/tmp` before the
documented replay directory, and their reported phase count omitted bisection/full-rate work.
Sibling imports are now anchored to `Path(__file__).resolve().parent`; hermetic probes exclude
stale `/tmp` helpers. The field was renamed `coarse_phase_grid_evaluation_cap`, and the exclusion
is explicit.

Final replays used sixteen workers each. The local grid has a 54,925 coarse cap and 2,118 roots;
the broad deterministic pass has a 204,000 coarse cap and 560 roots. Both JSON files and the exact
certificate reproduced byte-for-byte. Every frozen checksum passes.

### Checkpoint and next route

The theorem/evidence commit is

```text
2f15f28a6583a9ac4a5b2ccbcfb51e4605ee8c28.
```

The five new focused modules returned `34 passed in 18.59s`. Repository-wide Ruff lint, focused
formatting, strict mypy over 94 Python files, the six-file search checksum ledger, and
`git diff --check` are clean. Integrated replay remains pending.

The analytic frontier is now sharper. Per-shell nondegeneracy and internal scalar cancellation
are no longer required. What remains is a signed physical-history estimate controlling the high
tail and transport/projector mismatch, followed by a trajectory quantity that makes the physical
history useful. The active scalar-rescaling frontier requires either a third resonance or a
richer phase/polarization family capable of changing the sign of `DT-SQ` after the common-fiber
constraints.

This is a substantive theorem-level advance, not a regularity proof. No continuation, finite-time
blowup, global regularity, or Clay Millennium solution has been established.

## 2026-08-26 — Breakthrough 27 integrated seal

The final replay began from

```text
4ae413d42fb3f4e108699dac4d45a7097e6672d6.
```

Collection found 587 tests in 75 sorted `tests/test_*.py` modules. Sixteen independent pinned-
venv pytest processes ran the manifest. Every process exited zero, giving

```text
586 passed, 1 expected skip.
```

The skip remains the opt-in `NS_RUN_SIZE_TEN_EXHAUSTIVE=1` census and is not a fresh execution of
its prior 15-minute, 13-GiB certificate. The longest historical modules were disjoint-matching
seven (`2 passed in 728.75s`), SS/OS seven (`7 passed in 565.86s`), arbitrary six (`20 passed in
528.18s`), and the translation-quotient Lie theorem (`8 passed in 473.40s`).

Repository-wide Ruff lint passed. Strict mypy passed 94 Python files. `git diff --check` passed,
and the strict README audit returned no finding. All five B27 tests passed focused Ruff formatting.
The wider diagnostic format check identified the same 38 pre-existing files outside B27 and 56
already-formatted files; no historical bulk rewrite was made. All four native finite-support
verifiers rebuilt with

```text
g++ -std=c++20 -O3 -fopenmp -Wall -Wextra -Wpedantic -Wshadow -Werror
```

and every compiler exited zero. The two 16-worker active searches had already reproduced their
frozen outputs byte-for-byte with hermetic sibling imports, and all six archived checksums passed.

This seals the additive aggregate raw-history theorem, nonlinear annular perturbation frontier,
exact source-to-zero-signal boundary, escape-window parabolic alignment, translation-invariant
kernel collapse, active two-triad half-plane theorem, and all prior regressions. The strongest
positive result is the unconditional quadratic inverse for the finite low-pass base covector mass;
the strongest negative result is the exact one-sided rate theorem for the full active scalar-
rescaling family.

Neither statement controls the signed physical scalar over a complete dangerous interval. High-
frequency complement control, transport/projector mismatch, quotient-chart persistence, and a
useful scalar-to-continuation bridge remain open. No continuation, finite-time blowup, global
regularity, or Clay solution has been proved. The annotated tag
`breakthrough-27-aggregate-history-and-active-triad-boundaries` is the reproducible seal.

## 2026-08-26 — Breakthrough 28 amplitude bridge audit

The next attempt asked whether the B27 aggregate scalar could be converted into the finite physical
modal quantity used by Balakrishna--Biswas. The first exact calculation on the smooth normalized
chart was positive:

```text
H_theta=D(C+2yB/3),
c_phys=(nu/S){D+(H_theta-DC)/(2B)}                    for B!=0.
```

At `B=0`, the same algebra gives `H_theta=DC` independent of `y`, while
`c_phys=nu D(y+3)/(3S)` changes with `y`. The first draft called this an exact counterfamily. Both
hostile reviewers correctly rejected that wording: no realizable positive-stretching Fourier
shape with `B=0` was supplied. The final theorem records a conditional degeneracy locus only.

The B27 aggregate result was then propagated one step further. Its existing field `Linf` bounds
give the exact pointwise envelope

```text
|M_J|<=kappa G_hat^2+(Z+kappa R)G_hat+RZ,
```

and the physical signed-rate difference splits into the transported high complement and the
base-projector defect. A first review caught a false equivalence: separate scalar `Tail_>` and
`Xi_tr/pr` bounds do not coincide with, or imply, the stronger product-of-field-norm `E_*` bound.
The final note presents them as alternative sufficient controls of the same total signed error.

The attempted weak consequence was also rejected. `S,D,B,C,h,W` and the B27 transport are defined
only on smooth positive-production charts; the concrete B27 remainders use `H^(3+sigma)` and
constant rank. The repaired note now names the missing theorem: measurable weak representatives,
an absolute-continuity or distributional chain rule, Galerkin-stable transport/projectors, and a
uniform terminal-interval error bound. It does not pretend that saying “without assuming
regularity” constructs those objects.

The deepest correction came after that repair. With normalized kinetic energy
`K=(1/2)||v||_2^2`, Fourier Cauchy--Schwarz and the Leray energy inequality give

```text
1<=2DK,
K_phys=c_phys^2K<=K_phys(0),
c_phys^2<=2D K_phys(0).
```

Therefore the draft's assumed uniform `D` ceiling was already a continuation criterion. The
apparently weaker conversion bound `D/S<=rho_0` is equally redundant because the sealed periodic
cubic inequality gives

```text
S<=(sqrt(2)/pi)D^(3/4),
D/S<=rho_0  ==>  D<=4rho_0^4/pi^4.
```

This was not a cosmetic repair. It changed the interpretation of the entire bridge: the displayed
amplitude inverses are correct, but the initial hypotheses proposed to make them uniform had
already assumed enough to bound physical enstrophy by the ordinary energy inequality.

The second scalar still gives a clean coordinate theorem:

```text
K_theta=-1-(2D/3)yK,
||d_y(H_theta,K_theta)||>=1/3.
```

It removes the conditional `B=0` blindness in the ray coordinate `y`. It does not give uniform
physical-amplitude conditioning. The physical Jacobian is `(2S/nu)(B,-K)`; the kinetic component
decays as `n^(-2)` under `U_n v=n^(-1)v(nx)`.

The finite projection exposed the exact next obstruction. For
`K_q=(1/2)||P_qv||_2^2`, `L_q=||P_qv||_E^2`, and
`Phi_q=(P_qv,P_qN(v))_2`,

```text
(K_q)_theta=-L_q+[D(y+3)/(3S)]Phi_q-(2Dy/3)K_q,
partial_y(K_q)_theta=(D/3)(Phi_q/S-2K_q).
```

The coefficient has no lower bound in the current data. Covering dilation gives a stronger exact
boundary: any fixed cutoff is evacuated by a sufficiently large dilation of the sealed positive-
stretching finite-Fourier witness, leaving `K_q=Phi_q=partial_y(K_q)_theta=0`.

The initial B28 tests only replayed scalar formulas. Final review required a real Fourier
certificate. The repaired regression imports the exact four-mode threshold datum, reconstructs
the full convolution `N(w)`, forms the normalized shape velocity without floating radicals,
applies the low Stokes projector, and verifies the projected derivative and flux formula. Its
nonempty tail lies exactly on the next eigenvalue shell, saturating the kinetic-tail constant. The
same test applies `U_2`, checks invariant enstrophy and stretching, `D -> 4D`, and exact evacuation
of both the field and nonlinear flux below the fixed cutoff.

The March 2026 Balakrishna--Biswas source was downloaded independently. Its source archive and
main TeX hashes match the recorded index. Theorem 5.2 has the stated fixed-`h`, full-interval
quantifier and factor `4`, but literally prints `W_h` in the maximum and defines `W_tilde_h`
afterward. Every B28 use is conditional on identifying those symbols; no author correction is
asserted. In the unforced case, the resulting algebraic thresholds are exact under that reading.
Bernstein gives modal growth `h^(-2)` against the theorem's `h^(-1)` ceiling, so energy alone meets
the criterion only at the known small-data scale.

Two independent hostile reviews and a final Fourier rereview found no remaining mathematical
defect. The focused B28 module returns `14 passed`; the adjacent B28, B27 aggregate, and exact
threshold-dilation modules return `28 passed`. Ruff check, focused format, strict mypy, and diff
checks are clean. A repository-wide replay is not claimed at this checkpoint.

The next nonredundant direction must be scale-critical or multiscale. It cannot assume a uniform
`D`, `D/S`, or fixed low-mode mass floor, and any projected kinetic record must control the
nonlinear flux on one full weak interval. No continuation, blowup, global regularity, or Clay
solution has been proved.

## 2026-08-26 — Breakthrough 29 cutoff-flux frontier

This attempt began by asking whether B28's nonlinear projected flux was genuinely uncontrollable
at the critical scale. The universal identity `Phi_q=-b(v,v,Q_qv)` and `L2`--`L6` interpolation
give

```text
|Phi_q|<=C_6^(3/2)q^(-1/2)e_>q^(1/2).
```

That estimate is useful but loses too little at the adaptive scale `q~D^(1/2)`. The sharp
projector has additional support geometry. Writing `ell=P_(q/2)v`, `g=Q_(q/2)v`, and `h=Q_qv`
annihilates `b(ell,ell,h)`. Agmon, Fourier counting, and exact high-tail powers then give

```text
|Phi_q|
 <=2C_A D^(5/4)q^(-3)
  +4(C_B+C_6^(3/2))D^(3/2)q^(-7/2).
```

An exact three-mode family showed that `q^(-3)` is not an artifact. After unit-enstrophy
normalization its dissipation remains below three while `n^6|Phi_n|^2` tends to `1/2`. Review
required a repository-native reconstruction. The final test builds the Hermitian field, runs the
exact sparse convolution and Leray projection, selects the retained radial modes, and recovers
the rational invariants for four values of `n`.

Several tempting interpretations failed. The flux estimate does not change the exact `q^2`
single-shell Bernstein law. A uniform `D` ceiling already bounds physical amplitude by energy.
The same is true of `D/S`, since the critical stretching estimate makes it a `D` ceiling. A fixed
cutoff is exactly blind under covering dilation. These failures forced the cutoff to track the
state's scale without placing a ceiling on that scale.

The resulting exact statewise construction chooses `q=eta D^(1/2)` at one smooth state, rounds
upward to the next spectral cutoff when necessary, and then freezes the projector for the
derivative. With

```text
R_q=2DK_q-L_q-(K_q)_theta|_(q frozen),
Gamma_q=D(2K_q-Phi_q/S),
```

one has `R_q=(y+3)Gamma_q/3`. The kinetic tail and refined flux estimate give

```text
Gamma_q>=1-eta^(-2)
 -[2C_A eta^(-3)+4(C_B+C_6^(3/2))eta^(-7/2)]/sigma_0,
sigma=S/D^(3/4)>=sigma_0.
```

For sufficiently large `eta` the right side is positive. A uniform bound on
`D^(1/4)|R_q|` at such a state then bounds physical amplitude exactly. Unlike the previous
candidate hypotheses, this one does not algebraically impose a dissipation ceiling.

The quantifier failure is now precise. This is a family of statewise frozen observations, not one
time-dependent observable. A moving sharp projector jumps at spectral crossings. A smooth moving
filter produces a cutoff-velocity commutator. At Leray--Hopf regularity the normalized `D` used to
select the scale may be infinite, nonmeasurable for the desired representative, or unstable under
Galerkin approximation. No full dangerous-interval centered-rate estimate or terminal-time
passage is available. The proposed Euclidean localization of the universal `q^(-1/2)` exponent
also remains unsealed because nonzero continuum flux and torus periodization were not proved.

Two final hostile audits independently re-derived every exponent and constant, checked the frozen
quantifier and upward rounding, and inspected the exact convolution test. Neither found a
mathematical defect. One audit identified two low-severity scope phrases; both were narrowed before
the final hashes. The focused module returns 9 passes and the adjacent B28+B29 gate returns 23
passes. Ruff, formatting, strict mypy, and diff checks are clean. Proof and test hashes are
respectively

```text
ab5871019a7f5f9266ae0531455e3cf6186ff58af77f751d1ac67419d1f682ab
85e2d1fd9f4d8ca6048a793f723b86b090a3d61f1bd27f8965c22b288ca5f408
```

The next attempt should not try another fixed cutoff. It should test whether a dyadic aggregate,
smooth scale average, or stopping-time collection of frozen windows can cancel or budget the
cutoff-motion term while remaining measurable and Galerkin-stable. Until that interval bridge is
proved, this is not a continuation theorem or a solution of Navier--Stokes.

## 2026-08-26 — Breakthrough 29 integrated replay

The integrated replay was frozen at
`6fa7ee0b28543b22aa95a03175d37bd044b3a345`. Its tracked manifest has 77 `test_*.py` modules and
610 collected tests. Running one pinned-venv pytest process per sorted module with 32 concurrent
workers completed with every process at zero:

```text
609 passed, 1 expected skip.
```

The skip is still the opt-in size-ten exhaustive census. Repository Ruff passed, strict mypy
passed all 96 tracked Python files, the strict README audit and diff check were clean, and B29's
test remained formatted. The diagnostic full tracked-tree format check retained the exact prior
baseline of 38 files that would be reformatted; 58 files were already formatted. No historical
file was rewritten. All four finite-support C++ verifiers rebuilt with strict C++20/OpenMP warning
flags through `-Wshadow -Werror`.

The integrated result remains exactly bounded. It proves sharp cutoff-flux estimates and a smooth
statewise adaptive amplitude criterion conditioned on a scale-critical centered record. It does
not construct the record on an interval, define the selector at Leray--Hopf regularity, or pass a
terminal time. The next attempt is therefore the fixed-bank/parabolic-persistence bridge, not a
claim that Navier--Stokes has been solved.

## 2026-08-26 — Breakthrough 30 fixed-bank intervalization

B29 selected a cutoff from the current value of `D` and froze it for one derivative. The first B30
idea was to move that cutoff along the path. Hostile analysis rejected the move: a sharp projector
creates shell-jump measures, and a smooth multiplier creates an explicit cutoff-velocity term.

The repaired approach predeclares all dyadic cutoffs and differentiates each coordinate while its
projector is fixed. Only afterward does it read the smallest eligible coordinate. This gives

```text
R_j=(y+3)Gamma_j/3,
R_j Gamma_k=R_k Gamma_j,
Gamma_(m(D))>=gamma_eta>0.
```

A uniform bound on `D^(1/4)|R_(m(D))|` over an interval therefore bounds physical amplitude over
that interval. This is an exact conditional criterion, but the record bound remains an assumption.
The composite selected kinetic energy is a different object: its distributional derivative has
atoms at index switches even though every selected fixed-coordinate derivative may vanish.

The finite-bank version failed immediately. If `q_M` is the largest available cutoff, eligibility
forces `D<=q_M^2/eta^2`, already enough to bound amplitude by energy. A genuinely nonredundant bank
must be countably infinite and therefore is not a fixed finite observation theorem.

A causal variant uses factor-two record highs of continuous `D`. Its initial bank offset is chosen
against the next threshold; the active cutoff then remains eligible throughout the epoch. It never
switches downward and is locally finite before a terminal blowup. Subtracting accumulated
nonnegative shell-energy jumps produces a continuous stitched kinetic signal. Review caught the
important algebraic distinction before implementation: the centered rate still uses raw `K^st`,
not compensated `Khat`. The final exact test proves that the wrong substitution contributes
`-2DC_j`.

The smooth-filter chain rule was also closed exactly. Moving the scale adds

```text
(log q)_theta(M_qv,partial_(log q)M_qv),
```

with no missing factor of two. A history correction removes this term from the derivative but
does not estimate it; at `q=eta sqrt(D)` it requires `D_theta/(2D)`.

The remaining target is no longer ambiguous. One needs a uniform reverse-Holder or dwell theorem
for `J_q=D^(1/4)R_q` on a frozen parabolic window of length comparable to `q^(-2)`, together with a
real scale-uniform `L^2` record. It must retain eligibility, tolerate stopping-time endpoints,
survive Galerkin limits, and avoid using higher norms that already imply regularity. B27's `L^2`
history is for a different scalar. Continuous spike examples show why temporal `L^2` alone cannot
give the required pointwise value.

Two hostile reviews found no mathematical defect after all finite/infinite, selected/composite,
stopping, weak, and terminal quantifiers were narrowed. The final reviewer found missing
truth-boundary and compensated-value tests; both were repaired. The B30 module returns 8 passes;
the B28+B29+B30 gate returns 31 passes. Ruff, formatting, strict mypy, and diff checks are clean.
The final hashes are

```text
468ed2c02f71c9ba1e02fbfcda36bee6acd58031c30d1109c1af97942e89f62f
27f8e592af4a0aedecb5d345a06e9ec671fd5f5b873161bbd17094758f8124dc
```

B30 removes the cutoff-motion bookkeeping error and isolates the parabolic persistence lemma. It
does not prove that lemma, create weak representatives, cross a terminal time, or solve the
Navier--Stokes problem.

## 2026-08-26 — Breakthrough 31 smooth-filter triad cancellation

B30 left open whether smoothing the cutoff could improve the sharp-projector flux. The first
falsification target was B29's exact bounded-`D` triad. Weighting its three repository-reconstructed
modal transfers by `a(|k|/q)=m(|k|/q)^2` gives

```text
Phi_raw
 =2n^(-3)(C_n-B_n)+2n^(-5)(A_n-C_n).
```

This formula exposes the mechanism exactly. At `q=alpha n`, the sharp `q^(-3)` term survives only
as the right jump `a(s_0+)-a(s_0)` at the limiting high-mode radius. Every fixed continuous symbol
cancels that coefficient. Holder regularity converts the radial separation `O(n^(-2))` into the
decay exponent `min(3+2beta,5)`, and a `C^1` symbol has the explicit `n^(-5)` coefficient

```text
{s_0a'(s_0)+2[a(0)-a(s_0)]}/(2sqrt(2)).
```

The rational example `a(s)=(1+s^2)^(-2)` has coefficient `1/(2sqrt(2))` after normalization.
Compact smooth placement gives exact zero in the passband, super-algebraic decay at its flat
edge, generic fifth-order decay in the transition, and the exact fifth-order low transfer outside
the support.

The first draft overgeneralized twice. Its summary omitted `q_n/n->alpha`; at `q_n=n^2`, the same
rational symbol has raw flux `6n^(-9)+O(n^(-11))`, so `q_n^5 Phi_raw` grows. It also said every
uniform theorem must fix the symbol or bound all seminorms. The narrowing counterfamily proves
only that order-`n^(-2)` transition collapse at the sampled radii must be excluded. Both statements
were narrowed, and the cutoff-scale counterexample was added as an exact repository-convolution
regression.

The final B31 module returns 8 passes; B29--B31 returns 25 passes. Ruff, formatting, strict mypy,
and diff checks are clean. An independent hostile review re-derived the transfer ledger,
normalization, jump, Holder and `C^1` limits, all compact placements, and the narrowing family and
found no remaining defect. Final hashes are

```text
48a82de9ad5d11eb49d03d7ed492a2bd40ea9b232cecf2964d0153a5dea6a678
9673d0c285f70715a52747c82e86701e2524b865816d46731637775948151873
```

This positive cancellation is one-family evidence only. The subsequent B32 commutator theorem
proves the universal flat-top upper bound for arbitrary fields, but it does not address B30's
temporal persistence gap.

## 2026-08-26 — Breakthrough 32 flat-top commutator theorem

The family calculation forced the universal question. The first correction was negative: smooth
radial weights without a flat passband can be worse than the sharp projector. On the exact B13
positive-stretching field, a quadratic low jet gives `Phi=-cS/q^2`; the rational instance has
`S=2` and exact flux `-1/30`. A linear low jet can give first-order decay. Review narrowed the
interpretation: those jets fail, but profiles with flatter nonconstant low behavior are not
classified.

For a real radial `W^(1,infinity)` weight constant below `rho` and after `beta`, the full
low--high expansion can be symmetrized. The low-advector term contains the exact difference
`a(|k|/q)-a(|m|/q)`. The Lipschitz gain, transition support, Fourier count, and high tails yield

```text
|Phi_(a,q)|<=C_aD^(3/2)q^(-7/2),
C_a=(rho/3)^(-7/2){C_F[M+(beta+rho/3)L/2]+MC_6^(3/2)}.
```

This is the desired universal commutator theorem. It gains one half-power over the bounded-`D`
sharp-projector frontier. It does not gain the two powers seen on the isolated B29 triad, whose
exact flat-top flux is order `n^(-5)`.

The weighted kinetic tail gives the improved adaptive gap

```text
gamma=1-H/(rho^2eta^2)-C_a/(sigma_0eta^(7/2)).
```

An illustrative rational ledger gives `59/64`. The resulting physical-amplitude bound still
assumes the selected centered record. No spatial commutator estimate rules out narrow temporal
spikes or manufactures B30's parabolic persistence lemma.

Two independent hostile reviews re-derived all signs, support restrictions, constants, and the
adaptive consequence. The repairs added the missing nonnegative-continuation condition, relabeled
the illustrative constant, updated the B30/B31 navigation, removed an unproved extension, and
narrowed the categorical flatness claim. The final B32 module returns 5 passes; B29--B32 returns
30 passes. Ruff, formatting, strict mypy, and diff checks are clean. Final hashes are

```text
7ed4cf1f36e51725e35c0bd59e31bd5d17ceb04b031817da7f16e2a169db014b
8c734367621ee47fe770856aafd97c01903bf327d9d4930c1cfddff49fade381
```

The unsealed analytic frontier is now temporal and weak, not the spatial flux. Dense annular
packets remain a sharpness question for the exponent. Neither direction supplies a normalized
weak chain rule, scale-uniform centered-rate history, terminal control, or a Navier--Stokes proof.

## 2026-08-26 — Breakthrough 33 critical quotient and Morrey audit

The first attempted temporal bridge was to remove the normalized variables. In physical notation,
the fixed-multiplier identities reduce exactly to

```text
X R_a=2T E_a/(nu X)-F_a/nu,
X Gamma_a=2P E_a/X-PF_a/T,
R_a=T Gamma_a/(nu P).
```

This exposes rather than removes the circularity: the differentiated normalized rate carries the
ray amplitude, and its physical rewrite uses `X=c^2` and the enstrophy balance. A fixed compact
low pass is even fully history-blind on covering sublattices, so no one such physical history can
recover arbitrary amplitude.

Dividing the centered identity by its nonzero gap produces the intrinsic signal

```text
Q=D^(1/4)R_a/Gamma_a=c sigma/nu.
```

The energy budget and a scale-invariant stretching ceiling give `Q in L^2_theta`. Direct
maximization of the exact amplitude law gives

```text
(log c)_theta=Q D^(3/4)-D<=27Q_+^4/256.
```

Finite `L^4_theta(Q_+)` therefore forces continuation. This is the clean positive B33 theorem:
the temporal deficit is exactly critical concentration between the available `L^2` history and
the sufficient `L^4` history. It is not an estimate of the missing two powers.

The P1 audit then found a second logical gap. B30's P1 is for `J_q=Gamma_qQ`, not for `Q`; energy
does not control `J_q` without an upper gap history. More fundamentally,
`A sech(A^4 theta)` satisfies a uniform parabolic reverse-Holder inequality while its global
`L^2` mass tends to zero and its height diverges. P1 becomes useful only when paired with a
parabolic Morrey record on eligible full windows. That record controls eligible centers under P1;
the converse uses a pointwise bound on the larger window hull. Endpoint and switch control remain
separate.

Two hostile reviews confirmed all central algebra and found four scope defects. The final packet
now distinguishes measured and intrinsic quotients, distinguishes `J` and `Q`, restricts Morrey
suprema to available windows and their hull, exercises variable and zero gaps plus signed
multipliers, and states the amplitude tautology precisely. The B33 module returns 8 passes;
B29--B33 returns 38 passes.
Ruff, formatting, strict mypy, and diff checks are clean. Final hashes are

```text
e105d439bdc9d17b43ea0552ff8d9ab600b942bc95f8975ae2a23ff9232387bb
bc8a5323f2e497f5c8495d7962dc1312c8bff1b067506fef4681fd815f283e5b
```

The next attempt must attack critical concentration itself. Neither ordinary energy, the physical
change of variables, a single low-pass history, nor P1 with an unweighted global `L^2` budget can
do that. No weak chain rule, terminal estimate, global-regularity proof, or Clay solution follows.

## 2026-08-26 — Breakthrough 34 temporal-Bernstein jet obstruction

The routine path to P1 was tested next. The one-dimensional `H^1` inequality on a window
`h=c_0q^(-2)` shows that a uniform temporal Bernstein estimate with derivative cost `q^4` would
indeed imply the desired reverse-Holder inequality.

An exact Fourier family blocks its stronger pointwise version. Add a rationally normalized
isolated wave at frequency `n` to the B13 positive-stretching field using

```text
a_n=(n^2-1)/(n^2+1),       b_n=2/(n^2+1).
```

The high wave carries vanishing normalized enstrophy but asymptotically four units of normalized
palinstrophy. Support separation keeps the B13 stretching and fixed low coordinate clean. At the
same cutoff `q=3`, `D<9`, `sigma` has a positive floor, and the kinetic gap has a positive floor.
The exact initial shape jet satisfies

```text
(D_n)_theta/n^2->-8,
(log J_3)_theta/n^2->-84/331.
```

Thus every universal pointwise `q^2` logarithmic-derivative bound fails as resolution increases.
The family consists of actual smooth local Navier--Stokes trajectories, but the theorem controls
only their initial jets. It does not prove persistence of the fast derivative and therefore does
not disprove the integrated temporal Bernstein estimate or P1.

Both hostile reviews re-derived the limit and found no theorem defect. They identified one shared-
oracle weakness in the derivative tests. The final regression now extracts the linear coefficient
of the exact cubic stretching and low-flux polynomials independently, and central-differences the
quadratic dissipation polynomial. The B34 module returns 6 passes; B29--B34 returns 44 passes.
Ruff, formatting, strict mypy, and diff checks are clean. Final hashes are

```text
aa3f536eea62f7c457b7a400e62ae203e49c91c77115fc3876153424fafcc249
c95c6563e4e1b502c6ed9018b63786243057367215768cd0285edb55ed66c49a
```

The direct derivative proof is closed. The unresolved possibility is genuinely integrated: a
large derivative may be harmless if it relaxes without producing a parabolic-width high plateau.
Any next attempt must analyze the exact short-time relaxation profile or find a one-sided
frequency-energy monotonicity that controls its window integral. Nothing here proves regularity.

## 2026-08-26 — Breakthrough 34 integrated replay

The replay was pinned to `849b151b9231962327fb39b0ffdee03b65d8819e`. The manifest has 82 test
modules and 645 collected tests. One pinned-venv pytest process per sorted module ran with 32
concurrent workers, giving

```text
644 passed, 1 expected skip.
```

The skip is the unchanged opt-in size-ten census. Repository Ruff passed; strict mypy passed all
101 tracked Python files; the README and diff audits were empty. The diagnostic format result was
38 historical files that would reformat and 63 already-formatted files. All four finite-support
C++ verifiers rebuilt with C++20, OpenMP, strict warnings, shadow warnings, and warnings as errors.

One process defect was also recorded rather than hidden. A Pydantic scanner run from the repository
root overwrote the pre-existing untracked `pydantic_inventory.json`, after which it was mistakenly
removed as generated output. The exact pre-scan backup was found and restored byte-for-byte. Its
restored SHA-256 is

```text
12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a.
```

The file remains untracked and was not staged. Subsequent verification excluded root-writing
scanners. No tracked theorem or test file was affected.

This replay seals the current frontier, not Navier--Stokes. The sharp spatial estimate is now
integrated, the energy-to-critical-history deficit is explicit, and the easiest pointwise temporal
closure is exactly false. P1, Morrey control, weak stability, and terminal continuation remain
open.

## 2026-08-26 — Breakthrough 35 oriented variation and fast-layer jets

B34's large negative initial derivative was first tested as a possible integrated obstruction.
The decisive scalar observation is directional: a centered reverse-Holder estimate does not need
to charge all temporal motion. It is enough to bound the positive Jordan variation of `log J_q`
over the backward half-window. Exact integration proves

```text
J(theta)^2
 <=exp(2V_+)h^(-1)integral_(theta-h)^theta J^2,
```

so `h=c_0q^(-2)` and `V_+<=V_0` imply P1. The forward endpoint analogue uses negative variation.
This route tolerates arbitrarily large harmless rates when their oriented total variation stays
bounded. It is sufficient, not necessary, and requires a nonvanishing eligible chart.

Several tempting substitutes were ruled out. Finite-cutoff energy has no monotonicity: scaling a
finite Fourier field gives `E_q(cw)'=c^3Phi_q(w)-nu c^2L_q(w)`, and `w->-w` reverses the flux term.
Record highs give no lower dwell time. A symmetric triangular multilayer signal has zero net log
change while its parabolic window mass tends to zero relative to its peak. Only oriented Jordan
variation detects both sides of that spike. No corresponding Navier--Stokes multilayer cascade was
constructed.

The B34 family was then differentiated further using the physical equation
`x_theta=N(x)-Lambda x`. Exact Gaussian-rational Taylor coefficients satisfy

```text
x_(m+1)
 ={sum_(i+j=m)B(x_i,x_j)-Lambda x_m}/(m+1).
```

The first five support counts stabilize at `10,38,130,358,812` for `n>=9`. Writing the physical
centered signal as

```text
log J_3=log T+(1/4)log P-(5/4)log X+log delta_3
```

and collecting the exact leading terms proves

```text
P_n^(k)=672(-2)^k n^(2k)+O(n^(2k-2)),
(log X_n)^(k),(log T_n)^(k),(log delta_(3,n))^(k)=O(n^(2k-2))
```

for `k=1,2,3`. Therefore

```text
n^(-2k)partial_theta^k log J_3(0)
 ->(-84/331,27384/109561,273840/36264691).
```

All three values match

```text
L(s)=(1/4)log[(163+168exp(-2s))/331],       s=n^2theta.
```

This profile predicts a finite drop and a nonzero background, so the B34 family now points toward
a harmless heat layer rather than a P1 counterexample. The prediction is not yet an interval
theorem. The exact missing bridge has two regimes: support-separated Duhamel control through fixed
rescaled time `S`, followed by matching at `S/n^2` and uniform strong stability with positive
`T,delta_3` floors through the remaining fixed `q=3` window. B25 is only a structural analogy;
its uniform `H^(3+sigma)` hypothesis fails on this family.

The first regression used polarization repeatedly and only checked decreasing errors at
`n=6,10,16`. A hostile review correctly rejected that as an executable seal: convergence was slow
and two scaled jets still had the wrong signs there. The repaired oracle uses literal bilinear
Fourier convolution, cross-checks it once against polarization, records the leading palinstrophy
and lower logarithmic groups separately, and checks `n=160,240,400` with tolerances tight enough to
reject wrong signs and coefficients. Runtime fell from about 57 seconds to about 5 seconds.

Three independent reviews found no remaining defect after the endpoint, positivity, sufficiency,
two-regime, direct-bilinear, and leading-ledger repairs. The focused module returns 8 passes and
the B29--B35 adjacent gate returns 52. Final hashes are

```text
6a5181f94b3cb697f2e837e90c61755ecaea0770386029c6a949354cb147109e
e69c26bc571cd26adc6102fc2ef35959362cac12821e1740162bbd965c76194f
```

B35 does not establish the actual profile on a time interval, the one-sided variation bound, P1,
weak stability, continuation, global regularity, or a solution of the Clay problem. The next
attempt must prove or falsify the two-regime modewise Duhamel bridge.

## 2026-08-26 — Breakthrough 35 integrated replay

The theorem checkpoint is `08495d1289ba0ff265d2fabbe7d32071e132c99d`. The manifest now has 83
test modules and 653 collected tests. All modules ran as separate pinned-venv processes with 32-way
concurrency and exited zero:

```text
652 passed, 1 expected skip.
```

The unchanged skip is the opt-in size-ten census. Repository Ruff passed, strict mypy passed all
102 tracked Python files, the strict README audit was empty, and `git diff --check` was clean. The
format diagnostic remained a baseline observation only: 38 tracked Python files would reformat
and 64 were already formatted. The four native support verifiers rebuilt with strict C++20,
OpenMP, warning, shadow, and warnings-as-errors flags.

The pre-existing untracked Pydantic inventory was not scanned or modified. Its SHA-256 remains
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This replay seals B35's
actual scope. It does not turn its finite jets or sufficient scalar lemma into the missing
trajectory estimate.

## 2026-08-26 — Breakthrough 36 closes the B34 family

The B35 target was initially split into a rescaled Duhamel proof and a post-layer stability proof.
The exact norm ledger revealed why both are available for this family:

```text
||w_n-w_0||_(Hdot^1)^2=672/(n^2+1),
sup_n||w_n||_(Hdot^2)^2<1324.
```

Thus the data converge strongly in `H^1` while remaining uniformly bounded in `H^2`. Standard
local `H^2` theory gives a common strong interval and a common bound `M`. The mapping
`N:H^2->H^1` and the one-derivative heat gain yield, at `theta=s/n^2`,

```text
x_n=w_0+b_nexp(-s)e_n+rho_n,
||rho_n||_(Linf_s H^2)
 <=O((1+S)/n^2)+2C_HC_NM^2sqrt(S)/n.
```

Unlike B25, this uses no uniform `H^(3+sigma)` bound. The only `H^4` norm belongs to the fixed
finite-mode base. The high reference remains order one in `H^2`; what converges is the nonlinear
trajectory to that `n`-dependent reference and the physical scalar to a fixed profile.

Complete support separation gives

```text
Xbar=168+168n^2b_n^2exp(-2s),
Pbar=652+168n^4b_n^2exp(-2s),
Tbar=2, Ebar_3=23, Fbar_3=0, deltabar_3=46/Xbar.
```

Uniform local Lipschitz estimates on the common `H^2` ball transfer those values to the actual
trajectories and prove

```text
J_(3,n)(s/n^2)/J_(3,n)(0)
 ->[(163+168exp(-2s))/331]^(1/4)
```

uniformly on every fixed `s` interval. This promotes B35's first three jets to the full nonlinear
value profile.

The decisive bridge takes `S_n=log n`. The Duhamel remainder is then
`O(sqrt(log n)/n)`, while the high pair has `H^2` size `O(1/n)` at
`theta_n=(log n)/n^2`. Therefore `x_n(theta_n)-x_0(theta_n)->0` in `H^2`. The restarted difference
estimate

```text
sup_[theta_n,h]||x_n-x_0||_(H^2)
 <=exp(CM^2h)||x_n(theta_n)-x_0(theta_n)||_(H^2)
```

has no constant that degenerates as `theta_n->0`. It joins the early reference floors to a fixed
positive B13 chart. The finitely many small indices are absorbed by continuity and one final
shrinking of `h`.

This gives uniform positive `J_3,T,delta_3` floors and `D<9` on `[0,h]` for the whole B34 sequence.
With `c_0=9h`, the family satisfies the forward launch-time P1 bound with constant
`(j^*)^2/(c_0j_*^2)`. The alarming B34 derivative is now rigorously identified as a harmless thin
heat layer for this sequence.

Hostile review caught one field-convergence overstatement, the difference between `eta=1` and
B30's general coercive scale, bare versus uniform continuity on an infinite-dimensional ball, a
missing moving-restart constant, and two regression blind spots. All were repaired. The final test
uses an absolute `J^4` value to fix every factor and enstrophy power and a B13 cutoff with exact
`F=-2` to fix the cross-multiplied flux sign. Three re-reviews found no remaining issue. The focused
module returns 11 passes; B29--B36 returns 63. Final hashes are

```text
06b6feefa42d04dbd64609026565febcb6de8cd7c167bf460ef10a4a440421bc
d5423d707029a8bffa96ef8e7fa0ae4d1c8f8e25af7d7231bd196b5c88bd1439
```

B36 is a family-specific smooth closure at fixed `q=3` and `eta=1`. It does not prove a universal
P1, B35's one-sided variation bound, a Galerkin/weak theorem, continuation, global regularity, or
the Clay problem. The next attempt must generalize the mechanism or identify why arbitrary bounded
`H^2` packets cannot be reduced to isolated heat layers.

## 2026-08-26 — Breakthrough 36 integrated replay

The theorem checkpoint is `3b40ff1d7262e13448e013ec19bb100f98265db1`. The manifest contains 84
test modules and 664 collected tests. All modules ran as separate pinned-venv processes with
32-way concurrency and exited zero:

```text
663 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 103
tracked Python files; the strict README and diff audits were empty. The format diagnostic recorded
38 historical files that would reformat and 65 already-formatted files. The seven-, eight-, nine-,
and ten-representative C++ verifiers all rebuilt with C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

No root-writing scanner ran. The pre-existing untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This integrates B36's
family-specific theorem only. General P1, cutoff-uniformity, weak compactness, continuation,
global regularity, and the Clay problem remain open.

## 2026-08-26 — Breakthrough 37 generalizes the local compactness mechanism

B36's exact heat layer suggested a broader question: was isolated support doing the real work, or
was the decisive input simply strong `H^1` convergence inside a bounded `H^2` packet? Three
independent derivations converged on the second answer.

Fix a smooth positive-stretching base `w_*`, an `H^2` cap `M_0`, and `eta>=1`. Uniform `H^2` local
theory gives a common interval and norm bound. For the difference `z=x-x_*`, the correct estimate
is

```text
||N(x)-N(x_*)||_2<=C_M||z||_(H^1),
```

not a bare `H^2 x H^2 -> H^1` estimate. Pairing with `Lambda z`, absorbing the `H^2` difference
term, and applying Gronwall gives uniform `H^1` stability. Interpolation against the common `H^2`
bound gives uniform `H^(3/2)` convergence. The endpoint embedding `H^(1/2)->L^3` then transfers
the vorticity-stretching cubic `T`.

The fixed-cutoff flux is more compact than full palinstrophy:

```text
F_q(u)=(P_qu,N(u))=integral u tensor u : grad P_qu.
```

Finite-rank Bernstein estimates make this locally Lipschitz in `L^2` for each fixed `q`. Full `P`
may not converge, but the packet cap and an `X` floor give `D<=D_*`. The safe order of choices is
therefore:

1. obtain the common local `H^2` interval and `X` floor;
2. form `D_*`;
3. choose `q>=eta sqrt(D_*)` and large enough that the base gap is positive, using
   `E_q->||w_*||_2^2/2` and `F_q->0`;
4. freeze `q`, then shrink time and the `H^1` radius to transfer all strict floors.

This yields `T>0`, `B_q>0`, P2, and two-sided bounds on
`J_q=P^(1/4)X^(-5/4)B_q`. Every contained forward or centered fixed-`q` window then satisfies P1
by comparing its point value with the uniform integral floor. The result applies to every datum in
the capped neighborhood, or to the tail of any strongly `H^1`-convergent, uniformly `H^2`-bounded
sequence. It is not a cutoff-uniform theorem.

A separate search asked whether the positive-stretching hypothesis could be dropped when using
the division-free signal. It produced an exact planar three-pair family. With

```text
p=(0,1,0), k=(n,n,0), ell=(-n,1-n,0), lambda_n=2n^2-2n+1,
```

and the coefficients recorded in the proof, rational convolution gives

```text
X_n=2+8/n^2+2lambda_n^2/n^6,
P_n=18+2lambda_n^3/n^6,
E_q=1, T_n=0, F_q=2(2n-1)/n^5.
```

Thus the family has strong `H^1` convergence and a uniform `H^2` cap, while
`J_q(0)^2>=sqrt(32/27)n^(-8)`. Planarity and the `x`-frequency sublattice are invariant. Splitting
the actual solution into its shear and nonzero-`x` parts gives

```text
||h_n(theta)||_2^2<=8n^(-4)exp(-n^2theta),
|F_q(theta)|<=C_(q,M)n^(-4)exp(-n^2theta),
integral J_q^2<=C_(q,M)n^(-10).
```

The fixed-cutoff forward-P1 ratio therefore diverges at least quadratically. The cutoff can be
chosen large enough for P2 before sending `n` to infinity. What fails is exactly the positive
chart: planar stretching is identically zero. This is a sharp boundary for the new neighborhood
theorem, not a counterexample to B30.

The first hostile review found one genuine proof defect: the original `H^1` stability paragraph
used a product estimate that would leave a nonabsorbable `C M||z||_(H^2)^2` term. The mixed `L^2`
estimate above repaired it, and a fresh review re-derived the absorption and Gronwall argument.
Other reviews narrowed “like `n^2`” to the proved lower bound, separated the scalar
`lambda_n` from the shear symbol, restricted the opening cutoff quantifier to integer `q>=1`, and
required an absolute finite-`n` signal regression. At `n=5`, the exact test now fixes

```text
J_q(0)^4=1768044375/6271155999662664016.
```

All three repaired re-reviews found no remaining blocker. The final module returns 11 passes and
the B29--B37 dependency gate returns 74. Ruff, focused formatting, strict mypy over 104 source
files, and the diff audit are clean. The theorem checkpoint is
`7ad70d4e3d387f214aa1ddb655a858c92dcb875b`; proof and test hashes are

```text
e429db3f40928ca404dbea5ffaab0843cf841c6a67e92cc2307d15191eb20265
e4a302a7813f95d6dcf31d38fef89822050e9b1b5b8db3981c2953f3e5f8758f
```

B37 establishes a robust local P1 packet theorem and its zero-stretching boundary. It does not
control packets with unbounded `H^2`, produce cutoff-uniform constants, pass to weak or terminal
limits, prove continuation, prove global regularity, or solve the Clay problem. The next attempt
must attack one of those exact compactness losses rather than repeat the bounded-packet argument.

## 2026-08-26 — Breakthrough 37 integrated replay

The theorem checkpoint is `7ad70d4e3d387f214aa1ddb655a858c92dcb875b`. The manifest contains 85
test modules and 675 collected tests. Every module ran in its own pinned-venv pytest process under
32-way concurrency and exited zero:

```text
674 passed, 1 expected skip.
```

The skip is the unchanged opt-in size-ten census. Repository Ruff passed; strict mypy passed all
104 tracked Python files; the strict README and diff audits were empty. The format diagnostic
reported the same 38 historical files that would reformat and 66 already-formatted files. The
seven-, eight-, nine-, and ten-representative native verifiers all rebuilt under C++20, OpenMP,
strict warnings, shadow warnings, and warnings as errors.

No root-writing scanner ran, and the unrelated untracked inventory remained byte-for-byte
unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. The integration seals only
B37's bounded local packet theorem and exact planar boundary. Scale-uniform P1, weak compactness,
terminal control, continuation, global regularity, and the Clay problem remain open.

## 2026-08-26 — Breakthrough 38 obstructs the forward endpoint repair

B37 showed that fixed-`q` P1 is robust near a base with a strict positive-stretching margin. The
next search therefore moved deliberately toward the chart boundary and allowed a vertical
component while preserving two-dimensional spatial dependence. An exact three-pair 2D3C family
was found with

```text
p=(0,1,0), k=(n,n,0), ell=(-n,1-n,0),
u_p=(1,0,0),
u_k=n^(-3)(-n,n,n),
u_ell=i n^(-3)(n-1,-n,-n).
```

The complete rational launch ledger is

```text
X=2+12/n^2+2lambda/n^4+2lambda^2/n^6,
P=26+2lambda^2/n^4+2lambda^3/n^6,
E_q=1,
T=2(2n-1)/n^3,
F_q=T/n^2,
delta_q=2/X-1/n^2>47/75.
```

Thus the launch has positive stretching and positive gap, `D<25`, and
`J_q(0)^2>5/(27n^4)`. Exact tests also reconstruct

```text
D=P/X,       Gamma_q=D delta_q,       R_q=T Gamma_q/P,
X R_q=B_q,                         D R_q^4=J_q^4,
```

so there is no hidden amplitude, clock, viscosity, `X`, or `P` factor in the bridge to B30.

The actual dynamics preserve third-coordinate independence and the `x`-frequency lattice `n Z`.
With `L` the `x` average and `h` the nonzero part,

```text
(1/2)d||h||_2^2/dtheta+||grad h||_2^2
 =-integral h_i h_j partial_jL_i.
```

One-dimensional control of `grad L` and the `x` spectral gap give
`||h||_2^2<12n^(-4)exp(-n^2theta)`. The 2D3C stretching cubic has neither a pure-low term nor a
one-high term. The two-high contribution uses

```text
||h||_(H1)^2<=||h||_2||h||_(H2),
```

and the three-high contribution uses

```text
||h||_(H(4/3))^3<=||h||_2||h||_(H2)^2.
```

These estimates give `|T|<=C n^(-2)exp(-n^2theta/2)`. Fixed-cutoff flux is a pure high--high
return and is `O(n^(-4)exp(-n^2theta))`. Hence the division-free signal has squared history
`O(n^(-6))`, two powers smaller than its launch square. The forward ratio diverges at least
quadratically.

The order of choices matters. Uniform local theory and the `H^1` floor give `D<=D_*` on a common
interval. For given `eta,c_0`, choose a single fixed `q` large enough for P2 and the forward window,
then send `n>q` to infinity. The cutoff remains P2-eligible on the whole window.

Scope review prevented an overclaim. B30's P1 is literally centered on a full interior window;
its own text says endpoint and switch windows need a separate one-sided or restarted statement.
This family kills the direct forward launch/starting-epoch repair, not centered P1. It also proves
positive `T,delta_q` only at launch, so it does not kill a stronger endpoint theorem assuming the
full window remains in the positive chart. Finally, `sigma` tends to zero, leaving the uniform
`sigma_0` amplitude theorem untouched.

Three independent reviews found no mathematical blocker after four audit repairs: left/right
endpoint wording was separated, the rational `J^2` consequence was attached to the exact Fourier
ledger, the abstract decay envelope was made to consume that ledger, and the physical B30 mapping
was reconstructed through exact `D,Gamma,R` identities. The final module returns 11 passes;
B29--B38 returns 85; Ruff, focused formatting, strict mypy over 105 source files, and the diff audit
are clean. The theorem checkpoint is `3ade07ba5a8fc1d06fbc3033640eb52ef87ab5d0`; proof and test
hashes are

```text
2a7e0cb31f28125424bb5b5f3bd0cfdbbb22d98c03a844f189aab64a2f434da6
6ab95ef0d4acb75722b02877213c3371596256a5b5e65136f298dacbdc5bc23a
```

B38 is a rigorous actual-trajectory no-go for one natural endpoint strategy. It is not a centered
P1 counterexample, not a uniform-efficiency obstruction, not evidence of blowup, and not a
Navier--Stokes solution. The next attempt must either create an interior centered spike, preserve
the positive chart across a full one-sided window, or prove that one of those structures cannot
occur.

## 2026-08-26 — Breakthrough 38 integrated replay

The theorem checkpoint is `3ade07ba5a8fc1d06fbc3033640eb52ef87ab5d0`. The manifest contains 86
test modules and 686 collected tests. All modules ran as separate pinned-venv processes with
32-way concurrency and exited zero:

```text
685 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 105
tracked Python files; the strict README and diff audits were empty. The format diagnostic reported
38 historical files that would reformat and 67 already-formatted files. The seven-, eight-, nine-,
and ten-representative native verifiers all rebuilt with C++20, OpenMP, strict warnings, shadow
warnings, and warnings as errors.

No root-writing scanner ran. The pre-existing untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This integrates the exact
forward launch obstruction only. Centered P1, full-window chart persistence, weak compactness,
terminal continuation, global regularity, and the Clay problem remain open.

## 2026-08-26 — Breakthrough 39 excludes every compact centered-P1 core

B38 removed the direct launch-endpoint repair but did not touch B30's literal centered interval.
The next attempt therefore asked a more structural question: what must a genuine centered-P1
countersequence lose? The answer is now exact after normalizing the center enstrophy.

For a centered window around `theta_n`, write

```text
c_n=sqrt(X(u_n(theta_n))),
w_n(s)=u_n(theta_n+s)/c_n,
w_s=c_nN(w)-Lambda w,             X(w_n(0))=1.
```

The normalization is a fixed amplitude division, not an equation symmetry. Physical scaling gives
`J_q(u)=cJ_q(w)`, so the complete centered-P1 ratio is invariant. At the normalized center the
correct intrinsic margin is

```text
D_n=P(w_n(0)),
mu_n=J_(q_n)(w_n(0))=D_n^(1/4)B_(q_n)(w_n(0)).
```

Defining `mu` this way matters. It remains meaningful on compact limits with `T=0`; only inside
the chart does the factorization `mu=sigma Gamma_q` apply.

Suppose `q_n<=Q`, `c_n<=C`, `D_n<=D_bar`, and `mu_n>=mu_0>0`. Unit enstrophy and the zero-mean
spectral gap give

```text
D_n<=||w_n(0)||_(H2)^2<=D_n+3.
```

The centers are therefore precompact in `H1`. The first proof draft silently held the coefficient
`c` fixed while extracting a subsequence. Hostile review caught the gap. For `0<=c,d<=C` and
fields in a common `H2` ball, the repaired estimate is

```text
cN(f)-dN(g)=c[N(f)-N(g)]+(c-d)N(g),
||cN(f)-dN(g)||_2<=C_(C,M)||f-g||_(H1)+C_M|c-d|.
```

The difference equation and the integrable heat kernel yield joint `H1` stability in both initial
data and coefficient, including `c_n->0`. Interpolation with the common `H2` cap gives uniform
`H3/2` stability. This transfers the vorticity-stretching cubic. Bounded `q_n` supplies only
finitely many lattice projectors, so fixed-cutoff low energy and flux transfer by finite-rank
Bernstein estimates without asserting any cutoff-uniform constant.

The center signal floor consequently persists for one common forward time. If `j_-` is the dwell
floor, `j_+` the center ceiling, and

```text
ell=min{h,c_0/Q^2},       C_P1=j_+^2/(ell j_-^2),
```

then `[0,ell]` lies inside every right half-window. Its signal mass proves centered P1 with
`C_P1`; the argument never evolves backward from the center.

The contrapositive is the useful frontier. Any centered countersequence in the positive signal
component must have

```text
q_n+c_n+D_n+mu_n^(-1)->infinity.
```

With full-window P2 and a common center kinetic-energy ceiling,

```text
D_n<=(q_n/eta)^2,       c_n^2=X_n<=2K_0D_n,
```

so the only alternatives are `q_n->infinity` along every margin-bounded subsequence or
`mu_n->0` along every cutoff-bounded subsequence. For the minimal dyadic selector,
`eta sqrt(D_n)<=q_n<2eta sqrt(D_n)`, so the ultraviolet alternative is precisely loss of normalized
`H2` compactness. A nonminimal selector can diverge by over-resolution and must be kept separate.

The B38 exact family realizes only the forward form of the margin channel:

```text
D_n->25,                     Gamma_n->25,
n^2sigma_n->2/(5sqrt(10)),   n^2mu_n->sqrt(10).
```

This proves that the other compact-core bounds do not manufacture a positive `mu` floor. It does
not prove that the centered theorem fails without the floor, because B38 is not centered. The first
draft incorrectly said the hypothesis could not be removed; all three reviewers required the
narrower statement.

The executable repair added exact nonlinear coefficient algebra, separate rejection cases for the
energy and P2 inequalities, a genuinely off-grid dyadic selector case, predecessor minimality, and
a compact-window ledger. The latter verifies at both `q=1` and `q=Q=8` that

```text
ell=min(1/20,2/8^2)=1/32,       C_P1=1152,
```

and rejects both a `max` substitution and the wrong linear-in-`Q` window. Three final hostile
reviews report no actionable finding. The final-hash spot check also confirms the intrinsic
`mu` wording. The focused file passes 17 tests and the B29--B39 dependency gate passes 102. Ruff,
focused formatting, strict mypy over 106 Python files, and the diff audit are clean. The theorem
checkpoint is `8b2e982a2c95921be5768cce27b1477ac0641cc1`; final proof and test hashes are

```text
ca9ae56ec377caa47116bf0942a9a50e0fdef69179fe85985c4a6a4a3b4bc4e1
eb84f864b38b2576a671037cfe5973a292d3300856fb7b3bf907241adba01867
```

B39 does not establish centered P1. It proves that a countersequence cannot hide inside a bounded
normalized packet with positive intrinsic margin. The next useful attempt must directly analyze
the two remaining exits: ultraviolet loss as `q,D->infinity`, or collapse of `J_q` at the center.
Weak compactness, critical Morrey control, terminal continuation, global regularity, and the Clay
problem remain open.

## 2026-08-26 — Breakthrough 39 integrated replay

The theorem checkpoint is `8b2e982a2c95921be5768cce27b1477ac0641cc1`. The manifest contains 87
test modules and 703 collected tests. All modules ran as separate pinned-venv processes under
32-way concurrency and exited zero:

```text
702 passed, 1 expected skip.
```

The skip is still the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 106
tracked Python files; the strict README audit and diff audit were empty. The format diagnostic
reported the unchanged 38 historical files that would reformat and 68 already-formatted files.
The seven-, eight-, nine-, and ten-representative native verifiers all rebuilt with C++20, OpenMP,
strict warnings, shadow warnings, and warnings as errors.

No root-writing scanner ran. The unrelated untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This integrates only the
compact-core exclusion and its exact scope. It does not close the ultraviolet or margin-collapse
branches, prove centered P1, continue a terminal strong solution, or solve Navier--Stokes.

## 2026-08-26 — Breakthrough 40 identifies the critical nonlinear coefficient

B39 forced every positive-margin centered countersequence out of normalized `H2` compactness but
left the cutoff-dependent constants untouched. The decisive next move was to expand space while
rescaling the cutoff to one. This avoids guessing at a weak limit and exposes the exact coefficient
that a uniform residence theorem must control.

Start from the B39 center normalization

```text
w_s=cN(w)-Lambda w,       X(w(0))=1,
```

and define on the expanding torus

```text
tau=q^2s,       V(y,tau)=q^(-1/2)w(y/q,tau/q^2),
alpha=c/sqrt(q).
```

The pairing must remain `(2pi)^(-3) integral dy`; dividing by the expanding volume would change
every norm and hide the critical balance. With this fixed density, direct differentiation gives

```text
V_tau=alpha N(V)-Lambda V,
X_V=X_w,       P_V=q^(-2)P_w,       T_V=q^(-3/2)T_w,
E_1=q^2E_q,    F_1=q^(1/2)F_q,      L_1=L_q.
```

The division-free bracket gains `sqrt(q)` and the palinstrophy quarter power loses it. Hence
`mathcal J_1=J_q`, and the time Jacobian proves exact invariance of the full centered-P1 ratio on
`[-c_0,c_0]`.

Minimal dyadic selection puts `d=P_V(0)=D/q^2` in one compact positive shell. The center floors
`sigma>=sigma_0` and `Gamma_q>=gamma` therefore give uniform positive floors for stretching and
the division-free bracket. If `alpha<=A`, homogeneous Sobolev and Agmon estimates on the expanding
tori have constants independent of `q`. Uniform `Hdot2` local theory and heat smoothing give

```text
||V(tau)-V(0)||_(Hdot1)<=C_A tau^(1/2),
||V(tau)-V(0)||_(Hdot(3/2))<=C_A tau^(1/4).
```

The second estimate transfers the stretching cubic. The critical inequality
`|T|<=C X^(3/4)P^(3/4)` then converts the stretching floor into a palinstrophy floor.

The subtle point is low energy. `E_1` may scale like the volume and has no useful common upper
bound. The high-pass tail identity nevertheless gives a uniform unit-cutoff flux bound and an
`Hdot1` Lipschitz estimate. Moreover

```text
(E_1)_tau=alpha F_1-L_1
```

has a uniform right side. With `A_V=2T/X`, `B=A_VE_1-F_1`, and
`r=A_V(tau)/A_V(0)`, the exact identity

```text
B(tau)=rB(0)+(r-1)F_1(0)
       +A_V(tau)[E_1(tau)-E_1(0)]-[F_1(tau)-F_1(0)]
```

removes `E_1(0)` completely. This was the hardest audit point. All three reviewers independently
checked that the relative `A_V` error multiplies `B(0)+F_1(0)`, not an uncontrolled energy.
Shrinking one common right-half interval therefore gives `mathcal J_1(tau)>=kappa mathcal J_1(0)`
and centered P1.

The contrapositive is exact. Every minimal-bank countersequence with uniform positive
`sigma,Gamma_q` floors must satisfy

```text
c_n/sqrt(q_n)->infinity.
```

This includes bounded-cutoff physical-amplitude escape and the normalized ultraviolet branch.
An actual unit-enstrophy trajectory whose equation already has coefficient one lies safely in
`alpha=q^(-1/2)`. For arbitrary center-normalized physical trajectories, however, the energy
ceiling gives only

```text
alpha_n^2<=2K_0q_n/eta^2,
```

which still diverges. No ray-invariant B29 shape quantity controls this coefficient.

The parallel hostile construction search explains what may live beyond the theorem. A fixed
self-similar launch profile cannot fail centered P1 by acceleration alone: fitting the window
forces the `q^2` prefactor to cancel its inverse time scale. The exact causal chain

```text
a_0'=-K^2a_0,
a_j'=-K^2a_j+K^2a_(j-1),
a_d(t)=exp(-K^2t)(K^2t)^d/d!
```

has a different geometry. Its peak occurs `d` local widths after launch. At
`q_d^2=c_0K^2/d`, its centered ratio is bounded below by

```text
exp(-2d)2^(2d+1)d^(2d+1)/[c_0(2d)!]
 ~sqrt(d)/(c_0sqrt(pi)).
```

This is the first exact scalar mechanism in the program that truly beats the centered parabolic
prefactor. It is not Navier--Stokes. The proposed Fourier realization uses an exact one-shell 2D
Euler base and a passive high-frequency word chain, but Hermitian base modes act simultaneously.
Shorter off-chain convolution words may reach the terminal signal and destroy the `d`-jet delay.
That shortcut question is now a finite exact search at depths three, four, and five.

Three hostile reviews found no defect in the PDE theorem after repairs. The initial draft needed a
uniform, not pointwise, fixed-profile convergence hypothesis; an exact `g_n` finite-sequence ratio;
the standalone mean-zero assumption; and narrower wording that leaves profile narrowing open. The
tests now reconstruct the causal recurrence and exponential moments, verify the peak window and
full-history lower-bound direction, exercise the large-energy bracket algebra at growing energies,
and reject wrong scaling powers, nonminimal selectors, inconsistent margins, windows, and masses.
The final module passes 22 tests; B29--B40 passes 124; Ruff, focused formatting, strict mypy over
107 Python files, and the diff audit are clean. The theorem checkpoint is
`cf8ac4cbbfbb8beb864b69486e20b81408036b69`; final hashes are

```text
e586a57180bb75d339ff2336152943e076bf857cd288484ba1307f5ede54c52a
fbc3cd5e9abc37ed284d4ca7db00b367482b124eb91b577e20424317bde68d5e
```

B40 is a real cutoff-uniform theorem and a new necessary condition. It does not control the
supercritical coefficient, realize the scalar chain in Navier--Stokes, prove the critical Morrey
record, cross a terminal time, establish global regularity, or solve the Clay problem.

## 2026-08-26 — Breakthrough 40 integrated replay

The theorem checkpoint is `cf8ac4cbbfbb8beb864b69486e20b81408036b69`. The manifest contains 88
test modules and 725 collected tests. All modules ran in separate pinned-venv processes under
32-way concurrency and exited zero:

```text
724 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 107
tracked Python files; the strict README and diff audits were empty. The format diagnostic reported
the unchanged 38 historical files that would reformat and 69 already-formatted files. The seven-,
eight-, nine-, and ten-representative native verifiers all rebuilt with C++20, OpenMP, strict
warnings, shadow warnings, and warnings as errors.

No root-writing scanner ran. The unrelated untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This integrates only the
bounded-`alpha` residence theorem and exact scalar frontier. The supercritical coefficient and an
actual growing-depth Fourier chain remain open.

## 2026-08-26 — Breakthrough 41 separates Cayley depth from Hermitian leakage

B40's abstract scalar chain had the right temporal delay but no Navier--Stokes embedding. The
direct realization used a one-shell horizontal 2D Euler field as a heat-decaying exact base and a
single vertical scalar pair as the seed. The first step was deliberately spatial: use the rational
rotation

```text
rho=(24+7i)/25,
k_j=25^(d-j)(24+7i)^j,       p_j=k_j-k_(j-1).
```

For `d=3,4,5`, exact breadth-first search in the complete signed Cayley graph gives target distance
`d`, terminal shortest-path count `d!`, and sphere censuses

```text
d=3: 6,18,38
d=4: 8,32,88,192
d=5: 10,50,170,450,1002.
```

The minimal polynomial `25x^2-48x+25` and Gauss's lemma prove there is no nonzero generator
relation with coefficient `l1` norm at most ten. All high vertices and all generators lie on their
respective exact shells, and only the prescribed generator ordering stays on the high shell at
every intermediate step. Thus no spatial shortcut invalidates the candidate at these depths.

The dynamical calculation gives a stronger class-wide obstruction. At unit viscosity, set

```text
A(t)=-v(t) dot grad,       H=-Delta,
b_0=a exp(i k dot x)+conjugate(a)exp(-i k dot x),   |k|=R>r.
```

The exact 2D3C solution has `v(t)=exp(-r^2t)v(0)` and passive vertical scalar `b`. Launch
stretching is zero because `b_0` is one `H` eigenfunction shell. Differentiating the actual
Navier--Stokes trajectory gives

```text
T_b'(0)=(A_0b_0,(H-R^2)A_0b_0)
       =4r^2|a|^2 sum_(p in P_+)|v_p dot k|^2.
```

The strict `R>r` separation removes cross-seed child collisions, so Parseval diagonalizes the
sum. For each real base pair, the `k+p` and `k-p` defects sum to `2r^2`; the `-k` seed duplicates
the contribution. No phase can cancel the resulting positive squares. If `k+p` is the desired
equal-shell edge, its defect is zero but the compulsory `k-p` edge has defect `2r^2` and the same
coupling. Killing the latter kills the former.

For a clean sharp cutoff containing the base and excluding the seed and every first child, the
projected scalar identity gives `F_q(0)=F_q'(0)=0`. Consequently

```text
B_q'(0)=2E_qT_b'/X>0,
J_q'(0)=2E_qP^(1/4)X^(-9/4)T_b'>0.
```

The full B30 observable starts at order one even though the intended terminal scalar coefficient
can start at order `d`. One exact repository-engine packet freezes

```text
E_q=4, X=138, P=7474, T_b'=976, B_q'=3904/69,
(J_q')^4=54255322731118592/35452087835576229.
```

Independent rational complex phases produce the same derivative. This is a reconstruction through
the exact Fourier nonlinearity and viscous direction, not a numerical simulation.

Three hostile reviews found no theorem defect after repairs. Their findings strengthened the
record: unit viscosity, the time-dependent transport operator, the scalar flux product rule, and
the launch-only cutoff scope are explicit; the relation theorem uses net signed multiplicities;
complex phases, every shell identity, every short relation, the unique shell-preserving order, and
the literal signal factors are executable. The focused module passes 22 tests and the B29--B41
gate passes 146. The theorem checkpoint is `f8c073be40ac9797e687e0642d0f2ac7bee762bb`; final hashes
are

```text
9abc3821d614db6507e7403bc77cff543ad76ca6b6deff6b2a0b7ef8f57738d2
821a55450550d6ffdcf8844ea779372f3844957e7db8b135a5902a5334124849
```

B41 closes the single-seed one-shell passive realization, not the general growing-depth idea. The
next attempt must solve the multi-seed dark-state equations or prove they have only transport-free
solutions, and in parallel identify whether a genuinely 3D helical base escapes the positive-
square launch mechanism. No centered-P1 theorem, counterexample, continuation result, global
regularity theorem, or Clay solution follows.

## 2026-08-26 — Breakthrough 41 integrated replay

The theorem checkpoint is `f8c073be40ac9797e687e0642d0f2ac7bee762bb`. The manifest contains 89
test modules and 747 collected tests. All modules ran as separate pinned-venv processes under
32-way concurrency and exited zero:

```text
746 passed, 1 expected skip.
```

The skip remains the opt-in size-ten census. Repository Ruff passed; strict mypy passed all 108
tracked Python files; the diff audit was clean. The format diagnostic preserved the unchanged 38
historical files and reported 70 already-formatted files. The seven-, eight-, nine-, and ten-
representative native verifiers all rebuilt with C++20, OpenMP, strict warnings, shadow warnings,
and warnings as errors.

No root-writing scanner ran. The unrelated untracked `pydantic_inventory.json` remains
byte-for-byte unchanged at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`. This integrates only the
single-seed Hermitian obstruction. Finite multi-seed cancellation, 3D helical transport, the
supercritical B40 coefficient, centered P1, and the Morrey-to-continuation bridge remain open.

## 2026-08-26 — Breakthrough 42 classifies strict dark states and resolves one balanced sector

### Why this attempt changed direction

B41 showed that one real high-shell scalar seed cannot hide the first stretching jet: Hermitian
reality supplies the conjugate base edge, and the two radial defects add to a positive square.
The only plausible one-shell passive escape was therefore collective cancellation among multiple
scalar seeds. That split into two mathematically different questions:

1. can every off-shell first child cancel exactly while some same-shell transport survives; and
2. can positive and negative radial defects balance in the signed first-jet form even though
   individual off-shell children remain?

Treating these as the same nullspace problem would have missed the surviving branch.

### Universal strict-dark classification

Let `P=-P` be the actual finite support of a nonconstant real 2D base on `|p|=r`, let `S_0=-S_0`
be an ambient scalar support on `|k|=R`, with `0<r<R`, and let

```text
A=-grad^perp psi dot grad.
```

Let `M_rad` retain the Fourier coefficients of `Ab` at output modes whose radii differ from `R`.
The exact theorem is

```text
ker M_rad=ker(A restricted to S_0).
```

The proof must be applied to the actual support of a kernel vector, not blindly to the ambient
set. Expose the Minkowski sum `P+supp b` using an active scalar vertex `k_0`. Its scalar face is
the singleton `k_0`; every maximizing base vertex gives a uniquely represented outward child.
Strict darkness makes the corresponding determinant vanish, so the maximizing base direction is
parallel to `k_0`. Repeating at every active scalar direction forces every such direction to be a
base direction. If the base has a second nonparallel pair, choose an angular neighbor `p_1` of
`p_0=(r/R)k_0`. The only possible collision on the chord face would require

```text
k_1+p_0=k_0+p_1
 iff (R/r-1)(p_1-p_0)=0,
```

which is impossible. A unique nonzero outward child remains. Hence a base with two nonparallel
Hermitian pairs has injective `M_rad`. For a one-pair shear, the kernel is exactly the scalar modes
parallel to the shear direction, and those modes satisfy `Ab=0`. The stronger map retaining every
output outside the literal scalar support has the same transport-free kernel conclusion.

Exact matrix regressions pin the degenerate boundaries. At `r^2=1,R^2=25`, the axis-cross base
has rank `12/12`; the shear has rank `10/12`, with exactly its two parallel scalar modes in the
kernel. The diagonal-cross base at `r^2=2` has rank `12/12`. One constructed child collision
cancels a row but leaves the complete map rank `4/4`. A separate on-shell child outside the
literal support is retained with exact coefficient seven.

### Signed balance survives strict darkness

The stretching derivative is the signed form

```text
Q_v(b)=T_b'(0)
      =sum_m (|m|^2-R^2)|hat(A_0b)(m)|^2.
```

It can vanish without any off-shell child vanishing. Use the `r^2=10` real base

```text
hat v(-3,-1)=(1,-3),       hat v(-3,1)=(-1,-3),
```

and conjugates. On the five real `R^2=65` representative amplitudes `(x,y,a,b,c)` at

```text
(-8,-1), (-8,1), (-7,-4), (-4,-7), (-1,-8),
```

the exact form is

```text
Q=5840x^2-23104xy+5840y^2
  +15440a^2+36560b^2+46160c^2.
```

The rational point `(35,35,5,7,16)` lies on `Q=0` and has nonzero same-shell transport

```text
hat(A_0b)(-4,-7)=-400i,
hat(A_0b)(-1,-8)=-175i,
```

plus conjugates. Holding `(x,y,a)=(35,35,5)` gives the exact ellipse

```text
36560b^2+46160c^2=13608400.
```

The rational parametrization

```text
d(t)=-(6398+18464t)/(457+577t^2),
b(t)=7+d(t),       c(t)=16+t d(t)
```

produces a positive-dimensional family. Its same-shell coefficients are `-25ic,-25ib` and their
conjugates, and the ellipse prevents both from vanishing. This is not an isolated arithmetic
coincidence. The graph is nevertheless only two coupled two-cycles, not a growing-depth chain.

### The complete real sector exits at second order

Direct differentiation of the actual unit-viscosity 2D3C Navier--Stokes solution gives the exact
second-jet form

```text
K=-3026144x^2+8377984xy-3026144y^2
  -6551264a^2-12887264b^2-15122144c^2.
```

Writing `u=x+y,z=x-y` and eliminating `u^2` with `Q=0` gives

```text
K|_(Q=0)
 =-[218631296z^2+405550976a^2
     +647881856b^2+681262976c^2]/119<0
```

for every nonzero scalar vector on this entire real cone. At the integer witness,

```text
T(0)=T'(0)=0,       T''(0)=-1817548800.
```

Thus this whole exact balance sector bends immediately toward negative stretching. This is a
sector theorem, not a theorem for all finite one-shell signed-balance packets.

### Clean cutoff and full-signal reconstruction

Scale the passive scalar by `lambda=1/100`. The amplitudes become

```text
(7/20,7/20,1/20,7/100,4/25).
```

At `q=4`, exact launch data are

```text
E_q=20,
X=21807/50,       P=63491/10,
D=P/X=317455/21807<16=q^2.
```

The radial observation is clean at launch and satisfies the strict `eta=1` P2 inequality, which
persists on a short forward interval by continuity. Exact signal differentiation yields

```text
F_q(0)=F_q'(0)=F_q''(0)=0,
T''(0)=-4543872/25,
B_q''(0)=-121169920/7269,

(J_q''(0))^4
 =427702189670707161026498375188480000000000000
  /13768235737815814259062124808626146047,
J_q''(0)<0.
```

The general identity `F_q'(0)=||P_qA_0b||_2^2` holds for every cutoff below the scalar shell.
The packet therefore cancels the first full-signal jet and passes `eta=1` P2, but it launches with
zero chart margins and then moves into `T<0,J_q<0`. It is not a centered-P1 counterexample. The
unscaled inward-cutoff derivatives `911370` at `q=8` and `-822220` at `q=9` rule out a trivial
cutoff repair.

### Review, replay, and exact boundary

Three independent hostile reviews reconstructed the convex-support proof, shear kernel, collision
regressions, `Q` and `K`, rational family, full projected Navier--Stokes jets, scaling, P2
constants, flux derivatives, and signal powers. Repairs clarified ambient versus actual support,
the literal-support map, the nonzero-vector qualifier, `eta=1`, launch-only cleanliness,
forward-time scope, and family multiplicity. Every final review was clean.

The focused module reports `17 passed`; B29--B42 reports `163 passed`. The theorem checkpoint is
`6abd69d0386d1e6d0435b7333b73e695801aaa20`; final artifact hashes are

```text
4f5e0f3193d4415139238791e02bbd14c0735e3f04e3e2f0d14efea02fdd67da  proof
da88dd6141299b94606a6ba77fdf4868b2b2ad46a5e58114b77022a2bbf5cc5d  test
```

The full isolated-module replay contains 90 modules and 764 tests: 763 passed and one expected
skip. Ruff passed; strict mypy passed all 109 tracked Python files; `git diff --check` passed; the
format diagnostic preserved the exact 38-file historical baseline and found 71 already-formatted
files. The four native seven-, eight-, nine-, and ten-representative verifiers rebuilt under
C++20/OpenMP with all warning gates enabled. The unrelated Pydantic inventory remains unchanged
at SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B42 closes strict finite dark states for real 2D bases on one lower shell transporting finite
Hermitian scalar data on one higher shell, and proves a sharp second-jet obstruction on one
nontrivial balanced sector. It does not classify all signed balance cones, produce growing
transport depth, establish positive chart margins, prove centered P1, obtain the critical Morrey
record, continue a terminal strong solution, prove global regularity, or solve the Clay problem.

## 2026-08-27 — Breakthrough 43 uses phase and base amplitude to turn the second jet positive

### The failed universal conjecture exposed the right term

B42 left two possibilities: another balanced sector might have a nonnegative second jet, or every
transporting point of every signed isotropic cone might bend negative. The real five-amplitude
B42 sector suggested the second possibility because its exact restriction was a negative sum of
squares. Expanding the operator algebra before launching a support census showed that this sign
was not structural.

Let `H=-Delta`, let `A=-v(0) dot grad` for a real 2D base on `|p|=r`, and let the vertical scalar
satisfy `Hb=R^2b`. Since the one-shell horizontal flow is the exact heat-decaying Euler state,

```text
A_t(0)=-r^2A,       A_tt(0)=r^4A,
b_t=Ab-Hb.
```

With

```text
a=Ab,       g=(H-R^2)a,       Q=(a,g)=T_b'(0),
```

directly differentiating `T_b=(Hb,A(t)b)` twice gives

```text
T_b''(0)=3(g,A^2b)-||g||_2^2-(3r^2+4R^2)Q.               (B43.J1)
```

The derivation retains both derivatives of the time-dependent transport. At `Q=0`, the formula
reduces to a signed cubic return minus a nonnegative radial-defect cost. If the normalized cubic
return is nonzero, reversing the base chooses its sign and increasing the base amplitude makes
the cubic term dominate. The B42 real sector had killed this return; it did not reveal a universal
negative theorem.

### A one-phase exact escape

Keep the B42 base and scalar supports on `r^2=10,R^2=65`. Use the normalized base representatives

```text
(-3,-1,0):(1,-3,0),       (-3,1,0):(-1,-3,0),
```

and conjugates. Use the scalar representatives

```text
(-8,-1):35,  (-8,1):35,  (-7,-4):5,  (-4,-7):7,  (-1,-8):-16i,
```

again imposing Hermitian conjugacy. The opposite last coefficient is `+16i`; using `-16i` at both
modes would not define a real field.

For the normalized base operator `A_0`, exact convolution returns

```text
Q=0,
N=||(H-65)A_0b||_2^2=1817548800,
C=3((H-65)A_0b,A_0^2b)=30191616.                          (B43.J2)
```

For base strength `rho`, (B43.J1) becomes

```text
T_b''(0)=rho^2(rho C-N).
```

The exact reduced threshold is

```text
N/C=295825/4914=60.2004477004...,
```

so `rho=61` is the minimal positive integer for this fixed packet. The unscaled scalar then has

```text
T_b(0)=T_b'(0)=0,       T_b''(0)=89824106496>0.            (B43.J3)
```

This is an exact counterexample to the proposed all-phase implication

```text
Q=0 and Ab!=0  implies  T_b''<0.
```

It does not contradict B42's negative theorem, whose amplitude sector was entirely real.

The same-shell output is nonzero:

```text
(-4,-7):-24400,       (-1,-8):-10675i,
( 1, 8): 10675i,      ( 4, 7):-24400.
```

The complete same-shell graph contains only the two reciprocal edges and their Hermitian copy.
Its underlying simple-path depth is one, so the result does not solve the causal-depth problem.

### Clean scaled signal and punctured positive chart

Scale the scalar by `lambda=1/100` and take `q=4`. Exact full-field reconstruction gives

```text
E_4=74420,
X=74421807/50,
P=148863491/10,
D=744317455/74421807<16,

T=T'=0,       T''=5614006656/625,
F_4=F_4'=F_4''=0.                                          (B43.J4)
```

The first-child squared radii are exactly

```text
{25,29,37,41,53,65,85,97,109,113,125}.
```

Thus the cutoff contains the base and excludes the scalar seeds and first children at launch. The
strict `eta=1` P2 inequality persists on a short forward interval by continuity, but cleanliness
itself is only a launch statement and no arbitrary `eta` is claimed.

For

```text
B_4=2TE_4/X-F_4,       J_4=P^(1/4)X^(-5/4)B_4,
```

the exact next jets are

```text
B_4''=111411833423872/124036345>0,

(J_4'')^4
 =1146788920388385535944472660559583301736130784673539690683223244800000
  /864603277483302316578471459697063449940982155839637913465092367746047,
J_4''>0.                                                    (B43.J5)
```

The leading expansions are

```text
T(t)=(2807003328/625)t^2+O(t^3),
B_4(t)=(55705916711936/124036345)t^2+O(t^3).
```

Therefore `T,B_4,J_4` are positive for all sufficiently small positive time. On this punctured
interval,

```text
delta_4 -> 7442000/74421807,
Gamma_4=D delta_4 -> 5539210500110000/5538605357145249>0.  (B43.J6)
```

Every compact subinterval strictly inside that local positive region consequently has positive
packet-dependent floors. At launch itself, `sigma=T/(XP)^(3/4)=0` and the quotient definitions are
undefined. Local smoothness supplies no universal lower bound on the interval length relative to a
prescribed `c_0q^(-2)`, so this is not a centered-P1 theorem or counterexample.

### Independent reconstruction, repairs, and replay

The discovery first rotated the last scalar amplitude by `-i`, which left the exact first-jet form
balanced but made the mixed return positive. An independent derivation then obtained (B43.J1)
without using the repository engine. Two hostile reviews separately replayed the full field and
checked every Hermitian sign, scaling power, P2 constant, Taylor coefficient, gap limit, graph
edge, and scope boundary. One low review finding added a literal assertion that the stated reduced
threshold equals `N/C`; the final reviews sealed the repair.

The theorem checkpoint is `be1509ca1f0e5bdc01e961fb2d8d5a0ce72330f8`. Artifact hashes are

```text
bf188a34f3159ce0912b2bb5c6e8a6d3925593b18a410d62f712a664d39c3adf  proof
f1b0c788c6c829b56c74963cef43dcb567b3ba4acfb55ddc2b1f46f80714b6b8  test
```

Focused B43 returns nine passes; B42--B43 returns 26; B29--B43 returns 172. The full isolated replay
contains 91 modules and 773 tests: 772 passed and one expected opt-in census skip. Repository Ruff
passed; strict mypy passed all 110 tracked Python files; the diff check passed. The format
diagnostic preserved the exact 38-file historical baseline and found 72 already-formatted files.
All four seven-, eight-, nine-, and ten-representative native verifiers rebuilt under C++20/OpenMP
with strict warnings, shadow warnings, and warnings as errors.

A development scanner accidentally overwrote the unrelated untracked `pydantic_inventory.json`.
The checksum caught the mutation immediately; the file was restored byte-for-byte from the exact
preserved backup and finishes at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

## 2026-08-27 — Breakthroughs 59--64 replace scalar loss by exact dual geometry

### B59: partition time before changing the estimate

Replacing B58's long bridge by eight exact rational slabs retains `X`, `P`, `T`, `G`, `H_gamma`,
and P2 at both cutoffs through `55e-9`. The adjacent `[55e-9,56e-9]` slab loses only high-cutoff
`T`. This fixed the discipline for the next attempts: each improvement must absorb the prior
rejected slab, extend contiguously, and reconstruct all six signs at the new rejection.

B59 is commit `31b2ef3`; proof/test hashes are
`250dcbcb2fae58052316db13d4234c6fb805375c1148bf8d7cb5d08d6991d2ac` and
`9d523d0e3be40b1ff113b34364d97e816ce61c5779a03bab9d52d2acde2faf9b`.

### B60--B61: exploit the tail norm by Hilbert duality

B60 replaces the global Wiener stretching estimate by the exact direct-`L2` covector of
`DS(c_0)`. Its strict adapted-norm ceiling is

```text
K_0=7,099,878,220,263,                                    (B60.J1)
```

and its transfer is

```text
L^3K_0Y+L^6C_lat(6A_0ZY+3Z^2Y+3(A_0+Z)Y^2+Y^3).          (B60.J2)
```

This closes through `1e-7`; B61's adaptive replay then extends the common window to
`[2e-9,331e-9]`. The next slab loses only high-cutoff `G/H_gamma`. B60 is commit `dbb417c`, with
proof/test hashes `ca02b1d62e14f53eada30a24c9715e33ebfdd69e8814b4015ce2fefb0a0cf83d` and
`5b28fd6d82a9fe758ed475484d89c28994deb606c0987536b93c7524f1f47e62`. B61 is `a46dc54`, with
hashes `b8adf55ed02008bcf716f7cbae4cf918e1e5503542790a2fb2a73990caeada43` and
`e6f384181e4173b086f08483107176494e4463977fa3b83835824a35dabf90e0`.

### B62: give the cutoff flux its own dual covector

For `Phi_q(v)=<P_qv,P_qN(v)>_L2`, B62 constructs an exact derivative covector at each sharp cutoff,
freezing `|k|^2<=q^2`. The high and low ceilings are `840,547` and `5,271,167`. Eight slabs extend
the theorem through `527.775e-9`; the next picosecond loses only `T`. B62 is commit `5621246`, with
proof/test hashes `840ea924ef50a633837e4fa1481068114fceaaacbfc97d8a3af388ca55078994` and
`44c7684bd444343c56b591eda6230c44d32bdf22c32e959f21f1f0dcd27c70d5`.

### B63: retain the first temporal variation of stretching

B63 constructs the direct-`L2` covector representing `D^2S(c_0)[c_1,e]`. It has 9,634 modes,
digest `a1ecf9e457bed3c74ead028eeb3ec457cf42e8a5a9c852c91e5f7b1dd4ceadd8`, and strict ceiling

```text
K_1=2,399,724,417,342,327.                                (B63.J1)
```

The refined transfer

```text
L^3(K_0+sK_1)Y
 +L^6C_lat(6A_0Z_ge2Y+3Z^2Y+3(A_0+Z)Y^2+Y^3)             (B63.J2)
```

extends the common interval through `2.147184e-6`; only `T` fails on the next picosecond. B63 is
commit `1fe2040`, with proof/test hashes `3ae3ca456b62e1e4f05c1a9fbb57d1ef18c0ab7f0446e55cf8a6634b90241b72`
and `9c391384890758bae49a419e0eed5da63f46723a733db41f57102b87847b9203`.

An exact fifth/sixth-order Duhamel scout is important negative evidence. Its favorable exact sixth
contraction is negligible, while its scalar Wiener majorants are worse than B63. Higher scalar
order loses the residual's direction and phase; a useful Duhamel refinement needs a vector residual
or an adjoint-directional certificate.

### B64: extract the second stretching-gradient coefficient

For `p_4(s)=c_0+sc_1+s^2c_2+...`, B64 extracts

```text
g_2[e]=D^2S(c_0)[c_2,e]+DS(c_1)[e].                       (B64.J1)
```

A micro-prepass that divided by `|k|^2` was rejected because it represented the wrong Riesz
geometry. The corrected exhaustive direct-`L2` contraction covers 329,032 mixed pairs and 216,811
unordered self pairs, proves all 373 zero-output records sum to zero, and yields 76,722 signed modes
with digest

```text
091cc687022fdcb49773e4ed8427cf834006596596cb55382ab933dbb27a2f07. (B64.J2)
```

The exact adapted norm has digest
`055c1a55fb3a8a4b23b35f8fbf05fb6d8ef80bdd53921701967afcbbc51f468c` and strict ceiling

```text
K_2=1,204,482,949,799,544,753.                            (B64.J3)
```

Validation includes a coefficientwise small witness, 24 exact large-field actions, a 191-task
replay, an independent serial contraction, and an independent 257-partition replay. The promoted
remainder and transfer are

```text
R_2=6A_0Z_ge3Y+6z_1Z_ge2Y+3Z_ge2^2Y+3(A_0+Z)Y^2+Y^3,
epsilon_T=L^3(K_0+sK_1+s^2K_2)Y+L^6C_latR_2.              (B64.J4)
```

Eight exact slabs extend the common window to `[2e-9,2.158282e-6]`. The final high-cutoff
`H_gamma` lower is `2.86218231742509424e57`. On the rejected next picosecond, only high `H_gamma`
straddles zero; high `X/P/T/G/P2` and the complete low chart remain positive.

B64 is commit `c142fb5`. Its proof/test hashes are
`430798fe306e78ca59e0294bfcf6afffbfa124fbe744710a46473292e72e3265` and
`d8e5c21d0bc4a04747c6e36a9bf8188ba8242a2661b8e0f3b18218226054180a`.
The focused module returns `7 passed in 400.74s`; static checks pass across 137 Python files.

This is the strongest sealed result at this journal point: a fixed-datum local theorem, not a
crossing, recurrence, open neighborhood, arbitrary-data continuation theorem, singularity, global
regularity theorem, or Clay solution. The active obstruction is now high-cutoff `H_gamma` interval
dependency, not a proved physical sign reversal.

### B65: evaluate the composite diagnostic at its exact box vertices

The high-cutoff B64 failure was mostly interval dependency in

```text
h(E,X,P,T,F)=2EPT-PFX-X^2T.                               (B65.J1)
```

Because every relevant B64 slab has `T_->0`, `d^2h/dX^2=-2T<0`; the minimum in `X` is at an
endpoint. With `X` fixed at either endpoint, `h` is separately affine in the other four
coordinates. Replacing one coordinate at a time by a minimizing endpoint proves that the exact
minimum over the primitive outer-product box is among its 32 vertices.

All 32 exact values are reconstructed for both cutoffs on the four-slab schedule

```text
[2158282,2158298], [2158298,2158303],
[2158303,2158304], [2158304,2158305] ps.                  (B65.J2)
```

The common theorem window becomes `[2e-9,2.158305e-6]`. The final high vertex lower is
`1.2731187169003182e55`, digest
`c71a8c3be1eee7b931b0e1c35fd4de28f8e8c3e7f52ac2c0fcc932dc7679a5f3`.

On `[2158305,2158306] ps`, only the high vertex lower is negative; the low vertex lower and high
`X/P/T/G/P2` remain positive. The degenerate high primitive box at `2158306 ps` itself has minimum
`-3.2241025752138036e57`, digest
`5931cbca79f2cedc70cbcd6cf065f94027405e4536a84fcee2e9fa8703e06bb0`. Because any same-method
slab ending there contains this point box coordinatewise, repartition cannot repair the existing
independent-box certificate. This says nothing about the actual trajectory's sign at that time.

The rejected high flux radius is `1.3581245287958356e16`. Its nonlinear component is
`99.9901620809%` of the total, and `6A_0ZY` is `99.9874860986%` of that normalized remainder.
The next structural move is therefore to retain the first center variation of the cutoff-flux
derivative rather than to subdivide time again.

B65 is commit `69d1247`; proof/test hashes are
`b93d9875fe07ea9383c308c40d4cef3fd33cee644b5b6d4c93a556b641bd5a8d` and
`03b0a573ca26426ec29c4750674af7d9ae83d4b7a8f1cdf313c6575511963011`.
Five computational/certificate tests pass in `394.15s`; the final proof regression passes after a
wording-only correction. A fresh combined B64--B65 replay from the committed theorem bytes returns
`13 passed in 407.09s`. Strict mypy covers 138 source files, collection finds 973 tests, and the
README and diff audits pass. Independent exact reconstruction matches every accepted, rejected,
and endpoint digest.

### B66: extract the affine cutoff-flux derivative

B65 isolated its dominant loss in the flux transfer, so B66 computes the exact direct-`L2`
covectors representing `D^2F_q(c_0)[c_1,e]` for both sharp cutoffs. The mask is inclusive,
`|k|^2<=q^2`, and all six trilinear placements are retained. The high/low covectors have signed
supports `5,046` and `3,734`, respective digests
`3bc97e37976dcde29fac7c3e7f014def1ca0bfa91e63ea9e6c7b40409c5da05e` and
`f5382ef9be71e1d62b6425262ed539987dde10f0d5ec863844f685d1f38bf2ec`, and strict adapted-norm
ceilings `251,775,060` and `516,260,860`.

A closed-mask pair derivation and exact small witness independently exclude an inverse-Laplacian
or output-only-cutoff mistake. The full construction visits 5,214 representatives and 20,856 real
directions; 32 stock actions and the 128/191-task replay agree. The refined transfer is

```text
epsilon_(F,q)=L^3(K_(F,0,q)+sK_(F,1,q))Y
 +L^4C_lat(6A_0Z_ge2Y+3Z^2Y+3(A_0+Z)Y^2+Y^3).            (B66.J1)
```

Ten exact slabs extend both charts through `3.604849e-6`. Every accepted slab has `T_->0`, so the
B65 32-vertex `H_gamma` lemma is valid there. The adjacent and endpoint point boxes instead have
`T_-<0<T_+`; only `X/P/G/P2` remain certified, and `H_gamma` is not evaluated. This is a
same-method `T>0` certificate barrier, not actual stretching negativity or an optimal horizon.

The raw scout had incorrectly retained vertex values in those rejected boxes. A separate boundary
helper also produced no audit because a strict zip was applied to unequal-length sequences. Both
failures are preserved as negative method evidence and excluded from the theorem. The committed
Pydantic executable independently reconstructs the valid accepted and endpoint objects.

B66 is commit `7b75dec`; proof/test hashes are
`2742fa6a270dedaf17cfeefeed29b2aa5ed6259cf497bea4762f8e7b167cf168` and
`bcf55044f8c18d388b59a49d8c2b050960b498b2cf856164c9fe1967f7fe1c72`. The final independent
frozen-byte replay returns `7 passed in 506.43s` and `PROMOTABLE`.

The strongest sealed statement is now simultaneous two-cutoff `Gamma>1` on one fixed smooth
genuinely three-dimensional trajectory through `3.604849e-6`. It remains a local theorem and does
not provide a crossing, recurrence, neighborhood, P1 or critical Morrey estimate, arbitrary-data
continuation, singularity, global regularity theorem, or Clay solution.

### Next reduction and unchanged truth boundary

The second-jet search is now simpler. For a candidate high-shell support:

1. solve the exact Hermitian balance equation `Q=0`;
2. require nonzero same-shell transport and underlying simple-path depth at least three;
3. evaluate the exact cubic return `C=3(g,A^2b)`;
4. if `C!=0`, choose the base sign and an integer strength with `rho C>N`;
5. only then test clean observation, P2, depth persistence, and the full signal.

This separates geometry and phase balance from the favorable second-jet amplitude choice. B43
does not establish growing depth, a universal residence theorem, centered P1, the critical Morrey
record, terminal continuation, finite-time blowup, global regularity, or the Clay problem.

## 2026-08-27 — Breakthrough 44 obstructs the complete depth-three Cayley shell

### Question and exact answer

B43 reduced the favorable launch problem to the coexistence of three properties:

```text
Q=(Ab,(H-R^2)Ab)=0,
C=3((H-R^2)Ab,A^2b)!=0,
dist(supp b,tau)>=3.
```

The first exact attempt used B41's depth-three Cayley path. This geometry retains its terminal
depth and nonzero third time jet, but it cannot be balanced. The complete 52-mode scalar-shell
quadratic form is strictly positive definite for every nonzero scalar and every choice of nonzero
complex coefficients on the three base generators.

The geometry is

```text
k_0=(15625,0),       k_1=(15000,4375),
k_2=(13175,8400),    k_3=(10296,11753),

p_1=(-625,4375),     p_2=(-1825,4025),    p_3=(-2879,3353),

R^2=244140625,       r^2=19531250.
```

The same-shell graph is two conjugate four-vertex paths plus 44 isolated vertices. All 312
base/scalar source edges are active. They give 304 distinct outputs: 296 unique and eight double.
Four double outputs have zero radial gap. The other four are the two Hermitian pairs based at

```text
m_02=(13800,4025),       m_13=(12121,7728),
Delta=-37500000.
```

No further collision can contribute an off-diagonal entry to `Q`.

### Terminal depth survives

There are exactly six shortest positive words from `k_0` to `k_3`, the six permutations of the
three base generators. Only `(p_1,p_2,p_3)` stays on shell through both intermediate modes. The
other five use radial gap `-37500000` or `-70437500`. The full signed word ledger contains no
terminal path of length one or two.

Launching only the Hermitian scalar pair at `+-k_0`, direct differentiation of the full field
gives

```text
b_hat(k_3,0)=partial_t b_hat(k_3,0)=partial_t^2 b_hat(k_3,0)=0,

partial_t^3 b_hat(k_3,0)
 =-i*1399087414360046386718750*a_1a_2a_3 z_0.             (B44.J1)
```

The final regression freezes the intermediate modes and radial gaps for every permutation, all
six nonzero complex coupling products, their exact sum, and agreement with the actual
unit-viscosity third jet. Thus the no-go is a balance obstruction, not a lost-path artifact.

### Arbitrary-phase positivity

For the chain amplitudes `z_0,...,z_3`, the only phase-dependent blocks couple `(z_0,z_2)` and
`(z_1,z_3)`. With the notation in the proof,

```text
Q_chain
 =sum_j q_j|z_j|^2
  +2 Re(h_02 z_0 conjugate(z_2)+h_13 z_1 conjugate(z_3)).
```

Each block has positive diagonal and determinant bounded below by a positive multiple of

```text
4(r^2)^2-Delta^2=119628906250000.                         (B44.J2)
```

The 44 isolated shell modes have globally unique children and therefore contribute only positive
diagonal squares. This proves `Q(b)>0` on the entire 52-mode shell, for arbitrary nonzero complex
base phases and magnitudes. It is not a finite rational search.

For the canonical real base, the reduced nontrivial determinant is

```text
316897*370625-105800^2=106256310625>0.
```

The cubic form is nevertheless nonzero. The witness `(1,i,1,1)` gives

```text
Q=3262067184448242187500000,
N=523902960684288024902343750000000,
C=6639388707733154296875000000000.
```

The geometry has return and depth, but the balanced cone is trivial.

### Independent review and endpoint replay

One independent derivation reproduced the entire shell form and its determinant floors. The first
hostile artifact review found two low-severity contract defects: the proof called the complete
path component launch support even though the terminal was absent from the actual launch, and the
test checked the total third jet without freezing each of its six path contributions. Both were
repaired. A second hostile review independently recomputed all six products, their sum and Fourier
sign, and sealed the final files with no finding.

The theorem commit is `9ebd95fc9e5800ced5ea46e6e4c82937044967c4`. Final hashes are

```text
1a7349cbcbb69bca26d30347dad9ac2db39da7af6f89206acb96f868bd664927  proof
54307474ece65c76820809f0006be7536b8c417aa84be3edc09cd1b7d3914b7e  test
```

Focused B44 returns 14 passes; B41+B44 returns 36; B29--B44 returns 186. The complete isolated
manifest contains 92 modules and 787 tests. One pinned-venv pytest process per module ran with 32
workers; all processes exited zero, for 786 passes and one expected opt-in census skip. Repository
Ruff passed, strict mypy passed all 111 tracked Python files, the diff check was clean, and the
format diagnostic retained the exact 38-file historical baseline with 73 files already formatted.
All four finite-support native verifiers rebuilt under strict C++20/OpenMP warning flags. The
unrelated inventory remains exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### First B45 reduction: branching is impossible in this class

The next attempt began before changing geometry. For a planar one-shell scalar mode `k` and base
step `p`, a same-shell edge requires

```text
|p|^2=r^2,       k dot p=-r^2/2.
```

For fixed `k`, this is the intersection of a circle and an affine line, so at most two active base
steps exist. Every same-shell component is therefore a path or cycle; a branching vertex is
impossible. The dual output calculation is equally rigid. Every representation `m=k+p` obeys

```text
m dot p=(|m|^2+r^2-R^2)/2,
```

so any on-shell or off-shell output has multiplicity at most two.

If two seeds contribute an off-diagonal `Q` term, then `k+p=l+q=m`. Both incoming couplings are
nonzero. Divergence freedom gives a nonzero reverse coupling from `m` to `l` through `-q`, so the
two seeds are connected by an actual nonzero two-step transport route. Hence every nontrivial
balance/cubic-return gadget must contain a collision-linked close seed pair. Complex phases can
change the cross-term sign but cannot change this geometry.

This is a proof-ready reduction, not yet a promoted theorem checkpoint. It rules out the proposed
branching escape and rules out using the collision output itself as a depth-three terminal. It
does not show that a close balancing pair must be close to a different terminal farther along a
path or cycle.

A separate bounded search then tested that remaining loophole. For canonical real planar bases
with two through five Hermitian pairs and `1<=r^2<R^2<=2000`, with `r^2<=200`, no
far-from-terminal sector on a component of diameter at least three had indefinite `Q`. B41 Cayley
depths three through five were also numerically positive in the corresponding far sectors. These
are finite numerical discovery nulls, not theorems. The exact next alternatives are a long
path/cycle with its close balancing pair at terminal distance at least three, multiple scalar
radii, or a genuinely 3D
helical base.

B44 and the B45 reduction do not prove a centered-P1 estimate, a critical Morrey record,
continuation, global regularity, finite-time blowup, or the Clay problem.

## 2026-08-27 — Breakthrough 45 proves planar one-shell collision degree rigidity

### Universal one-step geometry

The proof-ready reduction at the end of B44 is now a sealed theorem. Let the real planar
divergence-free base occupy one nonzero Hermitian shell `|p|=r`, and let the real passive scalar
occupy one strictly higher Hermitian shell `|k|=R>r`. Aggregate duplicate Fourier modes first and
call an edge active only when its coefficient is nonzero.

For a same-shell transport step,

```text
|k+p|^2=R^2 iff k dot p=-r^2/2.                           (B45.J1)
```

For each fixed `k`, the step `p` lies on one circle and one affine line. Hence there are at most
two. Active edges are reversible under Hermitian symmetry, so every induced same-shell component
is an isolated vertex, path, or cycle. A planar one-shell branching vertex is impossible.

For a fixed first output `m`, every representation `m=k+p` satisfies

```text
m dot p=(|m|^2+r^2-R^2)/2.                               (B45.J2)
```

When `m!=0`, the same circle-line argument bounds raw source multiplicity by two. The strict order
`R>r` excludes `m=0`. If `m=k+p=l+q` has two active representations, Hermitian symmetry and
`v_q dot q=0` give

```text
v_(-q) dot m=conjugate(v_q dot l)!=0.
```

The collision therefore provides an actual nonzero route `k->m->l`; its active seeds are at
complete coupling distance at most two even when `m` is off shell.

### The collision-free signed form is positive semidefinite

If no distinct active seeds collide at a first output with nonzero radial gap, every such output
is diagonal in

```text
Q=sum_m (|m|^2-R^2)|hat(Ab)(m)|^2.
```

Same-shell collisions disappear because their multiplier is zero. Grouping the four terms from
each pair of Hermitian base/scalar representatives gives

```text
Q=4r^2 sum_(k in S_+) |b_k|^2
          sum_(p in P_+) |v_p dot k|^2 >=0.              (B45.J3)
```

Equality holds exactly in the transport-inactive kernel `Ab=0`. The qualifier prevents a false
strict-positivity statement for a scalar parallel to a shear. Since `C!=0` forces a nonzero radial
defect of `Ab`, the contrapositive is exact:

```text
Q=0,C!=0
 implies an active collision at a nonzero-gap first output
 implies a collision-linked scalar pair at complete distance at most two. (B45.J4)
```

B42 supplies the exact positive control: its balanced pair `(-8,-1),(-8,1)` collides at the
inward output `(-5,0)` and is joined by the nonzero two-step route through that output.

The result is not an iterated-graph theorem. For base `+-(1,0),+-(0,1)`, the off-shell mode
`(2,1)` reached from `(1,1)` has four active outgoing steps. This exact counterexample is frozen
in the regression and confines the degree/multiplicity bounds to the induced same-shell graph and
first fixed-shell output layer.

### Reviews and endpoint

The finite exact falsifier enumerates 650 nonempty integer shell pairs with `r^2<=40` and
`r^2<R^2<=100`. It attains both caps but finds no degree or multiplicity above two. Independent
derivation and hostile search also tested the excluded `r=0`, `R=r`, `m=0`, non-Hermitian,
zero-coupling, duplicate-generator, antipodal, Hermitian self-collision, and iterated off-shell
branches. Two final artifact reviews found no defect.

The theorem commit is `378234753872671227fbf4250c7890dddc120080`. Artifact hashes are

```text
56cb0d9a34f66f0f6fbfd48f807b886343e5eb7a7f39901e7599514ee45738dd  proof
13f1ce15814726645d847fc12b4275e122d8022fa206e710629c6e6b1eff35a9  test
```

Focused B45 returns 13 passes; B42+B45 returns 30; B41--B45 returns 75; B29--B45 returns 199. The
complete isolated manifest has 93 modules and 800 tests. Under 32-way one-module-per-process
replay, all processes exited zero: 799 tests passed and one expected opt-in census skipped.
Repository Ruff passed, strict mypy passed all 112 tracked Python files, the diff check was clean,
and the exact historical 38-file format baseline remained with 74 files already formatted. All
four finite-support C++ verifiers rebuilt under strict C++20/OpenMP flags. The unrelated inventory
remains byte-exact at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### B46 starts from a dilated favorable packet

B45 leaves one planar topology: a close balance-producing pair may sit far from a distinct
terminal on a long path or cycle. A new construction attempts to realize that topology without a
blind census. The B43 radius pair has the rational same-shell rotation

```text
omega=(12+5i)/13.
```

The existing scalar edge `(-4,-7)->(-1,-8)` is one orbit step. Dilation by `13^d` clears the
denominators of the next `d` rotated points and their chord generators while preserving the shell
ratio, the stationary one-shell Euler property, and the original phase-balance algebra up to
known scaling powers. The active exact audit now has three independent parts:

1. enumerate the full Hermitian signed graph after adding the rotated generators and measure
   distance from every original B43 scalar seed to a proposed new terminal;
2. solve the perturbed `Q=0` equation over exact rational or Gaussian-rational amplitudes while
   retaining `C!=0`; and
3. reconstruct every lower actual terminal jet and the first nonzero jet, including all off-shell
   words.

The candidate counts only if all three close. A rational rotation orbit alone is not a
Navier--Stokes result. B45 proves no centered-P1 estimate, critical Morrey record, continuation,
global regularity, finite-time blowup, or Clay solution.

## 2026-08-27 — Breakthrough 46 joins exact phase balance to depth-three transport

### Construction and complete distance

The B46 candidate closes all three audits posed after B45. Dilate the B43 packet by
`L=13^3=2197`, so the base and scalar squared radii are `10L^2` and `65L^2`. Retain the two B43
base representatives and add

```text
p_1=(6929,507),       p_2=(6201,3133),       p_3=(4519,5277). (B46.J1)
```

These chords advance the rational rotation `(12+5i)/13` from
`k_0=(-2197,-17576)` to `k_3=(15452,-8659)`. The complete signed graph starts at all ten
Hermitian scalar modes, uses all ten signed base generators, and does not restrict intermediate
modes to a shell. Its depth layers have sizes

```text
10, 92, 420, 1298.                                         (B46.J2)
```

The terminal has distance exactly three. Only `k_0` reaches it within three steps, and its six
shortest words are precisely the permutations of the new chords. Their determinant products sum
to `-5854395978333711339781250`, so they reinforce rather than cancel. The independent 13-adic
proof uses

```text
p_1=13^2(41,3),       p_2=13(477,241),       p_3=(4519,5277).
```

For a candidate path of length at most three, successive reductions force the net signed
multiplicity of each chord to be one. Thus no signed old generator, different scalar seed, or
off-shell route shortens the path. A final hardened census also freezes the non-isolated reachable
same-shell subgraph to 16 directed edges: one five-vertex path and its Hermitian conjugate. The
other six initial scalar seeds are isolated.

### Rational balance and favorable launch

Give all three new chords weight `epsilon` and perturb the first original base weight to
`alpha=1+epsilon/100`. Exact Fourier convolution produces the conic

```text
Q(epsilon)=L_1 epsilon+L_2 epsilon^2,
L_1=-2223918127881909406519104,
L_2=185423461874885313607677802874/25.                    (B46.J3)
```

Its transverse nonzero rational root is

```text
epsilon=1193187184800/3979371285238477,
alpha  =3979383217110325/3979371285238477.                (B46.J4)
```

At this shape, `Q=0`, `C>0`, and `60<N/C<61` exactly. Consequently base strength `rho=61` makes
the one-shell identity

```text
T''(0)=lambda^2 rho^2(rho C-N)
```

strictly positive. With scalar scale `lambda=1/100` and `q=4L=8788`, the least nonzero
first-child squared radius is `116214709>q^2`, the normalized palinstrophy obeys strict
`eta=1` P2, and direct differentiation gives

```text
T=T'=0,       T''>0,
F_q=F_q'=F_q''=0,
B_q''>0,      J_q''>0,      lim Gamma_q>1.               (B46.J5)
```

The actual terminal field and its first two time derivatives vanish. Its full third derivative
is the nonzero real vertical coefficient

```text
-361174701282394473114860580687516733852244864981809236480000000000
/63014919439496274627661627440563270266423237333.         (B46.J6)
```

The compact form is `(4/25)61^3 epsilon^3 S_3`. An independent full-vector Navier--Stokes
recurrence matches the passive-scalar recurrence exactly, closing the main false-positive risk in
the first implementation.

### Reviews, replay, and remaining boundary

The first review cycle found no mathematical contradiction but requested four hardenings: compare
against the full vector ODE, reject collision multiplicity above two, freeze the complete
same-shell edge set, and evaluate a fourth conic sample. A separate referee observed that the
13-adic multiplicity statement required the explicit path-length-at-most-three hypothesis. All
five points were repaired. Two final hostile reviews then reported a clean seal.

The theorem commit is `5fcd822188b0087b3b78c7b0383d89fa66cac3cf`. Artifact hashes are

```text
6f08a5f2ebef5779c92b0320c5c20b38729fe62bcdb2c8c84d30ef988f2af4aa  proof
f53441007a8da9d70661044e1552e9b4bd9d7981e0c60f7664440143d89d3e29  test
```

Focused B46 returns 11 passes; B29--B46 returns 210. The isolated manifest has 94 modules and 811
tests. Under 32-way one-module-per-process replay, every process exited zero: 810 tests passed and
the unchanged opt-in size-ten census skipped. Repository Ruff passed, strict mypy passed all 113
Python files, the tracked diff was empty, and the historical format diagnostic remained exactly
38 unformatted and 75 formatted files. All four native finite-support verifiers rebuilt under
strict C++20/OpenMP warning gates. The protected unrelated inventory remains byte-exact at
SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

This is a genuine fixed-depth local launch mechanism. It is not scale-uniform: Taylor continuity
provides some packet-dependent positive interval but no explicit lower bound comparable to
`q^(-2)`. Nor has the construction been proved for unbounded graph depth with controlled balance
parameters. Those two quantitative limits are the next audit. B46 proves no centered-P1 theorem
or counterexample, parabolic Morrey estimate, continuation theorem, global regularity,
finite-time blowup, or Clay problem solution.

## 2026-08-27 — Breakthrough 47 certifies an explicit B46 residence

### The infinite-support remainder is controlled

B46's positive second jets implied a short interval but did not quantify it. The first B47 audit
also rejected a tempting finite-dimensional shortcut: although every launch jet has finite
support, the passive scalar immediately generates infinitely many Fourier modes and `-Delta` is
unbounded. A polynomial ODE remainder on the launch support would therefore be false evidence.

The successful route uses the exact 2D3C reduction. With `s=L^2t`, the base is
`rho exp(-10s)v_0`, and the scalar obeys a global linear parabolic equation. The weighted Wiener
moments

```text
W_m=sum_k(1+|k|_1/L)^m|hat b(k)|
```

obey the rational Dini estimate

```text
dW_m/ds <= (rho^2C_m^2/2)W_m.                            (B47.J1)
```

The exact order-eight inputs are

```text
C_8=4610905229871564200813590345629610014194118300
    /983161492595855356299763814281675299001,
W_8(b_0)=6879890176/25.                                  (B47.J2)
```

On `S_mom=1/(4rho^2C_8^2)`, all required moments are below `2W_8(b_0)`. Differentiating the
linear scalar equation gives rational bounds for time derivatives through order three with
`r+2j<=8`. Fourier--Galerkin truncations provide radius-uniform inequalities; compactness, Fatou,
and uniqueness pass them to the actual infinite-support scalar solution.

### Four division-free signs close simultaneously

The initial attempt controlled `T` and `B_q` but overlooked that `B_q>0` does not imply
`Gamma>1`. The corrected certificate uses

```text
G=2TE_q-F_qX,
H_gamma=PG-X^2T,
M_P2=q^2X-P.                                             (B47.J3)
```

Thus `G=XB_q`, while `H_gamma>0` is equivalent to `Gamma>1` on the positive `T` chart. The launch
second derivatives of `T,G,H_gamma` are positive. The relative gamma margin is only

```text
Gamma(0+)-1
=4334040338974992697274906424545078612444820458404442105562327064126674184760039
 /191457958234163296803774646193686754910917636094612986073971859944401771970827357193669961
~=2.2637034151e-11.                                      (B47.J4)
```

This small number, not existence theory, is the bottleneck. Exact absolute third-derivative
majorants give the five windows

```text
3.054623348424e-18,
6.277723000527e-31,
7.439973068403e-37,
8.836845724235e-52,
2.084664909400e-10.                                     (B47.J5)
```

The fourth is active. Choosing the exact subwindow `S_*=10^-52` proves throughout
`0<t<=S_*/L^2` that `T,B_q,J_q` are positive, `Gamma>1`, and strict P2 persists. Hence

```text
q^2tau_*=16S_*=1.6e-51.                                 (B47.J6)
```

Separate exact scratch work computed full Navier--Stokes jets through order four. The formal
quartic truncations first cross near `q^2t=0.02483` for `T` and `0.01165` for `B_q`. These are
heuristics only: no fifth-derivative remainder was certified, and they are not used in the
theorem.

### Review, replay, and next bottleneck

Independent derivation matched the operator constant, moment bound, scaled launch jets, all five
windows, and the exact active constraint. Hostile review caught one proof-only omission: the
normalized scalar `X` and `P` bounds must acquire physical factors `L^2` and `L^4`. The test had
those factors from the start. After the display was repaired, two final reviews reported no
finding.

The theorem commit is `ef6757da121c82fe48944b92b31760b58638afb6`. Artifact hashes are

```text
05603146afa9a021ece0a1134d241fea1a49fc29d2f80f468f77c1d6a546062c  proof
b7fabdd1f6603023bb8ded33283bb947d31e0796ad2265789d8bf68f1bde7622  test
```

Focused B47 returns five passes; B46+B47 returns 16; B29--B47 returns 215. The complete isolated
manifest has 95 modules and 816 tests: 815 passed and one expected opt-in census skipped.
Repository Ruff, strict mypy over 114 Python files, the tracked diff audit, all four native builds,
and the protected inventory hash passed. The format diagnostic retained the 38-file historical
baseline with 76 files already formatted.

B47 turns qualitative continuity into a rational duration for one fixed 2D3C packet. Its
`1.6e-51` constant is far too small to be treated as a useful centered-P1 bridge. The immediate
next question is whether the arbitrary scalar scale `lambda=1/100` caused the tiny gamma margin.
Balance, `N/C`, and graph depth do not depend on that common scalar scale, while P2 and gamma do.
An exact scalar-amplitude optimization can therefore test whether the residence constant is a
proof-artifact or a structural obstruction. No centered-window, neighborhood-uniform, Morrey,
continuation, global-regularity, blowup, or Clay conclusion is present.

## 2026-08-27 — Breakthrough 48 optimizes the scalar-scale residence

### The full certificate reduces to one exact rational function

The common scalar amplitude is free because the vertical equation is linear. Put `y=lambda^2`.
The balance equation and every support-graph statement scale homogeneously, while the launch
enstrophy ratio is

```text
z=c_z y,

c_z=2201120019783493430492263817854531
    /43755909113197163310188838438387777777962.          (B48.J1)
```

Strict `q=4L` P2 is `z<6/49`; the theorem separately imposes `lambda>0`, so the working domain is
`0<z<6/49`. The negative scalar representative gives the same physical functionals, and its
Wiener norm uses `|lambda|`.

Exact polynomial reconstruction of every B47 majorant gives

```text
H_2(y)=A y^2-B y^3,
H_3^*(y)=y(C+D y+E y^2),              A,B,C,D,E>0.       (B48.J2)
```

The gamma window and its derivative-sign numerator are therefore

```text
W_gamma(y)=(3/2)y(A-B y)/(C+D y+E y^2),

AC-2BC y-(AE+BD)y^2.                                    (B48.J3)
```

The second polynomial is strictly decreasing on the positive axis. Exact signs at rational
endpoints locate its unique root at

```text
3372442388789/10^17 < lambda_* < 337244238879/10^16,

lambda_*~=3.37244238878922002015e-5.                    (B48.J4)
```

The pointwise inequality `min_i W_i<=W_gamma` supplies the global upper bound. At the root, exact
comparisons using the rational bracket show that all four other windows exceed `10^-32` except
P2, which exceeds `10^-6`, while gamma is below `10^-46`. Hence gamma is active there, and the
unique gamma maximizer is also the global maximizer of the full five-window minimum architecture.

### A rational point gives a 90,000-fold certified improvement

Choose

```text
lambda_c=4215553/125000000000.                           (B48.J5)
```

Exact arithmetic gives the approximate window ledger

```text
moment       3.054623348424e-18,
stretching   6.277723000527e-31,
signal       5.879852195442e-32,
gamma        9.631009114675e-48,
P2           1.827130576603e-5.                         (B48.J6)
```

The exact subwindow `S_*=9e-48` is strictly below gamma. Thus

```text
tau_*=9e-48/L^2,
q^2tau_*=1.44e-46,                                      (B48.J7)
```

exactly 90,000 times the promoted B47 value. This improves the proof constant, not the unknown
true lifespan of the favorable PDE behavior.

### Hostile defect, repair, and replay

The first theorem artifact passed its algebraic review, but a hostile API audit found a genuine
test-helper defect. The helper accepted the whole strict-P2 scale domain while hardcoding both
`active_constraint="gamma"` and the near-optimal `9e-48` promotion. At `lambda=10^-20`, the gamma
window is about `6.832e-78`; in an ultra-thin layer below the P2 boundary, P2 becomes active.
The helper therefore rejected valid domain points through its own consistency validator.

The repair computes all five exact windows, chooses their minimum with a deterministic tie order,
and defaults the general certificate to that exact residence. Only the fixed rational candidate
receives the promoted `9e-48` value. Regressions now freeze the tiny gamma-active scale and the
strictly eligible P2-active rational

```text
15601777463883134788071257000757937046484913/10^40.      (B48.J8)
```

The proof also now states precisely that P2 alone permits `z=0`, while positive `z` comes from the
separate nonzero scalar requirement. Both final hostile reviews found no residual defect.

The theorem commit is `fc7a53743cecf030a09507410e09df89404ce8ef`. Artifact hashes are

```text
0afdff1354ab94ec1f9fa40a1f678b1937e730d22e1585f9dfa4e9f9c5fe5aba  proof
7ce296294988e14d8716609bc9d2c64d6c36103215ccdc1c226a414c1d948a23  test
```

Focused B48 returns eight passes; B46--B48 returns 24. The complete manifest has 96 modules and
824 tests. The 32-way isolated replay returned 823 passes and the one unchanged expected opt-in
skip. Ruff, strict mypy over 115 Python files, the tracked diff check, the 38/77 format diagnostic,
all four strict native builds, and the protected inventory hash passed.

Within the sealed `W_8` architecture, the remaining bottleneck is the conservatism of the
derivative-loss majorant rather than the scalar amplitude. The transparent B47 recursion uses
`W_8`; balanced Fourier-shift pairing suggests that the third derivatives actually require only a
fifth weighted moment, while a fourth moment cannot control the `|k|^10` heat contribution to
`P'''`. Because changing the majorant changes the scalar-scale objective, the next audit must
derive closed `W_5` windows as functions of `lambda`, re-optimize their full minimum, and compare
the result before returning to uniform graph depth. B48 remains fixed-packet, fixed-depth,
uncentered, and 2D3C. It proves no P1 or critical Morrey estimate, continuation, global regularity,
blowup, or Clay solution.

## 2026-08-27 — Breakthrough 49 retains Fourier pairing and closes with `W_5`

### The W8 loss was architectural

B47 bounded each time jet in a separate Wiener norm and only then multiplied the bounds. This
spent up to eight weights because one factor could carry every derivative. The exact quadratic
functionals match their output Fourier modes first. A word `(delta,c,d)` maps source `ell` to
`ell+delta` with coefficient at most `c w(ell)^d`, where `w(k)=1+|k|_1/L`. The normalized heat and
signed transport updates are

```text
H:(delta,c,d)->(delta,c w(delta)^2,d+2),

A_p:(delta,c,d)
 ->(delta+p,c rho |a_p| (|p|_infinity/L)w(delta),d+1).   (B49.J1)
```

Differentiating the exact scalar equation gives word counts

```text
1, 11, 131, 1561                                        (B49.J2)
```

through order three. If two outputs agree, their sources differ by the fixed word-gap
`Delta=delta_1-delta_2`. For `d_1+d_2<=10`, submultiplicativity transfers every excess degree:

```text
w(ell)^d1w(m)^d2
 <=w(Delta)^max(d1-5,d2-5,0)w(ell)^5w(m)^5.             (B49.J3)
```

This bounds the matched single sum by the positive double sum `W_5(b)^2`. It is statewise and
valid after transport creates infinite support.

The maximal paired degrees through third order are `6,8,10,9,7` for `E,X,P,T,F_q`. The order-ten
palinstrophy term is the limiting one. At the B46 shape,

```text
C_5=3478251570000666067523451972047100
    /92711730937442656803838901437,

W_5(b_0)/|lambda|=23171968.                              (B49.J4)
```

The Galerkin-uniform Dini estimate propagates `W_5<2W_5(b_0)` and passes to the actual linear
scalar solution by compactness and Fatou.

### Re-optimization changes the preferred scalar scale again

The new exact third-derivative polynomials retain the form

```text
H_2(y)=Ay^2-By^3,
H_3^*(y)=y(C+Dy+Ey^2),                  y=lambda^2.      (B49.J5)
```

Their unique positive-scale gamma optimizer lies in

```text
2195537685739679/10^17
 <lambda_*
 <2195537685739680/10^17,

lambda_*=0.02195537685739679049... .                    (B49.J6)
```

The other four windows are constant or decreasing on this bracket. Because gamma is maximal
inside the bracket, the final audit does not use its endpoint values: it bounds the increasing
launch numerator at the upper endpoint and the increasing denominator at the lower endpoint.
This exact cross-endpoint bound is below `10^-30`, so gamma remains strictly below every other
window throughout the bracket.

At `lambda=11/500`, the approximate ledger is

```text
moment       4.773399001554e-14,
stretching   3.214049630263e-20,
signal       5.247898199063e-21,
gamma        2.422024725476e-31,
P2           6.011721236689e-5.                         (B49.J7)
```

The exact promoted certificate is

```text
S_*=121/(5*10^32)=2.42e-31,
q^2tau_*=3.872e-30,                                     (B49.J8)
```

an exact factor `242000000000000000/9` over B48.

### Three independent oracles and the hostile repairs

The first independent compressed word oracle was rejected: it merged operator words incorrectly
and produced zero at the depth-three terminal. The retained unmerged oracle has counts
`1,11,131,1561`. Two other audits independently reproduced its constants and optimizer. Applying
every signed word to the exact scalar agrees with the full-vector Navier--Stokes jets. The terminal
is zero through order two, while exactly six third-order words, one for each chord permutation,
sum to the known nonzero coefficient.

The first artifact passed its fixed-candidate theorem but needed three proof-boundary repairs.
Endpoint gamma samples did not bound its interior maximum; the `W_4` obstruction display needed
the normalized `L^-4P_b'''` label; and the even scalar dependence gives two signed optimizers, so
uniqueness belongs to positive scale. All three were repaired and both final hostile reviews were
clean.

The theorem commit is `d83f12cc33c12d8902ec3bef569d27a6e9636a3a`. Artifact hashes are

```text
c30ba06cc5dba3689b91c3596ede9233d9f35ab8ecfb2295aef0d2c187809dbe  proof
133fbf8b7aea46747025deca5dbc0132753fe19dd3928b8e86c1813ca92ee0de  test
```

Focused B49 returns 12 passes; B46--B49 returns 36. The integrated endpoint has 97 modules and
836 tests: 835 passed and one unchanged expected opt-in skip. Ruff, strict mypy over 116 Python
files, the tracked diff check, the 38/78 format diagnostic, all four strict native builds, and the
protected inventory hash passed.

The `W_4` high-mode example blocks only a statewise pairwise bound of normalized palinstrophy's
third derivative. It does not use the orbit facts `G(0)=G'(0)=0`, nor does it exploit parabolic
smoothing. The next audit should keep the factor `G(s)=O(s^2)` attached to the dangerous
`P'''G` contribution or build a rigorous Galerkin-plus-tail enclosure over a finite time slab. The
goal is to learn whether the remaining `10^-30` scale is another proof artifact. B49 is still one
fixed smooth 2D3C packet, not centered P1, a critical Morrey estimate, continuation, global
regularity, blowup, or a Clay solution.

## 2026-08-27 — Breakthrough 50 preserves launch vanishing and closes with `W_4`

### The commutator and launch time weight remove the two `W_4` blockers

B49 had two distinct four-weight blockers: its direct stretching pairing reached degree nine,
and its statewise gamma remainder requested a uniform `P'''` bound of degree ten. B50 lowers the
first through the commutator and avoids the second because, in

```text
H_gamma=PG-X^2T
```

the factor `G` vanishes to second order. The successful route keeps this time weight attached.
With normalized `H=-Delta/L^2`, `A=-v dot grad/L^2`, the physical stretching satisfies

```text
L^(-4)T=<Hb,Ab>=(1/2)<b,[H,A]b>.                       (B50.J1)
```

For a current finite-shift word `(delta,c,d)`, the one-shell heat gap is

```text
|h(ell+delta+p)-h(ell+delta)|
 <=10+2(|p|_infinity/L)w(delta)w(ell).                  (B50.J2)
```

The two commutator children have degrees `d+1` and `d+2`. This lowers the third-order stretching
pair from the naive degree nine to eight. The full required ledger is `6,8,7,8` for
`E_q,X,F_q,T` through order three and degree six for `P` through order one. Paired word estimates
therefore close with `W_4`; no `P'''` estimate is taken.

The exact initial and propagated inputs are

```text
C_4=316632449059533612876603798300
    /42199240299245633501974921,

W_4(b_0)/|lambda|=2217664,
W_4(b(s))<4435328|lambda|.                              (B50.J3)
```

As in B47--B49, the propagation is first proved on Fourier--Galerkin truncations with a radius-
independent constant. Compactness, uniqueness of the prescribed linear parabolic scalar, and
Fatou pass it to the actual immediately infinite Fourier support.

### The coupled four-term remainder

On a preliminary window `S_0`, exact Taylor bounds give

```text
T=T_2s^2/2+r_T,        |r_T|<=M_Ts^3/6,
G=G_2s^2/2+r_G,        |r_G|<=M_Gs^3/6,
|P-P_0|<=M_Ps,
|X-X_0|<=M_Xs.                                         (B50.J4)
```

Keeping every variation and remainder term produces

```text
C_H=
  M_PG_2/2
 +M_X(2X_0+M_XS_0)T_2/2
 +(P_0+M_PS_0)M_G/6
 +(X_0+M_XS_0)^2M_T/6.                                 (B50.J5)
```

Hence

```text
H_gamma(s)>=H_2s^2/2-C_Hs^3,
S_H=H_2/(4C_H),       S_adm=min(S_0,S_H),
H_gamma(s)>=H_2s^2/4>0       for 0<s<=S_adm.           (B50.J6)
```

This is the breakthrough: the first two terms need only `P'` and `X'`, and the last two need only
`G'''` and `T'''`. Every one of those functionals closes at four weights. At `lambda=20`, exact
comparison gives `S_H<S_0`, so the complete candidate window is `S_adm=S_H`.

At the exact candidate `lambda=20`, the five exact windows orient as

```text
moment       1.1933800231327594e-12,
T            3.590032798270687e-19,
G            2.0651042955230863e-23,
P2           8.024090247941501e-9,
H_gamma      1.869553027930341e-27.                    (B50.J7)
```

The exact promotion

```text
S_*=10^-27,       q^2tau_*=1.6e-26                     (B50.J8)
```

is admissible and improves B49 by exactly `500000/121`. This candidate was not globally optimized.

### Independent falsification, defects, and repairs

The proof/test bundle was not accepted on its first green-looking draft. Root replay caught a
call to a nonexistent Gaussian-norm helper; replacing it with the exact coefficient `l1` norm
made the intended arbitrary-source test executable. Hostile review then found that the proof had
written physical `T` in the normalized commutator identity. The exact `L^(-4)` factor was restored
in the proof and its contract regression; the executable majorants had already restored `L^4`.

The algebra review also demonstrated two false-negative opportunities. First, the commutator test
used only the identity word, so it never exercised the `w(delta)` and `w(delta)^2` factors. The
final test uses `delta=(314159,-271828)`, literal intermediate/output modes, both commutator
branches, three arbitrary sources, and an exact mutation for which stripping the delta weights
fails. Second, the two variation terms in (B50.J5) are only about `1.89e-15` of `C_H`; deleting
them survived the displayed decimal tolerance. The final test reconstructs all four terms from
the independent signed `P_0,X_0` jets as exact fractions and rejects either deletion. Both hostile
reviewers then returned clean verdicts.

The theorem commit is `b83490f989502264350bba356d483083c230479f`. The final hashes are

```text
3d6a6a9f9f6c24b4c4539aec968c30b11221b6a07068463260e75fdcc1364048  proof
5f46bcf27380e56dd70b0c860550e445aeef4a2fd3757fe3ff437111251d1652  test
```

Focused B50 returns 13 passes; B46--B50 returns 49. The complete endpoint has 98 modules and 849
tests: 848 passed and one unchanged expected opt-in skip. Ruff, strict mypy over 117 Python files,
the tracked diff check, the 38/79 format diagnostic, all four strict native builds, and the
protected inventory hash passed.

### The numerical horizon is much farther away, but remains unproved

Separate exact launch-jet work at `lambda=20` generated scalar supports of

```text
102, 522, 1820, 4944, 11300, 22808
```

through orders one to six. The first positive root of the truncated `H_gamma` Taylor polynomial
was stable through orders three to six at

```text
s~=8.119093910640557e-10,
q^2t~=1.2990550257024891e-8.                            (B50.J9)
```

The formal `T`, `G`, and P2 crossings were not stable and sometimes disappeared at the next
order. None of these roots has a certified remainder, so none is a theorem or part of B50. At the
launch, the actual-to-majorant ratios were approximately `1.3761e-13` for `|T'''|`, `3.3086e-18`
for `|G'''|`, `4.9909e-6` for `|P'|`, and `9.5905e-7` for `|X'|`. The remaining gap is therefore
mostly majorant slack, not evidence of a PDE crossing.

The retained scratch hashes are

```text
65c666b7e351301a848db1c5ce04db1c0dfe72c265d346fb41e91082863189fb  scalar functionals
e7a8e7fe6d8dad40466d132a40ae81b381372de385f47c9bb62fdee05a94520b  exact jets
b669b149f9af07a0ec9ff9477017e163fdd30488f7e1f40657bf7231b6fd88fc  time-weighted certificate scratch
```

The next serious attempt is a proof-grade sparse Galerkin enclosure, not another uniform
high-order Wiener derivative. Use transport-depth mode sets, an outward-rounded high-order center,
and a scalar `H^2` commutator error radius. Radial boxes and componentwise interval integration
wrap too badly. The principal numerical difficulty is cancellation in `H_gamma=PG-X^2T` at about
`10^-11` relative scale; preliminary analysis suggests the analytic tail is secondary. Any
Galerkin crossing remains heuristic until the center, truncation tail, time discretization, and
sign margin are all enclosed outward.

B50 is a rigorous theorem about one globally smooth 2D3C trajectory. It is not centered P1, a
critical Morrey estimate, a neighborhood theorem, a continuation result for arbitrary 3D data,
global regularity, finite-time blowup, or a Clay solution.

## 2026-08-27 — Breakthrough 51 controls the actual infinite tail nearly to the formal horizon

### The finite center is now attached to the real trajectory

B50's formal sixth-order diagnostic root suggested that its `10^-27` theorem window was almost
entirely majorant slack. The first proof-grade response was not a componentwise interval ODE. It
was an exact Taylor center coupled to one scalar Hilbert radius. Retain the B46 one-shell 2D3C
packet at `lambda=20`, set `s=L^2t`, and write

```text
H=-Delta/L^2,
A=-rho v_0 dot grad/L^2,
b_s=-Hb+exp(-10s)Ab.                                    (B51.J1)
```

The prescribed horizontal field makes this the exact scalar equation for the actual globally
smooth trajectory. It is not a linearization around an unknown 3D solution.

Repeated differentiation gives

```text
b_(n+1)=-Hb_n
        +sum_(r=0)^n binom(n,r)(-10)^r A b_(n-r).        (B51.J2)
```

Complete exact Fourier collision collection through order six gives support counts

```text
10, 102, 522, 1820, 4944, 11300, 22808.
```

For `p_6=sum_(j=0)^6 b_js^j/j!`, the coefficients of
`R_6=p_6'+Hp_6-exp(-10s)Ap_6` vanish exactly through order five and the degree-six field is
nonzero. Expanding the exponential only inside the finite center and retaining its alternating
remainder produces

```text
||(I+H)R_6(s)||_2<=K_Rs^6,

K_R=sum_(j=6)^12 |R_j|_(B,1)S_*^(j-6)
    +(10^7/7!)S_*sum_(j=0)^6 |A(b_j/j!)|_(B,1)S_*^j.    (B51.J3)
```

The weighted coefficient `l1` norm in this formula is only an exact finite upper oracle. It is not
the infinite-tail evolution norm.

### The Hilbert cancellation survives arbitrary Fourier support

For each of the ten signed horizontal shifts, put `r_p=|p|_infinity/L` and
`c_p=rho|a_p|r_p`. With `x_1=(|k_1|+|k_2|)/L` and `h=|k|^2/L^2`,

```text
|(A_pf)_(k+p)|<=c_px_1|f_k|,
|h(k+p)-h(k)|<=2r_px_1+10,
x_1/(1+h)<=1,
x_1^2/(1+h)<=2.                                        (B51.J4)
```

Triangle inequality over the finite shifts yields the support-uniform exact constants

```text
C_A=2914123758954015132/3979371285238477,
C_comm=64109877011300435304/3979371285238477.           (B51.J5)
```

Let `e=b-p_6`, `B=I+H`, and `Y=||Be||_2`. Since
`BAe=ABe+[H,A]e`, the inner product `<Be,ABe>` vanishes by skew-adjointness. Therefore

```text
Y'<=C_commY+K_Rs^6.                                    (B51.J6)
```

The sealed ledger keeps the larger conservative constant

```text
C_grow=C_A^2/2+C_comm
=4501175644929078748004540231592480720
 /15835395825780528276922761279529,

Y(s)<=K_Ys^7,
K_Y=K_R/[7(1-C_growS_*)].                               (B51.J7)
```

At the promoted endpoint `C_growS_*<1/4000`. The exact finite-shift inequalities are uniform in a
Fourier--Galerkin cutoff. The same skew cancellation holds after orthogonal projection; the
uniform `H^2` estimate, parabolic compactness, uniqueness of the prescribed linear scalar, and
Fatou lower semicontinuity pass (B51.J7) to the infinite-support limit. This is the step that turns
the sixth-order center from a heuristic polynomial into a theorem about the actual orbit.

### Cancellation-safe diagnostic transfer

The exact fixed-`A` stretching identity is

```text
L^(-4)T=(exp(-10s)/2)<b,[H,A]b>.                        (B51.J8)
```

With `Delta_2=2C_pY+Y^2`, Hilbert Cauchy--Schwarz gives

```text
|E-E_c|       <=Delta_2/2,
|X-X_c|       <=L^2Delta_2,
|P-P_c|       <=L^4Delta_2,
|T-T_c|       <=L^4C_commDelta_2/2,
|F_q-F_(q,c)| <=L^2C_ADelta_2.                          (B51.J9)
```

The harmless exponentials are replaced by one only in these upper bounds. Product expansion then
retains all six error terms for `G=2TE_q-F_qX`, all five groups for
`H_gamma=PG-X^2T`, and both terms for `M_P2=q^2X-P`. No cancellation is used in an error radius.
The two exact launch zeros are divided out of `T,F_q,G,H_gamma` before interval evaluation.

The interval engine evaluates the degree-twelve center polynomials by rational Horner arithmetic
on 512 slabs. Degree-thirteen odd Taylor sums at upper endpoints lower-bound the decreasing
exponentials; degree-twelve even sums at lower endpoints upper-bound them. Every time-increasing
tail radius is evaluated at the slab upper endpoint. The exact run finds no failed slab at

```text
S_*=1/1250000000=8e-10,
q^2tau_*=16S_*=1/78125000=1.28e-8.                     (B51.J10)
```

The minimum exact rational margins orient approximately as

```text
T/s^2          4.186288387358907e26,
G/s^2          3.007531628190816e38,
H_gamma/s^2    5.177919372463164e59,
M_P2           1.004109866231565e27.
```

The residual and propagated error coefficients orient near `6.058761968493695e28` and
`8.657342904903487e27`. These decimals are display-only; all gates compare exact fractions. The
new endpoint improves B50 by exactly `8e17` in both normalized and parabolic residence.

### Falsification record and repair sequence

The first focused run exposed a Pydantic serialization mismatch in a mutation loop: `model_dump`
serialized exact fractions as strings. The mutation was changed to use explicitly typed fraction
fields, with no theorem change.

The first hostile proof review then found a real display error. Equation (B51.J8) initially omitted
`exp(-10s)` after `A` had been defined as the frozen operator. The center code already multiplied
stretching and flux by `exp(-10s)`, and the analytic error bound already discarded only the safe
factor `exp(-10s)<=1`; the certified endpoint therefore did not change. The exact identity and its
proof-text regression were repaired.

A separate post-implementation audit found three medium false-positive openings in the tests:

1. the certificate model accepted an arbitrary error coefficient, negative margins, and a failed
   slab;
2. broad decimal-orientation thresholds did not independently freeze the factor
   `(10^7/7!)S_*` in the exponential residual tail or the `1/7` integration factor; and
3. the test did not reject an even Taylor lower bound or lower-endpoint tail evaluation.

The final model validates `1-C_growS_*>0`, exact `K_Y`, four positive margins, and no failed slab.
It reconstructs the residual polynomial and exponential pieces separately and rejects missing
`S_*`, wrong factorial, missing tail, and missing integration. It also proves the exact odd/even
endpoint orientation and that all eight relevant upper-endpoint errors strictly exceed their
lower-endpoint mutations. The suggested high-mode weighted-`l1` Dini regression was deliberately
rejected because it is not the Hilbert radius used by the theorem.

Both independent final hostile reviews returned `PROMOTABLE` on hashes

```text
9056d140099af5e3dae0c1e4ac735e1cba211b56cae370b23d273087ebc4ea48  proof
03dcd90cf766d7b57cad4aa19e0a7fab0779cd0d929c2633f637c4f967822633  test
```

The theorem commit is `939421fa59d18acd0a38952862882ac26d9ef14e`. Focused B51 passes 13
tests. The complete endpoint contains 99 modules and 862 collected tests; the 32-way replay gave
861 passes and the unchanged expected opt-in skip. Ruff is clean, strict mypy passes 118 Python
files, `git diff --check` is clean, the historical format diagnostic remains exactly 38 files with
80 already formatted, all four strict C++20/OpenMP builds pass, and the protected inventory hash
remains `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### What the result decides, and the next exact experiment

The formal degree-six `H_gamma` root remains near

```text
s~=8.11909e-10,
q^2t~=1.29905e-8.                                      (B51.J11)
```

B51 reaches about `98.5%` of that value with a rigorous tail. It does not certify the root or any
sign after `S_*`. The next bounded experiment is therefore not another blind increase of the
positive window. Reuse the same Hilbert radius and certify an upper interval for `H_gamma/s^2` on
narrow slabs beyond the formal root. A negative upper bound would prove a sign reversal for this
orbit and place a rigorous upper as well as lower bound on the favorable residence. If the exact
tail cannot resolve the bracket, increase center order or use a centered local Taylor patch before
changing the packet.

B51 is a theorem about one fixed globally smooth 2D3C trajectory. It is not centered P1, a
critical Morrey estimate, a uniform neighborhood result, a continuation theorem for arbitrary 3D
data, finite-time blowup, global regularity, or a Clay problem solution.

## 2026-08-27 — Breakthrough 52 certifies the actual `H_gamma` reversal

### The heuristic root becomes an exact two-sided statement

B51 ended at `S=8e-10`, about `98.5%` of the separately computed sixth-order center root. The next
test was deliberately falsifiable: extend the same Hilbert-tail budget, form an upper rather than
lower `H_gamma/s^2` enclosure, and ask whether it becomes strictly negative. No new center order
was needed.

Use one common support-uniform horizon

```text
S_H=19/20000000000=9.5e-10.                              (B52.J1)
```

The common horizon matters. For every evaluated point and slab, the proof recomputes

```text
K_R(S_H),       C_p(S_H),
theta=C_growS_H,
K_Y=K_R(S_H)/[7(1-theta)].                               (B52.J2)
```

The exact validator checks `theta<1` and every equality in (B52.J2). The B51 constants evaluated
at `8e-10` are not reused beyond their proved range.

For `I=[a,b] subset (0,S_H]`, write

```text
D=2C_pK_Yb^5+K_Y^2b^12.                                 (B52.J3)
```

This bounds `Delta_2(s)/s^2` throughout `I`, where `Delta_2=2C_pY+Y^2` and
`Y<=K_Ys^7`. The primitive errors used in the product transfer are

```text
dE=b^2D/2,
dX=L^2b^2D,
dP=L^4b^2D,
dT=L^4C_commD/2,
dF=L^2C_AD.                                             (B52.J4)
```

The first three are unquotiented. The last two bound `T/s^2` and `F_q/s^2`. The exponentials are
retained in the exact center and replaced by one only in the conservative `dT,dF` upper bounds.
The complete radii are

```text
dG=2(|T_c|dE+|E_c|dT+dT dE)
   +|F_c|dX+|X_c|dF+dF dX,

dH=|P_c|dG+|G_c|dP+dP dG
   +(2|X_c|dX+dX^2)(|T_c|+dT)
   +|X_c|^2dT.                                          (B52.J5)
```

Thus the actual quotient is enclosed by

```text
H_gamma/s^2 in [H_c^--dH,H_c^++dH].                    (B52.J6)
```

The negative test adds `dH` to the center upper endpoint. It never subtracts uncertainty to obtain
negativity.

### Exact point bracket and negative slab

Three independent scouts found the same reversal. The promoted common-horizon points are

```text
s_-=81190939107588203/10^26,
s_+=81190939107588209/10^26,
s_+-s_-=6e-26.                                         (B52.J7)
```

Their exact full-error signs orient as

```text
H_gamma(s_-)/s_-^2 lower  ~= +4.8573e44,
H_gamma(s_+)/s_+^2 upper  ~= -8.0725e44.                (B52.J8)
```

The exact center is so close to zero here that the common Hilbert uncertainty controls the final
digits. This is why the theorem stops at the two stated rationals. It makes no tighter-bracket,
uniqueness, monotonicity, or first-root claim. Exact lower enclosures keep `X,P,T,G` and P2
positive throughout `[s_-,s_+]`. Consequently

```text
Gamma-1=H_gamma/(X^2T)
```

is continuous there, is positive at `s_-`, and is negative at `s_+`. At least one actual zero of
`H_gamma` and one passage through `Gamma=1` therefore occur inside the exact bracket.

The promoted nondegenerate slab is

```text
I_-=[13/16000000000,4063/5000000000000]
   =[8.125e-10,8.126e-10].                               (B52.J9)
```

On the whole slab the exact rational bounds orient as

```text
T/s^2 lower        4.1869402764e26,
G/s^2 lower        3.0077278730e38,
M_P2 lower         1.0041098660e27,
H_gamma/s^2 upper -2.3505299225e58.                     (B52.J10)
```

The complete gamma error is about `1.0421650523e45`, roughly `4.43e-14` of the least center
negativity. Since `X,P,T,G` are positive on this slab,

```text
B_q>0,       0<Gamma<1.                                 (B52.J11)
```

The separate slab `[8.15e-10,8.151e-10]` also has a strictly negative upper bound. Other logged
farther slabs are disjoint evidence only; they do not prove continuous negativity between them.
Wide single slabs can fail from Horner dependency even when narrow subdivisions pass.

### Independent falsification and anti-forgery repairs

The first scout proved a coarse negative slab `[8.20e-10,8.21e-10]` with a fourteen-order tail
safety gap. Exact bisection with a single horizon then reached a width about `7.45e-26` before the
next midpoint enclosure straddled zero. A separately implemented high-precision scout selected the
simpler decimal-rational pair (B52.J7), tightened the width to `6e-26`, and independently verified
both exact signs under the longer `9.5e-10` common horizon.

The initial typed packet was mathematically green, but its independent reviewer demonstrated that
detached point margins and stale horizon payloads could be forged. The final packet therefore
nests full diagnostic enclosures rather than sign numbers. `HorizonOracle` recomputes the operator
growth, residual polynomial and exponential tail, center cap, denominator, and integrated error
coefficient. `DiagnosticEnclosure` recomputes the center and full error ledger from its exact slab,
then validates every center-minus/error and center-plus/error endpoint. The top-level certificate
locks the exact points, width, bracket, negative slab, and common horizon and requires the relevant
strict signs.

Mutations cover a substituted B51 horizon ledger, enlarged horizon with stale constants, reversed
slabs, stale point errors, shifted-but-negative slabs, missing upper or lower gamma radius, every
signal/gamma product term, and wrong even/odd exponential orientation. Two final hostile reviews
found no remaining analytic, implementation, interval, or scope defect.

The theorem commit is `daf36887a273a4ccc6c07248772d0ec44929155b`. The final hashes are

```text
c9637680d65966c5cdfe67abe35b4f6e97dd48d37512800de8b421a0716ab9fd  proof
5be939ef31d614abf0ee584761b21126be87acb06b5e4e2df7be1b42f705fe36  test
```

Focused B52 passes 10 tests. The complete endpoint contains 100 modules and 872 collected tests;
the 32-way replay gave 871 passes and the unchanged expected opt-in skip. Ruff is clean, strict
mypy passes 119 Python files, `git diff --check` is clean, the historical format diagnostic remains
exactly 38 files with 81 already formatted, all four strict C++20/OpenMP builds pass, and the
protected inventory hash remains
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

### Interpretation and next frontier

B52 answers the fixed-orbit question completely enough to change direction. The favorable
`Gamma>1` condition is transient on this explicit `lambda=20` orbit; extending its enclosure
cannot extend this `Gamma>1` window into an all-time certificate. This does not exclude another
parameter choice or packet. The certified orbit itself remains globally smooth by its 2D3C
structure, so the reversal is not singular behavior.

The next proof target should leave the invariant 2D3C subspace. Use the large separated positive
and negative margins, rather than the near-zero bracket margins, to derive a quantitative
short-time stability radius around the explicit orbit in a strong Sobolev norm. Then choose an
explicit rational divergence-free perturbation with nonzero vertical wave number inside that
radius. A successful certificate would produce an open set containing genuinely 3D data whose
diagnostic passes from `Gamma>1` to `Gamma<1` while the solutions are known smooth on the short
interval. It would still be a local neighborhood theorem, not a continuation theorem, blowup,
global regularity, or a Clay solution.

B52 itself is one fixed smooth 2D3C sign-reversal theorem. It proves no centered P1 or critical
Morrey estimate, no genuinely-3D neighborhood result, no arbitrary-data regularity or singularity,
and no solution of the Clay problem.

## 2026-08-27 — Breakthrough 53 leaves the 2D3C subspace

### Why this attempt was different

B52 left two widely separated sign margins on one globally smooth 2D3C orbit. The next attempt did
not tighten the near-zero root or increase the Taylor order. It treated the exact orbit as a base
solution and asked whether an explicit continuum stability ball could carry one positive and one
negative observation to data outside every planar Fourier-support subspace.

Two tempting shortcuts were rejected during derivation. A Fourier `W_2` algebra closes the
diagnostic transfer cleanly but does not immediately close the full dynamical difference estimate.
Conversely, using dissipation as though it controlled `||B^(3/2)W||_2` would introduce a false
low-frequency gap for arbitrary nearby data. The successful route keeps both the energy and
dissipation pieces in one exact identity.

### Scaled Hilbert stability

Set

```text
L=2197,             S_H=19/20000000000,
H=-Delta/L^2,       B=I+H,              v=u/L.             (B53.J1)
```

Max-norm shell counting gives

```text
sum_k(1+|k|^2/L^2)^(-2)
 <=32L^3+12L^2+20L/3+1
 =1018205748875/3,
582582^2 < 1018205748875/3 < 582583^2.                      (B53.J2)
```

Thus `C_L=582583` is a rational Fourier embedding constant. The weight inequality

```text
sqrt(b(p+k)) |k|/L <=b(p)/2+2b(k),
b(k)=1+|k|^2/L^2,                                          (B53.J3)
```

and the norm-one Leray projector give

```text
||B^(1/2)N_L(f,g)||_2 <=C_N||Bf||_2||Bg||_2,
C_N=5C_L/2.                                                 (B53.J4)
```

The literal horizontal packet obeys

```text
V_shape=2(10alpha^2+10+30epsilon^2)<49.
```

All five horizontal modes have `H` eigenvalue ten. Combining their exact cap with the B52
vertical center and tail gives

```text
M_0=77rho+(C_p+K_Y S_H^7)/L
   ~=4814.76084815.                                         (B53.J5)
```

For `W=v-v_46`, write `R=||BW||_2` and `Z=||H^(1/2)BW||_2`. The endpoint identity is

```text
||B^(3/2)W||_2^2=R^2+Z^2.                                 (B53.J6)
```

Pairing the Galerkin difference equation with `B^2W`, retaining the `R` term rather than replacing
everything by `Z`, and applying Young gives under `R<1`

```text
R'<=KR,
A=C_N(2M_0+1),
K=A+A^2/2,
N=ceil(KS_H)=93452058075.                                  (B53.J7)
```

Since `e<4`, the symbolic physical initial radius

```text
delta_0=2^(-(2N+111))                                      (B53.J8)
```

propagates to a physical error strictly below `2^-111`. The proof never constructs the enormous
denominator. Galerkin bounds are cutoff-independent; compactness, lower semicontinuity, local
`H^2` uniqueness, and the bounded-`H^2` continuation alternative produce the actual strong
solution through `S_H`.

### Exact diagnostic radius

The physical base cap is

```text
U_H=LM_0
   =77rho L+C_p+K_Y S_H^7
   ~=10578029.58338479.                                    (B53.J9)
```

For a physical Hilbert error `eta`, the complete primitive ledger is

```text
r_2=2U_Heta+eta^2,
r_3=3U_H^2eta+3U_Heta^2+eta^3,
dE=r_2/2,       dX=L^2r_2,       dP=L^4r_2,
dT=L^3C_Lr_3,   dF=LC_Lr_3.                                (B53.J10)
```

The stretching bound has no missing factor two: on a zero-sum triad,
`xy(x+y)<=(1+x^2)(1+y^2)` moves two derivative weights into the two Hilbert factors and leaves one
coefficient in the `l1` embedding. The flux bound needs no `q` loss because the sharp projector is
an `l2` contraction.

The actual signal and gamma errors retain all six and five product groups, respectively, and P2
retains both terms. Exact replay at the earlier point `s=1/(2e9)` and the later slab
`[8.125e-10,8.126e-10]` proves

```text
eta=2^-100:  negative H margin fails,
eta=2^-101:  all margins pass,
eta=2^-110:  promoted conservative radius passes.          (B53.J11)
```

At `2^-110`, the negative-slab `dH/|H_base|` ratio is about `1.48591e-3`; the positive ratio is
about `5.27e-6`. The resulting endpoint orientations are roughly

```text
Gamma_positive-1 >=3.47806e-5,
1-Gamma_negative >=4.66033e-8.                              (B53.J12)
```

All acceptance comparisons are exact Fractions. The decimals only orient their scale.

### Recentered genuinely 3D open ball

A ball centered on the planar B46 datum would contain genuinely 3D data but would not consist
entirely of such data. The proof therefore recenters. Add Hermitian coefficients with real
polarization `(1,0,0)` at `+-(0,0,1)` and amplitude

```text
eta_3=delta_0L^2/[8(L^2+1)].                               (B53.J13)
```

Together with the two old modes

```text
p_-=(-3L,-L,0),       p_+=(-3L,L,0),
det(p_-,p_+,k_3)=-6L^2.                                    (B53.J14)
```

The shear has physical `R_L` norm squared `delta_0^2/32`. The ball of radius `eta_3/4` around the
perturbed center stays inside the base-centered `delta_0` ball and retains the exact rational lower
bound

```text
[3L^2/(32(L^2+1))]delta_0>0                                (B53.J15)
```

on its clearance from every planar subspace. Every nonhorizontal plane omits at least one large old
Hermitian mode pair. Direct convolution also produces a nonzero mixed interaction on 20 modes,
including the recorded coefficient at `(-3L,-L,1)`, so the transverse shear is not a decoupled
label.

### Falsification, gates, and exact boundary

Root review repaired a fractional shell-count field, a missing `L^2/(L^2+1)` clearance factor,
the Euclidean/max-shell description, and an unsupported first draft of a `Gamma=1` crossing. A
hostile reviewer then forged synchronized diagnostic terms and margins that the first Pydantic
models accepted. The final models embed their source enclosures and primitive errors and recompute
all 6/5/2 terms and both margin tuples. Direct replay rejects both synchronized forgeries.

Two final hostile reviews returned `PROMOTABLE` on hashes

```text
62859050218c1d248db270e44cd3a7f5bb8406aae30d1e5881f52207317140a7  proof
d768eb6ba76e45791ab87e9717a8108e7b324162f32c627fbec44f2fc1ce0d57  test
```

at theorem commit `53db54b6107cab6deab8db41240491022067a860`. Focused B53 passes 8 tests.
The complete endpoint has 101 modules and 880 collected tests; the 32-way replay gave 879 passes
and the unchanged expected opt-in skip. Ruff is clean, strict mypy passes 120 Python files,
`git diff --check` is clean, the historical format diagnostic remains exactly 38 files with 82
already formatted, all four strict C++20/OpenMP builds pass, and the protected inventory hash
remains `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

Every datum in the promoted open ball is genuinely three-dimensional and has a unique strong
solution on the short interval. Each solution has `Gamma>1` at the earlier point, `0<Gamma<1` on
the later slab, and at least one intervening `H_gamma=0`. The current ledger does not preserve
`T>0` on the whole bridge, so it proves no `Gamma=1` crossing. It also proves no P1, persistence,
arbitrary-data continuation, blowup, global regularity, or Clay result.

The next bounded target is the missing denominator-positive bridge. Subdivide
`[1/(2e9),13/(16e9)]`, certify the base `T>0` and `X>0` margins on every slab, and transfer them
with the already promoted `2^-110` radius. If that closes, continuity upgrades the two observations
to at least one actual `Gamma=1` passage for every datum in the genuinely 3D open ball, still only
on the known-smooth interval.

## 2026-08-27 — Breakthrough 54 certifies the genuine Gamma-one passage

### The logical gap and a hostile counterexample

B53 established opposite signs of `H_gamma=PG-X^2T` at two observations. That alone did not imply
a crossing of the quotient `Gamma=PG/(X^2T)`, because a zero of `H_gamma` could coincide with a
zero denominator. A deliberately simple continuous counterexample makes the gap concrete:

```text
X(t)=P(t)=1,       T(t)=t^2,       G(t)=-t+t^2/2.
```

On `[-1,3]`, `Gamma(-1)=3/2>1` and `Gamma(3)=1/6<1`, while the only intervening zero of
`H_gamma=-t-t^2/2` is `t=0`, where `T=0`. This toy model is not a Navier--Stokes trajectory; it is a
logic test proving that endpoint signs and continuity of `H_gamma` were insufficient. The next
attempt therefore targeted `X,T>0` on the entire bridge and nothing broader.

### One slab closes the bridge

The bridge is

```text
I=[a,b]=[1/2000000000,13/16000000000],
S_H=19/20000000000.                                       (B54.J1)
```

Contrary to the expected subdivision campaign, direct exact Horner evaluation of the B51
sixth-order center retains enough margin across the whole interval. Recompute the B52 tail at the
common horizon, including the complete quadratic difference

```text
D=2C_p K_Y b^5+K_Y^2 b^12.                               (B54.J2)
```

If `X_c^-` and `tau_c^-` are the center interval lower endpoints for `X` and `tau=T/s^2`, the
base-orbit enclosures are

```text
X_46^-=X_c^- -b^2L^2D,
tau_46^-=tau_c^--(L^4C_comm/2)D.                          (B54.J3)
```

Exact `Fraction` arithmetic gives

```text
X_46^->3*10^19,              tau_46^->4*10^26.            (B54.J4)
```

The B53 exponent-110 state radius and physical base cap reproduce

```text
r_2=2U_Heta+eta^2,
r_3=3U_H^2eta+3U_Heta^2+eta^3,
dX=L^2r_2<1/10^19,
dT=L^3C_Lr_3<1/500.                                       (B54.J5)
```

The most error-prone step is the quotient conversion. B52 bounds `T/s^2`, while `dT` is an error
for unquotiented physical `T`. Because `s>=a`, the uniform transfer is

```text
T(u(s))>=a^2tau_46^- -dT
       >10^8-1/500
       =49999999999/500>0,                                (B54.J6)
```

not `tau_46^- -dT` and not a lower estimate based on the right endpoint square. Likewise

```text
X(u(s))>3*10^19-1/10^19>0.                                (B54.J7)
```

Thus no subdivision is needed and both denominator factors stay positive uniformly over the same
B53 ball.

### Quantifiers and the passage theorem

The phrase “datum in the open ball” now explicitly means a real mean-zero divergence-free datum
in the relative `H^2` ball. For each such datum, B53 provides one unique strong solution through
`S_H`, a strict positive `H_gamma` orientation at `a`, and a strict negative orientation at `b`.
The diagnostic maps are continuous on `H^2`, and (B54.J6)--(B54.J7) keep `X^2T>0`. Therefore

```text
Gamma-1=H_gamma/(X^2T)
```

is continuous and changes sign. For every datum `u_0` there exists a datum-dependent
`s_*(u_0)` in `(a,b)` with `Gamma(s_*(u_0))=1`. The order of quantifiers is

```text
for every datum there exists a crossing time,
```

not a universal time shared by the ball. The theorem does not assert uniqueness, monotonicity, or
a first crossing. At a crossing, `PG=X^2T` and positivity of `P,X,T` force `G>0`, so a separate
bridge-wide `G` enclosure is unnecessary.

### Red-green certificate and hostile repair

The first permissive certificate accepted a synchronized forged margin, producing the intended red
test: `DID NOT RAISE ValidationError`. The final frozen Pydantic models reconstruct the literal
bridge and common horizon, the B52 `DiagnosticEnclosure`, the B53 `PrimitiveErrors`, all four
lower bounds, both endpoint orientations, and the gap-free slab cover. A first implementation used
`zip(..., strict=True)` for adjacent intervals of intentionally unequal lengths; replacing it with
`itertools.pairwise` fixed the root cause.

Mutation tests now reject synchronized stored-margin forgery, the right endpoint square, a stale
exponent 109 with synchronized margins, a wrong slab count, forged minima, and forged endpoint
orientations. One hostile scope review found that the draft phrase “every datum in `O`” could be
read as including inadmissible ambient `H^2` points. The proof was repaired to define the relative
phase space explicitly, and the phrase is locked by the test. Three independent final reviews
returned `PROMOTABLE`: one rederived every scale factor and lower bound, one audited the geometry
and quantifiers, and one attacked the certificate.

The theorem checkpoint and frozen hashes are

```text
94a6ada1db7fa5d4c917866c1707215ac41bfec5  theorem commit
43ed4dbf4f54bdfaac019e3ead062efa4b027bd7dc40a89072349c7be3b9b6de  proof
48951ddf103907464d523decb4e8f2eddd3b1fc194339157113fac1e8d66e2b4  test
```

Focused B54 passes 6 tests; the adjacent B52--B54 suite passes 24. The complete endpoint has 102
test modules and 886 collected tests; the 32-way isolated replay gives 885 passes and the unchanged
expected opt-in skip. Ruff is clean, strict mypy passes all 121 Python files, `git diff --check` is
clean, the historical format diagnostic remains exactly 38 files with 83 already formatted, and
all four native verifiers rebuild under strict C++20/OpenMP warnings-as-errors.

The Pydantic scan initially used its default output path and overwrote the protected untracked
inventory. The hash gate detected the drift before documentation was sealed. The exact prior bytes
were restored from the run's sealed temporary backup, the required SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a` was reverified, and the final
scanner was rerun with an explicit temporary output path. The general scanner reports 121 files,
2,783 functions, and 123 annotation review sites. The Pydantic scanner reports 121 files, 168
models, 1,159 fields, and the same three pre-existing findings.

### Exact boundary and next frontier

B54 is an E5 continuum theorem for a literal short-time `Gamma=1` passage on every admissible
datum in one open ball consisting entirely of genuinely three-dimensional data. It is not a
Galerkin-only or floating-point-trajectory statement.

It is also not a Clay solution. The crossing happens on an extremely short interval already
covered by strong local well-posedness. It supplies no P1 or critical Morrey estimate, no
long-time persistence, no arbitrary-data continuation mechanism, and no singularity or global
regularity theorem. Although the ball has positive distance from every rotated planar
Fourier-support subspace, this does not prove that it lies outside every other symmetric or
perturbative globally regular class.

The next attempt should remove the infinitesimal-transfer character of B53. Choose a fixed rational
transverse amplitude independent of `delta_0`, require a predeclared positive relative distance
from every planar Fourier-support subspace, and generate the full three-dimensional mixed-mode
Taylor recurrence directly. Then seek exact positive and negative `H_gamma` margins, a
denominator-positive bridge, and only afterward a new open-ball stability theorem. Failure at the
first exact inequality should be recorded rather than hidden by making the transverse amplitude
symbolically microscopic.

## 2026-08-27 — Breakthrough 55 replaces infinitesimal transfer by a fixed 3D center

### Frozen departure before the search

The transverse amplitude was frozen at `A=1` before computing any sign window. The datum is the
literal B46 `lambda=20`, `rho=61`, `L=2197` field plus the Hermitian shear at `+-(0,0,1)` with
polarization `(1,0,0)`. It has 22 occupied modes and 40 complete mixed interactions. Pair-plane
enumeration in the physical norm `R_L=||(I-Delta/L^2)u||_2` gives

```text
relative distance squared >10^-14,
absolute distance squared =46596189552200/23298085122481>2.   (B55.J1)
```

This closes the main conceptual weakness of B53--B54: the center itself is quantitatively away
from every rotated planar Fourier-support subspace, independently of any stability radius.

### The failed shortcut and finite-center repair

The first commutator draft tried to treat the individual curl-polarized term
`P(p cross curl e)` as skew. An exact `L=2` counterexample gives weighted pairing `9/2` and
unweighted pairing `2`, so that shortcut is false. A hostile audit also caught the scaling identity

```text
P(v cross curl v)=Q(v,v)
```

as written: the correct statement is `L^-1 P(v cross curl v)=Q(v,v)` for
`Q=-(1/L)P(v dot grad v)`.

The valid route uses the complete advective polarization. Commute `B=I+H` through `Q(p,e)`, cancel
only `<Be,Q(p,Be)>`, estimate the shifted commutator symbol, and retain `Q(e,p)`. The exact center
moment

```text
C_mix[p]=sum_m |p_m|_box
 *(h_m/2+2rho_m+2rho_m(1+h_m))                         (B55.J2)
```

then gives a cutoff-uniform bound linear in the center, with no dissipation loss. The quadratic
self-error is separately absorbed below `1/5825830`.

### Full sixth-order recurrence and exact tail

For `v=u/L`, `s=L^2t`, the ordinary Taylor coefficients satisfy

```text
(d+1)c_(d+1)=-Hc_d+sum_(i+j=d)Q(c_i,c_j).
```

The exact support counts are

```text
22, 154, 970, 4912, 20246, 70040, 209004.                   (B55.J3)
```

The order-six convolution is the expensive step and was split deterministically over 32 forked
workers. Exact moment sums were initially formed as giant rational inner products through degree
12. That route was correct but computationally perverse: unrelated projection denominators
created enormous common denominators. The repaired verifier computes the sign-sensitive degrees
zero through six exactly and encloses all higher quadratic and cubic degrees with weighted Wiener
majorants. Each nonnegative moment summand is rounded upward to the rational grid `10^-40`; no
floating value enters a proof inequality.

The residual vanishes through degree five. Degrees 6--12 give

```text
integral_0^S ||Br6|| ds <1.346e-36,
(C_mix+1/4)S<9.585e-5,
sup ||B(v-p6)||<1.346e-36,
sup R_L(u-Lp6)<2.957e-33.                                  (B55.J4)
```

The physical tail is only about 0.75 percent of `2^-101`. The proof treats the Galerkin residual
as `-P_Nr6`, regularizes division at zero, and explicitly passes the uniform `H^2/H^3` ledger to
the strong solution by compactness and continuation.

### Exact diagnostic reversal

The first floating scout was badly cancellation-contaminated: it even reported the wrong sign for
the launch derivative of `H_gamma` and overestimated the first flux derivative by about two
orders of magnitude. Those decimals were discarded. Direct exact launch reconstruction gives
positive first derivatives of `T,F,G,H_gamma` and the full rational interval certificate gives

```text
H_gamma(5e-10) in (4.3761e42,4.3808e42),
H_gamma(8.125e-10) in (-2.3088e40,-1.8467e40).             (B55.J5)
```

One exact bridge slab retains

```text
X>3.4677e19, P>1.6740e27, T>1.0467e8,
G>7.5182e19, P2>1.0041e27.                                 (B55.J6)
```

This proves a literal fixed-center `Gamma=1` passage. A hostile audit found that the prototype only
logged failed conditions and could create reversed intervals from a negative sentinel tail. The
final runner instead raises on every failed denominator, bootstrap, radius, interval order, or
sign condition.

### A different stability mechanism

Using the old generic difference estimate around this large center would have recreated B53's
astronomical exponent. The new argument writes the actual orbit as `v=p6+e0`. The finite part uses
`C_mix[p6]`; the certified infinite tail enters only through
`beta=C_N sup||Be0||`, which is about `2e-30`. For a physical target `eta`, the difference bound is

```text
R(s)<=R(0)/(1-aS),
a=C_mix+2beta+C_N eta/L.                                  (B55.J7)
```

The diagnostic ledger itself chooses the largest passing dyadic target:

```text
eta=2^-106 passes,           2^-105 fails,
aS<9.585e-5,
eta(1-aS)>1.2324e-32.                                      (B55.J8)
```

This replaces an exponent near `2*93452058075` by 106. Here the ball is relative to the real
mean-zero divergence-free `H^2` phase space. Since the initial radius is below one and the exact
squared planar clearance exceeds two, every admissible initial datum in the new ball has positive
distance from every planar Fourier-support subspace.

### Evidence architecture and exact boundary

The first certificate design would have made one nine-minute pytest mandatory. The final design
separates a fast semantic replay from the explicit full replay. The committed artifact stores
exact scalar ledgers and full-field digests. Pydantic validators rebuild all residual, primitive,
product, maximal-radius, and stability relations; synchronized mutations are rejected. The full
command rebuilds all 209004 order-six modes and byte-compares the canonical artifact. The artifact
hash is corruption evidence, not a substitute for regeneration.

B55 is a substantial local mechanism theorem, not an answer to global Navier--Stokes regularity.
The whole passage lies inside a certified strong-solution interval of length `9.5e-10` in scaled
time. There is still no P1 or critical Morrey estimate, no long-time persistence, no arbitrary-data
continuation criterion, no blowup theorem, and no Clay solution.

### Frozen checkpoint and integrated gates

The theorem commit is

```text
5015d6e97817c407e45f2f89c1cafe8e704f6629.
```

The frozen hashes are

```text
fc87f8fc64d36ddb8a1b41059c687868986d9335656e69c988f2471efd67e679  commutator proof
b120cc9bea962d0721af6034e3781eb1528599c2f60212fcaa7774d591a8b133  commutator test
17afc015eb92c0066423d0e15b5a3f6d5e98a26fd11d16b70507173a22cb9aed  passage proof
e7259df9b8e9865194d57656690e785e8ae3453aa5c07c166eb4a53df3cffdd9  full generator
c144e3d192c2ac5296899a62aca85f90ee28a1c88283d6e3074d135e80385dc4  passage test
9d36c00fd54bbf4e605e4ea20e5de3f9a519ce10eb6d022a9471f567fcfaab8d  certificate
```

The two focused B55 modules give 11 passes, and B51--B55 gives 35. Collection finds 104 test
modules and 897 tests. The established 32-way isolated-module endpoint has 896 passes and the
unchanged one expected opt-in skip; every process exits zero. Ruff and `git diff --check` are
clean. Strict mypy passes 124 Python files. The diagnostic format endpoint preserves the exact
38-file historical baseline and reports 86 already-formatted files. The strict README audit passes,
and all four seven-, eight-, nine-, and ten-representative C++ verifiers rebuild under C++20,
OpenMP, shadow warnings, and warnings as errors.

The general scanner reports 124 parsed files, 2,855 functions, and 129 incomplete-annotation review
sites. The Pydantic scanner reports 124 files, 172 models, 1,208 fields, and the same three
pre-existing findings. Both outputs were written under `/tmp`; the protected inventory remains at
SHA-256 `12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

Three final hostile reviews independently ran the full no-write generator from the frozen bytes,
reproduced every support count through 209,004, and byte-matched the 661,614-byte certificate. All
three returned `PROMOTABLE`. Their scope boundary is identical: fixed short-time center/open-ball
only, with no P1, persistence, arbitrary-data continuation, crossing uniqueness or monotonicity,
blowup, global regularity, or Clay claim.

## 2026-08-27 — Breakthrough 56 excludes periodic B55 recurrence

### The scaling idea and the first hidden boundary

The first attempt after B55 was to iterate its passage under the exact same-torus symmetry

```text
u^(m)(x,t)=m u(mx,m^2t),       m in the positive integers.    (B56.J1)
```

Integer `m` is mandatory because `x -> mx` must cover the torus. Direct exact reconstruction on a
nonstationary B55 sample gives the power ledger

```text
E,X,P,T,F,G,H_gamma,P2
 ->m^2,m^4,m^6,m^6,m^4,m^8,m^14,m^6,                       (B56.J2)
```

while `Gamma` is invariant and physical time shrinks by `m^-2`.

The tempting statement that the B55 full open ball simply grows by `m` was false. The identity
`R_(mL)(D_mf)=mR_L(f)` maps the original ball only onto the relative phase space supported on
`m Z^3`. That is a proper closed subspace. Arbitrary off-sublattice modes see the full-lattice
algebra constant at `mL`, which grows like `m^(3/2)`. The proof records the sublattice corollary and
explicitly refuses a scale-invariant full-space radius.

### Exact rigidity instead of attenuated copies

For the general ansatz `w(x,t)=a u(nx,bt)`, the heat and nonlinear residual coefficients are

```text
b-n^2,                 an-b.                               (B56.J3)
```

The first proof draft incorrectly set them separately to zero merely because both fields were
nonzero. Two hostile reviewers independently rejected that step. The repaired exact engine shows

```text
|supp u_*|=22,
|supp N(u_*)|=136,
|supp N(u_*) minus supp u_*|=132,                          (B56.J4)
```

with a nonzero witness at `(-8788,-6591,0)`. The off-support residual forces `an=b`; then a nonzero
heat mode forces `b=n^2`. Thus the only nondegenerate unit-viscosity copy has `a=n`. Amplitude
attenuation changes the equation and cannot make the B55 dilates summable.

### Two finite-energy obstructions

An exact return `u(T)=D_m u(0)` would require `E(T)=m^2E(0)`, contradicting the viscous energy
identity for every nonzero datum and `m>1`. The B55 launch ball has the quantitative state floor

```text
E(w)>=m^2(E_*-r_*^2)/2.                                   (B56.J5)
```

so one finite-energy trajectory cannot enter those balls at unbounded scales.

The bridge itself gives the stronger counting obstruction. Inflating by the complete B55 target
still leaves `X>3e19`, and its base physical duration is exactly

```text
1/15445788800000000.                                      (B56.J6)
```

Therefore every complete scale-`m` bridge consumes more than `1942m^2` from the energy budget.
The exact frozen lower endpoint is approximately `2245.1217091m^2`. On pairwise disjoint passage
intervals,

```text
1942 sum_j m_j^2<E(0).                                    (B56.J7)
```

This excludes infinitely many complete B55 recurrences even if their scales stay bounded.

### Why superposition is not a shortcut

Critical dilates have squared homogeneous `H^r` cost `m^(2r+2)`. Same-torus dilation replicates the
packet, so there is no Euclidean localization-volume gain. Exact convolution also finds 360
nonzero cross modes for each disjoint-support scale pair `(2,3)`, `(3,5)`, and `(5,7)`.
Superposition is not a solution.

The worker's next-center scout is deliberately not promoted as theorem evidence. It reports that
the natural `m=2,a=1` two-scale center misses the existing high-scale B55 ball and fails the low
`P2` chart. A predeclared attenuated composite with `a=1/9` reportedly passes both launch charts,
but it is not a dilation solution and must be independently rebuilt from literal Fourier fields.
Its reported exact support growth through order four is already
`44,658,7478,58142,341258`; a full order-six run is not authorized without a measured order-five
memory gate.

### Frozen theorem and next falsifiable attempt

The theorem commit is `f1b449336f95482b6ea22ba6b2fe7fa6e2ef6b02`. Frozen hashes are

```text
f495e4f0a7d8a80a082795b94a061aa284899d00f4b9fbe2172ea271afc18728  proof
d76a84cedc28b2d86506e2e421ddca298844d3152e4ff159a0fc6ec0f0bcbfbb  test
```

Focused B56 gives 9 passes and B55--B56 gives 20. Ruff and strict mypy over 125 Python files pass;
collection finds 906 tests. Two final hostile reviews returned `PROMOTABLE` after the support-
independence and synchronized-forgery repairs.

B56 is a rigorous route exclusion, not a Navier--Stokes solution. The next attempt must directly
prove or reject a finite attenuated two-scale composite center, then explain how any finite result
could connect to a critical continuation estimate. No P1, persistence, arbitrary-data
continuation, blowup, global regularity, or Clay claim follows.

### Integrated endpoint

Collection has 105 modules and 906 tests. The 32-way isolated-module replay gives 905 passes and
the unchanged expected opt-in skip; the slowest historical exact module finishes in 748.95
seconds. Ruff, strict mypy over 125 files, and `git diff --check` are clean. The format diagnostic
retains exactly 38 historical files and reports 87 already formatted. All four native verifiers
compile with C++20, OpenMP, strict warnings, shadow warnings, and warnings as errors. The README
audit is `PASS`.

The general scanner was redirected to `/tmp/b56-python-inventory.json` and reports 125 parsed
files, 2,881 functions, and 133 incomplete-annotation review sites. The Pydantic scanner was
redirected to `/tmp/b56-pydantic-inventory.json` and reports 125 files, 176 models, 1,244 fields,
three findings, and no parse errors. The findings remain the two unrelated experimental
`model_construct` sites and the deliberately nullable B51 `failed_slab`. The unrelated root
inventory was not touched and remains at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

## 2026-08-27 — Breakthrough 57 directly certifies the attenuated two-scale center

### The route B56 left open

B56 excluded recurrence by exact periodic dilation, but deliberately did not exclude a new datum
containing two coupled scales. The next candidate was frozen before inspecting any later Taylor
sign:

```text
U_a=u_*+aD_2u_*,       L_c=4394,
q_1=8788,               q_2=17576,
a=1/9.                                                     (B57.J1)
```

The two launch supports are disjoint, so `U_a` has 44 modes for nonzero `a`. They are not
dynamically decoupled: literal exact convolution produces 358 mixed nonlinear modes. The
subsequent trajectory must therefore be reconstructed as one solution; it cannot be imported from
two B55 orbits.

The natural composite `a=1` fails twice. As a perturbation of the high packet, its low component
has adapted norm greater than one, while the dilated B55 ball has radius about `2.46e-32`.
Independently, its low-cutoff P2 margin is below `-6.3282e28`. Translation phase cannot repair the
norm obstruction.

Disjoint Fourier support makes the low-cutoff P2 margin affine in `a^2`. Its exact positive root is

```text
theta_P2
=7950238719677511202612040348520772124596895878366596959447
 /509003010771469694626870827290486708229579499497419958994240
=0.015619237119300617... .                                (B57.J2)
```

Exact rational comparison gives `(1/9)^2<theta_P2<(1/8)^2`. The predeclared `1/9` therefore
passes both cutoff charts, while `1/8` fails the low chart. At launch, both charts have
`T=F=G=H_gamma=0`, positive `T'`, `G'`, `H_gamma'`, negative `F'`, and positive P2. Because
`Gamma` is undefined at launch, this establishes only a punctured positive orientation and not a
launch-time diagnostic value.

### The 32-core recurrence and the coefficient defect

The normalized order-four recurrence produced the exact support sequence

```text
44, 658, 7478, 58142, 341258.                             (B57.J3)
```

The clean 32-worker replay took `453.716985699255` seconds. Process-tree telemetry observed peak
aggregate PSS `27,596,119,040` bytes with `119,433,383,936` bytes available at launch. Aggregate
RSS reached `112,010,153,984` bytes but double-counted fork-shared pages. The field digests are

```text
2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608
d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df
1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555
585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a
20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64. (B57.J4)
```

The first tail draft had a material analytic defect: it squared the finite-center commutator
coefficient. Hostile review caught the error before promotion. The repaired theorem uses the
linear bound

```text
C_mix(H)=2 sum_(n=0)^4 M_(3,n)H^n.                        (B57.J5)
```

At `H=13/4,000,000,000`, the full-lattice constant and nonlinear constant are
`C_lat=1,647,721` and `C_N=8,238,605/2`. Exact replay gives

```text
C_mix=54241.42899286054...,
D=1-(C_mix+1/4)H=0.9998237145432732...,
Y_4=1.964767816469118e-24 <1/16,477,210.                  (B57.J6)
```

The physical state tail is below `8.64e-21`. The validator reconstructs the cap from the frozen
Wiener ledger, reconstructs the entire tail tuple, and rejects synchronized changes to the
claimed constants. Since order four already closes, the planned order-five memory gate is not
needed.

### The inherited two-passage hypothesis fails exactly

The second clean 32-worker replay constructed both cutoff diagnostic ledgers in
`470.880510953255` seconds and observed peak aggregate PSS `18,193,119,232` bytes. On the entire
predeclared high and low windows, all six required signs are positive:

```text
q_2: [1/2,000,000,000, 13/16,000,000,000],
q_1: [1/500,000,000,   13/4,000,000,000].                 (B57.J7)
```

The right-endpoint `H_gamma` intervals remain strictly positive:

```text
q_2: (6.362939862e59,6.362939864e59),
q_1: (4.940677067e60,4.940677142e60).                     (B57.J8)
```

Thus the B55-inspired down-crossing schedule is false for this composite. This is important
negative evidence, not a failed run to hide: each whole window instead certifies `Gamma>1`. It
does not exclude a later crossing.

The launch, recurrence, and diagnostic commits are `1f19243`, `89395b1`, and `e9ba7d1`. Their
principal certificate hashes are

```text
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097  launch proof
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d  launch test
42451755ee0aac6691fc996a9a7869eee251fd57c50e06cf192cdf77aa60139e  quartic certificate
22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555  diagnostic certificate
```

Each promoted layer received two independent final hostile reviews. All returned `PROMOTABLE`
after the linear-coefficient repair and exact fail-closed reconstruction.

## 2026-08-27 — Breakthrough 58 finds a common two-cutoff supercritical window

### A stronger theorem hiding inside the obstruction

Although the proposed down-crossings failed, the two positive windows suggested a different exact
question: can both cutoff diagnostics be proved supercritical at the same times along this one
solution? No new field replay was necessary. The B57 certificate already freezes the five exact
Taylor fields, all Wiener moments, residual moments, and both primitive ledgers.

At the predeclared extended horizon `S=1/100,000,000`, recomputation gives

```text
C_mix(S)=54241.48779334941...,
D(S)=0.9994575826220665...,
Y_4(S)=5.42068110544246e-22 <1/16,477,210,
L_cY_4(S)=2.381847277731417e-18.                           (B58.J1)
```

The high bridge `[5e-10,S]` retains

```text
X>4.1527584578e19,       P>2.9966850064e27,
T>4.7270522893e16,       G>1.3069107475e32,
H_gamma>3.8997382263e59, P2>9.8318406780e27.              (B58.J2)
```

The low bridge `[2e-9,S]` retains

```text
X>4.1527584578e19,       P>2.9966850064e27,
T>1.9204446432e17,       G>1.0147013681e33,
H_gamma>3.0390742146e60, P2>2.1044621863e26.              (B58.J3)
```

Their intersection is `[2e-9,1e-8]`. Consequently, for every time in that common interval,

```text
Gamma_(q_1)>1 and Gamma_(q_2)>1.                           (B58.J4)
```

This is the strongest promoted statement in the two-scale packet: simultaneous scale-indexed
supercritical efficiency along one exact genuinely three-dimensional solution launched from the
44-mode center datum. It is not a comparison between separately dilated solutions.

The theorem commit is `5802748`. The proof hash is
`df244ca09434fb682fb9524f1f29d0d6c378a7116a0d10d8bc565084472ced13`, and the executable hash is
`a6e255b7876b487d2cc3109fe21915ff1942440f7244559bae4f41f12eb11e6a`. Two independent hostile
reviews returned `PROMOTABLE` on those final bytes.

### Exact boundary and next attempt

B58 is local and center-only. It gives no `Gamma=1` crossing, repeated passage, open-ball transfer,
P1 or critical Morrey estimate, arbitrary-data continuation criterion, singularity or blowup,
global regularity, or Clay solution.

A scalar scout indicates that the quartic center's `H_gamma` remains positive beyond the certified
horizon, but the rigorous global-Wiener enclosure for `T` loses its sign before `s=10^-7`. The next
falsifiable attempt should keep the sealed fields and sharpen only the diagnostic remainder:
partition by Fourier mode and cutoff geometry, exploit exact cancellations in the targeted
`T/G/H_gamma` contractions, and compare that mode-aware tail with a scalar-only order increase.
The first route that retains a sign with a smaller independently replayable certificate should be
promoted. If neither route improves the horizon, the loss-of-sign inequality must be recorded as
the next exact obstruction.

### Integrated B57--B58 documentation endpoint

The B55--B58 adjacent semantic replay returns `32 passed in 34.53s`; the B57--B58 subset was also
independently replayed as `23 passed in 11.64s`. Repository collection finds 929 tests. These
commands do not invoke the expensive `--write`, `--scout`, or raw-ledger generator paths; the
committed 32-core telemetry and canonical field digests remain the regeneration evidence.

Targeted Ruff passes, strict mypy reports no issue in 131 Python files, `git diff --check` is clean,
and the strict README audit reports no structural or local-target finding. All six promoted hashes
were recomputed from current bytes. The unrelated root inventory remains untouched at SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

## 2026-08-27 — B67 extracts the cubic stretching covector

B67 reconstructs

```text
g_3[e]=D^2S(c_0)[c_3,e]+D^2S(c_1)[c_2,e]
```

from the committed B66 chain. The unit coefficients are independently checked by exact
interpolation. The complete pair census is `2,558,248+4,920,524=7,478,772`; 702 zero records cancel
exactly. The final direct-`L2` covector has 430,358 signed nonzero modes and digest
`6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb`. Primary 128-task and replay
191-task partitions agree, as do pair lookup, stock convolution, and direct pairing. The exact
adapted norm gives the strict ceiling `793,324,980,405,253,813,937`.

The cubic transfer replaces only B66's stretching radius:

```text
epsilon_T=L^3(K_0+sK_1+s^2K_2+s^3K_3)Y
 +L^6C_lat(6A_0Z_ge4Y+6z_1Z_ge3Y+3Z_ge2^2Y+3(A_0+Z)Y^2+Y^3). (B67.J1)
```

At `s=3.604850e-6`, the exact B66-minus-B67 improvement is positive with digest
`d402c8357b013353435bd4104fa2717f0c41e0358bdd19cf579838bb9fe11bb5`. Seven gap-free slabs extend
the common two-cutoff window through `3.637404e-6`. Every accepted box checks `T_->0` before the
32-vertex lemma. The adjacent slab and point box retain positive `X/P/G/P2` but have a `T` straddle;
they contain no vertex model and make no `H_gamma` claim.

The theorem is commit `132aae3`; proof/test hashes are
`8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862` and
`1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4`. Two full author attempts each
returned seven passes plus one correctly fail-closed forgery whose test expected an over-specific
Pydantic message. After expectation-only repairs, the independent frozen-byte run returned
`8 passed in 2543.16s (42:23)` and `PROMOTABLE`; start/end proof, test, and protected inventory hashes
matched. Ruff, formatting, strict mypy over 140 Python files, diff checks, and 988-test collection
pass.

### B68 pilot frontier

The exact order-four support inventory has `81,236,769` raw records, 4,441 zero records, and 932,105
representative output modes. Hermitian pairing reduces the nonzero arithmetic to `40,616,164`
representative records. The self term uses one `C(p,q)` for each unordered off-diagonal pair and
`3|p|^2(u cross J_pu)` on the diagonal.

The first streaming proposal had two defects before execution. Its canonical digest order was
reversed: sorted signed bytes require negative conjugates in reverse representative order first,
then representatives forward. Its 70.3 GiB estimate was arithmetic-consistent but not a bound,
because retained coefficients/curls, IPC copies, projection coexistence, and large-integer
temporaries were unmeasured. At this checkpoint the revised next step was a five-bucket pilot with a
dedicated zero pass, small-witness digest/norm equality, naive-versus-bisect enumeration, and staged
one/four/eight-worker memory measurements. The one-worker result is recorded next. Twelve workers
and the full `g_4` contraction remain disallowed until later phases establish a conservative bound.

B67 remains one fixed-datum finite local theorem. It does not prove a crossing, recurrence,
neighborhood result, P1 or critical Morrey estimate, arbitrary-data continuation, singularity,
global regularity, or the Clay problem.

## 2026-08-28 — B68 Phase-1 one-worker exact bucket pilot

The frozen Phase-1 run completed the declared cold one-worker workload in
`635.572499162` seconds. It reproduced the five coefficient support/digest locks, summed the
separate 4,441 zero-output records to the exact zero vector, built all 114 density buckets over the
932,105 representative envelope modes, and contracted only the predeclared buckets
`0,113,57,4,16`.

Those buckets account for 2,018,260 exact pair records and 38,886 nonzero projected
representatives. Independent artifact parsing reproduced all five negative-reverse/positive-forward
signed digests. A second exact readback independently recomputed every adapted norm from the
canonical rational records. The compact certificate records the norm hashes and output digests;
the 101.253 MiB canonical artifacts remain frozen under the run directory rather than being added to
Git.

Independent reduction of 1,230 telemetry samples gives peak tree RSS `1,910,538,240`, peak tree
PSS `1,898,954,752`, minimum available memory `117,790,478,336`, constant swap use of `1,536,000`,
and scratch high water `108,546,698` bytes. The raw ledger has 1,247 events and digest
`91a89eb09095de6ff2ed79a0c2f0fa6246b56d69f015f860cc991e8c3cde1029`; no abort event or gate
violation exists.

The frozen hostile review returns GO for this one-worker evidence after correcting its own
report-only total from 40,886 to 38,886. It also identifies the next hard requirement: the nominal
0.25-second monitor had a maximum `3.669620175`-second gap. Phase 2 therefore needs an external
supervisor process, an explicit one-second staleness failure, and new four-worker PSS/RSS,
`MemAvailable`, swap, IPC, unpickle, and projection-coexistence gates. Design is authorized;
execution is not authorized before another frozen hostile review.

This entry closes a performance/correctness checkpoint, not a theorem horizon. The full 114-bucket
`g_4` covector, eight-worker replay, and any B68 time-window claim remain open. Nothing here proves
global regularity or solves the Clay problem.

## 2026-08-28 — B68 replaces the full quartic field by an analytic Hilbert bound

The Phase-1 inventory made the next exact field possible but expensive: 81,236,769 raw pair
records and 932,105 representative envelope modes. The theorem attempt instead returned to the
direct stretching Hessian. With unsquared normalized magnitudes
`a=|p|_2/L_c`, `b=|q|_2/L_c`, and `r=|p+q|_2/L_c`, the three interaction terms satisfy the exact
majorant

```text
[a|r^2-b^2|+b|r^2-a^2|+r|a^2-b^2|]/(1+r^2)
 <=(1+a)^2(1+b)^2.                                       (B68.J1)
```

The first two terms contribute at most one quarter each and the last at most one half. Complex
cross products, orthogonal projection, zero-mode cancellation, Hermitian completion, and signed
Wiener aggregation preserve the estimate. Consequently

```text
|D^2S(A)[B,e]|
 <=L_c^3M_2(A)M_2(B)||(I+Lambda/L_c^2)e||_2.             (B68.J2)
```

The cubic diagonal factor gives `DS(v)[e]=D^2S(v)[v,e]/2`. Reconstructing the locked B57 moments
then produces

```text
Q4_tri=3Q4_plain,
Kbar_4=(1/2)L_c^3Q4_plain=(1/6)L_c^3Q4_tri,              (B68.J3)
```

with exact digest `20001f3c9002bd48f411b7aaad8c980fac3fc89d6d5811548036f890f68fc9e6`.
The lattice comparison threshold is larger by the exact ratio `9,886,326`.

The promoted transfer applies the pair bound to all finite-center one-tail orders above three:

```text
epsilon_T^B68
 =L_c^3 sum_(j=0)^3 s^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(s)Y+C_lat(3P(s)Y^2+Y^3)].           (B68.J4)
```

`C_lat` stays on the two-tail and three-tail terms because `Y` is an adapted `l2` radius, not a
Wiener `l1` moment. A separate quartic expansion recovers the degree-four coefficient and an
independent exact B67-minus-B68 improvement identity.

Twenty-one contiguous slabs extend the common two-cutoff window from B67's endpoint to
`3.637481262365085e-6`. Every accepted slab and the terminal point box retain positive
`X/P/T/G/H_gamma/P2` bounds on both charts. The next `1e-21` slab has a `T` straddle while
`X/P/G/P2` remain positive, so the vertex lemma is not invoked and `H_gamma` is unassessed. At the
next point the `T` lower endpoint is negative. This is the last positive point on the frozen
`1e-21` grid, not a continuum-optimality statement and not evidence that the true primitive has
opposite sign.

The sealed artifacts are the
[`B68 proof`](../proofs/b68-analytic-quartic-stretching-two-cutoff-window.md) and
[`transitive executable certificate`](../tests/test_b68_analytic_quartic_stretching_two_cutoff_window.py).
Two independent hostile reviews returned GO on proof hash
`8c5281dd5ad0098a76328e5274dc9934bfe73154f859937504e725f10aafc079` and test hash
`0eacbeb1052e818b33f60e720e3c337e6a1a777e5178119b18d130e5c7bed7bd`. The one authorized full
transitive replay ran from `2026-08-28T07:44:14Z` through `08:27:39Z` and returned
`6 passed in 2534.46s (42:14)`, exit zero. `/usr/bin/time -v` recorded `43:07.49` wrapper wall,
`6,336,360` KiB maximum command RSS, and zero swaps; it is not presented as a process-tree RSS
maximum. Proof and test hashes were identical before and after. Repository-wide Ruff linting and
strict mypy are clean, and the B68 executable passes Ruff's formatting check. Repository-wide
formatting remains baseline-red on 38 unrelated pre-existing files.

The full `g_4` contraction is no longer a theorem dependency. Phase 1 remains valid optional
exact-arithmetic and capacity evidence, and Phase 2 remains unexecuted cross-check infrastructure.
This is one fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or
P1 result, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

## 2026-08-28 — B69 removes the lattice loss from center-two-tail stretching

B68 left the lattice convolution constant on terms with two adapted-Hilbert tails and retained a
scalar high-degree finite-center stretching remainder. B69 removes both losses without assigning a
Wiener norm to the tail. With `a=|p|_2/L_c`, `b=|q|_2/L_c`, `r=|p+q|_2/L_c`, and `N` the exact
three-term B68 multiplier numerator, the normalized estimate is

```text
N/[(1+r^2)(1+b^2)] <= (1+a)^2.                           (B69.J1)
```

The three terms are bounded by `a^2`, `a+1/2`, and `a+1/2`. For fixed `p`, translation
`q -> p+q` is an `l2` isometry. Cauchy--Schwarz closes the two adapted-Hilbert slots, Minkowski
closes the finite signed center, and complex projection, Hermitian, and exact zero-mode conventions
introduce no extra factor. Finite spectral truncation and continuity extend the result to arbitrary
adapted-Hilbert inputs:

```text
|D^2S(A)[B,e]| <= L_c^3 M_2(A)||B||_B||e||_B.            (B69.J2)
```

Cubic homogeneity gives `S(v)=D^2S(v)[v,v]/6`. The exact center degrees zero through four remain
untouched, while the ordered degree-five-through-twelve remainder is

```text
rho_T^B69(b)
 =(L_c^6/6)
   sum_(0<=i,j,k<=4, i+j+k>=5) M_i M_j M_k b^(i+j+k).    (B69.J3)
```

Exactly 90 of the 125 ordered triples occur; the sole `1/6` already accounts for all
permutations. Its terminal digest is
`f6139dc4a031e93fd6f88b6128250b4eab156d851a9229719502176f38eb0cde`.

For the certified upper tail radius `||e||_B<=Y=Y_4(b)`, the exact cubic Taylor identity gives

```text
epsilon_T^B69
 =L_c^3 sum_(j=0)^3 b^j Kbar_j Y
  +L_c^6[(1/2)Q_gt3(b)Y+(1/2)P(b)Y^2+C_lat Y^3],        (B69.J4)

epsilon_T^B69
 =epsilon_T^B68-L_c^6(3C_lat-1/2)P(b)Y^2.               (B69.J5)
```

The center-two-tail term has the sole Taylor factor `1/2`; `C_lat` remains only on the pure
three-tail term. The terminal transfer digest is
`ac94d65963cf50e9281af3e3b4187cafceca09fa9ab396c938d5f2a5d6373a3a`.

One exact slab begins at B68's endpoint and closes gap-free at
`5.967410282212458e-6`. Both cutoff charts certify strict `X/P/T/G/H_gamma/P2` positivity on the
entire slab and terminal point, extending the common window to

```text
[2e-9,5.967410282212458e-6].                              (B69.J6)
```

At `5.967410282212459e-6`, the first rejected point on the frozen `1e-21` bootstrap grid, the raw
tail denominator remains positive but `Y_raw` reaches the exact threshold `1/16477210`. Only the
B57 dynamic-tail bootstrap is assessed there. No primitive interval, sign gate, vertex ledger, or
`H_gamma` value is constructed, and no continuum-optimal endpoint or opposite true sign is
claimed.

The sealed artifacts are the
[`B69 proof`](../proofs/b69-mixed-hilbert-tail-two-cutoff-window.md) and
[`transitive executable certificate`](../tests/test_b69_mixed_hilbert_tail_two_cutoff_window.py).
Their frozen hashes are
`af7136b879d71147bdf06ef692c42fb6629902243a9b8203f494871f73fa7107` and
`c736e247a83de503b7f4ffe179d53294fac5bd72e37a837e1d092304e821bfed`.

Two independent hostile reviews returned GO on the frozen bytes before and after the final run.
The sole authorized full transitive replay launched at `2026-08-28T09:32:58Z`; the first post-exit
timestamp was `10:16:15Z`. That observation span is `43:17`, not command runtime. Pytest returned
`7 passed in 2525.73s (42:05)` with exit status zero. GNU `time -v` recorded `42:58.81` wrapper
wall time, `6,361,424` KiB maximum command RSS, and zero swaps; this is not aggregate process-tree
RSS or PSS. Proof and test hashes were identical before and after.

Post-run verification returned `2 passed, 5 deselected in 0.23s`, collected seven B69 tests,
passed repository Ruff and the focused formatting gate, passed strict mypy across 142 Python files,
and passed tracked diff checks. Because ordinary `git diff --check` ignores untracked files, both
B69 artifacts also received explicit no-index whitespace checks. A scanner had temporarily
overwritten the unrelated untracked `pydantic_inventory.json` before the full replay; the checksum
detected it and the file was restored byte-for-byte from its exact preserved backup to SHA-256
`12ee39a0244011d34b9a7b7110cd7b337def4a808780210f19b11f661c829e8a`.

B69 is a fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or P1
result, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution. The
next exact obstruction is the B57 dynamic-tail bootstrap, not the finite-center stretching
transfer. A next attempt must sharpen the tail-radius closure or replace the scalar bootstrap with
an independently certifiable open-tube argument.

## 2026-08-28 — B70 replaces the coarse bootstrap by the sharp low branch

B70 keeps the sealed B69 diagnostic transfer and replaces only the B57 scalar tail closure. If
`S_n` is the locked support count of `c_n`, upward rounding at scale `10^40` gives the rigorous
lower moments and sharp finite-center coefficients

```text
L_(j,n)=max(0,M_(j,n)-S_n/10^40),
kappa_n=2M_(3,n)-(11/2)L_(2,n)+9M_(1,n)-(11/2)L_(0,n).  (B70.J1)
```

The normalized bilinear term includes `L_c^-1`; the Fourier multiplier consumes that factor
exactly. The resulting residual is the ordered factor-one sum

```text
rho_d=1_(d=4)M_(4,4)+sum_(i+j=d)M_(2,i)M_(3,j).         (B70.J2)
```

There is no additional symmetry multiplier or second `L_c^-1`. The zero-output projector is
handled by the contractive identity convention rather than deleting the mode.

The new closure integrates both polynomials exactly:

```text
I_mu(H)=sum_(n=0)^4 kappa_n H^(n+1)/(n+1),
F(H)=sum_(d=4)^8 rho_d H^(d+1)/(d+1),
p_H(R)=F(H)-[1-I_mu(H)]R+C_N H R^2.                     (B70.J3)
```

A 256-step exact rational bracket isolates the low root. Every certified horizon checks
`R<2/C_N`, `p_H(R)<0`, and positive dissipation. The regularized `Y_epsilon` first-exit estimate
and compactness recover the radius for the sealed strong solution without assigning a Wiener norm
to the tail.

Twenty contiguous exact slabs begin at the B69 endpoint and extend the common window to

```text
[2e-9,8.387602469384266e-6].                             (B70.J4)
```

Both charts retain positive exact `X/P/T/G/H_gamma/P2` lower enclosures on every slab and at the
terminal point. At the next `1e-21` grid point, all six low-cutoff enclosures and the high-cutoff
`X/P/T/G/P2` enclosures remain positive. Only the high-cutoff `H_gamma` lower enclosure fails. The
failure belongs to this frozen interval method; it is not proof that the exact diagnostic has the
opposite sign and does not establish a continuum-optimal endpoint.

The sealed artifacts are the
[`B70 proof`](../proofs/b70-sharp-tail-two-cutoff-window.md) and
[`transitive executable certificate`](../tests/test_b70_sharp_tail_two_cutoff_window.py). Their
frozen hashes are

```text
20f4ba2f5dfa8cdd111251b04e7a4f30c65881ad5f7ea6c7bdb91b97a4b774bf  proof
16f26be68445ddb63250e505fe38875503bc94c1d06a3c3af9176f7f0378f9f5  test
```

The sole full transitive replay launched at `2026-08-28T11:17:29Z`, and the first post-exit
timestamp was `12:00:48Z`. The resulting `43:19` observation span is not command runtime. Pytest
returned `7 passed in 2530.98s (42:10)`, exit zero. GNU `time -v` recorded `43:03.03` wrapper wall,
`6,318,348` KiB maximum command RSS, and zero swaps. That RSS is command-only, not aggregate
process-tree RSS or PSS. Proof and test hashes were identical before and after the replay.
Post-run verification returned `6 passed, 1 deselected in 19.66s`, collected seven B70 tests,
passed repository Ruff and the focused formatting gate, passed canonical strict mypy across 143
Python files, and passed tracked diff and protected-inventory hash checks.

B70 remains one fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball
or P1 theorem, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

## 2026-08-28 — B71 removes the quadratic cutoff-flux lattice loss

The B70 successor failed only the high `H_gamma` box. Exact decomposition showed that changing the
flux upper endpoint by `28.499267804799...` would pass it, only `5.4e-16` of the existing total
flux radius. The adverse vertex was `(E_-,X_+,P_-,T_-,F_+)`, and more than `99.6%` of the nonlinear
flux remainder came from the unextracted order-two one-tail coefficient. Time subdivision could
not help because the failure already occurred on a point box.

B71 therefore constructs

```text
g_(F,2,q)[e]=D^3F_q[c_0,c_2,e]+(1/2)D^3F_q[c_1,c_1,e].   (B71.J1)
```

The closed-mask pair formula is applied to all `329,032` mixed pairs and `216,811` unordered self
pairs. Off-diagonal self pairs average both orders; diagonal pairs receive exactly `1/2`.
Deterministic 128- and 191-task contractions agree for both cutoffs. The high covector has support
`56,926`, digest `eb6272a01330db640ae597764ec2082305199e96a3ea284fd5c3194a92faca95`,
and strict ceiling `35,901,329,212`. The low covector has support `41,726`, digest
`528aa732ba5a63d969a0ffa41794fe044fda8e70cae03624bc336ab666037fa4`, and strict ceiling
`99,004,916,149`.

The adapted dual weight `L_c^2/(L_c^2+|k|^2)` is inserted once. An exact cutoff-2 interpolation
witness checks the `t^2` coefficient on 100 directions and proves the `1/2` factor necessary.
Independent stock actions check 24 large-field directions across interior, edge, and both equality
shells; four directions at a proven outside-envelope mode give zero action and pairing. Both
deterministic contractions also check zero cancellation, equality convention, Hermitian symmetry,
divergence freedom, and complete support.

The revised scalar remainder and transfer are

```text
R_2=6A_0 Z_ge3 Y+3(Z^2-z_1^2)Y+3(A_0+Z)Y^2+Y^3,
epsilon_(F,q)=L_c^3(Kbar_F0+bKbar_F1+b^2Kbar_F2)Y+L_c^4 C_lat R_2. (B71.J2)
```

The executable proves exactly that
`R_old-R_2=(6A_0z_2+3z_1^2)Y` and that the removed lattice term exceeds the inserted Hilbert term.
No two-tail or three-tail term is changed.

One exact slab extends both charts from the B70 endpoint through

```text
1.1230100968053876e-5.                                    (B71.J3)
```

The full common window is `[2e-9,1.1230100968053876e-5]`. Its six inherited gates remain positive.
On the new slab, `D_-=2E_-P_--X_+^2` and `-F_q^+` are also positive, the sign-cone lemma applies,
and all 32 independent-box corners remain positive. At the endpoint the B70 radius is
`4.855190897002585...e-7`, with retained dissipation `3.960594202185134...e-16`.

At the adjacent `1e-21` point, integrated mixing remains below one and the Riccati polynomial is
negative at its convex vertex but positive at `R_cap=2/C_N`. Since the cap precedes the vertex,
the low root lies above the cap and no radius has both `p_b(R)<0` and `R<2/C_N`. Diagnostics are not
constructed at that rejected point. This is the next exact obstruction for the frozen method, not
an opposite-sign or continuum-optimality result.

The frozen artifacts are the
[`B71 proof`](../proofs/b71-quadratic-flux-two-cutoff-window.md) and
[`transitive executable`](../tests/test_b71_quadratic_flux_two_cutoff_window.py):

```text
1caad9af6057e55af6a34a85a09745afa2467c098d79bb789250fd2496f51c44  proof
96c8b53fb19fb26e4a48514a8c6cea6ab083a20cd5f62fa4216f59a902ee1a67  test
```

Two independent final-byte reviews returned GO. The sole full replay launched at
`2026-08-28T13:08:32Z`; the first post-exit timestamp was `13:55:23Z`. The resulting `46:51`
observation span is not command runtime. Pytest returned `8 passed in 2741.41s (45:41)`, exit zero.
GNU `time -v` recorded `46:34.21` wrapper wall, `6,349,212` KiB maximum command RSS, `228%` CPU, and
zero swaps. This is command RSS, not aggregate process-tree RSS or PSS. Proof, test, and protected
inventory hashes were unchanged. Post-run gates returned `3 passed, 5 deselected in 2.05s`,
collected eight tests, and passed Ruff, focused formatting, canonical strict mypy across 144 files,
tracked diff checks, and the strict README audit.

B71 remains a fixed-datum local two-cutoff theorem. It proves no crossing, recurrence, open-ball or
P1 theorem, arbitrary-data continuation, blowup exclusion, global regularity, or Clay solution.

## 2026-08-28 — B72 removes the integer lattice-shell rounding loss

The exact B71 successor miss was only `3.0403286393457306e-23` at the old positive-dissipation
cap. The inherited full-lattice algebra constant had first replaced an exact rational shell bound
by an integer ceiling. At `L_c=4394`, B72 keeps the shell sum rational:

```text
S_L=8,144,950,666,843/3,
C_L^*=6,590,883/4,
(C_L^*)^2-S_L=5,489,579/48>0,
C_N^*=(5/2)C_L^*=32,954,415/8.                          (B72.J1)
```

This is a valid Cauchy--Schwarz product constant and improves the old `C_N` by exactly `5/8`.
Integrality was never used in the density passage. The change is deliberately narrow: the
nonlinear self-error estimate uses `C_N^*`, while all diagnostic transfer boxes retain the old safe
integer `C_lat`.

The sharp radius reconstruction becomes

```text
p_H^*(R)=F(H)-[1-I_mu(H)]R+C_N^* H R^2,
R<2/C_N^*,
1-C_N^*R/2>0.                                           (B72.J2)
```

The B70 `Y_epsilon` first-exit and Galerkin compactness arguments are unchanged. B72 then
recomputes every radius-dependent primitive transfer, including B71's quadratic flux remainder,
rather than importing the old boxes.

One exact slab extends the common two-cutoff interval to

```text
[2e-9,1.1230101277635185e-5].                            (B72.J3)
```

All eight extension gates and all 32 corners remain positive in both charts. The endpoint radius
is approximately `4.8551916336551566e-7`, with retained dissipation
`1.3670149817635374e-17`. At the next grid point, `p(vertex)<0<p(2/C_N^*)` with the cap before the
vertex. No diagnostic boxes are built there.

The frozen artifacts are the
[`B72 proof`](../proofs/b72-rational-shell-radius-window.md) and
[`transitive executable`](../tests/test_b72_rational_shell_radius_window.py):

```text
512ffe8f5a9c300565b0b9d732d8c31b1b34fb9a174eb75863d1eb2a93ed52c5  proof
948c2d3368d0b657ba52971f85d295bd9bb08285d181cb806c7539a6631510c0  test
```

Two independent frozen-byte reviewers returned GO. The sole full replay ran from
`2026-08-28T14:17:46Z` to the wrapper end marker at `15:04:53Z`. Pytest returned
`7 passed in 2771.24s (46:11)`, exit zero. GNU `time -v` recorded `47:07.18` wrapper wall,
`217%` CPU, `6,331,716` KiB maximum command RSS, and zero swaps; the RSS is command-only, not an
aggregate tree measurement. Proof/test hashes were unchanged. Post-run checks returned
`6 passed, 1 deselected in 3.18s`, collected seven tests, passed Ruff and focused formatting, and
passed canonical strict mypy across 146 Python files, tracked diff checks, and the strict README
audit, and preserved the unrelated protected-inventory bytes.

B72 remains a fixed-datum local theorem. It proves no crossing, recurrence, open-ball or P1
theorem, arbitrary-data continuation, blowup exclusion, parameter optimality, global regularity,
or Clay solution. The next analytic opportunity is to vary the coercivity split rather than keep
the B70 parameter fixed at its symmetric value.

## 2026-08-28 — B73 frees the coercivity parameter

B70 used `sqrt(Y^2+Z^2)<=Y+Z^2/(2Y)`. B73 replaces that single choice by the exact family

```text
lambda>=1,
beta=1/(2lambda),
alpha=(lambda+lambda^-1)/2,
[alpha+x^2/(2lambda)]^2-(1+x^2)
 =(x^2-(lambda^2-1))^2/(4lambda^2)>=0.                  (B73.J1)
```

The executable expands both sides as quadratics in `x^2` and compares every exact coefficient. It
freezes

```text
lambda=100/61,       beta=61/200,       alpha=13,721/12,200. (B73.J2)
```

This is deliberately a simple safe parameter, not an optimizer. Substitution into the B72 error
inequality gives

```text
(1/2)(Y^2)' +(1-C_N^*beta Y)Z^2
 <=mu(s)Y^2+C_N^*alpha Y^3+d(s)Y,
p_(H,beta)(R)=F(H)-[1-I_mu(H)]R+C_N^*alpha H R^2.       (B73.J3)
```

The 256-step exact bracket checks `R<1/(C_N^*beta)`, a negative polynomial value, and positive
coercivity. B70's regularized first-exit and dimension-uniform Galerkin compactness arguments use
only those strict inequalities and therefore remain valid. All five state-tail transfers are
rebuilt at the parameterized radius.

The extension has exact width `1,048,018,464,410,746/10^21`. A deterministic floor partition of
that tick interval produces 128 contiguous nonempty slabs, each `8,187,644,253,208` or
`8,187,644,253,209` ticks wide. Both charts pass `X/P/T/G/H_gamma/P2`, `D_->0`, `F_q^+<0`, and all
32 corners on every slab. The common window is

```text
[2e-9,1.2278119742045931e-5].                            (B73.J4)
```

The endpoint radius is approximately `7.9593305469756646e-7`, with retained coercivity
`2.6696522985555088e-16`. The terminal high-chart stretching lower enclosure remains about
`2.0316e17`. At the next tick, `p(vertex)<0<p(1/(C_N^*beta))`; the cap precedes the vertex, and no
diagnostic box is constructed.

The frozen artifacts are the
[`B73 proof`](../proofs/b73-parameterized-coercivity-window.md) and
[`transitive executable`](../tests/test_b73_parameterized_coercivity_window.py):

```text
92fafa371d6807a4ec052ead99c4964853cb9e955990ce68a25ac63178615d2d  proof
0baaa50b620df767ee7bc89cf6283e332bbd62796d7186777b3dacce6f3bfe29  test
```

Two independent frozen-byte reviewers returned GO for one full replay.

The authorized transitive replay started at `2026-08-28T14:48:14Z`; its wrapper end marker was
`2026-08-28T15:37:49Z`. Pytest returned `7 passed in 2921.81s (0:48:41)`. The resource wrapper
exited zero after `49:34.97`, with `6032.62` user seconds, `240.20` system seconds, `210%` CPU,
`6,393,288 KiB` maximum command RSS, and zero swaps. The RSS figure is not aggregate process-tree
RSS or PSS. The frozen proof and test hashes and the hash of the pre-existing unrelated untracked
`pydantic_inventory.json` were unchanged. Post-run checks returned `6 passed, 1 deselected in
120.10s`, collected all seven B73 tests, passed Ruff and focused formatting, and passed canonical
strict mypy across 146 Python files.

B73 remains a fixed-datum, fixed-parameter local theorem. It proves no crossing, recurrence,
open-ball or P1 theorem, arbitrary-data continuation, blowup exclusion, parameter or continuum
optimality, global regularity, or Clay solution. The next structural target couples the exact
negative Gram correlation between the launch and affine stretching covectors to a new rational
coercivity parameter; neither ingredient extends this certificate alone.

## 2026-08-28 — B74 retains the signed launch/affine Gram correlation

The previous endpoint used the triangle ceiling `K_0+sK_1`. Exact reconnaissance instead found
that the compatible adapted Riesz representatives have a large negative correlation. The first
red test deliberately left the triangle implementation in place and demanded the proposed joint
ceiling. It failed with

```text
old triangle at first left endpoint =7.129342324007...e12,
required signed-Gram ceiling          =7.096087710390e12. (B74.J1)
```

That red result isolated the proposed change. The permanent implementation reconstructs

```text
u_0(k)=L_c^2|k|^2/(L_c^2+|k|^2) grad_E S(c_0)(k),
u_1(k)=L_c^2/(L_c^2+|k|^2) g_1(k),
q(s)=||u_0+s u_1||_2^2=n_0+2cs+n_1s^2.                (B74.J2)
```

The two multipliers differ because the first source object is an enstrophy gradient while the
second is already an L2 covector. Full signed Hermitian Parseval requires no additional factor.
The cross term is reconstructed both from the complete 9,634-mode affine covector and from the
six-placement Hessian action on `W^-1u_0`. Both equal the same frozen exact rational with digest
`0ec3cc03ef09bbf44b2f387930acb383fc3c3fb41a4d81f63b918ba181123fba`. The Gram determinant is
strictly positive. Since `-c/n_1=3.8665949034333194...e-4`, `q` is decreasing across all B74
slabs. The certificate still computes `max(q(a),q(b))` before proving that `q(a)` is active.

The exact ceilings are

```text
7,096,087,710,390,
7,096,087,084,441,
7,096,086,959,876.                                      (B74.J3)
```

Only the `K_0+sK_1` term changes. Degree-two, degree-three, analytic `Q_>3`, two-tail,
three-tail, flux, and generic formulas stay intact and are rebuilt at the new radius. The new
fixed rational parameter is

```text
beta=6093/20000,
lambda=10000/6093,
alpha=137,124,649/121,860,000.                           (B74.J4)
```

The exact Young square identity, 256-step low-root bracket, positive dimension-uniform
dissipation, regularized first-exit argument, and Galerkin compactness passage all close. Three
gap-free slabs extend the common window to

```text
[1/500,000,000,12,280,647,058,036,572/10^21].           (B74.J5)
```

Both charts pass eight gates and 32 corners on all three new slabs. At the adjacent tick, the
radius-cap polynomial changes from negative to positive at the cap while retaining a later
negative convex vertex. No diagnostic boxes are constructed at the rejected point.

This attempt also audited what datum the long B57--B73 chain actually uses. It is not the old
2D3C certificate. The normalized 44-mode datum has digest
`2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608`. A three-mode determinant
equals `-28,960,854`, and complete pair-normal enumeration gives a positive relative adapted
squared-distance ratio from every rotated planar support. The mode `(0,0,1)` is not a curl
eigenmode. The exact normalized cross-scale remainder

```text
N(c_0)-N(u_low)-N(u_high)
```

has 358 modes, digest
`ce3b12c9871c32918473ed11d9ff3bf01f0f74f8e03497428883149de0448df6`, and a nonzero witness at
`(-42081,-4901,0)`. This proves genuine cross-scale coupling and excludes planar/2D3C, Beltrami,
pure-helical, and dynamically decoupled descriptions. It does not exclude every quantitative
near-2D, small-data, perturbative, or other regularity class.

The review cycle materially changed the record. The first frozen draft was rejected because it
claimed `0<s` although the transitive common interval starts at `2e-9`. A second review corrected
the planar number from an absolute distance to a relative squared-distance ratio. Independent
review then identified the missing B55 source lock. Finally, the first nonlinear witness was
shown to be internal to the low packet, so the permanent ledger was replaced by the actual
358-mode cross-scale remainder. Both reviewers returned exact-byte GO only after those changes.

The frozen artifacts are the
[`B74 proof`](../proofs/b74-joint-gram-parameter-window.md) and
[`transitive executable`](../tests/test_b74_joint_gram_parameter_window.py):

```text
f9553803ee2140c1f0ba3e13ade68b01499151c74d0e8cfbb18513a36caa26e2  proof
f1d85e0dca6d3173736d371908763fb4290f634b47d12a9aa5e63aa1f1941a4b  test
```

The final nondeferred run returned `7 passed, 1 deselected in 209.86s`; its wrapper used
`3:30.16`, `145,860 KiB` maximum command RSS, and zero swaps. The sole full transitive replay
returned `8 passed in 2826.27s (0:47:06)`. GNU `time -v` exited zero after `47:58.50`, with
`6004.20` user seconds, `298.20` system seconds, `218%` CPU, `6,463,964 KiB` maximum command RSS,
and zero swaps. Ruff, focused formatting, canonical strict mypy across 147 files, frozen-byte
hashes, and diff checks passed.

B74 is a new exact local theorem for one explicitly genuinely three-dimensional datum. It is not
a continuation theorem for that datum, an arbitrary-data theorem, a parameter or continuum
optimum, a blowup exclusion, a global regularity theorem, or a Clay solution.

## 2026-08-28 — B75 replaces the global radius charge by an exact local tube

The first B75 branch optimized B74's fixed Young parameter.  If `A=1-I_mu`, `D=A-H`, and
`C=C_N^*`, evaluating the fixed-parameter radius polynomial at its dissipation cap gives

```text
C p_cap=CF-D/beta+H/(4beta^3).
```

Eliminating the stationary parameter gives the exact scalar envelope condition

```text
16D(H)^3-27C^2 H F(H)^2>0.                              (B75.J1)
```

The last passing `10^-21` scalar tick is `21613214881671643`, but both diagnostic charts fail far
before it.  This scout proved that parameter retuning was not the transfer-side breakthrough.

The next branch completed the nonlinear/dissipative square directly.  With
`x=Z/Y`, `theta=CY`, and `w=sqrt(1+x^2)`, the exact identity

```text
theta w-(w^2-1)=1+theta^2/4-(w-theta/2)^2               (B75.J2)
```

gives

```text
Phi_C(Y)=C Y^2                    for CY<=2,
         Y+C^2Y^3/4              for CY>=2.             (B75.J3)
```

This is the sharp envelope of the entire Young-parameter family using only the existing `Y,Z`
information.  A horizon-wide direct-radius scout produced a valid 17-slab half-grid schedule
through `12280697351321935/10^21`, but it retained the avoidable loss of using one maximum radius
inside the whole time integral.  That branch was preserved in scratch evidence and not promoted.

The promoted construction uses the local comparison field

```text
f(t,r)=mu(t)r+d(t)+Phi_C(r).                             (B75.J4)
```

For `N=256`, `Q=10^40`, and `Delta=H_*/256`, each exact barrier is the first radius-lattice point
with

```text
G_i(R_i)=R_i-R_(i-1)-Delta f(t_i,R_i)>0.                (B75.J5)
```

Every row freezes its lower nonpositive lattice neighbor, strict residual, branch gap, exact
Young-square witness, and positive slope margin.  Rows 1--250 are below `CR=2`; rows 251--256 are
above it.  The ordered row and margin digests are
`5cdb8e7d64272f8a25a2788cf8ef214c65996a9033d846101ff56ddfae8847cb` and
`4934cb2a232882a59dd59abae84c1ea31de18e63fec15bf1871854621a100fc3`.

One review initially introduced a positive `eta` to preserve dissipation on the cubic rows.
Hostile re-derivation showed that `eta` is unnecessary.  The regularizer
`R_epsilon=sqrt(Y^2+epsilon^2)` and the strict first row absorb the initial `epsilon`; subsequent
rows close by induction using only nonnegative dissipation.  After the uniform `Y` tube is known,
returning to the original squared inequality and applying

```text
sqrt(Y^2+Z^2)<=Y+Z,
C Y^2 Z<=Z^2/2+C^2Y^4/2                               (B75.J6)
```

recovers a dimension-uniform integral `Z^2/2` bound.  This orders the compactness argument
correctly and avoids assuming the desired tail control.

The exact terminal radius is `5.439501839767885...e-7`.  Reusing that proved uniform radius in
every B74 transfer formula yields 18 contiguous slabs from the B74 endpoint through

```text
H_*=12,281,092,031,359,765/10^21.                       (B75.J7)
```

Both charts pass eight gates and 32 corners on every accepted slab.  The schedule margin/corner
digests are `a16427b67e88a5d4bb4321702a70a1ad335b13fad73fe4fe473c57dedf2878a3` and
`3b321c83415e0fda8465fd4e86ae09c7a1df3c26ce705dc63e169f49e6beb508`.

The boundary audit caught one material stale-evidence defect before promotion.  The first proof
draft recorded the adjacent `T` digest from the older 64-bisection tube.  Independent exact replay
of the promoted `Q=10^40` tube found the correct common exact-fraction digest
`bc323df469ed4c09ae993ee35fe56bbcd94e28c8a28c8fbd9c7e571cc1aa1855`.
The proof and executable were repaired before freeze.  At the adjacent tick only the two equal
negative `T` lower enclosures are assessed; all other rejected gates and corners remain
unassessed.

The frozen artifacts are the
[`B75 proof`](../proofs/b75-local-tube-window.md) and
[`transitive executable`](../tests/test_b75_local_tube_window.py):

```text
8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de  proof
0f03e1fd4fb88f7e71df2102c46a5d6860b2a31bc5b6115d92c30a2c2298997b  test
```

The frozen nondeferred gate returned `7 passed, 1 deselected in 21.38s`; its wrapper used
`21.60s`, `160,032 KiB` maximum RSS, and zero swaps.  Ruff, formatting, strict mypy across 148
files, and diff checks passed.  Independent exact replay and exact-byte hostile review returned
GO for one full B74-transitive replay.

The authorized full replay then returned `8 passed in 2866.21s (0:47:46)`, exit zero.  Its GNU
`time -v` wrapper exited zero after `48:38.38`, with `5888.90` user seconds, `159.62` system
seconds, `207%` CPU, `6,520,184 KiB` maximum command RSS, and zero swaps.  The RSS figure is
command maximum RSS rather than aggregate process-tree RSS or PSS.

B75 is a stronger exact short-time theorem for the same explicitly genuinely three-dimensional
fixed datum.  It is not a global continuation theorem, arbitrary-data theorem, invariant-neighborhood
result, blowup exclusion, continuum optimum, global regularity proof, or Clay solution.  The next
honest improvement must use new transfer correlation or a stronger state description; no further
choice of the old scalar Young parameter can beat (B75.J3).

## 2026-08-28 — B76 extracts a lattice gap from the mean-zero finite center

The first decomposition of B75's adjacent failure showed that the symmetric finite-center high
remainder and joint-Gram transfer dominated the loss. Replacing the integer square-root ceiling
would recover only about `2.85e4`, far too little. The useful opening was instead hidden in B69's
multiplier proof.

For normalized lengths `a=|p|_2/L_c`, `b=|q|_2/L_c`, and `r=|p+q|_2/L_c`, B69 bounded the first
term by `a^2`. Setting `s=r+b` gives

```text
(1+r^2)(1+b^2)>=1+s^2/2,
3s^2-8s+6=3(s-4/3)^2+2/3>0,
s/(1+s^2/2)<3/4.                                      (B76.J1)
```

Thus the full mixed multiplier is at most `3a^2/4+2a+1`. Every coefficient of the sealed finite
Taylor center is mean-zero. For `x=|p|_1/L_c`, each retained center mode has `x>=1/L_c`, so

```text
3a^2/4+2a+1
 <=(1+x)^2-x^2/4
 <=kappa(1+x)^2,
kappa=77,264,099/77,264,100.                           (B76.J2)
```

The proof fails at `p=0`; this is a specialized mean-zero-center lemma, not an arbitrary-center
improvement. The executable rebuilds `c_0,...,c_3`, locks `c_4` transitively, and records the
absence of the zero mode. Positive upward-rounded Wiener moments remain upper bounds after
multiplication by `kappa`.

The only promoted numerical change is

```text
rho_T^B76=kappa rho_T^B69                              (B76.J3)
```

on the 90 ordered degree-five-and-higher finite-center terms. Every dynamic-tail transfer is left
unchanged. At the new endpoint the high-remainder improvement digest is
`8325b77913ce32d8a4a904b3b085d2f91f0330bf183daea0550ac6b0eb235919`.

An exact `Q=10^40`, 256-row tube at the new horizon has terminal-radius and row digests
`345b506f97226c9123bd965387777d5191a9030bf9bec8576e2249b0c353337a` and
`7a61e28a7ffb4d5a5bf1be50c2fd96dedf91e05f69b44b86bcba4b5cd40e216c`. Eleven contiguous slabs
extend the common two-chart interval to

```text
[1/500,000,000,12,281,092,071,034,950/10^21].           (B76.J4)
```

Both charts pass eight gates and all 32 corners on every slab. The schedule margin/corner digests
are `8b3e69a022d7ee4baa2af265ca2e1bd69e3a3f585683135b9d5ca68e5ed40992` and
`2a88045d310702ad55852d5d2b8d2092fa12452b56693ff1c3f792ebcbc9bc60`.

The boundary required careful interpretation. The positive-width slab ending at the adjacent
tick has negative `T` lower enclosure, but the point box at that same tick has positive `T` lower
enclosure. The next point box is negative. No other adjacent gates or corners were assessed, and
the negative lower enclosures do not prove an opposite exact sign. Hostile review rejected the
first frozen candidate because its internal constants still called the positive adjacent point
`REJECTED`; the executable was renamed to neutral adjacent/next terminology and both reviewers
then returned exact-byte GO.

The frozen artifacts are the
[`B76 proof`](../proofs/b76-mean-zero-multiplier-gap-window.md) and
[`transitive executable`](../tests/test_b76_mean_zero_multiplier_gap_window.py):

```text
c5ae9717fdc0f62b6f0d72d83d91a0d9ff92025e69670dbf01225aba8f643f19  proof
23fb116ef5cf31be5df62718f994f5693752e5a17954dd0f7be5a2f40b7b9014  test
```

The final nondeferred gate returned `6 passed, 1 deselected in 60.50s`. The sole full transitive
replay returned `7 passed in 2893.03s (0:48:13)`; GNU `time -v` exited zero after `49:05.09`,
used `208%` CPU and `6,513,004 KiB` maximum command RSS, and recorded zero swaps. Repository Ruff,
focused formatting, strict mypy across 149 files, collection, hashes, and diff checks passed.

B76 is a new exact local theorem for one explicitly genuinely three-dimensional fixed datum. It
does not continue that datum globally, treat arbitrary data, exclude blowup, prove a continuum
optimum, establish global regularity, or solve the Clay Millennium problem. The next independent
route is the full four-covector Gram correlation, preserved separately from this multiplier-gap
advance.

## 2026-08-28 — B77 closes the full four-covector Gram correlation on one slab

The next transfer-side attempt reconstructed the compatible adapted representers for the four
linear stretching coefficients through center degree three.  The normalization had to remain
asymmetric: `u_0=W^-1 Lambda grad_E S(c_0)`, while `u_j=W^-1g_j` for `j=1,2,3`.  Their ordinary
`L2` norm, not a second `B` norm, controls the dual action:

```text
U(s)=u_0+s u_1+s^2u_2+s^3u_3,
|sum s^j ell_j(e)|<=||U(s)||_2 ||e||_B.                (B77.J1)
```

The directly reconstructed representer supports are `606, 9634, 76722, 430358`.  The ten exact
Gram entries have digest
`0afec5ddea7922ba87b6e88071f296c25fa47cf07e253d00c9c032cf6271af07`.  Expanding the norm square
produces a sextic, not the stale quartic name used in the earliest scratch:

```text
q_0=G00,
q_1=2G01,
q_2=G11+2G02,
q_3=2(G03+G12),
q_4=G22+2G13,
q_5=2G23,
q_6=G33.                                               (B77.J2)
```

The coefficient digest is `e9eec1ed2f6ecf696075c5b033cdc9af3fc31ae6ba53e42d4978c008cbbf28cc`.
All six exact Bernstein coefficients of the quintic derivative are negative on the promoted
slab, with digest `cb855f54260272b53cafdf488a2bbeeb28c834ae42649730d0d60b4fc42349a3`.
Therefore the left endpoint gives the exact slab supremum, whose integer square-root ceiling is
`7,096,044,103,136`.

The implementation replaces only B75's full `K_01+b^2K_2+b^3K_3` bracket.  It does not retain
those old pieces and does not absorb `Q_>3`, two-tail, three-tail, generic, flux, B76 high, or tube
terms.  With the independently rebuilt adjacent 256-row tube, the single slab

```text
[12281092071034950,12281092071034951]/10^21             (B77.J3)
```

passes both charts, 16 gate margins, and 64 corners.  Their digests are
`4fa51192ebe9cc66dfc90ae8fdb103a4a57f2d8e7c2a434ad1f1dc81140611c4` and
`003ca434c6a2f58814a6ba76a1499ab1697b9fabd3d61e3a1b0e3676d5623872`; the minimum exact value is
approximately `1.042174203328395e13`.

Two audit corrections mattered.  First, a binary-search result could not be called globally
maximal because the complete point predicate was not proved monotone across integer ceiling
drops.  B77 consequently certifies only the directly checked one-tick interval.  Second, the
proof uses `q=||U||_2^2`; calling it a `B` norm would apply the adapted weight twice.  A stable-byte
hostile audit found no remaining normalization, factorial, Hermitian-factor, Bernstein, transfer,
source-lock, or claim defect.

The frozen proof and executable hashes are

```text
bffcef57a970752ca6826aa45f32faf4e33d7822fb73decd1e7f736ae7f07b8c
0d4cf284e51aff26e3aca9b8680792d8ccceabe642f6c1975be650db94716065.
```

The final nondeferred replay returned `6 passed, 2 deselected in 676.28s`; its wrapper used
`11:34.71`, `228%` CPU, `1,508,312 KiB` maximum command RSS, and zero swaps.  An independent
12-worker reconstruction of the twelve `G_23` trilinear placements returned the expected digest
`199002474c3e0d46ae4c753fa40508d933579f1dae24cc0278e57ad127fb49e5` after `28:31.68`, with zero
swaps.  The sole full transitive replay returned `8 passed in 4851.89s (1:20:51)`.  Its wrapper
exited zero after `1:21:47`, using `16,516.75` user seconds, `182.46` system seconds, `340%` CPU,
`7,073,404 KiB` maximum command RSS, and zero swaps.  This is command maximum RSS, not aggregate
process-tree RSS or PSS.

### Preserved B78 target

A separate fail-closed point scout rebuilt its own exact tube at every sample.  Seventeen bounded
multiway rounds, with up to seven samples in each round, found the adjacent sampled transition

```text
PASS  12281092098032386/10^21,  T_lower approximately +130695.15,
FAIL  12281092098032387/10^21,  T_lower approximately -255331.98.   (B78.J1)
```

The scout script digest is `513a43ef3f38b694baa1c161235a72a2305d4e99036ad718089248725d39f21d`;
its frozen summary digest is `b7cd4cf6837e165c415069e2cb949126f14ff5897e96169235a7329ebd5e8a95`.
It used `14:14.56` wall, `657%` CPU, `888,408 KiB` maximum RSS, and zero swaps.  This is a point
bracket only: it neither proves global predicate monotonicity nor excludes later reentry.  The
next deterministic task is to rebuild the passing endpoint tube once and certify a gap-free
fixed-radius slab schedule, then assess only the adjacent quantities actually recomputed.

B77 and the B78 scout do not continue the datum globally, exclude blowup, prove arbitrary-data
regularity, or solve the Clay Millennium problem.

## 2026-08-28 — B78 converts the point bracket into a gap-free exact window

The preserved point scout was not itself an interval theorem.  B78 first promoted the B77 sextic
monotonicity calculation to the containing interval

```text
[1/500,000,000,13/1,000,000].                          (B78.J2)
```

All six exact Bernstein coefficients of `q'` are negative there.  This licenses the per-slab
ceiling `ceil(sqrt(q(a)))` at each left endpoint without assuming monotonicity of the complete
diagnostic predicate.

The target tube at `12281092098032386/10^21` has terminal radius digest
`b5a92f42fbfc86b33811fa39ad7b65a939045db348ae6aae57215e2f680bf66a`.
One radius is held fixed throughout the schedule.  The deterministic integer recurrence proposes
a four-fifths advance toward the target.  Three parents, of widths 56, 11, and 2 grid ticks, fail
at the high-chart `T` lower enclosure and are split at their exact integer midpoint.  The final
ledger has 17 evaluations and these 14 accepted domains, in `10^-21` units:

```text
(12281092071034951,12281092092632899)
(12281092092632899,12281092096952489)
(12281092096952489,12281092097816407)
(12281092097816407,12281092097989191)
(12281092097989191,12281092098023747)
(12281092098023747,12281092098030659)
(12281092098030659,12281092098032041)
(12281092098032041,12281092098032317)
(12281092098032317,12281092098032345)
(12281092098032345,12281092098032373)
(12281092098032373,12281092098032378)
(12281092098032378,12281092098032384)
(12281092098032384,12281092098032385)
(12281092098032385,12281092098032386).                 (B78.J3)
```

All 224 accepted margins and 896 accepted B65 corners are positive.  Their digests are
`5d5bc9c28f47c229612fbfb4b0dcff2d1cafdd0c7b77efbac74314effd96c4a1` and
`a491b4f7b875b4d2acbc8f3aec55c0324b4f7834ddce07b9c8d69acd1659ff8d`.
An independent forward-only fallback produced a different valid 13-slab schedule with the same
target tube and the same weakest-value digest.  That corroborating schedule is not the permanent
ledger.

Hostile review caught a truth-boundary defect before freeze.  An early executable calculated raw
corner formulas on rejected parents after their `T` premise had failed.  The final discriminated
ledger stops those parents immediately at high-chart `T<0`; it makes no `H_gamma` or corner claim
there.  The terminal two-tick parent fails as one enclosure while its two one-tick children both
pass.  The adjacent point uses its own rebuilt tube and assesses only the two equal negative chart
`T` lower enclosures.  No parent failure is interpreted as a physical sign change.

The frozen proof and executable hashes are

```text
d374431fa4a70b7bc488ea11f1cc746ffa1e0af9d5e9e94be591af2355037c47
378df244679296d9c7da1f1440d42f83b25da01d9d07877b0ca7f929edc54350.
```

The nondeferred replay returned `7 passed, 1 deselected in 1243.02s`; the wrapper exited zero after
`20:58.52`, used `172%` CPU and `1,852,196 KiB` maximum command RSS, and recorded zero swaps.
Stable-byte hostile review, Ruff, formatting, strict mypy across 151 files, proof-record checks,
schema checks, and diff checks returned GO.  The already sealed B77 full replay is inherited by
exact source locks rather than duplicated here.

B78 is not a Clay result.  It proves a longer exact local interval for one explicitly genuinely
three-dimensional fixed datum.  It does not continue that datum globally, treat arbitrary data,
exclude blowup, or prove an endpoint optimum.

## 2026-08-28 — B79 retains the modewise high multiplier

B78's endpoint decomposition showed that the degree-five-and-higher finite-center stretching
remainder dominates the `T` uncertainty.  B76 replaced its modewise multiplier by one uniform
`kappa`.  Retaining the pointwise bound instead gives, for `x=|p|_1/L_c`,

```text
A_i=sum_p [1+2x+3x^2/4]|c_i(p)|_box,  i=0,...,3,
A_4=kappa M_4.                                         (B79.J1)
```

The `A_4` line is a sealed fallback action factor, not a claim that the unconstructed weighted
moment of `c_4` equals `kappa M_4`.  Exact reconstruction shows the first four factors are about
`86.99%`, `84.16%`, `81.91%`, and `80.03%` of their old moments.  Replacing the first factor in
each of B69's same 90 ordered terms, with the same sole `1/6`, recovers approximately
`1.4666888621e20` at the B78 endpoint.

A permanent executable now locks and reconstructs B78, directly rebuilds the first four signed
coefficient fields, and uses the sealed component-box magnitude and per-positive-summand
`10^-40` upward rounding.  The ordered effective-moment digest is
`020d24441871958880f40cf78479511ac90a1e15659b07c4a0be10d81aa51234`.
The rebuilt one-sided high bound keeps the same 90 ordered B69 terms and sole `1/6`; its record
and degree-subtotal digests are
`1b9f59a543f1311ae0ef51a6b3586366a8400c1f6c4a122837eab7547f13b92b` and
`2d52d94979a932a1f07f78ca94cf574cd67e0c524bab6beffbb64cf259070d5c`.

The exact B78 endpoint is joined to `1/80,000` by 21 contiguous natural proposals with no
refinement.  One 256-row target tube is held fixed throughout.  All 336 ordered margins and 1,344
corners are positive; their digests are
`bff700cd451c3471604dbd45fac42d3fa9fc82c88b99799c3f027d3a1b35d007` and
`67418c880b6aefbd22e12bc1b8091404dd8e26b0cf0a79af606b08fcee7b0af2`.
The smallest exact value is approximately `6.482365735214108e16`, now at high-chart `-F` on the
first domain.  The independent tube at `13/1,000,000` assesses only two equal negative
chart-`T` lower enclosures and stops before every later gate and B65 call.  It is not an adjacent
point and cannot establish endpoint maximality, point monotonicity, or absence of reentry.

The frozen proof and executable hashes are

```text
f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109
8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a.
```

The nondeferred replay returned `8 passed, 1 deselected in 1568.91s`; its wrapper exited zero
after `26:24.50`, used `157%` CPU and `2,201,024 KiB` maximum command RSS, and recorded zero
swaps.  Stable-byte hostile review found and corrected one false narrow mypy reproduction command,
then returned GO on the final bytes.  Ruff, formatting, canonical strict mypy across 152 files,
proof-record checks, schema checks, and diff checks passed.  The single full transitive replay
returned `9 passed in 5827.93s (1:37:07)`.  Its wrapper exited zero after `1:37:59`, used
`17,703.70` user seconds, `181.27` system seconds, `304%` CPU, `6,918,700 KiB` maximum command
RSS, and zero swaps.

Full cubic symmetry supplies the still stronger recordwise minimum over all three placements of
`A_i`, with no new factor.  That strengthening is reserved for a later theorem rather than mixed
into the simpler B79 target.

B79 is not a Clay result.  It proves one longer exact local interval for the same explicitly
genuinely three-dimensional fixed datum.  It does not produce a cyclic self-map, continue the
datum globally, treat arbitrary data, exclude blowup, or prove an endpoint optimum.

## 2026-08-29 — B80 uses the full cubic symmetry

B79 bounded each ordered cubic record by placing its weighted factor in the first slot.  Symmetry
of the underlying trilinear form gives three bounds on the same scalar:

```text
A_i M_j M_k,  A_j M_i M_k,  A_k M_i M_j.               (B80.J1)
```

B80 takes their minimum.  It does not add the bounds, alter B69's 90 ordered records, or change
the sole `1/6`.  Fifty-one records strictly improve.  The record and degree digests are
`3d7b10544a0c35a5f7c05d3e547a36fc08f67c836d3ca54075efe6de91072eb1` and
`6a9f07a88de2b2ba64f57c4cf4b278e19506890cb88045852f72a6ca7cffe54d`.

The exact fixed-tube schedule extends from `1/80,000` through
`12877599369500853/10^21`.  Two failed high-`T` parents are midpoint-split, producing 23 accepted
domains in 25 evaluations.  All 368 margins and 1,472 corners pass.  The next degenerate grid
point also passes, while its preceding one-tick interval fails.  That interval stops at high-chart
`T`; point and interval enclosures remain distinct, and no maximality or reentry claim follows.

The frozen proof and executable hashes are

```text
20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835
c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22.
```

The first nondeferred replay exposed four strict Pydantic round-trip failures because serialized
fractions from `model_dump()` were passed back through strict Python validation.  The constructor,
schedule, and digests had passed.  Replacing only those serialized-boundary tests with
`model_dump_json()` and `model_validate_json()` repaired the harness without weakening strict,
frozen, or extra-forbid validation.  The corrected nondeferred replay returned
`6 passed, 1 deselected in 2426.53s`; its wrapper used `40:43.05`, `138%` CPU,
`3,459,392 KiB` maximum command RSS, and zero swaps.  Stable-byte hostile review returned GO.
The single full transitive replay returned `7 passed in 6739.87s (1:52:19)`; its wrapper exited
zero after `1:53:08`, used `18,770.20` user seconds, `335.84` system seconds, `281%` CPU,
`8,708,124 KiB` maximum command RSS, and zero swaps.

B80 is not a Clay result.  It remains one exact local interval theorem for one fixed, explicitly
genuinely three-dimensional datum.  It proves no recurrence, invariant neighborhood,
arbitrary-data continuation, blowup exclusion, or global regularity.

## 2026-08-29 — Beyond scalar tubes: invariant-route and cocycle screens

The B81 invariant-route screen records why endpoint extension alone cannot repeat forever.  The
underlying implicit scalar-radius sensitivity product is approximately `1.4510344615`, and the
comparison vector field points outward on every constant-radius boundary.  A plausible distinct
mechanism needs a periodically recentered finite low-mode set coupled to a dissipative weighted
tail, with an actual cyclic self-map.  The full quantified screen is
[`research/b81-invariant-route-screen.md`](b81-invariant-route-screen.md).

The first B82 matrix scout used the wrong normalized clock and reported invalid near-`-1`
logarithmic norms.  That error was retracted and corrected in the permanent record.  With the
sealed operator

```text
A(s)=L_c^-1 DN(p4(s))-L_c^-2 Lambda,                    (B82.J1)
```

exact rational block `LDL^*` proves homogeneous contraction of the isolated 512-dimensional
`E4` block on the whole B80 interval.  The certified rate is approximately
`5.2374460593e-12`.  This is a real finite-block theorem, but `E4` is not invariant.

B83 restores the exact coupling to the complement and gives a fixed-metric no-go.  An exact
82-mode Hermitian divergence-free direction has positive symmetric quotient approximately
`6.6301348509` at `s=0`.  B84 absorbs its 80 real tail coordinates into a 592-dimensional block.
A 40-bit dyadic nondiagonal metric then passes exact rational `LDL^*` for both `P>0` and
`-(A^T P+PA)>0`; the restricted block is rigorously Hurwitz.  It nevertheless leaks through
43,580 exact entries into 21,368 omitted coordinates, so it is not a full cocycle certificate.

B85 closes that first omitted layer.  The exact one-hop restriction has 21,960 coordinates and
292,224 nonzero rational matrix entries.  Its critical 2,264-dimensional strongly connected
component has three consistent floating rightmost eigenvalue estimates near `+68.916643011519`,
with residuals around `10^-12` and left/right condition approximately `1.242`.  This is strong
finite instability evidence, not yet an interval eigenvalue proof.  The eigenvector is highly
localized, so B86 is attempting a bounded interval Newton or exact Schur certification.  The next
blind closure would already add 367,524 coordinates; blindly growing Galerkin blocks is not a
scalable invariant mechanism.

These results and their exact ledgers are preserved in
[`research/b82-phase1-e4-exact-low-block.md`](b82-phase1-e4-exact-low-block.md),
[`research/b83-phase2-exact-schur-no-go.md`](b83-phase2-exact-schur-no-go.md),
[`research/b84-anisotropic-witness-bundle.md`](b84-anisotropic-witness-bundle.md), and
[`research/b85-one-hop-closure-spectral-frontier.md`](b85-one-hop-closure-spectral-frontier.md).
None controls the nonlinear residual, produces a self-map or return center, excludes blowup, or
proves global regularity or a Clay result.

## 2026-08-29 — B87 finds a global shear basin but not the finite bridge

The B81--B86 route ended with a representation failure rather than an infinite-dimensional
spectral conclusion.  B83 exactly rules out the fixed adapted diagonal metric, B84's nondiagonal
Hurwitz block leaks, and the B85 Ritz vector has omitted-coordinate residual approximately
`344.3027`, nearly five times its compressed value.  The fixed B80 Taylor center also has an
additive residual and no return relation.  B87 therefore selected one-way continuation toward a
known global basin.

### Endpoint reconstruction and exact lattice

The exact B57 recurrence was replayed through degree four and evaluated at the B80 endpoint.  The
coefficient supports and digests are

```text
c0       44  2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608
c1      658  d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df
c2     7478  1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555
c3    58142  585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a
c4   341258  20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64
```

The exact structure replay used `7:46.10`, `4,045,616 KiB` maximum RSS, and zero swaps.  Every
mode obeys

```text
k_x+1958 k_y = 0 mod 2197,
Lambda=span_Z{(-46,9),(9,46)},
|k_h|^2=2197(a^2+b^2).
```

The minimum occupied nonzero horizontal squared radii for `c0,...,c4` are

```text
48268090, 15223013, 248261, 228488, 186745.
```

No coefficient through degree four occupies the abstract first shell `|k_h|^2=2197`.  The launch
coordinates satisfy `a,b in [-754,754]`.  Mode addition, the heat multiplier, and Leray projection
preserve `Lambda x Z`, so the lattice statement is exact for the full solution while it exists.

The launch splits into 40 planar `k_z=0` modes and four slow horizontal-shear modes.  That split is
not autonomous.  The first shear derivative is its heat derivative, but exact second
differentiation gives four nonzero horizontal-mean modes.  One witness at `(0,0,-2)` is

```text
(
 18869603504347110947776000/11959780962160211211,
  1131379868953644697088000/11959780962160211211,
 0
).
```

Thus neither an unchanged heat-shear center nor permanent exclusion of Reynolds-stress mean drift
is available.

### Convention audit

The hostile audit separated three quantities that use similar letters in earlier ledgers.  B57's
`E_q` is cutoff kinetic energy, `X` is a coefficient-sum squared-vorticity norm, and the published
`K,E` are volume integrals with one-half factors.  On the side-`2pi` cube and at viscosity one,
coefficient norms must satisfy

```text
27pi^2 ||u||_2^2 ||curl u||_2^2 < 1                       (B87.J1)
```

to invoke the strict small-data corollary.  Equivalently, one may first multiply both half-squared
coefficient norms by `V=(2pi)^3` and then use `27EK/(16pi^4)<1`.  The Phase-0 endpoint script does
this conversion correctly.  A future validator must reconstruct total kinetic energy; no cutoff
row is a substitute.

B80's adapted terminal radius is exactly

```text
864686140958824632119701765648919
/1250000000000000000000000000000000000000
```

in normalized coordinates.  Its direct physical coefficient-`L2` implication is approximately
`0.0030395447`, while the corresponding curl implication is approximately `6.6778798`.  Neither
was propagated by the floating pilot, and neither is a terminal smallness certificate.

The full audit is
[`b87-duhamel-normalization-and-lattice-audit.md`](b87-duhamel-normalization-and-lattice-audit.md),
with SHA-256 `a8a925758e61ca53fb23895d244a7d6b1919f58fbfba5df40e13fed03a42b439`.

### Exact quotient cell, but no thin-domain theorem handoff

The horizontal lattice also identifies the solution with a periodic field on the orthogonal
quotient cell

```text
(2pi/sqrt(2197),2pi/sqrt(2197),2pi).
```

This suggested a qualitatively different shortcut through large-data thin-domain regularity.  The
source-locked Iftimie--Raugel audit rejected the application rather than the geometry.  For either
horizontal thin direction, the exact nonmean `H^(1/2)` norm has outward lower bound
`2.4883678300605208e7`; the relevant theorems require unspecified constants that their proofs
choose sufficiently small.  Neither horizontal direction eliminates the mean thin-component
condition.  Averaging in `z` makes the nonmean four-mode shear small, but `z` is the long side and
does not instantiate the paper's small-thickness mechanism.

This is an applicability no-go, not a singularity result and not a proof that every anisotropic
estimate fails.  The permanent record is
[`b87-thin-domain-applicability-audit.md`](b87-thin-domain-applicability-audit.md), SHA-256
`b9f9a1f09c43b90f4ad94367aa3c044490e8af68e460f38803000c2195217562`.

### Two sparse feasibility failures

The reconstructed binary64 center is extremely concentrated but still has 341,258 literal
nonzero modes.  Relative pair-preserving pruning retains 700 modes at `10^-10` and 1,620 at
`10^-12`; the discarded enstrophy densities are approximately `63.0132` and `0.0227948`.
These are floating diagnostics, not tail enclosures.

Attempt 1 froze a 6,000-mode cap and failed on its first coarse corrector when 7,212 modes
survived.  Attempt 2 separately froze 20,000 modes, 64,000,000 ordered pairs, 48 GiB RSS, and
smaller fast-layer steps.  Its coarse branch reached 9,422 modes and required 88,774,084 pairs;
the independent tight branch reached 8,520 modes and required 72,590,400 pairs.  Both returned the
predeclared `BudgetFailure`.  Neither reached the shared checkpoint at approximately
`2.0219e-9`, so there is no refinement comparison or evolved shear-distance result.

The precap first-variation proxies also grew rapidly and were never promoted to error bounds.  In
particular, the B80 radius was logged but not propagated.  These failures reject quadratic sparse
all-pairs convolution for the next pilot; they say nothing about the exact PDE trajectory.

The permanent report is
[`b87-phase0-endpoint-and-sparse-budget-failure.md`](b87-phase0-endpoint-and-sparse-budget-failure.md).

### A valid recentered global basin

The strongest B87 result is analytic and does not depend on either floating run.  At any smooth
time `delta`, define

```text
h=M_xy u(delta),
S_h(tau)=exp(tau partial_zz)h,
w(tau)=u(delta+tau)-S_h(tau).
```

The field `h` is a mean-zero two-component horizontal shear, and `S_h` is an exact global heat
solution.  Later horizontal-mean forcing remains in `w`; the proof makes no invariance assertion
about `M_xy w`.

With

```text
X=||grad w||_2^2,
D=||Delta w||_2^2,
a_h=||partial_z S_h||_infinity+(1/2)||partial_zz S_h||_infinity,
```

the two linear shear terms contribute at most `a_h X`.  Applying the published pointwise cubic
estimate with the artificial split `theta=2/5` retains the exact dissipation factor:

```text
X'+(6/5)D <= 2a_h X+[3375/(256pi^4)]X^3.                 (B87.J2)
```

Since `D>=X`, let `b_h=2a_h-6/5`, `B_h(t)=integral_0^t b_h`, and
`I_h=integral_0^infinity exp(2B_h)`.  Heat decay makes `I_h` finite, and the strict gate

```text
||grad[(I-M_xy)u(delta)]||_2^4
  < 1/{2[3375/(256pi^4)]I_h}                              (B87.J3)
```

gives a uniform future `H1` bound and global continuation.

For the original four slow modes,

```text
S(t,z)=2e^(-t)cos(z)e_1+(4/9)e^(-4t)cos(2z)e_1,
```

the exact derivative envelope is `a<=3e^-t+(16/9)e^-4t`.  A rational exponential witness and
`pi>3` give the time-independent sufficient gate

```text
||grad[u(delta)-S(delta)]||_2^4 < 9/1280000.              (B87.J4)
```

The frozen proof and executable hashes are

```text
d40b6f8cff6d8384224ed94a4fcd79fab81aceeabddca20c071e332ada3687ac
b8fe832dfaa63b2134797cfabc7f10480fc45696158b41f1848c6f9fea7aefcc.
```

The final-byte focused exact replay returned `4 passed in 0.14s`; the timed wrapper used `0.29s`,
`68,916 kB` maximum RSS, and zero swaps.  Ruff, focused formatting, and canonical strict mypy
across 154 Python files passed.

This is a real conditional global basin and a stronger terminal target after recentering on the
actual horizontal mean.  No validated endpoint currently satisfies (B87.J3) or (B87.J4).

### Next attempt and unchanged truth boundary

The next computation must begin at the exact 44-mode launch with zero incoming numerical error,
not inherit B80's conservative terminal tube.  It should use the transformed horizontal lattice,
strict one-third dealiasing, and separate outward enclosures for the terminal mean shear and the
nonmean `H1` seminorm.  The minimum transformed grid needed to retain the launch has
`a,b in [-754,754]`; a third all-pairs sparse run is not justified.

B87 does not prove global smoothness of the frozen datum, exclude a singularity during the finite
bridge, establish arbitrary-data regularity, or solve the Clay Millennium problem.  The exact
missing statement is a gap-free validated bridge from the launch to the strict recentered gate.

## 2026-08-29 — B88 Phase 1A validates the transformed FFT kernel

The quadratic sparse representation failed before a common checkpoint, so B88 first tested a
dense FFT in the exact horizontal lattice coordinates.  The predeclared grid was
`2304 x 2304 x 24`, with strict masks `abs(a),abs(b)<768` and `abs(m)<8`, binary64 arithmetic, at
most 32 FFT workers, a 64-GiB process address-space guard, and a 30-minute wall guard.  Its
conservative simultaneous-allocation ledger was `44.578125 GiB`, leaving `19.421875 GiB` under
the cap.

The launch has transformed extents `(754,754,2)`, so all 44 modes fit strictly.  Exact sparse
convolution produces 622 nonzero modes, of which 542 lie in the retained mask.  All 1,936 ordered
launch-pair sums were checked for modular aliases; no wrapped sum aliases into the strict retained
region.  Inclusive-boundary and noncanonical-wrap forgeries were both rejected.

The terminal run performed exactly one nonlinear FFT evaluation and one exact reference
evaluation.  It returned

```text
status                                      KernelPass
full retained relative L2 error    1.5469831984645824e-15
maximum mode error/reference max   2.4675162632379377e-16
maximum per-mode relative error    1.0189657878939764e-9
mean/reference max                 1.5305617111475928e-16
normalized divergence              1.5245058417672668e-16
```

The physical Leray projector was also mutated to use the transformed coordinate vector `(a,b,m)`.
That forgery had relative error `1.0459805191713887`, proving that the comparison detects the
coordinate error the transformed grid is most likely to invite.

`/usr/bin/time -v` independently recorded `22.48 s` wall time, `11,123,336 KiB` maximum RSS,
zero swaps, and exit status zero.  Before the terminal run, one schema-only attempt stopped before
the ledger, allocation, or FFT because Pydantic flattened a tuple-valued `Literal`; spelling the
basis as tuples of component literals was the only repair.  No numerical configuration changed.

The report and executed script were promoted byte-for-byte as
[`b88-transformed-fft-preflight-report.md`](b88-transformed-fft-preflight-report.md) and
[`b88-transformed-fft-preflight.py.txt`](b88-transformed-fft-preflight.py.txt):

```text
3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad  report
d1350bfc9034fe68b408bdbadc2bc3588a6f7050ad65c4106315f48305f64889  script
```

The orchestrator independently replayed the promoted bytes.  The second process returned the same
exact-reference, FFT-support, noise-summary, and projection-forgery digests and every comparison
metric bit-for-bit.  Its `/usr/bin/time -v` record was `22.31 s`, `11,122,396 KiB` maximum RSS,
zero swaps, and exit status zero.

### The pass does not close the PDE tail

The strict mask omits 80 exact first nonlinear modes.  An independent exact-support diagnostic
found omitted fractions `1.391931e-5` in squared `L2`, `1.587804e-4` in squared `H1`, and
`1.666608e-2` in `A1`; the least omitted physical squared frequency is `1,399,774,610`.  These are
tail diagnostics, not propagated enclosures.  No time step was taken.

The exact launch split suggests the next representation.  Its 40 `k_z=0` modes form a globally
regular planar 2D3C subsystem, while the four `k_h=0` modes form the exact heat shear.  Their cross
interaction, not either self-evolution, is the genuinely three-dimensional remainder.  A
first-Picard diagnostic places the nonmean physical `H1` near `2.56e-3` at `t=1e-6`, but higher
generations are uncontrolled.  Phase 1B must validate the planar trajectory and cross remainder,
charge every omitted Fourier mode and roundoff term, and stop only when the recentered B87 gate is
proved.  B88 Phase 1A is therefore a representation breakthrough, not a trajectory or regularity
theorem.

### Two scalar analytic closures fail, but identify the right propagator

The first independent audit kept the dynamic horizontal mean `h=M_xy u` and
`v=(I-M_xy)u`.  The exact energy exchange gives the useful conditional inequality

```text
||v(t)||_2^2
 <=||v(0)||_2^2 exp[-4394t+integral_0^t ||partial_z h||_infinity].
```

It is not a bootstrap: the horizontal gap supplies no vertical regularity to control the
Reynolds-stress forcing of `partial_z h`.  Standard enstrophy absorption fails by at least
`5.866e6`; the planar horizontal strain divided by the gap is `2.933e6`; and the passive-scalar
pointwise coupling misses gap absorption by `85.528`.  This rejects dynamic mean plus a scalar gap,
not a mode-resolved argument.  The permanent audit is
[`b88a-dynamic-mean-gap-audit.md`](b88a-dynamic-mean-gap-audit.md), SHA-256
`1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002`.

The second audit tested Fourier--Wiener and heat-semigroup contractions.  An exact component-box
calculation gives the fail-safe lower bound

```text
||U0||_(A^-1) >109.4684199,
```

where the classical global gate requires a value below one.  Keeping every exact launch heat rate
still gives the rational witness `J_box(1e-10)>20.8557676`, while the chosen linear closure needs
`2J_box<1`.  A fully explicit perturbation criterion around the planar-plus-shear background is

```text
F1 exp(2P2)<1/4,
```

but even optimistic heat-only proxies have `log(4F1)+2P2=113591.169`; the actual nonlinear planar
trajectory is not bounded by those proxies.  Static symmetric submultiplicative weights cannot
discount the Hermitian high pairs because `omega(k)omega(-k)>=1`.  The permanent audit is
[`b88b-fourier-semigroup-majorant-audit.md`](b88b-fourier-semigroup-majorant-audit.md), SHA-256
`a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939`.

These failures agree with the structure of Chemin--Gallagher's periodic large-data theorem: the
exact background is the global 2D3C solution plus heat shear, and the remainder is forced only by
their cross term.  The published constant is non-explicit and the general theorem pays an
exponential stability loss, so it does not certify this datum directly.  The next falsifiable
object is therefore the actual nonautonomous, mode-resolved linear propagator in vertical Fourier
blocks.  Proving that propagator small enough through the interaction layer would remove precisely
the scalar Gronwall loss quantified above; failing it would retire this route honestly.

## 2026-08-29 — B88 Phase 1B validates the split kernels and rejects the dense bridge design

The exact launch split was replayed independently:

```text
support U0/P0/S0             44/40/4
support B(P0,P0)             462
support Q(P0,S0)             160
support B(S0,S0)             0
B(U0,U0)=B(P0,P0)+Q(P0,S0)  exact
```

All 80 first-generation modes omitted by Phase 1A are `P-P` modes in the global 2D3C subsystem.
The initial cross forcing is completely retained.  This selected a split implementation, but an
independent mathematical review and an independent computational review both returned `REVISE`
on the first trajectory contract.

The mathematical review found that the terminal gate had not specified coefficient versus
unnormalized physical `H1`.  The conversion is

```text
G_phys^4=(2pi)^6 G_coeff^4,
```

so the ambiguity is a factor about `61,528.91` at the decisive fourth power.  It also found a
missing direct `P(delta)` endpoint error, an unstated numerical zero-mode contract, and schematic
rather than executable analytic-radius, bilinear, tail, and terminal-embedding constants.

The computational review found that SciPy 1.18.0 dispatches to its compiled DUCC extension rather
than pocketfft.  It also recomputed complete zero-padded lifecycles near `107.9 GiB` for fine
`R-R` and `170.0 GiB` for the declared fine `P-R` bands.  The proposed 59.016-GiB center ledger
was arithmetically correct but did not include those products, planar transfer, checkpoint/replay,
or time-dependent analytic-weight costs.  The two review hashes are

```text
e5c94b051bc3ae3c1d4defb2b23235f54d06636a078ad103be27b20596375bac
7715d9ea98617ccde53c9ba2796cd503cbf32a388e8ab1a7efc4ae278dfe3578.
```

### Planar kernel sequence

The first 2D wrapper stopped before a nonlinear transform: the inherited signed-axis routine maps
the sole index of an axis of length one to `-1`, creating a fictitious vertical derivative and a
Hermitian failure.  The V1 script/report hashes are

```text
01fc1db40e89cfe33fc3b913c4cf6fb43965411a06534fae1fbeceae8705a74e
b849063026c3c1b2eccd6579d75011ba4e24cb9ef2e9fb98177c8cdc49d6a502.
```

V2 changed only that adapter rule to `signed_axis(1)=[0]`, froze new bytes, and restarted.  Both
grids passed all 462 exact `P-P` modes, including the old 80 omissions:

```text
grid       relative L2              max per-mode relative     wall     peak RSS       swap
3200^2     1.6799681064088197e-15   3.6080550169085993e-10   2.52 s   1,220,368 KiB  0
4096^2     1.8114466759551714e-15   3.6401042836731403e-10   3.48 s   1,942,100 KiB  0
```

Both returned exactly zero Hermitian error, relative divergence below `1.60e-16`, and
wrong-coordinate Leray relative error `1.0459732395184551`.  The permanent V2 script/report hashes
are

```text
51049b4b2b93deb4904c86d5207100e68d1cb97b59b4eba86bd6adbd7cf5fdee
a678324671d55c13f2193dc2678f73757f8d32d7baf876163d25b73716f7491c.
```

### Fine cross sequence

The first `2560^2 x 30` cross packet computed the full nonlinear field and then projected to
nonzero vertical grades.  It passed the exact support and structural scans but failed the frozen
global binary64 gate after `34.59 s`, `17,090,436 KiB`, and zero swap.  The report schema had not
serialized raw candidate metrics before Pydantic rejection, so those values are unavailable and
were not reconstructed or invented.  Its hashes are

```text
ba5a99d443cff909624545d7e0eb878e662047f7f77468387e4b8f369234081f
24e77bf2c4c79bae11910f2b513a20ed0c4b77f1a76eb626b920084e34be0213.
```

The failure suggested catastrophic roundoff contamination from the much larger planar background.
V2 first serialized ungated metrics, then computed only

```text
Q(P0,S0)=P0 x curl(S0)+S0 x curl(P0),
```

with no `P-P` product in the floating path.  It returned `KernelPass`:

```text
exact Q support                     160
full target relative L2             3.6522790967169153e-16
maximum per-mode relative           4.302241917517908e-15
exact-zero complement maximum       1.564117609165391e-7
complement modes above gate         0
Hermitian error                     0
relative divergence                 6.183131404218938e-18
wrong-projector relative error      0.6414430902829802
wall / peak RSS / swap              21.55 s / 14,326,604 KiB / 0
```

The V2 script/report hashes are

```text
0de78614a9ad49fe2386594cc0c04723dcf96e864e075e48b9b8bfc59d29a8d2
cd3e7bbb8f21edeef02466a17ab130ed248ae200091e1c355f51f4a5878788c2.
```

The permanent route audit is
[`b88-phase1b-split-route-audit.md`](b88-phase1b-split-route-audit.md).  B88 validates the selected
finite kernels and rejects the incomplete trajectory design.  It takes no theorem-bearing time
step.

## 2026-08-29 — B89 moves exact arithmetic to residual checkpoints

The DUCC source-audit defect suggested an algebraic alternative.  Dyadically quantized modal
centers can be convolved by integer mixed-radix NTTs, uniquely reconstructed by signed CRT, and
projected with the exact integer Leray numerator

```text
|k|^2 c-k(k dot c).
```

For a scalar convolution coefficient bounded by `B` and CRT product `M`, exact reconstruction
requires the precomputed strict condition

```text
M>2B.
```

Nominal bit counts cannot replace this inequality.  Independent trial division and root-order
checks verified the twelve-prime tables for orders `2304`, `4096`, and `7680`; a separate valid
order-`3200` family repairs the first probe's omission.  Each twelve-prime product has 372 bits and
only 370 universally safe signed magnitude bits.

The mathematical audit returned `GO` for a bounded exact-center spatial-kernel prototype but
retained every quantization, center/error interaction, semigroup, time residual, set propagation,
tail, and B87 obligation.  Its permanent hash is

```text
f8bdf9c0f6c4c10554f9cbffc894e5f3eb4b7ce43f0d01c5c9694ec3669ad589.
```

Final packet review corrected one stale backend word in the audit: the executed SciPy transform
boundary is compiled DUCC, so exact NTT/CRT removes a DUCC/floating-transform error obligation,
not a pocketfft-specific one.  This changes no mathematical route decision.

The computational audit benchmarked an exact order-4096 integer roundtrip on the Ryzen 9 9950X.
The forward transform reached about `3.61008e9` radix-two butterflies per second.  Even this
optimistic anchor projects twelve-prime one-evaluation-per-step work to

```text
coarse/fine P + coarse/fine R = 14.25 transform-only hours.
```

Literal ETD2 needs nearly two nonlinear evaluations per step, before CRT, tails, disk, retries, or
replay.  Direct all-step exact NTT is therefore a resource no-go under the eight-hour packet.  The
computational audit hash is

```text
eb81570259071c4b11d852f5dc87e2e4b0b8ce5d90097f24211de69781ee54d8.
```

The selected hybrid boundary is sharper: DUCC constructs an arbitrary candidate path; a frozen
piecewise time reconstruction is quantized; exact NTT/CRT certifies selected spatial residual
nodes; interval time derivatives enclose the residual between nodes; and a slab self-map plus
analytic tails propagates a solution set.  A poor DUCC path then causes validation failure rather
than invalid mathematics.

Lessard's verified-convolution paper and Cyranka's rigorous dPDE-integration paper were archived
and line-indexed in `sources/README.md`.  They corroborate the separation between a verified finite
convolution, an analytic tail, and rigorous set propagation.  Neither supplies the missing B89
three-dimensional Navier--Stokes bridge automatically.

B89 is a validated design frontier, not a trajectory enclosure.  The unresolved question is
whether a small number of exact residual nodes plus analytic tails can close every slab through
`10^-6` and then satisfy the physical recentered B87 gate.

## 2026-08-29 — B90 finds the sparse route's cancellation obstruction

The next attempt tested a different representation question: whether heat damping makes the
finite-time bridge sparse enough that a complete interval residual can avoid the rejected dense
fine-grid lifecycle.

The first result was negative and exact at the support level.  The local nonlinear generations
grow

```text
c0/c1/c2/c3/c4 support = 44/658/7,478/58,142/341,258.
```

The growth is not monotone toward high frequencies.  Exact `c2` support contains transformed
mode `(7,8,0)`, physical mode `(-250,431,0)`, with horizontal square `248,261`.  Its output-to-parent
radius ratio is about `0.0140608678`; an opposite high-frequency pair has nearly cancelled into a
low output whose remaining-time heat factor at `10^-6` is about `0.780156`.  This is a concrete
counterexample to any pruning rule based only on large parent radius or radial heat damping.

The first-Picard analytic-`A1` scout found that modes needed for a relative `10^-9` tail fall from
622 at `10^-9` to 26 at `10^-6`.  The first-Picard dictionary stores 883 coordinates, but exact
rate grouping leaves 658 nonzero modal functions and 654 nonmean ones.  The next instantaneous
nonlinear screen visits 89,045 candidate output coordinates; 66,916 are bitwise nonzero at
`10^-9`.  The same diagnostic mass criterion needs 16,328 coordinates at `10^-9` and 79 at
`10^-6`.  The displayed magnitudes and heat factors are binary64 diagnostics.  They are not an
exact symbolic residual support, an interval trajectory, or evidence that can enter the B87 gate.

This rejects direct all-pairs coefficient pruning, pure Duhamel-tree expansion, unweighted support
closure, and radial shell pruning without signed angular information.  It does not reject adaptive
sparsity after the heat layer.

The selected test is a complete output-driven branch-and-bound on the exact first residual

```text
r1=B(H,H)-B(H+D1,H+D1),
```

where `H` is exact heat evolution of the 44-mode launch and `D1` is its exact first Duhamel term.
Every Cartesian input-pair block must either be subdivided, evaluated with outward arithmetic, or
charged to an explicit Duhamel discard ledger.  Discarded blocks remain in a shellwise dynamical
tail system containing center-tail and tail-tail terms; they are never forgotten.

The one-slab ladder fixes `h_j=10^-9/2^j` for `j=0,...,10` under these caps:

```text
wall / RSS / swap             300 s / 16 GiB / 0
branch nodes                  2,000,000
directed exact leaf pairs     20,000,000
retained output modes         100,000.
```

An independent hostile review found that the analytic weight, shell boundaries, budget allocation,
branch order, interval backend, and self-map coefficients were still schematic.  The current
terminal schema is therefore `SparseLedgerIncomplete`.  Once a complete immutable ledger is
hashed, the run may return `SparseKernelMismatch`, `SparseBudgetFailure`, `SparseClosureFailure`,
or `SparseOneSlabPass`.  Even the last certifies only one tiny slab.  It does not license
extrapolation to `10^-6` or basin entry.

The route audit was promoted, then corrected after independent review to use one residual-sign
convention throughout.  The permanent audited file is
[`b90-sparse-heat-weighted-route.md`](b90-sparse-heat-weighted-route.md), SHA-256

```text
bc5c79fc6224e009a9743d6608f7a47eeb43b2033e12a23f520d783ca9902c8c.
```

The original scratch report hash was
`f8d58ae24df3c54402f7bddf56ab75e05d99c88e03424c2fffe2645fb8874945`.  Its opposite-sign
expression was the forcing in the error equation, so all norm bounds survive; the signed residual
ledger now matches the later Chebyshev convention.  The three B90 scouts and three B88 scratch
dependencies were archived byte-for-byte to make the evidence packet self-contained.

The hostile review is permanent as
[`b90-hostile-review.md`](b90-hostile-review.md), SHA-256
`6c03e1859fc10961e870c433fb51b2c8be0a26ec6a9ed9d0f76426c785caba45`.  Its verdict was
`REVISE`; the permanent route report incorporates the correctable sign, support-label, and
unreplayed-shell findings while preserving `SparseLedgerIncomplete` as the remaining blocker.

The strongest current architecture is hybrid: structured convolution for the early 2D3C
background, sparse output-driven treatment of the initially zero 3D correction and late survivor
set, exact NTT/CRT residual checkpoints where their cost is justified, and an analytic tail
self-map covering the complement.  No theorem-bearing time step has yet passed.

## 2026-08-29 — B91 proves the frozen scalar ladder cannot close

Before freezing hundreds of thousands of mode-pair records, B91 tested the scalar gate itself.
For the component-box heat-Wiener majorant, the Dawson-function representation and the elementary
bounds `D(x)>=x exp(-x^2)`, `exp(-y)>=1-y`, and `sqrt(2/e)>4/5` give

```text
J(t)>(4/5)sqrt(t)(A0-t A2).
```

The exact derivative witness `A0-3tA2>0` holds through `10^-9`.  At the smallest B90 ladder
horizon `h=1/1024000000000`, the rational square-root witness `sqrt(h)>9/10000000` yields

```text
J(h)>
48163243247895907565425926085006411
/
25467976225526252800000000000000000
>1/2.
```

Thus every one of the eleven sufficient gates `2J(h_j)<1` fails.  This is an exact no-go for the
unweighted or nondecreasing scalar absolute majorant, not a lower estimate on the signed
linearized propagator.  Decreasing radius and mode-resolved geometry remain live.

The permanent proof/test hashes are

```text
087958dc0ce03cf58bc53a61615f6f3341f648c887adc795e373c295120e3710
2edd6b537059f7310fc0f795bf3b700ac6048156fb2b40504701b17e79e40867.
```

## 2026-08-29 — B92 spends analytic radius and closes a full-PDE slab

The outside-box move was to treat analytic radius as a consumable resource rather than a
nondecreasing regularity reward.  Set

```text
h=1/1024000000000,
alpha=100000000,
rho(t)=alpha(h-t).
```

For the paired bilinear form `Q(v,w)=[B(v,w)+B(w,v)]/2`, the divergence identity puts the
derivative on `k=p+q` with constant one.  The radius difference then contributes
`exp[-alpha(t-s)|k|]`.  Splitting the continuous scalar kernel at
`2/(e alpha^2)` and replacing every transcendental comparison with rational witnesses gives

```text
beta<9/200000000.
```

The executable reconstructs the canonical 44-mode B56 field, verifies its digest, rounds every
mode radius and coefficient magnitude upward on denominator `10^12`, and encloses the exponential
by a degree-60 rational Taylor polynomial plus geometric tail.  It obtains

```text
A_upper = 4856219.261342566460371... < 5000000,
A digest = 0d3d84d679466e90c52da121210f18ceae60e1df4952fb2014a10ea7a27d528a.
```

Exact sparse reconstruction independently gives 630 nonzero forcing rate groups, 622 `D1` modes,
658 center modes, and 654 non-shear center modes.  All 658 center modes are nonzero; an earlier
draft's `654 nonmean` label was false and was corrected before freeze.  The paired
rotational/divergence identity passes all 1,936 launch pairs, including 44 zero outputs, while
longitudinal, parent-derivative, and missing-symmetry-factor mutations fail.

For `c=H+D1`, `z=9/40`, and ball ratio `x=2/5`, the exact first-Picard ledger is

```text
defect ratio             7209/64000,
self-map upper               189/512,
self-map margin              79/2560,
contraction upper            117/160,
contraction margin            43/160.
```

The fixed point acts in the complete space whose weighted coefficients lie in
`C([0,h],ell^1)`.  It retains the entire infinite Fourier complement.  A finite-cover Volterra
argument gives uniqueness among all mild solutions in that space.  The certified physical time
exceeds the B80 endpoint by exactly

```text
459778714365319/1485172000000000000000000000
```

and by a ratio

```text
1450363281250000/990584566884681.
```

The final proof/test hashes are

```text
910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e
47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195.
```

Focused B87/B91/B92 replay passed 13 tests; Ruff and canonical mypy passed.  Independent exact
replay used different code and reconstructed all source, launch, beta, support, paired-identity,
and B80-comparison values.  The final hostile review returned `ACCEPT` with no actionable findings;
its hash is `e9756e87d0b80eec442cbfb7ec46a097ca9f6d8d01260f38c418a1b1c295278d`.

B92 is an explicit fixed-datum local full-PDE theorem, not a global theorem.  Its weight reaches
`rho(h)=0`, so no second slab, B87 entry, arbitrary-data regularity, singularity exclusion, or Clay
solution follows.  The next B93 attack asks whether the same contraction can preserve a positive
terminal radius and thereby expose a rigorous restart interface.

## 2026-08-29 — B93 preserves radius and glues a norm-only second slab

B92's zero-radius endpoint was an artifact of spending the entire chosen radius budget, not an
analytic necessity.  B93 adds the positive floor

```text
rho_*=1/100000,
rho1(t)=rho_*+100000000(h1-t).
```

For `k=p+q`, the added term is `rho_*(|k|-|p|-|q|)<=0`, so the B92 paired
output-derivative gain is unchanged.  The larger initial radius
`rho1(0)=689/6400000` requires a new launch enclosure.  Exact upward arithmetic gives

```text
maximum argument
 =6102052804052604373/1600000000000000000<5,
A1 digest
 =04b0c9843f91196255c23bd94b753f505455b2e9582ea1769eb6c06cb06155a4,
5330978<A1_up<5330979<16000000/3.
```

The first-slab cap `z1=6/25` with `x1=1/2` yields

```text
defect ratio             2016/15625,
self-map upper            15207/31250,
self-map margin              209/15625,
contraction upper             522/625,
contraction margin            103/625.
```

Endpoint evaluation in the complete variable-weight space gives the actual solution, not a finite
center, the strict bound

```text
sum_k exp(|k|/100000)|u_k(h1)|_2<9280000.
```

The second theorem uses only this norm.  With

```text
h2=1/15000000000000,
alpha2=150000000,
alpha2^2 h2=1500,
(8/3)alpha2^2 h2-2=3998>0,
(8/3)^8-2250=2014966/6561>0,
```

the exact kernel cap is `beta2<1/40000000`.  Thus `z2<29/125`; at `x2=1/2`,

```text
self-map upper       3624681/7812500,
self-map margin       281569/7812500,
contraction upper        12557/15625,
contraction margin        3068/15625.
```

The second fixed point starts from the actual first endpoint.  The heat semigroup and the two
Duhamel integrals glue exactly, and short-subinterval Volterra uniqueness agrees across the common
endpoint.  The resulting full infinite-dimensional solution reaches

```text
T=2003/1920000000000000
 =1.0432291666666666...e-12.
```

A separate alternative spends only half the terminal radius on the second step and reaches
`1939/1920000000000000` while retaining radius `1/200000`.  It is not composed after the main
second slab, and no third slab is claimed.

The final proof/test hashes are

```text
c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c
52f1e8cd5517444893e3ee9c3c688d9676b2386f4724d313423c17fb012b8477.
```

Two independent exact scouts reconstructed the launch, both bilinear gains, both fixed-point
ledgers, the endpoint norm, retained-radius alternative, and glued time.  The final hostile review
returned `ACCEPT` with no actionable findings; its hash is
`7913bb89aadc0961c9b16ca4f8738fe777a7d2b2cda62ca0f1dc798ac2d22516`.

B93 remains a local fixed-datum theorem: no optimality, third slab, B87 entry, global
continuation, arbitrary-data regularity, singularity result, or Clay solution follows.  The next
obstruction is no longer restart existence; it is preventing repeated scalar norm inflation and
radius consumption.

## 2026-08-29 — B94 proves a scalar-chain ceiling

Two independent reviews accepted the all-policy scalar recurrence argument.  For every finite or
countable schedule in the declared rational split/log plus first-Picard contract, the fixed-point
discriminant forces `z<1/4`, the logarithmic exponent obeys `m>=1`, and the exact split constant is
at least `9/8`.  Radius expenditure telescopes while the norm caps cannot decrease, giving

```text
sum_j h_j<2R0/(9M0)=1/4176000000000.
```

This is a no-go for that sufficient scalar certificate only.  It neither bounds the PDE lifespan
nor excludes signed, dissipative, or mode-resolved continuation.  The reviewed proof remains in
the B94 scratch packet and has not been promoted as a permanent theorem/test pair.

## 2026-08-29 — B95 proves the invariant-lattice shear Wiener basin

B95 splits the exact lattice-supported solution into horizontal mean shear `S` and complement
`q`.  The lattice identity

```text
|a(-46,9)+b(9,46)|^2=2197(a^2+b^2)
```

gives `R<=R2/2197` and `R1<=R2/46`.  With coefficient sums `A,D,R`, the complete upper-Dini system
is

```text
A'<=-A+2RR1,
D'<=-D+4RR2,
R'<=[-1+(A+R)/23+2D/2197]R2.
```

The proof passes finite output cutoffs only after integration on compact positive-time intervals,
keeps a separate partial sum for `D`, and returns through an epsilon first-exit.  The exact box
`A0<=3,D0<=4,R0<=4` closes with `c=1/2` and margin `34859/2324426`.  The resulting uniform norm cap
`193/23` supplies a common Wiener restart of length `1/1000` with squared margin
`20503/132250`, excluding a finite maximal time.

The final proof, executable, and independent `ACCEPT` review hashes are

```text
29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e
7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04
014a924745cd8a9cf0f71142769a7f582dec4aeeb0d1fe52cbcbb08e1036f6d8.
```

Focused B91/B92/B93/B95 replay passed 23 tests; Ruff and canonical mypy passed 158 files.  B95 is
conditional on basin entry and covers only the invariant rank-three lattice.  It proves no B56
entry, arbitrary-data regularity, blowup statement, or Clay result.

## 2026-08-29 — B96 turns entry into three endpoint budgets

An independent exact-rate-group scout reconstructed the B56 launch and all 630 nonzero
first-Duhamel groups.  The launch has `A=22/9`, `D=26/9`, and a rational upward complement cap
about `2.077632e6`; one exact coefficient alone proves `R>4` at launch.

At `t_*=3/10000000`, directed 90-digit arithmetic and triangle aggregation give

```text
A(H+D1)<5/2,
D(H+D1)<3,
R(H+D1)<12/5.
```

There are no first-Duhamel shear rows, so the first two bounds are the decaying original shear.
The active bridge target is now exactly

```text
A(error)<=1/2,       D(error)<=1,       R(error)<=8/5.
```

No current theorem supplies those bounds.  The next packet must charge the complete resolved
defect, every discarded mode, the analytic infinite tail, time error, projection error, and
roundoff through `3e-7`.  The first-Picard center is evidence for where to stop, not evidence that
the actual solution has entered the basin.

## 2026-08-29 — B96 seals the first-Picard entry frontier

The permanent B96 executable now reconstructs the literal B56 datum, all 630 nonzero exact
first-Duhamel rate groups, 622 `D1` modes, 658 center modes, and the 654-mode non-horizontal center.
Correctly rounded 90-digit Decimal exponentials are widened by one adjacent representable value in
both directions; coefficient magnitudes use rational upward square-root ceilings before every
nonnegative directed product and sum.  The promoted endpoint ledgers are

```text
T3=3/10000000:
  R(H)^+       0.8722606460752076622562184146...
  R(D1)^+      1.4639649417273051991055053790...
  R(H+D1)^+    2.3362255878025128613617237936...
  digest       e3b9357d257bd9b0927e6c4bbc3bb618bc8fd49aaff2fa061e7d96a61ff2a701

T6=1/1000000:
  R(H)^+       1.8486329153093039511e-15
  R(D1)^+      8.7582131327583601568e-8
  R(H+D1)^+    8.7582133176216516878e-8
  digest       c7bf2a6e40d513bc24d940522969b9fc6972b4edf74eefd1dd82301082c9b9df.
```

The `T3` center leaves the simple B95 remainder budgets

```text
A(error)<=1/2,       D(error)<=1,       R(error)<=8/5.
```

At `T6`, the directed center discharges `R(c)<=10^-6`; the general B95 gate accepts the larger
complete-remainder box `A(error)<=3,D(error)<=10,R(error)<=3` with exact margin

```text
37562558481480713/1743319500000000000>0.
```

The lattice summation was also promoted:

```text
C_Gamma^2<=195268/777116249<1/63^2,
R(f)<||f||_H2/63
```

for every non-horizontal `Gamma`-supported field.  This gives an alternative terminal trace target,
but no current energy residual supplies the required endpoint `H2` norm.

An exhaustive exact meet-in-the-middle enumeration found no primitive horizontal target at word
lengths one through seven.  At length eight, `(0,1)` and `(0,-1)` have exactly two multiset
representations each; exact polarization cancels one witness for each sign and leaves the nonzero
Hermitian pair at physical modes `(9,46,0)` and `(-9,-46,0)` in the formal coefficient `c7`.
The isolated values `2C T3^7 approximately 0.0215286` and
`2C T6^7 approximately 98.4392` are formal diagnostics only.  No Taylor convergence radius,
truncation error, or actual coefficient bound follows.

The first dense `3200^2` planar candidate was separately rejected.  Its initial nonlinear kernel
matched all 462 exact planar outputs to relative coefficient-`L2` discrepancy `3.22549e-16`, but
one attempt exposed an `int64` square overflow in `phi2`; after cast-before-square repair, the fixed
ETD2 schedule became unstable after its first step doubling and was stopped at `2.6e-9`.  There is
no immutable raw run log, terminal value, refinement study, or trajectory enclosure, so this is a
timestep-candidate failure and no PDE conclusion.

The frozen proof, executable, numerical-failure report, and hostile review hashes are

```text
c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4
08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b
7520b402b51527b4a3c5ecf85eb34ecdd19b67e656a2ccd10584d3d5e6c538b6
d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a.
```

The focused B96 certificate passed five tests; the locked B56/B92/B95/exact sources passed 25.
Ruff and canonical mypy passed.  The hostile review independently replayed every directed center
upper, both B95 margins, the `H2` embedding, all primitive witnesses, and the formal diagnostics,
then returned `ACCEPT` with no actionable findings.

The result is a permanent frontier, not basin entry.  No complete remainder bound through `T3` or
`T6`, B56 continuation, arbitrary-data regularity, singularity or blowup result, maximality claim,
or Clay solution has been proved.

## 2026-08-29 — B97 rejects Taylor and scalar block shortcuts

The primitive-shell delay does not create a Taylor radius.  The only existing full-PDE
Taylor-polynomial tail theorem reaches `1/5940688000000000`, exactly `1782206400` times shorter than
`T3`; its bootstrap denominator is already `-4480427/10000000` at the target even after deleting
the nonnegative center-mixing charge.  The whole-data scalar mild gate misses by factors greater
than `1681` in Euclidean coefficient norm and `4202` in the component-box norm.  Higher primitive
orders, nonprimitive `R`, and the shear `A,D` errors remain unbounded.  The exact delay is therefore
a support constraint for a signed validator, not a standalone endpoint estimate.

A different block screen found a useful cancellation and two exact falsifiers.  The planar B56
background is a triangular 2D3C system: a global nonlinear 2D velocity drives a linear passive
scalar.  It is not pure heat—the two horizontal shells generate 80 nonzero exact nonlinear modes.
After vertical Fourier decomposition, planar transport and the `i n b` phase are exactly skew in
block `L2`, while the exact heat-shear cost through `T3` is at most `13/15000000` in the squared
energy exponent.  This avoids the scalar `exp(C integral ||P||^2)` loss in principle.

Plain `L2` still fails.  In both initially forced blocks `|n|=1,2`, exact rational vectors

```text
W_n=F_n+(1/2000000000)A_nF_n
```

have positive identity-metric Rayleigh quotients about `6.9973e7`.  Any next certificate must use a
divergence-compatible nonidentity or time-dependent metric, validate the nonlinear 2D/passive-scalar
base, close horizontal Schur and vertical-grade tails, prove a quadratic self-map, and finally
recover all three B96 endpoint Wiener traces.  This is a bounded signed vertical-block cocycle
experiment, not yet a theorem.

## 2026-08-29 — B106 promotes the intermediate conditional handoff frontier

B106 reuses B96's exact 44-mode launch and complete 630-row first-Duhamel ledger to enclose the
finite 658-mode center `c=H+D1` at two later intermediate times.  The 90-digit directed
exponential construction, rational upward square-root ceilings, and upward product/sum path give

```text
T35=7/20000000:
  A(c)<22/9,  D(c)<26/9,  R(c)<13/25,
  center digest 8c5e896b823f08512904328cd78d018421337205d5d56dedc305ca81c99db146

T4=1/2500000:
  A(c)<22/9,  D(c)<26/9,  R(c)<7/50,
  center digest 12fcb9f7b77b232fd2b00cc75db89f12596fae58f6f0374557298a64ad5fab10.
```

No first-Duhamel rate group has horizontal-mean output, so `A(c)=A(H)` and `D(c)=D(H)`
exactly.  The non-horizontal trace is bounded without cancellation by the directed sum
`R(H)^++R(D1)^+`.  Collecting the two quadratic B95 charges reduces the exact gate to

```text
G(c0)=c0+(A+R)/23+2D/2197+(6429/1162213)R^2/c0.
```

The preferred balanced conditional remainder boxes are

| time | complete `(A(w),D(w),R(w))` cap | total corner | `c0` | exact margin |
| --- | --- | --- | --- | --- |
| `T35` | `(3,10,82/25)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T4` | `(3,10,183/50)` | `(49/9,116/9,19/5)` | `3/10` | `699973/34866390` |
| `T35` | `(1/2,1,97/25)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |
| `T4` | `(1/2,1,213/50)` | `(53/18,35/9,22/5)` | `1/3` | `1308789/58110650` |

Optional aggressive total corners `(49/9,116/9,39/10)` and
`(53/18,35/9,9/2)` also pass, with exact margins
`18798071/10111253100` and `15829/4648852`.  They are thinner optional targets; the balanced
boxes remain the preferred handoff contract.

The promoted proof, executable, and accepted hostile review hashes are

```text
22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea
994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6
b4b31467db9a0e913e28d8ecccac2d237fb8d9cd1db88ec2fe2004651210ae07.
```

The focused permanent certificate passed 16 tests.  The locked
B92/B93/B95/B96/B106 replay passed 41 tests; Ruff check/format and canonical mypy passed 160
files.  The hostile replay independently rejected six material mutations and returned
`ACCEPT` with no actionable finding.

This is a conditional frontier.  No complete remainder box, solution trajectory through
`T35` or `T4`, B95 entry, B56 continuation, Taylor convergence, arbitrary-data regularity,
or Clay statement is proved.  The isolated formal `c7` pair remains explicitly
non-trajectory evidence.

## 2026-08-29 — B107 seals exact forced critical-coordinate reachability

B107 reconstructs the exact physical launch split

```text
U0=P0+S0,
support(U0,P0,S0)=(44,40,4),
F=DN(P0)S0=2Q(P0,S0),
A=-Lambda+DN(U0).
```

The full 44-mode operator, not a planar-only or grade-preserving substitute, gives

```text
support(F,AF,A^2F,A^3F)=(160,3156,35962,263050).
```

The exact field digests are

```text
F     7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2
AF    664b88314d6d039a0b5e43de6fc85c2305a7f3447d97e86c2eb6aaa59f173ae7
A^2F  d4e75eee708f687cb428436d9b9c502dadd77716de8d409ae7f8bbd5af56d55c
A^3F  9f31e9a2596fde0f77169548f1c2e5604b6b1f5b84c32b4e37e4238f4ee41199.
```

For B85's four dominant critical-component records, the selected basis-1 coordinate is zero
through depth two and first becomes nonzero at depth three:

```text
(6841,-7022,-4)  imaginary  positive
(6841,-7022,+4)  imaginary  negative
(250,-4825,-4)   real       negative
(250,-4825,+4)   real       positive.
```

Each Fourier mode itself is already present in `A^2F`, but only in the opposite phase.  The
result is therefore phase-sensitive and cannot be recovered from support alone.

The accepted normalization audit strengthens the proof record.  From
`U=L v`, `s=L^2t`, and `L=4394`,

```text
A_phys=L^2 A_norm,
F_phys=L^3 F_norm,
A_phys^j F_phys=L^(2j+3) A_norm^j F_norm,   j=0,1,2,3.
```

Every scale is positive, so exact coordinate zeros and nonzeros transfer between clocks.  The
identity does not transfer a gain bound without the corresponding time and norm conversions.

The promoted proof, executable, and accepted hostile review hashes are

```text
dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f
67b747b4f86ce40c02e5567b4525e2b88e5a754e24c5b031e828a0fde103130e
3526ddaebace8273796cd6dcb3bcbca6cf867f9cd55dda69e1190b7552fea0ef.
```

The stable focused certificate passed 6 tests.  The locked B95/B96/B106/B107 chain passed 34;
Ruff check/format, Python compilation, and canonical mypy passed 161 files.  A separate-process
hostile reconstruction rejected eight material mutations and returned `ACCEPT` with no
actionable finding.

This is coordinate-projection reachability only.  It does not place a coordinate unit axis in
the four-vector Krylov span, prove forced overlap with the floating B85 Ritz vector, bound
finite-horizon gain, locate full-operator spectrum, establish instability, validate a trajectory,
prove B95 entry or continuation, or imply arbitrary-data regularity or a Clay result.

## 2026-08-29 — B105 promotes the validated frozen strain-grid lemma

B105 reconstructs the exact 40-mode planar part of B56 from the locked 44-mode launch.  The 20
Hermitian pairs generate 50 nonzero strain rows with exact row digest
`bdbe6477cfe8c4e5f0a4585f3ce9c4f9fdc6821dcd94b485efd56e4074978b00` and fixed coefficient
FNV-1a digest `9069298617245564568`.  Exact Machin, rational Taylor, and signed-integer interval
recurrences give

```text
Q cos(2 pi/4096) in
[4611680592556051597,4611680592556051598],

Q sin(2 pi/4096) in
[7074234977634093,7074234977634094],

maximum recurrence radius 564096,
root-table FNV-1a 8765787518845433688,
Q=2^62.
```

The exact coefficient/root error radius is

```text
rho =
3004568575707574306755038260296801697
------------------------------------------------
3608073519418384579824932256189423550464
<1/1000.
```

Every fixed-point strain numerator fits signed `__int128`: the maximum absolute component sum is
`114201714865156354` and the conservative product bound is 119 bits.  On the gated extended
`long double` platform, the release and UBSan scans certify all `4096^2` Sylvester tests at
midpoint threshold `5897600839`; the exact row-error bridge gives the strict grid cap
`5897600840`.  The minimum third minor is
`5.69181635247980721032e-11` at `(1124,537)`, above its `2048*2^-64` envelope.

The exact Hessian sum and continuum interpolation are

```text
H2 = 1156707567074634822981511/2000000000,

sup_y lambda_max(S(y))
  < 40734836836859210822981511/6710886400000000,

77910^2+2-continuum_cap
  = 29547286401977018489/6710886400000000 > 0.
```

The `K=77909` margin is negative, making `77910` the smallest cutoff proved by this particular
frozen interpolation.

The promoted proof, permanent C++ source, executable certificate, and accepted review hashes are

```text
1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e
bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62
94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d
4d6f6f942570740d0e6bf2a0139277e60936c58308be5d48b9abb39c49f3c206.
```

Accepted scratch provenance remains frozen independently:

```text
report  e20fed900798ed11ec773d372830731b17ada06b17c9eb9f347bb1a283d6dfb2
C++     bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62
wrapper 07ec9006e2f410c48f2d747e1b6fd67cb79169762910d7439997df793a431bfa
review  2c97a77aaf4c40439ca0cf9f2a7026572c3ab80057883bb6294c7e1880a70556
probe   5bda1452afd9035b92b31fefcfc98cf26ec131e4eec3ab3ea3cc7acc573b1ee8.
```

The permanent test never executes a scratch binary.  It compiles the permanent source into a
fresh pytest directory with the locked release and generic UBSan flags, runs both complete scans,
and compiles a `-mlong-double-64` mutation that must reject before scanning.  Four C++ mutations,
22 backend-ledger forgeries, and three source/build-ledger forgeries fail closed.  The focused
certificate passed 31 tests in 2.60 seconds with 211036 KiB maximum process-tree RSS and zero
swap.  The locked B92/B93/B95/B96/B106/B107/B105 chain passed 78 tests in 101.83 seconds.  Ruff,
format, Python compilation, canonical mypy across 162 source files, and diff checks passed.

The exact rational construction is inspectable across platforms, but the floating scan is
conditional on the observed x86-64 GNU/Linux/GCC environment, radix-two 64-significand-bit
`long double`, IEC-559 behavior, round-to-nearest, no reassociation/contraction, the locked
operation sequence, and the checked runtime/resource gates.  B105 proves only the frozen grid
cap, continuum interpolation, and high-horizontal-frequency cutoff.  It proves no finite
transition-band or Schur closure, no evolving planar-base or nonlinear trajectory enclosure, no
B95 entry or continuation, no arbitrary-data regularity, and no Clay statement.

## 2026-08-29 — B109 accepts the reachable memory-kernel design

The first B109 design was rejected for six substantive reasons: it omitted the operator-domain
and admissibility interface, treated a horizontal cutoff as if it closed the vertical tail,
blurred a frozen Arnoldi diagnostic into a nonautonomous gain, misstated the radii interval,
allowed qualitative post-selection, and overstated the B107 coordinate identity.

The corrected route now starts from a fixed finite physical-`L2` projection and the exact weak
elimination

```text
M(t,s)=P A(t)Q U_Q(t,s)Q A(s)P.
```

It partitions the complement into finite mean/transition boxes, high-vertical mean and
nonmean tails, a high-horizontal tail at every vertical grade, and the finite remainder outside
the Krylov core.  It distinguishes the B107 full-launch leakage from B102R's planar-only
successor fields.  Its nonlinear closure requires the mixed bilinear estimate and the strict
radius

```text
Delta_R>0,
r_-<R<1/(2 gamma C_Q).
```

The authorized autonomous preflight has one fixed residual-injection diagnostic and the ordered
statuses `BudgetFailure`, `IncompletePartitionLedger`, `ExactProjectionFailure`,
`FloatingRefinementFailure`, and `AutonomousLedgerComplete`.  No success threshold may be chosen
after observing a value.

The corrected bytes and independent hostile review are

```text
41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a  route
1e8a005b724e9bd97fe292dfc527a784e54dd85859cb577d6c73c11da1ccf72b  review.
```

The final verdict is `ACCEPT`, but no B109 run has occurred.  Acceptance is for the theorem
design and fail-closed experiment contract, not a memory bound or PDE result.

## 2026-08-29 — B110 accepts a relative-parabolic vertical-grade route

The outside-grid observation is that the B106 first-Picard center has exact vertical bandwidth
two.  A bounded grade-shifting evolution therefore has a minimum interaction count and factorial
off-diagonal tail.  Hostile reconstruction then found the reason the simple application was
invalid: of the 160 exact nonzero-grade `D1` rate rows, 80 carry nonzero vertical velocity, so
their action contains an unbounded input-grade multiplier.

The corrected design retains the bounded theorem only for genuinely bounded sub-blocks and uses
the interaction-picture estimate

```text
||B_r(t)V(t,s)|| <= kappa_r (t-s)^(-alpha) exp(omega(t-s)),
alpha=1/2
```

for the complete first-order shifts.  The order-`j` time simplex is then bounded by

```text
[kappa Gamma(1/2)]^j t^(j/2)/Gamma(j/2+1).
```

The forced integral gains the denominator `Gamma(j/2+2)`.  One-sided block decay uses
`kappa_mu`; the symmetric `exp(mu|m|)` algebra uses the larger `kappa_abs`.  A complete
application must still prove these constants with every horizontal/mean portal, treat the
unknown quadratic correction in the weighted mixed bilinear map, and trace the endpoint into all
three B106 components.

The final accepted design and permanent review hashes are

```text
1de304de1ffa8bb7a1acbaa5e910ec8607c4147bc190bcf5c1b5fb024e62b080  route
9a762685705e0476a05cf344b6994c88d7129247918e251905ebd99dbd81ef0e  review.
```

No B110 kernel constant or tail value has been computed.  This is a proof-valid route for owning
the infinite vertical tail, not a continuation or general-regularity theorem.

## 2026-08-29 — B111 converts the vertical derivative into boundary flux

B110's hostile correction exposed an unbounded `|m|` derivative in 80 exact nonzero-grade `D1`
rows.  B111 retains the sign that an absolute block norm loses.  For the periodic divergence-free
B106 center `a` and every periodic divergence-free tail field `q`,

```text
Re <q,(a dot grad)q>=0.
```

This identity survives a combined sharp horizontal/vertical Fourier projection because `q`
remains divergence-free and outputs orthogonal to `q` do not enter the inner product.  With the
exact B106 bandwidth `b=2`, an input below `M-2` cannot cross above `M`.  Both transport and
stretching low-to-tail terms therefore use only the shell `M-2<|m|<=M`; all high-horizontal
inputs are charged separately.

The resulting linearized hierarchy is

```text
D^+e_M <= -delta_M e_M+c_M e_(M-2)+h_M+f_M,

delta_M=inf_t[(M+1)^2-s_a(t)],
c_M=sup_t[||a||_infinity sqrt(K_h^2+M^2)+||grad a||_infinity].
```

For zero initial correction and `delta_M>0`, variation of constants gives

```text
E_M <= eta_M[c_M E_(M-2)+H_M+F_M],
eta_M=(1-exp(-delta_M T))/delta_M.
```

Along `M_j=M_0+2j`, repeated substitution has the exact product/source indices recorded in the
route.  With fixed `K_h` and uniform center bounds, `eta_M c_M=O(1/M)`, so its homogeneous product
has factorial decay.  The derivative is never treated as a bounded operator on the infinite
vertical chain; it is owned only on the finite boundary shell.

The accepted route and permanent review hashes are

```text
beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf  route
9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab  review.
```

This is the strongest current analytic route for the low-horizontal vertical tail, not a computed
tail.  The whole-slab center forms, complementary portals, nonlinear flux, endpoint map, and
trajectory remain unproved.

## 2026-08-29 — B113 certifies positive frozen tail numerical range

The first B111 application used a complete but coarse component-Wiener whole-slab center cap at
`M=100000`.  It returned `delta_M<0`; the dominant loss was the absolute treatment of the 630 D1
rate groups.  A deterministic signed scout then found a fixed space-time point where the negative
strain was about `1.8155e10`, but a pointwise strain value alone could not rule out a sharper
divergence-free sector form.

The next experiment therefore built an actual tail vector.  In transformed horizontal
coordinates, fix

```text
t*=1/168575810,
R=768,
L=1,
M=100000,
K_h=77910,
V=(58240399,664117652).
```

For every `(alpha,beta) in [-R,R]^2` and
`m in {100001,100002,100003}`, set

```text
p=(B(alpha,beta),m),
d_p=(V1,V2,-(p_h dot V)/m),
q_p=d_p exp(-i p dot x*),
x*=(3838/4096,1104/4096,14/64).
```

Hermitian reflection gives a real `14174214`-mode field.  It is exactly divergence-free,
mean-zero, supported above the vertical cutoff, and strictly below the horizontal cutoff because

```text
max |p_h|^2=2197*2*768^2=2591686656<6069968100=77910^2.
```

Energy and dissipation reduce to exact `S2`/`S4` box moments.  For each of the 658 center modes,
three exact intersection moments replace the millions of retained convolution pairs.  The first
binary64 scan found stretching/energy about `1.45095e10`, dissipation/energy about `1.08798e10`,
and a positive generator near `3.62977e9`.  That run was used only to choose the predeclared exact
packet.

The promoted test reconstructs 44 launch modes and 630 exact Duhamel rate groups after 15
pre-import source locks.  A self-contained rational Machin/Taylor/range-reduction engine encloses
all roots of unity and exponentials.  The permanent success gate is

```text
lower(F_+)-D_+ >3000000000 E_+.
```

It passes exactly.  The generator lower floor is `3629766261`, and the exact excess over the
three-billion gate has floor `629766261`.  The deterministic mathematical digest excludes wall
time, RSS, and swap telemetry.

The permanent artifacts and accepted hostile review are

```text
b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde  proof
bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446  test
488cf3672335744b5cc161e7127a08d2a0fde165fd1bc201a014a901f7dad129  review.
```

The focused replay passed 33 tests.  Independent verification recorded about 241 MiB maximum RSS,
zero swap, clean Ruff/formatting/canonical strict mypy/diff checks, stable start/end hashes, and no
actionable finding.

This is a precise negative result for the original bridge design and a positive result for the
finite-center linear mechanism: uniform unweighted internal-tail contraction at `M=100000` is
false at `t*`.  It does not provide an eigenvalue, a propagator bound, reachability, nonlinear
growth, a trajectory, B95 entry, continuation, blowup, arbitrary-data regularity, or a Clay
result.  The next tail attempt must move the cutoff, tolerate non-normal transient growth, or use
a different storage functional.

## 2026-08-29 — B114 exact anisotropic vertical portal

B113 forced a choice: either tolerate non-normal growth at `M=100000` or move the vertical cutoff.
The first static-cutoff design used

```text
c_M<=||a||_infinity sqrt(K_h^2+M^2)+||grad a||_infinity.
```

That expression is outward but structurally wasteful.  A grade-zero center mode cannot cross a
vertical cutoff.  It should not be charged to the boundary portal at all.  Moreover, only the
vertical component of a crossing center row multiplies the large vertical input grade; its two
horizontal components see only `K_h`.

This gives the exact support-localized coefficient

```text
c_M=K_h A_h,x+M A_3,x+G_x,
```

where every cap uses only center rows with nonzero vertical grade.  The exact reconstruction has
four nonzero-grade heat-shear modes and 160 nonzero-grade D1 rate rows, with 40 rows at each of
grades `-2,-1,1,2`.  Complete whole-slab Duhamel caps give

```text
A_h,x approximately 798.0212397524436,
A_3,x approximately   0.4861329874533,
G_x   approximately 7702446.083924841.
```

This was the decisive numerical change.  The original total-velocity cap was about `1.607e7`; the
crossing vertical velocity is below one half.  No signed grid or time subdivision was needed.

The internal damping still uses the complete center.  Reconstructing the B105 trace-free sign
conversion, planar heat change, shear, and all 630 D1 rate groups gives the same coarse signed cap
of approximately `2.00897433410e11`.  At the predeclared `M=500000`, the exact gate is

```text
delta_M             approximately 49103566590.97126,
c_M                 approximately    70119347.36676,
delta_M-700 c_M     approximately    20023434.23619 >0,
theta_M<=c_M/delta_M<1/700.
```

The first hostile review accepted every mathematical step but rejected sealing because the test
locked twelve predecessor artifacts and not its own proof.  The repair put the B114 proof first in
the 13-source ledger, updated both source counts, and added a proof-lock regression.  The rereview
returned GO with stable hashes

```text
d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf  proof
2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6  test
8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4  review.
```

The repaired focused replay passed 12 tests.  Ruff, formatting, compilation, strict mypy over 164
files, exact source/cap/mathematical digests, all one-field mutations, and diff checks passed.  The
adjacent locked replay passed 110 tests in about three minutes with about 1.19 GiB maximum RSS and
zero swap.

This is one linear low-horizontal shell coefficient, not a tail.  The shell input, product,
high-horizontal forward and return portals, B109 memory, residual, nonlinear correction, endpoint
map, trajectory, and continuation remain open.  The next exact candidate is the homogeneous even
cutoff product from `448294` to `500000`; a diagnostic band count puts it below `10^-47622`, but
that number is not promoted until its monotonicity and recursion indexing are independently
certified.

## 2026-08-29 — B115 homogeneous ladder product

The B114 coefficient has the exact rational form

```text
theta(M)=(B+A_3 M)/[(M+1)^2-S_bar].
```

Rather than scan monotonicity, direct expansion gives

```text
c(M)delta(M+1)-c(M+1)delta(M)
 =B(2M+3)+A_3(M^2+M-1+S_bar).
```

Every coefficient is positive and `delta(448292)>0`, so `theta` is strictly decreasing on the
entire relevant integer range.  Exact predecessor comparisons locate the first eligible even
cutoffs for bounds `1,1/2,1/10,1/100,1/700`.  The disjoint counts are

```text
39, 313, 3485, 22006, 11,
```

which sum to `25854`, and the endpoint identity

```text
448292+2*25854=500000
```

fixes the recursion indexing.  The product therefore multiplies `E_448292`; it does not start one
factor later.

The short exact band proof gives

```text
P<1/[2^313 7^11 10^47519]<10^-47622,
```

because `2^313 7^11>10^103`.  A separate full exact product tree reproduced pair digest
`6fac7911638de9537b4a03118eb70545224ec6cce53d16a2610de5f03f647546` and proved
`10^-62135<=P<10^-62134`; that stronger bracket is audit evidence only.

The promoted packet and final hostile review hashes are

```text
c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2  proof
5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924  test
7c41b37f596ba386c7b8a2cf5b3314b68c3c35545ed52abdb6b7c8bfd4979c9f  review.
```

The permanent executable passed 21 focused tests; the independent combined B114/B115 replay
passed 33.  Strict mypy passed 165 files, and Ruff, formatting, stable hashes, source locks,
mutation rejection, diff checks, and the full-product cross-check all passed.

This enormous coefficient suppression is conditional and homogeneous.  The base value
`E_448292`, high-horizontal forward and return portals, B109 memory, center defect, residual,
time/quantization forcing, nonlinear correction, initial tail, endpoint map, and B95 gate remain
unowned.  A source inserted near `M=500000` receives few or no subsequent factors.  B115 is not a
trajectory, continuation, arbitrary-data, global-regularity, or Clay theorem.

## 2026-08-29 — B116 exact first-Picard defect support

The B115 ladder left every additive source unowned.  The first source to isolate was not an
interval or quantization error: the B96 center is an exact finite analytic field.  Its prescribed
correction forcing is exactly

```text
g=Q(H+D1,H+D1)-Q(H,H)
 =Q(H,D1)+Q(D1,H)+Q(D1,D1).
```

Expanding every coefficient in the independent basis `t^d exp(-r t)` turns support into an exact
algebraic question.  The reconstruction owns 44 heat rows, 630 raw D1 rate groups, and all 160
resonant degree-one branches.  It builds the defect both directly and by the three-term expansion
and obtains an empty exact remainder.

The complete ledgers are

```text
H                      44 rows,     44 modes
D1                  1,092 rows,    622 modes
a=H+D1              1,128 rows,    658 modes
cross               22,348 rows,  7,478 modes
Q(D1,D1)           227,010 rows, 48,114 modes
g                  246,460 rows, 48,828 modes.
```

Every defect grade lies in `{-4,...,4}`.  Exact `+4` and `-4` slice replays independently found
770 symbolic rows and 728 spatial modes per sign.  Thus `Q_4 g=0`, `Q_448292 g=0`, and `Q_3 g`
is symbolically nonempty on exactly 1,456 spatial modes.  Exact initial aggregation gives
`D1(0)=g(0)=0` and `a(0)=U0`, so the correction has no initial mismatch.

The strict horizontal partition is also exhaustive:

```text
low horizontal      245,652 rows, 48,508 modes
high horizontal         808 rows,    320 modes.
```

All high rows have degree one and grades `+-1,+-2`; their analytic functions vanish at the
initial time.  This records a finite prescribed high-horizontal source but makes no pointwise
positivity statement and supplies no unknown-state portal bound.

The permanent packet and independent hostile review hashes are

```text
eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266  proof
983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d  test
3ccaf70887138843543685b59f3977506aa34139c59f556edb32230da5800ee4  review.
```

The independent focused replay passed 25 tests in 84.34 seconds with 1,423,212 KiB peak RSS and
zero swap.  Ruff, formatting, compilation, canonical strict mypy over 166 files, stable hashes,
source locks, exact slice reconstruction, mutation rejection, and diff checks passed.

B116 removes the prescribed center defect from every B115 vertical cutoff.  The base shell,
state-dependent `Q(w,w)`, all-horizontal graph form, signed nonautonomous evolution, endpoint
traces, B95 entry, trajectory, continuation, and Clay problem remain open.

## 2026-08-29 — B117 all-horizontal vertical boundary graph

B116 showed that the prescribed defect vanishes above vertical grade four, but the earlier B114
architecture still treated high-horizontal motion as a separate unknown portal.  That split loses
an exact cancellation.  With `Q_M` defined over every horizontal mode,

```text
Re<Q_Mw,(a dot grad)Q_Mw>=0.
```

All grade-zero horizontal transfers stay inside this energy.  The same rows preserve vertical
grade in both transport and stretching, so their `P_M`-to-`Q_M` crossing is exactly zero.

This correction is forced by an exact no-go.  The grade-zero launch row

```text
s=(17576,2197,0),  a_s=(0,0,700)
```

crosses the horizontal cutoff in either direction with amplitude `700|N|`; no finite directed
horizontal `L2` norm exists.  Retaining both sides in one skew energy removes the false portal
without discarding any horizontal mode.

Only nonzero vertical grades can cross.  The exact graph contains 40 nonzero horizontal shifts,
160 D1 rate rows, and four horizontal-mean heat-shear rows.  Euclidean rather than component-box
summation sharpens the complete whole-slab caps to

```text
A_h<631.405449413293,
A_3<0.486132987454,
G<4816168.37538235,
```

with ordered rational digest
`5c7970406ddef336d12dd277875d24cd0befa57f9ca77751f97ad285fea4430e`.

At the base cutoff `M=448292`, the old component-box Schur determinant remains negative.  The
proof-valid graph instead uses the full mode-dependent dissipative form.  For low-horizontal
boundary inputs, exact arithmetic proves `beta_L<4/5`.  For the infinite high-horizontal ray,
the finite shift radius `R_x^2=1254970340`, increasing output diagonal, and decreasing normalized
numerator reduce the complete ray to its endpoint and prove `beta_H<1/50`.  Orthogonal splitting
then gives

```text
2|Re<q,L_(a_x)p>|<(41/50)[D_S(p)+D_S(q)].
```

No horizontal truncation participates.

The permanent packet and hostile review hashes are

```text
4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0  proof
ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560  test
2103bb31dda6e948e91558d4dca5ea93524530b81f71d69da0249013d3da3c55  review.
```

Independent adjacent replay passed 59 tests in 4.18 seconds with 109,040 KiB peak RSS and zero
swap.  Ruff, formatting, compilation, strict mypy over 167 files, source/proof locks, exact
ownership and cap reconstruction, mutation rejection, and diff checks passed.

This is the first complete all-horizontal linear boundary interface at the B115 scale.  The next
proof obligation is an adjacent-shell block-energy theorem.  Separately, the exact nonlinear
projection-complement identity removes high-high interactions as an external tail source, but a
signed global `X_s` radius and B109 memory gain remain unproved.  No trajectory, B95 entry,
continuation, arbitrary-data, global-regularity, blowup, or Clay conclusion follows from B117.

## 2026-08-29 — B118 all-horizontal block-energy ladder

B117 supplied a strict relative form but not yet an iterated state inequality.  The first repair
was to respect the actual cutoff indexing: the 25,854 steps are at
`448294,448296,...,500000`, whereas B117 evaluated the base gate at `448292`.  Exact derivative
identities prove both the low-horizontal and infinite-ray normalized gates strictly decrease, so
the B117 `4/5+1/50=41/50` bound survives at every actual step without another horizontal cutoff.

The decisive algebra is the disjoint diagonal decomposition

```text
X_(j-1)^2=X_j^2+Y_j^2.
```

B117's leading two is consumed exactly once in the tail energy identity.  After integration,

```text
X_j^2<=(41/59)Y_j^2,
X_j^2<=(41/100)X_(j-1)^2.
```

The short exact comparison `41^31<10^50` and the divisibilities
`25854=31*834`, `12927=31*417` give universal state bounds

```text
X_N^2<=10^-10008 X_0^2,
X_N<=10^-5004 X_0.
```

The coefficients are strictly smaller.  The state bounds are strict only when `X_0>0`; hostile
review caught the original false universal `0<0` wording.  A second review caught a duplicate
equation label introduced by that repair.  The final certificate owns the zero solution and a
unique consecutive `1,...,34` theorem-label ledger.

The source calculation gives the exact nonnegative quadratic root

```text
X_j<=Z_j/2+sqrt[(41/100)X_(j-1)^2+Z_j^2/4].
```

Nested `Q_(M_j)f` sources are not disjoint, so they cannot be called source-owned.  Splitting into
the disjoint output shells `C_ell` gives the correct conditional `J_ell` formula, with exponent
`N-ell+1`, but every `J` entry gain is still open.

The stable packet hashes are

```text
388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922  proof
bef4c38a5faf7765a42b322a12e266054c5ddd3d4dfc0c4c4ef02dc33a2c6503  test
94fad2a994ef83e7987e34d64a1c6a1cafd670de4406866b2a92d3572909e06b  review.
```

Final independent replay passed 33 focused and 92 adjacent tests, all 25,854 exact cutoff checks,
Ruff, formatting, canonical strict mypy, unique-label checks, and stable hashes.

This is a powerful homogeneous suppression theorem, not an inhomogeneous trajectory bound.  The
base `X_0`, all source-entry gains, nonlinear radius, endpoint traces, B95 entry, continuation,
arbitrary-data regularity, and Clay problem remain open.

## 2026-08-29 — B119 nonlinear projection graph Gate A

The nonlinear tail was initially being treated as an independent high-high source.  Equal-weight
energy shows that this is structurally wrong.  For any real orthogonal Fourier projection `R`
commuting with Leray,

```text
Re<Rw,P[(w dot grad)w]>
 =Re<Rw,P[(w dot grad)(I-R)w]>.
```

The identity is only a pairing identity; internal projected output can be large.  An exact
six-mode oracle records absolute internal pairing `16` and signed internal pairing zero.  A
separate lattice family proves the directed high-horizontal-to-low-horizontal scalar `L2` portal
is unbounded even for complete real Hermitian fields: its normalized ratio is
`|u_n|/sqrt(2)` and grows linearly.

The graph-space replacement uses vertical polynomial/exponential weights and two horizontal
derivatives.  Exact max-shell counting gives `C_Gamma^2<53`; submultiplicativity and Euclidean
convolution then give the bilinear constant `4C_Gamma<32`.  On the staggered common projection,
the integer-grade boundary yields, for integer `M>=2`,

```text
||R_M P[(w dot grad)(I-R_M)w]||_2
 <32 M^-s exp[-sigma(M-1)]||w||_X^2.
```

This converts a hypothetical global graph radius into the three B95 Wiener endpoint budgets.  It
does not prove the radius.  The obvious unsigned graph Neumann argument cannot: exact B56 launch
arithmetic proves `8T||a(0)||_(X_0)>170000000`.  The next attempt must retain signed,
time-resolved transport/stretching or move to a heat-smoothed coefficient norm.

The first hostile review found that the exact Fourier helper was a direct but unlocked dependency
and that the common-tail theorem silently used integer `M`.  Both defects were repaired in the
proof, schema, source ledger, domain mutations, and exact helper assertion.  The stable hashes are

```text
5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81  proof
f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4  test
6927fc7ac1e42f8227853d74b1a70a0f9428d2602973343774b8bdf825ad9ca4  review.
```

Final rereview passed 33 focused and 78 adjacent tests, Ruff, formatting, compilation, strict
mypy over 169 files, source locks, exact normalization, domain mutations, and stable hashes.

B119 removes a false nonlinear source charge and supplies a complete algebraic tail factor.  The
signed nonautonomous graph gain, B118 source entries, nonlinear fixed point, B106 endpoint box,
trajectory, B95 handoff, arbitrary-data theorem, and Clay problem remain unproved.

## 2026-08-29 — B120 signed low-grade source-entry ladder

B118's homogeneous ladder was enormous but began from an unbounded `X_0`.  B120 closes that one
entry for a sufficiently regular zero-initial signed linear response

```text
v_t=Delta v+DN(H+D1)v+f,
supp f subset {|k_3|<=4},
G=sup_t||f(t)||_2<infinity.
```

The first improvement is temporal rather than spatial.  Termwise rational integration of B114's
same signed-strain decomposition gives

```text
I_0    approximately 4855.970959288979,
I_ph   approximately 10938.621769921774,
I_sh   approximately 0.000001155555,
I_1    approximately 1513.773283768813,
I      approximately 17308.36601413512<18000.
```

The decimals are display only; the exact component digest is
`f0f63607328c2812c16630cd59a8f945fad62aa1aa705e88a80f230d038512b0`.
Physical-`L2` transport skewness, the upper-Dini inequality, and Gronwall give

```text
X_0^2<10^18006 G^2,
J_0=X_0<10^9003 G.
```

The second improvement retains the cutoff dependence of B117's two directed factors.  At all
25,854 actual even cutoffs, exact rational lower square-root brackets produce census counts
`25854,25729,23256` for thresholds `1/2,1/10,1/100`, with digest
`7f6c854b3040f644d38e83fb22a7d5fd1a2496ace45fcf7b87c584407d18b221`.
The disjoint threshold partition gives

```text
product r_j<2^-125 10^-48985<10^-49022.
```

Combining the two pieces proves, for `G>0`,

```text
X_500000<10^-15508 G,
||Q_500000 v(T)||_2<10^-15507 G.
```

The endpoint factor two is explicit.  A pre-freeze version used strict inequalities in the
state recurrence and would have asserted `0<0` for the zero response.  Independent hostile review
caught the defect.  The final packet uses universal non-strict state inequalities and reserves
the strict displayed gain statements for `G>0`.

The stable packet hashes are

```text
46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab  proof
06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750  test
7aeb2386e256d733e8e3420fe452af554c65848494ea02ee39b302ab1ae125ad  review.
```

Final hostile replay passed 173 adjacent tests, Ruff, formatting, compilation, strict mypy over
171 files, source/self locks, exact square-root directions, unique labels, mutation rejection,
and stable before/after hashes.  The root focused replay independently passed 44 tests in 91.74
seconds with 1,425,644 KiB maximum RSS and zero swap.

This is a conditional signed-linear extreme-tail theorem in terms of `G`.  The source size,
low-vertical response, nonlinear graph radius, endpoint box, trajectory, continuation,
arbitrary-data regularity, and Clay problem remain open.

## 2026-08-29 — B121 first-Picard positive-majorant no-go

B120 made an extreme-tail implication available once a low-grade source size was known.  The
exact B116 defect supplies that size: summing all 246,460 symbolic rows gives
`G_coefficient<10^19`, hence unnormalized physical `G<10^20`.  Conditional on the rest of B120,
the endpoint tail would then be below `10^-15487`.

The missing low-grade closure cannot be supplied by the standard positive Kato/Wiener scalar
argument around `a=H+D1`.  A single exact heat-only mode gives

```text
L(T35)>85.018,       L(T4)>85.171,
```

where the strict radii-polynomial gate requires `L<1`.  Independent review caught the degenerate
edge in the first draft: at `L=1,Y=C=0`, the polynomial is zero rather than positive.  The final
statement uses strict positivity only for `L>1` and records that `L=1` cannot supply a negative
margin.

A separate 90-digit directed kernel calculation, aggregated by signed component before taking
magnitudes, proves

```text
R(y(T35))>15048,       R(y(T4))>12317
```

for the isolated heat response to the defect.  A single mode already exceeds the widest B106
remainder cap.  This does not lower-bound the actual nonlinear remainder; signed linearized and
nonlinear terms may cancel the isolated response.

Stable packet hashes are

```text
3d240762d272b360eb4b774b5683a5ae11dceaaa850f6f76e470763cda7f1aa0  proof
3c1556dccb3e6ccf79504341dc64000e90deded204e0408efb0a3a0b910fd22c  test
828dda6a9c6a92bf5ed88727fab8554ea5861f089e52e9a194df4e6d66c637ab  review.
```

Final hostile replay passed 21 focused and 111 adjacent tests, an independent series-based kernel
probe, Ruff, formatting, compilation, strict mypy over 172 files, stable hashes, and the repaired
boundary mutations.

B121 proves a route-specific no-go, not trajectory failure.  A signed non-diagonal gain or the
2D3C-linearized shear center is now mandatory; endpoint entry, B95, continuation, arbitrary-data
regularity, and the Clay problem remain open.

## 2026-08-29 — B122 exact 2D3C-linearized shear recenter

B121 showed that the heat-plus-first-Duhamel center pays an unavoidable positive scalar gain above
85.  B122 instead separates the exact launch into its globally regular 2D3C part and its four shear
modes:

```text
U0=P0+S0,       |supp U0|=44,       |supp P0|=40,       |supp S0|=4.
```

The triangular center evolves `p` by the exact 2D3C Navier--Stokes equation and evolves `b`
through the linearization about `p`.  The grade-zero base preserves each vertical grade, so the
four launch grades stay in `{-2,-1,1,2}` and Hermitian symmetry leaves only the positive two to
store.

The exact convention audit proves

```text
DN(p)b=-P_L[(p dot grad)b+(b dot grad)p]=2Q(p,b).
```

This sign and factor give the residual ledger

```text
c=p+b,
c_t-Delta c-Q(c,c)=-Q(b,b),
w_t=Delta w+DN(c)w+Q(b,b)+Q(w,w).
```

Therefore the correction source stays in grades `-4,...,4` and vanishes at launch.  The raw shear
rotational convolution is not zero; it has eight longitudinal modes whose Leray projections are
zero.  Both the proof and hostile replay freeze that distinction.

Stable hashes are

```text
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d  route
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82  proof
ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55  test
186d8b751f038cc162c39b5dce1c1274812a3f8b8cc0885a35dd21ebb592bcd2  review.
```

The implementer passed 21 focused and 110 adjacent tests plus Ruff, formatting, compilation, and
strict mypy over 172 files.  Independent hostile review reconstructed the two ordered rotational
terms and returned GO.

B122 is exact algebra/design only.  It validates no `p,b` trajectory, source size, signed gain,
nonlinear radius, B106/B95 entry, continuation, arbitrary-data theorem, or Clay conclusion.

## 2026-08-29 — B123 near-2D primary-source applicability audit

Five published near-two-dimensional/global-stability theorems were compared against the exact
`U0=P0+S0` split.  None supplies a directly checkable global-strong certificate for B56.

Iftimie 1999, Theorem 2.2 is structurally exact but has the nonexplicit gate

```text
|S0| exp[(2pi)^2V0/C(delta)]<C(delta).
```

Independent review caught and repaired the missing unnormalized two-dimensional Parseval factor.
Because the source does not quantify `C(delta)`, the verdict remains **UNDECIDABLE**.

Gallagher 1997, Theorem 2.3 fails for every possible positive displayed constant: the exact left
side is `3.049273344746169...`, while the maximum of its right side is
`1/(eV0)=4.8796551477679915e-13`.  Its Theorem 2.1 is only a weak-solution stability estimate.
Ponce et al. has the wrong domain and base, Zadrzynska--Zajaczkowski requires a two-component base,
and Chemin--Gallagher has an unevaluated constant and Besov interaction norm.

Stable hashes are

```text
fd0b00e9567652eea924bf79c343917ed67800926758a3af856eb90461913b34  audit
28f3f429f74064b07f571daff60be8a73f2107bf58a759f16b0e3d376e83be45  review.
```

Post-repair hostile review returned GO after source, norm, and byte-isolation replay.  B123 closes
only a literature shortcut; it proves or disproves neither the B56 trajectory nor general
regularity.

The independently reviewed B123-v1 triangular preflight contract was retired before execution.
Its hexadecimal checkpoint payload has a hard lower bound of `48.312 GiB`, already contradicting
the declared `24 GiB` cap, and six additional schema/environment/oracle defects prevent a
deterministic run.  The exact `E_2` nonlinear band center uses the same nine stored component
arrays while moving its residual entirely to grades `+-3,+-4`, so B123-v1 is scientifically
superseded except as an optional diagnostic control.  Permanent hashes are

```text
99df1f275f38d6e6bcb6034d0bdd6152664342f3ab829cb1d69748fbe23d4ae7  retired contract
986307254bc6dc102fce439dcc5d8aee003006c51ebfce9053411bb07be03cb8  review.
```

## 2026-08-29 — B124 shear-coordinate geometry no-go

A volume-preserving shear coordinate was tested as an outside-the-PDE recentering.  With
`Phi_t(y)=(y_1+a(t,y_3),y_2,y_3)` and `a_t=S`, the divergence-preserving Piola pushforward removes
the huge `S dot grad p` phase term.  Exact launch arithmetic reduces the projected defect norm
from approximately `8.856690265e9` to `1.636146083e3`, a factor of about `5.413e6`.

The improvement is not an exact conjugacy.  The Piola correction is forced by divergence freedom,
and its time derivative combines with vertical advection to leave

```text
P_L R_geo(0)=P_L[2p_3S_0'e_1] !=0.
```

Disjoint horizontal-velocity and passive-scalar modes prove that no scalar periodic coordinate
speed cancels the phase and vertical sectors simultaneously.  An exact coefficient witness rules
out pressure removal.  The physical pullback also creates infinitely many vertical sidebands.

The exact Taylor diagnostic gives 3,036 modes and norm `1.301282817522613e15` for `F_geo'(0)`.
The B122 source is zero at launch, and its 360-mode first derivative has norm
`1.321982116444549e14`.  This local comparison favors B122 by a factor of about `9.84`; it is not
a finite-time estimate.

Stable hashes are

```text
d8b3ccc608a70fa6c89b702bb929a1e9ed36a28535b278e371e6016404371e75  route
86bc72a9a0e3258f8f897f3dee28faa1505a1e09990ec3418923a1c532366a1e  oracle
5f35bd52c9ef8089eae00171b713e7742abd292c4968b27356f0054a11864ade  review.
```

Root replay reproduced the exact diagnostics in 2.08 seconds with 106,032 KiB maximum RSS and
zero swap; all 21 B122 focused tests passed.  B124 preserves a strong phase-preconditioner idea
and rejects one exact-normal-form route.  It proves no trajectory, gain, endpoint, continuation,
arbitrary-data theorem, or Clay conclusion.

## 2026-08-29 — B125 fixed-vertical-band global projected center

The nonlinear vertical-band projection supplies a stronger center than B122.  For every fixed
`K>=0`, the equation

```text
c_t=Delta c+E_KQ(c,c),       E_Kc_0=c_0,
```

is globally smooth.  The proof keeps all horizontal Fourier modes: it is a finite family of
coupled two-dimensional PDEs, not a finite-dimensional ODE.  Projection self-adjointness gives
the exact energy law, while the normalized-torus fixed-band inequality

```text
||F||_4^4
 <=(7744/49)(2K+1)||F||_2^2(||F||_2^2+||grad_hF||_2^2)
```

puts the center in global `L4_tL4_x`.  The resulting `H1` estimate is

```text
sup ||grad c||_2^2
 <=||grad c_0||_2^2
   exp[(81/32)(7744/49)^2(2K+1)^2||c_0||_2^4].
```

Horizontal Galerkin compactness and an explicit uniqueness estimate close the construction
without assuming an unprojected strong solution.  Exact Dirichlet-kernel counting proves that
the positive fixed-band embedding constant must grow linearly with the band width; consequently
this proof has no uniform `K` limit.

The B56 datum first fits at `K=2`.  Its projected center agrees with B122 through first order,
but its full residual occupies only exterior grades `+-3,+-4`.  The source vanishes at launch;
its first derivative has 160 modes, norm `3.115743836367038e13`, field digest
`3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508`, and squared-norm digest
`c10bfbf00149c3d00341d76fb77b81e9328e0cd2021b3aff46d0988f00361b38`.

Stable hashes are

```text
8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd  proof
b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577  test
c63962b5e28262f621845b8ac8cb15513f7025cee3b4ebd46ded6a68d04eb853  review.
```

Root replay passed 18 focused and 44 adjacent tests plus Ruff and strict mypy over 173 files.
Independent hostile review repeated the mathematics and executable checks and returned GO.

This is a real global theorem for the fixed-band output-projected center, not for the full
three-dimensional equation.  The later source, nonlinear correction, horizontal tail,
B106/B95 endpoint, B56 continuation, arbitrary-data quantifier, and Clay problem remain open.

## 2026-08-29 — B126 fixed-band source and relative-energy boundary

B125 makes the `K=2` projected center global, so its exterior source can be audited over all
time without assuming the full solution.  Projection contraction and the B125 spacetime `L4`
bound give

```text
int_0^infinity ||g_K||_(H^-1)^2dt
 <=(3/4)C_L(2K+1)||c_0||_2^4.
```

For `K=2` this is `(15/4)C_L||c_0||_2^4`.  A stronger `L2_tL2_x` source estimate follows from
the global `H1` and integrated `H2` bounds, but carries B125's enormous exponential constant.
Exact retained/exterior orthogonality yields the source-pairing gain `1/(K+1)`, hence `1/3` for
the smallest B56 band.

Against every Leray--Hopf solution with the same datum, the correction obeys a global relative
energy inequality with the correct `+g_K` source sign.  Its explicit Gronwall bound stays in
`L_infinity L2 intersect L2 H1`; it does not enter a Serrin or strong-solution class.  The plain
triangle estimate is already quantitatively better:

```text
ess sup ||u-c_K||_2^2<=4||c_0||_2^2,
int ||grad(u-c_K)||_2^2<=2||c_0||_2^2.
```

The initial exterior gap does not propagate.  Center interactions can return grades three and
four to retained grades in one step, and high/high interactions can return to grade zero.  The
hostile review additionally replayed an exact B56 exterior direction whose retained response has
grades `+-1,+-2`, squared norm `170/81`, and digest
`327b58e84a07dfc2d74a3ae20a3ddc9b7cdde5e988d7d8906f967ac0dac4e4c1`.

Stable hashes are

```text
1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31  audit
c5f126889388ac89e6e72450c616085b34d2cc2d94abc42eb89c5714fa5b8c75  review.
```

Independent review returned GO.  B126 is an unconditional source theorem and a sharp
energy-method boundary.  It does not make the source small, preserve the exterior subspace,
close a strong correction, prove B56 or arbitrary-data regularity, or solve the Clay problem.

## 2026-08-29 — B129 dynamic-storage obstruction and strong-metric packet

B129 tests time-dependent storage against the global B125 center.  Scalar storage preserves the
Euler cancellation but is exactly B126's integrating-factor energy estimate.  Unequal retained
and exterior weights fail more sharply: an exact Hermitian divergence-free six-mode triad has
retained/exterior transfers `+2/-2`, so

```text
T_(aE_2+b(I-E_2))(lambda w)=2(a-b)lambda^3.
```

Because the theorem quantifies over every state and every real amplitude while every other
state term is at most quadratic, a globally quadratic two-weight estimate forces `a=b`.  The
scope is narrow and exact: local-ball estimates, nonquadratic storage, and general
Euler-invariant metrics remain open.

Exact Riccati substitution confirms that Euclidean Feshbach graph energy pays a cubic defect.
The repaired route therefore states a noncircular strong-storage target with uniform metric
bounds, `kappa_D` dissipation domination, cubic and source constants, a strict invariant radius,
and outward slab-endpoint conversion.  These quantities are named obligations, not certified
B56 bounds.

Stable hashes are

```text
6a347ceea7c6abf7ab06fa7daab5417ab139d544f3defa56d91c8382bae33297  route
6d0ccce16833ac4a67931905cb7c09c216879920b33f6033e766bfcc32fcc705  review
9ce2aab0765c9e2376a5fe092fb236b320307e1c9195ef0b127ab25ff532bca7  test
```

Independent exact-byte rereview returned GO.  The executable independently reconstructs the
triad, both transfers, the all-amplitude witness, scalar equivalence, corrected radius algebra,
source locks, and frozen nonclaims.  B129 proves no successful full-space metric, strong B125
correction, B56 continuation, tail closure, cutoff-uniform theorem, arbitrary-data regularity,
blowup, or Clay result.

## 2026-08-29 — B128 a posteriori route audit

B128 audits published a posteriori strong-solution criteria against a future finite
reconstruction guided by the B125 `K=2` center.  The analytic route is **GO**: a reconstruction
does not first have to equal the infinite-horizontal center.  Its exact residual

```text
r_v=v_t-Delta v-Q(v,v)
```

can charge the vertical portal, horizontal cutoff, time reconstruction, and rigorous arithmetic
enclosure in one theorem input.  Dashti--Robinson Theorem 6.1 is the weakest audited existence
gate; Morosi--Pizzocchero Proposition 4.4 at `n=3` is the cleanest published constant-bearing
endpoint-error route.

The endpoint accounting now uses the correct center.  An `H2` error relative to `v_B127` is
converted to total `A,D,R` corners for `v_B127` and tested directly in B95.  It is not a B106
remainder box.  A literal B106 handoff must separately enclose `v_B127-(H+D1)`.

The current validator status is **NOT EXECUTABLE**.  B127-v2 lacks exact dyadic cubic-Hermite
`C1` reconstruction, complete undealiased doubled support, outward Sobolev range integration,
directed irrational/transcendental comparisons, and a proved interval Riccati authority.  A
new byte-locked B127-v3/B128 contract and capacity preflight are mandatory before a run.
Endpoint passage remains **UNDECIDABLE**.

Stable hashes are

```text
caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a  audit
e812d6f9823d93077a4d82da0789f2a7c4be3520f04feb358d2e209ece163f8e  review
5e8da4fafcf71c5ed9802bc07ecc029be719719416df9173e684dd0b4becb652  repair ledger (scratch only)
```

Independent exact-byte rereview returned GO for the audit and validator design.  No strict
Python executable was added because the artifact explicitly records that its outward validator
does not yet exist; a source-lock-only test would not certify the theorem gate.  B128 proves no
gate pass, B95 entry, B56 trajectory or continuation, arbitrary-data regularity, blowup,
global-regularity theorem, or Clay result.

## 2026-08-29 — B131 exact first-Picard a posteriori no-go

B131 evaluates the B128 sufficient criteria on the exact B96 first-Picard center
`v=H+D^(1)`, without a solver or quadrature in the proof.  Its residual is a finite exact field
with 246,460 polynomial-exponential rows.  A fixed channel at `k=(-13182,4394,0)` has exact
`f(0)=0`, positive rational derivative `A`, and a rational second-derivative cap `M` through
`T3`.  On `delta=A/(2M)<10^-9`, this gives

```text
int_0^T3 ||r_v||_H1 dt >=13895*A*delta^2/4>1.
```

The normalized Dashti--Robinson threshold is below `1/50` at all four requested endpoints, so
`DR1` fails.  The corresponding `H3` lower bound drives the least B128-normalized
Morosi--Pizzocchero equality control above `13895^2/2`; scalar comparison proves blow-up before
`4.453e-9<T3`, so `MP3` fails for the same center.

Stable hashes are

```text
714faa1c0394d1d355839c61ad5c0a8323c85e1b2dc318063b1e36ddac5555d0  proof
25c64684227948b5cd851cffc9b63e89d55d91fdb9d1e8b7043f9b63be2af322  review
e3d9c39434c6d8da94bbb943e0a123201479104440b55da0d49d3c81ee358201  test
b40409f8fefdea6b09d8c1fe025c76403e10c42f6635b7086e96948ade3f70ec  mathematical digest
```

The independently reviewed permanent certificate passed 13 focused tests and 43 adjacent
B96/B116/B131 tests, with Ruff, formatting, compilation, and strict local mypy green.  The
canonical strict mypy baseline still has one unrelated pre-existing import-untyped finding.

B131 rules out only the exact first-Picard center under the two frozen sufficient criteria.  It
does not classify the distinct B125 projected center, a higher-order or validated numerical
center, the Navier--Stokes solution, B95 entry, continuation, arbitrary-data regularity,
singularity, blowup, or the Clay problem.

## 2026-08-29 — B130 rigorous-integrator and resource boundary

B130 audits DLT's semigroup integrator and Cadiot--Lessard's Fourier--Chebyshev Newton method
against the exact B56 launch. Both published results are scalar and require a new signed complex
finite-fiber theorem for three-dimensional velocity, Leray projection, Hermitian symmetry, and a
first-order output multiplier.

Exact lattice arithmetic proves that every primitive coordinate basis sees launch half-width at
least 754. A declared fully resident dense-binary64 inverse at that width needs at least
37.7266 TiB for one scalar grade and 0.9211 PiB for five grades. A smaller source-faithful CL
rectangle starts with radius above `640/9`, and the published scalar restart inequality makes the
radius strictly increase. These results reject only those explicit designs; streamed, implicit,
factorized, and hierarchical wide representations remain undecided.

DLT's small fundamental core remains possible, but the published simple one-slab absolute tail
constant exceeds `10^1195` at `T35` and `10^1276` at `T4`. Retaining the negative heat exponent
turns the next question into a frozen adaptive-schedule and coupling preflight rather than a
one-slab launch.

The constructive part is the exact matrix-free Volterra identity

```text
(I-K_c)e=g+B(e,e).
```

Its resolvent has an explicit weakly singular iterate bound. Exact word reachability finds the
primitive horizontal axes only at depths eight and ten, motivating a signed grade-resolved
resolvent and analytic tail instead of a dense inverse or a scalar absolute majorant.

Stable hashes are

```text
21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943  audit
900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c  review
7b0d44d3f9b77ea44f1177844ec2dd1fbea26f0b2db5bea63c4923f78290fff2  test
12b2e48eb252ef61cdadbc42b794911651e68f1e90717a1781388bccf5c918e2  mathematical digest
```

Root replay passed 22 focused tests in 4.47 seconds with 291,992 KiB maximum RSS and zero swap;
independent adjacency passed 83 tests. The audit and hostile review are GO at their exact scope.
No trajectory, residual radius, endpoint, B95 entry, B56 continuation, arbitrary-data theorem,
blowup result, or Clay conclusion follows.

## 2026-08-29 — B132 exact `c_2` a posteriori no-go

B132 evaluates the two B128 sufficient criteria directly on the global B125
`K=2` projected center. It shares no conclusion with B131 unless independently
rederived.

The exact exterior channel `(6591,2197,3)`, component one real, has positive
`g_2'(0)`. A local `W_5` Dini bootstrap controls the second source derivative
through a rational interval of length about `1.172885e-96`, producing the
strict positive lower bound

```text
E1(T)>1.8546022927e-176>10^-200.
```

A separate launch coefficient `(6591,-2197,0)`, component one real `-402051`,
is energy-persisted for about `3.807271e-11`. It makes the Dashti--Robinson
threshold smaller than the source witness and gives a Morosi--Pizzocchero
linear exponent above `7.13e10`. Scalar comparison forces the least MP3 control
to blow up before `3.807272e-11<T3`. Thus DR1 and MP3 fail for `c_2` at all four
requested endpoints under the constants frozen by B128.

Stable hashes are

```text
2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299  proof
e24b3bcebf3f4e6ced56ee248c7cc75fa58f21fe78e992c873b92b8a45812b8c  review
0a1eb7fb23b95e46357633f96329adbd1fcf80828245a648503778aed0fdf108  test
8a3248591b956ca0f426fa50911cfc35606d3fd80231e766696ddc59b52929ed  mathematical digest
```

Independent hostile review returned GO. Root replay passed 10 focused tests in
52.84 seconds with 279,092 KiB maximum RSS and zero swap; independent adjacency
passed 30 tests. This rejects two sufficient positive-norm tests for one center.
It does not classify the full Navier--Stokes solution, prove or disprove
regularity, enter B95, establish an arbitrary-data theorem, or solve the Clay
problem.

## 2026-08-29 — B133 Cayley-graph localization boundary

B133 replaces cumulative launch sumsets by minimal word distance. Exact
primitive depths eight and ten give the global coercivity

```text
Lambda_h(a,b)>=(2197/200)ell(a,b)^2.
```

For an actually finite center core, convolution is finite range in word and
vertical grade. The exact B125 center is not asserted to have finite horizontal
support; applying the idea to it requires a proved analytic core/tail split.
The graph conjugation estimate now lives in explicit derivative-lost weighted
spaces and is conditional on a physical block-Schur majorant.

The first hostile review rejected three overclaims. Most importantly, formal
Carleman multiplicity `n` does not imply a block lower bound: the zero bilinear
map and cancellation examples refute that inference. The repaired route says
only that factorial diagonal weights follow *if* the physical Hermitian/Leray
blocks satisfy `||C_n||>=cn`. That lower bound remains open.

Stable hashes are

```text
2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9  route
bc8bae407f2429873e766d612a4e6542e0942744a5342f0b22f6e2883a0e40f1  review
8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2  test
```

Repaired exact-byte rereview returned GO. Root replay passed 19 focused tests
in 7.14 seconds with 323,200 KiB maximum RSS and zero swap. This is a certified
route boundary, not a propagator, trajectory, continuation, arbitrary-data, or
Clay theorem.

## 2026-08-29 — B134 continuous Newton recentering

B131--B132 show that raw positive-norm residual criteria are unusable for the
first-Picard and exact `K=2` centers. B134 instead solves the signed linearized
equation driven by the current defect and recenters. Exact bilinearity gives

```text
DF(v_n)h_n=-F(v_n),       F(v_n+h_n)=-Q(h_n,h_n).
```

For the B125 start, the guaranteed launch residual orders are
`1,4,10,22,46,...`. Independent exact reconstruction proves the first quartic
coefficient is nonzero: `Q(g_2'(0),g_2'(0))` has 6,350 modes, exact zero mean,
vertical grades `{-8,-7,-6,-1,0,1,6,7,8}`, and digest
`140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68`.

The conditional convergence statement uses the correct affine geometry:
zero-trace corrections live in complete `Z`, centers in `A=v_0+Z`, residuals
in `Y`, and right inverses map `Y->Z`. If their common norm `R` satisfies
`beta R^2||F(v_0)||_Y<1`, residuals decay doubly exponentially and the centers
converge to a fixed-datum solution. Certifying that common signed inverse bound
with the B133 tail is the new bottleneck.

Stable hashes are

```text
4907dc0c5a500ea570739644ea53999825cea5349e896a99810dd6325c1a056b  proof
06bcfcf06c5572df4596b007bccf919ba8a5b1fd5e9953e6a8144f3fc3aab1d0  review
9c6f9a6140719d2348ece40cc56d06c315a4b056b2b3b2b26409d4dadcbcd38c  test
30616b0ee5e47d58c1fd8afaa6599a464ec1db252845b16e4362c4a6160d1e0e  mathematical digest
```

Repaired hostile rereview returned GO. Root replay passed four focused tests in
2.41 seconds with 66,396 KiB maximum RSS and zero swap; independent adjacency
passed 67 tests. This is a center theorem and a conditional convergence gate.
It does not extend the B92--B93 full-PDE horizon, bound a correction, prove
B56 convergence or B95 entry, establish arbitrary-data regularity, or solve
the Clay problem.

## 2026-08-29 — B135 signed first-Newton core design

B135 asks the smallest useful computational question implied by B134: whether
the exact first signed correction around the B125 center has a certifiable
right inverse and quadratic residual reduction on `0<=t<=10^-12`. The core is
predeclared from the strongest `G_1` seed and its one-launch-hop ancestry:

```text
90 signed modes,
45 Hermitian pairs,
180 real transverse degrees of freedom,
Gamma digest 8beb6225f2f358dfb5d9d920bc0a0624e565fc2bc939ba239b434d5fa3719083.
```

Six fail-closed design iterations were required. V1 had ephemeral source
locks, omitted three diagonal residual blocks, and under-frozen mutation and
operation rules. V2 mixed incompatible time/block norms and had mutations
whose weakened formulas could survive. V3 replaced those with tautological
configuration-equality checks, and v4 correctly deferred two missing executed
witnesses. V5 closed both but froze the M11 mutant trace with the wrong sign.
V6 corrects it to `+2A` and received independent exact-byte GO.

The final comparison owns all nine `P/N/T` residual blocks. With the signed
core evolution and heat Duhamel operators in `D`, raw block gains in `E`, and
`M=DE`, all seven principal minors of `I-M` must be strictly positive. The
simultaneous norm `sup_t sum_i` requires the safe scalar

```text
R0=1^T(I-M)^(-1)D1,
```

not an unjustified maximum column sum of separately time-supremized blocks.
The exact remote-to-core witness

```text
p=(0,0,-2), q=(-129,73,5), r=(-129,73,7),
P DN(U0) T: b1.real at r -> b1.imag=-4394/3 at q
```

proves `B_PT` is nonzero at launch. It is a new exact mechanism result and
prevents tail feedback from being erased by bookkeeping.

Stable hashes are

```text
cc2e47b9e87fe6764e3fb204ae813ea4c81a15e2efee665309466147886e994a  design
9b0ba1e707ce2e088f9eea84acd9adbfd837bce6e38e9214707d74cb58b1496e  review
```

No implementation or scientific run occurred. The next packet must freeze the
actual implementation, strict Pydantic schema, canonical fixtures, primitive
operation manifest, 29 mutation-runner traces, and watchdog before any
allocation. B135 currently proves neither a right-inverse bound nor a Newton
step, trajectory, B95 entry, continuation, arbitrary-data regularity, or a
Clay result.

## 2026-08-29 — B136 exact-byte feasibility and infinite-tail boundary

B136 audited the order of operations before implementing the full B135
certificate. Architecture, test, and mathematical passes were independently
assigned and made no repository edits.

The mathematical replay matched all 20 permanent source hashes, the frozen
`U0/C1/G1` supports and digests, all six finite mode partitions, the 45
Hermitian core pairs, and the 180 real transverse degrees of freedom. It also
executed the M18 convolution independently:

```text
P DN(U0) T at q=(-129,73,5):
Cartesian=(9653618/3 i,-9653618 i,0),
frame=(z1,z2)=(-4394/3 i,0).
```

The test audit mapped every M01--M29 mutation to a named production operation,
independent frozen input, and distinct trace. None needs a successful
16-subslab trajectory. The implementation boundary should be a small feature
package whose algebra, strict Pydantic models, witness executor, runner, and
watchdog can be hashed independently. Existing B134 locked files must not be
refactored or imported as production code.

The environment audit found a fail-closed packaging gap: the ambient Python
3.12.3/Pydantic 2.13.4 environment differs from the available locked Python
3.14.3/Pydantic 2.12.5 environment, and `uv.lock` is pre-existing and
untracked. No schema or fixture hash was frozen under the ambient interpreter.

More importantly, B135 does not provide a computable infinite-dimensional
tail theorem. The exact B125 `c2` is finite only in vertical grade, not in
horizontal Fourier support. A valid first-correction certificate still needs
an outward weighted-Wiener horizontal-tail bound, a nonautonomous
core/near/tail portal theorem realizing all `d_i/e_ij`, complete nonlinear
tail return, and uniqueness linking the correction to the full PDE.

The research order changed on evidence: B136 is sealed as a theorem boundary,
and B137 attacks that analytic bridge before the full mutation/watchdog runner
is built. This records no trajectory, inverse, Newton step, endpoint extension,
B95 entry, arbitrary-data theorem, or Clay result.

Stable B136 hashes are

```text
d2189cda77a8fa561d56b6a0d520ee346e7a586d504cc83097e52baa8b7e9d13  boundary
c118ce895c4af9861b314064a5eeba61be4dee8e67db452d8eb79a52b85e1cd1  review
b6d70d7f7d294227547efe8307624878aab38c653fb8901c4822ab19ba07fc43  Python findings
f2919680168db632233fad30e0f0e04cacb0af93478ae875a52e227a9010bbfd  Python design
```

## 2026-08-29 — B137 exact projected-center finite-ancestry tail

B137 closed the first analytic gap isolated by B136. The exact B125 center is
not horizontally finite, so the proof expands it into finite homogeneous
trees rather than truncating it. In the B135 weighted Wiener norm, launch
labels with outward rational amplitude and frequency micro-ceilings are
majorized coefficientwise by

```text
partial_t Y=D(Y^2),
Y=s sum_j a_j exp(2t d_j Y).
```

Lagrange inversion gives exact positive coefficients. The reconstructed
launch satisfies

```text
sum_j a_j=1096992607706061/512000000 <2142564,
max_j |k_j|^2=1254970340 <35426^2,
x=9487809033/62500000000,
(87/32)x=825439385871/2000000000000 <1.
```

Exact evaluation through leaf count twenty plus a geometric tail from leaf
count twenty-one proves

```text
sup_t ||c2(t)||_W <2222670,
sup_t ||1_{ell>=3}c2(t)||_W <4453,
||K DN(1_{ell>=3}c2)|| <0.008906.
```

The written theorem proves the missing bridge from the formal majorant to the
actual center: the homogeneous series converges uniformly in `C_tW`, its
quadratic double series converges absolutely in `C_tW_-1`, Duhamel summation
is valid, word weight gives a positive analytic strip, and B125 uniqueness
identifies the result with exact `c2`.

Functional, hostile, and exact-replay reviewers independently returned GO.
The replay did not import B137 and matched every scalar coefficient and tail
digest. Review removed an unrelated hard-coded field and repaired the
zero-horizontal-mode inequality before sealing. Focused tests passed four
tests; owned Ruff and strict mypy gates passed.

Stable B137 hashes are

```text
f111030046c4ddb35d18198c6036a789a4600029460ec2026386db6abaffed7a  proof
8ed94e3f9fa869e31583ea92d4cb9f188688b5a06a4084a7cfad260daac38662  review
7f3c4078b09a65badacc18f89bb65ba6614bd284cb2393e42c7cb600e2340b50  implementation
8de00f370b6f8e35f5dbf6e78399e8dc0d10a38a26b8cc451f6307c9eb0d1404  test
a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c  mathematical payload
```

B137 is an exact infinite-horizontal-tail theorem, not a full 3D solution.
The next attempt is grade-resolved: bound the exterior source below eight and
combine it with a sharper weakly singular Volterra resolvent. If both bounds
survive exact replay, the local correction radii polynomial may close without
the much larger B135 signed matrix.

## 2026-08-29 — B138 projected-center correction radius

B138 completed the direct route proposed at the end of B137. The first test
run failed at collection because the production certificate did not exist;
after implementation, the focused suite passed four tests.

The positive tree was refined by final signed vertical grade using

```text
y_(n,m)=(1/n)[u^(n-1)w^m]
        (sum_j a_j w^(m_j) exp(2 tau d_j u))^n.
```

Intermediate `E2` kills were deliberately omitted and the full unresolved
tail was added to every retained grade. The resulting ordered exterior source
upper is `7.4002044129314095...<8`.

The linear solve retained the order of every weakly singular Volterra
convolution. If `V=K DN(c2)` and
`q=Cbar sqrt(2 pi tau/e)`, then

```text
||V^n K||
 <=(2Cbar)^(-1)q^(n+1)/Gamma((n+3)/2).
```

The complete operator series `S=sum V^nK` converges and satisfies the causal
mild identity. Rational comparisons give

```text
q^2<543428812179/47500000000<23/2,
||S||<285311670611/5593532203008<0.051008.
```

The radius `2/3` closes with sharper executable margins approximately

```text
self map       0.4307294,
contraction    0.0680099,
discriminant   0.9167438.
```

Thus `w=S[g2+Q(w,w)]` exists uniquely in the ball, uniqueness extends to all
`C_tW` mild solutions by short Volterra subintervals, and `u=c2+w` solves the
full three-dimensional periodic Navier--Stokes mild equation for exact B56
`U0` on `0<=t<=10^-12`.

Review rejected an early denominator-direction error and repaired a compressed
linear-uniqueness step. Exact, functional, and hostile final reviews then
returned GO on the final bytes. B137+B138 passed eight tests; formatting, Ruff,
strict mypy, and diff checks passed on the owned paths.

Stable B138 hashes are

```text
5025a351e6995636e0e5c30183e9220b5ae8dde96777be28a722d27b658ce738  proof
a9eb42804a3aeb77252ffe285b0e63e1719ae3f1ae4ce6297d849dc84d6df7d2  review
0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3  implementation
8633a14e2faeff615e9e13945b8aa7fb42524d77e07919478f532e791f67c3bf  test
e366f3cb6795f8146dbb5da7183f9f610e143d5d719a66e811dfb4e438cd2879  Python findings
f1aba20be4b99aa42b72b35ec10804345ea102ccc63ce1a200edf0c677fd9b0b  Python design
6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f  mathematical payload
```

This is not the Navier--Stokes Millennium solution. Its slab is slightly
shorter than the older B92--B93 certified horizon. A B139 exact rescaling to
`27/25*10^-12` is now the active attempt; preliminary caps are center
`<2230000`, source `<9`, inverse `<0.122`, with a positive radius margin.

## 2026-08-29 — B139 first certified full-solution horizon extension

B139 rescaled the positive homogeneous center tree to

```text
T=27/(25*10^12)=1.08*10^-12,
s=T/10^-12=27/25.
```

The first implementation test failed at collection because the B139 module
did not yet exist. After implementation and one documentation-cap repair, the
focused suite passed four tests. Every resolved total and grade coefficient
uses the exact factor `s^(n-1)`. The term-21 tail was recomputed with the new
ratio rather than multiplied by `s^20` while retaining the old denominator.

The exact certificate obtains

```text
q_T                     0.44573726837034... <1,
center upper             2229492.6309425044... <2230000,
exterior source upper    7.4957287752651345... <15/2,
right-inverse upper      0.1218919930277834... <1/8,
self-map upper           1.104646186814287... <5/4,
contraction upper        0.3047299825694585... <1,
discriminant lower       0.5542702610714441... >2/5.
```

The radius-`5/4` correction therefore glues to the exact projected center and
constructs the unique full `C([0,T];W)` Navier--Stokes mild solution for B56
`U0`, with spatial analyticity and classical smoothness. This endpoint is
strictly beyond the B92--B93 certificate by
`353/9600000000000000`.

Three independent reviewers examined identical proof, implementation, and
test bytes. Exact replay rebuilt 120 Laurent coefficients directly at the new
endpoint, reconstructed the 214,425-byte payload without importing B139, and
matched all seven component digests plus the mathematical digest. Functional
review checked the M-test, mild identification, Volterra inverse, all-space
uniqueness, gluing, and smooth bootstrap. Hostile review exercised the stale
denominator, wrong homogeneity, missing-grade-remainder, unordered-pair,
forged-inverse, and forged-endpoint failure modes. All three returned GO with
no actionable theorem defect.

Root verification passed the 53-test B125/B133/B134/B137/B138/B139 adjacency
selection in 23.20 seconds with 364,064 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 185 source files. The general
scanner parsed 185 files and 4,729 functions with zero errors and the unchanged
415 review findings. The Pydantic scanner parsed 185 files, 622 models, and
5,220 fields with zero errors and the unchanged 159 review findings. Both
outputs were redirected under `/tmp`. The permanent hashes are

```text
4970de279dbd2f9df8c4ffe16d89a9ecfff7bd13f677df1e938884e4af1f9c47  proof
de49a99f758274b3e1af5db234ea80121cd48df8c5b35967860eea755f6aaf62  review
d8dfd3705c2cbff09d8ca720d2d7c1a862508350e618655e2263ad206251112f  implementation
8139cdfb69d3bdfcfae39352b95d528afcde0218043c1108049f069f443a2571  test
33764eabfdfbbe304abcfa95ab7ea29bb916766a3cfc704b2ea911d17f7da22b  Python findings
169884c671049569ce5c851d737ea9312d27aed0a9fb2cffc496cbcbe854eb67  Python design
d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3  mathematical payload
```

This is a real finite-horizon advance for one exact three-dimensional datum,
not a reusable indefinite-continuation theorem. A read-only B140 preflight is
now testing `T=1.10*10^-12` with a sharper rational bound for
`exp(q^2)`. The larger objective remains a step whose constants can be
propagated repeatedly rather than another one-time interval extension.

## 2026-08-29 — B140 fractional-exponential horizon sharpening

B140 pushed the direct-from-zero certificate to `T=1.10*10^-12`. Its test
first failed at collection because the new production module was absent. The
implemented strict certificate then passed all four focused tests.

The exact rescaling uses `s=11/10` and recomputes the unresolved denominator.
The resulting quantitative chain is

```text
tree ratio              0.45399166222905... <23/50,
unresolved tail         0.006072234907598634... <61/10000,
center                  2231208.7854538225... <2231500,
exterior source         7.535861822706545... <61/8<8.
```

Integer rounding of the Volterra exponent wastes the narrow nonlinear
margin. B140 instead proves

```text
q_V^2<203/16=12+11/16,
exp(11/16)<2361/1184<2,
||S||<2(87/32)^12/2231500<117/800.
```

This closes a radius-`3/2` correction with simplified self-map margin
`3/3200`, contraction constant `351/800`, and discriminant lower
`6311/20000`. The source signs, gluing, all-`C_tW` uniqueness, and classical
bootstrap carry through the sealed B138 construction.

Exact, functional, and hostile final reviews returned GO on identical bytes.
An independent direct-at-`T` replay rebuilt all 120 Laurent coefficients,
recomputed all five grade remainder charges and six ordered pairs, and matched
the 312,979-byte mathematical ledger. All nine hostile mutation families were
rejected. The adjacent B125--B140 selection passed 57 tests in 28.08 seconds
with 366,704 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 187 source files. The general
scanner parsed 4,750 functions, and the Pydantic scanner parsed 625 models and
5,261 fields. Both had zero parse errors and retained the unchanged 415 and
159 baseline review findings; outputs were redirected under `/tmp`.

Stable B140 hashes are

```text
33bb3ffa7024dc3a989446c2a6a69ea8307469115dd76d49c7c341ca7a89a74d  proof
fc2c644907d79342b0cefe4438b6039dde09666e287610b1ad466da0841a5d01  review
a317e4300a892ef4ed4aef937835ce99198a277c0d1bd0a0fe1b4e8db8f9f35b  implementation
3365f4f21e982a42a3158eba508beeb47d9f54805f678909ce004c451fcf74d7  test
e650dd91f590612fa7fd20c42c2c4111e77965a97ef4d8b4857a27fc79b8daa5  Python findings
75b3a222051ea0a8a0be2941cbd05498bac417ce0d2e0f49f7b2ae6ec028cc80  Python design
f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed  mathematical payload
```

B140 extends B139 by `1/50000000000000`, but it still rebuilds from `U0` and
is not iterable. B141 is now active on a different theorem. For any endpoint
datum `v` with `||v||_W<M`, the standard mild map on the `2M` ball and
`delta=1/(16M^2)` has common nonlinear gain below `7/8`. With B140's endpoint
bound, `M=2231502` and

```text
delta=1/79673618816064,
T+delta
 =13850153234011/12449002940010000000000000
 =1.112551205968297...*10^-12.
```

That preflight is a reusable endpoint restart map. Its naive norm update is
still `M -> 2M`, so the guaranteed geometric step lengths have a finite sum;
the global problem remains open.

## 2026-08-29 — B141 explicit endpoint restart theorem

B141 is the first packet in this sequence that does not rebuild the entire
center from the original datum. It proves a parameterized theorem for any
certified endpoint `v in W` with `||v||_W<M`.

With `delta=1/(16M^2)`, the mild map on the `2M` ball has heat-Duhamel gain

```text
L=4M sqrt(2delta/e),
L^2=2/e<14/19<49/64,
L<7/8.
```

The factor `4M` retains both polarized bilinear terms. The map lands below
`15M/8` and contracts below `7/8`. The proof also establishes strong heat
continuity in weighted `l1`, zero trace of the Duhamel term, structural
closure, uniqueness among all finite-norm mild solutions, exact semigroup
gluing, and smoothness through a smooth endpoint join.

The B140 instance uses `M=2231502` and certifies

```text
delta=1/79673618816064,
new endpoint
 =13850153234011/12449002940010000000000000
 =1.112551205968297...*10^-12.
```

The TDD test first failed because `endpoint_restart.py` did not exist. After
implementation and removal of an intermediate untyped construction dictionary,
the four focused tests, Ruff, formatting, and strict mypy passed. Three final
exact-byte reviewers returned GO. The exact replay reconstructed the 12-line
restart digest and 314,829-byte nested ledger independently. Hostile review
rejected insufficient norm caps, wrong duration, a lost bilinear factor,
reversed `e` comparison, weak square gates, datum-free self-map, forged join,
and B140 tampering.

The B125--B141 adjacent selection passed 61 tests in 32.82 seconds with
368,204 KiB maximum RSS and zero swap. Repository-wide Ruff and strict mypy
passed on 189 source files. The general scanner parsed 4,764 functions, and
the Pydantic scanner parsed 628 models and 5,278 fields. Both parsed all 189
files without errors and retained the unchanged 415 and 159 baseline review
findings; outputs were redirected under `/tmp`. Stable B141 hashes are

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

The reusable map does not solve the accumulation problem. Doubling the norm
cap yields a total additional guarantee `4delta/3`; using `15M/8` remains a
finite geometric series. The next active fork is to obtain a dissipative or
mode-resolved endpoint update with divergent total steps, or to connect the
trajectory to B95's proved global lattice basin.

## 2026-08-29 — B142 universal scalar restart obstruction and B95 no-entry

B142 began as an adaptive-gain analysis on B141's fixed `2M` ball. Its first
test failed at collection because the production module was absent, then the
initial exact certificate passed four focused tests. Review found a genuine
scope gap: an adaptive scalar policy could also change the ball radius.

The final theorem closes that loophole. For an arbitrary ball `aM`, define
`A=sqrt(2delta/e)` and `s=Aa^2M`. The scalar estimates imply

```text
self-map cap          (1+s)M,
contraction           2s/a,
feasibility           a>=1+s and a>2s,
step                  (e/2)(s^2/a^4)M^-2.
```

With `x=M^-2`, splitting at `s=1` proves

```text
delta/(x-x_next)<e/16.
```

The complete adaptive sequence therefore has finite total guaranteed time
less than `87/(512M_0^2)`. The fixed `2M` ball retains the sharper
`87/(768M_0^2)` cap. For `M_0=2231502`, the arbitrary-ball horizon supremum
is below

```text
4706235973837/4149667646670000000000000
 =1.134123591226307...*10^-12.
```

The hostile reviewer caught a second exact issue before seal: because the
datum norm is strict, `a=1+s` is an admissible strict self-map. The repaired
proof uses `a>=1+s`; the final `e/16` inequality stays strict. Functional
review requested one further sentence explaining why a strict first-step gap
survives the infinite sum. All three reviewers returned GO on the repaired
final bytes.

The second B142 theorem reconstructs the exact launch coefficient at
`k=(6591,2197,0)`. The B140 heat lower minus every higher tree and the complete
correction gives `|u_k|>337000`. Transport across the B141 restart, including
the complete nonlinear Duhamel upper `130275/88`, leaves `|u_k|>335000`.
Every B95 gate requires `R<23`, and this nonhorizontal coefficient is part of
`R`. Thus neither certified endpoint is in B95.

The final focused suite passed five tests. The B125--B142 adjacency suite
passed 66 tests in 41.59 seconds with 370,012 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 191 source files. The Python
and Pydantic scanners parsed all 191 files, found zero parse errors and zero
owned findings, and retained the 415 and 159 baseline review sites.

Stable B142 hashes are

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

This proves that scalar self-map optimization is exhausted, not that the PDE
ends at the displayed horizon. The next attempt must be mode-resolved. The
concrete positive target is B106's `T_4=1/2500000`, where a full remainder
with `A<1/2`, `D<1`, and `R<213/50` would enter the already proved B95 global
basin.

## 2026-08-30 — B143 exact resonance boundary and parabolic-divisor handoff

B143 started from an unusually promising launch fact. An exact unordered-row
census found that all 160 resonances of the full B56 datum are precisely the
planar-shear rows absorbed by the B122 linearized shear equation. The remaining
480 rows are exactly the planar self-interactions and have minimum heat
mismatch `48268090`.

The first attempt was a resonant normal form: divide the remaining interactions
by their heat mismatch and hope the launch gap controls the correction. Three
independent analyses found the decisive falsifier. In Gamma coordinates,

```text
delta=2[2197(ac+bd)+mn].
```

B122 shear grades can never be exactly resonant, but the sharp nonzero floor
is two. More importantly, the actual first source jet has 640 nonzero typed
rows with mismatch counts `160,320,160` at absolute values `2,4,8`. The rows
aggregate to the already sealed 360-mode B125 derivative. A uniform
`48268090` or `2197` generated divisor is therefore false.

The route did not die completely. The full heat divided difference stays
bounded at small and confluent phase difference. The explicit source witness
has input heat rate `48268092`, output rate `48268094`, and

```text
|k| sup J<1930/36201069<1333/25000000.
```

This is a pure-heat row bound, not a bound on the signed nonautonomous response.
B121's large endpoint witness shows why coefficient size and feedback still
matter.

The permanent theorem also records the exact B122 normal-form identity and a
conditional two-block radii theorem. The only live architecture now is a
finite signed causal core coupled to an infinite analytic-Wiener tail, with
every portal and `Q(tail,tail)` return owned. For an arbitrary center, the
endpoint quantity is the signed affine remainder
`v(T4)-a_B106(T4)+h(T4)`, not `h(T4)` alone.

Review materially changed the result. It caught the omitted affine center
offset, missing causal/mild-path hypotheses, an overbroad description of the
witness-specific kernel bound, missing kernel-to-witness cross-validation,
and the distinction between unordered launch rows and typed shear-first source
rows. All three final exact-byte reviews returned GO after those repairs.

The final focused suite passed six tests. The exact B95/B106/B116/B121/B122/
B125/B143 adjacency suite passed 114 tests in 192.77 seconds, with 1,431,504
KiB maximum RSS and zero swap. Repository-wide Ruff and strict mypy passed on
193 Python files. Both deterministic scanners parsed all 193 files without
errors and retained the unchanged 415 general and 159 Pydantic baseline
findings; B143 introduced no owned scanner finding.

Stable B143 hashes are

```text
c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4  proof
ccdaa4b880263dc4ae73e84bb40490212ee959be7055eb8c75b680cf453f7e02  review
2697fd057914b55183e697f44ee3ca1b0dd9c6035e0f4ec3f97129f847bb58a2  implementation
2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3  test
681784a75aaae50c9923dcf6d87d8fb6dabd67957fc5d23b6d6150ff9d327b7d  Python findings
685ee54e1c05a2edbedb72b32a653abf6311923e87899dd51f840d525c256ff4  Python design
23e32c05cbffaa3eac41cc4659a8a66e4b7c40e2305e4e6dd9bb194097180d86  mathematical payload
```

This is not a proof through `T4`, B95 entry, global regularity, or a Clay
solution. B144 now starts with the smallest signed source/witness Krylov core
and an exact omitted-chain bound. A finite-core response alone cannot pass or
fail the theorem; the tail allowance and nonlinear radius must be present.

## 2026-08-30 — B144 exact signed first feedback and causal chain bound

B144 tested the most immediate live alternative to the failed positive
majorant: retain signs and evaluate the nonautonomous linearized response at
the single B121 mode that dominates the heat-only endpoint.

For `a=H+D1` and `g=Q(a,a)-Q(H,H)`, exact substitution fixed the sign before
any computation:

```text
w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w),
y0=K g,
y1=K[Q(a,y0)+Q(y0,a)].
```

The target is `k0=(-338,1690,0)` with heat rate `2970344`. Reverse reach
through every one of the 658 center modes found 491 occupied source modes.
The 4,788 retained source rows transformed into 6,227 exact `y0` rows. Both
ordered bilinear terms produced 21,484 nonzero raw interactions, which
aggregated to 369 target forcing rows and 487 exact `y1` rows. The smallest
forcing rate is `2970346`, so the actual computation reaches the B143
mismatch-two boundary rather than silently restoring a large divisor.

The signed endpoint result was not the hoped-for cancellation:

```text
|y0_k0(T4)|      =1460.51424901047936348646...,
|y1_k0(T4)|      =2765.11606896399867277583...,
|(y0+y1)_k0(T4)| =2841.75810647345933572239....
```

The first feedback rotates the coefficient and enlarges the prefix. A
150-digit direct divided-difference evaluation independently landed strictly
inside all six 90-digit component intervals for the free response, feedback,
and sum. Replaying `-k0` proved exact Hermitian conjugacy; every retained
field is exactly transverse.

The pair contribution to B106's `R` functional makes the next quantitative
obligation explicit. Any actual endpoint satisfying `R<213/50` must have
`|w_k0|<213/100`, so the aggregate omitted remainder `h1=w-y0-y1` must cancel
more than `2839.628106473459...` at this mode. This is not called an analytic
tail and is not asserted as a lower bound: it includes all higher same-core
linear chains and the nonlinear response.

The accompanying abstract theorem replaces a geometric Neumann requirement
with causal time ordering. After exact Schur reduction, `x_C=d+Mx_C`. If the
two cross propagators are bounded by `a kappa_1/2` and `b kappa_1/2`, then

```text
||M^n d||<=D(abT)^n/n!,
```

and the omitted chain has an executable exponential-tail bound even when
`abT>=1`. Current finite portal, analytic-tail inverse, and nonlinear-radius
constants remain absent, so this theorem is architecture rather than a
numerical endpoint enclosure.

The TDD test first failed at collection because the production module did not
exist. The first green implementation reproduced the independent temporary
calculation, after which strict typing found and repaired two literal-type
boundaries. Independent review also found a real defect in the original
scratch certificate: ordinary Decimal subtraction had rounded the necessary
cancellation lower bound in the ambient 28-digit context. The permanent
implementation uses explicit `DOWNWARD.subtract` and `UPWARD.subtract`; its
proof and test never rely on the defective scratch value.

The pre-implementation scanners parsed all 193 existing Python files without
errors and retained the 415 general and 159 Pydantic baseline review sites.
The permanent strict Pydantic mathematical payload is

```text
6770b170b9fa2af3c298e59575c987aefd226605e5a84359b1840e713e3dd3c3.
```

B144 is not the full linear response, a nonlinear radius, B106 entry, a
trajectory through `T4`, B95 entry, global regularity, or a Clay result. The
next exact calculation has already found that the second signed feedback is
much larger again; it must be sealed separately and then paired with a finite
omitted-chain and nonlinear allowance before it can classify the route.

Final verification passed. The focused suite passed four tests. The exact
B95/B106/B116/B121/B122/B125/B143/B144 adjacency selection passed 118 tests
in 236.13 seconds, with 1,432,804 KiB maximum RSS and zero swap.
Repository-wide Ruff and strict mypy passed on 195 Python files. Both scanners
parsed all 195 files without errors; the baseline remained 415 general and
159 Pydantic review sites, with zero owned B144 findings. Stable hashes are

```text
5405859a38892dcb0d7998cb62ed7fc8edd8594c7c070817f1fc48f2e7e39858  proof
ce360e9ebd123e0230e1b529f8ab8ec8bd27c884a5d066169f8ebb1db30f3a70  review
cb59f0ef88883c16d635638524a2009959533d140c9eed4378c19b3ea766bbee  implementation
956f0f828f9056959cb1b75f1d781b96d77724e8a017cec4688af76b62aff30d  test
c4287f5428c6ccf2d2cc23a471e2182a1274689e9c7538f3145b0b1268fd304c  Python findings
4865030a0c68af1b900898a5f08600ee2195f3f34449a123bf862efb3c18e995  Python design
6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416  shared types
6770b170b9fa2af3c298e59575c987aefd226605e5a84359b1840e713e3dd3c3  mathematical payload
```

## 2026-08-30 — B145 signed-replay audit, B121/B144 precision correction, and exact second feedback

The first apparent B145 seal was withdrawn. Independent construction of the
negative target produced a signed component interval disjoint from the
positive interval after normalization. That failure was real certificate
evidence, not numerical noise.

The root cause was ordinary unary negation on a 90-digit `Decimal`. Python
applied the ambient 28-digit context, so the normalized negative endpoint lost
digits before comparison. Replacing unary negation with `copy_negate()` fixed
that path. The audit then found the same class of inherited defect in B121 and
B144: `abs(Decimal)` rounded endpoints to the ambient context before directed
squaring. Those paths now use `copy_abs()`, and affected exponential arguments
are formed by an explicit 90-digit context.

The correction chain was rebuilt in dependency order. Corrected B121 passed
22 tests and has mathematical digest

```text
e8aeef5d025a9ab98b964f8e47fcfd0c0ea4a6e47e42b86de7e6de1805797a70.
```

Corrected B144 passed five tests and has mathematical digest

```text
51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8.
```

The exact symbolic rows and signed component-interval digests did not change.
Only magnitude intervals and payloads that contain them changed. The corrected
B144 endpoint remains growth rather than cancellation:

```text
|y0_k0(T4)|
 in [1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014059,
     1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014081],

|y1_k0(T4)|
 in [2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762353,
     2765.11606896399867277583541058771012013329497357344883441151269025598053490682595327762465],

|(y0+y1)_k0(T4)|
 in [2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148710,
     2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148994].
```

B145 then rebuilt both signed target paths independently. For each sign it
derives the 658 intermediate modes, 14,074 source ancestors, 96,419 source
rows, 143,885 free-response rows, 30,923 outer-source rows, and 37,000 exact
second-feedback rows. The computation owns 4,277,984 nonzero ordered inner
interactions and 1,221,949 nonzero ordered outer interactions. All 1,316
intermediate work ledgers are retained. Normalized negative ledgers are
byte-identical to positive ledgers, exact Fourier fields are Hermitian and
transverse, signed component and magnitude overlap are mandatory, and each
sign receives a separate 150-digit direct-kernel check.

The corrected endpoints are

```text
|y2_k0(T4)|
 in [1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827349424,
     1146625.10663240605217883835924974081553084507263206575112314805666238703634600899827382084],

|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
```

Finite substitution, without a Neumann convergence hypothesis, gives

```text
h2=w-y0-y1-y2=L^3w+(I+L+L^2)N(w).
```

Conditional B106 entry would require the aggregate omitted response to cancel
more than `1145512.189710405243950686846825286317...` at `k0`. No bound for
either term on the right is proved, so this is not a contradiction or an
endpoint classification.

The immutable B145 suite passed 7 tests in 381.42 seconds with 1,618,136 KiB
maximum resident set size and zero swap. The corrected adjacent chain passed
120 tests in 236.46 seconds. Repository-wide Ruff lint and strict mypy passed;
the owned five-file format gate passed, while a pre-existing 40-file
repository-wide format baseline remains outside the packet. Independent
hostile review returned GO for the finite theorem and NO-GO for any
full-response, trajectory, continuation, global-regularity, or Clay promotion.
Both deterministic scanners parsed all 197 Python files without error and
retained the existing 415 general and 159 Pydantic review sites.

Stable B145 hashes are

```text
b1afbc073e8fe18189598fc83cd158ad089dde7d6a594852a6dcfea49b70b3ff  proof
ac0724c0bbda35170960d5b86e6b9e37cceaa69f46e5c6ca554151cdf4c6bcf2  review
ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3  implementation
2cbb84b9df47a28384ea460ee64bd91075988b56ce2f34722e23af9ea13707f5  test
53b38890ae24f75998a8a52077bb320c6e0b35b50387aabff68ee59f9ff39087  Python findings
f56386a84afbb6fd810eabfb3633593992c786ced3bdafb6787b3cd603f69ad3  Python design
00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1  mathematical payload
```

The replay protocol source-locks the pinned project manifest and fails closed,
but it is not hermetic because the workspace `uv.lock` is pre-existing and
untracked and the audited CPython build is documented rather than
source-locked. B145 is a finite-prefix theorem for one datum. The next task is
to prove a finite allowance for every term in
`L^3w+(I+L+L^2)N(w)` or seal the first inequality that cannot fit the displayed
million-scale cancellation obligation.

## 2026-08-30 — B146 complete linear finiteness and projected energy portal

B146 began by asking whether every omitted linear chain after B145 was at
least finite. Exact replay of the 630 B96 rate groups gave a center Wiener cap
below `10156910`. The factor-two half-kernel normalization yields

```text
qbar^2=11347910282291/118750<9776^2.
```

The strict power comparison starts at `n=1`; the `n=0` terms are equal. Two
independent direct bounds on the complete 246,460-row B116 defect gave strict
integer ceilings `5578565277` and `4813321773`, with the positive-kernel bound
sharper. Consequently

```text
||sum_(n>=3)L^n y0||
 <2(4813321773)exp(9776^2).
```

This proves operator-norm convergence and finiteness but is far too large to
classify the B145 cancellation.

The breakthrough within B146 came from discarding the separate-term
majorants. The exact center has no row at either sign of
`k0=(-338,1690,0)`, hence `w_k0=u_k0`. For
`r=|u_k0|`, `E=sum|u_k|^2`, and `lambda=2970344`, mean zero deletes the
`p=0,k0` convolution indices from both Cauchy sequences:

```text
|Q(u,u)_k0|<=sqrt(lambda)(E-r^2).
```

The unit spectral gap and Hermitian target pair also give

```text
exp(2T)E(T)+4(lambda-1)integral exp(2t)r(t)^2dt<=S.
```

Backward logistic comparison from `r(T)=R` produces the exact positive
history series

```text
sum_(n>=1) R^(2n+1)/[(2n+1)K_+S^n],
K_+=4308671489/2500000>sqrt(lambda).
```

Truncating after twenty terms and checking exact monotonicity and sign proves

```text
|u_k0(T4)|<76692557/125=613540.456.
```

Coefficientwise weak Duhamel and two finite substitutions identify the actual
B145 omitted response for every Leray--Hopf solution. Combining the dynamic
cap with the sealed prefix gives

```text
531973.863710405243...<|h2_k0(T4)|<1759054.775710405243....
```

The exact prefix has `p_y=p_x/5`, and the actual coefficient is transverse.
The minimal strict `10^-9`-grid component cap is

```text
|u_k0,x(T4)|<150406478727049/250000000.
```

Therefore

```text
Im h2_x(T4)>519767.385291931040...,
Im h2_y(T4)>103953.477058386208....
```

This is an unconditional large signed aggregate response at one coefficient
for every real mean-zero Leray--Hopf solution with the frozen datum. It is not
a separate linear or nonlinear allowance and does not prove B106.

Review materially changed the certificate. The first ramp-window check used
the dynamic cap to justify the comparison that proved that same cap; the final
check uses the earlier static Hermitian cap and a stronger lower bracket for
`S`. The first builder copied B145 endpoint constants; the final public
boundary consumes a complete B145 certificate and performs strict JSON
round-trip revalidation before deriving its magnitude and component interval.
A strict Python-dict round trip was rejected because Pydantic correctly
serializes exact `Fraction` fields as JSON strings. The launch now directly
checks mean zero, Hermitian symmetry, and absence of both target signs.

The last review found that the proof's word-two obstruction was source-locked
but not executable. The permanent ledger now reconstructs target Gamma
coordinate `(14,34)`, both ordered pairs

```text
((-129,73),(143,-39)),
((143,-39),(-129,73)),
```

their unique unordered normalization, physical witness

```text
(6591,2197,0)+(-6929,-507,0)=k0,
```

and canonical digest
`c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51`.

The final mathematical digest is

```text
31a928d3d6efb0b06c40fa5feffd98d513833f90012336261e753dc0d6372476.
```

The focused immutable replay passed 11 tests in 436.43 seconds. Timed wall was
7:20.89 and peak RSS was 1,894,132 KiB. The 28-file source-lock test passed in
0.33 seconds. Repository Ruff and strict mypy passed on 199 Python files. Both
scanners retained the 415/159 repository baselines with zero owned findings.
An optional complete repository test run reached 45% without failure but was
stopped after a later historical test remained silent well beyond the packet
runtimes; this is not counted as a full-suite pass.

B146 proves neither B106 entry nor a strong/mild trajectory, uniqueness, B95
entry, continuation, global regularity, arbitrary-data regularity, or a Clay
solution.

## 2026-08-30 — B147 scalar energy-adjoint route obstructed

The B146 endpoint coefficient disc is support-optimal. Its exact support value
for the adverse `x` phase is only about `7.302e-10` below the stored rational
grid cap. The B146 coefficient constraint and transversality therefore cannot
supply a meaningful stronger sign.

B147 changes from a primal endpoint enclosure to a time-resolved convex dual.
Let `Psi` be the Hermitian Riesz covector for `-Im u_k0,x`, evolve it backward
by the heat adjoint, and add a nonnegative scalar multiple of the energy. The
weak coefficient equation and Leray inequality reduce the problem to an exact
Rayleigh envelope for

```text
q<Psi,Q(v,v)>-2 beta <v,Lambda v>.
```

Any outward envelope beta proves

```text
-Im u_k0,x(T4)<=beta(T4)||U0||_2^2.
```

The restricted region `0<|p|^2<=4` contains 32 modes with shell counts
`6,12,8,6`. The first shell already stops the declared route. For

```text
p=(0,0,1),
r=k0-p=(-338,1690,-1),
a=(-338,1690,0),
b=(1690,338,0),
```

direct B144 bilinear replay gives terminal pairing `5019881360=1690 lambda`.
The physical Hermitian quartet has `E=4 lambda` and
`D=2 lambda(lambda+2)`, hence

```text
Lambda_*(q,beta)>=(845/2)q-(lambda+2)beta.
```

A separate field at `+/-(0,0,1)` gives `Lambda_*>=-2 beta`. Splitting the
reverse-time interval at `delta=1/[2(lambda+2)]`, using
`1-exp(-1/2)>1/3` and `exp(-x)>1-x`, proves

```text
beta(T4)>77660404629864384627
         /3275903770113872717000000,
beta(T4)S>17872450.66338059...>601625.914908196.
```

Independent review caught an important factor boundary: an independent
complex pair is an outward relaxation for the upper envelope, but cannot
serve as a lower witness. The final theorem uses the genuine four-mode
Hermitian field and reconstructs its doubled energy and enstrophy.

The result rejects every nonnegative scalar multiplier satisfying the
universal full-state Rayleigh comparison with this fixed backward-heat target
covector, including the admissible case `beta(0)>0`. It does not reject
time-dependent multimode covectors, matrix- or mode-weighted energies, extra
moments, or reachability-informed envelopes. It proves no
signed improvement, B106 entry, strong/mild trajectory, uniqueness, B95
entry, continuation, global regularity, arbitrary-data regularity, or Clay
solution.

The final predecessor-backed mathematical and mutation gate passed five tests
in 437.96 seconds, and the separately frozen 17-file source-lock gate passed
in 0.36 seconds. Repository Ruff, owned formatting, strict mypy on 201 Python
files, both deterministic scanners, and diff checks passed. The final digest
is

```text
6126b1d59f7466f4d5a48896820d8d0cf4476ca04093547e5505fc9d3a03d894.
```

## 2026-08-30 — B148 degree-three interaction-graph route opened

B148 first adds the finite quadratic normal form for the B147 pair
`{e,k0-e}`. Its coefficient

```text
g(s)=[exp(-lambda s)-exp(-(lambda+2)s)]/2
```

cancels the target quadratic monomial exactly. The nonlinear derivative
creates `g DB2[Q]`. An exact physical field on `e` and `k0-2e`, at amplitude
251, forces the scalar-energy comparison cost above
`841120699.0879885...`. Thus the quadratic storage plus scalar energy is
analytically obstructed.

The first proposed cubic repair used the exact coefficient

```text
h(s)=[2exp(-lambda s)-3exp(-(lambda+2)s)
      +exp(-(lambda+6)s)]/24.
```

This does cancel the selected `(e,e,k0-2e)` monomial. Independent review found
that it does not close the full cubic residue. `DB2[Q]` contains two infinite
lattice-split families with heat rates

```text
|m|^2+|e-m|^2+|k0-e|^2,
|e|^2+|m|^2+|k0-e-m|^2.
```

The leading unknown is therefore an infinite cubic tail, not a quartic
remainder. The corrected next packet uses a finite Hermitian/permutation-
closed cubic set with one heat coefficient per monomial and must evaluate the
complete surviving quadratic, cubic, and quartic residual. No B148 executable
result, signed improvement, trajectory theorem, or regularity claim exists.

## 2026-08-30 — B151 actual-history residual reduction and invariant-lattice obstruction

B150 had summed the complete bidirectional `+/-e` ladder but left the
state-only defect `D_xV[F_e]+D_cV[R]`. B151 first changes the dual object. If
`U_x` is the contractive chain propagator driven by the actual low-coordinate
history and `psi(t)=U_x(T4,t)^*(-1690 i e_0)`, the exact B56 launch has

```text
x(0)=-1/8788,
c(0)=0.
```

Coefficientwise transposition therefore gives

```text
-Im u_k0,x(T4)=integral [psi(t),R(t)]_R dt.
```

This is a strict structural improvement: `F_e` is owned by the actual
propagator rather than bounded separately. It does not yet provide a residual
estimate.

Hostile review rejected the first passage, which cited only `l2` contraction
while leaving `R in L1_t l2_d` false. The repair expands the adjoint shifts by
Dyson paths and proves

```text
sum_d(1+|d|)|psi_d|
<=1690 e^(-lambda s)e^(2I)(1+2I),
2I<132551601/156250<849.
```

B150's coefficientwise residual bound then gives absolute time integrability
of the dual pairing and owns the finite-cylinder boundary limit. The large
exponential is a legality bound, not a quantitative residual estimate.

The first exact adverse witness found during B151 was a horizontal quartet.
Its algebra was correct, but independent review noticed one mode lay outside
the frozen datum's invariant Gamma lattice. The final witness closes that
scope hole:

```text
p=2e,
q=k0-2e,
u_p=a,
u_q=b,
```

with Hermitian conjugates. Its complete sixteen-pair convolution has exactly
four nonzero outputs:

```text
Q_k0=Q_(k0-4e)=-i lambda b
```

and their conjugate negatives. All modes are in Gamma. The B150 coordinates
are `x=0`, `c_2=1`, and all other positive-fiber coordinates zero;
`F_e=0`, `R_0=R_4=-i lambda`.

Every positive-degree `D_cV` term retains a zero low-coordinate factor. At
`x=0`, only degree-one `D_xV` terms could survive, but they see
`c_+/-1=0`; `c_2` first appears quadratically. The complete defect is exactly

```text
5019881360 exp(-lambda s)
```

at degree zero, without a truncation limit.

The physical ledger is

```text
E=11881376,
D=17645934482176,
defect/E=845/2,
2D/E=lambda+8=2970352.
```

Splitting reverse time at `delta=1/5940704`, using the rational heat lower
`371295/742588`, `1-exp(-1/2)>1/3`, and a defect-free `+/-e` retention state,
forces

```text
beta(T4)||U0||_2^2
>22870618479394026003348666903
 /1279657664767004600000
=17872450.663246896... .
```

The exact gap over B146 is positive and the cost ratio is greater than 29.7.
Thus the B150 Fock storage plus nonnegative scalar total energy cannot close a
universal comparison, even inside Gamma.

The witness is not proved reachable from the frozen launch. The remaining
route is a reachable support theorem for the actual-history residual dual.
Its nondissipative integral threshold is

```text
150406478727049/188476237182250000000.
```

B151 proves no endpoint entry, trajectory regularity, continuation,
arbitrary-data result, singularity, or Clay solution. Three independent exact
audits returned narrow mathematical GO. The frozen digest is

```text
ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4.
```

The final immutable predecessor replay passed all eight tests in 437.50
seconds. Its source-lock tuple contains 45 unique paths; the isolated lock
gate passed in 0.35 seconds. Repository Ruff lint, B151-owned formatting, and
strict mypy across 209 Python files passed. The deterministic scanners parsed
all 209 files without error, retained the historical 415 general and 159
Pydantic review sites, and found zero B151-owned findings. The repository-wide
format check still reports the pre-existing 40-file formatting baseline; no
unrelated file was reformatted.

## 2026-08-30 -- B152 exact reachable Fock-jet boundary

B151 reduced the target endpoint to the actual-history residual pairing but
left reachability open. B152 reconstructs the launch geometry before attempting
an interval enclosure.

The depth-five target core has 66 modes: all 44 launch modes plus 22 Hermitian
rows `+/-r_d`, `|d|<=5`. Exact replay gives 330 internal ordered interactions.
The complete material fields have support counts and digests

```text
J1   658   4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a
J2  7478   98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788
J3 58142   a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb
```

At `r2=k0-2e`,

```text
J2_r2=A2*(1,-5,-4394),
c2(0)=c2'(0)=c2''(0)=0,
c2'''(0)=i*A3.
```

The displayed direction is transverse and exactly `b`-orthogonal. Direct
complete convolution and an independent reconstruction from the chain ODE
agree through order two:

```text
R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3),
C1>0, C2<0, B2>0.
```

The complete quadratic imaginary coefficient gives favorable degree-zero dual
sign, but there is no interval remainder.

The unique nonvertical launch pair summing to `k0` is

```text
(6591,2197,0)+(-6929,-507,0)=k0.
```

Adding `-2e`, the two surviving shear-first trees sum exactly to the displayed
`J2_r2` row. With `H=48268090`, `L=2970348`, and `delta=93565836`, the complete
selected degree-three row is

```text
A2 exp(-L*t)
   [1-exp(-delta*t)*(1+delta*t)]/delta^2
   *(1,-5,-4394).
```

Its polarization remains `b`-orthogonal for every time. Its complete ordered
interaction with the degree-one `2e` row is positive imaginary for all `t>0`,
so that selected degree-four dual contribution is favorable. The complete
degree-four homogeneous sum and complete residual remain unsigned.

The 66-mode projected numerical scout cleared the nominal action gate by more
than three orders of magnitude, but its signed integral was cancellation- and
resolution-limited. It is recorded only as numerical evidence.

Hostile review reproduced every exact jet, both residual paths, the ancestry,
both trees, and the all-time selected sign. It rejected an initially promoted
degree-six scratch result because no executable ledger owned it. Removing that
claim narrowed the proven boundary; fresh review returned GO.

The definitive predecessor-backed replay passed six tests in 485.32 seconds,
wall time 8:09.76, with 1,898,960 KiB peak RSS. Populated source locks, Ruff,
strict mypy, and owned scanner checks passed. The frozen digest is

```text
18257b3fb7a9415ebb0819536a12581b38783125a36d5f398fcda9b22db5a6fc.
```

B152 proves no reachable tube, tail envelope, complete interval sign, target
endpoint, B106/B95 entry, continuation, global or arbitrary-data regularity,
singularity, or Clay solution.

## 2026-08-30 -- B153 jet-closed heat-corrector pivot and scope correction

The first post-B152 scale test challenged the proposed bare 66-mode scalar
tail before building a costly interval tube. Exact launch convolution gives 622 nonlinear
rows, only 8 of which lie in the 66-mode center. The remaining 614 rows have

```text
6.679367744153563e21
<sum |Q_k(U0,U0)|^2/|k|^2
<6.679367744153565e21.
```

Freezing that launch value over `T4` gives more than 3500 times `868277^2`.
Hostile review caught that this is not the integral of a time-resolved forcing
envelope: a point value has measure zero and supplies no persistence lower
bound. The valid conclusion is structural—the direct Young comparison changes
the actual `O(t^2)` tail-energy onset into an `O(t)` allowance. Whether a
directed time-resolved `F66` envelope passes remains open.

For a projector containing launch jets through order `m`, the exact identities

```text
(I-P)Q(u(t),u(t))
=t^m/m! (I-P)J_(m+1)+O(t^(m+1)),

(I-P)u(t)
=t^(m+1)/(m+1)! (I-P)J_(m+1)+O(t^(m+2))
```

show that tail amplitude begins at order `m+1`. The rigorous weak-solution
argument uses the strong-energy representative, the BV tail energy, its
nonpositive singular derivative, and the BV chain rule for an
epsilon-regularized amplitude. This preserves the order for Leray--Hopf
solutions.

The smallest B151-compatible candidate found here uses the 680-mode support
`F1+` and the complete 6810-row omitted second jet `S1`. Its exact heat
corrector is

```text
Y1_k(t)=S1_k[|k|^2 t-1+exp(-|k|^2 t)]/|k|^4.
```

The B153 executable now freezes these supports, derives the equation for
`rho=(I-P)u-Y1`, and owns every finite/corrector/remainder interaction
algebraically. It also records the BV amplitude theorem in its measure-valid
form. Hostile review found that the first validators did not recompute stored
rational digests and digit counts; coordinated standalone-ledger mutations
could pass even though the top certificate digest remained protective. The
repair recomputes every owned rational digest and size and adds direct
mutation tests.

The corrected focused replay passed five tests in 541.23 seconds, wall time
9:07.11, with 1,906,252 KB peak RSS. Ruff, formatting, strict mypy, and source
locks passed. The frozen mathematical digest is

```text
134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e.
```

No time-resolved forcing tube, corrector feasibility, remainder tube,
actual-history residual budget, endpoint, lifespan, continuation,
arbitrary-data/global regularity, singularity, or Clay result is claimed.

## 2026-08-30 -- B154 exact stop for the frozen Taylor heat corrector

The B153 heat corrector matches the first omitted tail jet exactly, but its
full-horizon viability fails in one mode. At

```text
k*=(-13182,0,0),  a=173765124,  a*T4=43441281/625000>1,
```

the exact coefficient of `S1=P_(F1+ perp)J2` and positivity of the heat
exponential give

```text
K_a(T4)>(a*T4-1)/a^2,
||Y1(T4)||_2>1800000000.
```

The Leray energy cap then forces

```text
||rho(T4)||_2
>=||Y1(T4)||_2-||h(T4)||_2
>1799131723.
```

This is now an executable exact representation stop attached to the sealed
B153 source and the complete B56 launch. It does not show that the actual tail
is large. It shows that extending the launch derivative `t*S1` across the
whole interval asks the remainder to restore cancellations that the center
removed.

The first implementation still stored `||u(T4)||_2<868277` as an assumption.
Hostile review rejected that gap. The repaired certificate reconstructs

```text
||U0||_2^2
=967008584927576231996621488774239040472640130
 /1282667061888222790430743663641849
```

and proves its strict bracket between `868276^2` and `868277^2` before applying
the Leray--Hopf energy inequality. It also directly locks the B56 proof/test
and B96 launch constructor. Coordinated changes to the square, digests,
brackets, or endpoint cap fail validation.

The corrected predecessor-backed replay passed six tests in 598.49 seconds,
wall time 10:03.08, with 1,904,904 KB peak RSS. Ruff, formatting, strict mypy,
scanners, source locks, and independent mutation replay passed. The frozen
mathematical digest is

```text
8c1e882449b3f09dea50680874ac4b9f666fd072cddbb521909d626e17b1eb83.
```

The replacement is a nonautonomous affine response driven by an evolved
center. The first candidate is the 680-mode projected system. The second is
the sealed B122 triangular center `p+b`; its global 2D3C base absorbs the
dominant grade-zero pair and its linearized shear owns every planar/shear
interaction. Both candidates must use the same terminal covector, propagate a
finite/infinite adjoint with directed tails, and allocate the nonlinear
actual-history remainder before comparison with the B151 budget.

No center enclosure, affine or adjoint response, nonlinear remainder budget,
endpoint, lifespan, continuation, arbitrary-data/global regularity,
singularity, or Clay result is claimed.

## 2026-08-30 -- B155 hostile-audited two-center adjoint contract

The next experiment now compares two evolved coordinates rather than extending
a launch Taylor coefficient. Both use the exact Hermitian terminal covector

```text
g_k0=(-25i/52,-5i/52,0),
[g,u(T4)]_R=-Im u_(k0,x)(T4).
```

For the 680-mode projected center, exact structural replay gives 35,682
internal ordered incidences, 79,253 nonlinear support rows, and 78,573
off-center rows. The target-adjoint ancestry has 1,285 modes at depth one,
136,181 at depth two, and 24,750,210 depth-two edges. This makes the center
cheap but its dual propagation expensive.

For B122, the horizontal transformed coordinates send `k0` to `(14,34)` and
the B154 dominant mode to `(276,-54)`. The maximum launch coordinate is 754,
so strict componentwise one-third dealiasing requires `N>2262`. Exact
decomposition confirms that the dominant B154 second-jet row is purely planar:
its `b''` and defect-derivative parts vanish. This validates B122 as the
structurally preferred center without claiming it passes the endpoint budget.

The first contract failed hostile review on executable details. Pruning lacked
a reference scale and Hermitian timing; `Phi2` allowed cancellation; the
retired FFT map did not define wrap indices or signs; `W` had incompatible
meanings; the zero adjoint mode was not a `+/-k` pair; time refinement mixed
discretizations; and the floating uncertainty double-counted itself while
omitting pruning sensitivity. Each seam is now frozen explicitly.

The audit also stopped the optional dense shear-amplitude series before
allocation. Through degree 20 it needs at least 1,317 complex component planes:
104.18 GiB at `N=2304` and 185.20 GiB at `N=3072`, before ETD stages,
workspaces, or checkpoints. This exceeds the declared 80 GiB process cap. A
compressed-history representation would require a new contract.

Final hostile rereview returned GO for contract SHA

```text
af2ff15006508ab68c5243ba0227f752353b63f44ec4dd713c32aaadf493c34e.
```

No heavy scout was run. GO means only that the 16-step resource pilot is now
implementable. No continuum center trajectory, affine response, adjoint tail,
nonlinear actual-history remainder, signed endpoint, lifespan, uniqueness,
continuation, arbitrary-data/global regularity, singularity, or Clay result is
claimed.

## 2026-08-30 -- B156 spacetime Newton--Kantorovich pivot

B154 showed that a locally exact Taylor corrector can become enormous because
the true solution cancels it over time. B156 changes the object being proved:
construct the entire spacetime triple `(p,b,v)` as a zero of one mild operator
around the exact B122 triangular center.

The rows are

```text
F_p=p-H P0-K Q(p,p),
F_b=b-H S0-K[Q(p,b)+Q(b,p)],
F_v=v-K[Q(b,b)+Q(p+b,v)+Q(v,p+b)+Q(v,v)].
```

Their sum is exactly `u-HU0-KQ(u,u)` for `u=p+b+v`. Thus a validated zero
constructs the physical mild solution and does not depend on an assumed
three-dimensional history.

The proposed space uses exact B122 lattice coordinates, coefficientwise-time-
sup analytic Wiener tails, a signed finite-block metric, and rational
Fourier--Chebyshev time slabs. For a bounded injective approximate inverse `A`,
the theorem data are

```text
Y>=||A F(Xbar)||,
Z_lin>=||I-A DF(Xbar)||,
Z_2>=||A D^2F||,
P(r)=Y+(Z_lin-1)r+Z_2 r^2.
```

The first stop gate is `Z_lin<1`. The preflight forbids any `Y/Z/r` builder
until the finite metric, positive rational tail scale, component scales, and
product norm are immutable. Injectivity of `A` is separate evidence; otherwise
a fixed point proves only `AF=0`.

The later terminal dual has an exact residual identity that preserves signed
correction and owns the quadratic factor `1/2`. If the primal radius passed,
the Wiener solution would lie in a finite-time Serrin class, allowing
weak--strong identification with every Leray--Hopf solution from the same B56
datum. That still gives only local continuation beyond `T4` unless a global
small-data entry is also certified.

Hostile review returned GO for preflight SHA

```text
a78f621079993d6e75aaa845ca93f4e25f25e73e4402c3fe4be76636c0d9286b.
```

It reproduced all operator signs, lattice and grade identities,
Wiener--Duhamel factors, radii and terminal-dual algebra, source hashes, and
resource counts. At `N=2304`, one full active-slab block is 26.103515625 GiB;
two total blocks are 52.20703125 GiB; a third reaches 78.310546875 GiB before
workspaces and is rejected.

B156 currently owns no candidate trajectory, inverse, directed `Z_lin`, radii
constants, solution, endpoint, basin entry, or continuation. Even a pass would
prove a finite-time result for one explicit datum, not arbitrary-data or global
regularity and not the Clay problem.

## 2026-08-30 -- B157 bounded B122 resource and dataflow certificate

B157 implements the preallocation gate demanded by B155 and B156 without
allocating either physical grid. It replays the exact B122 lattice, launch,
heat rates, support identities, and terminal covector, then exercises the
rotational kernel, ETDRK2 center/tangent path, dense transpose traversal, and
Linux process-tree gates on the only accepted diagnostic configuration
`(grid_size,step_count)=(6,16)`.

The stable mathematical digest is

```text
41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9.
```

The direct-convolution and pseudospectral kernel paths agree to maximum
absolute error `7.940933880509066e-23` and relative `L^2` error
`1.1271531020704296e-22`. The packed 162-dimensional tangent replay gives
terminal and initial pairings `-9.49665849310885e-06` and
`-9.496658493108838e-06`, an absolute defect of
`1.1858461261560205e-20`. This duality result is tautological at the
mathematical level because the reverse map is the literal transpose of the
dense Jacobian; its value is detecting packing, stage-order, serialization,
and reverse-traversal defects before a physical matrix-free adjoint exists.

Raw center-plus-adjoint array counts are exactly 3,057,647,616 bytes for
`(N,M)=(2304,4)` and 7,247,757,312 bytes for `(3072,6)`. They are not complete
workspace estimates. Resource samples cover only the before/after endpoints,
and the physical B155 runtime and memory ranges remain unbenchmarked contract
inputs.

Hostile review required two repair rounds. The first exposed vacuous
`Fraction` mutation tests, mutable scalar evidence, incomplete source locks,
weak `Phi` and range validation, host-dependent tests, and a false peak label.
The second exposed a forged `model_copy(grid_size=64)` allocation path,
fourteen missing transitive local imports, and an accidental live `/proc`
mutation test. The final builder strictly revalidates the configuration before
source, process, or allocation work; a fresh interpreter finds exactly 25
loaded repository modules; 24 are module-locked and the B157 module is
test-locked; and exactly one explicit integration test reads live `/proc`.

The final focused replay passes 12 tests under one-thread numerical backend
limits. No physical grid was allocated. B157 owns no physical backend or
matrix-free-adjoint validation, trajectory, inverse, enclosure, endpoint,
lifespan, uniqueness, continuation, arbitrary-data/global regularity,
singularity, or Clay conclusion.

## 2026-08-30 -- B158 bubble-tree atlas boundary

B158 asks whether the necessary high-frequency concentration at a
hypothetical singular time can be covered by finitely many B156-style local
certificates. The first exact obstruction is already in the critical
normalization. With `c=sqrt(2E)`, `v=u/c`, `d=D(v)`, and `q=sqrt(d)`, the field

```text
V(y,tau)=q^(-1/2)c^(-1)u(x_*+y/q,t_*+tau/q^2)
```

satisfies

```text
E(V)=1/2,
D(V)=1,
V_tau=-nu Lambda V+alpha Q(V,V),
alpha=c/sqrt(q),
alpha^4=8E^3/D(u).
```

The normalization controls neither `alpha` nor its endpoint. Along
`alpha->infinity`, nonlinear time gives

```text
V_sigma=Q(V,V)-(nu/alpha)Lambda V,
```

so the missing boundary is Euler-like rather than uniformly heat dominated.
The physical rescaling preserves both `A` and
`mathfrak Q/(E')^2`, confirming that this is not a removable coordinate
artifact.

Two exact bubble families then rule out a compact quotient by one translation
and one scale. Equal separated translates each retain fixed enstrophy and
dissipation. For disjoint profiles at relative scale `lambda`,

```text
v_lambda=sqrt(vartheta)W_0
  +sqrt(1-vartheta)lambda^(1/2)W_1(lambda(x-x_1)),

S(v_lambda)^4/D(v_lambda)^3
  ->(1-vartheta)^3S_1^4/D_1^3>0.
```

One bubble remains at the normalized scale while the other escapes with fixed
enstrophy. The strongest unconditional compactness retained on expanding tori
is local weak `H^1` and strong `L^p` for `2<=p<6`; this is not compactness in
the B156 Wiener/hybrid certificate topology.

The useful positive result is an exact conditional theorem. Define

```text
C_0=gamma L E_0/nu^2,
mathcal D=A-C_0[1+log(E/E_0)],
Psi=A mathfrak Q/(E')^2.
```

At positive-production states,

```text
mathcal D'=(E'/E)(Psi-C_0).
```

If all possible first contacts had a compact complete profile-tree space and
each point owned an open certificate with a directed margin `Psi<C_0`, a
finite subcover would exclude crossing and the existing Osgood theorem would
continue that one solution globally. Every premise doing actual PDE work is
still open: complete profile trees, remainder and interaction control,
periodic-to-Euclidean operator convergence, the material `E''` functional,
the threshold rate, and the Euler boundary.

The first falsifiable object is the two-profile contact defect

```text
G=C_0(E')^2-A mathfrak Q.
```

An admissible exact contact with `G<=0` disproves only the stronger all-state
inequality unless reachability is also proved. The proof and independent
review SHAs are

```text
2f9071e12263787e4a39104666eb91a0ab928a29367432b71f336ecec20fa9d5,
9e59555dc7cef9d929af4a3205602dcad7ce99bdba77f12b40ae556eb51ccc62.
```

B158 therefore seals a route boundary and a precise next experiment. It does
not prove the missing compactification, favorable defect, regularity, blowup,
arbitrary-data result, novelty, or Clay conclusion.

## 2026-08-30 -- B159 exact all-state contact-defect obstruction

B159 executes the first falsification gate isolated by B158. For a smooth
instantaneous state with positive enstrophy production, write

```text
K=gamma E^3/E',  Q=E E''-2(E')^2,  gamma=27/(8 pi^4).
```

When `K>1`, strict monotonicity of `r/(1+log r)` on `r>1` gives a unique
root and the algebraic contact choice `E0=E/r`. At contact,

```text
G=C0[(E')^2-(1+log r)Q].
```

Therefore the root-independent inequality `Q>(E')^2` is sufficient for
`G<0`.

The primary exact profile is

```text
v=(3/5)W+(4/5)tau_(1,2,3) U_2 W.
```

Complete Gaussian-rational convolution gives 16 Hermitian modes, 84 nonzero
projected nonlinear modes, and

```text
(e,s,d;q4,q3,q2)
=(72,728/125,11096/25;5349056/3125,-4528/25,17808/5).
```

At amplitude `c=1600`, with `rho=(2 pi)^(-3/2)`, elementary rational
bounds prove

```text
Q-(E')^2
=1600^4 F(rho)
>1600^4 F(1/16)
=1600^4(769573298112/625)>0.
```

The packet independently reconstructs `E''` from the complete material field
and its linearization. Directed Machin-series, square-root, logarithm, and
root enclosures prove positive production, `K>1`, a unique `r>1`, and a
strictly negative defect. The diagnostic values are

```text
K       =5.7335177469884899e14...,
r       =2.2152434147323912e16...,
log(r)  =37.636723779148325...,
E0      =8.32053032069464e-9...,
defect  =-3.2178080424278443e23... .
```

The unmixed base profile at `c=400` also satisfies the exact adverse-contact
gate. Mixing is therefore unnecessary to refute the all-state assertion; the
finite `n=2` mixture is not a B158 scale-separation limit.

The first hostile review found that
`reachable_from_prescribed_datum=false` could be misread as a proof of
nonreachability. That claim was not justified. The repaired schema records
`reachability_proved=false`, and both research notes say that reachability is
unknown. A stale-hash failure after this semantic repair was also corrected
before promotion. Two independent final-byte audits returned GO. The focused
replay passes ten tests; Ruff, formatting, strict mypy, import closure, source
locks, and coordinated mutation attacks pass. The frozen mathematical digest
and review SHA are

```text
f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6,
0fdc91a60f3b3990c464ed3e361faae5cd1c4752d6c156486c71a9572be7ec7e.
```

This is a genuine negative theorem about a proposed proof route: the favorable
logarithmic-contact defect is not an inequality on all admissible smooth
states. It is not a reachable-contact counterexample. The choice `E0=E/r`
does not construct a Navier--Stokes history with that initial enstrophy, show
arrival at the state, or exclude earlier crossings. No trajectory tube,
endpoint, lifespan, continuation, blowup, global or arbitrary-data regularity,
novelty, or Clay result is claimed.

The next attempt, B160, moves from instantaneous contact algebra to the exact
trajectory action. With `sigma=log(E/E0)` and

```text
zeta=log[(exp(sigma)/(1+sigma))/K],
q=Q/(E')^2,
```

one has along positive-production arcs

```text
d zeta/d sigma=q-1/(1+sigma).
```

A first contact is `zeta=0`, so the new search target is the accumulated
signed action, not a large instantaneous value of `q`. This identity will be
the exact boundary for a trajectory scout and any later rigorous tube.

## 2026-08-30 -- B160 exact reachable-contact action boundary

B160 makes the B159 reachability distinction executable. On a smooth interval
where `R=E'>0`, the log-enstrophy clock gives

```text
d log R/d sigma=q+2,
d log K/d sigma=1-q,
d zeta/d sigma=q-1/(1+sigma),
```

with

```text
sigma=log(E/E0),
q=(E E''-2R^2)/R^2,
K=gamma E^3/(nu^3R),
zeta=sigma-log(1+sigma)-log K.
```

Consequently, a first upward contact on that same positive-production arc is
exactly

```text
integral_0^sigma*[q(s)-1/(1+s)]ds=log K0
```

with strict inequality beforehand and nonnegative crossing slope. The identity
was already implicit in the earlier log-enstrophy history calculus; the new
advance is its exact attachment to a reconstructed material jet and a bounded,
event-oriented executable.

For the canonical cubic fixed-ray launch, complete formal Fourier convolution
gives support census

```text
N/F/G/H=54/54/198/492
```

and exact scalars

```text
Ebar      =(59+7sqrt(73))/2,
Rbar      =(226+26sqrt(73))/9,
Ebar''    =(40720+4784sqrt(73))/81,
Ebar'''   =-(28173736+3299336sqrt(73))/1215,
q0        =(73+7sqrt(73))/6,
q_sigma0  =-(444751+51883sqrt(73))/360.
```

The exact two-jet has initial slope about `21.13467`, curvature about
`-2465.77652`, and maximum quadratic gain about `0.09057` against an initial
deficit about `16.00993`. This is a diagnostic because no third-order remainder
bound is attached. The executable independently derives

```text
K0/pi^2=216 Ebar^3/Rbar=454653+53217sqrt(73)>1.
```

The bounded strict-dealiased ETDRK2 rows use `N=14,26`, `dt=2e-4`, and 200
steps. Both sampled action turns near `t=0.0203` and report

```text
N=14: max zeta=-15.8565686054, max I=0.1533696177,
N=26: max zeta=-15.8565685998, max I=0.1533696233.
```

All 201 stored states in each row have `R>0`; no sign between accepted samples
is inferred. The rows are observational and do not enclose the full PDE.

Promotion required four repair rounds. Root replay first exposed a fresh-
process `N=26` digest failure. The digest had raw event endpoints and excessive
floating precision, while the top certificate still hashed uncanonicalized
floats. Independent exact review then found that `K0` was injected instead of
derived. A separate event audit found that the first nonpositive production
sample was discarded before bracketing. Finally, prose overstated sampled
positivity as continuous positivity. The final packet canonicalizes every run
value at a declared observational precision, separates exact and observational
digests, reconstructs `K0`, retains a nonpositive event endpoint before
stopping, and states only sampled conclusions. Default-backend and one-thread
fresh processes now reproduce the same run and top digests.

The final focused replay passes 12 tests; Ruff, formatting, strict mypy, source
locks, fresh-import closure, and coordinated mutations pass. Two independent
final-byte reviews returned GO. The mathematical and review digests are

```text
3bf17e8a8013fed749712fd99c035c16c516e4f843d25b5ef3b12959462fdd23,
6965f5f9b6207e4caf7260a92e112706342b98e4608bf687a526a0eef1956de0.
```

An independent broader scout, not promoted to theorem evidence, scanned the
canonical amplitude and the B159 base and mixture rays. The strongest sampled
margin was the canonical field near `c=110.5`, with
`max zeta approximately -15.85288`. The B159 base and mixture best sampled
margins were approximately `-24.43819` and `-28.48562`. An earlier canonical
table from that scout used the wrong provisional field and was explicitly
discarded before these corrected values were recorded. None of the three
families approached contact.

No action remainder, continuous trajectory tube, later-arc theorem, reachable
contact, endpoint, continuation, global/arbitrary-data regularity, singularity,
novelty, or Clay result is claimed.

## 2026-08-30 -- B161 desingularized threshold-surface shooting pivot

The broad scout exposed a coordinate problem: as a fixed-ray amplitude tends
to the production threshold, `K0` and the accumulated log action both diverge,
although their difference has a finite numerical limit. The singular action is
therefore the wrong launch coordinate.

Define the direct barrier ratio

```text
b=A/[C0(1+sigma)]
 =nu^3 R/[gamma E0 E^2(1+sigma)].
```

On `R>0`, `b=exp(zeta)`, but `b` extends smoothly through `R=0`. Direct
differentiation, without division by `R`, gives

```text
b_dot=nu^3 M/[gamma E0 E^3(1+sigma)^2],
M=(1+sigma)Q-R^2.
```

At a threshold launch with `E0=E(0)`,

```text
b(0)=0,
b_dot(0)=nu^3 E''(0)/(gamma E0^3).
```

Thus the codimension-one surface `R=0,E''>0` is a nonsingular shooting boundary
into the positive-production region, and zeros of the division-free `M` locate
all interior extrema of `b`.

The two exact B159 profiles already supply upward launch points. For a shape
with coefficients `(e,s,d;q4,q3,q2)`, the threshold amplitude is

```text
c*=nu d/(rho s).
```

For the base profile,

```text
c*=19nu/rho,
E''/(nu^2 c*^2)=576416>0.
```

For the translated/dilated mixture,

```text
c*=6935nu/(91rho),
E''/(nu^2 c*^2)=10279747048864/1035125>0.
```

These identities give exact transverse launches, not contacts. The next
executable must evolve `b` directly, isolate every sampled/certified zero of
`M`, and optimize the largest `b` on the first positive-production arc while
re-solving the threshold amplitude after each shape perturbation. The theorem
promotion gate is a directed full-PDE tube controlling `E,R,Q,b`, event
ordering, and a strict `b<1` or first `b=1` margin. No such tube or contact is
currently proved.

## 2026-08-30 -- B161 threshold-surface certificate promoted after hostile repair

The executable now closes the exact local geometry announced in the pivot.
For both B159 profiles it reconstructs the Hermitian finite Fourier field,
places it exactly at `R=0`, and proves separately that

```text
dR(cv)/dc|c*=nu d c*>0
```

is a radial regular-value derivative and that

```text
dR(u(t))/dt|t=0=E''(c*)>0
```

is transversality of the full PDE vector field. The exact normalized
curvatures are

```text
base:     E''/(nu^2 c*^2)=576416,
mixture:  E''/(nu^2 c*^2)=10279747048864/1035125.
```

The bounded ETDRK2 matrix uses strict componentwise third-rule masking on
`N=14,26`, step sizes `1e-4,5e-5`, and final time `0.01`. The base maximum
sampled `b` is in `[2.4109e-11,2.4355e-11]`; the mixture maximum is in
`[3.7940e-13,4.2200e-13]`. Every row has one sampled `M=0` bracket and no
sampled `b=1` bracket. No continuous event ordering is inferred.

The first frozen candidate was not promoted. Hostile review found:

1. the curvature label omitted `nu^2`;
2. viscosity scaling referred to undefined lowercase `q`;
3. same-torus dilation omitted `n` being a positive integer;
4. the radial regular-value and full-PDE dynamical directions were conflated;
5. a public cache could return a prior certificate without rechecking source
   locks;
6. raw observational values could mutate inside their five-digit digest
   buckets.

The final packet corrects the identities and names, rechecks source locks on
every public construction, canonicalizes every stored observation and bracket
endpoint before hashing, and rejects noncanonical within-bucket mutations.
Writer, root, and two independent final-byte reviews respectively passed
`15` focused tests in `49.20`, `50.08`, `61.54`, and `53.13` seconds, with
clean Ruff and strict mypy gates. The root replay used `92,568 KiB` maximum
RSS and no swap. The final stable digests are

```text
mathematics  4b2aa724823be32a5df58b34724fef6a3e71aacbf1bc0d363a2ed929a1c4f136
certificate  d6ad0adb09982e0baf016d2be2c4632e13ac7bcdbe7b857912629eaf644e829e
```

This is an exact local threshold theorem plus bounded observations. It does
not prove a threshold exit interval, reachable contact, exclusion of later
contact, continuation, regularity, blowup, or the Clay problem.

## 2026-08-30 -- B162/B163 quotient-shape cascade reconnaissance

The smooth coordinate exposes a more efficient search order. For every fixed
shape and launch `c=c*exp(eta)`, the initial barrier ratio is proportional to

```text
(exp(eta)-1) exp(-4 eta).
```

Its unique maximum is at `eta=log(4/3)`, where

```text
b(0)=Theta(v)=27 S(v)^4/[256 gamma e(v)^3 D(v)^3].
```

Thus static `Theta` ascent raises the best possible launch on each ray
exactly; the PDE evolution then measures only the additional dynamic lift.

A read-only strict-dealiased pilot embedded the sealed bandwidth-one endpoint
in the full bandwidth-two cube and followed the analytic amplitude- and
translation-horizontal gradient. It changed

```text
log Theta  -16.009933284600077 -> -15.643230601187986,
Theta       1.1142286439473e-7 -> 1.6077972102421e-7,
```

a factor `1.44296883676`. The restricted bandwidth-two residual fell from
`3.39499795328181` to `5.49705288215e-8`, and only
`0.00531861318627` of kinetic energy entered the new shell. `N=14,26`
invariants agreed to roundoff.

At `eta=log(4/3)`, the refined `N=24`, `dt=1e-4` first arc reached only

```text
max b=1.6086853209281547e-7,
```

a `0.0552377%` lift over launch and about `6.22e6` below contact. Every sampled
positive-production arc in the declared eta grid returned through `R=0`
without a `b=1` bracket.

Embedding that endpoint in bandwidth three raised `Theta` by only another
factor `1.00940842478`, to `1.6229240493493e-7`. The new bandwidth-three shell
held `4.15294250650e-5` of kinetic energy. The refined dynamic lift was only
`2.2375e-7` relative, and the first `M=0` event occurred within about
`3.75e-5` normalized time. The apparent cascade saturation concerns nested
restricted maximizers only: the reported `7.20e-7` residual covers the 684
bandwidth-three coordinates, not the complete first variation through
bandwidth six.

Primary untracked reconstruction artifacts are

```text
/tmp/b162_static_dynamic_pilot.json
  585f7d6439b12d090c26fff6d78ddafcd23cd0386e71197ba0de2bdf5767c595
/tmp/b162_b2_parameters.json
  809be8dce40a49fadba99ea742a7e25595265489f4325458b16cbd4d5ac0111a
/tmp/b163_bandwidth_cascade_pilot.json
  2243e303e251bcde8104a1fdef9b764c57ef7e66f679923ceb2ad15c4337acdf
/tmp/b163_b3_parameters.json
  a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796
```

These floating Galerkin rows strongly disfavor spending a 120,000-candidate
campaign on this local branch before measuring the complete bandwidth-six
gradient. They neither prove variational convergence nor bound every shape or
trajectory. The next bounded decision is whether the complete residual also
shrinks. If it does, a validated infinite-dimensional stationary-shape and
Hessian-tail certificate is more plausible than brute-force contact hunting;
if it does not, the outer residual supplies the next ascent direction.

### B163 complete-gradient addendum

The complete decision run evaluated all `1,098` representative modes and
`4,392` real transverse directions through bandwidth six. The result is not a
stationary certificate, but the residual does shrink coherently:

```text
endpoint   native residual       complete residual
B1         6.79049434e-8         3.394997953281811
B2         5.49705289e-8         0.6389711377771883
B3         7.20223484e-7         0.07836373692239479
```

For the B3 endpoint the complete shell split is

```text
B4  0.07815228492144087
B5  0.005728289932206533
B6  0.000531337871871993
```

and the largest coordinate is mode `(1,4,-1)`, component `1`, signed value
`0.0127368343159393`. `N=20,26` agree to `5.27e-16` in the complete norm and
to roundoff shellwise. The complete residual falls by factors `5.313` and
`8.154` across B1--B3, while `99.73%` of the B3 residue lies in B4.

This makes a nested infinite-Fourier stationary branch numerically plausible,
but the outer/native ratio at B3 is still about `1.09e5`: B3 is emphatically
not a full stationary point. The promoted next gate is one B4 correction,
complete B8 replay, and quotient-Hessian conditioning. Only after those pass
is a finite-block inverse plus analytic-tail Newton certificate justified.

The read-only complete-gradient artifacts are

```text
/tmp/b163_complete_b6_residual.py
  71fcb3d6fa97ae13bd4ff53fad51ca87f064edd98564b29dd4b7ad6633eddf60
/tmp/b163_complete_b6_residual.json
  1b155bbbf66d16b89d380ebb9804396e64c4b103d52628efee71c39ef6b9025e
```

## 2026-08-30 -- B164 stationary-branch validation preflight

The B3 endpoint was embedded in the full bandwidth-four cube (`364`
representatives, `1,456` real coordinates) and optimized with the analytic
translation-horizontal gradient on strict N26. Thirty-one substantive Armijo
steps preceded a floating plateau:

```text
log Theta  -15.633866159978483 -> -15.63377881003268
Theta        1.622924049349268e-7 -> 1.6230658178686665e-7
B4 residual  0.07815228492475901 -> 1.217575537412479e-6
```

Only `1.3106187240891683e-7` of kinetic energy entered B4. The normalized
shape has `E=1.194789277745559`, `S=0.04283604627554611`, and
`D=3.332925830910634`.

The complete B8 census is `2,456` representatives and `9,824` real
directions. I corrected an important norm ambiguity before promotion:

```text
E*: g/[sqrt(2)|k|],   dual to the H1 enstrophy norm;
X*: g/[sqrt(2)|k|^2], dual to X=H2 and therefore H^-2.
```

After amplitude and translation quotienting, N26 gives

```text
             complete             native B4           outer B5--B8
E*   0.008275848435533521   1.2175755374e-6   0.008275848345966258
X*   0.001464688696908179   6.9691128636e-7   0.001464688531110024
```

N32 agrees to below `2e-15`. The B4 complete `E*` residual is `9.469` times
smaller than B3. Its B5--B8 shells decay as

```text
E*: 8.2503e-3, 6.4808e-4, 4.2571e-5, 2.4946e-6;
X*: 1.4614e-3, 9.7480e-5, 5.5965e-6, 2.9290e-7.
```

A five-step H2 quotient Lanczos pilot at finite-difference steps `1e-4` and
`5e-5` returned stable sampled Ritz intervals approximately
`[-7.80609,-1.15164]`. Eight random quotient Rayleigh samples were also
negative. This finds no sampled positive or near-null direction; it does not
enclose the other finite-block eigenvalues or prove invertibility.

The decisive obstruction is the coarse tail. With the rounded observational
N64 sample `M_v=0.498493`, the displayed values reconstruct

```text
q_c(K)=4 D M_v/(3 S K^2),
q_c(5)=2.068588291945582>1.
```

These are not rigorous constants. The pre-inflation values
`q_c(8)=0.808042301541243` and
`q_c(9)=0.6384531765264143` do not certify a tail. The hard decision is STOP
for a B4 block followed by a coarse B5 Neumann tail. A revised attempt needs
an exact signed B5--B8 collar or a rigorously inverted low block reaching at
least B8/B9, followed by interval constants and a strict contraction margin.

The full [B164 dossier](b164-stationary-branch-preflight.md),
[frozen evidence](runs/b164-stationary-branch/README.md), and focused Pydantic
regression preserve the distinction. Total sequential reconnaissance cost was
`1,098.99` seconds with peak RSS `82,420 KiB` and no swap. Nothing in B164 is
a stationary, inverse, tail, trajectory, regularity, or Clay certificate.

## 2026-08-30 -- B165 global-sign numerical preflight

The first direct branch-versus-Euclidean discriminator remains one-sided. A
strict cap optimization at `d=1.3945860458743784` gave

```text
N20  6.664949155643681e-9
N26  6.664949155769452e-9
```

for absolute drift `1.2577e-19`. Starting from the same B3 carrier in a
side-`8pi` compact-potential ansatz, the deterministic Euclidean candidates
rose monotonically:

```text
N48  2.910655779814292e-9
N64  3.352413378275269e-9
N80  3.520409783947117e-9
N96  3.608556564884896e-9
```

The best cap candidate is `1.84698480845` times the best Euclidean candidate.
This does not prove strict excess. The Euclidean values probe the unknown
`C_R3/8` from the candidate/lower side only, the normalized dissipation rises
with N, and the matched-spacing side-`10pi`, N80 check differs from side `8pi`, N64 by
`2.2905%`. No continuum convergence or Euclidean upper bound was computed.

The exact driver, frozen rows, compact summary, hashes, and replay commands
are in [the B165 evidence directory](runs/b165-global-sign/README.md). The
[full dossier](b165-global-sign-preflight.md) recommends explicit compact-basis
scale optimization and interval enclosure, followed by an independent upper
certificate for `C_R3/8`. B165 proves no strict excess or exclusion, cap
maximum, stationary shape, trajectory statement, continuation, regularity,
blowup, or Clay result.

## 2026-08-30 -- B166 radial Newton reaches the floating stationary floor

The direct field-level `E`-gradient and Hessian action made radial Newton
practical without column-by-column finite differences. A rho8 correction had
complete `X*` defect `1.3670368088427847e-5`. One full rho16 Newton step,
solved by CG in 16 iterations, reduced the complete defect to
`8.708719587109944e-13`. Embedding into rho32 required no further step and
gave `8.714354866713440e-13`, of which only
`1.872077442240985e-15` lay outside the rho32 block.

The three deterministic 45-step Hessian scouts at both rho16 and rho32
sampled extrema near `-8.4758` and `-0.59325`. The reported `14.2869` is their
condition ratio, not an inverse norm. The multiplier-tail reconnaissance gave
conservative floating Frobenius factors

```text
rho8   0.9405458271328493
rho16  0.23513679617207744
rho32  0.058784199043019486.
```

The decisive scale correction is that the earlier radii calculation used the
rho16 input defect, while the final defect is about eight orders smaller.
Consequently even the coarse global Hessian-Lipschitz estimate has a positive
floating radii discriminant for inverse scales `1.6856` and `14`. None of
those inputs is directed, so this is not a contraction theorem.

The complete [B166 dossier](b166-radial-newton-stationary-preflight.md),
[evidence directory](runs/b166-radial-newton/README.md), strict summary, and
focused regression preserve every hash, residual split, gauge row, derivative
validation, the canonical one-thread replay chain, its 41-file source
snapshot, and every false-proof flag. The outcome is
strong numerical evidence for a full `H2` stationary shape, but no stationary
point, local maximum, sharp constant, trajectory theorem, continuation,
regularity, blowup, or Clay result is proved.

## 2026-08-30 -- B167 fixed-slice and radii architecture passes numerically

The canonical B166 repair changed the rho16 complete residual to
`8.708719587109944e-13`. Recomputing the rho12 truncation in the `X` norm gave

```text
||v16-v12||X^2 = 3.628397654995411e-18,
||v16-v12||X   = 1.904835335401832e-9.
```

The rho12 block has `3561` representatives, `14244` real coordinates, and a
`14240`-dimensional fixed slice. The 1.6 GB floating dense Hessian passed
Cholesky at target `0.5`; the separate target-`0.1` audit retained a floating
factor margin about `0.0306086` before input-Hessian error.

The cubic support closes the low cross inside rho24:

```text
rho12 low              14244,
rho12--rho24 collar   101248,
rho24 container       115492.
```

The cross power value `0.05273416337017357` is a lower estimate only. The
floating tail constant is `1.0651251324742954`. Hypothetical directed values
`cL=0.1` and `beta<=0.2` would leave transferred coercivity
`0.055550459961255155` and corrected radii discriminant
`0.9986234069377617`, but neither premise is directed.

The B167 packet also records the rho10 raw-parameter-versus-`X`-norm mistake,
the long-Lanczos gauge-leakage failure, and the missing forced `H2`-to-`H3`
bootstrap required before translation Ward identities are admissible. Its
verdict is numerical GO for the architecture and HARD STOP for proof.

## 2026-08-30 -- B168 directed fixed-coordinate contract begins

An independent audit replaced the nearly marginless low target by

```text
cL(v12) >= 0.15,
beta(v12) <= 0.15,
cT(v12) >= 0.44.
```

Four semantic mode/component evaluations define the slice. Their rho12 array
indices are `0,90,1745,1744`, but the corresponding rho32 indices are
`0,250,12817,12816`; applying the rho12 integers directly at rho32 is a
false-slice bug. The affine problem is centered at the canonical rho32 vector;
v12 is only the finite-support Hessian surrogate. The fixed-coordinate low scout has
Ritz edge `0.3343177996180045` with residual `5.86e-15`, and the matching
fixed-coordinate collar power scout approaches `0.05274460177541757`. Both are
floating diagnostics.

The conservative Schur calculation gives

```text
mu12 = 0.0863735395497493,
epsilon < 381/200000000000 after exact algebraic normalization,
K3(epsilon) < 2439000 using stable cubic loss evaluation,
K3(epsilon) epsilon < 93/20000,
c0 > 0.0817,
1-2YZ2 approximately 0.99936402306.
```

The first directed gate is now closed by a fixed-point N24 trigonometric scan,
not an FFT. Rational pointwise bounds on `||grad v||F`, `||curl v||2`, and
`a2`, together with exact 24th-root enclosures, prove

```text
M <= 47638013/45200000 = 1.0539383407079645.
```

The exact margin below `53803/50000` is `999899/45200000`. The scan performs
295,363,584 checked interval products. GCC release, GCC UBSan, and an
independent Clang build emitted the same mathematical bytes.

The low certificate will use an independently assembled interval matrix and
a preconditioned-residual positivity test; the collar will certify
`0.15^2 I-C C^T>0` in blocks. The cross must retain its
`DS_L tensor DS_T` contribution.

Ward recovery must begin from the forced equation
`D log Theta(w)=B*lambda`, bootstrap that equation from `H2` to `H3`, and only
then differentiate translations to prove `lambda=0`. The multiplier gate has
passed. The `D,S,e`, tail-coercivity, low/collar, residual, radii, and Ward
gates remain open.

## 2026-08-30 -- B169 proves the forced H2-to-H3 bootstrap

The constrained equation cannot initially be tested against translations:
an `H2` shape has translation tangents only in `H1`. B169 closes this gap
without using a Ward identity. If

```text
w in H2,  D log Theta(w)=ell in X*,  ell in E*,
```

then the stretching derivative is `E*`-bounded by

```text
C_S(w)=2||curl w||L4||grad w||L4+||curl w||L4^2,
```

and isolating the dissipation variation gives

```text
||Lambda w||E
 <= (D/6)[4 C_S(w)/|S| + 3 sqrt(2e)/e + ||ell||E*].
```

An `E`-Riesz argument and coefficientwise Fourier testing imply `w in H3`.
The four fixed rows are unit modes, so `||B'lambda||E*=|lambda|2`, and the
multiplier itself has a noncircular `H2` bound. Independent review repaired
and mutation-tested the torus volume factor, fundamental wave number one,
and the exact rho12 nonunit audit index `1836`. The analytic bootstrap is now
proved; no constrained root, stationary point, trajectory theorem, NSE
regularity result, or Clay solution follows from it alone.

## 2026-08-30 -- B170 exact canonical-center bridge is certified

The frozen rho32 center is exactly the rho16 vector embedded with zero outer
coordinates. Parsing its JSON entries as binary64 dyadics and normalizing
algebraically gives the exact rho32-to-rho12 `X`-distance bound

```text
epsilon < 381/200000000000 = 1.905e-9.
```

Exact quadratic ledgers prove `e12` and `D12` lie in the planned denominator
boxes. A checked-int128 scan enumerated all `50,722,884` ordered signed rho12
pairs, accepted `23,768,838`, and proved

```text
0.0428360719905995... <= S12 <= 0.0428361813544445...,
10709/250000 <= S12 <= 42837/1000000.
```

There is no FFT or floating arithmetic in that scan. Release and UBSan builds
emit identical bytes, and the worst conservative raw product bound uses only
about `17.7%` of signed-int128 capacity. Stable rational denominator-loss
formulas then prove `K3<2439000` and transfer `<93/20000`. Finally, exact LDL
of the four semantic fixed-row Gram matrix proves `sigma_min>1/2` at v12.

The independent reviewer regenerated the coefficient table and complete
certificate byte-for-byte, replayed all focused and adjacent tests, and
returned GO. Commit `bcd080a` and tag
`breakthrough-170-canonical-center-bridge` seal the packet. Its truth boundary
is exactly `EXACT_CENTER_BRIDGE_ONLY`: the complete restricted residual,
Hessian coercivity, stationary root, maximality, NSE regularity, and the Clay
problem remain open.

## 2026-08-30 -- B171 exact finite restricted residual is sealed

The normalized gradient was rewritten in cancellation-cleared integer form.
For raw dyadic coordinates and exact `Q,E,A,T`, define

```text
U_i = 4 E A T_i - q_i T(6 |m_i|^2 A + 12 |m_i|^4 E),
deltaK^2 = Q/(2 T^2 E^2 A^2) sum_(i notin J) U_i^2/|m_i|^4.
```

The direct 32-thread quadmath scan visits `291,384,900` ordered candidate
pairs, with `291,367,830` nonzero accepted pairs and `136,561,830` active
stretching triples. It builds `66,606` representatives and `266,424` real
derivatives before deleting the four semantic fixed rows. The nested result is

```text
P96   [8.246610439299246e-13, 8.725075643405317e-13],
P112  [8.274182452221384e-13, 8.690660388996138e-13],
P128  [8.274182823705650e-13, 8.690659932494512e-13].
```

An implementation-level extra factor two was caught before promotion: each
canonical output row already folds both `+m` and `-m`, so another coordinate
factor doubled the Euler sum. After repair, every derivative interval nests
and all Euler/translation Ward intervals contain zero. The hostile reviewer
then performed a clean-room exact-Fraction reconstruction of every P128 row,
exhaustively audited the pairwise component majorant, and reproduced the
frozen bytes.

Commit `4f9e844` and tag `breakthrough-171-exact-restricted-residual` seal the
exact finite fixed-slice residual below `1e-12`. The unrestricted residual,
Hessian inverse/coercivity, stationary root, maximality, trajectory control,
NSE regularity, and Clay problem remain open.

## 2026-08-30 -- B172 exact low-block coercivity is sealed

The rho12 fixed slice has `14,240` free `X` coordinates. Splitting the exact
center at `|k|<6` leaves 447 head representatives. Exact outward summation
proves

```text
A1(v_>=6)<S/500,
||(4/S)D2S(v_>=6)||<6/125.
```

The direct interval matrix retains `+4 DS DS/S^2` and both negative `DE` and
`DD` rank terms from the complete center. A deterministic source-owned
Cholesky factorization of `A_head-I/4` gives

```text
input error       88982658863630/2^60,
backward error            83527125/2^60,
total             88982742390755/2^60 < 1/20.
```

Therefore `A_head>1/5` and the full low block satisfies

```text
cL>1/5-6/125=19/125>3/20.
```

The first hostile review found that `3.0L/|k|^2` had been treated as an exact
point despite binary80 rounding, and that the artifact locks trusted a mutable
summary list. The repaired verifier uses directed division, asserts all
`14,240` quarter shifts exactly, and the tests hard-code the complete evidence
set behind strict Pydantic schemas. Release and UBSan replays are
byte-identical; a different reviewer returned GO.

Commit `8d54046` and tag `breakthrough-172-low-block-coercivity` seal only the
rho12 fixed-slice low block. The collar cross, unrestricted Hessian, stationary
root, maximality, trajectory control, NSE regularity, and Clay problem remain
open.

## 2026-08-30 -- B174 exact pure-tail coercivity is sealed

B168's exact multiplier and B170's exact invariant boxes close the pure-tail
gate without another numerical solve. For `t` supported on `|k|>=12`, the
negative Hessian satisfies

```text
Q(t) >= (6/D)||t||X^2 + (3/e-8M/S)||t||E^2.
```

The first certificate incorrectly tried to lower-bound the favorable
`3||t||E^2/e` term by itself using the tail weight. Hostile review caught that
the inequality points the opposite way for a positive coefficient. The repair
groups the complete E-norm coefficient first and proves exactly

```text
C_lo = 3/e_hi-8M_hi/S_lo
     = -280956994951415/1445836900547 < 0.
```

Since `||t||E^2<=||t||X^2/144`, multiplication by this negative rational gives
`C_lo||t||E^2>=C_lo||t||X^2/144`. Therefore

```text
cT >= 5792443723355714785/12850343904767239728
   = 0.4507617668665525...,
cT-11/25
   = 3457310131453232617/321258597619180993200 > 0.
```

The repaired packet passed 64 focused and 112 adjacent tests, strict typing,
static checks, byte-identical replay, and a second independent hostile review.
Commit `8209834` and tag `breakthrough-174-pure-tail-coercivity` seal exactly
the fixed-v12 analytic pure-tail statement. No low/collar coupling, stationary
root, maximality theorem, trajectory result, NSE regularity, or Clay solution
is claimed.

## 2026-08-30 -- B173 exact low--collar cross is sealed

The direct sparse rho12--collar construction has `14,240` low coordinates,
`101,248` collar coordinates, `885,033` block adjacencies, and `14,160,528`
directed interval entries. It proves

```text
head cross                         < 29/200,
omitted center-tail cross          <  1/250,
retained DS_L tensor DS_T term     <  1/1000,
total beta                         <  3/20.
```

The exact Schur transfer uses only `K0>=-delta I`, with
`delta=5038957/2^60`; positive pivots certify the rounded Schur witness, not
exact `K0` or `H0` positivity. Hostile review caught and removed the stronger
wording before promotion. Strict release and UBSan replays agreed
byte-for-byte. Commit `e6209fe` and tag `breakthrough-173-low-collar-cross`
seal the cross gate.

## 2026-08-30 -- B175 one exact full stationary shape is sealed

The low/cross/tail comparison matrix assembled from B172--B174 has

```text
cL=19/125,  beta<=3/20,  cT>=11/25,
det=2219/50000,
mu12>11/125.
```

B170's full Hessian transfer is subtracted once, leaving
`c0=1667/20000`. B171 supplies the exact restricted `K*` residual below
`1e-12`. Re-evaluating the complete third-derivative ledger on the enlarged
radius `1917/10^12` proves `K3<2439000`. The exact radii polynomial brackets
its small root below `3/250000000000`, with contraction factor
`7317/20837500<1`.

Thus there is a unique correction `h` in the certified fixed-slice ball for
which `D log Theta(v32+h)|K=0`. At the resulting `w`,

```text
-D2 log Theta(w)|K
  > (20830183/250000000) I.
```

The proof does not assume translation Ward identities at `H2`. It first uses
B169 on the multiplier equation to prove `w in H3`, then invokes amplitude
and translation invariance. The actual-root Ward perturbation is less than
`sqrt(2)*1917/10^12`, so the raw rank remains positive and the four
multipliers vanish. Therefore `D log Theta(w)=0 in X*`.

The author packet passed `79` focused tests and a `257`-test adjacent gate. A
different hostile reviewer independently reconstructed the block, radii,
regularity, and Ward joins and returned GO. Commit `657983b`, tag
`breakthrough-175-stationary-shape-root`, seal one exact continuum stationary
shape. Quotient/global maximality, a steady NSE solution, trajectory control,
NSE regularity, and the Clay problem remain open.

## 2026-08-30 -- B176 strict quotient-local maximality is sealed

The full translation action is not `C1` from `H2` to `H2`, so the quotient
slice cannot be justified by differentiating that Banach action. B176 instead
uses the four finite-mode equations

```text
Psi(u,s,y)=B(exp(s) tau_y u)-B(w).
```

They are analytic in the `H2` parameter because translation only rotates the
observed unit-mode coordinates. Their parameter derivative is the invertible
B175 Ward matrix. The parameterized implicit-function theorem therefore puts
every nearby orbit into the affine slice `w+K`.

An exact enlarged-radius replay proves

```text
K3(959/500000000000)<2439000,
c_root-2439000*10^-12
 = 83318293/10^9 > 1/13.
```

Taylor's integral remainder gives the explicit strict drop

```text
log Theta(w+k)-log Theta(w)<-||k||X^2/26
```

for nonzero `k in K`, `||k||X<=10^-12`. Hence `[w]` is a strict local
maximum modulo positive amplitudes and translations. Differentiating the
critical orbit once is legitimate because `w in H3`; together with
`X=K direct_sum G_w`, this proves that the Hessian kernel is exactly the four
gauge tangents.

Hostile review found that the first packet executed two helper sources for the
new radius without directly locking their current bytes. The repaired packet
adds both hashes and hostile drift mutations. Certificate and summary then
rebuilt byte-for-byte, and `145` adjacent tests passed. Commit `f307dfa`, tag
`breakthrough-176-quotient-local-maximum`, seal the local quotient theorem.
Global maximality, trajectory control, NSE regularity, and Clay remain open.

## 2026-08-30 -- B177 excludes fixed-shape NSE dynamics at the root

For an unforced viscous periodic ansatz

```text
u(t,x)=a(t)w(x-q(t)),
```

the projected equation and energy identity give an exponentially decaying
amplitude. Subtracting the equation at two times forces
`N(w)=-b dot grad w`, even when `q'` varies. The remaining Fourier equation
has a real viscous part and imaginary translation part, so every occupied
mode must have the same `|k|^2`.

The exact rho32 center has robust coordinates on two different shells:

```text
shell 1 coordinate square = 0.41138682696819445...,
shell 2 coordinate square = 0.22276542080920070...,
root radius square         < 1/5.
```

Both survive at the B175 root, excluding any exact amplitude-plus-translation
fixed-shape NSE trajectory through it. The independent reviewer reconstructed
the complete support and dyadic normalization from raw bytes and passed `208`
adjacent tests. Commit `7931c11`, tag
`breakthrough-177-fixed-shape-nse-no-go`, seal this narrow dynamical no-go.
General shape-changing trajectories, regularity, blowup, and Clay remain
untouched.

## 2026-08-31 -- B178 instantaneous NSE transversality is sealed

The six-row matrix scout was promoted by direct signed convolution, not FFT
sampling. The selected rows use exact semantic mode/basis/phase labels and
contain `16,276`, `16,276`, `16,276`, `16,276`, `15,946`, and `15,288`
ordered signed pairs. Three outward rational passes at 128, 160, and 192 bits
nest all `36` matrix entries. Interval `LDL^T` proves positivity of

```text
M(v32)^T M(v32)-(1/625)I,
```

so the center singular value is strictly greater than `1/25`.

The first root-transfer draft had two genuine norm errors. The linear block
`(h,grad h,Lambda h)` costs `sqrt(3)||h||X`, not `sqrt(2)||h||X`, and the
formal `sqrt(V)` field must be handled in coefficient-sequence norms. The
repaired proof states

```text
||sqrt(V) h_hat||X_seq=||h||X_physical,
||sqrt(V) R_hat||ell2_seq=||R||L2_physical.
```

Exact shell counting gives `A4<2023/72` and nonlinear drift below `20r`; the
five linear columns cost less than `2r`. Thus the full drift is below `22r`,
and Weyl transfer leaves the actual-root gap above `1/26`.

For every `nu>0`, the final theorem is

```text
inf_(a,alpha,c)
 ||a N(w)-nu Lambda w-alpha w+c dot grad w||L2 > nu/26.
```

The author replay passed `238` adjacent tests; an independent broader gate
passed `245`, and the three-precision direct evidence rebuilt byte-for-byte.
Commit `4f5602d`, tag
`breakthrough-178-instantaneous-nse-transversality`, seal instantaneous
non-tangency only. No short-time control, regularity, blowup, or Clay result
is claimed.

## 2026-08-31 -- B179 smoothness and negative initial NSE curvature are sealed

B175 full stationarity supplies a distributional elliptic equation for the
exact root. Keeping all three stretching-variation terms and the `4,-3,-6`
logarithmic factor ledger gives

```text
F_S(w)
 = curl((omega dot grad)w)
   + curl((grad w)^T omega)
   - div(omega tensor omega),

Lambda^2 w
 = (2D/(3S)) Pi_0 F_S(w) - (D/(2e)) Lambda w.
```

`Pi_0` is the mean-zero solenoidal projection and is defined to vanish at the
zero Fourier mode. From B169 `w in H3`, Sobolev multiplication in three
dimensions gives `F_S(w) in H^(s-2)` whenever `w in H^s`, `s>=3`. The
mean-zero inverse of `Lambda^2` gains four derivatives, so the induction
`H3 -> H5 -> H7 -> ...` proves membership in every finite Sobolev space.
This proves spatial smoothness, not analyticity.

For initial data `u(0)=A w`, `A,nu>0`, define

```text
r=A N(w)-nu Lambda w,
u_t(0)=A r.
```

Full criticality eliminates the acceleration term in the second chain rule,
and Hessian scaling cancels the two factors of `A`. Under B176 write
`r=k+gamma`, with `k in K` and `gamma in G_w`. Choosing `a=A` in B178 gives

```text
nu/26 < dist_L2(r,G_w) <= ||k||L2 <= ||k||X.
```

The exact B176 coercivity constant then yields

```text
(log Theta(u(t)))''|_(0+)
 < -(20830183/169000000000) nu^2.
```

Taylor expansion gives the exact safe-quarter local drop coefficient
`20830183/676000000000`. A further continuity shrink and the rational
comparison `20830183/169000000000>1/8788` give the convenient bound
`-nu^2 t^2/17576`. Both intervals are nonquantitative.

The independent audit caught one genuine pre-seal harness flaw: decoded JSON
contains lists, so strict Python-object validation rejected the dependency
tuple before reaching hostile mutations. The repair validates through JSON,
adds an unmodified control, and asserts representative exact error locations.
The final gate passed `82` focused and `229` adjacent tests, with strict Ruff
and mypy checks and byte-identical certificate/summary rebuilds. Commit
`6120f2d`, tag `breakthrough-179-initial-nse-curvature`, seal this theorem.

The result proves that the quotient optimizer is not dynamically inert: the
NSE vector field leaves the amplitude-translation orbit and the quotient has
strictly negative initial curvature. It supplies no explicit time horizon or
global control, and it does not prove blowup, regularity, or the Clay problem.

### Next falsifiable gate

Test the ray-optimal root against the logarithmic first-contact mechanism. The
canonical normalization is load-bearing: an algebraically chosen reference
enstrophy may produce an adverse contact derivative while failing to be the
actual initial enstrophy of a trajectory. The next certificate must distinguish
an all-state/all-reference obstruction from a realized canonical first
contact, then pivot to reachability or spacetime-germ control if the latter
cannot be proved.

## 2026-08-31 -- B180 exact state/reference contact obstruction is sealed

The ray-optimal B175 shape gives an exact adverse sign for an algebraically
chosen logarithmic-barrier reference, but not for its canonical launch
reference. Exact root transfer proves

```text
0<Theta(w)<1/51200<1.
```

For `c_theta=4 nu D/(3S)` and `x=c/c_theta`, direct ray reduction gives

```text
theta(cw)=Theta(w)(4x-3)/x^4,
psi'(x)=12(1-x)/x^5.
```

Thus `x=1` is the unique positive-production maximum. The exact envelope
differential is

```text
D log theta(c_theta w)=(1/c_theta)D log Theta(w)=0.
```

At `u_*=c_theta w`, define the unique implicit `z_*>0` by

```text
(1+z_*)exp(-z_*)=Theta(w),
```

and set `E_ref=E_*exp(-z_*)`. For

```text
C0=gamma L E_ref/nu^2,
Acal=L nu E'/E^2,
F=Acal-C0(1+log(E/E_ref)),
```

the state is an exact contact and

```text
F'(0)=Acal_* z_*/(1+z_*) E'_*/E_*>0.
```

Full saturation stationarity also gives

```text
Q_*=E_*E''_*-2(E'_*)^2=(E'_*)^2,
G(u_*)=C0(E'_*)^2-Acal_*Q_*=-C0z_*(E'_*)^2<0.
```

This proves an adverse state/reference contact without computing `E''`.
However `E_ref<E_*`; the actual solution launched at `u_*` has `E0=E_*` and
starts strictly below its canonical barrier. B180 therefore blocks an
all-state/all-reference instantaneous inequality, not a history-restricted
canonical barrier.

The evidence audit caught two distinct source-closure defects. First, importing
B175/B179 certificate classes executed unsealed transitive modules; local
strict replay schemas removed those imports. Second, `python -m` still
executed fourteen eager package-initializer sources. The final source ledger
hash-locks all fourteen, and an independent fresh subprocess observes the
literal build path, normalizes `__main__`, and proves the exact fifteen-file
set including B180 itself. Final verification passed `84` focused and `280`
adjacent tests with byte-identical rebuilds, Ruff, and strict mypy. Commit
`9112e09`, tag `breakthrough-180-state-reference-contact-obstruction`, seal
the narrow result.

### Next exact gate

Use kinetic-energy decay and Fourier Cauchy--Schwarz to decide reachability,
rather than leaving it qualitative. A canonical contact must satisfy

```text
1+z <= theta E/E0 <= theta E/H <= theta D/(2E).
```

The B175 ray has a candidate exact upper bound below `1/20480`, suggesting
that B180's algebraic pair is not merely unconstructed but impossible to reach
from a datum with enstrophy `E_ref`. This is the B181 falsifiable gate.

## 2026-08-31 -- B181 kinetic-budget contact exclusion is sealed

B181 closes the B180 reference gap in the negative direction. For every
forward smooth mean-zero solution of the unforced periodic NSE,

```text
H(t)<=H(0)<=E0,
(2E)^2<=2 H D.
```

Therefore

```text
r=E/E0<=E/H<=D/(2E).
```

The canonical logarithmic gap satisfies the exact normalization

```text
F/C0=theta r-(1+z),   z=log r.
```

Consequently, `z>=0` and `F>=0` imply

```text
1+z<=theta r<=theta E/H<=theta D/(2E).
```

No first-contact derivative is required, and `E'>0` is a conclusion of
`F>=0`, not an added hypothesis.

B170 and B175 give `D(v12)<4`, `||w-v12||X<10^-8`, and `e(w)>1`. Hence

```text
D(w)<(2+10^-8)^2
    =40000000400000001/10^16
    <5,
D(w)/(2e(w))<5/2.
```

For `0<x<=3/4` on the B175 amplitude ray, `theta<=0` and the gap is strictly
negative directly. For `x>3/4`, B180 gives `theta<1/51200`, so any canonical
contact would yield

```text
1<=theta D/(2E)<1/20480<1.
```

Thus the entire positive-amplitude/translation orbit is excluded, not only
its positive-production portion. In particular, B180's reference contact
requires `E_*/E_ref>51200`, while every forward preimage would require the
same ratio to be below `5/2`. The algebraic pair is exactly unreachable from
any datum with enstrophy `E_ref`.

The hostile review repaired three pre-freeze test/truth issues: raw mutation
re-signing initially validated through the production model and could fail
before the final JSON boundary; test arithmetic imported production constants;
and an absolute no-cubic-estimate claim hid B180's earlier periodic cubic
input. The final packet signs raw JSON independently, hard-codes test-side
fractions and maps, and states that B181 uses no additional cubic estimate
while retaining B180's dependency. Two independent reviewers passed `21`
focused, `105` adjacent, and `205` broader tests with byte-identical rebuilds.
Commit `1724501`, tag `breakthrough-181-kinetic-contact-exclusion`, seal the
orbit-specific forward reachability theorem.

### Next falsifiable gate

The universal necessary contact observable is

```text
Xi_D=theta D/(2E).
```

Canonical contact with `z>=0` requires `Xi_D>=1`. Amplitude, translation,
viscosity, and same-torus integer replication cannot make B175 pass this gate.
The next route is a genuine critically scaled single bubble, for which
`Theta` can remain fixed while `D/E` grows quadratically with concentration.
Passing `Xi_D>=1` is necessary only; it does not produce a canonical contact
or a forward trajectory.

## 2026-08-31 -- B182 periodized Gaussian passes the actual kinetic scalar gate

B182 changes the reachability question from an immediate no-go to a genuine
PDE problem. The first layer is a zero-image-error theorem: a sealed compactly
supported divergence-free profile with positive stretching is placed inside
one torus chart and critically rescaled. Since

```text
E=e,
D=lambda^2d,
S=lambda^(3/2)s,
Xi_D=lambda^2pi^4s^4/(64e^4d^2),
```

every `lambda>max(R_supp/pi,8e^2d/(pi^2s^2))` passes `Xi_D>1`.

The explicit layer periodizes the Euclidean Gaussian packet

```text
A=-(0,x^3z^2,x^3y^3z^2)exp(-|x|^2),
W=curl A
```

at `lambda=10^7`. The physical pairing is the torus integral. Raw Fourier
coefficients carry `V_T^-1`, while B181's unitary coefficients multiply them
by `sqrt(V_T)`; the unfolded Euclidean moments therefore have no hidden volume
factor.

Independent exact polynomial algebra gives

```text
h0=8013/65536 (pi/2)^(3/2),
e0=87129/65536 (pi/2)^(3/2),
d0=1316919/32768 (pi/2)^(3/2),
s0=185/7776 (pi/3)^(3/2)>0.
```

The infinite image proof fixes one image index and sums difference indices.
Quadratic pairings have the penalty `exp(-Lambda^2|h|^2/2)`; the cubic
stretching sum has

```text
exp[-Lambda^2(|p|^2+|q|^2+|p-q|^2)/3].
```

A hostile review caught a tempting but invalid reciprocal step. The final
argument uses

```text
j^Kexp(-Tj^2)<=40!j^(-(80-K))/T^40
```

and sums the remaining negative power by
`sum j^-p<=p/(p-1)`. All four rational relative tails are below one percent,
with two-sided enclosures retained for `H`, `E`, `D`, and `S`.

At `lambda=10^7`, exact rational comparisons prove

```text
Xi_D>1,
Xi_H>136,
10^-14<Theta<1.
```

For `g(z)=(1+z)exp(-z)`, the unique root `g(z_*)=Theta` satisfies `z_*<100`
because `g(100)<101*20!/100^20<10^-14`. At the ray-optimal state, choose
`E_ref=E_*exp(-z_*)`. Then

```text
F/C0=Theta exp(z_*)-(1+z_*)=0,
E_ref/H_*=Xi_H/(1+z_*)>136/101>1.
```

This is the first exact state/reference contact in the program that passes the
actual kinetic-energy budget. It is still only algebraic compatibility. No
forward NSE preimage, trajectory, first crossing, or contact derivative sign
is known.

“One-peak” records one periodized Euclidean packet per fundamental cell, not a
proved unique spatial maximum. The primitive Fourier coefficient excludes
isotropic replication `U(nx)` only; anisotropic replication is not excluded.
The evidence packet independently rebuilds the Gaussian calculus and scalar
gates, replays B181 through local strict models, locks the eager package
execution closure, observes the literal fresh module build, and tests raw
JSON-boundary mutations.

### Next falsifiable gate

Decide whether this kinetically compatible algebraic pair lies in the forward
NSE semigroup range from some datum with enstrophy `E_ref`. The first useful
targets are a finite Galerkin preimage with quantitative full-PDE shadowing,
or a rigorous range obstruction for the backward mild equation. Passing the
scalar kinetic budget removes one necessary obstruction; it does not imply
reachability.

## 2026-08-31 -- B183 isolates the exact backward-range frontier

The B182 endpoint has the critical representation

```text
u_*(x)=nu lambda U_lambda(lambda(x-x0)).
```

Under `sigma=nu lambda^2(t_*-t)`, the terminal-value problem becomes

```text
v_sigma+Delta v=P(v dot grad v),
v(0)=U_lambda.
```

The periodized Gaussian has

```text
hat W(xi)=P(xi)exp(-|xi|^2/4),
hat W_3(xi,0,0)=pi^(3/2)xi^2(xi^2-6)exp(-xi^2/4)/16.
```

The coordinate-axis polynomial never vanishes on the positive integer
lattice at `lambda=10^7`; `v_2(6lambda^2)=15` is odd. This gives the exact
linear range boundary

```text
exp(-sigma Delta)U_lambda in L2 iff 0<=sigma<1/4.
```

A fixed Gaussian Fourier weight is not a convolution algebra, so this cannot
be promoted into a nonlinear backward solution. The failure identifies the
missing Banach-scale compatibility theorem but is not a full-PDE range
obstruction.

The exact B182 theta upper bound also satisfies

```text
Theta<33(4/11)^32<33e^-32=g(32),
```

hence `32<z_*<100` and `E_ref/E_*<2^-32`. The target would have to shed more
than `1-2^-32` of its enstrophy backward. The endpoint slope lies between
`-88672546/8625771` and `-9657406/977781`; keeping it frozen would put the
required time between `3.11` and `3.24` scale-free units, but that comparison
has no theorem effect.

The actual-reference contact quantifier was audited separately. An exact heat
ray has a first upward `F=0` crossing at `z=-3/2`, with `E'<0`. Thus a contact
theorem must retain the dangerous-sector restriction.

For exact 2D3C solutions `u_alpha=(v,alpha b)`, putting `a=alpha^2` makes
`H,E,R` affine in `a`. The derivative of

```text
Xi_H=nu^3R/(gamma E^2H)
```

has quadratic numerator

```text
Rb E H-2Eb R H-Hb R E.
```

The B51--B52 center-plus-Hilbert-tail replay discharges this gate for the B46
orbit on `0<=s<=19/20000000000`. After exact `1/400` rescaling from scalar
scale `20`, it gives `P_b>5.4e20` and `T_b<1e6`. Both the planar and scalar
production pieces are negative for every amplitude. The stationary quadratic
has one positive root, but it is a strict minimum; `sup Xi_H=0` from below.

### Next falsifiable gate

Do not continue amplitude tuning on B46 or infer a B182 preimage from its
linear heat radius. The next constructive route is an actual genuinely 3D
trajectory optimization for the B160 accumulated-action functional, with
strict dealiasing and resolution/timestep gates. Any numerical contact must
then be enclosed by a full-PDE trajectory tube before promotion.

### Final audit and seal inputs

The first frozen candidate was not promoted. Hostile review found four
load-bearing defects: the critical rescaling had been described as removing
concentration from the whole terminal problem; the frozen-slope time inequality
was reversed; the scalar `p=q` Gaussian-weight witness was killed by NSE
self-interaction; and the evidence verifier did not initially rehash the full
dependency closure. The final proof retains `lambda` in `U_lambda` and the
`2pi lambda` torus, uses both endpoint-slope bounds, supplies an explicit
nonparallel divergence-free Fourier witness, and rehashes all six top-level
artifacts plus all 33 declared dependencies.

The final machine gates were:

```text
focused B183:  19 passed in 111.61s
adjacent suite: 89 passed in 180.36s
Ruff/format:    clean
mypy --strict:  clean
hostile audits: GO / GO / GO
```

The mathematical digest and frozen source/proof/test/summary hashes are

```text
f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8
7c71e771745be9f513f4aede380890d13e73cf30f00a664d94d56f2740bb1e26
32c524045c4fadbe15ea05c1c3bb6b4b0d12829653d32955ee2fc8f6104ac801
5ed89ff6c89e23f2f066db7820f993bfc9d2d61ad73c563fb5abdb4aceaf6d25
b1a88b728dc26c85d22ce204d1136a96ca6daf92542b5fcee9bf34421263ab97
```

B183 is an exact linear-range, contact-gap, invariant-family, and finite-slab
frontier theorem. It proves neither reachability nor nonreachability of B182,
and it proves no continuation, blowup, arbitrary-data regularity, or Clay
result.

## 2026-08-31 -- B184--B187 replace the broad earlier-contact branch by an exact portal

B184 introduced the accumulated kinetic-fuel coordinate

```text
sigma=log(E/E0),
b=nu^3 E'/[gamma E0 E^2(1+sigma)],
kappa=gamma E0[H(t0)-H(t)]/(2nu^4),
Y=log(1+sigma).
```

The energy identity gives `dY/dkappa=b` without division by `E'`. On any arc
with `sigma>=0` and `F<=0`, one has `b<=1` and therefore

```text
log(1+sigma(t1))
 <=gamma E0[H(t0)-H(t1)]/(2nu^4)
 <=gamma(E0/nu^2)^2/2.
```

The exact B182 moment and root enclosures give

```text
E_ref/nu^2
 <6141946279742773657600000000000
  /1531093146204250943738539293717
 <5.
```

This excludes the B182 terminal state as a first nonnegative-gap contact, but
does not exclude an earlier contact.

B185 tested that mechanism on 64 deterministic rank-three low-mode ladders.
Every trajectory immediately decayed: no sampled global contact, no
nonnegative-sigma contact, no return to `E=E_ref`, and no positive-sigma
excursion occurred. B186 then removed the one-amplitude-per-shape confounder
exactly. For each fixed shape it classified the full admissible amplitude ray;
all 64 observational B185 rays remained on a negative strict-boundary branch.
These are bounded numerical screens, not Fourier or PDE theorems.

B187 closes the remaining topological ambiguity for any assumed smooth B182
preimage. Let

```text
t0=max{t in [0,T]:E(t)=E_ref}.
```

Then `t0<T`, `sigma>0` on `(t0,T]`, and the instantaneous cubic barrier gives
`F(t0)<=0`. If equality holds, `(sigma,theta)=(0,1)` is already a portal. If
`F(t0)<0`, take the first later zero `tau`. The B184 calculation applies to
the final arc `[t0,tau]` using only its local signs. Exact inherited bounds
give

```text
E_ref/nu^2<U<1003/250,
pi>157/50,
gamma(E_ref/nu^2)^2/2
 <679056075/2430292804<9/32.
```

The rational exponential bound

```text
exp(x)<=1+x+(x^2/2)/(1-x/3),  0<=x<3,
```

proves `tau<T`, `sigma(tau)<1/3`, and

```text
theta(tau)=(1+sigma(tau))exp(-sigma(tau))
 >64/67>19/20.
```

Thus every assumed smooth B182 preimage must cross a strictly earlier
near-saturation portal. This remains conditional: B187 neither constructs nor
excludes the preimage or portal trajectory.

The final B187 gates passed `10` focused and `25` adjacent tests, with clean
Ruff, formatting, strict mypy, and byte-identical certificate and summary
replays. The frozen mathematical digest is
`c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed`.
An independent frozen-byte hostile audit returned GO.

### Immediate post-B187 correction and next theorem candidate

The first B188 shell-scout design used `rho<4U/3`. That is wrong:
`sigma=log(E/E_ref)`, so `rho/(E_ref/nu^2)=exp(sigma)`, not `1+sigma`.
B187 only gives the exact coarse bound

```text
rho<(67/48)U.
```

The uncorrected B188 packet is rejected and must not be cited or committed.
Its hostile audit also found an unfalsifiable report schema and insufficient
diagnostic reconstruction.

The strongest new analytic candidate is the centered-Laplacian identity. With
`alpha=E/H`, energy cancellation gives

```text
S=<(-Delta-alpha)u,N>,
||(-Delta-alpha)u||_2^2=D-2E^2/H.
```

It vanishes on every single Laplacian shell. If the exact constant-bearing
Agmon proof survives centering, it yields a shape deficit

```text
Lambda^2<=1-(E/H)/x,   x=D/(2E).
```

Together with the corrected portal radius and the ordinary scalar envelope,
this appears to force `x<3`, hence `Lambda^4<4/9`, contradicting the B187
requirement `theta>19/20`. This is not yet promoted here: every vector
constant, sign, normalization, and strict inequality must pass an independent
proof audit and executable exact certificate first.

## 2026-08-31 -- B189 excludes the B182 smooth-preimage branch

The centered-Laplacian candidate survived implementation and hostile review.
With

```text
A=-Delta,
N=-P[(u dot grad)u],
E'=S-nu D,
S=<Au,N>,
alpha=E/H,
```

energy cancellation gives

```text
S=<(A-alpha)u,N>,
||(A-alpha)u||_2^2=D-2E^2/H.
```

The only external analytic input is Lu Lu--Doering's scalar periodic Agmon
estimate with constant `sqrt(2)/pi`, Appendix A (A.7), (A.14), DOI
`10.1512/iumj.2008.57.3716`. The primary bytes are not vendored. The local
proof applies the scalar estimate to the fixed component
`e dot u`, `e=u(x)/|u(x)|`, for each evaluation point. This preserves the
constant for the Euclidean vector norm and avoids a `sqrt(3)` loss. Leray
contraction and the centered norm then give

```text
Lambda^2<=1-(E/H)/x,
Lambda=|S|/[(2^(5/4)/pi)E^(3/4)D^(3/4)],
x=D/(2E).
```

Two exact contradictions were retained.

First, B187 gives `rho<67201/12000<6` and `theta>19/20>0`. The ordinary cubic
barrier gives `x<16rho^2/pi^4<64/9`; Poincare gives
`Lambda^4<3025/4096<19/20`; and direct optimization gives

```text
theta<=sup_(q>0)[4Lambda q^(3/4)-3q]=Lambda^4.
```

Second, positive production alone would give, with
`t=x/(E/H)>1` and `p=EH/nu^4`,

```text
p>(pi^4/16)t^3/(t-1)^2>=27pi^4/64>2187/64.
```

But `E/H>=1` and the portal radius give

```text
p<=rho^2<(67201/12000)^2
 =4515974401/144000000
 <2187/64.
```

Thus no assumed smooth B182 preimage exists. This is a rigorous exclusion of
the specific B182 state/reference forward-range hypothesis, conditional on the
named published Agmon lemma. It is not an arbitrary trajectory theorem and
does not prove continuation, global regularity, blowup, or the Clay claim.

The final B189 packet has mathematical digest
`f9756471f74dd6c24fc19838586a5f0f19b4d43395546a97206a13b53bfc8424`.
Frozen source, proof, research, evidence README, test, certificate, and summary
hashes are

```text
0c3b625b9899ec667c74755951564a5b38eae9911ab115efb023f9bd1cbeb22c
3c591a560b5100e95379a66cf25bb59d2a7311d9b9d4c0d3e0bdb563a9c98275
a31e939e53ec21843e275a6a4bfce4118bbe71b9b2768257d33572a7a170d6e5
58ecf86f19308d895432b5f5fd3602506e8ba5fa1cf0cef8e7df33f6d52463a8
9262aa7d1ac1a0581f8dafb4ed62da871e738752c0409a0acab58f6f931a83c3
34478583a20e517bc3ed1f0fc6087349bdd0a818e8e70ab39e09e9e41d562cfe
241b93f4c88df3b3625d89eb0383b819941ee3e96d890704d55d968692b322f3
```

The B184--B189 adjacent gate passed 36 tests; Ruff, format, strict mypy, fresh
certificate replay, and fresh summary replay were clean. The frozen-byte
hostile review verified all seven hashes, re-derived both contradictions,
checked the unit-to-`2pi` scaling of the Agmon constant, and rejected
coordinated dependency, sign, radius, deficit, and truth-inflation forgeries.

### Next falsifiable gate

The product variable `p=EH/nu^4` exposes a broader statewise envelope and a
classical-type strict small-data continuation threshold. Derive its exact
one-variable optimizer, certify the threshold, and record the high-`p` no-go:
the centered deficit tends back to one under concentration, so this mechanism
cannot by itself close arbitrary data.

## 2026-08-31 -- B188 repaired and retained as bounded reconnaissance

B188's first packet was correctly rejected. It used the false replacement
`exp(sigma)<4/3` for `sigma<1/3` and its refinement schema could not prove that
stored `N=26`/`N=32` values came from the deterministic candidate fields.

The repaired packet uses the exact B187 consequence

```text
rho<(67/48)U.
```

Every refinement now embeds its complete candidate. Strict validation
reconstructs the field and diagnostics and binds the stage, candidate index,
grid, baseline row, all-measurement extrema, and falsification flags. Hostile
tests reject nested diagnostic mutation, coordinated baseline/difference
mutation, flag-only mutation, summary-extremum mutation, and swapping a valid
refinement between candidate rows.

The frozen pilot is exactly a 12-candidate two-shell smoke with 12 `N=26`
refinements and zero `N=32` near-hit rechecks. Its observed maxima were

```text
Lambda_max=0.001143691210856328,
theta_supremum_max=-1.8406261371544361.
```

Neither flag fired. This has no broad negative meaning because there is only
one deterministic phase/helicity draw at each point and no finite-shell
optimization or tail enclosure. B188 is retained as honest numerical
reconnaissance and is not evidence for B189.

Frozen source, test, research, evidence README, and pilot hashes are

```text
266a347884bea66a74f05bfac7ee6bf1345ccc1edd2f80d8d57bf1dba7e3c28f
157512d3d1c51cc6c679ccd7a4bf5c449379cf0ae22d2ee7257ef182b34879d7
91054872fbeec03dc244de24511d00ba140eed6c5731f873ba86dd87a82d0b5a
4308b8e3701f85e4fbf64344f038eef232219e353719b4d69365405c4c2b8314
a1607d428d605b162ff70f8e3bf85adc4dff8c7bef219e71dcdcddfa7b1a7819
```

The focused gate passed 11 tests; Ruff, formatting, and strict mypy were
clean. Fresh serial replay was byte-identical; two workers matched after only
the declared worker count was normalized. A frozen hostile audit returned GO.

## 2026-08-31 -- B190 exact product envelope and strict continuation region

B190 optimizes the B189 centered inequality at fixed

```text
p=EH/nu^4.
```

For nonzero smooth states, define

```text
delta=16pi^4/(81p),
q=[D/(2E)]/[81(E/nu^2)^2/(16pi^4)].
```

The statewise bound is

```text
theta<=Phi_delta(q)=4q^(1/4)sqrt(q-delta)-3q,
q>=delta.
```

Writing `y=1-delta/q`, the unique optimizer is exact:

```text
delta=(y+2)^4(1-y)/(81y^2),
q_*=(y+2)^4/(81y^2),
M=(y+2)^3(3y-2)/(27y^2),
p/pi^4=16y^2/[(y+2)^4(1-y)].
```

The stationary map decreases strictly from infinity to zero. At `y=2/3`,

```text
delta=1024/2187,
p=27pi^4/64,
M=0.
```

Thus `E'<=0` in the exact statewise region
`EH/nu^4<=27pi^4/64`.

The kinetic-energy clock `tau=-(1/2)log(H/H0)` gives

```text
dp/dtau=p(gamma p theta-2).
```

At the optimized envelope,

```text
gamma p M=2(3y-2)/[(y+2)(1-y)],
sign(gamma p M-2)=sign(y^2+4y-4).
```

The root `y0=2(sqrt(2)-1)` satisfies exact quadratic identities giving
`p(y0)=pi^4` and `M(pi^4)=16/27`. Therefore `p<=pi^4` is forward invariant,
and strict initial data `E(0)H(0)<pi^4nu^4` enter the enstrophy no-growth
region in finite `tau`. If a finite maximal physical interval ended first,
bounded `tau` would leave `H` bounded away from zero and
`E=nu^4p/H` bounded, contradicting continuation. The zero datum is already
global. Equality `p(0)=pi^4` is deliberately not claimed.

The high-product limit is equally important. As `p->infinity`, `M(p)->1`,
the optimizing `x` tends to infinity at fixed `alpha`, and the centered loss
tends to one. The scalar comparison coefficient becomes positive above
`p=pi^4` and is asymptotic to `gamma p-2`. This proves that the centered
envelope plus energy identity cannot by itself close unrestricted data. It is
a method no-go, not an NSE saturator or blowup construction.

B190 has mathematical digest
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
were clean. A frozen hostile audit returned GO. The result depends on the
published Lu Lu--Doering Agmon constant, whose primary bytes are not vendored.
It proves a strict small-data continuation class and the limit of this scalar
method, not unrestricted regularity or the Clay theorem.

### Next falsifiable gate

The large-`p` failure is caused by the optimizing dissipation ratio escaping
to infinity. A genuinely new route must add information that survives that
concentration limit: a scale-dependent coherence/depletion law tied to actual
NSE evolution, a nonlocal-in-time constraint that couples concentration to
energy loss, or a certified compactness defect that rules out near-envelope
states along trajectories. Static scalar inequalities in `H,E,D,S` alone are
now exhausted by the exact B190 optimizer.

## 2026-08-31 -- B191 centered incompressibility depletion

B191 adds the missing compatibility between B190's fixed-direction Agmon step
and self-advection. At a velocity maximum split `u=e f+w`, with constant
`e` parallel to the maximum velocity. The mean-zero scalar Agmon premise
applies to both `f` and `w`; incompressibility gives
`partial_e f=-div w` and the Fourier estimate
`||div w||_2<=||grad w||_2`. With normalized orthogonal defects
`r=||grad w||_2^2/||grad u||_2^2` and
`s=||Delta w||_2^2/||Delta u||_2^2`, the direct four-term expansion of
`(u dot grad)u` gives the exact two-parameter upper bound recorded in the
B191 proof.

The elementary rational comparison

```text
d=1-(49/50)^4=485199/6250000,
12d=5822388/6250000 < (49/50)^2
```

proves the uniform non-strict factor `49/50`, strict when `x>alpha`. At
`x=alpha`, the centered vector and `S` vanish, so the correct equality is
`0<=0`, not `0<0`; the endpoint value `theta=-3delta` remains strictly below
the interior optimized envelope. This is scale free, so high-product
concentration cannot restore simultaneous equality in B190's chain. The
resulting generalized envelope has the exact no-growth coefficient
`10546875/23059204` and closed continuation coefficient
`6250000/5764801`, both multiplying `pi^4`.

Unlike B190, the closed endpoint is included: at its boundary the case-split
strict optimized envelope makes `dp/dtau<0`, and local smooth existence enters
the strict region. The high-product scalar comparison remains eventually
positive, so no all-data continuation, regularity, blowup, or Clay conclusion
is claimed. The Agmon source remains an explicit external premise whose bytes
are not vendored; `49/50` is certified but not claimed sharp.

## 2026-08-31 -- B192 centered-transfer identity and localization scout

The scalar-product route is now exact enough to identify its missing
information. With `L=-Delta`, `N=-P[(u dot grad)u]`, and

```text
x=D/(2E),
Q3=<Lu,L^2u>,
T=<L^2u,N>,
V=Q3/D-D/(2E),
C=2T/D-S/E,
```

direct differentiation gives

```text
d(log x)/dt=C-2nu V.
```

The nonnegative variance `V` measures the width of the Stokes spectrum seen
through enstrophy. If every smooth interval satisfied a history inequality of
the form

```text
integral C <=(2-epsilon)nu integral V
              +C0(u0,nu)+(C1/nu) integral E,
```

then the energy identity would bound `x`, hence `E`, and close continuation.
This is only a reduction: no such inequality has been proved. Writing
`h=(L-x)u` and removing the radial component of `N` gives the exact centered
action, but the standard product estimate retains a missing half derivative.

The numerical scout evaluates B182's periodized Gaussian family with strict
`abs(k_i)<N/3` dealiasing, deterministic construction, Leray projection, and
direct nonlinear diagnostic recomputation. The representative refinement is

```text
lambda=1.5, N=32: R_flux=20.25095629548931,
lambda=1.5, N=48: R_flux=20.214614196162895.
```

The final image-radius-one and image-radius-two values are bitwise identical.
At `lambda=2`, the `N=32` to `N=48` change is about three percent. The
checked-in result is therefore a bounded numerical localization screen only.
The B182+B192 gate passed 31 tests with clean Ruff, formatting, and strict
mypy checks. No continuum limit, trajectory, or regularity statement follows.

## 2026-08-31 -- B193 sharpened incompressibility depletion

B193 revisits B191's two-parameter defect problem by exact hand bounds rather
than floating optimization. Put

```text
k=97/100,
d=1-k^4,
e=1-k^2.
```

If the scalar Agmon branch is at least `k`, then `r<=d`. The product defect
satisfies

```text
rs<=r(d-r)/(1-r)<=e^2,
e^2-r(d-r)/(1-r)=(r-e)^2/(1-r).
```

Monotonicity then bounds the advective branch by

```text
2k sqrt(d)+sqrt(e)(k^2+sqrt(d))
  <94626669/97656250<97/100,
```

using rational square-root enclosures whose squares are checked in the
certificate. Thus the B191 contradiction closes with `97/100`. The resulting
thresholds are

```text
EH/nu^4 <= 42187500*pi^4/88529281       (no growth),
EH/nu^4 <= 100000000*pi^4/88529281      (closed continuation).
```

The `x=alpha` endpoint retains B191's separate treatment; replacing the
global non-strict centered bound by a strict one would be false. The adjacent
B191+B193 gate passed 48 tests, static checks, byte replay, and an independent
exact audit. A slightly stronger nearby rational is hand-certifiable but was
not promoted; no sharpness or unrestricted-data claim is made.

## 2026-08-31 -- B194 exact Euclidean centered-transfer no-go

B194 reconstructs B182's polynomial--Gaussian profile independently and uses
exact Gaussian moments to obtain

```text
H =       8013/65536 (pi/2)^(3/2),
E =      87129/65536 (pi/2)^(3/2),
D =    1316919/32768 (pi/2)^(3/2),
Q3=   24430743/32768 (pi/2)^(3/2),
S =         185/7776 (pi/3)^(3/2),
T =           238/243 (pi/3)^(3/2).
```

At the ray amplitude `c_theta=(106670439/47360)(3/2)^(3/2)`,

```text
R_flux=245792366147836/12159142090485
      =20.214614182375...>20>2.
```

For `u_Lambda=nu Lambda c_theta W(Lambda x)`, the normalized ratio
`R_flux/nu` is invariant while `E/(nu^2 V)` is proportional to
`1/Lambda`. Hence every fixed finite `C1>=0` and `0<epsilon<2` fails the
Euclidean pointwise estimate

```text
C <=(2-epsilon)nu V+C1 E/nu
```

at sufficiently large localization. This rules out the simplest static
pointwise absorption behind the B192 history proposal. It does not rule out an
estimate with a history-dependent initial term. The B182+B194 gate passed 38
tests, all static checks, fresh byte replay, and an independent exact hostile
audit. B194 is Euclidean profile algebra only; periodic image tails for
`Q3,T` and all trajectory questions remain open at this checkpoint.

## 2026-08-31 -- B195 exact periodic centered-transfer no-go

B195 closes B194's precise periodization gap. The differentiated Gaussian
inventory needed for the two new moments is

```text
curl(LW): coefficient l1 8444, degree 12,
L^2W:     coefficient l1 61468, degree 13,
W:        coefficient l1 19, degree 9,
curl W:   coefficient l1 146, degree 10.
```

For `Q3`, the quadratic image unfolding uses `curl(LW)` on the two images.
The order-40 bound has Gaussian penalty `exp(-18 Lambda^2 j^2)`, polynomial
degree 24, shell count at most `26j^2`, residual summation power 54, and decay
`Lambda^-56`. For `T`, the proof expands the full three-image product before
fixing one image. Gaussian completion gives penalty
`exp(-12 Lambda^2 j^2)`; total polynomial degree 32 and a `729j^6` pair-shell
bound leave summation power 42 and decay `Lambda^-48`. Both relative tails are
below `1e-100` at `Lambda=10^7` and decrease thereafter. Replacing this
three-image calculation by a same-image nonlinear polynomial would be wrong.

The inherited B182 tails give the same enclosure for `E,D,S`. With
independent one-percent bounds,

```text
A_-=2e_-t_--d_+s_+>0,
B_-=2e_-q_--d_+^2>0,
B_+=2e_+q_+-d_-^2>0,
```

and exact interval arithmetic proves

```text
R_flux/nu
  >25871698395126722996/1631989514019511665
  >15>2
```

for every real `Lambda>=10^7` and every `nu>0`. The ray remainder satisfies
`E_star/(nu^2 V_star)<Kbar/Lambda`, so every fixed finite `C1>=0` and
`0<epsilon<2` fails the pointwise coefficient-`2-epsilon` absorption on all
sufficiently concentrated members.

The first hostile audit returned NO-GO on the executable packet despite the
theorem algebra being sound: `rational_sufficient_concentration` omitted the
outer `max(10^7,...)` and returned an uncertified scale for small `C1`. The
helper was repaired and exact zero, small, and large `C1` regressions were
added. The repaired B182+B194+B195 gate passed 52 tests, Ruff, formatting,
strict mypy, mutation tests, and isolated byte replay. A second independent
derivation returned mathematical and executable GO. Scope remains a static
periodic family only; there is no history, reachability, continuation, blowup,
or Clay conclusion.

## 2026-08-31 -- B196 short-time centered-transfer trajectory scout

B196 advances B192's periodized ray-optimal initial state with `lambda=1.5`,
`N=48`, and `nu=1`. It reuses the B185 Cox--Matthews ETDRK2 update and applies
the strict `abs(k_i)<N/3` mask at every nonlinear evaluation and stage. The
bounded horizon is `5e-4`; a full parabolic time `4/9` would require about
83,000 sequential steps at the initial conservative CFL cap.

The temporal ladder gives

```text
                         dt=5e-6          dt=2.5e-6
R_flux                  29.07842510       29.08310707
C-2nu V               1257.0753401      1257.1035414
integral(C-2nu V)        0.4410103748      0.4410025813
x                       52.86046731       52.85788088
```

The relative final differences are `1.61e-4` for `R_flux`, `2.24e-5` for the
excess, `1.77e-5` for its integral, `1.20e-5` for `E`, and `4.89e-5` for
`x`. The identity defect `log(x_f/x_0)-integral(C-2nu V)` decreases from
`5.47e-5` to `1.36e-5`, consistent with the refinement. Fourier audits remain
near machine precision and mask leakage is zero.

The fine final near-cutoff enstrophy fraction is `0.01313056`, however. That
is too large to infer spatial convergence from the temporal repeat. B196
therefore records the `N=64` gate as absent. The B192+B196 tests, static
checks, and byte replay are clean, but this is a finite discretization only.

The first hostile audit found that a stored intermediate cumulative integral
could be mutated without rejection. The repaired run model reconstructs every
trapezoidal recurrence, `log(x_f/x_0)`, and the final identity residual. A
second audit found that residual reduction was only reported as a
self-consistent boolean; the final model requires strict reduction and rejects
a consistent non-reduction record. The final independent audit returned GO.

## 2026-08-31 -- spectral probability and the exact two-time gate

Define the enstrophy spectral law

```text
p_k=|omega_hat_k|^2/(2E), lambda_k=|k|^2.
```

Then `x` is its mean and `xV` is its variance. With the centered nonlinear
probability current `j_k`, exact mode algebra gives

```text
p_k'=-2nu(lambda_k-x)p_k+j_k,
sum j_k=0,
sum lambda_k j_k=xC,
d(log x)/dt=C-2nu V.
```

Thus

```text
integral_a^b(C-2nu V)dt=log(x(b)/x(a)).
```

The B192 history inequality is therefore necessary and sufficient to the
endpoint budget

```text
log(x(b)/x(a))+epsilon nu integral_a^b V dt
  <= C1[H(a)-H(b)]/(2nu^2).
```

This reformulation also removes two tempting dead ends. Spectral Shannon
entropy changes in both directions on exact two-shell heat shears, and a
one-shell shear has the same entropy at every frequency despite `x=n^2`.
Mellin log-moment curvature is nonnegative but dilation-blind and has no useful
temporal sign. Relative entropy to the heat-evolved law is second order in
short time, whereas centered transfer moves `log x` at first order.

The square-root relative-entropy/Fisher candidate is

```text
I_N=sum j_k^2/p_k,
|C|<=sqrt((V/x)I_N).
```

A selected-episode integral control of `I_N/x` by `E` would be sufficient
after Young's inequality. Critical B194/B195 scaling rules out a uniform
statewise form: `I_N/x` scales like `nu^2 Lambda^2` while `E` scales like
`nu^2 Lambda`. Any viable theorem must therefore select trajectory episodes
independently and exploit history, not impose another universal static
inequality. This is the next falsifiable gate, not a solved continuation
argument.

## 2026-08-31 -- B197/B200 spatial refinement closes the N80 gate

B197 pinned B196's N48-fine ledger and repeated the `t=5e-4` trajectory at
`N=64`. Its timestep and outer-band checks passed, but the N48/N64 comparison
failed the declared five-percent spatial gate on the derivative-weighted
diagnostics: `R_flux` differed by `11.7343%`, excess by `14.8788%`, and the
integral by `7.1049%`. This converted the earlier N48 result from a tempting
trajectory signal into a documented underresolution warning.

B200 then pinned B197 commit `511c541` and pilot digest `bca83543...` and ran
N80 at `dt=1.25e-6` and `6.25e-7`. The refined endpoint is

```text
R_flux                    24.8601850918
C-2nu V                 1548.47825842
integral(C-2nu V)          0.481682820267
E                       74790869.0082
x                         55.0518021753
max edge fraction           0.000411357620
```

The N80 temporal differences are `2.22e-5`, `1.30e-6`, `3.59e-6`,
`8.63e-7`, and `5.18e-6` for `R_flux`, excess, integral, `E`, and `x`.
The exact-log/trapezoid residual falls by a factor `0.249596`, consistent with
second-order temporal convergence. Refined N64/N80 differences are `4.7079%`,
`4.6264%`, `1.4441%`, `0.0220%`, and `0.6929%`; the spatial gate therefore
passes, narrowly on the first two values.

The full B200 byte replay took 527.70 seconds. The adjacent B196/B197 gate and
an independent recomputation of every recurrence, CFL cap, Fourier audit,
edge shell, and comparison returned GO. B200 was checkpointed at `56a99de`.
This establishes one successful finite N64/N80 ladder, not a continuum limit.

## 2026-08-31 -- B198 spectral Fisher action

The spectral law had to be repaired before certification. For raw Fourier
coefficients the correct definitions are

```text
p_k=c_T |omega_k|^2/(2E),
j_k=c_T Re(conj(omega_k) dot curl(N)_k)/E-(S/E)p_k.
```

The first packet omitted `c_T`; a hostile audit rejected it. Schema v2 tests
three non-unit rational volumes and reconstructs the current, probability
normalization, and moment identities. With `I_N=sum j_k^2/p_k`, Cauchy gives
`C^2<=(V/x)I_N`. Optimizing the integrated inequality against viscous
variance proves

```text
Fisher[a,b]=(1/nu) integral I_N/x dt >=8 log(x(b)/x(a))
```

on every upward endpoint change. Consequently finite total Fisher action
bounds `x`, then `E<=H(0)x`, and conditionally continues the strong solution.
The toll is invariant under critical scaling between scaled domains; kinetic
loss alone scales too weakly to pay a fixed-ratio event. B198 was sealed at
`76fb2c3` with mathematical digest `6679fe4a...`. The missing theorem is
all-data finiteness of the action.

## 2026-08-31 -- B199 absolute-helicity no-go and centered-action toll

An exact 3--4--5 2D3C triad produced 19 nonlinear pair-sum candidates and 12
nonzero projected outputs. Discarding outputs outside the original six modes
gave a false centered-action value and was rejected. The complete value is

```text
A_c=33748603978/2179113880625.
```

At `a/nu=60825/2512`, the absolute-helicity derivative is exactly zero while
`(log x)'/nu=50902024032/962027077>0`. Global 2D3C regularity turns this into a
short-time endpoint and total-variation no-go for that positive quadratic
charge. Signed radial helicity moments are also blind on the reflected B195
family.

The surviving modewise estimate is

```text
I_N<=2D A_c=4Ex A_c,
I_N/x<=4E A_c.
```

Combining it with B198 gives `(1/nu) integral E A_c dt>=2 log 2` per upward
doubling. This is a lower toll and cannot exclude infinitely many doublings
without an upper budget. B199 was sealed at `3093822` after exact arithmetic,
an independent N36 Fourier replay, 67 adjacent tests, and hostile GO.

## 2026-08-31 -- B201 exact projective square

Normalize the enstrophy shape by `phi=u/sqrt(2E)` and set
`n=N-Su/(2E)`, `m=Lu-xu`. Direct differentiation and three centered pairings
give

```text
phi_t=(n-nu m)/sqrt(2E),
||phi_t||_H1^2=x(E A_c-nu C+nu^2 V),
E A_c/nu=2(log x)'+||n-2nu m||_H1^2/(nu D).
```

Therefore

```text
J[a,b]=(1/nu) integral E A_c dt
      =2 log(x(b)/x(a))+R[a,b],
R>=0.
```

This is stronger and cleaner than passing through the Fisher inequality.
Finite total `J` is a conditional continuation criterion. An abstract
two-shell reverse-heat shape attains coefficient two but is not an NSE
trajectory. A globally smooth decaying two-shell shear has zero centered
action while its projective speed and variance are both positive; the signed
log endpoint is indispensable.

The first B201 hostile audit found no mathematical error but rejected the
packet because its B198/B199-strength comparison was not dependency-closed.
Schema v2 now defines `p_k,j_k,I_N` and derives `I_N/x<=4E A_c` internally.
Its copied-root test contains only six B201 artifacts plus the summary and
explicitly excludes B198/B199 modules. The second audit returned GO. B201 is
sealed at `04c90a7`, tag `breakthrough-201-projective-square-identity`, with
mathematical digest `84f44cef...`.

## 2026-08-31 -- B202 equality-manifold scout

The dimensionless quotient

```text
rho=C^2/(4E A_c V)
```

is the squared `H1` cosine between `n` and `m`. Projection gives

```text
b*=C/(2V),
min_b ||n-bm||_H1^2/||n||_H1^2=1-rho.
```

For `C>0`, equality is the nonlinear eigenstate
`N=beta(L-E/H)u`. Energy orthogonality forces
`S=beta(D-2E^2/H)>0` in the nondegenerate case. Helicity orthogonality forces
`(Lu,omega)=(E/H)(u,omega)`, which excludes strictly homochiral multishell
states. Thus any genuine saturator must stretch enstrophy and mix curl signs.

A hypothetical uniform `rho<=kappa<1` improves the action toll to
`2 log(q)/kappa`, but no such gap was proved. The bounded strict-dealiased
search found best `rho=0.44710800655332616`, nonlinear-eigen alignment
`0.4474059567490321`, and tuned residual/log-rise `2.473192093824564`, below
the declared `rho>=0.9` gate.

The first audit exposed an unhashed B185 `_phi_arrays` helper inside B202's
B196 replay. The repaired packet has six typed dependencies and copied-root
deletion/mutation tests that fail before reconstruction. Fifteen focused and
29 adjacent tests pass. B202 was checkpointed at `e9728e2`; its numerical
failure to find saturation is not evidence of a universal gap.

## 2026-08-31 -- B203 Euler-invariant Gram gap

Let `b=C/(2V)`, `r=n-bm`, `lambda=E/H`,
`A=D-2E^2/H`, `y=(L-lambda)u`, and use helicity variables

```text
K=(u,omega), M=(Lu,omega), Gamma=M-lambda K,
z=omega-(K/(2H))u.
```

Energy and helicity orthogonality imply the exact constraints

```text
||r||_H1^2=DE A_c(1-rho),
(r,y)=S-bA,
(r,z)=-b Gamma.
```

For the `H^-1` Gram matrix `G` of `(y,z)` and
`v=(S-bA,-b Gamma)`, Hilbert projection gives

```text
DE A_c(1-rho)>=v^T G^+v.
```

The pseudoinverse statement is valid for singular `G` because the actual
constraint vector lies in `Range(G)`. One-coordinate restrictions give
explicit scalar gaps. In particular `S<=0` or `Gamma!=0` implies `rho<1`,
and a strictly homochiral multishell field has `Gamma!=0` by strict covariance
of `|k|` and `|k|^2`.

The mixed-helicity rational witness has `rho=175/303` and
`||r||_H1^2=v^TG^-1v=512/21`; a separate rank-one witness tests the singular
dispatch. Neither is claimed to be an NSE convolution state. B203 passed 15
focused and 41 adjacent tests, copied-root replay, static checks, and an
independent hostile audit. It was sealed at `ab2719a`, tag
`breakthrough-203-euler-invariant-residual-gap`, digest `ad73d1b2...`.

The result is state-dependent. The coefficients can degenerate near excluded
boundaries, so it does not yet provide a uniform angle gap or a cumulative
upper action budget.

## 2026-08-31 -- B204 finite-support equality-interval rigidity

Hand derivation of the next gate is complete. If the B201 residual vanishes
on an open interval, then

```text
N=2nu(L-E/H)u,
u_t=nu(L-2E/H)u.
```

Every Fourier coefficient keeps its direction and evolves with a common
factor times `exp(nu |k|^2 t)`. Grouping the full nonlinear convolution by
these exponential rates shows that finite support on shells `m<M` is
impossible: at a lowest-shell output the equality equation contains a
nonzero coefficient at rate `m+2M`, while every quadratic input rate is at
most `2M`. Hence any finite-support equality interval must be single-shell
with `N=0`.

B204 packages the rate identity for every occupied and absent output. Its
certificate uses a two-shell algebra witness to check the equality reduction
and reverse-heat normalization and a separate rational rate witness with
`m=1`, `M=4`, `2M=8<m+2M=9`, and nonzero right coefficient `-6/5`.
Sixteen focused and 57 B201--B204 adjacent tests, copied-root replay, strict
static checks, and an independent hostile audit returned GO. B204 was sealed
at commit `83c4e7a`, tag
`breakthrough-204-finite-support-equality-interval-rigidity`, with
mathematical digest `7e30039d...`.

The infinite-support escape remains: without a highest shell, nearly opposite
high modes can supply the required high--high-to--low rates. Equality also
forces the shellwise helicity law `h_r=c a_r`, including exact shell balance
when total helicity is zero, but this does not close the tail.

## 2026-08-31 -- B205/B206 infinite-tail frontier

B205 formulates tail-independent prefix equations. For a rate cutoff `Sigma`,
every nonzero input below that rate has shell at most `Sigma-1`, every nonzero
right-side shell is at most `Sigma/2`, and outputs outside the stored prefix
have zero right side. The unknown total energy remains an explicit positive
tail-slack scalar. Hermitian symmetry and transversality are built into the
coordinates; shellwise helicity and a positive outer-shell mass target prevent
silent return to the one-shell solution.

Two design-stage ladders were discarded before evidence freeze. The first
targeted the highest stored shell, which let the optimizer move the tested
mass beyond every visible low-output annulus. The second left the lowest mode
ungauged and collapsed its mass. The hardened packet instead fixes the first
transverse coordinate of `v_(1,0,0)` to one real, searches viscosity, and
targets prefix mass fractions `a_1/A_prefix=0.45` and
`a_2/A_prefix=0.05`.

The frozen deterministic ladder used `Sigma=(5,6)`, four restarts, 18
Levenberg--Marquardt steps, and the declared `1e-7` tolerance. Its best
combined residuals were `4.1924544334709106e-7` and
`5.121699805848787e-6`; the corresponding maximum coefficient residuals were
`6.321805248867444e-6` and `8.984777141628047e-5`. Both cutoffs therefore
failed. The grouped and independent dense ordered-pair paths agree exactly.
Both best candidates reached the lower viscosity boundary `exp(-4)`, with
unresolved tail fractions approximately `0.9925` and `0.8949`. This is a
bounded numerical NO-GO for one gauge, slice, box, and restart budget. It is
not prefix infeasibility and supplies no positive lower bound as `nu/A0`
tends to zero.

The analytic companion starts at a lowest occupied mode `k0`, shell `m`. For
each occupied shell `r>m`, equality requires

```text
sum_{p+q=k0, mu_p+mu_q=m+2r} B_k0(v_p,v_q)
  =-(2nu/A0)(r-m)a_r v_k0.
```

The pairs obey `|2p-k0|^2=m+4r`. Ordered symmetrization removes the high
derivative and bounds each pair by `2sqrt(m)|v_p||v_q|`. Together with the
three-square lattice count, this forces a selected-pair recurrence growing
like `r^(1/2-epsilon)a_r`. Positive exponential moments then bootstrap to

```text
a_r=O_N(r^-N exp(-2 eta r))
```

for every `N`, without sacrificing the exponential weight. A hostile audit
caught one overstatement: the scalar sequence
`exp(-2 eta r-sqrt(r))` satisfies only this terminal decay and shellwise
helicity, not the selected-pair recurrence. It is a boundary for terminal
scalar data, not an equality-interval counterexample. The direct high-output
copy yields no additional decay because its derivative factor and lattice
count cancel the prospective gain.

B206 passed 24 focused and 40 adjacent tests, exact lattice and polarization
reconstruction, copied-root replay, static checks, and independent proof
review. It was sealed at commit `2f45c41`, tag
`breakthrough-206-equality-tail-depletion`, with mathematical digest
`e67b01c8...`. Whether the complete coupled recurrence forces finite support
remains open; this is the falsifiable gate, not a regularity conclusion.

B205 underwent three provenance repairs before checkpointing. The final
packet validates exact restart indexes, iteration accounting, every optimizer
coordinate against its semantic box, the target generator source, ten eager
package dependencies, and B204 theorem bytes. Three independent full byte
replays passed 24 tests in approximately 268, 272, and 270 seconds. A final
review independently enumerated all 180 and 267 rate groups with no missing
or extra equations. The bounded NO-GO is checkpointed at `631b88f`; it has no
theorem tag.

## 2026-08-31 -- B207 first-order shear range obstruction

At the two-shell coordinate shear

```text
v0=(cos z+cos 2z)e1,
lambda0=5/2,
g0=(L-lambda0)v0!=0,
```

the full horizontal average `Pi0` annihilates the complete linearization

```text
DN(v0)h=-P(f partial_x h+h3 f' e1).
```

Thus `g0` is not in the range of `DN(v0)`, and every differentiable solution
curve of `N(v)=beta(L-lambda(v))v` through the shear has `beta'(0)=0`. The
full derivative is not surjective: horizontal-zero `e2` directions leave an
infinite cokernel. Horizontal-frequency conservation also gives a local
quadratic beta bound in the non-horizontal perturbation.

The exact quadratic forcing witness was intentionally retained even though it
is not tangent. It proves `Pi0 N(h)=g0` while an exact nonzero coefficient of
`DN(v0)h` blocks the first-order equation. This prevents a projected-only
calculation from being promoted to a branch.

The first hostile review found a canonical-replay/import-path defect. A later
cross-packet review found that a harmless generator change plus summary
re-sign still passed the production CLI. The final certificate carries the
runtime generator digest and rejects that exact attack. B207 is sealed at
`ec7b179`, tag `breakthrough-207-shear-bifurcation-obstruction-v2`, after 28
focused and 90 adjacent tests. The original `073589a` tag is retained as the
historical pre-hardening checkpoint.

## 2026-08-31 -- B208 quadratic and cubic Taylor rigidity

For `f=cos z+cos 2z`, each streamwise Fourier block of the kernel reduces to

```text
f(W''-kappa^2 W)-f''W=0.
```

The two simple zeros and the double zero at `pi` permit smooth division by
`f`; the weighted energy identity then kills every streamwise-nonzero block.
The remaining kernel is

```text
h=(H(y,z),G(z),0).
```

Its self-interaction is `-G partial_y H e1`, whose full `x,y` average is
zero. Exact Taylor differentiation gives `beta''(0)=0`. At cubic order the
range equation makes `f' k3=-G partial_y H`, and

```text
Pi0 B(h,k)=-partial_z average_y(H k3)e1=0.
```

The cancellation is performed after multiplying by `f'`; no division at its
zeros occurs. Hence `beta'''(0)=0`. The quartic projected equation involving
`N(k)+B(h,ell)` remains open.

The final schema-v2 evidence binds its runtime source without a
source/certificate hash cycle. Twenty-two focused and 85 synchronized
B207--B209 tests pass. B208 is sealed at `e5a9941`, tag
`breakthrough-208-shear-kernel-taylor-obstruction`, mathematical digest
`b1860a38...`.

## 2026-08-31 -- B209 analytic shear-branch rigidity

The finite Taylor ladder suggested an exact invariant argument. In the
`x`-independent 2D3C subspace, write `v=(U,q)`. The planar Euler component is
orthogonal to both `q` and `Lq`. When beta and `q` are nonzero, the two
pairings give zero spectral variance and force `Lq=lambda q`. When `q=0`,
the scalar component is forced onto one shell instead. Only the planar part
is single-shell in the first case.

The planar Stokes spectrum is the set of sums of two squares. Shell three is
absent, so the base quotient `5/2` lies in the maximal open gap `(2,4)`.
There are no `x`-independent nonzero-beta eigenstates in that window.

B209 proves the streamwise-kernel lemma again inside its own packet. For a
Banach-norm analytic branch, order-by-order horizontal-frequency conservation
makes every coefficient `x`-independent; convergence turns the formal result
into an actual one, and beta vanishes pointwise. For a smooth branch the same
induction makes the streamwise remainder flat. Formal planar pairings then
force every beta derivative to vanish, but they do not eliminate a flat
function such as `exp(-1/t^2)`.

Two hostile passes were needed to make the source itself part of production
verification. The final canonical certificate includes the runtime target
digest and rejects coordinated source-plus-summary re-signing. B209 is sealed
at `0df178a`, tag `breakthrough-209-analytic-shear-branch-rigidity`, with 35
focused, 62 adjacent, copied-root, static, and hostile checks. Its next local
gate is a quantitative streamwise inverse estimate; kernel triviality alone
does not control flat high-frequency escape.

## 2026-08-31 -- B210 fixed-finite-mode isolation and frequency escape

The analytic exclusion can be converted into an exact finite-dimensional
theorem without imposing streamwise symmetry. For any fixed finite Hermitian
mode set `K` containing the base support, the complete output set is

```text
J=K union (K+K).
```

Writing `H=(v,v)` and `D=(v,Lv)`, denominator clearing on the strict open set
`H>0` gives

```text
H N_k-beta(H |k|^2-D)v_k=0    for k in K,
H N_k=0                        for nonzero k in (K+K)\K.
```

Retaining the second family is essential: omitting generated modes would
certify only a Galerkin equation. At zero frequency the nonlinear coefficient
vanishes by the divergence form of `(v dot grad)v`; outside `J` every term is
identically zero. In Hermitian divergence-free real coordinates these are
polynomials of degree at most four. The exact base witness uses four input
modes, nine output modes, thirteen real coordinates including beta, and 28
deliberately redundant real equations.

Suppose nonzero-beta roots accumulated at `(v0,0)` for this fixed `K`. Apply
Milnor's real-algebraic curve-selection lemma to the polynomial variety and
the strict semialgebraic component `H>0`, with one fixed sign of beta. The
proof of the lemma supplies a convergent power-series parameterization; the
selected half-branch therefore extends analytically through the endpoint.
Polynomial identities extend to the other side, and the finite Fourier map
is analytic in every Sobolev norm used by B209. B209 then forces beta to
vanish identically, contradicting its fixed strict sign. The cited premise is
John Milnor, *Singular Points of Complex Hypersurfaces*, section 3, Lemma 3.1,
DOI `10.1515/9781400881819-004`.

Therefore every fixed `K` has a positive, possibly very small isolation
radius. A bounded maximum shell would put any finite-support accumulating
sequence inside one common lattice ball, so the maximum active shell of such
a sequence must tend to infinity.

The final hostile audit independently re-derived the Fourier equations,
coordinate ledger, curve-selection application, B209 dependency, and shell
corollary. Thirty-two focused tests, 117 combined B207--B210 tests, nine
explicit forgery/provenance attacks, strict static checks, and both production
and isolated CLI verification passed. B210 is sealed at `c383908`, tag
`breakthrough-210-finite-mode-eigenstate-isolation`, mathematical digest
`0df2093a...`.

This is not a uniform infinite-dimensional neighborhood. It provides neither
a lower bound on high-frequency mass nor an exclusion of infinite-support or
flat smooth branches. No trajectory estimate or global-regularity theorem is
obtained. The next gate is quantitative: relate the isolation radius to the
largest shell, or prove an elliptic/tame tail estimate that prevents a branch
from hiding arbitrarily small mass at arbitrarily high frequencies.

## 2026-09-01 -- B211 exact horizontal gate and inverse no-go

The first attempt to quantify B210 was to close the horizontally averaged
equation. For `v=S+r`, horizontal-wavevector conservation gives exactly

```text
Pi_h N(v)=Pi_h N(r).
```

Pairing with `g0=(L-5/2)v0` gives a local quadratic beta estimate. More is
true along any exact nonzero-beta root sequence converging to the base. After
normalizing the nonhorizontal tails, the full nonhorizontal equation makes
their linearized residual tend to zero. Rellich compactness and B208 identify
every strong lower-norm limit as a kernel field `H(y,z)e1`, whose nonlinearity
vanishes. Returning to the scalar equation proves

```text
beta_j / ||r_j||_X^2 -> 0.
```

This did not close the root problem. Two exact Hermitian high-frequency pairs
were chosen so their four horizontal outputs match the two vertical shear
frequencies. Rational amplitudes solve both the Rayleigh quotient and the
entire horizontal equation while the family converges to `v0`. Complete
ordered-pair enumeration simultaneously finds the nonzero output
`(N,N,-2N)`, proving the family is not a root.

The hoped-for inverse route also fails exactly. Toroidal packets at the double
zero of `f=cos z+cos2z` satisfy an `H^s/H^(s+2)` residual ratio of order
`eps^4`. The linearization also factors through a compact Sobolev embedding,
so injectivity on streamwise-nonzero blocks cannot yield a bounded inverse on
an infinite-dimensional space. B211 was sealed at `6ca1a2e`; the next route
had to estimate the scalar stress directly.

## 2026-09-01 -- B212 numerical selection of the compensated norm

The compensated quotient was assembled blockwise in exact divergence-free
toroidal/poloidal coordinates, with every `n+-1,n+-2` output included. The
finite matrix problem used the arithmetic-geometric scale representation of

```text
sup |c*Rc| / sqrt((c*c)(c*G_s*c)).
```

The `H1` `(xi,eta)=(1,0)` witness continued rising through cutoff 512, while
the `H2` witness flattened. A rank audit caught and repaired a bad relative
eigenvalue tolerance that had mislabeled five positive low-energy directions
as kernel at the largest cutoff. Direct physical reconstruction then matched
the Fourier stress at machine precision. The packet was checkpointed at
`3620a3b` as reconnaissance only; it selected `s>3/2` but proved no bound.

## 2026-09-01 -- B213 compensated stress theorem

The decisive idea was to estimate the quadratic phase current rather than
invert the Rayleigh operator. For each horizontal block, the exact multiplier

```text
p=(g0-3)/f
```

cancels the double zero at `z=pi`. Only the two simple zeros remain. There the
Rayleigh residual has exact zero trace, so a fractional one-dimensional Hardy
estimate controls the meromorphic pairing. The horizontal-frequency factors
from phase current, block energy, and curl inversion cancel, and a separate
one-dimensional argument closes the `xi=0` blocks.

The result is the frequency-uniform theorem

```text
|<Pi_h N(h),g0>| <= C_s ||h||_L2 ||DN(v0)h||_Hs,  s>3/2.
```

Applied to the exact root equations, it gives `|beta|<=C_s delta^3`. Exact
rational multiplier data, source hashes, strict certificate validation, 158
adjacent tests, and an independent mathematical review passed. B213 was
sealed at `87c0e40`, tag
`breakthrough-213-compensated-shear-stress`.

## 2026-09-01 -- B214 uniform supercubic modulus

The first B214 draft incorrectly treated the B213 scalar quadratic form as if
it factored globally through the linearized operator. That graph factor does
not follow when the range is nonclosed. The proof was discarded and rebuilt
around an exact scalar polarization.

Remove the exact B208 kernel from a normalized nonhorizontal perturbation.
Rellich compactness gives a qualitative quotient modulus `omega_s(t)->0`.
The diagonal term is controlled by B213. For the mixed term, extracting the
`xi=0` block first exposes a trace-zero product, and the same critical-root
Hardy mechanism applies directly. The exact root identity becomes

```text
|beta| <= C_s delta^3 (omega_s(C_s delta)+delta^2)=o(delta^3).
```

This is uniform over all exact roots in the shrinking ball, not only roots on
a chosen curve. Double-zero toroidal layers force
`omega_s(t)>=c t^(1/4)` along a sequence, so the generic compactness argument
cannot provide a quartic rate. B214 was sealed at `ebd6aad`, tag
`breakthrough-214-supercubic-stationary-root-modulus`, after a second hostile
review of the repaired proof.

## 2026-09-01 -- B215 logical cubic sharpness and PDE failures

An abstract weighted-sequence polynomial map was built to test the logical
strength of B208, B210, and B213. Its linearization is injective with
nonclosed range. Every fixed smooth branch has flat beta jets, every fixed
finite support has an isolation neighborhood, and a compensated diagonal
estimate holds, yet exact roots escape to high coordinates with cubic-size
beta. The model is not NSE; it proves only that those ingredients do not
logically force quartic control.

Several PDE analogues were retained. A moving shear gives an exact spectral
crossing. A nonconstant beta-zero Euler polynomial family exists. The most
promising high-`y` mixed jet fails its cubic curl equation exactly. A hostile
audit corrected the record: small bounded operator perturbations remain
invertible; the actual obstruction is lack of a uniform inverse as the
nonclosed range is approached. B215 was checkpointed at `8a85f57`.

## 2026-09-01 -- B216 stress-aware quartic gates and packet no-go

The quartic question separated into two precise estimates. The first is a
diagonal stress-square bound `(D)` for the nonkernel component. The second is
a root-compatible mixed estimate `(M)`. Their combination would imply
`beta=O(delta^4)`, but neither has been proved. What is proved is the scalar
weighted Hardy lemma

```text
|integral g0' u v| <= C_s ||f u||_Hs ||f v||_Hs.
```

The standard critical-layer candidates were then tested analytically.
Simple-root, double-root, and mixed packets all have vanishing
stress-to-double-residual ratio `eps^(2s-3)`. The first draft incorrectly
declared the tangent-kernel current zero; the corrected calculation keeps its
Wronskian channel and still obtains decay. The result is a scoped ansatz
no-go, not proof of `(D)` or `(M)`.

## 2026-09-01 -- B217 forced planar identity and incomplete harmonic chain

For the streamwise-zero planar response, simultaneous energy and enstrophy
pairings yield the exact square identity

```text
(Rq,(L-lambda)q)=beta ||(L-lambda)q||_2^2.
```

The planar spectral gap around `lambda=5/2` is explicit. An opposite-
streamwise pair produces the aligned forcing needed to solve this projected
equation, showing that beta times the planar response can genuinely have
quadratic tail size. The same pair fails the streamwise equation. Its minimal
internal correction generates the next planar harmonic; external blocks can
close that one equation, so the initial claim of an internally forced
infinite chain was narrowed. B216 and B217 were checkpointed at `fc90f4d`.

## 2026-09-01 -- B218 opposite-streamwise quartic threat

The B217 forcing pair was optimized with exact phases. For blocks `(1,1)` and
`(-1,1)` sharing an even layer at `z=pi`, complete convolution gives only
the `(0,2)` and `(2,0)` outputs and conjugates. Full Leray projection produces
the rational coefficients

```text
282/275  for the projected scalar stress,
12/275   for the returned eta=2 base-shear residual.
```

The choice `beta=delta^4`, `eps=delta^(1/2)`, and
`mu=delta^((5-s)/2)` makes the stress ledger formally quartic throughout
`3/2<s<=3`. It simultaneously makes the returned `eta=2` equation order
`delta^3`; this is the actual fatal equation. A parity review supplied the
missing extra epsilon in the `eta=4` planar output, changing that channel
from an apparent divergence to a neutral scale. The entire ledger passed an
independent coefficient-level audit.

## 2026-09-01 -- B219 moving-shear no-go and first cascade map

A bounded horizontal shear cannot cancel the B218 seed residual. The two
same-block equations demand `f+delta(U+G)=0` and
`f+delta(U-G)=0`, hence `G=0` and `U=-f/delta`. This is an order-one change
of the base; localizing it makes the relevant Sobolev norm blow up. The best
bounded weighted remainder is strictly positive by

```text
(9/2)(I4-I2^2/I0)>0.
```

The first streamwise leakage can instead be canceled formally by a poloidal
`xi=2` correction. Curl reduction gives the exact scalar equation

```text
f(w''-4w)-f''w=-g'.
```

The local layer inverse loses four powers. Interactions with the seed return
the seed shell and create `xi=3`; self-interaction creates `xi=4`, while the
zero-streamwise self-output is a Leray-killed gradient. The next streamwise
amplitude ratio is `rho=delta^(9/4)`, so that cascade is contracting. The
separate planar `eta=4` correction is only neutral, `nu4<=nu`, and can be
comparable under a low-high Wronskian condition.

Both B219 calculations were independently re-derived before checkpoint
`b40d8c9`. The global periodic inverse, exact cancellation of the returned
`eta=2` residual, and convergence of either infinite cascade remain open.
These records do not construct a stationary root or prove a quartic bound;
they identify the next exact finite-dimensional cancellation problem.

## 2026-09-01 -- B220 eta-two cancellation frontier

Three independent attacks were made on the `12/275` returned fundamental.

The first used an `eta=4` scalar from the exact B208 kernel. For
`q=(Psi'cos2y,2Psi sin2y)` and `U4=K cos4y e1`, trigonometric projection
reduces cancellation to

```text
(Psi^2 K)'=2 f' Psi^2.
```

Local Taylor comparison at `z=pi` forces `K''(pi)=-3`; the amplitude of the
planar response cancels from the equation, so this would be an order-one
change rather than a small correction. Integrating between the two symmetry
zeros gives the cell-moment condition `integral_0^pi f'Psi^2=0`. The
point-layer response converges in `H2` to an explicit sine series with
rational coefficients. Exact product-to-sum arithmetic through mode 80 gives
a half-cell moment above `7/1000`; the analytic tail error is below `10^-5`.
Thus no smooth periodic `K` exists for sufficiently narrow layers. The
attempt would also create `eta=6` and shift seed blocks to `eta=3,5`.

The second and third attacks tested horizontal toroidal compensation. An
arbitrary-profile three-line construction cancels any prescribed real
streamwise `eta=2` profile exactly with `8 alpha gamma=-F`, without adding a
planar `eta=2` force. This disproves any hoped-for sign, phase, Leray, or
reality invariant protecting `12/275`. Exact convolution simultaneously
forces `(2,2)` and `(2,-2)` companions at one half of the canceled target.
One opposite-streamwise pair cannot be planar neutral.

The first hostile audit found a real error in the raw-output interpretation.
For constant `gamma`, the raw `(2,0)` and `(0,4)` terms have only vertical
mode zero and Leray kills them. The documents were narrowed before freeze:
the diagonal half-target outputs are unavoidable; the two self-output
families survive only through nonzero vertical modes. Seed cross-shell claims
were similarly restricted to overlapping profiles.

For one common shrinking profile, fixed-mode efficiency decays like
`rho^(s+1/2)`. Matching the B218 zero mode therefore inflates the `Y` norm.
In the arbitrary-factor common-layer version, state smallness requires
`rho^(2s+4)>=delta`, while the input equations require
`rho^(2-s)<=delta^(1/2)`. These inequalities are incompatible for every
`3/2<s<=3`.

After repairs, three independent audits returned GO. The six proof/research
records were checkpointed at `27f33a8`. The correct conclusion is narrow:
the coefficient is algebraically cancellable, but the minimal kernel and
common-layer toroidal repairs do not close. Distinct vertical profiles,
poloidal compensators, larger support, and infinite chains remain open.

## 2026-09-01 -- B221 weighted division and finite toroidal closure

The first B221 route removed the fixed-bump ansatz entirely. For
`f=cos z+cos2z`, division by `f` loses at most two Sobolev derivatives. The
proof partitions around the two simple zeros and the double zero, applying
fractional Hardy once or twice. For every `s>3/2`,

```text
||u||H^(s-2) <= C_s ||f u||Hs.
```

Interpolation with `H^(s+2)` turns an `O(delta^2)` toroidal input residual
and `O(delta)` state size into `L2` size `O(delta^(1+theta))`,
`theta=(s+2)/4`, below `s=2`; above it, the residual directly controls
`L2`. Cauchy--Schwarz then makes every fixed coefficient of a two-profile
product `o(delta^3)`. Different widths, centers, amplitudes, and noncompact
profiles cannot repair B218 unless their own linearized equations are
actively canceled by other modes.

The second route used convex geometry. The exact raw coefficient of a
nonparallel toroidal pair is a determinant times `J(q-p)g_p g_q`. At a
nonzero vertical frequency Leray cannot kill any nonzero horizontal vector;
at vertical frequency zero it kills the pair exactly for equal horizontal
lengths. Thus the complete exception is equal radius plus a vertically
constant product. A generic exposing functional selects a unique active
outer pair, proving a common nonconstant-profile support cannot close.

The initial record had the wrong scalar reality sign. Since
`e_(-k)=-e_k`, the correct convention is
`g_(-k)=-conjugate(g_k)`. A hostile audit stopped the freeze, the proof and
research record were repaired, and the full pair algebra and counterexamples
were re-audited. Collinear, one-circle constant, and disjoint-support null
packets remain exact boundaries to any universal statement.

The third route classified pure target closure without enumerating a lattice.
For a common nonconstant factor `chi(z)`, any undesired raw horizontal
coefficient survives three-dimensional Leray at some nonzero vertical mode.
Thus projected closure implies a two-dimensional acceleration
`W=G(y)e1`. Incompressibility makes `det(grad U)=0`; rank rigidity on an open
strip and trigonometric analyticity force `U=(u(y),c)`. With no horizontal
zero drift, `c=0` and the target vanishes. If the drift is allowed, it is the
unique algebraic escape.

Three hostile audits returned GO after the reality repair. B221 was
checkpointed at `2f36976`. The exact next loophole is active same-block
closure or a structure outside finite toroidal profiles, not another passive
vertical scaling.

## 2026-09-01 -- B222 horizontal-drift phase and mean obstruction

B221's classification exposed one surprisingly small exact escape: a
horizontal-zero transverse drift can advect an `eta=2` streamwise shear into
a pure target. Tested against the actual B218 fields, this escape fails for
two independent reasons.

In complex eta-two coefficients, the drift output is `-2iGH`, while the base
failure is `-f'Q`. Exact cancellation makes `Q/H` purely imaginary for real
`G`. The scalar stress uses `Re(conjugate(H)Q)`, so the same cancellation
kills the stress density pointwise. This is an exact symplectic phase
obstruction: the drift rotates by ninety degrees, while `282/275` comes from
the aligned component.

Separately, full mean-zero forces the vertically averaged drift to vanish.
Because the B218 `H` is independent of `z`, its drift interaction then has
zero vertical mode. The returned base failure has the explicit nonzero
`12/275` vertical coefficient, so even coefficient-only cancellation is
impossible.

The formal correction would fit the state ledger: its `Y` size is
`delta^2` and its `X` size is `nu`. Exact interactions with the seed and
planar response were retained as a map of the next support. The first audit
caught an inference from an upper bound to a lower-size conclusion in that
non-load-bearing map. The text was repaired to say only that the estimate
does not put the planar term below beta scale. Re-audit returned GO.

B222 was checkpointed at `0eb1f2d`. It is a root-specific phase/mean no-go,
not a stationary root, quartic estimate, trajectory theorem, or regularity
result.

## 2026-09-01 -- B223 full-kernel Wronskian escape

The B222 phase identity extends without change to arbitrary vertical
profiles. For every harmonic,

```text
Re(conjugate(H_m)[f'Q_m+i m G H_m])
=f' Re(conjugate(H_m)Q_m).
```

Thus more same-harmonic channels cancelled only by the same real drift
cannot carry stress. The exact off-diagonal coefficient is instead

```text
C_(p,r)=Q_p H_r'-(r/p)Q_p' H_r.
```

This exposed a real escape. For any real periodic target `F` with nonzero
mean, choose `AB=|mean(F)|`, `theta'=-F/(AB)`,
`H_1=A cos(theta+theta0)`, and `Q_1=B sin(theta+theta0)`. Then

```text
Q_1 H_1'-Q_1' H_1=F
```

exactly. The winding makes the coefficients periodic, and `theta0` can be
chosen to give zero new scalar stress. The construction cancels the complete
real B218 `eta=2` profile while retaining its `282/275` stress channel.

It opens `eta=1`, a horizontal-average range equation, and mixed shells
through `eta=4`. A hostile audit found that only `AB`, not `A=B`, is fixed;
the resulting imbalance keeps the full regularity range live. B223 was
checkpointed at `9ec7e31`, with proof/research hashes

```text
e2a426cf6f099584e0b3afb5b2847bca88b7993663e1429e9c37e35a2fc286e2
2f7bf08dfe4178c4a608e43c93febd43305ec3218c705cffd7b28e1be4dcb2cf
```

It is an algebraic escape, not a root or quartic theorem.

## 2026-09-01 -- B224 unbalanced eta-one/eta-three survivor

For the B218 coefficients `H_2=h`, `Q_2=q` and B223 coefficients
`H_1=U`, `Q_1=W`, exact convolution gives

```text
E_1=f'W+qU'+(1/2)q'U+2hW',
E_3=   qU'-(1/2)q'U-2hW',
E_1+E_3=f'W+2qU'.
```

Compact winding controls both the aligned phase and the `L2` size of `H_1`.
The `X` state ball therefore gives `A<=C delta`, while
`AB asymp delta^3` gives `B>=c delta^2`. In norm, the actual B218 response
makes `||qU'||Y=o(B)`, while `||f'W||L2>=cB`; the uniform error factor is
`delta^((7/2-s)/2)`. Consequently

```text
max(||E_1||Y,||E_3||Y)>=cB>=c delta^2.
```

Cancelling `eta=1` transfers the survivor to `eta=3`. A smooth periodic
counterexample outside the B218 scale cancels both, preventing a universal
algebraic claim. An audit rejected an earlier attempt to invert a tame upper
profile estimate; the final proof uses only the valid `X>=L2` implication.
B224 was checkpointed at `46eb1b6`, with proof/research hashes

```text
b17e092604e74d87b9676ea37ac63e13d6454864f44a0c72a168b64ce3892d76
cfae8390b7bd5c31018997d4bd4f4dc8555d0667cad8df01e7c78b82c81fddb2
```

## 2026-09-01 -- B225 odd-shell flux and critical-root pole

The normalized point-layer response has coefficients

```text
a_n=2n/[(n^2+4)(2n^2+3)]
```

and the exact hyperbolic-sine closed form recorded in the proof. It satisfies
`<f'q_0>=-3/550`. Monotonicity proves `q_0(alpha)>0` and
`q_0'(alpha)<0` at `alpha=acos(1/4)`, a simple root of `f'`. Parity supplies
the exact stress phases `theta0=+-pi/4`, at least one of which has a nonzero
`Wq_0q_0'` trace at one of `+-alpha`.

The first planar `eta=3` compensator is smooth, but it sends equal and
opposite coefficients to `eta=1` and `eta=5`. The general interaction with
the constant `eta=2` kernel is the discrete divergence

```text
T_n=J_(n+2)-J_(n-2),  J_m=(2h/m)Q_m'.
```

At the selected critical root, `Q_3'=4Wq_0q_0'/B^2` is nonzero. Therefore
the sequential base inverse `Q_5=(2h/(3f'))Q_3'` has a simple pole. Fourier
dominated convergence gives `C1` persistence for sufficiently narrow even
layers.

B225 was checkpointed at `fdc3e57`, with proof/research hashes

```text
f7f829e8538c43290cedd5e60989bbfcb3bbf1d247a85519b3d99bc9958da94d
e68674ecf49402152f3e8f9221da37a3ad8119b7ebeb02f44a79217854ee09c0
```

The result blocks only the minimal sequential planar odd chain. Simultaneous
trace cancellation and larger multichannel or infinite closures remain open.
No stationary root, quartic theorem, trajectory, regularity, or Clay
conclusion is claimed.

## 2026-09-01 -- B226 eta-four kernel resonance

The smallest streamwise-kernel alternative to B225 adds an `eta=4`
coefficient `H_4`. For `Q_3=-WR`, exact cancellation of the `eta=5` source
reduces to

```text
W H_4'-4W'H_4=(2h/3)Q_3'.
```

At a simple zero of `W`, the coordinate `w=W` gives the coefficient
recurrence

```text
(n-4)c_n=-(2h/3)(n+1)r_n,
R=sum r_n w^n,  H_4=sum c_n w^n.
```

Smooth local solvability therefore requires `r_4=0`. Failure forces
`-(10h/3)r_4 w^4 log|w|`. The invariant coefficient is

```text
r_4=-(1/(12B^2))[D_W^4(q^2)]_(W=0)
   =-(1/(12B^6))[partial_y^4(q^2)]_(y=0).
```

The logarithm belongs to `H^t` exactly for `t<9/2`. Thus in
`X=H^(s+2)`, nonzero `r_4` blocks the rescue only for `s>=5/2`; the entire
`3/2<s<5/2` range remains open. At `B=1`, floating point-layer evaluation
gives approximately `0.00247860` and `0.000245136` for the two stress phases.
Those numbers are reconnaissance only: no interval sign certificate or
finite-width persistence theorem is claimed. Constant `R` has the exact
smooth solution `H_4=hR/6+C W^4`, so the resonance is profile-dependent.

B226 was checkpointed at `798e45f`, with proof/research hashes

```text
14fa0a331a74febb153f48bbec94de58aaca21795833978ea09fb6b22ef3efce
25ba16e5d6efef6df4536f02ffe9b2a11fd06e2ddd0f28662749965ad379d791
```

The low-`s` logarithmic solution and larger simultaneous systems remain
live. A planar `Q_5` beta term does not regularize the streamwise equation,
while a streamwise `H_5` beta term or other nonlinear `eta=5` sources may
alter it. No root, quartic theorem, branch, trajectory, regularity, or Clay
conclusion follows.

## 2026-09-01 -- B227 certified point-layer resonance and profilewise persistence

B227 converted both B226 point-layer values from floating reconnaissance to
directed rational intervals. For `theta0=+pi/4`, the phase zero lies in

```text
[0.22810110266, 0.22810110267]
```

and

```text
r_4(B=1) in
[0.002478604839379260, 0.002478604855009362].
```

For `theta0=-pi/4`, the corresponding intervals are

```text
x in [0.34872505512, 0.34872505513],
r_4(B=1) in
[0.000245136166646167, 0.000245136167601065].
```

Strict endpoint residual signs and strictly negative derivative intervals
make both zeros unique in their displayed intervals and simple. The exact
scaling `r_4(B)=B^(-6)r_4(1)` preserves both signs for every `B>0`.

The finite-width theorem is deliberately profilewise. For each fixed
admissible even layer density `rho`, the periodic convolution identity gives
local `C4` convergence on the compact root neighborhood. The phase zeros and
the invariant fourth jet continue, so there is an existential
`epsilon0(rho)>0` for which both finite-width resonances stay positive when
`0<epsilon<epsilon0(rho)`. No uniform numerical `epsilon0` over all layer
profiles was proved.

B227 was checkpointed at `4a4ec4f`. It certifies the two B226 traces and
their fixed-profile narrow-width persistence, not another shell equation or
a simultaneous closure.

## 2026-09-01 -- B229 nonzero-beta bootstrap closes only the minimal H4 loophole

The isolated B226 logarithm lies in `H^(s+2)` below `s=5/2`, but an exact
nonzero-beta root is not an arbitrary element of that space. From

```text
N(v)=beta(L-lambda(v))v
```

and `v in H^(s+2)`, `s>3/2`, Sobolev multiplication gives
`N(v) in H^(s+1)`. Periodic ellipticity gains one derivative for `v`, and
iteration makes `v` smooth. This bootstrap is not uniform as `beta->0`.

Combining smoothness with B227's positive `r_4` excludes the minimal
`Q3/H4` eta-five equation for every `s>3/2`: its forced
`-(10h/3)r_4 W^4 log|W|` coefficient cannot be smooth. The statement assumes
there is no streamwise `H5` beta term or other eta-five source. It therefore
does not obstruct a larger multichannel equation.

B229 was checkpointed at `f63295a`. This is an ansatz-scoped exact-root
corollary, not a uniform root gap, trajectory result, or regularity theorem.

## 2026-09-01 -- B228 beta-complete local regularization and affine trace

B228 restored the omitted streamwise `H5` coefficient. With `K=H4`, `J=H5`,
and `D5=-partial_z^2+25-lambda`, the complete scalar eta-five equation is

```text
W K'-4W'K-(2h/3)Q_3'+beta D5 J=0.
```

When `beta!=0` and `lambda<25`, setting `K=0` gives the exact smooth periodic
solve

```text
J=(2h/(3 beta))D5^(-1)Q_3'.
```

It is too expensive. The fixed normalized winding profile gives
`||Q_3'||Hs>=kappa B`; with `h~delta`, `B>=c delta^2`, and
`beta~delta^4`, the direct correction has norm at least `c delta^(-1)`.

The budget-compatible construction cuts off only the singular part of the
`H4` solution. At one simple zero, use the exact normalized coordinate

```text
y=sigma W/B,  sigma=cos(theta(z0)).
```

Then the divided operator is `y partial_y-4`, and

```text
tilde_r_4=(1/4!)partial_y^4 R(0)=B^4 r_4,
c_y=-(10h/3)tilde_r_4
   =(5h q_low^2/(18B^2))partial_y^4(bar(q)^2)(0).
```

Cutting off the full `c_y y^4 log|y|` at
`ell=sqrt(|beta|)` leaves a smooth divided defect of `H^s` size
`C|c_y|ell^(9/2-s)`. Returning to the original eta-five equation supplies
the load-bearing factor `W'=sigma B y'`, so the elliptic correction obeys

```text
||J_ell||H^(s+2)
 <= C B |c_y| |beta|^(-1) ell^(9/2-s).
```

The B218 low fixed-mode amplitude is `q_low~delta^3`. Together with
`B>=c delta^2`, this gives `|c_y|<=C delta^3`; the state bound also gives
`B<=C delta<1`. The resulting safe upper costs are

```text
H4: O(delta^3),                       3/2<s<5/2,
H4: O(delta^3 sqrt(log(1/delta))),    s=5/2,
H4: O(delta^(8-2s)),                  5/2<s<=3,
H5: the corresponding bound with an additional factor B.
```

This exactly solves the scalar equation only on the chosen local chart after
a smooth extension of the localized defect. It does not build one global
periodic `H4` across every zero or solve monodromy.

The first simultaneous system adds the adjacent equations

```text
W K'+4W'K+qJ'+(5/2)q'J=0,
qK'-2q'K+WJ'-5W'J=0.
```

At a simple `W` zero, with `p=W'`, `p2=W''`, `a=q`, `b=q'`, `c2=q''`, the
eta-five equation reduces to the exact necessary trace

```text
(-4p-beta A_K)K+beta(25-lambda-A_J)J=(2h/3)Q_3',
A_K=4(pb-a p2)/a^2,
A_J=[-25p^2+(35/4)b^2-(5/2)a c2]/a^2.
```

For quartic small beta the first coefficient is `-4p+O(beta)`, so the point
traces generically form one affine line. This is not interval solvability.
The source-span compatibility of the eta-three/eta-six first-order flow is
open, together with eta `1,2,4,7,8` and the eta-four beta equation.

B228 was checkpointed at `bdd7218`. The logical sequence is B227's certified
trace, B229's smooth minimal-root boundary, then B228's larger beta-complete
escape. None of the three packets constructs a stationary root, controls a
trajectory, proves a Navier--Stokes regularity theorem, or makes a Clay
claim.

## 2026-09-01 -- B230 exact local source-span incompatibility

B230 replaced numerical fundamental-matrix integration with a finite jet
test. After writing the adjacent `eta=3,6` equations as

```text
A Y'+C Y=0,  Y=(H4,H5)^T,
A=[[S,Q],[Q,S]],
C=[[4S',(5/2)Q'],[-2Q',-5S']],
```

the regular local flow is `Y'=M Y`, `M=-A^(-1)C`. Eliminating `J''` from
the beta-complete `eta=5` equation gives `L0 Y=hF`. Along the flow,
`L_(n+1)=L_n'+L_n M`, so every local simultaneous solution must make the
three rows `(L0,F)`, `(L1,F')`, and `(L2,F'')` linearly dependent.

At

```text
delta=1/100, B=delta^2, q_low=delta^3,
beta=delta^4, lambda=5/2, h!=0,
```

the exact outward-rational source-span determinants are

```text
theta0=+pi/4:
  [-1.115973671809223e26,-1.115973662064855e26]
theta0=-pi/4:
  [-2.593367076796474e27,-2.593367062193080e27].
```

The determinant columns are `(H4,H5,F)`. Restoring physical normalization
multiplies the result by `h B^3`, so changing the sign of `h` changes only
the sign, not incompatibility. Exact interval bounds also keep
`S^2-Q^2<0` across both complete B227 root brackets.

Hence neither B227 phase admits a smooth local `(H4,H5)` solution of all
three displayed equations at the canonical point. Strictness gives an
unspecified open normalized-parameter neighborhood. The determinant uses at
most fourth jets, so B227's local `C4` convergence gives profilewise
persistence for each fixed sufficiently narrow finite-width layer; no
uniform threshold was computed.

B230 was checkpointed at `2b7e5bf`, with mathematical digest
`08a9b184e61e9fba61b58413e3318010a1987a12772a864bfdc79a643d488158`.
This is a local no-go for one two-channel rescue, not a remaining-shell
closure, global periodic result, stationary root, trajectory theorem,
regularity proof, or Clay solution.

## 2026-09-01 -- B231 H3 defeats the two-response annihilator

B230's three-row determinant has the exact differential form

```text
T12 F-T02 F'+T01 F''=D,
Tij=det(Li,Lj).
```

The same left side vanishes for both B230 fundamental responses. This makes
the certified `D!=0` a local two-jet cokernel witness.

The witness does not survive the first new streamwise coefficient. Adding
`P=H3` contributes `beta D3 P` at `eta=3`,
`qP'-(3/2)q'P` at `eta=5`, and `Q3P'-Q3'P` at `eta=6`. With state
`(K,J,J',P,P')`, the derivative matrix for `(K',J'',P'')` is

```text
[[q,0,0],[W,-beta,0],[W,0,-beta]],
```

with determinant `q beta^2`. At both B227 roots `q!=0`; for nonzero beta the
enlarged three-equation system is therefore a regular affine local IVP. It
has a unique smooth local solution for every initial trace.

B231 was checkpointed at `3eaafb9`, with proof/research hashes

```text
52e4a4ef9c78019f61dd80065be040d7fa823e31628c1c851a96435c45666e7c
471c9a4a3e38717177de392e91e50a0e205797bad251dc8d6e7920355a174ba6
```

This is the exact boundary of B230, not a stationary construction. The
`beta^(-1)` coefficients may violate the `X` budget, and `H3` opens
`eta=0,1,2,4`. The next useful gate must include those equations or derive a
finite/infinite-shell dual flux identity; prolonging the old two-response
annihilator cannot work.

## 2026-09-01 -- B232 universal diagonal shell-weight no-go

The full `xi=0` streamwise shell operator is the skew-adjoint transport
`A_q=q dot grad`. Its `(n+p,n)` block is

```text
Q_p partial_z-(n/p)Q_p'.
```

For a self-adjoint diagonal multiplier `W=diag(w_n)`, the transport pairing
vanishes for every finite-shell field only if `[W,A_q]=0`. The corresponding
block is multiplied by `w_(n+p)-w_n`. Since the B225/B228 profile has an
active `p=1` channel, `w_n` must be constant for every `n`.

The constant-weight truncated identity leaves only

```text
Phi_N=Re<P_N H,A_q(I-P_N)H>,
```

and `Phi_N->0` for `H in H^(s+2)`, `s>3/2`. In a homogeneous streamwise
problem this recovers the Rayleigh quotient and nothing stronger. In the
actual source-driven returned block, the external source pairing survives on
the right and is not controlled by B232.

For a variable streamwise pair `H_(+-r)`, the first term that destroys
B225's linear difference flux is exactly

```text
H_r'(Q_(n-r)+Q_(n+r)).
```

The old telescope requires equal shifted weights while this term requires
opposite shifted weights. A linear profile-dependent escape is the full
adjoint PDE `(-A_q+beta D)a=0`; a non-diagonal quadratic escape becomes a
joint transport-diffusion commutant problem.

B232 was checkpointed at `6df83cc`, with proof/research hashes

```text
c40352c983e7f1e08d087e0f14fcf93a4a705291f3ef4fddeabd639d6476fa33
01111eff1fdef2ac5930e37cdee2ea977f48f98adab43e9a67160e2ec1085443
```

A parallel complete `eta=0,1,2,4` finite-shell enumeration was stopped
without a certified packet and contributes no claim. B232 is a scoped no-go
for universal shell weights, not a root or regularity theorem.

## 2026-09-01 -- B233 exact periodic-adjoint Feshbach reduction

B233 replaced the open infinite shell adjoint by an exact finite-core theorem.
For

```text
L_beta=-A_q+beta(-Delta-5/2)
```

on mean-zero periodic `L2`, project onto the eight signed modes with Laplace
eigenvalues one and two. The complementary spectrum begins at four. Since
transport remains skew after compression,

```text
Re<u,Q L_beta Q u> >= (3 beta/2)||u||2,
||(Q L_beta Q)^-1|| <= 2/(3 beta).
```

Writing

```text
M=P L_beta P,
K=Q A_q P,
B=Q L_beta Q,
```

gives the exact eight-dimensional core

```text
F=M+K*B^-1K.
```

The full kernel and `ker F` are isomorphic. Full invertibility is equivalent
to invertibility of `F`. For a finite-rank response `Y_N`, the full residual
and approximate core

```text
E_N=K-BY_N,
F_N=M+K*Y_N
```

satisfy

```text
||F-F_N|| <= ||K|| ||E_N||/(beta*(3/2)).
```

This supplies a finite, falsifiable interval gate without discarding the
infinite tail.

The first hostile mathematical review caught a false unconditional wording of
Fredholm orthogonality in the certificate; it is now correctly conditional on
forward solvability. The implementation test now checks the full exact complex
Fourier coefficient and conjugate reverse. The certificate review then found
that a digest-valid zero scaling could pass the power relations and that the
real/smooth/periodic/reflection hypotheses were not all frozen. The canonical
validator now requires `delta=1/100`, rejects zero, and the operator ledger
records every required hypothesis. Both independent rereviews returned `GO`.

The final mathematical digest is

```text
e74d797a5726f39e584e6167a7178cb1015a9ee9c796142faed450d559b09957.
```

The implementation and test gates passed with 14 focused checks, then the
adjacent B227/B230/B233 regression passed. Repository-wide post-change Python
and Pydantic scans had zero B233 findings and no increase in their pre-existing
global finding counts.

The current point-layer data cannot decide the finite core: B227 gives only a
profilewise existential narrow-width theorem and local `C4` convergence, not
one explicit smooth layer or global Fourier tails. A finite matrix at this
stage would be reconnaissance only. The next attempt replaces the arbitrary
bump by a periodic heat-kernel density, whose exact multiplier is
`exp(-t n^2)`. It must first preserve the phase roots at an explicit rational
`t`, then expose a stable signed Feshbach margin before any interval packet is
attempted.

B233 proves no current adjoint kernel result, source incompatibility, planar
closure, stationary root, trajectory control, Navier--Stokes regularity, or
Clay solution.

## 2026-09-01 -- B234 explicit heat-layer adjoint reconnaissance

B234 instantiates B233's abstract periodic profile with

```text
q_t(x)=sum_(n>=1) a_n exp(-t n^2) sin(nx),
a_n=2n/[(n^2+4)(2n^2+3)],
t=1/100.
```

The exact winding mass is

```text
M_t=exp(-4t)/22-exp(-t)/25>0,
```

with the elementary proof `exp(3/100)<100/97<25/22`. The profile is entire,
odd, and real, and analytic-strip contour shifting supplies explicit
exponential coefficient majorants for its three planar components.

The heat kernel is periodic and positive rather than compactly supported. A
first-multiplier inequality separates it from the B218 compact layer at
`epsilon=1/10`, so B227's compact-layer theorem is not transferred to this
profile.

Three complete binary64 ladders were persisted. Vertical-grid doubling is
stable below `1.2e-13`, but simultaneous rectangle enlargement produces the
cutoff-unstable Feshbach sequence

```text
3.885e-10, 6.190e-8, 4.994e-9, 8.986e-8,
2.697e-9, 5.284e-8, 1.226e-9.
```

For the actual smallest right singular vectors, the late odd-rectangle
boundary fractions fall from `0.105917` to `0.0270417` to `0.00926405`.
This is not a kernel theorem: `(3,16)` breaks monotonicity of the full odd
sequence, `Ny` and `Nz` were changed together, and boundary energy is not the
full exterior residual.

Independent hostile reviews caught both interpretive and executable evidence
defects. The final packet distinguishes aggregate and candidate response
metrics, directly tests both Fourier-shift signs, freezes exact low-mode order,
checks an independent negative Schur complement, and fully replays the
initial, extended, and deep JSON reports. Both rereviews returned `GO`.

Final artifact hashes are recorded in `research/b234-hostile-review.md`.
Thirteen focused tests passed in 215.13 seconds. Ruff, formatting, strict mypy,
`git diff --check`, and both repository scanners found no B234 issue. The
repository-wide scanner counts remain pre-existing: 844 Python findings and
198 Pydantic review findings, with zero B234 locations.

B235 must separate cutoff directions, decompose the candidate by exact
reflection symmetry, and evaluate its first-omitted-shell plus analytic tail
residual against B233's directed defect inequality. B234 proves no adjoint
kernel, source incompatibility, planar closure, stationary root, trajectory,
Navier--Stokes regularity, or Clay solution.

## 2026-09-01 -- B235 separated near-null exterior residual

B235 derives and executes the missing full-residual identity. With

```text
Z_N=(R_N L R_N)^(-1)R_N L P,
u_N=x_N-Z_N x_N,
```

the finite high residual cancels. The full residual is the orthogonal sum of
the low Feshbach residual, numerical high solve defect, and the exterior
action. Horizontal bandwidth three makes every omitted horizontal output
finite; only the vertical tail remains infinite.

The exact reflection split selects the odd block at `Ny=5,7,9` and the even
block at `Ny=6,8`. At fixed `Nz=64`, the normalized FFT-resolved totals are

```text
3.2722769365e-4,
2.5443854973e-4,
2.6013200543e-4,
2.5533836244e-4,
2.1291133888e-4.
```

At fixed `Ny=9`, the `Nz=32,...,64` sequence decreases only from
`2.3238278131e-4` to `2.1291133888e-4`, approaching a horizontal-residual
plateau. Exterior/interior ratios span `4.80e3` through `2.07e5`. The small
finite Feshbach singular values are not full-operator residuals at these
cutoffs.

The odd horizontal subsequence still decreases from `3.272e-4` to `2.601e-4`
to `2.129e-4`. B235 therefore does not prove a residual floor or a vanishing
sequence. It selects only `Ny=11,13` as the next scout.

The report now includes the factor omitted in the first numerical prose.
The FFT-resolved cross norm is `3.1861e-3`. At `(9,64)`, its product with the
graph exterior norm and division by `beta*(3/2)` gives `4.0324e3`, exceeding
the finite margin by `3.29e12`. The direct B233 invertibility route is not
numerically plausible on the tested cutoffs.

The exact proof interface received immediate mathematical `GO`. Numerical and
implementation reviews forced fail-closed repairs to the order-of-magnitude
claim, artifact language, missing `||K||`, design promises, validator typing,
and coefficient-census reconstruction. Both final rereviews returned `GO`.

The persisted report is about 3 MiB and 99,000 lines, with phase-canonical low
and high coefficients. Ten focused tests passed in root and independent
replays. Ruff, formatting, strict mypy, `git diff --check`, and both repository
scanners report zero B235 findings. Artifact hashes are in
`research/b235-hostile-review.md`.

The FFT grid is not an outward infinite-tail enclosure. B235 proves no
invertibility, kernel, source incompatibility, stationary root, trajectory,
Navier--Stokes regularity, or Clay solution.

## 2026-09-01 -- B236 odd horizontal extension

B236 extends the odd fixed-`Nz=64` sequence from `Ny=9` to `Ny=11,13`. The
largest matrix is assembled once and the smaller rows are principal
compressions. The normalized 4096-grid total residuals are

```text
2.1291133888e-4,
1.7962486693e-4,
1.5591218773e-4,
```

with successive ratios `0.8436604` and `0.8679878`. Direct reconstruction from
the persisted phase-canonical low coefficients gives absolute overlaps
`0.9999195860`, `0.9999973532`, and nonadjacent `0.9999080089`. All rows select
the odd reflection block. The candidate direction is therefore coherent over
the tested cutoffs.

The horizontal residual falls from `2.0847e-4` to `1.4857e-4`, but the vertical
collar remains near `4e-5` and rises slightly by `Ny=13`. The finite Feshbach
singular value worsens from `1.2262e-9` to `8.5339e-9` even though the full
residual improves. Every row remains exterior dominated, and B233's direct
invertibility proxy remains at least eleven orders above the finite margin.

The `(9,64)` row exactly reproduces B235. Two independent hostile reviews
returned final `GO`; one wording defect was repaired, and the completed run
was added to the findings. Four focused B236 tests and the 14-test adjacent
B235+B236 suite pass. Ruff, formatting, strict mypy, `git diff --check`, and
both deterministic scanners are clean on B236.

The report is about 1.7 MiB and 53,688 lines, including every low and high
candidate coefficient. Artifact hashes are in `research/b236-hostile-review.md`.

B236 passes only the gate for an 8192-point vertical-grid replay at the same
three cutoffs. It has no outward infinite-tail enclosure and proves no adjoint
kernel, source incompatibility, stationary root, trajectory, Navier--Stokes
regularity, or Clay solution.

## 2026-09-01 -- B237 vertical-grid doubling replay

B237 keeps `Ny=9,11,13` and `Nz=64` fixed while doubling the vertical FFT grid
from 4096 to 8192. Its pass thresholds were frozen at `1e-8` before the run.
The replay changes total residuals by at most `3.67e-13` relatively and
vertical residuals by at most `4.19e-12`. Low/high candidate overlaps remain
within `1.12e-15` of one, with every reflection block still odd.

The exact newly represented signed frequencies are

```text
{-4096,...,-2049} union {2048,...,4095}.
```

Direct residual sums on that 4,096-mode set carry only `6.78e-25` through
`7.60e-25` of total residual energy. Profile coefficients on `|j|<=128` agree
within `6.25e-16`, and the 8192 Nyquist-edge fractions remain below `1.9e-26`.

The implementation preserves B235's strict 4096 Pydantic contract. One
read-only protocol generalizes only the residual-kernel annotations; B235 and
B236 reports remain byte-replay stable. B237 embeds the validated baseline and
complete replay rows in a 3.5 MiB, 107,426-line digest-bearing artifact.

Two hostile reviews returned final `GO`. They required adding the completed
run to the findings and correcting one four-orders versus three-orders prose
error; no numerical result changed. Six B237 tests and 20 adjacent B235--B237
tests pass. Ruff, formatting, strict mypy, diff checks, and both scanners are
clean on B237. Artifact hashes are in `research/b237-hostile-review.md`.

Grid stability is not an outward infinite-tail estimate. B237 authorizes only
a separated `Nz` scout at `Ny=13`, followed conditionally by an analytic
profile-tail enclosure. It proves no adjoint kernel, source incompatibility,
stationary root, trajectory, Navier--Stokes regularity, or Clay solution.

## 2026-09-01 -- B238 separated vertical-cutoff replay

B238 fixes `Ny=13`, grid 8192, and computes `Nz=64,80,96,112,128` from one
maximum assembly. The vertical exterior residual falls monotonically from
`4.729441e-5` to `1.363738e-5`, a ratio of `0.288351`. Low, common-high, and
nested full candidates remain coherent; new vertical shells contain at most
`1.10e-5` of candidate energy.

The horizontal residual rises from `1.485660e-4` to `1.551791e-4`. Total
residual reaches `1.540136e-4` at `Nz=112`, then rebounds to `1.557772e-4`.
The final total ratio `0.999134` passes the predeclared gate only narrowly.
B238 therefore validates the vertical response but not a one-direction total
limit.

The largest matrix has dimension 6,938 and about 734 MiB of complex entries.
The implementation assembles it once, slices four smaller rows, and reuses the
maximum matrix directly. The first row is bound to canonical B237 by frozen
payload and row digests.

Hostile review forced four repairs: canonical row binding against co-tampering,
finite-binary64 wording, removal of an unpersisted tail estimate, and explicit
one-assembly/four-slice call-count coverage. Both final reviews returned `GO`.
Six B238 tests and 26 adjacent B235--B238 tests pass; Ruff, formatting, strict
mypy, diff checks, and both scanners are clean. Artifact hashes are in
`research/b238-hostile-review.md`.

The next finite scout increases `Ny` at fixed `Nz=128`. In parallel, an
outward analytic profile-tail certificate can use B234's strip majorants, with
direct Gaussian coefficients only for `Q2`. B238 proves no joint residual
limit, adjoint kernel, source incompatibility, stationary root, trajectory,
Navier--Stokes regularity, or Clay solution.

## 2026-09-01 -- B239 exact analytic vertical tail

B239 converts B234's analytic-strip profile bounds into a standalone exact
rational theorem. For every vector supported in `|n|<=13, |m|<=128`, the
infinite analytic action outside the signed grid `[-4096,4095]` is below
`1e-152`. The positive and negative omitted shifts start at 3968 and 3969;
the one-frequency asymmetry is retained.

The proof uses only elementary rational caps: `M_t>1/250`, `Q_rho<1/4`,
`F_rho<31/10`, `C_rho<20`, and `exp(-1/10)<10/11`. A hostile audit confirmed
the transport multiplier, outer factor two, signed complement, source
binding, and co-tampering rejection.

The theorem concerns the infinite analytic operator outside the grid. It does
not compare the retained analytic coefficients with B238's sampled 96-term
binary64 DFT and cannot be added directly to the finite reported residual.

## 2026-09-01 -- B240 fixed-Nz horizontal extension

B240 holds `Nz=128` and extends the coherent odd branch through
`Ny=(13,15,17)`. The normalized totals fall from `1.5577719246e-4` through
`1.3689438486e-4` to `1.2210010015e-4`. The final horizontal and total ratios
are 0.776741 and 0.783812, while the vertical ratio rises to 1.429398. This is
component exchange, not uniform convergence.

The maximum matrix is assembled once and the two smaller rows are principal
compressions. The sealed report SHA is
`1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc`.
B239's exact outside-grid theorem remains below `1e-152` at `Ny=17`.

## 2026-09-01 -- B241 fixed-Ny vertical-extension falsifier

B241 holds `Ny=17` and uses the equal-step schedule
`Nz=(128,160,192,224)`. Every row passes the branch-reliability gate, but the
normalized totals are

~~~text
1.2210010015e-4
1.2078146190e-4
1.1932236240e-4
1.2036224270e-4
~~~

The final step rebounds by 0.8715%, and the endpoint ratio 0.985767 misses the
frozen 0.98 gate. The schedule-dependent reversal ends alternating finite
rectangles as positive evidence absent an envelope or compactness theorem.

B239's support-aware geometry was generalized at `Nz=224`: the omitted shifts
start at 3872/3873 and the exact outside-grid action remains below `1e-148`.
The retained-grid analytic-to-sampled bridge remained the next proof target.

## 2026-09-01 -- B242 directed retained-grid operator enclosure

B242 proves, uniformly for inputs supported in `|n|<=17, |m|<=224`,

~~~text
directed coefficient term       4.297597213539492e-12
heat-truncation outward bound   3e-41
wrapped-alias outward bound     3e-148
beta-rounding outward bound     2e-20
total outward bound             4.297597233539493e-12
~~~

The exact algebraic comparison operator treats B234's binary64 profile
coefficients and `beta` as exact dyadics. B227 rational transcendental
enclosures, signed integer intervals at scale `1e30`, a directed root
recurrence, and 13 outward normalized FFT stages avoid every NumPy
transcendental and FFT accuracy assumption.

Hostile review caught two material development defects before sealing. First,
cyclic derivative aliasing must compare `r*q_hat(r)` with
`wrap(r)*D_wrap(r)` and include an 8192 correction outside the signed grid.
Second, the declared linear-convolution proof has 8,640 physical shifts but
only 8,192 cyclic representatives; the final moments count all 448 reused
edge representatives. A packaging replay also forced huge exact fractions
into digest-plus-rational-outward-bound form instead of unparseable JSON
integers.

The final payload and report hashes are
`2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5`
and `ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7`.
Ten focused tests and the 36-test adjacent suite pass. Repository Ruff,
strict mypy, focused formatting, both deterministic scanners, and the diff
gate are clean for B242. Both independent final hostile rereviews return
`GO`.

B242's exact algebraic operator is not the B241 binary matrix assembly or FFT
action. A directed candidate action and norm replay remains necessary before
claiming one full analytic finite-candidate residual. No cofinal sequence,
kernel, source obstruction, stationary root, trajectory estimate,
Navier--Stokes regularity, or Clay solution follows.

## 2026-09-01 -- B243 directed full residual for one exact candidate

B243 replays the unique sealed B241 `(Ny,Nz)=(17,224)` candidate with every
binary64 field treated as an exact dyadic. Its exact squared norm is persisted
as a rational; integer square-root bracketing gives

~~~text
1.071061433440496667163143
1.071061433440496667163144.
~~~

The exact algebraic cyclic action is enclosed with scale-`1e30` fixed-point
rectangles, B227/B242 directed roots, 76 unnormalized inverse transforms, and
41 normalized forward transforms. All 335,872 output rectangles enter the
digest. The mean is projected explicitly. The normalized cyclic interval is

~~~text
1.20362242704953528549e-4
1.20362242704953530268e-4,
~~~

with width `1.719e-21`. Exact squared-energy partitions cover interior,
horizontal exterior, vertical exterior, three outgoing shells, and the
Nyquist edge.

B242's retained analytic-to-cyclic error and B239's orthogonal outside-grid
tail give the full infinite-profile interval

~~~text
1.2036223840735629500950779166e-4
1.20362247002550763808e-4.
~~~

The exact dyadic candidate is therefore not an adjoint-kernel vector.
Development review forced exact rational square roots, unique final-row and
candidate bindings, complete action hashing, and repair of a chained tail
comparison before sealing.

The canonical payload and report hashes are
`c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8`
and `f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9`.
Nine focused and 45 adjacent tests pass. Repository static, typing, scanner,
and diff gates are clean for B243. Two independent production reviews return
final `GO`; the last required outward decimal and exact-dyadic-input wording
repairs before exact-byte approval. Details are in the B243 findings and
hostile review.

This closes only one vector. There is no uniform singular-value lower bound,
kernel-absence theorem, cofinal sequence, stationary root, trajectory bound,
Navier--Stokes regularity result, or Clay solution.

## 2026-09-01 -- B244 primal-dual Schur theorem and finite no-go

B244 derives the exact correction

~~~text
F_pd = M + K^* Y_hat + W_hat^* R
F - F_pd = R_dagger^* B^-1 R,
~~~

where `R=K-B Y_hat` and `R_dagger=K-B^* W_hat`. The adjoint solve and
conjugate-linear-first pairing are essential. B233's high coercivity gives the
global residual product bound.

A second exact energy argument preserves the full diffusion weight:

~~~text
||F-F_pd||
<= beta^-1 ||D_Q^-1/2 R_dagger|| ||D_Q^-1/2 R||.
~~~

No commutation between `D_Q` and `B` is assumed.

At B241's sealed `(17,224)` support, the full primal/dual binary64 preflight
stacks retained and padded exterior rows. Its sampled norms are `0.00536747`
and `0.00539114`. Their unweighted product gives a sampled-model proxy of
`1929.1183`. Weighted sampled norms `8.61528e-5` and `8.60418e-5` lower the
proxy to `0.7412742`, but the sampled finite Schur margin is only
`1.89025053e-8`, a ratio of 39,215,659. The profile, actions, SVDs, and margin
are nondirected binary64 values. These products are not bounds in either
direction for the analytic theorem quantities; they only reject the current
numerical preflight.

Interior solve residuals near `1.5e-15` would give a false pass if the padded
exterior action were omitted. The canonical verdict is
`PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED`. Payload/report hashes are
`2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd`
and `95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1`.

An ephemeral directional `(21,224)` development scout lowered the weighted
proxy near `0.40548` but did not retain a parameterized runner or artifact.
One hostile reviewer independently reproduced it. It remains an unsealed note,
not canonical evidence. The sealed `(17,224)` result already shows horizontal
weighted leakage dominates, so the next implementation target is a structured
horizontal solve rather than another dense rectangle.

B244's operator identities are exact; its current profile values are binary64
reconnaissance. It decides no kernel, external source compatibility,
stationary root, trajectory, Navier--Stokes regularity statement, or Clay
solution.

Hostile review rejected the first two schemas. The repairs made
`Z_N=-Y_hat_N` explicit, constructed theorem-oriented primal residuals,
stacked retained and exterior rows, added the external-source truth boundary,
and removed every claim that the nondirected sampled values bound the analytic
theorem quantities. Schema v3 freezes
`sampled_model_proxy_used_as_analytic_bound=false`. The final B233--B244 gate
passes 106 tests, repository Ruff and strict mypy pass, both scanners have zero
B244 findings, and two independent exact-byte rereviews return `GO`.

## 2026-09-01 -- B245 centered block-LDU continuation

B245 begins with a computational obstacle and ends with a negative mechanism
result. The B244 dense high solve scales quadratically in memory and blocked
further horizontal continuation. A direct FFT matrix-free GMRES action matched
the dense operator to `4.78e-16` on a small sentinel, but 500 scaled GMRES
steps left relative residual `0.0341`. A vertical-core preconditioner made the
iteration worse. Those failed routes are not promoted.

The useful structure was already present in the operator: B234 transport shifts
horizontal frequency only by `+/-1,+/-2,+/-3`. Centered triples

~~~text
I_j = {3j-1,3j,3j+1} intersect [-Ny,Ny]
~~~

make the high compression exactly block tridiagonal. The origin and eight B233
low modes form the complete central `3 by 3` square, so the canonical central
block has dimension `3*449-9=1338`. At Ny=17 the exact block census is 13
blocks summing to 15,706.

An exact leading-compression argument proves every block Schur pivot retains
the `3 beta / 2` accretivity floor. Therefore block LDU exists without a
global pivot in exact arithmetic, every pivot inverse is bounded by
`2/(3 beta)`, and the same factors solve `B_N` and `B_N^*` with different
triangular order.

The first scratch implementation exposed two reproducibility defects. Python's
safe-path setting hid the adjacent `/tmp` module, and row splitting returned
views that overwrote the right-hand side during forward elimination. After
copying the row blocks, direct elimination still had `1e-8` residual on the
small case because intermediate floating Schur blocks amplify roundoff. One
residual-correction step reduced the error near `4e-13`; the permanent method
uses two steps and evaluates residuals against the original blocks.

The permanent small dense sentinel has zero observed assembly defect for the
retained block, `low_low`, `low_high`, and `high_low`. Cross blocks are
extracted independently rather than manufactured from skew symmetry. The
centered Ny=17 result reproduces B244's margin within `2.5e-21` and its full
sampled exterior proxies.

The fixed-Nz continuation gives

~~~text
Ny     margin             weighted proxy       proxy/margin
17     1.8902505300e-8    0.7412742053         39,215,659
33     4.9759564650e-8    0.04969062439        998,615
65     7.5241604129e-8    0.008965702177       119,159
129    7.5656317760e-8    0.003641088653       48,127
~~~

The last primal and dual common-support response changes are `0.04836` and
`0.04856`, so no infinite-cutoff convergence claim is made. Across these four
rows, as the dominant horizontal boundary is removed, the corrected finite
margin rises and plateaus rather than moving toward zero. Behavior beyond
Ny=129 is not decided. The stable verdict is
`TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING`.

At Ny=129, primal weighted horizontal and vertical exterior norms are
`7.4777e-7` and `5.9499e-6`; the dual values are `7.5325e-7` and `6.0437e-6`.
The next falsifiable axis is vertical continuation with a grid-doubling
sentinel. More horizontal brute force is not justified.

Both independent production reviewers approved the block mathematics and
numerical signs but returned `NO-GO` on schema v1. They found a categorical
finite-route overclaim, missing direct B233/B235/B241 dependency identities,
coherent numerical cotampering, an unconstrained overlap, and a missing dual
common-support change. Stable v2 repairs all five: its finite-schedule verdict
is narrow, all direct sources are sealed, numerical evidence has an independent
frozen digest, overlaps lie in `[0,1]`, and primal/dual response changes are
separate.

The stable-v2 build used 16,852,548 KiB peak RSS and 80.86 seconds wall time
with no swap. Nine repaired focused tests pass in 76.51 seconds with
16,884,212 KiB peak RSS. The repaired B233--B245 chain passes 115 tests in
438.71 seconds with 19,552,384 KiB peak RSS and zero process swaps. Source,
numerical, payload, and report hashes are
`cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85`,
`5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126`,
`df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af`,
and `4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a`.

B245 proves an exact finite factorization theorem and records one sampled-model
finite schedule. Its numerical values are nondirected binary64. It proves no
analytic residual enclosure, directed singular margin, infinite-cutoff limit,
adjoint kernel, source compatibility, stationary solution, trajectory bound,
Navier--Stokes regularity, or Clay solution.

## 2026-09-01 -- B246 energy-normalized compact Galerkin pivot

The first B246 action tested the vertical direction only as disposable resource
reconnaissance. At fixed Ny=129 the old `/tmp` block-Thomas scout produced

~~~text
Nz=288  dim=149434  margin=7.5135875850e-8  weighted proxy=2.1683394564e-3
Nz=320  dim=166010  margin=7.6427008795e-8  weighted proxy=1.4120747471e-3
Nz=384  dim=199162  margin=7.6362197038e-8  weighted proxy=1.3860530088e-3
~~~

with wall/RSS measurements `75.69 s / 26,006,340 KiB`,
`92.17 s / 31,650,024 KiB`, and `141.85 s / 44,723,436 KiB`; every process
reported zero swap. At Nz=384 the weighted primal horizontal/vertical norms
were `6.6044e-7` and `3.6996e-6`, and the dual values were `6.6725e-7` and
`3.6784e-6`. The proxy-to-margin ratio remained about 18,151.

These rows are not B246 evidence. Hostile resource review found that the old
scout uses an uncentered grouping, manufactures the dual right side and
`low_high` from `high_low`, imports another `/tmp` module, omits grid doubling
and response comparisons, and emits no typed artifact. It is a timing/sign
probe only.

The deeper pivot is exact. Put

~~~text
T = D_Q^(-1/2) Q A_q Q D_Q^(-1/2).
~~~

Smooth divergence-free transport makes `T` compact and skew-adjoint. For any
finite Fourier projection commuting with `D_Q`, the normalized primal and dual
systems have real part `beta I`. Their full residuals satisfy exact identities

~~~text
D_Q^-1/2 R_N        = E_N f + E_N T Pi_N x_N,
D_Q^-1/2 R_dagger_N = E_N f - E_N T Pi_N y_N.
~~~

Accretivity bounds both responses by `||Pi_N f||/beta`. Compactness then proves
that jointly exhausting rectangles make both residuals vanish and the B244
corrected Schur operators converge to the exact Feshbach operator in norm. A
single directed cutoff proves invertibility if

~~~text
delta_dual * delta_primal < beta * mu.
~~~

This is a computable sufficient gate once the deltas and `mu` are directed,
but compactness alone supplies no rate.

B246 also proves why ideal exact uniform nodal values cannot provide the deltas
under only B233's abstract profile hypotheses. For exact nodes
`z_j=2*pi*j/G`, add the smooth divergence-free perturbation

~~~text
delta_Q = a cos(y) sin(G z),
delta_V = -a G sin(y) cos(G z).
~~~

It has B233's reflection and horizontal support, and `delta_Q` vanishes at all
ideal exact grid nodes. Their exact DFT is unchanged. Yet the analytic
transport sends low mode `(1,0)` to `(0,G)` with magnitude `|a|G/4`; after
diffusion weighting the magnitude tends to `|a|/4`. For `G=8192,a=1`, the raw
magnitude is exactly 2048 and the weighted square is
`8388608/134217723 > 1/16`.

The hostile review caught that B234's actual nodes are binary64 values of
`2*pi*j/G`; the witness has 8,191 nonzero runtime samples with maximum magnitude
`5.6346404724990115e-12`. Stable B246 therefore makes no byte-identity claim.
This is not a claim that the intended B234 analytic formula contains the alias.
It is a proof that the formula and its full Fourier tail, not ideal exact nodal
values alone, must enter the certificate. The next gate is therefore directed
analytic coefficient tails, complete primal/dual residual Gram enclosures
including the horizontal exterior, and a directed finite Schur margin.

The exact rational code sentinel reconstructs the primal and dual signs and a
Schur remainder of `91/10`. The source/payload/report hashes are
`09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131`,
`a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5`,
and `6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4`.
Twelve repaired focused tests, repository Ruff, focused formatting, and strict
mypy over 355 source and test files pass. The B233--B246 transitive suite passes
127 tests in 225.54 seconds (`3:45.86` wall time), with 19,534,572 KiB maximum
RSS and zero process swaps. The deterministic Python and Pydantic scans parse
397 files with zero parse errors and no B246 production finding; the sole B246
Pydantic prompt is the hostile test's deliberate invalid-payload constructor.
The first two reviews correctly returned `NO-GO` on the
binary64 byte overclaim, the missing high-to-high domain of `eta_N`, incomplete
cotamper coverage, and an omitted B227 dependency identity. Both final
independent rereviews returned `GO` with no actionable finding on the repaired
exact bytes.

B246 does not direct the intended profile tail or finite margin, close the
gate, decide a kernel, test source compatibility, construct a stationary root,
control a trajectory, prove Navier--Stokes regularity, or solve the Clay
problem.

## 2026-09-01 -- B247 one-sided normal-energy variational pivot

B247 began by testing whether the B246 two-sided residual product could be
replaced by a quantity with better geometry. The decisive identity is

~~~text
H = (beta I-T)* (beta I-T) = beta^2 I + T* T,
Herm((beta I-T)^-1) = beta H^-1.
~~~

Consequently the Hermitian part of B233's exact Feshbach operator is

~~~text
Herm(F) = beta [D_P + f* H^-1 f].
~~~

For a finite trial map `V`, projection in the `H` energy gives the exact lower
matrix

~~~text
L_V = beta [D_P + (V*f)*
             (beta^2 V*V + (TV)*(TV))^-1
             (V*f)].
~~~

This lower matrix is Loewner-monotone under nested trial spaces and converges
in norm because the low source has only eight columns. The exact gap is the
positive normal-residual energy `beta R_V*H^-1 R_V`. This is the first route in
the current chain that avoids B246's full high-to-high exterior norm: only the
selected action columns and their analytic tails enter.

Ordinary Galerkin is not interchangeable with this method. The exact rational
sentinel `beta=1`, `T=[[0,-2],[2,0]]`, `f=[1,1]` has naive nested corrections
`1` then `2/5`, while the variational corrections are `1/5` then `2/5`. The
first normal residual is `[0,1]`; its exact gap is `1/5`. Using the wrong sign
in `f-beta^2 v+T(Tv)` gives `[8/5,1]` and violates Galerkin orthogonality. A low
term `-1/2` turns the naive first value into a false positive `+1/2`, although
the exact value is `-1/10`.

Numerical reconnaissance first rejected a crude global norm estimate: its
available ratio was about `3.96e-4`, far below the required scale. A separate
principal-eigenfunction route produced a positive-looking odd-reflection mode
on sampled points, but direct application oscillated in sign, so no
supersolution was promoted.

The variational scout then rebuilt the sealed B245 `(Ny,Nz)=(129,224)` system.
The initial optimized lower matrix had minimum `-9.88049221e-9`. A primal/dual
basis, normalized source, and 16 transport powers raised it to
`-3.58672274e-9` at 152 columns, with only one negative direction left. Five
normal-residual enrichments produced minima

~~~text
153  -2.74763272e-9
154  -1.94023735e-9
155  -1.14505948e-9
156  -4.56190991e-10
157  +1.39342520e-10
~~~

The process used 291.13 seconds wall, 1,857.72 seconds user CPU, 41.58 seconds
system CPU, 56,037,468 KiB peak RSS, and zero process swap. The positive row is
the first candidate crossing on this route.

It is not analytic or independently replayable evidence. The 56 GB trial basis
was not persisted. The scratch action restricts output back to the sampled set
between successive applications of `T`, omitting possible exterior reentry,
and the `beta^2=1e-16` normal metric is solved in binary64. The result is frozen
only as unsealed nondirected local reconnaissance. Independent
theorem review confirmed the residual sign and monotonicity, and independently
flagged the exterior-reentry and conditioning hazards.

The stable B247 exact artifact has payload
`b922033253fe2fdd4ce62dc3582b40f2e9d465d19633430452ce9ac293e05f61`
and report
`94ae2c9b22ec3597607424199e059af99c829faef20479915ded5700807bf529`.
Its proof and source hashes are
`323cf888eff7a0b09fcaf1b72c32077dad6eb58ea0c606844beeb5b3e4155bf5`
and `4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17`.
Eleven focused tests pass. The stable B233--B247 chain passes 138 tests in
219.17 seconds (`3:39.49` wall), with 19,545,404 KiB peak RSS and zero process
swap. Repository Ruff, focused formatting, strict mypy over 357 source and test
files, both deterministic scanners, byte-identical report replay, and diff
checks pass. The scanners parse 399 Python files with zero parse errors and no
B247 finding. Both independent final hostile rereviews return `GO` with no
actionable issue.

The next falsifiable gate is to freeze a conditioned successful trial basis,
enclose the complete finite Grams `V*V`, `V*f`, and `(TV)*(TV)` with analytic
tails and exterior reentry, and prove the final eight-by-eight lower matrix
positive by directed LDL or Cholesky. B247 does not yet decide the current
kernel or any subsequent nonlinear or Navier--Stokes claim.

## 2026-09-02 -- G1 production attempt A1 and replay-contract repair

The Clay-facing mainline was retargeted to the unmodified, time-dependent 3D
equation and its first dependency, G1. Commit `51965cd` added the frozen
Taylor--Green and inviscid calibration runner. The full production schedule has
four viscous trajectories on `[0,2pi)^3`, `nu=0.01`, `T=8` at `N=128` and
`N=64` with `h`, `h/2`, and `h/4`, plus three `nu=0`, `N=24` connected
rank-three oracle runs. Full fields are durably retained at every even prefix;
scalar diagnostics cover every accepted step.

Attempt A1 launched seven workers on commit `51965cd`. Every worker completed
and passed its local raw-state replay. The four viscous NPZ archives reached
approximately 6.1, 12.2, 24.4, and 47.2 GB, about 84 GiB total with the small
inviscid archives. The parent then failed its first repeated archive check with
`RuntimeError: G1 archive diagnostic replay drifted from run ledger`. The CLI
classified this as infrastructure status `2`; no report was built, no atomic
publication occurred, and staging cleanup removed the unpublished raw files.
No scientific gate was evaluated or claimed.

Three independent probes reproduced the failure. The parent imported NumPy
before thread variables were set, while spawned workers imported it after
OpenBLAS, OMP, MKL, and NumExpr were set to one. Cross-process recomputation of
identical binary64 state changed kinetic energy, enstrophy, derivatives,
divergence, and Lu--Doering values by a few ULPs. Near-zero helicity moved by
about `1e-31`. NPZ, pickle, and JSON round trips remained exact. Starting the
whole interpreter with all four thread limits equal to one made the samples
bitwise equal, confirming the immediate trigger, but bitwise diagnostic
equality remains an indefensible cross-runtime semantic contract.

The repaired config, report, and archive versions are respectively
`g1-calibration-config-v2`, `g1-taylor-green-calibration-v2`, and
`g1-retained-state-archive-v2`. Member order, saved indices, retained modes,
dtype, shape, artifact roles, and worker-close SHA-256 remain exact before
tolerant replay or parent provenance. Recomputed diagnostics use a frozen
`1e-12` relative tolerance with
quantity-specific physical scales: current/initial energy scales, the
inviscid helicity's frozen nonzero initial value, the viscous helicity Cauchy
scale `2 sqrt(K E)`, and production scales containing stretching, `nu P`, and
`1e-14 E(0)/T`. Divergence, shell fraction, and Lu--Doering use
their gate scales. Recorded and replayed values must stay on the same side of
each directly applicable pointwise threshold, and uncertainty reaching a
threshold fails closed. Replay time is derived from `step*dt`. Maximum stage CFL is explicitly
`recorded_not_recomputed`; accepted-state archives lack the RK stage fields.
Inviscid kinetic energy and helicity use `32 eps_machine`, not `1e-12`, so
their `256 eps_machine` invariant-floor classification remains resolvable.
The report verdict also has an explicit numerical-margin gate covering fixture,
budget, temporal/spatial refinement, peak-ordering, peak-growth, shell-transfer,
and invariant boundaries. Invariant margins use exact `r/(1-r)` endpoint
bounds and propagate separate initial, terminal, floor, and order-ratio
uncertainties.

Production now fails before creating staging unless all four numerical thread
limits were one before NumPy import and remain one. The provenance command
records that environment prefix. Regressions pass across a spawned-worker to
parent boundary and reject `1e-8` diagnostic drift, significant near-zero
helicity drift, gate crossings, schedule relabeling, artifact-role relabeling,
and coefficient corruption. This repair changes only evidence verification; it
does not change the equation, integrator, states, or scientific gates.

One hostile reviewer found a concrete invariant-floor gate flip in the
intermediate repair because helicity replay used the Cauchy scale while the
aggregate margin used the smaller invariant scale. The final repair rejects
that example. Three independent reviews returned GO on the final source. The
focused G1 runner/schema suite passes 36 tests; the adjacent G1, integrator,
spectral, diagnostic, and mode-network suite passes 81 tests. Strict mypy
passes 386 source files; owned Ruff lint/format and diff checks are clean.

Status: infrastructure defect reproduced and repaired; full production rerun
pending. Claim: no G1 verdict. Clay door: none. Falsifier for
the repair: cross-process drift outside the frozen tolerance, any undetected
state mutation, any changed gate classification, or production startup without
the recorded thread environment.

## 2026-09-02 -- G1 production attempt A2 passed and independently sealed

Production attempt A2 ran the complete seven-run G1 schedule from source
revision `66788ae62a1f54bc0eb5627fc2e4a458429ed564` with OpenBLAS, OMP,
MKL, and NumExpr fixed to one thread and seven concurrent workers. The run
atomically published approximately 84 GiB under
`research/runs/g1-taylor-green-calibration`. Its report-file SHA-256 is
`6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf`; the
embedded canonical payload SHA-256 is
`920fb4697377d45cf0fabad97a34d76b5b0d13b31ec81824bf30f7131a68113a`.

Every frozen verdict field passed. The `128^3` main trajectory starts at
`E(0)=93.01883004089945` and reaches its saved-state maximum
`E=160.92770202752837` at step `1954`, `t=4.885`. Thus
`E_peak/E(0)=1.7300551077321664`, above the preregistered `1.6` threshold but
below two. The peak off-shell enstrophy fraction is
`0.8182032596351546`. Positive and negative derivative witnesses are
`25.03713244010439` at `t=2.36` and `-24.996525146433914` at `t=7.66`.

The worst CFL is `0.050929581789406514`. Worst relative divergence and direct
derivative-identity mismatch are `6.730576898714935e-17` and
`2.7108587738347345e-14`. Worst kinetic and enstrophy prefix-budget residuals
are `3.3057041203224e-12` and `5.1021044435362204e-12`; the maximum
Lu-Doering ratio is `4.891668369382795e-10`. Spatial maximum curve differences
are `5.6881307596100925e-6` for kinetic energy and
`2.070094473848006e-5` for enstrophy, both below `1e-3`. Temporal terminal
differences lie beneath their absolute ceilings. All inviscid energy and
helicity defects lie below the frozen roundoff floors.

Two independent post-publication hostile audits reconstructed the strict
Pydantic report, external config, and Markdown ledger; rehashed all 20
artifacts; and replayed decisive raw states. One replayed all three inviscid
archives end to end and all three `N=64` terminal states. The other replayed 13
gate-critical states. Both returned GO. The narrowest modeled numerical-margin
ratio is `3.9573050697826644` on the inviscid helicity-floor gate.

Claim: internally calibrated periodic solver. Status: passed at evidence level
E2. Clay door: none. Classification: calibration. Missing implications:
cutoff-uniform continuum convergence, infinitely many cascade generations on
one fixed smooth trajectory, finite accumulation time, and divergence of a
continuation-controlling norm. Falsifier: any report/schema/hash/replay
discrepancy or recomputed frozen-gate failure. The next active checkpoint is
Task 8, freezing the G2 optimizer protocol before viewing G2 outputs.

## 2026-09-03 -- G2 Gate 8A v3 passed and independently sealed

Gate 8A calibrated the exact tangent of the implemented strict-dealiased
fixed-step IFRK4 map before any G2 optimizer output was inspected. V1 was
stopped before production because its uncertainty protocol could not let exact
controls pass. V2 ran once but was classified infrastructure-invalid after the
divergence denominator and human ledger were proved wrong. V3 retained both
histories and introduced a new schema, path, durable one-shot marker, complete
69-row ledger, shared registered divergence norm, and exact source closure.

Two further preproduction reviews found and closed false-pass paths. Commit
`3af0a17` allowed an internally rehashed subnormal coefficient mutation to hide
behind semantic scalar tolerance. Exact replay now regenerates all four
fixtures and 22 terminals and compares every array byte before semantic replay.
Commit `f2b7ced` allowed NumPy-first replay and an existing alternate bytecode
prefix. Replay now requires the package bootstrap before NumPy, captured and
live thread limits equal to one, disabled bytecode writes, the exact absent
alternate prefix, and matching Python, NumPy, Pydantic, and project versions.
Two independent final reviews returned GO on clean production commit
`c5d3785e03b10773b73363ae349248bad7761cb4`. Four independent full Gate 8A
runs passed 119 tests; adjacent G1/core tests, strict mypy over 389 source files,
Ruff, and formatting were clean.

The exact v3 production command ran once. Its exclusive attempt marker is
`a3c1916dee380a5a77d8b09c7ad5f0d5cf07ebc50482f14b6729fa3b67c6ecd5`.
The config, fixture archive, ledger, report, and terminal archive hashes are
respectively `85d9f374e1fbbc9a0c9f6acf58883a08c858aea2b3fbd07d6af347c2c7b01204`,
`0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb`,
`e13c4ae4c02cf8f8da4c5fddd4b940df57fa35fe30650081fe0c73e0263793a8`,
`0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39`,
and `0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081`.
The embedded payload hash is
`a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec`.

Every verdict component passed. The primary `epsilon=1e-4` centered derivative
is `134.338137485841`, the tangent derivative is `134.33813741496942`, and
their relative error is `5.275611241466044e-10`. Nonlinear state and tangent
refinement orders are `4.000591252764313` and `4.000076782964584`; JVP
polarization error is `4.457241000650168e-16`. The narrowest non-null modeled
margin is the exact-shear refinement margin
`5.1471597739887685e-14`, still strictly positive under the frozen interval
rule.

Two independent post-production audits returned PASS. Each strictly loaded the
report, rehashed all retained artifacts, regenerated the exact arrays and
69-row ledger, checked the 34-path source closure and 14 immutable locks, and
reconstructed the scientific result without invoking production. The recorded
in-tree `.pyc` files predated production and were visible but non-authoritative
under the frozen protocol; the distinct canonical alternate prefix remained
absent and unused.

Claim: terminal-enstrophy tangent derivative on the frozen Gate 8A fixtures.
Status: passed at evidence level E2. Clay door: none. Classification:
calibration. Missing implications: reverse-stage adjoint, fixed-enstrophy
projected gradient, validated optimizer, scaling reproduction, continuum
control, and every global Clay quantifier. Falsifier: any schema, source,
runtime, marker, artifact, exact coefficient, ledger, sign, margin, verdict, or
replay discrepancy. The next gate is a new preregistered reverse-stage adjoint
and projected-manifold gradient check; optimizer output remains forbidden until
that plan is frozen.

## 2026-09-04 -- G2 Gate 8B v1 ran once and failed public replay

Gate 8B v1 implemented the frozen exact reverse-stage adjoint, terminal
enstrophy covector, `H1` Riesz projection, fixed-enstrophy tangent projection,
and retraction derivative on the Gate 8A fixtures. The original plan plus eight
amendments ended in final-literals Amendment 8. The reviewed production commit was
`d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8`; the final-literals file and its
payload had SHA-256 values `3b0c2ac271c3e3b81c252afc5ab265425302a5b6db74af16da68cfd24ff984f2`
and `fc8c76217da21edb5e2aa6bc95e37fe42b372ab54b77793bd3dbafa2d728c107`.

The canonical Gate 8B suite first ran under a wrong pytest console launcher.
The frozen runtime guard rejected six replay cases, leaving 200 passes. That
run was retained as negative guard evidence and not counted. The correct
bootstrap-first invocation then passed all 206 tests in 2429.11 seconds.
Adjacent tests passed 156 cases, Gate 8A passed all 119 cases, its isolated
retained audit passed, and Ruff, formatting, and strict mypy were clean.

Two fresh authorization renders agreed byte-for-byte. Manifest `M` had
SHA-256 `25e3fa6bf07e9f0a5dc37bc898e4fb2e27a52a93790ca411fb13c4555d03cbc7`;
the raw tag had SHA-256
`35a538bfc1aabbe308860b010ba172a2b7378b9369910b9e0c4c3067f0cd1468`;
and strict annotated tag object `T` was
`1c843e4145a2cde14960382f4901be553bf00b73`. Two independent hostile
pre-ref reviews checked every shared literal family and all 68 source blobs,
then returned GO. The canonical ref was installed exclusively and the real
read-only observer accepted it without creating an artifact.

The exact signed production command ran once and returned exit code `0`. It
published the marker and five checkpoint files. The report says `passed`, its
payload SHA-256 is
`3e6e16c9126d7e9ab8532f34ba7b9c1681887ee5ce944bc17ca04ff08046ef7e`.
All 21 component verdict fields and the aggregate `passed` field are true.

The first unmodified public replay then failed before numerical reconstruction
with `RuntimeError: source checkout changed during Gate 8B execution`. The
retained final snapshot was captured before publication and contains four
files below `.g2-adjoint-manifold-v1-stage-u50f408h`. Canonical replay excludes
the marker and published checkpoint, but not that historical recorded staging
prefix. It therefore compares four recorded entries with no live entries.
Revision, tag, source closure, and artifact bytes are unchanged.

Both postproduction audits independently returned NO-GO. A diagnostic-only
in-memory replay added the exact validated, live-absent historical staging
prefix to the shared exclusion tuple. It then regenerated both archives, the
complete graph and evidence, all trajectory digests, the 3,346-row ledger and
text, and the payload. All 3,209 mandatory gates were positive; the smallest
margin was `9.791554068929708e-13`. Because the path was absent live, this did
not exercise the hostile recreated-staging case. It rules out a second observed
defect but cannot replace the registered public replay.

Gate 8B v1 is `infrastructure_invalid` despite process exit `0`. It produces no
calibration conclusion and authorizes no optimizer. Its source, authorization,
six artifacts (the marker plus five checkpoint files) remain immutable. The
full decision and hashes are in
`research/g2-gate8b-v1-production-invalid.md`.

The next gate must be a separately preregistered v2 with distinct run, output,
marker, staging, pycache, schema, final-literals, source, manifest, tag, and ref
identities. Canonical replay must validate the historical staging identity and
exclude it only from the recorded snapshot; the live historical path must
remain visible so recreation is rejected. A decisive test must execute a real
staging-to-canonical rename and then call public replay, with a hostile
recreated-staging counterpart. V1 is never retried or relabeled.

Claim: exact cause of the Gate 8B v1 public-replay failure. Status: proven
infrastructure invalidation. Evidence level: E2 infrastructure audit. Clay
door: none. Falsifier for v2: any caller monkeypatch needed for canonical
replay, any live historical staging path hidden by exclusion, reuse of a v1
one-shot identity, or any postproduction replay discrepancy.

## 2026-09-04 -- G2 Gate 8B v2 passed and independently replayed

Gate 8B v2 repaired the v1 public-replay lifecycle defect without changing the
frozen numerical graph. It validates the recorded historical staging identity,
excludes that prefix only from the recorded canonical-replay snapshot, leaves a
recreated live historical path visible, and adds real staging-to-canonical
publication/replay tests plus the hostile recreated-staging counterpart. V1
remains permanently `infrastructure_invalid` with its bytes and authorization
unchanged.

The acyclic commit sequence is P2
`537f0c7248d2a16cce9411e87cf13ef3435d6edf`, I2
`ab6ec5238c8e58cb65d2e16b78d970d4a64d5b70`, L2
`b13abace029d9c1cb037fab78b2b8f9dcb50cc21`, and C2
`d927028206d40d1b5bd4e9fe533cf9e6eefbfe65`. The final-literals file is
1,325,818 bytes with SHA-256
`3631c4584c204f1f4049912ce4c726bbfb6a3c5e21ccea1a3e0676cfe790e2d9`;
its canonical payload is 1,325,806 bytes with SHA-256
`bcb5a6408a4bcd725da6469f6a852392a521c68de862df16c45b3a75a8f6b2f9`.
Two fresh authorization renders produced identical 1,330,076-byte raw tags
with SHA-256
`5e04916840df52138868a8dfdae874e22af2f6d489dc3472e75d286b4a294570`
and empty stderr. The canonical manifest body has SHA-256
`26b0742a8969d6c9359924893e06b8af69fd2ace4b5b5fc8923fc0b115f9861f`;
its 77-path closure has SHA-256
`4d1a23107767c4e4aec40d8991d70558f15d73d951264f27e3925ca6e984c89d`.
The sole strict tag-object creation produced T2
`161a3187f0074d5a3223c7928389f8a994cb3f62`. Two independent hostile pre-ref
reviews returned GO before the canonical v2 ref was installed.

The verification history retains three procedural corrections. A Gate 8A run
was first launched with the v2 pycache prefix; its runtime guard stopped 12
tests before their scientific assertions, with 107 passes. The exact frozen
Gate 8A command then passed all 119 tests. Three initial `uv`-wrapped static
commands omitted the writable cache path and stopped before Ruff or mypy ran;
the corrected commands passed. A narrower `mypy src` check covered 125 files;
the required repository-wide command then passed all 392 configured files.
These are command failures, not relabeled candidate passes.

The full Gate 8B candidate suite passed 342 tests in 2703.86 seconds. After C2
was committed, the exact suite passed 342 tests again in 2690.60 seconds. The
exact-C2 adjacent suite passed 156 tests in 80.78 seconds, and Gate 8A passed
119 tests in 174.86 seconds. The isolated retained Gate 8A audit twice verified
34 locked sources, six artifacts, and `replay: true`. Ruff, formatting,
repository-wide mypy, diff integrity, and the exact 77-path closure passed.
Two independent C2 reviews and two independent C2/M2/T2 pre-ref reviews found
no authority cycle, mutable input, scientific drift, or scope violation.

The exact v2 production command ran once, without retry, beginning at
`2026-09-04T22:58:16.827185Z`; it returned exit code `0` and atomically
published one marker plus five checkpoint files. Their SHA-256 values are
`049bfda57c8975183dbee92ec638846ef98900b92fc3590289a27ce93574abb0`
(marker),
`0b7bdbf59a6595ab46edd580d9d29b0e84c14281750fe62ea7c2b42027a2d6c0`
(config),
`f4115ab507af28f3c83ff99df1c9ed7ed5a47c26d554c2efc6601eaafe3f7efd`
(fixtures),
`0525695d492b9e9995d9204053f9f3545e350580fd19c4204d615c03503a261d`
(ledger),
`756ed0a746a9d9f1379036d79e3150a493e11520195e4e90d370e4aec2f72267`
(report), and
`6005463620285dd9e52be657ecb4a3ee3d388fc9467cd7ce6f6c6d933fcab7a1`
(results). The embedded report payload SHA-256 is
`0a18cd8db215495e50fead0a1a408401233aa0f94bb39dd6979f5ee7bb25da5b`.

All 21 component verdicts and the aggregate verdict pass. The ledger contains
3,346 rows, including 3,209 mandatory gates. Its narrowest passing mandatory
margin is `9.791554068929708e-13` at
`gate:g2-adjoint-dt-2p5e-4:unit_shear_target`. Terminal enstrophies for
`dt=5e-4`, `2.5e-4`, and `1.25e-4` are respectively
`101.35506286875147`, `101.35506286886894`, and `101.3550628688767`.

Two independent auditors then called the unmodified public replay in separate
fresh processes, exactly once each. Replay one returned exit code `0` in about
230.19 seconds; replay two returned exit code `0` in about 224.28 seconds.
Both had empty stdout and stderr and left all six retained files, both
authorization refs, the 4,963-object Git store, NUL-status bytes, staging
absence, and canonical pycache absence unchanged.

Claim: the implemented reverse-stage map is the real-inner-product transpose
of the frozen strict-dealiased IFRK4 tangent, and its terminal-enstrophy
covector and fixed-enstrophy H1 projected gradient agree with the frozen
directional and manifold finite-difference checks on the two fixtures and three
time schedules. Status: passed at evidence level E2. Classification:
calibration. Optimizer certified: false. Continuum theorem proved: false. Clay
door: none.

Missing implications are a newly preregistered optimizer, reproduction of the
published finite-time extreme-vortex result, spatial and temporal continuation,
continuum control, infinitely many cascade generations on one fixed smooth
periodic trajectory, finite accumulation time, loss of regularity in a named
continuation-controlling norm, and every quantifier of Clay door D. The next
step is to freeze the optimizer protocol before viewing any optimizer output.

## 2026-09-04: G2 Gate 8C/9A optimizer preregistration frozen

The next protocol is frozen before optimizer implementation or output. The
authoritative plan is `private-plans/g2-finite-time-optimizer-gate.md`, 1,338
lines, SHA-256
`2c53a413b63d1d359b72a14f48fe5c112ef7e5b7f7246d7e8354ac408055544f`.
Its source inputs remain the repository Ayala--Protas and Kang--Yun--Protas TeX
snapshots with SHA-256 values
`55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7`
and `d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384`.

The plan separates Gate 8C optimizer-mechanics calibration from Gate 9A's
`E0=50`, `T={0.20,0.30,0.40}` qualitative source anchor. Gate 8C may collect
only non-anchor `E0=37` resource timings. Those timings may select only the
predeclared `L1` or `L2` independent refinement ladder and numerical/resource
caps; they may not alter an objective, seed family, time node, optimizer rule,
stationarity test, branch classifier, winner rule, or scientific tolerance.

Three independent read-only reviews pinned GO to the exact frozen bytes:
mathematical/source, implementation, and hostile false-pass. The review loop
closed nineteen classes of defects before code, including memory-resident
checkpoints mispriced as disk, comparison-buffer and hidden-history loopholes,
non-atomic ledger selection, replay high-water omissions, unpriced derivative
and probe work, circular refinement selection, unmatched high-mode comparison,
non-distinct probes, completion-ordered shared ledgers, objective/diagnostic
field misbinding, unresolved high-mode tails, matched-control config drift,
post hoc operational/scientific failure labels, unspecified resource fixtures,
implicit grid resizing, and invalid per-kind RSS subtraction. The full list and
review boundary are retained in
`research/g2-optimizer-preregistration-audit.md`.

The optimizer variable is now named `optimized_initial_field` to distinguish it
from its immutable `restart_seed` and its Navier--Stokes `terminal_state`.
Every numerical objective must bind those roles through an immutable record
containing optimized-field, trajectory-config, terminal-state, terminal-time,
and directly recomputed terminal-enstrophy identities. Diagnostic replay must
start from the exact selected optimized initial datum. Refinement selects one
provisional coarse lineage before controls, uses identical prolonged start
bytes for independently optimized spatial and temporal descendants, and may
not fall back after failure.

Claim: a deterministic, executable, falsifiable G2 optimizer protocol is
frozen. Status: E1 protocol evidence. Classification: calibration. Optimizer
implemented: false. Optimizer output inspected: false. Numerical reproduction:
false. Continuum theorem: false. Clay door: none.

The next authorized work is implementation only: strict typed models, generic
fixed-enstrophy geometry with Gate 8B parity, exact Fourier transfer, and a
bounded-memory `N=32` objective/adjoint evaluator with corruption, stride,
length, storage, and centered finite-difference tests. Gate 8C production and
all `E0=50` runs remain separately unauthorized.

## 2026-09-04: Gate 8C foundations candidate held after green tests

The first four-file Gate 8C foundations candidate passed 23 focused tests, two
sealed Gate 8B regressions, Ruff, formatting, focused mypy, and the whitespace
gate. It was not promoted. Independent mathematical and implementation reviews
found false-pass paths in the transfer oracle, Hermitian validation, the
near-manifold retraction derivative, premature temporal-reuse evidence, NumPy
snapshot mutability, and the transient/durable evidence boundary. The exact
candidate hashes and eight-item hold record are in
`research/g2-optimizer-preregistration-audit.md`.

The common-coefficient signed-zero convention remains frozen: preserve every
active copied byte, including a negative zero component inside a nonzero
complex coefficient; canonicalize only coefficients whose complete complex
value is zero. A reviewer recommendation to change that convention was
rejected because it would break the sealed Gate 8B oracle and the raw-transfer
identity.

Claim: the first Gate 8C foundations candidate is implementation-complete.
Status: held at hostile review, not certified. Evidence: green focused tests
plus reproduced counterexamples. Classification: calibration infrastructure.
Optimizer output: absent. Clay door: none.

## 2026-09-04: Gate 8C foundations packet 1 repaired and reviewed

Four bounded repair rounds closed the held candidate's false passes without
expanding the implementation boundary. The final code uses an honestly typed,
immutable bytes-backed Fourier snapshot; exact runtime-locked tolerances;
independent signed-mode transfer oracles; structural checks on geometry inputs
and outputs; one dense-field projection order; the full near-manifold
retraction derivative; and transient results that reconstruct from retained
requests while remaining ineligible for durable JSON evidence. Temporal reuse
is deliberately absent until an archive/reload packet can prove it.

Final SHA-256 identities are `dea66cd0d01a6dfef3b972f4a9b373eae1d424010cbfee3ea83678e0719038f4`
for `types.py`, `e5a597a36a8c2889a154620b3ef7bac245d171b32107a27f65fd89bd98b8c87b`
for `g2_optimizer_models.py`,
`ff704163dbd3f344c9ded3c4359361a6cbdf19555647260c28e93bd0b23b0215`
for `g2_optimizer.py`, and
`8082159eb57129a67f4d8ae07c983e8a3c06ca86a8eafa2a59700abe7789b0c6`
for `test_g2_optimizer.py`.

Root verification passed 57 focused optimizer tests and two sealed Gate 8B
geometry tests, plus Ruff, formatting, focused mypy, and the whitespace gate.
Fresh independent mathematical and architecture reviews both voted `GO` on
those exact bytes. Claim: packet 1 mechanics are implementation-verified.
Status: T2/C2 calibration infrastructure only. Optimizer production: absent.
Source-anchor output: absent. Clay door: none. The next authorized code slice
is the bounded-memory objective/adjoint evaluator, not the optimizer campaign.

## 2026-09-04: Gate 8C foundations Packet 1 committed and compatibility checked

The independently approved foundations bytes were committed at detached HEAD
`b4b03560481be9ec97e7e30ff4c52b0e05dfe099`. The full frozen Gate 8A test
module passed 119 tests in 197.82 seconds. Under Gate 8B's exact bootstrap-first
test launcher, the retained v2 report replayed byte-for-byte (`1 passed in
535.17s`) and the two sealed fixed-enstrophy geometry tests passed (`2 passed
in 0.36s`). This is compatibility evidence only; it neither renews Gate 8B's
production authority nor authorizes Gate 8C numerics.

An earlier ordinary-pytest invocation of the whole Gate 8B module was invalid.
It omitted the required pre-pytest numerical bootstrap and ran after the real
canonical production marker and checkpoint existed, although part of the test
module freezes their preproduction absence. It ended with 324 passes, 13
failures, and five setup errors in 1,757.86 seconds. None of those counts is
promoted. During diagnosis the canonical marker was mistaken for test output,
moved to `/tmp`, then immediately restored. Its SHA-256 remains exactly
`049bfda57c8975183dbee92ec638846ef98900b92fc3590289a27ce93574abb0`,
and the working tree returned clean.

Claim: Packet 1 preserves the retained Gate 8B report and sealed geometry.
Status: verified compatibility at T2; old source authorization unchanged and
ineligible for new production. Classification: calibration infrastructure.
Optimizer output: absent. Clay door: none. Falsifier for the next packet: any
bounded-memory evaluator that depends on an unreplayable hidden trajectory,
fails a frozen corruption/stride/length mutation, disagrees with the exact
discrete adjoint or centered finite differences, or exceeds its preregistered
live-storage ceiling.

## 2026-09-05: Gate 8C bounded-evaluator Packet 2 design frozen

Packet 2 was not implemented immediately after source inspection. A Python and
Pydantic scanner pass first established the live-package review baseline, then
three read-only reviewers challenged a source-mapped design through seven
rounds. All three finally voted `GO` on the same 631-line candidate, SHA-256
`3732e5598b94be7babafad459372c702a86b2e06375f47ff6c8b60d3c1a22885`.
The 180-line findings record has SHA-256
`c2ea4312bd0f4804e2c46dc4832b3b268a9f2bd5baed5c414eb9de81e2d092c5`.
Only the design status line changed during the administrative freeze, yielding
final SHA-256
`da4d181f4e4dcc2c3f8e7e292c61db7d873131068cb0682fe39d1a794ed08704`.

The final contract distinguishes byte consistency, evaluator-owned trajectory
provenance, and artifact authority. It binds the raw optimized input separately
from the projected/canonical accepted initial state; uses the existing exact
discrete IFRK4 adjoint; validates objective and arbitrary-probe covectors under
different result roles; and lets only a capability-bound objective result enter
the future optimizer-facing geometry boundary. A capability is the final
same-process authority commit after file durability, pathname identity checks,
and resource cleanup. Failed issuance rolls back, and job-context closure
invalidates all tokens. Disk JSON remains non-authoritative audit evidence.

The storage contract retains at most `s+1` accepted states plus one sub-field
comparison chunk during segment reversal. Raw checkpoints are headerless
little-endian complex128 files, bound to an immutable in-memory manifest and
both endpoints before acceptance. The exact checkpointed-adjoint transform
count is `20M` forward and `36M+4` inverse FFTs. Fresh N=24 child-process
sentinels attack stacked arrays, immutable byte histories, memory maps, caches,
and raw sibling files. Filesystem mutation is rooted by a componentwise
no-follow descriptor walk, with parent-entry durability, pathname revalidation,
and descriptor/reference release on every exit.

No optimizer, Gate 8C production, resource benchmark, or `E0=50` source-anchor
trajectory was run. Claim: the bounded evaluator now has an independently
reviewed E1 implementation contract. Status: protocol frozen; implementation
absent. Classification: calibration infrastructure. Clay door: none.

## 2026-09-05: Packet 2 numerical core held; authority withheld

The first bounded-evaluator implementation slice was saved at exact five-file
hashes recorded in `research/g2-optimizer-preregistration-audit.md`. Root replay
passed 143 evaluator and adjacent tests in 73.50 seconds, plus Ruff, formatting,
strict mypy, the whitespace gate, and the forbidden evaluator-source search.
Independent re-derivation confirmed the state, tangent, and adjoint transform
counts, byte parity at checkpoint strides `1`, `9`, and `80`, transpose error
`2.380669709425233e-16`, and manifold finite-difference primary error
`3.3706783002234286e-9`.

Packet 2 was not accepted. A hostile review reproduced acceptance of a
non-Hermitian field with residual ratio `0.866`, showed that stale references
make the claimed live-history bound false, and found that failure records lose
their partial trace while descriptor cleanup can leak after an injected close
failure. Root additionally identified a redundant projection at the start of
reversal, contrary to the frozen canonicalization order. Test gaps remain in
tangent/adjoint NumPy FFT spying, full reverse-digest comparison, checkpoint-
zero/interior corruption timing, backing-span and RSS enforcement, failure-
prefix mutants, filesystem races and crash durability, and the audit-only
loader.

Claim: the finite-dimensional discrete adjoint core is numerically verified.
Status: held mathematical GO and certification NO-GO; Packet 2 remains in
progress. Classification: calibration infrastructure. Optimizer output:
absent. Clay door: none. Next falsifiable gate: close the frozen four-packet
repair sequence without changing any accepted mathematical output or weakening
an adversarial criterion.

## 2026-09-05: Packet 2 projection-order amendment frozen

The first implementation review revealed that two frozen requirements could
not both pass. Packet 2 forbade a second projection of the already formed
terminal covector, while exact Gate 8B `z_0` parity inherited a reverse helper
that performs that projection. Independent replay found 4,634 differing
binary64 words at `z_T` and 55,284 at `z_0`; the relative coefficient L2
differences were `1.3027383494065948e-18` and
`1.8136262127616415e-17`.

Amendment 1 selects the Packet 2 no-reprojection order. A local full-history
oracle now governs exact `z_0` and reverse-digest parity; legacy Gate 8B is a
roundoff diagnostic bounded by `delta_L2 <= 1e-14`. The transpose and manifold
finite-difference gates must rerun, and the legacy reprojected seed becomes a
required red mutant. Two independent reviewers voted `GO` on candidate SHA
`8d53086f1876dba7f7c0efb65c367624374f652ab51a716da3d1afa76801721b`;
the frozen status-only file, after making its footer consistent with its
header, has SHA
`aab6b18e54f8c640bc36a39563e705242e1f678231f3a82e644cd1afcf9244e8`.

Claim: the Packet 2 oracle contradiction is resolved before implementation
authority. Status: E1 protocol amendment frozen. Classification: calibration
infrastructure. Optimizer output: absent. Clay door: none.

## 2026-09-05: Packet 2 Repair 2A independently accepted

The structural and failure-truth repair closed two successive hostile-review
rounds. Public evaluators now consume their call and then reconstruct the full
request, killing `model_copy` and `model_construct` tolerance bypasses for
state, tangent, objective-adjoint, and calibration-adjoint calls. The counted
relative Hermitian gate rejects the independently reproduced `sqrt(3)/2`
one-sided defect. Partial failure records bind their event prefix, counters,
progress, and ledger, and manifest failures no longer inherit stale phase or
reverse-step labels.

Amendment 1's no-reprojection order is implemented and checked against an
independent full-history oracle at strides `1`, `9`, and `80`, including every
reverse digest. The legacy projection path is a red mutant, while transpose
and manifold finite differences remain green. Final evaluator and test hashes
are `190e89cc5d218b121fada720a142a9a0a1dc285609838f0928c9b202cf404248`
and `47cad79346fd069c89ab52918b393c3e3b90e90ff1bb06148ee5a0aeeec5dfa8`.
Root replay passed 156 combined tests in 107.72 seconds, and independent
mathematical and implementation reviewers both voted `GO`.

Claim: Repair 2A is implementation-verified finite-dimensional calibration
infrastructure. Status: T2/C2 accepted slice; complete Packet 2 authority is
withheld. Optimizer output: absent. Clay door: none. Next falsifiable gate:
derive memory evidence from actual backing spans and fresh-process RSS rather
than self-reported list lengths.

## 2026-09-05: Packet 2B resource repair frozen before code

The live-storage repair protocol passed independent resource/mathematical and
implementation review after three hostile rounds. It now has a complete
payload taxonomy, records the terminal reload/output `2F` overlap, binds every
permitted transfer to exactly one result field, and orders success as durable
precleanup, raw unlink/fsync with token release, true zero-registry exit,
accepted result, adapter exit, then capability. Failure retains no authority.

The independent oracle uses backing spans, post-traceback weak references, a
pre-reversal descriptor barrier, and serial spawned-process RSS pairs. Only
mutants allocate hidden history; stacked, immutable, and multi-owner cache
representations have exact liveness/digest rules and must preserve all
scientific digests and counters. The exact reviewed candidate SHA is
`2c336266e6869554b822858a5202f3a74d853373438f890092c609bc9cbd8c9d`;
the final status-only SHA is
`587704e22de873450b6905306edd4805d76d41bbed5ec67fbbe7da383935ed60`.

Claim: Packet 2B has frozen E1 implementation criteria for truthful bounded
storage. Status: implementation absent. Classification: calibration
infrastructure. Optimizer output: absent. Clay door: none.

## 2026-09-05: Packet 2B RSS oracle failure isolated and amended

The held Packet 2B implementation was not promoted after its complete module
run ended `79 passed, 3 failed in 102.50s`. All three late RSS cases produced
zero deltas even though the direct hostile matrix passed `28/28` and two
standalone RSS runs cleared every unchanged threshold. Independent
reproduction showed why: a fresh spawned/exec child inherits the launching
parent's historical Linux `ru_maxrss` floor. Once pytest reached roughly
`306,632 KiB`, both members of every pair began under that same ceiling.

The frozen repair starts a low-HWM coordinator before the module's heavy tests
and has it serially create a new spawn worker for each measurement. Every pair
must bind an unchanged coordinator PID and equal immediate pre-launch HWM,
distinct worker PIDs, `PPID=coordinator`, and start method `spawn`. IPC is
strict canonical bounded Pydantic JSON, receive precedes join, and timeouts
terminate, then kill and reap if necessary. A 256 MiB parent contaminant is a
mandatory regression: direct launch must inherit it and broker launch must not.

The hostile reviewer voted `GO` on candidate SHA
`dfa3da9e95a6d21ee7352f92d152d8baec24cd9da3e87271a14dad0abdbc5318`;
the final status-only SHA is
`b9a4622ebe7467a959a66b790008ec0b40f9dc589db7d48e791eb5df905f8e8e`.
Claim: the RSS measurement protocol is repaired on paper. Status: E1 frozen,
implementation in progress; Packet 2 remains `NO-GO`. Optimizer output:
absent. Clay door: none.

## 2026-09-05: Packet 2C durability and audit-only contract frozen

Three hostile rounds closed the scratch contract before implementation. A real
`mkdirat`/rename/`openat` reproduction proved that pathname-only directory
creation cannot defeat a same-privilege replacer in the adoption gap. The
protocol now states an exclusive-parent precondition for that interval and
retains post-open descriptor anchoring and componentwise race tests. It also
adds every missing containing-directory fsync, explicit before/after
`OSError`/`KeyboardInterrupt`/`os._exit` matrices, attainable post-close fault
semantics, a complete descriptor-I/O inventory, and an audit loader that is
permanently non-authoritative.

The final matrices lock 360 atomic-writer cases and 204 cleanup/lifecycle
cases. The third reviewer voted `GO` on candidate SHA
`7666e3f33f0880141a1e761fc1503e026c12dcef13072850079a894e2bec872e`;
the final status-only SHA is
`582c44e437df8390d2535693754464602ec9d68b43d0429e9092e9afee2f0100`.
Claim: Packet 2C is an executable E1 durability preregistration. Status:
implementation blocked until Packet 2B acceptance. Optimizer output: absent.
Clay door: none.

## 2026-09-05: Packet 2B implementation held at NO-GO; repair frozen

The uncommitted Packet 2B implementation was preserved rather than repaired in
place. Its exact type/model/evaluator/test hashes are `2553f48b...`,
`3ec9cc06...`, `eaecd2fb...`, and `4bf6932b...`. Earlier slices had passed
51 inherited evaluator tests, 28 direct hostile resource tests, 105 adjacent
tests, and 15 focused Amendment 2 process tests. An intermediate test version
passed 94 tests in `106.83s`, but the final held test bytes changed afterward
and were not rerun. The exact held file collects 94 tests and passes strict
mypy; Ruff still reports two `B904` findings.

Hostile replay proved the held implementation could authorize two arbitrary
caller-created capabilities and relabel a released but live backing owner.
Inspection also found unregistered real I/O views and a vacuous physical-byte
maximum. The RSS harness admitted unreachable failure pairs, lacked exact
worker/process/command binding, mishandled valid failure responses, and did not
close all bounded-IPC and cleanup paths. These findings overrule every earlier
green subset; Packet 2B remains `NO-GO`.

The implementation-repair protocol took three review rounds. Candidate hashes
`5996306b...` and `4be161bf...` were rejected for, respectively, four and then
four further executable-contract defects. Both independent reviewers returned
`GO` only on the 639-line candidate
`273c16d1a119d34f5d27ca0a3f8837a09156e4638df13a669ca93956dc78cefe`.
The frozen status-only artifact has SHA
`5117cce3608ab26bbddf55ca0d9c041a2234f2af11f3f128347282945606938b`.

The repair freezes a private one-shot authority commit; invalidation of all
prior capabilities before every later evaluator call; compatibility with exact
result reconstruction before that invalidation; registry-managed actual I/O
aliases and weak-reference lifetime evidence; permanent role history; a live-
record `2F` overlap gate; and exact Amendment 2 wire, provenance, EOF,
shutdown, cleanup, and RSS behavior. No mathematical output, schedule,
threshold, optimizer geometry, public result schema, or fifth path may change.

Claim: Packet 2B has a frozen repair contract, not an accepted implementation.
Status: E1 repair protocol frozen; implementation checkpoint NO-GO.
Classification: calibration infrastructure. Optimizer output: absent. Clay
door: none. Next falsifiable gate: implement R1 authority/registry changes,
then R2 RSS-harness changes serially and pass every exact hostile and science-
parity gate without weakening the frozen contract.

## 2026-09-05: Packet 2B R1--R4 accepted after hostile evidence repair

The authority/registry implementation first proved the held public capability
forgery and owner-role relabel behavior red, then repaired them without changing
the numerical map. The first candidate passed 53 focused, eight exact-science,
and 105 adjacent tests, but hostile review found missing receipt, alias,
atomicity, and physical-record mutants. A tests-only repair raised the focused
gate to 65 passes and final collection to 157 tests. The production hashes did
not move.

The resulting exact pins are `types.py` `27a7956a...`, unchanged models
`3ec9cc06...`, evaluator `67125c43...`, and tests `e893c891...`. They implement
call-bound one-shot authority, invalidate the prior capability before any later
evaluator call, preserve exact reconstructed-result geometry before that event,
route actual checkpoint I/O through registered full and slice views, retain
live-owner semantic history, and prove the terminal reload/output `2F` overlap
from actual records. Independent hostile and mathematical review found no
remaining R1--R4 bypass after the test-only closure.

Root exact-command replay caught one final protocol error before promotion. The
two frozen non-RSS commands omitted the five environment assignments required
by the module-autouse RSS coordinator, so they failed in fixture setup with 92
and 149 deselections respectively. Amendment 3 adds only those five exact
assignments. Its first candidate `0373f9aa...` was rejected for incorrectly
copying the 92-deselection count to both commands. Both reviewers accepted the
corrected candidate `71000169...`; the frozen status-only SHA is
`ebdab621f50c25e15f4cef3c6e9eaf9b0e4352d3f4c2f07634c2d12586019808`.
Root corrected-command replay passed `65/65` focused cases and `8/8` science
cases with the exact 92 and 149 deselection counts.

Claim: R1--R4 are implementation-verified at the pinned hashes. Status: T2/C2
accepted slice; Packet 2B remains NO-GO until R5 passes. Classification:
calibration infrastructure. Optimizer output: absent. Clay door: none. Next
falsifiable gate: repair the Amendment 2 process/RSS harness without changing
the accepted R1--R4 or science hashes.

## 2026-09-05: Packet 2B accepted after live process-path closure

R5 did not pass merely because its first complete module run was green. Test
SHA `1f56584b...` passed 357 tests but a hostile real-path injection escaped
after one worker endpoint closed, leaving the child alive and three handles
open. Its cleanup-only failure was also labeled pre-start, and the shutdown-
failure variant was never emitted. Test SHA `4ffa3892...` routed faults through
the real launcher and harness and passed 363 tests, but reviewers rejected its
non-immediate HWM sample and its request-failure/fixture-teardown composition.
Test SHA `eb403fd8...` repaired both but established the absolute deadline only
after spawn, outside the frozen ordering.

Both reviewers returned `GO` only on final test SHA
`ce8da3e9cb0fc1f6bad223d10a743a1a642b807eceb9d63b65c8f97725894940`.
One absolute deadline now precedes the pre-start hook; the launcher HWM sample
is immediately followed by the actual `Process.start()` and is never reset.
All 56 lifecycle cases use real launcher/harness paths. All 144 ordered union-
discriminator substitutions, reachable phase/code pairs, command/process
identity substitutions, ten close actions, eight terminate/reap/kill actions,
bidirectional bounded completion failures, shutdown reporting, repeated close,
and fixture cleanup are executable and leave no hidden rescue as acceptance
evidence.

The final isolated RSS deltas were `8,988`, `41,896`, and `93,556 KiB`, above
unchanged thresholds `5,508`, `21,060`, and `46,980 KiB`. Exact paired science,
coordinator HWM, PID/PPID, `spawn`, job, and variant checks passed first. Root
replayed the authoritative module: `364 passed in 136.37s`. Independent hostile
replay passed the same 364 tests in `138.17s`. Root Ruff, formatting, strict
mypy, and diff checks passed. Production hashes remain exactly the accepted
R1--R4 pins.

Claim: Packet 2B is implementation-verified finite-dimensional calibration
infrastructure. Status: T2/C2 accepted; Packet 2B closed. Optimizer output:
absent. Clay door: none. Next falsifiable gate: implement frozen Packet 2C
scratch durability and audit-only inspection without changing Packet 2B
scientific or resource evidence.

## 2026-09-05: Packet 2C implementation base activated after five rejected candidates

Packet 2C did not become executable merely because Packet 2B closed. The frozen
durability document still said implementation was blocked and that its base was
not frozen. Two independent readers also found that its full evaluator command
omitted the five one-thread values required by the accepted module-autouse RSS
fixture. The literal command failed before any Packet 2C assertion. Its generic
"capability registration" language also needed to bind to the accepted private
clean-exit receipt, reservation, exact-result construction, digest-recomputed
commit, rollback, and next-call invalidation sequence; it does not authorize a
public registration method.

The first amendment candidate, `e4b33742...`, was rejected when root found that
UV could not acquire a lock in the read-only default cache. Candidate
`0c47e57a...` supplied a writable cache to the evaluator command and passed
`364` tests in `168.73s`, but review found the same launcher defect in every
remaining UV command. Candidate `16a987ae...` corrected the complete block; it
was rejected because the inherited repository-wide formatting command listed
`42` unrelated files outside the four-path ownership set. Candidate
`bea79378...` narrowed that one target and passed `364` evaluator tests, `105`
adjacent tests, Ruff, owned-file formatting, strict mypy, diff, and both
scanners. It was still rejected because the first frozen zero-return source
search found the accepted defensive `isinstance(array, np.memmap)` predicate.

Candidate `735d89b4...` classified exactly that one rejecting type reference and
kept every construction/storage use forbidden. Complete OS-call review then
found two accepted-baseline `os.fsync(adapter.root_fd)` calls in evaluator
orchestration rather than the mutable adapter. That candidate was rejected too.
The final candidate, `70296fb9...`, records them as mandatory Packet 2C repair
seams at their exact post-checkpoint-cleanup and post-precleanup-removal stages.
They are not grandfathered; either direct call surviving final review is a
failure.

Both reviewers returned `GO` only after the final candidate bound commit
`0799f013...`, seven governing documents, and the four accepted Packet 2B hashes;
preserved the exact four-file ownership boundary and all Packet 2B science and
resource evidence; passed the corrected verification block; matched both
scanner outputs byte-for-byte to the accepted baselines; and classified every
source-search result. The Python and Pydantic scan hashes are respectively
`5a7ff752...` and `2b9e7fb2...`. The status-only frozen amendment has SHA-256
`c85398517a6dca66ca4cedeba98d44a4a5b62208b62d03d6f685e8f73087eccd`.

Claim: Packet 2C now has a frozen, independently reviewed activation contract.
Status: E1; implementation authorized only in `types.py`,
`g2_optimizer_models.py`, `g2_optimizer_evaluator.py`, and
`test_g2_optimizer_evaluator.py`. Classification: calibration infrastructure.
Optimizer output: absent. Clay door: none. Next falsifiable gate: implement the
frozen descriptor, durability, crash-state, cleanup, and audit-only loader
contract without changing any accepted Packet 2B scientific or resource result.

## 2026-09-05: Packet 2C rejected implementation converted into a frozen repair contract

The first Packet 2C implementation at `abb74cb` remained rejected despite
`1132` green evaluator tests and `105` green adjacent tests. Hostile review
showed that those tests could pass while raw writes bypassed Packet 2B
authority, lifecycle rows reused the wrong starting state, qualification
bypassed the public evaluator, syscall evidence trusted labels, raw hashes used
the artifact under test as their oracle, failure schemas lost reachable cleanup
errors, and exact matrix and duplication ownership were not locked.

No code was repaired from that moving target. A paper-only implementation
repair was iterated through ten read-only review rounds. Each NO-GO became a
frozen negative gate: failure-record preparation and atomic-write failures,
primary alias/descriptor cleanup, exact alias spans and release order,
descriptor identity and close order, accepted-state digest placement,
checkpoint/segment/reverse coordinate injectivity, semantic zero/terminal/
first/interior/last restrictions, final history validation, successful-call
coverage, cleanup-as-secondary rules, parent-only crash evidence, innermost
nested ownership, distinct lifecycle operations and finalization postchecks,
and singleton failure-record coordinates.

Both reviewers returned GO only on candidate SHA
`a634094862c3a76f6b1c9e821a28ada3eb265fa796c20b2a1dbbb482636b2913`.
The sole subsequent change froze the status, producing final contract SHA
`b71c61e7730eb6faca9c123a22e4e1eea30dd346a2e2c65cca2455e089950237`.
The contract binds seven exact matrices (`360/204/108/38/24/15/274`), a
successful-point digest `ca455a84...`, and `162` mutation records with digest
`8e480e8d...`. The canonical N=6 fixture separately binds optimized request
bytes, accepted projected bytes, three raw checkpoints, context, schedule, and
manifest.

Claim: Packet 2C now has an implementation-ready repair contract. Status: E1
frozen contract; implementation unverified. Classification: calibration
infrastructure. Optimizer output: absent. Clay door: none. Next falsifiable
gate: implement only the four owned paths, pass the full frozen verification
block, and obtain two new hostile source-level GO votes on identical hashes.

## 2026-09-05: Packet 2C green Repair 1 implementation rejected; Repair 2 frozen

The Repair 1 implementation was not accepted despite `1705` green evaluator
tests. It is preserved at `7d91890390f75ef483ecd9192b16456dd2dcde7f`, with
four exact source/test hashes bound in Repair 2. Two hostile reviewers showed
that the public audit loader admitted a gapped raw suffix and trusted serialized
lifecycle state, public matrices called a private adapter, path and digest
assertions reused lexical or production authority, descriptor cleanup evidence
was incomplete, lifecycle assertions were broad, matrix digests were detached
from actual parameter sources, and many mutant IDs changed no live behavior.

Repair 2 was paper-only and required five candidate rounds. `69000e43...` was
rejected for an obsolete historical diff gate, conflated abrupt progress,
unobservable live-receipt claims at a disk boundary, missing focused selectors,
and a nonexecutable lexical-path prohibition. `45175720...` was rejected because
its AST anchor omitted earlier Packet 2C helpers and its writer/lifecycle/
cleanup child token remained too broad. `7716ad85...` closed those but omitted
eight abrupt segment-adoption cases and forced a needless `types.py` edit.
`a7fbc3c2...` closed both and had one stale four-files-must-change sentence.
Both reviewers returned GO only on `540bf1cd...`; the status-only freeze has
final SHA `5fd8377ac2137e3de57d1a83e30a8853a90036d15efd27854391d900da53ec4b`.

The final contract adds complete audit grammar and derived durable failure
state, public qualification/component execution, a test-owned descriptor
oracle with a full-region AST ban on lexical evidence, exhaustive same-process
and abrupt-child descriptor proof, exact `204`-row lifecycle forensics, actual
pytest-source membership for all seven matrices, and a live behavioral burden
for all `162` mutants. Eight red-first reproductions bind the defects to the
rejected commit before repair.

A hard stop now governs this infrastructure branch: one serial Repair 2 code
attempt, then either two exact-hash hostile GO votes and immediate transition to
the G2 optimizer, or a preserved NO-GO and explicitly non-production scientific
reconnaissance. No Packet 2D will be opened. This keeps the certification work
subordinate to the actual Navier--Stokes program.

Claim: Repair 2 has a frozen implementation contract, not an accepted
implementation. Status: E1. Classification: calibration infrastructure.
Optimizer output: absent. Clay door: none. Next falsifiable gate: repair the
recorded nonempty subset of the four permitted files once and obtain two
independent source-level GO votes without scientific or scope drift.

## 2026-09-05: Packet 2C Repair 2 rejected after 2,059 green tests; branch parked

The single bounded implementation candidate passed `2059/2059` evaluator
tests, `105/105` adjacent tests, an exact `162/162` mutant selection, all seven
reported matrix digests, strict mypy, Ruff, owned formatting, scanners, and diff
checks. It is preserved at
`f2921fd250a4153d1416dcc093237f3ac145761f`. The exact model, evaluator, and test
hashes are `6ca4d597...`, `13235334...`, and `47f04417...`; unchanged
`types.py` is `8866e4b2...`.

Both hostile reviewers nevertheless returned NO-GO and independently
reproduced two production defects. Failure-forensics construction overwrote
expected raw metadata with observed corrupt bytes, laundering corruption into
internal agreement. Artifact-only lifecycle derivation did not bind the
failure point and position to the retained transition, so a coherent cotamper
passed strict validation and public audit.

The green suite also remained self-oracled in several contract-critical places:
anchors opened after the call, no per-row exact descriptor-role multiset,
partial rather than complete `204`-row lifecycle assertions, globals rather
than captured pytest memberships for five matrices, scenario/copy/test-local
mutants inside the claimed live `162`, and hard-coded qualification construction
counters. Root's pre-review source concerns were therefore confirmed rather
than closed.

The agreed stop rule is now enforced. Packet 2C is parked rejected; no Repair 3
and no Packet 2D. The next work returns to fluid mechanics through explicitly
non-production G2 reconnaissance. Only accepted Packet 2B numerical/science
evidence may be used. Scratch artifacts from Packet 2C are nonauthoritative,
and any optimizer output must be labeled numerical reconnaissance, not a
theorem, regularity proof, blowup proof, or Clay-case progress.

Claim: Packet 2C is accepted. Status: false. Claim: the bounded infrastructure
pass is complete. Status: rejected and archived. Classification: calibration
infrastructure. Optimizer output: absent. Clay door: none. Next falsifiable
gate: run one fresh-scratch, non-production G2 reconnaissance case and assess
its numerical convergence and depletion observables without using disk audit
authority.

## 2026-09-05: first in-memory G2 ascent reconnaissance completed

The checkout contained no iterative G2 optimizer after Packet 2C was parked.
The smallest scientific closure therefore used the accepted Gate 8B full-
history state/adjoint directly and never imported the rejected Packet 2C
evaluator. Commit `800fb14d98997447bbf0953a13edf5dda50b72af` added an
in-memory-only projected H1 ascent runner for the preregistered nonlinear
sentinel: `N=24`, `nu=0.01`, `E0=37`, `T=0.015`, `dt=0.0005`, 30 forward
steps, `ell=1/(2*pi)`, and five accepted optimizer steps.

The objective sequence was `36.61406810279782`, `37.29356884557428`,
`37.768939045927574`, `37.99450591007526`, `38.03038626538484`, and
`38.05088888010808`. Accepted alphas were `0.19804026957344473`,
`0.25840172395551386`, `0.42461629083985153`, `0.2233111834690931`, and
`0.1571173251542034`. Trial counts `(1,1,1,2,2)` exercise actual Armijo
rejection and halving. The maximum accepted enstrophy error was
`1.1522314633947557e-15`; the maximum slope/Riesz error was
`1.1135682455703562e-14`.

Hostile review numerically cross-checked the full-history adjoint against the
forward tangent at relative error `8.59e-16`, an unconstrained centered
difference at `2.44e-9`, and the first retracted centered difference at
`5.99e-10`. It still rejected the first commit because thread-count drift
changed low result bits and the typed result admitted forged success records.
Repair `738059918ef61d18b423fe20d71597a5f2263631` froze the bootstrap and live
one-thread environment and reconstructed Armijo and iteration evidence. A
second review found the remaining trial-index-25 false pass. Final repair
`acccf891dbce55bb12486cc4e42a1b8648c79a73` closed the index and trial-count
boundary and received hostile GO.

Root reproduced `33 passed`, Ruff, targeted mypy, and result JSON SHA-256
`dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b`.
The numerical sequence did not change across either evidence repair. No disk
checkpoint, scratch audit, optimizer resume, or authoritative artifact exists.
The run stopped at an iteration cap and did not test convergence. It also lacks
resolution/timestep comparison and the frozen trajectory/depletion diagnostics.

Claim: five deterministic fixed-enstrophy ascent steps exist for this N=24
discretization. Status: reproduced non-production numerical observation.
Classification: calibration reconnaissance. Optimizer output: in-memory only.
Clay door: none. Next falsifiable gate: higher-resolution/half-timestep endpoint
reevaluation plus trajectory/depletion diagnostics; reject the direction if
the observed gain is not stable.

## 2026-09-05: G2 fixed-field spatial and timestep components passed at E1

Commit `10d29226984ac4300a987e853d08773bdf549cc3` added the next bounded
check without authorizing Gate 8C production or reviving Packet 2C. The runner
reconstructed the same initial and fifth accepted `N=24` fields in memory,
transferred their retained Fourier coefficients exactly to `N=48`, and
reevaluated those fixed bytes. It did not optimize at `N=48`. The three
configurations were the original `N=24`, `dt=0.0005`, 30-step run, an `N=48`,
`dt=0.0005`, 30-step spatial reevaluation, and an `N=48`, `dt=0.00025`,
60-step temporal reevaluation, all at `nu=0.01`, `E0=37`, and `T=0.015`.

The canonical raw-byte SHA-256 identities were

```text
source initial N24
4d0e71c193f2df09634e0deb9538aa6908a6ce6b8014407310b681b2e308cf03
source accepted iteration 5 N24
83016e8493f32016211e8e1c8a95dfc354faf81f075995fbcfc05c6d350e57fa
transferred initial N48
4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d
transferred accepted iteration 5 N48
760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99
```

The six terminal-enstrophy evaluations were

```text
field                         J_coarse             J_spatial            J_temporal
initial              36.61406810279782    36.61406810279782    36.61406810279841
accepted iteration 5 38.05088888010808    38.05088944807729    38.05088944810164
```

The initial-field spatial relative difference was exactly zero and its
timestep relative difference was `1.6107209639341018e-14`. The fifth-field
spatial and timestep relative differences were `1.492656854228931e-8` and
`6.399403511371393e-13`. The corresponding endpoint uncertainty amounts were
`5.897504706808832e-13` and `5.679935597413532e-7`. The coarse, spatial, and
temporal fifth-minus-initial gains were `1.4368207773102597`,
`1.4368213452794691`, and `1.4368213453032297`. Thus the temporal gain was
positive and exceeded the combined uncertainty `5.679941494918239e-7` by
`1.4368207773090802`, a ratio of `2529641.1003330452`. Transfer enstrophy was
preserved exactly; the initial and fifth target-relative transfer errors were
`1.9203857723245952e-16` and `9.601928861622976e-16`. The complete result JSON
SHA-256 was
`a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db`.

The first hostile review returned NO-GO even though it reproduced the numbers.
The implementation evaluated all three initial-field objectives before it
validated the fifth source identity, transferred-field identity, and transfer
gates. It also did not independently capture that the spatial and temporal
calls for a given field received identical `N=48` raw bytes. That violated the
claimed preflight boundary and left an avoidable false-evidence path.

Repair `b81a4a9a4ce61dc6f9c6bdaa9bb79c259157cdc8` moved validation of the
reconnaissance result, both source fields, both transferred fields, and every
transfer predicate ahead of all six PDE objective calls. Mutation tests now
show every identity or transfer failure makes zero objective calls, including
fifth-field drift before any initial-field integration. A six-call capture
also proves identical `N=48` bytes reach each field's spatial and temporal
integrations, while a coherent numerical failure remains representable as
`passed=false`. The repair preserved all field, result, and old reconnaissance
hashes. Independent rereview returned GO. Root reproduced the repair-specific
`21` tests, complete focused `92` tests, Ruff check and format, targeted mypy,
and `git diff --check`. Documentation commits `d1b790a` and `f70f39b` sealed
the record and corrected the evidence label from E2 to E1.

This passes only the spatial- and timestep-refinement components for two fixed
finite-dimensional fields. The hashes are drift sentinels bound to the sealed
commits, not independent authentication. No refined-grid optimization,
optimizer convergence, trajectory-level mechanism, continuum limit, regularity
result, blowup result, or Clay-case progress follows. E1 is the highest honest
level until the frozen trajectory balance, identity, CFL, Lu--Doering,
spectral-tail, and depletion diagnostics pass.

Claim: the fixed `N=24` initial and fifth accepted fields retain a positive
terminal-enstrophy separation after exact `N=24`-to-`N=48` transfer and
half-timestep reevaluation. Status: reproduced E1 non-production
finite-dimensional numerical observation. Classification: calibration
reconnaissance. Clay door: none. Next falsifiable gate: freeze and run the
trajectory balance, spectral-tail, and depletion diagnostics on exactly these
field identities and configurations; reject on any failed identity, balance,
tail, or refinement gate.

## 2026-09-05: exact E3 no-go for instantaneous quartic strain coercivity

The pressure-Hessian regularity line produced a theorem-level negative result,
not a regularity estimate. For a smooth incompressible solution on
`T^3=[0,2pi)^3`, write `G=grad u`, `S=(G+G^T)/2`,
`Omega=(G-G^T)/2`, and
`H_dev=Hess p-(Delta p/3)I`. Define

```text
F4(u) = (1/4) integral |S|^4,
N4(u) = -integral |S|^2 S:(S^2+Omega^2+H_dev),
D4(u) = integral [|S|^2 |grad S|^2+2 sum_j(S:partial_j S)^2].
```

The exact material strain equation and pressure Poisson equation give

```text
D_t S=-(S^2+Omega^2)-Hess p+nu Delta S,
Delta p=-tr(G^2),
dF4/dt=N4-nu D4.
```

The scalar pressure trace drops pointwise because `tr S=0`, transport drops
after periodic integration, and integration by parts makes `D4>=0`. The
earlier global quadratic identity `integral S:H_dev=0` therefore does not by
itself extend to a coercive quartic pressure cancellation. Importantly, `N4`
in this packet is total Euler strain production from `S^2`, `Omega^2`, and
`H_dev`; it is not the pressure contribution alone.

The exact witness is a smooth real mean-zero divergence-free trigonometric
polynomial. After Hermitian completion, its five listed positive modes are

```text
(1,0,0):(0,-1,-1)
(0,1,0):(-1,0,-1)
(0,0,1):(-1,-1,0)
(1,1,0):(-1,1,-1)
(1,0,1):(-i,-i,i)
```

Its support contains the determinant-one basis `e1,e2,e3`, so its lattice
rank is three. The two active triads through `(1,0,0)` connect all five
vertices only after each conjugate pair `{k,-k}` is identified. The raw signed
triad hypergraph has conjugate components and is not claimed connected. Exact
Leray projection confirms that the connecting interactions are nonzero:
the Euler RHS coefficients are `(0,0,-2i)` at `(1,1,0)` and `(0,-2i,0)` at
`(1,0,1)`.

Complete Gaussian-rational convolution gives

```text
N4(v)/(2pi)^3 = 2038/15,
D4(v)/(2pi)^3 = 774.
```

An independent projected-Euler construction differentiates `F4` to the same
`2038/15`, and an independent direct-Laplacian construction gives `-774`.
Parity and homogeneity give `N4(av)=a^5 N4(v)` and
`D4(av)=a^4 D4(v)`. Consequently, for every finite `C>=0` and `nu>0`,

```text
a > C nu (5805/1019)
```

violates the proposed universal statewise estimate `N4(av)<=C nu D4(av)`.
For `C=1`, let `u^(a)(t)` be the local smooth Navier--Stokes solution with
initial datum `u^(a)(0)=av`; its initial `F4` derivative is positive whenever
`a>nu(5805/1019)`. This is an initial local-solution statement, not an invalid
amplitude scaling of one fixed-viscosity trajectory.

Root caught one implementation defect before sealing. `_matrix_product` used
built-in `sum(..., start=ZERO)`, where `ZERO` is a two-tuple Gaussian rational.
Python concatenated those tuples instead of adding complex pairs, while a
downstream `_gadd` could read only the first pair. The implementation was
replaced by explicit `_gadd` accumulation, and every constant was recomputed
from scratch. The corrected exact values remained `2038/15`, `774`, projected-
Euler `2038/15`, and Laplacian `-774`.

Independent numerical pressure solves on dense Fourier grids `N=12`, `16`,
`24`, and `32` each returned the displayed values
`N4/(2pi)^3=135.86666666666667` and `D4/(2pi)^3=774`; no stronger numerical
tolerance is claimed. The first review also corrected the connectivity wording
from the raw signed graph to the conjugate-pair interaction graph and required
the two nonzero projected connecting coefficients above. Commit `bd6d6eb`
created the exact packet, and `d9b0582` sealed the total-production scope,
connectivity, and local-solution formulation. The packet alone passed `16`
tests; with adjacent B199 it passed `25`. After `d9b0582`, root reran the
packet with `16 passed`, Ruff, mypy, and canonical summary verification. The
replayable evidence is the [proof](../proofs/quartic-strain-pressure-coercivity-no-go.md),
[research record](quartic-strain-pressure-coercivity-no-go.md), and
[packet README](runs/quartic-strain-pressure-coercivity-no-go/README.md).

This exact continuum result refutes one proposed universal instantaneous
quartic Lyapunov route. It supplies no all-data bound on a continuation norm,
does not refute every pressure-Hessian depletion mechanism, and is not a Clay
solution. The Tao oracle remains mandatory: the exact identity uses the true
local material-gradient equation and pressure Poisson source, but the failed
statewise inequality already fails on true Navier--Stokes. The surviving A/B
target is a trajectory-dependent signed pressure-alignment estimate that both
controls a named continuation norm and fails for Tao's averaged operator for
an explicitly identified structural reason.

Claim: no finite universal constant `C` can make
`N4(u)<=C nu D4(u)` hold instantaneously for every smooth divergence-free
periodic state. Status and evidence: exact E3 theorem-level no-go at the
certified initial instant. Classification: route-elimination calibration, not
destination. Clay door: none. Missing implication to A/B: there is no
trajectory-dependent or time-integrated all-data estimate controlling a
continuation norm. Falsifier for this checkpoint: any exact identity, witness,
artifact-hash, or clean-replay failure. Falsifier for the surviving direction:
an exact sign-changing trajectory witness, circular dependence on the
continuation norm, or an argument that also applies unchanged to Tao's averaged
operator. Next active exact-analysis checkpoint: freeze the signed
trajectory-dependent pressure-alignment functional and its Tao negative-oracle
test before any numerical search.

## 2026-09-05: G2 fixed-field trajectory and depletion diagnostics sealed at E1

Commits `eaa5646194c056d43703ab8f80695429dc24f48c` and
`2a0ecc84b815f4b5edfce93110d3e0debd3060d2` added and hardened an in-memory
trajectory diagnostic for the sealed reconnaissance result
`dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b`
and fixed-field result
`a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db`.
The final diagnostic JSON SHA-256 is
`2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69`.

Both once-projected `N=48` fields were integrated on `[0,1)^3` with
`nu=0.01`, `E0=37`, `T=0.015`, `dt=0.00025`, and 60 IFRK4 steps. All 61
endpoint structure, Fourier/direct derivative, chi, CFL, and Lu--Doering gates
passed. All 30 even Simpson prefixes passed separately for each field. Maximum
K/E prefix residuals were `8.235895838870262e-13` and
`4.744151174872458e-13` for the initial field, and
`1.9879318339651812e-12` and `6.389454069254421e-13` for the fifth field.
Maximum CFL was `0.03357880127858375`; maximum Lu--Doering ratio was
`3.839853552694686e-08`.

Terminal enstrophies were `36.61406810279841` and `38.05088944810164`.
Their difference `1.4368213453032297` decomposed as initial difference
`-2.842170943040401e-14`, extra integrated signed stretching
`1.7762043987318958`, and extra viscous loss `-0.3393830534287622`, with
closure residual `1.2434497875801753e-13`. The accepted field had lower
endpoint `chi_mag` but much larger `chi_cancel`: at `t=0`,
`0.13185627705006542` and `0.7722503709325261` versus
`0.1535704654427022` and `0.1146764961646906`; at `T`,
`0.13009468310226402` and `0.818445073097123` versus
`0.15154642888734896` and `0.23781932051203097`. Thus reduced sign
cancellation is the larger observed distinction in this finite balance. This
does not identify pressure causation.

The fifth trajectory's earliest enstrophy peak remains the terminal sample at
`T=0.015`. Its terminal tail and strict-exterior fractions were
`9.635206292463162e-10` and `4.546186017244353e-12`; the corresponding
initial-field values were `1.5490937371755504e-26` and
`3.0624715017306342e-33`. These are record-only N=48 values, not a resolution
gate or high-mode theorem.

Hostile review caught replayable-certificate defects in the first commit:
self-trusted Lu--Doering and direct-derivative values, a co-tamperable projected
state hash, incomplete spectral sanity, a wrong degenerate-chi verdict, and an
omitted domain label. The repair preserved every scientific number. Writer
verification passed the 30-test diagnostic suite and 92 adjacent tests; hostile
review passed all 122 together; root replay passed the 30 diagnostic tests.
The [full audit](g2-trajectory-depletion-diagnostics.md) records all gates,
endpoint chi/tail values, hashes, and scope.

Claim: the accepted fifth field has a reproducible positive terminal-enstrophy
separation whose finite-window balance is accounted for by extra signed
stretching partly offset by extra viscous loss. Status: E1 non-production
finite-dimensional diagnostic observation. Classification: calibration
reconnaissance. Clay door: none. No cascade generation, causal depletion,
continuum convergence, or Clay implication follows. Next falsifiable gate:
preregister a longer fixed-field continuation with independent spatial and
timestep refinement, locate an interior fifth-field enstrophy peak, and reject
the peak/cancellation interpretation if it drifts beyond the combined frozen
refinement uncertainty. Only after that gate may generation metrics be defined.

## 2026-09-06: G2 post-horizon checkpoint closes negative at E1

The frozen two-field, six-configuration campaign completed all twelve
strict-dealiased IFRK4 trajectories through `T=0.12` on commit `ff2102c`.
Every instantiated run-level numerical and resolution gate passed. In each of
the six accepted-field searches, every sampled direct enstrophy derivative on
the frozen search interval remained positive and its minimum occurred at the
terminal sample. Therefore none contained the preregistered
positive-to-nonpositive bracket. The `N96/h2` terminal value was
`27.18808464382576`. Event-dependent aggregate refinement gates were not
instantiated. The campaign status is `candidate_scientific_failed`, with Clay
door none.
The full record is
[g2-post-horizon-scientific-failure.md](g2-post-horizon-scientific-failure.md).

The public replay completed all twelve runs and reproduced the 36 deterministic
trajectory artifacts byte-for-byte. The original and replay tree digests are
`ee07335b0b333c070050eddab4cb26cd8f0bb0dc14551b7731b7af8faade4810`
and `4197717ebe356cf8b9a693a420bd93a3be7751b907c1ba7dd0c861d9c214a8c0`.
The pass-only E2 seal is inapplicable to a negative campaign. Independent
verification attempts and their machine-zero/conjugate-mode comparator defects
remain recorded as limitations; no independent seal was published.
The final accepted-role-only diagnostic was interrupted without a returned
audit object after documentation-only changes made the checkout dirty. It was
diagnostic-only and E2-ineligible from the outset, so no scientific status or
evidence tier depends on it.

The conditional Door-D bridge is now explicit. For dyadic localized windows on
one exact smooth periodic trajectory, unbounded
`limsup_J product_(j<J)(2 eta_j)` and summable
`sum_j tau_j 4^(-j)` force unbounded `L3` at a finite accumulation time. The
missing object is an all-generation return/trapping theorem with one datum,
cutoff-uniform tail/exterior control, and reconstruction on the same exact
trajectory. Finite DNS cannot supply that quantifier.
The derivation and required CAP object are in
[post-horizon-theorem-bridge.md](post-horizon-theorem-bridge.md), with the
concise conditional proof in
[nested-window-door-d-criterion.md](../proofs/nested-window-door-d-criterion.md).

An exploratory ledger reduction found no global-centroid factor-four scale
increase by `T=0.12`: `max x(t)/x(0)=1.8923161825206036` for
`x=P/(2E)`. This is not a retained-state recomputation. The next numerical
design is a separate E1 `N=48`, `dt=0.00025`, `T=0.20` accepted-field raw-bracket
locator. Its design is not executable until its implementation, tests, command,
and authorization hashes are inserted and the final plan hash is recorded.
The two records are
[g2-post-horizon-retained-discriminator-e1.md](g2-post-horizon-retained-discriminator-e1.md)
and
[g2-accepted-field-peak-location-reconnaissance.md](g2-accepted-field-peak-location-reconnaissance.md).

## 2026-09-06: exact pressure--Riccati depletion route closes negative

The instantaneous scalar pressure-depletion candidate from section 5 of the
post-horizon bridge is now sealed as an exact no-go. For

```text
r=R/E,
Qcal_nu=(Q_p+nu Q_nu)/E+nu r P/E,
```

the true periodic Navier--Stokes identity is `r'=Qcal_nu-r^2`. Independent
Gaussian-rational convolution on the existing connected rank-three witness
gives, per torus volume,

```text
E=18, P=60, R=4, DR[N]=536/3, DR[Delta v]=-16.
```

The direct directional splits are `168-472/3+168=536/3` and
`-8+0-8=-16`. The separately assembled material splits are
`168+32/3=536/3` for strain square plus signed pressure Hessian and
`-16+0=-16` for the two viscous terms. Direct enstrophy derivatives also give
`4=R` and `-60=-P`.

On `u=A v`, `Qcal_nu/r^2=201-3 nu/A`, so every dangerous-region statewise
bound below `theta=201` fails at large amplitude. On `u=-A v`, `r_+^2=0`
while `Qcal_nu=(268/27)A^2+(4/27)nu A`, so the literal all-state proposal
fails for every finite `theta`. Exact sufficient violating amplitudes are
included in the certificate.

Claim: one universal instantaneous scalar Pressure--Riccati closure is false.
Status/evidence: exact E3 theorem-level route elimination. Clay door: none.
Missing implication to A/B: no trajectory-dependent or time-integrated signed
pressure corrector controls a continuation norm. Falsifier: any failure of the
exact identity, convolution values, canonical artifacts, hash summary, or
copied-root replay. The next admissible analytic target must depend on the
trajectory or time integration and must name true pressure-Poisson structure
absent from Tao's averaged operator.

## 2026-09-06: pressure--Riccati obstruction persists for a turnover-window

The initial-time loophole in the exact factor-201 no-go is now closed. For the
true periodic Navier--Stokes solution launched from \(+A v\) or \(-A v\), the
rescaling \(u_A(t)=A U^{\nu/A}(At)\) is exact. It sends \(r\) to \(A r\),
\(\mathcal Q\) to \(A^2\mathcal Q\), and an interval of fixed nonlinear
turnover time to \([0,c/A]\).

At zero rescaled viscosity, the positive-ray margin is exactly
\(4(201-\theta)/81\), and the negative ray has \(r=-2/9\) and
\(\mathcal Q=268/27\). Uniform local \(H^5\) existence and convergence to
Euler in \(C([0,c];H^3)\) preserve those strict signs for small \(\nu/A\).
Hence the failed instantaneous bound remains false at every time in the
initial turnover window, and its unweighted integrated excess is order \(A\),
versus the constant allowance's order \(A^{-1}\).

Claim: the same universal unweighted pressure--Riccati estimate fails on a
fixed positive interval in rescaled nonlinear time. Status/evidence: theorem-level
exact covariance and rational margins plus a standard local analytic lemma;
canonical replay sealed with this checkpoint. Clay door: none. Missing implication to
A/B: no order-\(A\) endpoint/storage functional or other trajectory-dependent
pressure mechanism has been found. Falsifier: failure of source
authentication, a covariance exponent, an exact margin, or the uniform local
inviscid-limit lemma. Next gate: test a scale-critical endpoint or storage
corrector and identify the term absent from Tao's averaged equation.

## 2026-09-06: pressure--Riccati kinetic-ball endpoint escape closes

The turnover-window result allowed an endpoint corrector to grow with the
amplitude-dependent kinetic radius. A new exact integer-frequency family
removes that freedom. Fix `a, nu > 0`, let

```text
eta_n=a/(nu n),
V_s=Delta V+eta_n N(V),  V(0)=-v,
u_(a,n)(t,x)=a V(nu n^2 t,nx).
```

For positive integer `n`, this is an exact solution of the true periodic
Navier--Stokes equation on the same torus. Exact covariance gives

```text
Qcal_nu(u)=a^2 n^2 H(V)+nu a n^3 G(V),
H=Q_p/E,
G=Q_nu/E+rP/E.
```

The authenticated negative witness has `r=-2/9`, `H=268/27`, and
`G=4/27>0`. Uniform local `H5` bounds and convergence to the heat flow in
`C([0,c];H3)` preserve `r<0`, `H>0`, and `G>0` for small `eta_n`. On the
physical interval `[0,c/(nu n^2)]`, `r_+=0` and the integrated candidate is
bounded below by

```text
c a^2 h/nu + c a g n - C0 c nu lambda1^2/n^2,
```

which diverges linearly. The kinetic-energy identity and the integer cover
keep every endpoint in `||w||_2<=a||v||_2`, independent of `n`. Therefore any
single endpoint storage functional uniformly bounded on that whole ball has
an `O(1)` endpoint difference and fails in either orientation. The exact
certificate reconstructs the source invariants rather than trusting copied
literals.

Claim: fixed endpoint storage bounded on the relevant kinetic-ball cannot
repair the literal all-state unweighted pressure--Riccati inequality.
Status/evidence: E3 theorem-level route elimination; exact covariance and
source arithmetic plus a standard local heat-layer lemma. Clay door: none.
Missing implication to A/B: dangerous-region-only, derivative/frequency-
sensitive, unbounded, and history-dependent correctors remain open, and no
continuation norm is controlled. Falsifier: a source/sign/covariance error,
failure of the uniform heat limit, or frequency dependence in the asserted
kinetic-ball bound. Next gate: a positive-branch frequency theorem for
dangerous-region endpoint growth, followed by a true-pressure/Tao
discriminator for any survivor.

## 2026-09-06: dangerous-region subquadratic endpoint escape closes

The positive pressure--Riccati witness can be combined with integer frequency
without sending the effective rescaled viscosity to zero. Fix `theta<201` and
`eta>3/(201-theta)`, then set

```text
b_n=nu eta n,
V_s=Delta V+eta N(V),  V(0)=v,
u_n(t,x)=b_n V(nu n^2 t,nx).
```

This is an exact true periodic Navier--Stokes trajectory for every positive
integer `n`. The authenticated values `r=2/9`, `H=268/27`, `G=-4/27` give

```text
F_(theta,eta)(v)=H-theta r^2+G/eta
                =(4/81)[201-theta-3/eta]>0.
```

Fixed-eta `H5` local theory and `H3` continuity preserve `r>0` and
`F>=delta>0` on a fixed rescaled interval. On
`[0,c/(nu n^2)]`, the adverse integral is at least

```text
c nu eta^2 delta n^2-C0 c nu lambda1^2/n^2.
```

The kinetic radius is `R_n=nu eta n ||v||_2`. Every single endpoint storage
functional with whole-ball envelope `M_Z(R)=o(R^2)` therefore contributes
only `o(n^2)`, and either endpoint orientation fails for sufficiently large
`n` while the trajectory remains entirely in the dangerous region.

Claim: for every `theta<201`, subquadratic endpoint storage cannot repair the
dangerous-region pressure--Riccati bound. Status/evidence: E3 theorem-level
route elimination. Clay door: none. Missing implication to A/B: arbitrary
quadratic, derivative-sensitive, frequency-dependent, or history storage is
not excluded, no Tao discriminator is identified, and no continuation norm is
controlled. Falsifier: a source sign, covariance power, strict-threshold,
local-continuity, or whole-ball asymptotic failure. Next gate: analyze signed
quadratic storage coefficients; do not claim the scaling alone excludes the
`O(R^2)` boundary.

## 2026-09-06: localized dangerous-storage endpoint escape closes

The global cover left arbitrary quadratic endpoint coefficients at the same
`n^2` order as the adverse integral. The successful change is geometric:
localize first, freeze the compact witness, and only then increase frequency.
A large-cube Følner cutoff of a periodic vector potential produces one compact
divergence-free Euclidean field `W`. Local observables converge by negligible
boundary volume. The pressure term also converges because the pressure-Poisson
source has zero mean and the bounded Hessian-pressure multiplier localizes at
each nonzero periodic mode.

Periodize that fixed `W` once on the torus of side `2*pi*n`, solve

```text
(V_n)_s=Delta V_n+eta N_n(V_n),
```

and pull it back exactly to the fixed torus:

```text
b_n=nu eta n,
u_n(t,x)=b_n V_n(nu n^2 t,n(x-x_0)).
```

Unlike the many-to-one global cover, this diffeomorphism has Jacobian `n^-3`.
Exact covariance gives

```text
K(u_n)=nu^2 eta^2 K(V_n)/n,
Qcal_nu(u_n)-theta r_+(u_n)^2
  =nu^2 eta^2 n^4 F_(theta,eta)(V_n).
```

Uniform expanding-torus `H5` local theory and `H3` observable continuity
preserve `r>0` and `F>=delta>0` on one common rescaled interval. The physical
adverse integral is `Omega(n^2)`, while energy confines both endpoints to an
`L2` ball whose squared radius is `O(n^-1)`. Every fixed endpoint functional
uniformly bounded on one whole local `L2` ball therefore contributes only
`O(1)`, and both endpoint signs fail.

Claim: for every `theta<201`, locally L2-bounded endpoint storage cannot
repair the dangerous-region pressure--Riccati bound. Status/evidence: analytic
E3 theorem with exact machine-replayed source and covariance; the compact
witness and common local interval are existential rather than numerically
enclosed. Clay door: none. Missing implication to A/B: derivative/frequency
storage unbounded on every local `L2` ball, histories, the Tao discriminator,
and a continuation norm remain open. Falsifier: failure of the Følner
pressure limit, expanding-torus pressure convergence, uniform local constants,
the `n^-3` Jacobian, or the fixed-before-frequency quantifier.

## 2026-09-06: two-scale source closes locally bounded Sobolev storage below H5/2

The old positive source had `G<0`, which forced a fixed lower bound on the
rescaled nonlinearity coefficient. The new exact move is to subtract a
smaller, faster copy:

```text
w(x)=v(x)-(1/6)v(3x).
```

Exact Gaussian-rational convolution, including the mixed quartic pressure
term, gives

```text
K=37/3, E=45/2, P=195, R=7/2,
Qp=150377/546, Qnu=2,
r=7/45, H=150377/12285, G=194/135>0.
```

The positive `G` says that heat initially increases the normalized stretching
rate: the negative high-frequency stretching copy decays faster than the
positive low-frequency copy. Compactify this periodic source once, freeze the
resulting `W`, periodize it on expanding tori, and choose

```text
eta_n=n^-alpha,
max(0,s-1/2)<alpha<2.
```

Uniform `H5` local theory for `0<=eta<=1` and `H3` observable continuity
preserve `r>=rho>0`, `G>=g>0`, and a finite bound on
`H-theta*r^2` on one common rescaled interval. The exact fixed-torus pullback
then gives

```text
integrated adverse margin >= (c nu g/2)n^(2-alpha)-O(n^-2),
endpoint H^s norm          <= C_s nu n^(s-1/2-alpha).
```

For every fixed finite `theta` and every `0<=s<5/2`, the first quantity
diverges and both endpoint norms vanish. Hence no one n-independent endpoint
functional uniformly bounded on one local `H^s` ball repairs either
orientation. Energy, enstrophy, palinstrophy, and their finite combinations
are included.

Claim: locally bounded endpoint Sobolev storage below strong `H^(5/2)` cannot
repair the dangerous-region pressure--Riccati candidate for any fixed finite
`theta`. Status/evidence: analytic E3 theorem with an exact machine-replayed
20-mode source, rational exponent gates, and transitive source authentication.
Clay door: none. Missing implication to A/B: strong `H^(5/2)` or locally
unbounded storage, histories, a fixed positive horizon, a continuation bound,
and a true-pressure mechanism that passes the Tao filter remain open.
Falsifier: an exact source/cross-term error, failure of the compact
localization to preserve `r,G>0`, loss of uniform local constants for
`0<=eta<=1`, a pullback/exponent error, or hidden n-dependence in the storage.
Final mathematical, certificate-file, and evidence-summary SHA-256 values are
`58b88a805694c728e9e3ca45367e3fb18d764b3277c49c30defe747df89baff4`,
`8283efd7544a0475118d94e29564b504677aea66127ac483ebb1237b21ace392`, and
`71ff56a8eb88597ad58b94047a59c23d005a7c2b9e5e7b49f3fe77fb91a79e3b`.

## 2026-09-06: the strong-H5/2 endpoint is sharp and exposes the history gate

The critical outer scaling `eta_n=kappa*n^-2` cannot be improved by changing
the compact shape or stacking shells. The direct estimate

```text
|R(u)|<=||S||_3||omega||_3^2
      <=C||u||_(Hdot^1)^2||u||_(Hdot^(5/2))
```

implies `|r(u)|<=C_*||u||_(Hdot^(5/2))`. Euclidean heat contraction then
bounds every critical heat increment by the corresponding constant times
`||W||_(Hdot^(5/2))`, including all cross-shell terms.

More decisively, the exact identities `E'=R-nu*P` and `R'=Qp+nu*Qnu` give

```text
r'=Qcal_nu-r^2.
```

On an interval with `r>=0`, the endpoint functional `Z=r` therefore proves the
candidate inequality for every `theta>=1`; at `theta=1,C0=0` it is equality.
That is a genuine strong-`H^(5/2)` corrector and proves the preceding exponent
ceiling is not a proof artifact.

Claim: the strong-`H^(5/2)` boundary has an explicit universal endpoint
corrector in the non-damping coefficient range. Status/evidence: analytic
theorem from exact replayed identities and periodic Sobolev interpolation.
Clay door: none. Missing implication to A/B: useful damping requires
`theta<1`; at `C0=0` the positive history
`(1-theta) integral r_+^2 dt` remains exactly, and for `C0>=0` it is the only
positive nonconstant residual. No pressure-specific Tao discriminator or
continuation bound is known.
Falsifier: a sign error in the quotient identity or failure of the stated
`L3` interpolation estimate. Next gate: maximum-strain pressure-Hessian
closure as a true-NS-only prefilter for controlling that history.

## 2026-09-07: exact pressure-Hessian maximum-strain discriminator sealed

The new checkpoint freezes the full velocity-gradient convention before using
pressure as a depletion mechanism:

```text
A_ij=partial_j u_i,
Delta p=2Q,  Q=-tr(A^2)/2,
Hdev=Hess(p)-(2Q/3)I.
```

Exact sparse Gaussian-rational convolution verifies the structured nonzero
row curl and divergence of `Hdev`, the zero row curl of the full pressure
Hessian, and the complete material identities

```text
D_t Q=-3R_A+S:Hdev-nu tr(A Delta A),
D_t R_A=(2/3)Q^2+(S^2+Omega^2):Hdev-nu tr(A^2 Delta A),
D_t X=B-S:Hdev+nu Delta X-nu|grad S|^2.
```

The two viscous contractions are reconstructed and compared separately, so
opposite residuals cannot cancel.  The exact control field has a global strain
maximum `X=18` at the origin and values

```text
Q=-16, R_A=-24, Pi=-56/3, Xi=-256/3,
D_t^Euler V=53248, B=-68, D_t^Euler X=-148/3,
S:Delta S=-54.
```

The restricted-Euler terms cancel from `D_t(4Q^3+27R_A^2)` exactly, but the
nilpotent shear guard shows why that discriminant is not a continuation norm:
the shear can have arbitrarily large strain with
`Q=R_A=V=Hdev=B=Pi=0`.

The analytic maximum argument is now explicit.  A nonnegative integrable
coefficient external to the target norm and an Osgood modulus would continue
the solution if they bounded `[B-Pi]_+` at every global strain maximizer.  The
packet does not prove that hypothesis.  It defines no averaged/Tao operator,
controls no all-data continuation norm, and has no Clay conclusion.

The intentional red failed at `NotImplementedError`.  The final packet passes
14 focused tests, copied-root rebuild and verification, Ruff, formatting,
strict mypy, both repository scanners, and independent hostile review.  The
frozen eight-packet pressure lineage passes 179 tests.  Mathematical,
certificate-file, and evidence-summary hashes are
`62a54ab9612c96369097ae3aae701fb254819db9cfd6dfbdc4216453340c7d6f`,
`67c98f87a62013b6e4083344d0cb58a0df543a41ea50682052df29d2915a11ff`, and
`89568049a0538ef5e05932e5a63f7d4c916a33cbc9b97b9ee7b59a83e1e77c37`.

Claim: the pressure-Hessian maximum-strain algebra and conditional Osgood
criterion are exact.  Status/evidence: E3 prefilter plus analytic conditional
theorem.  Clay door: none.  Missing implication to A/B: a noncircular
all-data maximum-point estimate and a named failure on an actual averaged
sibling.  Falsifier: any exact sign, residual, maximum, hash, replay, Dini, or
continuation defect.  Next gate: an exact global-maximum pressure anti-damping
witness, already found in scout form, followed by the dissipation-aware
survivor.
