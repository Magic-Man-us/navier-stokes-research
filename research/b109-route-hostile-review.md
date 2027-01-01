# B109 reachable memory-kernel route: hostile rereview

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The corrected route resolves every material defect in the previous design.
It is now an honest theorem design plus a bounded autonomous preflight
contract.  It does not claim that its PDE hypotheses, tail bounds, linear
gain, nonlinear radius, or B106 endpoint implication have been proved.

No B109 executable was run.  No repository file was edited.

## Frozen bytes

The rereview used the current file from disk, not the prior review:

```text
41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a
/tmp/b109_reachable_memory_kernel_route.md
```

The expected SHA-256 matched at the beginning and end of the rereview.

Relevant frozen sources were re-read directly:

```text
dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f
proofs/b107-forced-critical-reachability.md

67b747b4f86ce40c02e5567b4525e2b88e5a754e24c5b031e828a0fde103130e
tests/test_b107_forced_critical_reachability.py

1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e
proofs/b105-validated-strain-grid-lemma.md

94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d
tests/test_b105_validated_strain_grid.py

f3320c63c101c30580d20b893613d8881eb842926ac129f9a7c2eb512b81199c
/tmp/b102r_streaming_successor.py

e1adccaa832d6be9060502b2898d5c4c51c258cdeb451455dc8cd51bf33b5a46
/tmp/b102r_checkpoint_manifest_v2.json
```

## Defect-by-defect audit

### 1. Operator domains, evolution, adjoints, and admissibility: resolved

**B109 lines 21--39** no longer infer the memory identity from closedness.
They declare the coefficient-Parseval Hilbert space, the common `H2` domain,
the common-domain nonautonomous family, a fixed finite-rank orthogonal
projection whose range lies in both generator and adjoint domains, a
complement evolution family, bounded forward leakage, admissible return, and
an input space for both Duhamel terms.

The weak return pairing

```text
<p,A(t)q>=<A(t)^*p,q>
```

is the correct way to extend the finite-core observation when a mild
complement state is not pointwise in `D(A(t))`.  The note treats these as
future proof obligations rather than established facts.  **Lines 67--74**
also restrict the identities to the weak time-integrated sense and make a
time-dependent `P(t)` ineligible without the missing `P'(t)` terms.

The phrase “finite Fourier projection” is read in the stated finite-rank
sense: its range consists of finite Fourier fields such as the Krylov core.
The later run definition must preserve that meaning rather than replace `P3`
by a coordinate-box projection.

### 2. Fixed-projection signs and time order: correct

For fixed `P`, `Q=I-P`, and `x=z+y`, direct projection gives

```text
z'=P A(t)Pz+P A(t)Qy+Pf,
y'=Q A(t)Pz+Q A(t)Qy+Qf.
```

Variation of constants therefore yields exactly the kernel in **lines
54--65**:

```text
M(t,s)=P A(t)Q U_Q(t,s)Q A(s)P.
```

The forward action is at past time `s`, propagation is from `s` to `t`, the
return is at current time `t`, and both substituted Duhamel terms enter with a
plus sign.  No sign, time-order, or missing fixed-`P` term was found.

### 3. Horizontal, vertical, and mean ownership: resolved

**Lines 169--208** introduce independent horizontal and vertical cutoffs and
give a disjoint total partition:

```text
k_h=0:                P_mean or Q_mean,
0<|k_h|<K_h:          P_tr or Q_v,
|k_h|>=K_h:           Q_h for every vertical grade.
```

The inequalities cover every boundary exactly once.  The finite Krylov core
is only a subspace of the two finite boxes, and **lines 183--185** explicitly
retain or bound its finite orthogonal complement.  Vertical shifts by the
full-launch shear grades `+/-1,+/-2` are owned by `Q_v` or `Q_mean`, so a
horizontal cutoff is no longer misdescribed as finite.

The B105 boundary is exact.  **Lines 189--199** use only its frozen planar
high-horizontal diagonal and separately require the time-dependent same-tail
perturbation, vertical and mean tails, and every cross portal.  No B105 Schur,
transition, or trajectory claim is imported.

### 4. B107 functional identity scope: correct

The permanent B107 executable proves that each selected coordinate functional
vanishes on `V0,V1,V2` and is nonzero on `V3`.  Therefore, for any exact Gram
projection coefficients,

```text
ell_i(R0)=ell_i(V3)-sum_j g_j ell_i(Vj)=ell_i(V3)!=0.
```

The uniqueness of the three-vector projection also follows without a
floating rank decision.  The support counts are

```text
|V0|=160, |V1|=3156, |V2|=35962.
```

`V1` cannot be a scalar multiple of `V0`, and a linear combination of the
first two has support in a union of at most `3316` modes, so it cannot equal
`V2`.  Hence the exact `L2` Gram matrix is positive definite.

**B109 lines 104--115** now state only equality of four scalar functional
values and explicitly reject coordinate-axis, four-axis-subspace, and Ritz
vector containment.  **Lines 157--161** preserve the same narrow meaning.
No “wholly in `R0`” inference remains.

### 5. Full-launch B109 versus planar B102R: correct

The frozen B102R runner reconstructs the cross forcing and then uses

```text
v1=apply(planar,v0),
v2=apply(planar,v1).
```

