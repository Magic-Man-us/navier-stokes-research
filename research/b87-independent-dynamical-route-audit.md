# Independent audit of the B81--B85 dynamical-systems route

Date: 2026-08-29

Status: read-only independent review plus one bounded floating leakage diagnostic. This report is
not a theorem packet. It proves no invariant neighborhood, no continuation result, no full
operator eigenvalue, no blowup exclusion, no general regularity statement, and no Clay result.

## 1. Bottom line

The corrected normalization in B82--B85 is right:

```text
A(s) = L_c^-1 DN(p4(s)) - L_c^-2 Lambda,
L_c = 4394.
```

The preliminary `DN-Lambda` scout was wrong and is properly retracted. The finite statements after
that correction have appropriately narrow scopes:

1. B82 proves contraction only for the isolated 512-dimensional `E4` compression.
2. B83 exactly disproves contraction of the full instantaneous operator in the fixed adapted
   diagonal metric by a finite-support positive-form direction.
3. B84 proves that one 592-dimensional compression is Hurwitz in a nondiagonal rational metric,
   while explicitly showing that the compression is not invariant.
4. B85 supplies strong floating evidence for a positive eigenvalue of a 2,264-dimensional
   component of the 21,960-dimensional one-hop compression. It does not supply an eigenvalue of
   the full infinite operator.

The new diagnostic in this audit makes the last boundary quantitative. The normalized real B85
Ritz vector has

```text
compressed Ritz value                  68.916643011519312
compressed real residual                4.27598943922058e-12
omitted-coordinate residual           344.30274277053269
omitted residual / |Ritz value|          4.99593026771462
nonzero omitted coordinates for vector 28,532.
```

The zero extension is therefore not even a small-residual approximate eigenvector of the full
operator. The global count of 367,524 next-layer coordinates was already a warning; the
vector-specific residual is the decisive diagnostic. The B85 value cannot currently be used to
locate full spectrum or to declare full linear instability.

The same vector does retain a positive fixed-`G` Rayleigh quotient because omitted outputs are
orthogonal to a vector supported in `V85`. That says the fixed adapted norm has an instantaneous
growth direction. B83 already proves that fact exactly with a different finite-support witness.
It does not rule out a full nondiagonal metric, finite-time nonautonomous contraction, or
hypocoercive stabilization through complement variables.

Even so, contraction around this one Taylor center is a poor continuation strategy. The center
has an additive residual, no return relation, no closed metric cycle, and no scalable invariant
splitting. The strongest conceptually different route is a one-way validated Duhamel integration
from the B80 endpoint toward the already proved strict small-data basin. The bounded B87
experiment proposed below is a feasibility-and-falsification pilot for that route.

## 2. Audited bytes and provenance boundary

The report bytes reviewed were:

```text
B81 caa90f75df5a85bbad47840bfe4385e8ee9a4504322900973875b5954594edb2
B82 concept 875c01f8ee78b252d7dd7bf797b5b702e3a6309972758513f0fb71237e7868e8
B82 Phase 1 c329ce3858a44c434dcfb9136847c2033a8fdb41794e0c7c33dd5a73d0880b67
B83 58f80823e73d955eb24f6eceae30ad3ac32a5dcd1ce60c75dda95cb007a873fc
B84 219256ba3b41a3cc3c0d43aec3d1405ae88e9ac170728f8f1e34795fcc8446aa
B85 4a0dd59025b4076fd5993c85972ca2542b12e24141a59d33bc75f25d2c957b0d
```

B82--B85 lock the then-current B80 proof hash
`979e5bb5a9ec54ba75ea010913b89f482fb023e4e4a0c998e30e60ec201203d7`.
The final B80 proof hash is now
`20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835`.
The difference is exactly one removed trailing newline: appending one newline to the final bytes
reproduces the older hash. The mathematical content is unchanged, but any literal fail-closed
source lock in a scratch script will now reject the final proof until its provenance record is
updated. This is a reproducibility distinction, not a mathematical correction.

The final B80 executable remains
`c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22`.

The B82--B85 executable evidence lives in `/tmp`, not in the repository. The observed scratch
hashes agree with the hashes printed in the reports, but `/tmp` is not permanent self-contained
provenance. These documents are correctly labeled scouts rather than permanent theorem packets.

