# B82 anisotropic Lyapunov-cocycle concept screen

Date: 2026-08-29

Status: read-only dynamical-systems/computer-assisted scout. This report designs and partially
screens a time-dependent anisotropic metric along the B79/B80 Taylor center. It is not a
continuation theorem, invariant-neighborhood certificate, global-regularity result, or Clay claim.

**Correction.**  The preliminary matrix experiment in the original version of this report used
`DN-Lambda` instead of the sealed normalized operator `L_c^-1 DN-L_c^-2 Lambda`.  Its matrix
digests and near-`-1` logarithmic norms are superseded.  The corrected exact calculation is
recorded in [`b82-phase1-e4-exact-low-block.md`](b82-phase1-e4-exact-low-block.md); it proves a
much smaller but still strictly positive contraction rate for the homogeneous `E4` block.

## 1. Source snapshot and provenance

The repository HEAD observed for this screen was
`d744c1e626b522f5b4b48830c7dd411cd49809b3`. B79 was sealed at that checkout:

| Artifact | SHA-256 |
|---|---|
| `proofs/b79-mode-weighted-high-window.md` | `f16615c381bf036661f7bdfb6f926cf62184aaef04b2b878c6cca58d91437109` |
| `tests/test_b79_mode-weighted_high_window.py` | `8aa93d0f0871f8ec986416c0959e5c0a6cbf1ecb3b03b8b29977733f6693f40a` |

B80 existed as untracked candidate bytes, so it is useful current evidence but not sealed
provenance:

| Candidate artifact | SHA-256 |
|---|---|
| `proofs/b80-symmetric-mode-weighted-window.md` | `979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7` |
| `tests/test_b80_symmetric_mode_weighted_window.py` | `c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22` |

The B80 candidate target is

```text
H80 = 12877599369500853 / 10^21.
```

The exact-matrix scratch program is `/tmp/b82_metric_scout.py`, SHA-256
`3afd47bb7ce50b67526be2ba51be3398871ecca79564f09e78a36377de189e01`.
It wrote no repository files.

## 2. Main verdict

The B79 scalar factor

```text
Q_BE = 1.4510344615368758814383345274470634926637741997964...
```

is not the norm of the Navier--Stokes variational cocycle. It is the sensitivity product of a
one-dimensional implicit comparison-radius recurrence:

```text
Q_BE = product_j 1/s_j,
s_j = 1 - Delta_j[mu(t_j)+Phi_C'(R_j)].
```

That recurrence first takes absolute values, optimizes away the dissipation variable, and then
propagates a scalar upper radius. Consequently `Q_BE>1` does not imply that the Fréchet derivative
of the flow expands in every norm, or even in the fixed adapted Hilbert norm.

The corrected Phase-1 calculation proves this distinction on the 512-dimensional `E4` block.
With the sealed normalization, all five exact matrix-polynomial coefficients and a targeted exact
`c4` recurrence give a uniform rational contraction certificate in the fixed adapted metric.  Its
rate is approximately `5.2374460593e-12`.  The proof uses exact blockwise `LDL^*` at `s=0` plus an
exact polynomial perturbation bound on the whole B80 interval; it does not rely on the invalid
preliminary logarithmic norms.

This does not show that the full infinite-dimensional cocycle contracts. The missing theorem
blocks are the low-to-tail and tail-to-low couplings, a certified tail logarithmic norm, the center
residual, nonlinear error terms, and a cyclic or otherwise uniform endpoint condition for the
metric.

The subsequent exact Phase-2 Schur scout closes the first of those questions negatively for this
fixed diagonal metric.  An exact 82-mode direction has positive symmetric growth quotient
approximately `6.6301348509` at `s=0`.  See
[`b83-phase2-exact-schur-no-go.md`](b83-phase2-exact-schur-no-go.md).  Any successor must change
the metric or splitting; the `E4` contraction cannot simply be coupled to the complement in `G`.