It therefore uses `A_n=DN(P0)-Lambda` and preserves each chosen vertical
grade.  Its streamed orthogonality pairings for `(I-Pi3)A_nR_n` are distinct
from its generally nonzero return pairings.  The grade-2 checkpoint remains
explicitly incomplete and accepts no global scalar.

**B109 lines 132--145** use B102R only as a streaming and certification
precedent, reject its payloads for B109, and require a new full-launch action
`-Lambda+DN(P0+S0)`.  The word “isolated-block result” does not promote the
incomplete grade-2 checkpoint: the surrounding sentences import no B102R
number or completeness claim, and **lines 350--353** call it an implementation
precedent only.

### 6. Autonomous versus nonautonomous scope: resolved

**Lines 147--167** explicitly restrict the Hessenberg, Laplace, and Schur
complement interpretation to the frozen autonomous `A(0)`.  They say it is not
the memory kernel of `A_a(t)` and require the four time-dependent core,
leakage, return, and complement-evolution maps on every slab.

The preflight repeats the boundary at **lines 270--276**, and the truth
boundary at **lines 345--356** says the run cannot establish the
nonautonomous gain.  A successful autonomous ledger therefore has no path to
being silently promoted into (12).

### 7. Radii polynomial, mixed bilinear bound, and initial data: resolved

The residual sign in **lines 212--224** remains correct:

```text
w'=[Delta+2Q(a,.)]w-d+Q(w,w).
```

The corrected hypothesis is the mixed estimate

```text
||Q(v,z)||_Y<=C_Q||v||_X||z||_X,
```

which gives the ball Lipschitz factor `2 gamma C_Q R`.  With

```text
p(R)=gamma C_Q R^2-R+gamma epsilon,
Delta_R=1-4 gamma^2 C_Q epsilon,
```

the self-map interval begins at
`r_-=(1-sqrt(Delta_R))/(2 gamma C_Q)`, while contraction requires the strict
upper bound `R<1/(2 gamma C_Q)`.  **Lines 247--262** state precisely this lower
half of the two-root interval.

**Lines 212--213** require `a(0)=u0` for the displayed zero-initial formula or
require a separate initial-data ledger.  **Lines 263--268** make ownership of
that defect and uniqueness/identification explicit.  For the present design,
the exact-initial branch is executable as written.  If a later run chooses the
alternative branch, its frozen ledger must add the homogeneous initial-data
contribution to the self-map radius; the note already makes that an
obligation and does not claim the unmodified formula covers it.

### 8. Scalar diagnostic and post-selection boundary: resolved

**Lines 289--304** define one scalar quantity before execution:

```text
G_m(T)^2=int_0^T ||R_m||_L2^2
                    |e_last^T exp(A_m(T-s))b_m|^2 ds,
m=3,4.
```

With the predeclared Gram-normalized basis, `e_last` extracts the last core
coefficient and `R_m` is the corresponding next residual, so the integrand is
the squared frozen residual-output impulse kernel.  Both times are fixed.
Precision, quadrature, refinement, and the acceptance enclosure must be frozen
before any value is inspected.

The note correctly says this is neither the memory-operator norm (5) nor a PDE
certificate.  It removes the former qualitative “improves” threshold.
`AutonomousLedgerComplete` records the values only; any later response to
their ordering requires a new plan.  This blocks threshold, norm, core, and
comparison selection after the run.

### 9. Outcome priority and cumulative resources: resolved

**Lines 305--319** provide a total fail-closed result list and a fixed priority:

```text
BudgetFailure
IncompletePartitionLedger
ExactProjectionFailure
FloatingRefinementFailure
AutonomousLedgerComplete.
```

Every failure status is non-theorem-bearing, so priority cannot turn a
mathematical or resource failure into success.  The only success-shaped status
requires both exact ledgers and every predeclared floating evaluation.

**Lines 321--343** bound workers, per-attempt and cumulative wall time,
attempt count, process-tree PSS/RSS, swap, and run-directory disk.  They also
freeze the process-tree sampler, schema, precision/refinement ladder,
partition manifest, and atomic-payload convention before launch.  Resource
breach terminates the process tree and returns `BudgetFailure`; four exhausted
resumes with missing payloads return `IncompletePartitionLedger`.  Only
content-addressed completed payloads survive a resume.  No cumulative-resource
or post-selection loophole remains in the design.

## Verification and truth boundary

Verification was deliberately read-only:

1. SHA-256 recheck of the corrected B109 route and every source listed above;
2. direct re-derivation of the P/Q equations, Duhamel substitution, residual
   sign, quadratic roots, and contraction interval;
3. direct source inspection of B107's full-launch chain and four coordinate
   gates;
4. direct source inspection of B102R's planar-only reconstruction,
   orthogonality/return separation, and incomplete checkpoint; and
5. direct inspection of the sealed B105 cutoff scope.

No numerical test was needed to assess the corrected design, and the task
explicitly prohibited executing B109.  The note's final boundary is accurate:
the proposed run would certify only a frozen autonomous projection ledger and
the fixed scalar diagnostic.  The nonautonomous evolution hypotheses, all
tail/storage bounds, physical gain, nonlinear contraction, endpoint box,
trajectory, B95 entry, and global question remain open.