## 3. Normalization reconstructed from first principles

Let the physical equation, with viscosity one in the sealed convention, be

```text
U_t = N(U) - Lambda U,
N(U) = Pi(U cross curl U).
```

Set

```text
U(t) = L_c v(s),
s = L_c^2 t.
```

Then `U_t=L_c^3 v_s`, while quadratic homogeneity gives `N(U)=L_c^2 N(v)` and
`Lambda U=L_c Lambda v`. Dividing by `L_c^3` gives

```text
v_s = L_c^-1 N(v) - L_c^-2 Lambda v.                    (N1)
```

For `p4(s)=sum_(j=0)^4 s^j c_j`, coefficient comparison in (N1) gives

```text
(n+1)c_(n+1)
 = L_c^-1 sum_(j=0)^n B(c_j,c_(n-j))
   - L_c^-2 Lambda c_n.                                  (N2)
```

Linearizing (N1) at `p4(s)` gives

```text
e_s = A(s)e,
A(s) = L_c^-1 DN(p4(s)) - L_c^-2 Lambda.                 (N3)
```

This matches the sealed B57 recurrence and the corrected B82 construction. The independent code
check found the same factors in both matrix paths:

- B82 scales every exact `DN(c_j)` matrix by `1/L_c` and subtracts
  `|k|^2/L_c^2` on the degree-zero diagonal.
- B84/B85 exact action scales the full exact linearized nonlinear field by `1/L_c` and subtracts
  the same viscosity term mode by mode.

The preliminary `DN-Lambda` operator was faster by the wrong clock and cannot be salvaged by
reinterpreting its numerical values. Its near-`-1` logarithmic norms are invalid. The permanent
record correctly supersedes them.

## 4. Scope audit, report by report

### 4.1 B81: scalar comparison no-go

B81's conclusion is sound but must remain a conclusion about the comparison system. The retained
scalar vector field

```text
f(s,R) = mu(s)R + d(s) + Phi_C(R)
```

is outward for every constant `R>0`, and the exact implicit-root sensitivity has product
`Q_BE approximately 1.4510344615`. Therefore the current absolute-value scalar tube cannot itself
prove a constant-radius invariant ball or a contraction of its underlying scalar root map.

Neither observation proves expansion of the Navier--Stokes flow derivative. The scalar reduction
has already discarded signed dissipation/coupling information and optimized over an auxiliary
variable. B81 and B82 state this distinction correctly.

### 4.2 B82: valid finite homogeneous theorem

The exact block LDL argument is logically sufficient for

```text
d/ds (x^T G x) <= -2 eta x^T G x,
eta approximately 5.2374460593e-12,
```

for the isolated `E4` Galerkin equation throughout the B80 interval. The exact base-point lower
bound minus the exact polynomial perturbation is positive, and the conversion to a `G`-rate using
`G<=g_max I` has the right inequality direction.

The theorem does not extend to a full solution whose initial error lies in `E4`, because the full
operator sends `E4` into its complement. It also omits the Taylor residual and the quadratic error
term. The report does not overstate those omissions.

### 4.3 B83: exact obstruction to the fixed adapted metric

B83 gives more than failure of a loose Schur upper bound. Its exact finite-support divergence-free
field is a legitimate vector in the full domain, and direct Fourier pairing agrees with the
coordinate form. Outputs outside the witness support do not enter `<w,A0 w>_G`. Thus

```text
w^T(A0^T G+G A0)w / ||w||_G^2 approximately 6.6301348509 > 0
```

is an exact obstruction to instantaneous contraction of the full operator in this fixed diagonal
metric at `s=0`.

It is not an eigenvalue statement. A nonnormal Hurwitz operator can have a positive numerical
abscissa, as B84 then demonstrates on its compression.

### 4.4 B84: exact Hurwitz compression, exact noninvariance

The dyadic rational `P40` and exact positive LDL pivots for both `P40` and
`-(A^T P40+P40 A)` rigorously establish Hurwitzness of the 82-dimensional component. Combining it
with the unchanged B82 blocks establishes Hurwitzness of the 592-dimensional compression.

