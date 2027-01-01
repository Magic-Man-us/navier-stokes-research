# Independent hostile review: B133 Cayley-graph/Agmon route

Date: 2026-08-29

## Verdict: GO

No actionable mathematical or truth-boundary defect remains in the repaired
route. All three findings from the prior REVISE review are closed:

1. B133 no longer asserts that the exact B125 center has infinite horizontal
   coefficient support at every positive time. It states only the proved fact
   that B125 supplies no finite-horizontal-support theorem and therefore no
   finite-range right to use the full `DN(c_2(t))`.
2. The graph conjugation estimate now fixes `theta>=0`, defines weighted
   Sobolev coefficient spaces, treats `W_theta` as an isometry between weighted
   and unweighted spaces rather than a bounded unweighted operator, records the
   one-derivative loss, and conditions the estimate on a physical absolute
   block-Schur majorant containing the Leray, derivative, and Sobolev ratios.
3. The Carleman section no longer promotes formal multiplicity `n` into an
   operator lower bound. The factorial-weight obstruction is explicitly
   conditional on the missing physical lemma `||C_n||>=c n`, and
   zero/cancelling quadratic maps are explicitly recorded as counterexamples
   to any unconditional version.

The exact word facts, coercivity constant, finite-range qualification, and
final nonclaims also survived fresh recomputation.

## 1. Frozen inputs

The repaired scratch matched the supplied exact-byte hash before and after
review:

```text
3fa53cbcccf301a4532e94c098c6384172ab0226b30a4d5c8b087fed666eed07
  b133_cayley_graph_agmon_route_scratch.md
```

The first hostile review matched its supplied frozen hash:

```text
e69330bee3821604e3513ef7fa5e27ac1f06db71e323c74c049fcab03ed8465d
  b133_cayley_graph_agmon_route_review.md
```

The exact-byte rereview that this permanent review promotes froze at:

```text
9b41810beb654183eb62934dd01458029b4c4cf2c2c53e6181b3275efc0493a1
  b133_cayley_graph_agmon_route_review_v2.md
```

No repository source used by the review, repaired scratch byte, or prior
review byte was edited during either hostile review.

## 2. Prior finding 1: exact-center support overclaim is closed

The old statement that parabolic evolution makes the exact center
horizontally infinite at positive time has been removed. The repaired text
says:

```text
B125 proves no horizontal-support theorem for c_2(t) at positive time:
it retains all horizontal modes and certifies only the fixed vertical band.
```

That is the evidence-backed distinction. B125 constructs a nonlinear family
of five coupled two-dimensional PDEs and retains the full horizontal lattice;
it does not prove actual infinite coefficient support at every later instant.

The operational consequence is correctly stated without the old overclaim.
The full exact `DN(c_2(t))` may be treated as finite-range only after either:

- a finite-horizontal-support theorem, which is not present; or
- a proved and fully charged finite-core/analytic-tail split.

A declared finite B127 reconstruction is horizontally finite, but B133 does
not identify it with `c_2` or assume their difference is small. Its complete
full-equation residual remains the theorem input. This is the correct
exact-center versus reconstructed-center boundary.

## 3. Exact word metric and Stokes coercivity

A fresh reconstruction from the permanent B130 literal launch reproduced 44
modes. The nonvertical part gives exactly 40 distinct horizontal Gamma
generators; the set is symmetric and generates `Z^2`.

Independent exact sumset/meet-in-the-middle enumeration reproduced:

```text
ell(0,1)=ell(0,-1)=8,
ell(1,0)=ell(-1,0)=10,
ell(1,1)=ell(-1,-1)=6,
ell(1,-1)=ell(-1,1)=8.
```

The exact sumset counts through depth six were again

```text
1, 40, 759, 8057, 54969, 261727, 933059.
```

Symmetry and subadditivity give, for every `(a,b) in Z^2`,

```text
ell(a,b)<=10|a|+8|b|<=10(|a|+|b|).
```

Therefore

```text
a^2+b^2 >= (|a|+|b|)^2/2 >= ell(a,b)^2/200,
Lambda_h(a,b)=2197(a^2+b^2)>=(2197/200)ell(a,b)^2.
```

The constant and every comparison direction in (2.1) are correct. The
statement is about minimal word shells, so cancelling pairs in cumulative
exact-leaf sumsets do not create a low physical mode in a high minimal shell.

For a center shift `g`, metric symmetry gives

```text
|ell(h+g)-ell(h)|<=ell(g).
```

Thus an actually finite center/core supported in word ball `D` and vertical
grades through `M` is block-banded as claimed in (2.2). Heat and Leray are
Fourier diagonal. The repaired route correctly withholds this range property
from `Q(w,w)`, where remote opposite error modes can return to a low shell in
one interaction.

## 4. Prior finding 2: graph conjugation is a valid conditional inequality

The repaired route fixes `theta>=0` and defines

```text
||u||_(X_theta,s)^2
 =sum_(h,m) exp(2 theta ell(h))
             (1+|kappa(h,m)|^2)^s |u_(h,m)|_2^2.
```

With this definition, `W_theta=exp(theta ell)` is an isometry
`X_theta,s -> X_0,s`. The text explicitly denies that `W_theta` is a bounded
operator on unweighted infinite `ell^2`. The conjugated core map is
consequently well-typed as

```text
W_theta V_core W_theta^-1 : X_0,1 -> X_0,0.
```

For shell blocks from input `q` to output `k`, finite graph range gives