## 3. Exact variational equation

The repository's normalized equation, with `L_c=4394`, is

```text
u' = F(u) = L_c^-1 N(u) - L_c^-2 Lambda u,
N(u) = Pi(u cross curl u),
(Lambda u)_k = |k|_2^2 u_k.
```

For the degree-four exact Taylor center

```text
a(s) = p4(s) = sum_(i=0)^4 s^i c_i,
```

the error `e=u-a` satisfies

```text
e' = L(s)e + N(e) - r(s),
L(s) = L_c^-1 DN(a(s)) - L_c^-2 Lambda,
DN(a)e = Pi(e cross curl a + a cross curl e),
r(s) = a'(s) - F(a(s)).
```

Every `c_i` coefficient and every finite Fourier matrix entry is Gaussian rational. Since `DN` is
linear in its center argument,

```text
L(s) = -L_c^-2 Lambda + L_c^-1 sum_(i=0)^4 s^i DN(c_i).
```

Therefore any finite Galerkin block is an exact rational matrix polynomial of degree four. No
finite differencing is needed.

The zero mode must be excluded. The center is mean zero, the equation preserves the mean, and the
existing projection convention leaves `k=0` untouched rather than manufacturing a transverse
basis there.

## 4. Real Hermitian coordinates and the fixed adapted metric

For each representative nonzero lattice mode `k`, choose the same two integer transverse basis
vectors used by the sealed exact engine. Use phases `1` and `i`; Hermitian reversal supplies the
negative mode. This gives four real coordinates for a signed pair, or two real coordinates per
signed nonzero lattice point.

For the Fourier ball

```text
E_N = {k in Z^3: 0 < |k|_2 <= N},
```

the real dimension is twice the number of signed nonzero modes. The adapted norm has weight

```text
w(k) = (1+|k|_2^2/L_c^2)^2,
L_c = 4394.
```

In the integer transverse coordinate basis its exact Gram matrix is diagonal:

```text
G_N[k,basis,phase] = 2 w(k) |basis(k)|_2^2.
```

The factor two is the Hermitian `k,-k` pair. Both phases have the same entry. The finite exact
Jacobian is

```text
A_N(s) = P_N L(s) P_N.
```

Only center modes in the difference set `E_N-E_N` can enter `A_N`; hence filtering the center to
`|p|_2<=2N` before convolution is exact, not a truncation of this block.

## 5. Corrected exact low-block screen

The preliminary unscaled matrices and their near-`-1` diagnostics are invalid for the normalized
clock and are retained nowhere as evidence.  The corrected Phase-1 scout constructs all five
exact normalized `E4` matrices, including targeted recurrence values for `c4`.  Direct exact
Gershgorin fails on one row, but the graph splits into 52 blocks and exact rational `LDL^*`
factorization gives 512 positive pivots.  Combining its exact base-point lower bound with the
full polynomial time perturbation proves

```text
d/ds (x^T G x) <= -2 eta (x^T G x),
eta ~= 5.2374460593e-12,
```

for every homogeneous `E4` solution on the whole B80 interval.  The strict Euclidean matrix
margin is approximately `5.3631536536e-9`.  The proof, exact matrix digests, pivots, and scope are
in [`b82-phase1-e4-exact-low-block.md`](b82-phase1-e4-exact-low-block.md).  This block is not
invariant under the full variational equation; off-diagonal tail coupling remains unbounded.

The exact Phase-2 calculation then evaluates that coupling.  The connected complement has 10,436
signed modes, and even the optimistic viscosity-only Schur correction overwhelms the `E4` margin.
More decisively, direct Fourier and coordinate evaluation agree on an exact 82-mode positive-form
witness for the full normalized linearized operator.  Thus the fixed adapted diagonal metric is
not infinitesimally contracting at `s=0`; a nondiagonal enlarged block is required.

## 6. Continuous anisotropic Lyapunov inequality