The 43,580 nonzero leakage entries into 21,368 omitted coordinates prevent any invariant-subspace
or full-cocycle reading. The reported leakage norm is comparable to the finite operator norm. The
report's GO/NO-GO split is correct.

### 4.5 B85: strong finite Ritz evidence only

The exact object in B85 is the sparse compression `P85 A0 P85`: 21,960 real coordinates and
292,224 exact rational nonzeros. The value `+68.916643011519` comes from floating Arnoldi on a
2,264-dimensional strongly connected component. Multiple seeds, small left/right residuals, and
condition about `1.242` make it compelling evidence for the compression. They do not make it an
interval eigenvalue proof.

Even an exact eigenvalue of `P85 A0 P85` would not be an eigenvalue of `A0`, because `V85` is not
invariant.

## 5. Why a positive compression eigenvalue does not transfer

Write the full operator in the orthogonal splitting `V85 plus V85-perp`:

```text
A0 = [ A  B ],
     [ C  D ].                                             (S1)
```

B85 computes an eigenvalue of `A`. If `Av=lambda v`, then the zero extension satisfies

```text
(A0-lambda)(v,0) = (0,Cv).                                (S2)
```

There are two independent obstacles to a spectral inference:

1. `Cv` must be small in the full graph norm before `(v,0)` is even an approximate eigenvector.
2. For a nonnormal operator, a small residual locates the pseudospectrum, not necessarily nearby
   spectrum, unless an independent resolvent bound is available.

The finite-dimensional counterexample

```text
M = [   69      1 ],
    [ -7000   -100 ]
```

has unstable one-dimensional compression `[69]`, but the full matrix has trace `-31` and
determinant `100`, hence both eigenvalues have negative real part. Complement feedback can
stabilize an unstable compression. The reverse phenomenon is also possible.

For a full PDE eigenvalue near the B85 value, a sound argument would need a tail resolvent and the
nonlinear Schur equation

```text
A-lambda - B(D-lambda)^(-1)C.                             (S3)
```

Equivalently, one could certify a Riesz projection on a contour using an interval resolvent. The
current irregular interaction closure does not give either object. The number 367,524 is not
itself a norm or a theorem, but it identifies a large unresolved block. The exact Frobenius bound
`95,871.1988` is conservative and not vector-specific.

## 6. New vector-specific leakage diagnostic

The read-only audit script is

```text
/tmp/b85_vector_leakage_audit.py
SHA-256 073ecfec5b62409988f7b6d6e9f0e96644788f4c1098fd7499bc2304c36c498f
```

It locks the primary and refined B85 sources at

```text
7348dc1524a3ca47311b6e1079069b23b99bda664aaef07ad7a1c642c91e42ba
5aea9779843252411c8b18f658186cd1853f9bed2616e649d8e09a65a53a3dfc
```

and independently reproduces the exact compression digest

```text
7dbc42bd4c238064aac24f1f4be86ed6ed58f0403c7dfd943499a1b8ed64332b.
```

For the refined seed-29 real Ritz vector, it streams the exact Fourier action of every one of the
2,264 component basis axes, accumulates all targets outside `V85` in adapted orthonormal
coordinates, and then contracts with the floating Ritz coefficients. The result is

```text
lambda                          68.916643011519312
Arnoldi residual                 7.02451752254735e-12
projected real residual          4.27598943922058e-12
full fixed-G Rayleigh           68.916643011518815
external support               28,532 coordinates
external residual norm         344.30274277053269
full zero-extension residual   344.30274277053269
external residual / |lambda|     4.99593026771462.
```

Resource record:

```text
exit 0
wall 5:32.41
user 625.87 s
system 3.00 s
CPU 189%
maximum RSS 534,380 KiB
swaps 0.
```

This is a floating diagnostic because the Ritz coefficients and final accumulation are double
precision. It is nevertheless decisive against the narrow interpretation that B85 already found
a low-residual full eigenvector: the omitted residual is fourteen orders of magnitude larger than
the compressed residual and about five times the target value.

It does not prove that the full operator lacks spectrum near `68.9`. A different full eigenvector
could have a complement component that cancels `Cv`. Establishing or excluding that requires (S3)
or a contour-resolvent certificate.