```text
|ell(k)-ell(q)|<=D,
|exp(theta(ell(k)-ell(q)))-1|<=exp(theta D)-1.
```

The second direction is valid for `theta>=0`, since
`1-exp(-theta D)<=exp(theta D)-1`. The repaired `C_core(t)` is not a bare
unweighted operator norm: it is declared to be a proved absolute block-Schur
majorant for `V_core:X_0,1->X_0,0`, including the physical Leray fiber, output
derivative, and Sobolev ratio for each shift. An absolute Schur majorant is
stable under this blockwise domination, which gives exactly

```text
||W_theta V_core W_theta^-1-V_core||_(X_0,1->X_0,0)
 <=(exp(theta D)-1)C_core(t).
```

The route also says this is useful only after `C_core` is explicitly
constructed in the declared norm. It does not erase derivative loss and does
not claim an unweighted `L2 -> L2` bound. The prior sign, domain, and norm
defects are closed.

Equation (3.2) remains a proposed tail form inequality, not a result inferred
from (3.1). The analytic center portal, common nonautonomous domain, directed
evolution family, core-tail portals, transient growth, source response,
nonlinear radii, and PDE uniqueness remain explicit missing obligations. No
autonomous/selfadjoint Combes--Thomas theorem is silently imported.

## 5. Prior finding 3: the Carleman claim is correctly conditional

The repaired section defines `C_n` as the actual degree-`n+1` to degree-`n`
quadratic block after symmetrization and cancellation. In the declared
weighted `ell^1` direct sum, the block contribution has the exact factor

```text
(a_n/a_(n+1))||C_n||.
```

It then assumes, rather than infers,

```text
||C_n||>=c n,    c>0 independent of n.
```

If the total quadratic block is bounded by `M`, these two statements give

```text
n a_n/a_(n+1)<=M/c,
a_(n+1)>=(c/M)n a_n.
```

Iteration gives factorial lower growth in `a_n`; a tensor crossnorm has
`||x^tensor n||=||x||^n`, so `sum a_n||x||^n` diverges for every nonzero
coherent state. The conditional argument is correct.

The repaired text no longer asserts that formal Leibniz multiplicity proves
the lower bound. It explicitly notes that `B=0` gives zero blocks and that a
nonzero bilinear map can cancel on the relevant symmetric tensors. It further
requires the missing lower bound to be proved in the physical Hermitian,
divergence-free, Leray-projected tensor crossnorm before any NSE
diagonal-weight no-go is claimed.

The `ell^infinity` sentence is also appropriately conditional: it says the
analogous statement follows only after writing that norm's actual block ratio.
It makes no ambiguous universal weight-convention or rescaling claim.
Unbounded Fock/Koopman, restricted-amplitude, and tree approaches remain open
and are assigned their own domain/tail obligations.

## 6. Nonautonomous localization boundary

The route still lacks, and accurately says it lacks:

- an exact Euclidean-fiber Hermitian/relative estimate for the physical Leray
  linearization after graph conjugation;
- the analytic weighted portal for the infinite horizontal complement of the
  exact projected center, or a theorem using a finite reconstruction's total
  residual;
- a common-domain nonautonomous evolution/localization theorem with directed
  constants and all core-tail boundary blocks;
- a vertical error-tail theorem compatible with center shifts through grade
  two;
- a certified signed-core calculation and induced norm rather than sampled
  eigenvalues;
- interval source, endpoint, and nonlinear radii bounds; and
- uniqueness identifying the certificate with the PDE mild solution.

The wording `should imply` in the route architecture is therefore
aspirational and does not promote these missing steps. The B113
transient-growth witness is expressly retained, so no uniform contractivity is
smuggled into the proposal.

## 7. Verification performed

The focused permanent checks were rerun without the pytest cache provider:

```text
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -p no:cacheprovider -q \
  tests/test_b130_linearized_rigorous_integrator_audit.py \
  -k 'independent_literal_launch_lattice_and_width_reconstruct or \
      word_counts_nearest_rank_heat_and_primitive_depths_reconstruct'

2 passed, 20 deselected
```

A separate read-only exact enumeration reconstructed the 40-generator
symmetry, all eight primitive distances listed above, and all seven depth
counts. Direct algebra rechecked the coercivity and shift inequalities. The
repaired scratch and both frozen reviews were hash-checked before promotion.

The repository contained unrelated untracked B132, cache, and lock artifacts
from parallel work. They were neither used as B133 evidence nor modified by
this review.

## 8. Truth boundary

The repaired truth boundary is exact:

- proved here: only the elementary metric/coercivity and finite-core range
  facts (2.1)--(2.2);
- conditional: graph conjugation (3.1) after construction of its declared
  physical derivative-lost absolute block majorant;
- conditional: the factorial Carleman-weight obstruction after proof of the
  physical block lower bound (4.2);
- not proved: either missing bound, a propagator/localization theorem, B56
  trajectory, B95 entry, global continuation, arbitrary-data regularity, or a
  Clay result.

No replacement overclaim was introduced by the repairs or promotion.

## 9. Permanent promotion locks

The promoted theorem route and its executable fail-closed certificate were
frozen after focused, adjacent, formatting, lint, and strict type gates:

```text
2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9
  research/b133-cayley-graph-agmon-route.md
8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2
  tests/test_b133_cayley_graph_agmon_route.py
```

The certificate locks the permanent route and all upstream mathematical
sources, but intentionally does not lock this review: doing so while this
review locks the certificate would create a circular hash dependency.