Let the linearized state split as `e=x+y`, with `x=P_N e` and `y=Q_N e`. Write

```text
L = [ A  B ],
    [ C  D ]

A=P_NLP_N,  B=P_NLQ_N,
C=Q_NLP_N,  D=Q_NLQ_N.
```

Use a block metric

```text
V(t,e) = x^* P(t) x + gamma(t) ||y||_B^2,
P(t)>0, gamma(t)>0.
```

For the homogeneous variational equation, rate-`eta` contraction follows from

```text
dot(mathcal P) + L^* mathcal P + mathcal P L + 2 eta mathcal P <= 0,
mathcal P = diag(P,gamma I).
```

Its blocks are

```text
K_LL = dot P + A^*P + PA + 2 eta P,
K_LH = PB + gamma C^*,
K_HH = dot gamma I + gamma(D^*+D) + 2 eta gamma I.
```

A rigorously checkable Schur version is: find positive `a,b` such that

```text
-K_LL >= a I,
-K_HH >= b I,
||a^(-1/2) K_LH b^(-1/2)|| < 1.
```

For matrix-valued `-K_LL` and operator-valued `-K_HH`, use the corresponding square-root
preconditioning. This is where low/high correlation is retained; bounding `B` and `C` separately
and immediately summing absolute values recovers much of the scalar loss.

For a pure Euclidean Fourier tail `|k|_2>N`, viscosity supplies

```text
<y,-L_c^-2 Lambda y>_B <= -(N+1)^2 L_c^-2 ||y||_B^2.
```

The B75/B79 moment machinery can bound the symmetric nonlinear correction to `D`, but those
existing scalar stretching ledgers are not themselves state-Jacobian matrices. A B82 theorem must
derive and lock the state-operator bound rather than rename a stretching covector constant.

## 7. Discrete cocycle formulation

Let `J_j` be an interval enclosure of the exact homogeneous variational flow from `t_j` to
`t_(j+1)`. A finite-dimensional metric certificate is

```text
P_j - J_j^* P_(j+1) J_j >= eta_j I,
P_j >= m I,
P_j <= M I,
eta_j > 0.
```

It implies

```text
||J_j x||_(P_(j+1))^2
 <= ||x||_(P_j)^2 - eta_j ||x||_2^2
 <= (1-eta_j/M) ||x||_(P_j)^2.
```

The infinite-dimensional version uses

```text
mathcal P_j = diag(P_j,gamma_j I)
```

and the same LMI for the full block cocycle. It may be validated by finite interval blocks plus a
tail Schur complement.

For a cycle, the metric must close:

```text
P_m=P_0, gamma_m=gamma_0
```

or close under an exact symmetry conjugacy. If `M=J_(m-1)...J_0` is the finite monodromy, a strict
periodic Lyapunov metric exists exactly when the relevant monodromy is Schur stable. Thus an
interval lower proof that `rho(M)>=1` is a genuine fatal obstruction to this periodic contraction
route.

On an open path, freely varying endpoint metrics make the test vacuous. Given any finite `J`, one
can shrink `P_(j+1)` enough to force the displayed inequality. Even the scalar `1.451...` could be
hidden by the trivial endpoint rescaling

```text
P_(j+1) < P_j / Q_BE^2,
1/Q_BE^2 ~= 0.474946341004276.
```

Therefore a meaningful local screen must at least fix both endpoint metrics or impose uniform
equivalence and a predeclared endpoint ratio. A continuation argument requires cyclic closure or
a uniform family across every future segment.

## 8. Residual and nonlinear terms

Contraction of the homogeneous variational equation is insufficient because the Taylor center is
not an exact solution. With the continuous metric and a certified bilinear constant `C_P`, the
full error inequality has the form

```text
D^+ sqrt(V)
 <= -eta sqrt(V) + epsilon_r(t) + C_P(t) V,

epsilon_r(t) = ||r(t)||_(mathcal P(t)).
```