## 7. What the B85 result still says

The full fixed-`G` Rayleigh quotient of the supported real vector equals its compressed Rayleigh
quotient, since the omitted part of `A0v` is `G`-orthogonal to `v`. Therefore B85 supplies strong
floating corroboration of a full instantaneous growth direction in `G`. B83 already supplies a
smaller exact witness, so no theorem is gained by rationalizing the B85 vector merely to prove a
positive symmetric form.

The B85 compression also cannot admit any positive-definite Lyapunov metric if its positive Ritz
value is interval-certified. That would be a finite-compression theorem. It would still not rule
out a full metric with finite/complement cross terms, as the two-dimensional example above shows.

A positive instantaneous eigenvalue of the true `A(0)`, if one were eventually proved, would be
fatal to contraction in any fixed positive metric at that instant. It would not by itself rule out
finite-time contraction of a nonautonomous cocycle over a later interval. B85 has not reached even
that full-operator premise.

## 8. Is contraction or hypocoercivity structurally wrong?

The strongest justified answer is mixed:

- Fixed adapted-diagonal contraction is rigorously wrong (B83).
- Contraction of the B85 compression is almost certainly wrong and can likely be interval-certified.
- Full nondiagonal hypocoercivity is not mathematically ruled out by a noninvariant compression.
- A global continuation strategy based on this one center is structurally misaligned even if the
  full homogeneous operator is stable.

The last point is independent of the spectral question. The B80 `p4` center is not an exact
trajectory, its residual is additive, its endpoint does not return to its initial state, and the
metric has no cyclic closure. Homogeneous contraction on one tiny segment would give local
stability, not indefinite continuation. Blind interaction closure grows from 592 to 21,960 and
then exposes 367,524 omitted coordinates. That representation does not approach a scalable
invariant splitting.

Hypocoercive metrics can remain useful locally inside a validated integrator, where they reduce
error growth on each recentered slab. They should no longer be treated as the primary global
mechanism around the fixed B80 Taylor center.

## 9. Comparison of conceptually different routes

### 9.1 Validated integration to a strict small-data basin

This is the most direct fixed-datum route. A validated forward enclosure only needs to survive
until one time at which

```text
E(t) K(t) < 16 pi^4 nu^4 / 27.                            (BASIN)
```

The existing reviewed small-data theorem then supplies indefinite continuation for that one
enclosed state. This route needs no recurrence and no contraction about a stationary center.
Viscosity and a changing numerical center are used rather than fought.

The challenge is computational: the datum is sparse but spans modes through squared radius about
`1.255e9`, while exact Taylor supports grow `44, 658, 7,478, 58,142, 341,258`. A dense FFT grid at
that raw lattice radius is impossible. The integrator must use sparse exact mode arithmetic plus a
rigorous discarded-tail norm and an exponential treatment of viscosity.

### 9.2 Renormalized blowup and Conley-style exclusion

This would turn a hypothetical singularity into a bounded renormalized orbit and seek an
isolating block or exclude recurrent sets. It is conceptually attractive but presently much less
bounded. One must choose a blowup gauge, control translations/scales, prove compactness in the
renormalized tail, and connect the frozen datum to the isolating neighborhood. The current finite
compressions do not supply the required tail isolation. Conley index machinery cannot repair an
uncontrolled infinite boundary.

### 9.3 Triad-cascade travel time

A shell-to-shell lower bound on transfer time could in principle prevent arrival at infinite
frequency in finite time. The actual interaction graph is not a single cascade chain: many paths
act simultaneously, the 44-mode datum already couples widely separated scales, and Taylor support
branches by roughly an order of magnitude per degree. A pathwise travel-time sum would not bound
the superposed flux. Upgrading it to a uniform shell-flux theorem risks restating the unsolved
regularity estimate. A travel-time scout may reveal mechanisms, but it is not the strongest proof
route from the present evidence.

### 9.4 Continue finite spectral closure