An invariant radius `R` therefore needs the strict boundary condition

```text
epsilon_r(t) + C_P(t) R^2 < eta R
```

uniformly on every slab.

In discrete form, let

```text
rho_j = S_h(a_j)-a_(j+1)
```

be the exact-flow defect of the chosen centers, and enclose the nonlinear flow remainder by
`beta_j ||e||^2`. The self-map condition is

```text
q_j R + ||rho_j||_(P_(j+1)) + beta_j R^2 <= R,
q_j^2 <= 1-eta_j/M.
```

The current B75 residual is large relative to its tiny scalar radius; the B81 endpoint screen at
the B79 horizon found `d(H)/R ~= 371549.39505`. An anisotropic metric must reduce the actual
residual in the dangerous directions or periodically recenter it. Merely proving homogeneous
contraction does not neutralize that additive forcing.

## 9. Exact and interval objects buildable now

The existing exact coefficient engine makes the following finite objects available without a new
PDE discretization:

1. For any declared finite representative mode set `E`, the five normalized rational matrices
   `L_c^-1 P_E DN(c_i) P_E`, `i=0,...,4`, with the `-L_c^-2 Lambda` term added at degree zero.
   Only coefficient lookups in `E-E` are needed.
2. The exact polynomial low Jacobian `A_E(s)` and its exact Bernstein interval enclosure on each
   rational time slab.
3. Exact low projections of every polynomial coefficient of
   `r(s)=p4'(s)-F(p4(s))`.
4. Exact finite low-to-selected-shell and selected-shell-to-low matrices obtained from the same
   projected cross-convolution.
5. Exact metric Gram matrices for the real Hermitian transverse coordinates.
6. Interval fundamental matrices `J_j`, produced by an interval Taylor, Picard, or Magnus method
   with an explicit remainder bound.
7. Rational candidate metrics obtained by numerical optimization, rounded to a declared binary
   denominator and revalidated by exact `LDL^*` pivots or interval eigenvalue bounds.
8. Infinite residual and coupling remainders bounded by newly derived state-operator Wiener or
   adapted-Hilbert moments.

The sealed supports are 44, 658, 7,478, 58,142, and 341,258 for `c0,...,c4`. B79 directly rebuilds
`c0,...,c3` and transitively locks `c4`. A bounded B82 implementation should compute only the
`c4` coefficients in the declared finite difference set, or explicitly invoke the expensive
sealed reconstruction. It must not silently treat the B79 `A_i` stretching moments as entries of
`DN(c_i)`.

## 10. Immediate obstructions and non-obstructions

### Not an obstruction: the small low block

The completed exact matrices have negative fixed-metric logarithmic norms at all tested cutoffs.
There is no immediate unstable low eigenbundle inside `E_4` in this diagnostic. A time-dependent
anisotropic metric is therefore plausible, though not yet necessary, on that block.

### Fatal to a local-metric continuation claim: endpoint scaling freedom

Without `P_m=P_0`, symmetry closure, or a predeclared uniform equivalence bound, a time-dependent
metric can manufacture apparent contraction on any finite path. Such an LMI would have no
dynamical continuation content.

### Fatal to a B79/B80 recurrence claim: no return center

The B79/B80 center is one local Taylor polynomial. No exact relation sends its terminal center
back to its initial center, and no infinite sequence of uniformly controlled centers is currently
available. A contracting cocycle on this one segment would still be only a local stability result.

### Unresolved: infinite-tail block and cross coupling

The scalar high-mode screen suggests viscosity can dominate only after a substantial spectral
threshold when generic absolute bounds are used. The low block alone does not control trajectories
that leave it. All `B,C,D` terms and their metric-dependent Schur margin remain open.

### Unresolved: residual forcing

The p4 residual is additive. Its finite directional components and infinite adapted norm must be
placed in the same anisotropic dual metric. Existing scalar forcing bounds cannot establish the
required inward condition by themselves.

### Structural caution: nonnormal transient growth

Negative instantaneous eigenvalues do not imply cocycle contraction. The exact test must use a
logarithmic norm on every time slab or a validated fundamental matrix. Conversely, the scalar
radius expansion does not prove nonnormal growth. Both shortcuts are invalid.

## 11. One bounded executable B82 experiment

The smallest useful permanent experiment is a falsifiable local cocycle screen, not a theorem
packet.

### Fixed workload

1. Lock the B79 hashes and record the B80 candidate hashes and untracked status.
2. Use `E_4`, dimension 512, the exact real Hermitian basis above, and 16 rational time slabs on
   `[0,H80]`.
3. Build all five exact matrix-polynomial coefficients using only `c_i` modes in `E_4-E_4`.
4. Enclose each finite `J_j` with order-12 interval Taylor propagation and a separately checked
   tail of the matrix series.
5. First fix `P_0=P_16=G_4`. Numerically search intermediate SPD metrics, round every entry to a
   denominator `2^40`, and revalidate every LMI with exact rational `LDL^*` or outward interval
   pivots.
6. Compute exact low residual coefficients. Bound the omitted finite-to-infinite coupling with a
   newly derived state-Jacobian moment ledger; do not use the B79 stretching-functional moments by
   name alone.
7. Apply the block Schur test and then the nonlinear/residual boundary test.

### Outcome-neutral falsifiers

The experiment must return one discriminated result:

```text
FiniteContractionCertificate:
  every finite interval LMI has a strict outward-rounded margin;

FiniteWitnessFailure:
  a rational vector v and slab j satisfy
  v^*[P_j-J_j^*P_(j+1)J_j]v < 0
  by a strict interval lower/upper separation;

TailSchurFailure:
  the finite block passes but the certified B/C/D Schur margin is nonpositive;

ResidualSelfMapFailure:
  the homogeneous block passes but
  qR+rho+beta R^2 > R;

Inconclusive:
  an interval contains zero or a required state-operator bound is absent.
```

A `FiniteWitnessFailure` falsifies the particular frozen metric certificate. A
`TailSchurFailure` falsifies only this particular tail certificate, not the true cocycle. A pass
through all four layers would still prove only a local self-map on `[0,H80]`; it would not create a
cycle or a continuation theorem.

### Fail-closed permanent ledger

A future strict frozen Pydantic ledger should include source hashes, mode/basis/metric digests,
every rational matrix-polynomial digest, time grid, interval-propagator method and remainder,
rational metric pivots, LMI margins, tail/coupling derivations, residual/nonlinear margins, and the
discriminated outcome. It should carry literal fields

```text
cycle_closed = false,
continuation_claimed = false,
global_regularity_claimed = false,
clay_claimed = false.
```

The matrix construction completed here indicates that this 512-dimensional finite screen is well
within the machine budget. The expensive and mathematically decisive work is not the dense low
matrix; it is deriving sharp, state-equation-correct `B,C,D` tail bounds and controlling the p4
residual in the same metric.

## 12. Final assessment

The scalar `1.451...` expansion is compatible with an actually contracting isolated low
variational block.  After correcting the preliminary normalization error, exact rational block
factorization proves that behavior uniformly on `E4`, at a small rate rather than the invalid
near-`1` rate originally reported.  Exact Phase 2 then falsifies contraction in the fixed adapted
metric once cross-scale coupling is restored.  The strongest surviving route is a validated block
cocycle whose finite block absorbs the exact 80-coordinate witness bundle and uses a genuinely
nondiagonal metric before treating the remaining far tail.

There is no current continuation breakthrough. The route becomes mathematically meaningful only
after endpoint metric closure, exact low/high Schur bounds, and the residual/nonlinear self-map
condition are all certified. The existing local Taylor center supplies enough exact data for a
bounded falsification experiment, but not a recurrent center or an infinite-time theorem.