An interval certificate for the B85 compression would cleanly settle that finite matrix. It would
not address the full operator, nonlinear residual, or return problem. A full spectral certificate
via radial tail resolvents is mathematically possible in principle because the Laplacian dominates
at sufficiently high radius, but the irregular one-hop set leaves immediate weakly damped omitted
modes. Another blind closure is therefore low value.

### 9.5 Selected route

Select validated one-way integration toward (BASIN). It has a known terminal theorem, uses the
dissipative direction of time, and addresses the actual frozen trajectory instead of an
instantaneous compression. The next step should be a bounded feasibility experiment, not an
announcement that the bridge already exists.

## 10. Quantitative basin baseline

For the exact 44-mode physical initial field, with volume `V=(2pi)^3`, direct exact Fourier sums
give a dimensionless small-data ratio

```text
chi(0) = [27/(16 pi^4)] E(0)K(0)
       = c_initial pi^2,

c_initial =
51508745893024961250199717867458567017690771314189040697429989239808781909692868585760673260749380
/
60934621913072813111814130504307511275803239364630457337694227363
          approximately 8.453116516666916e32,

chi(0) approximately 8.342891597581694e33.
```

Thus the initial state is extremely far from the strict small-data basin. B80 ends at normalized
time

```text
s80 = 12877599369500853/10^21,
```

or physical time

```text
t80 = 990584566884681/1485172000000000000000000000
    approximately 6.66983061143545e-13.
```

As a scale-only diagnostic, evolving the same 44 modes by the linear heat equation makes `chi`
cross one near

```text
s approximately 33,650,572.4238,
t approximately 1.74289952346.
```

This heat-only number is not an enclosure or a prediction for Navier--Stokes. It omits every
nonlinear transfer. It only motivates a bounded physical horizon `T=2` for a feasibility scout and
shows that the required bridge is vastly longer than B80.

## 11. Proposed B87: validated Duhamel basin-bridge feasibility pilot

### 11.1 Question

Can a sparse, exponentially integrated, outward-rounded Fourier enclosure advance the exact B80
endpoint ball through the initial stiff layer while keeping its a posteriori error and discarded
tail finite, and does the resulting validated state reach (BASIN) before physical time `T=2`?

This is one experiment with discriminated outcomes. It is not predeclared to pass.

### 11.2 Frozen inputs

The implementation should lock at least:

```text
B80 proof 20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835
B80 test  c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22
small-data proof d7f98d8433a4113697d306f896ff5a7ea31ff982cd5cfd7a159237be6dcd48df
small-data test  5c33fc26d2d7f652fe93437ab15a18caeebd0d8bad82bd20e416cab9286b75b0
B57 generator edbfd33ccf3dfa48ae5c52c65aabac87886058c19617fe6017e53bdd00a4a2a7
B56 launch test 18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
```

It must reconstruct the exact conversion between normalized `v,s` and physical `U,t`; this is a
hard gate against repeating B82's clock error.

### 11.3 Integrator and representation

Use physical-time variation of constants with the heat semigroup treated exactly mode by mode:

```text
U(t+h) = exp(-h Lambda)U(t)
       + integral_0^h exp(-(h-tau)Lambda) N(U(t+tau)) d tau.  (D1)
```

The center is a sparse Hermitian divergence-free Fourier dictionary. A proof path must use exact
integer mode addition and outward complex intervals; it must not use a dense aliased FFT as the
certifying engine. An FFT may be an independent diagnostic only, with the strict
`abs(k_i)<N/3` mask.

Each slab uses an order-12 or higher exponential Taylor/Chebyshev polynomial in time. Every
discarded Fourier coefficient is charged immediately to a submultiplicative rational
Gevrey/Wiener tail ball before the next convolution. Pruning without that charge is a hard
failure.

For center `a(t)` and exact error `e=U-a`, validate a local inequality of the form

```text
D+ R <= alpha(t)R + beta(t)R^2 + epsilon_res(t),            (D2)
```

with outward polynomial/interval bounds. `alpha` need not be negative: this is finite forward
validation, not an invariant-ball proof. Recenter at every accepted slab while carrying the full
validated endpoint ball.

### 11.4 Adaptive schedule and fixed resource box

Predeclare:

```text
physical horizon                   T = 2
maximum accepted slabs             4096
maximum active Fourier modes       750,000
maximum arithmetic precision       256 bits
maximum command PSS                 96 GiB
maximum wall time                   6 hours on 32 cores
```

Use geometrically growing physical steps after the stiff initial layer, but accept a step only if
(D2), Hermitian symmetry, divergence-free projection, the energy identity defect, and the
discarded-tail ledger all close. On rejection, halve the step. After a fixed number of halvings,
return method failure rather than silently changing the norm or cap.

Run an independent refinement branch with at least one higher time order, half the accepted step
ceilings, and a stricter pruning threshold. The two centers need not be identical, but their
validated state balls and `K,E` intervals must overlap at declared checkpoints.

### 11.5 Basin gate

At every accepted endpoint, compute outward intervals for physical kinetic energy and enstrophy,
including center/error/tail cross terms. Define

```text
chi_upper = [27/(16 pi^4)] E_upper K_upper.                (D3)
```

Use rational lower/upper bounds on `pi`; never decide the strict gate with a rounded decimal. Stop
successfully only when `chi_upper<1` by a predeclared positive rational margin.

### 11.6 Falsifiable outcomes

The final ledger should be a discriminated union with exactly one outcome:

```text
ValidatedBasinEntry
  Every slab, residual, tail, and endpoint enclosure closes, and chi_upper<1.

ValidatedNoEntryByHorizon
  The exact trajectory is enclosed through T=2 but chi_upper never becomes <1.

ValidationBudgetFailure
  A declared slab cannot close after the allowed refinements, or a mode/memory/time cap is hit.

RefinementMismatch
  Independent branches fail the predeclared overlap and diagnostic gates.

InconclusiveBasinGate
  The trajectory is enclosed to a checkpoint but the chi interval straddles one.
```

`ValidatedBasinEntry`, if actually obtained and independently reviewed, would combine with the
existing strict small-data theorem to establish indefinite smooth continuation only for this
single frozen datum. It would not prove an arbitrary-data theorem or solve the general problem.

`ValidatedNoEntryByHorizon` would only say this sufficient basin was not reached by `T=2`; it
would not imply blowup or failure of other continuation criteria. `ValidationBudgetFailure` and
`RefinementMismatch` falsify this implementation/norm/resource box, not the PDE trajectory.

### 11.7 Mandatory ledger fields

The experiment must freeze:

- every source hash and normalization constant;
- exact B80 endpoint center/radius and physical-time conversion;
- arithmetic precision and outward-rounding library/version;
- every time node, accepted/rejected step, polynomial order, and remainder;
- active-set and discarded-tail digests at every accepted endpoint;
- residual-polynomial, Lipschitz, and scalar-error-flow digests;
- Hermitian, divergence, mean-zero, energy-defect, and strict-dealias diagnostic gates;
- interval `K,E,chi` values and exact basin margin;
- peak active modes, PSS, CPU, wall time, and the discriminated outcome;
- literal nonclaims excluding arbitrary-data, full-spectrum, maximality, blowup, and Clay claims.

No bare floating trajectory can be labeled validated. A converged floating pilot is useful only
as resource/feasibility evidence and must use a different outcome label.

## 12. Final verdict

The corrected B82 normalization is sound. B81--B85 are strongest when read exactly as written:
successive finite or comparison-system screens, not a continuation mechanism.

The B85 `+68.9` value is strong evidence for its finite compression and strong evidence of a
fixed-`G` instantaneous growth direction. It currently says nothing decisive about full infinite
spectrum. The new vector-specific audit shows why: its zero extension leaks with residual
`344.30`, not `1e-11`. The 367,524-coordinate frontier cannot be ignored, but its count alone is
not the theorem; Schur/resolvent control is the missing object.

Full hypocoercivity is not rigorously falsified. Continuing to seek it around the fixed p4 center
is nevertheless strategically weak because residual forcing, lack of recurrence, and explosive
closure remain even if the homogeneous spectrum is stable.

The most plausible different B87 is the bounded validated Duhamel bridge-to-small-data pilot. It
has a clear terminal criterion, uses the actual trajectory, fails closed under finite resources,
and has sharply separated truth outcomes. No such bridge has yet been executed or proved.
