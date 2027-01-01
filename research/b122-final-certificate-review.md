# Independent hostile review: B122 exact 2D3C-linearized shear recenter

Date: 2026-08-29

## Verdict: GO

The frozen B122 packet is mathematically sound at its stated boundary.  The
raw rotational shear interaction is nonzero but purely longitudinal, the
Leray-projected self-interaction is zero, the repository linearization has
the displayed negative-convective sign and factor two, vertical grade is
preserved, reality reduces storage to positive grades one and two, and the
center residual and correction-source signs are correct.  The source has
vertical support in grades `-4,...,4` and vanishes at time zero.

The analytic claims are also properly scoped: global smoothness of the
grade-zero 2D3C base and finite-interval well-posedness of the linear
parabolic response are standard premises.  The packet does not turn them
into a numerical validation or a nonlinear regularity result.

Reviewed bytes:

```text
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82
  proofs/b122-2d3c-linearized-shear-recenter.md
ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55
  tests/test_b122_2d3c_linearized_shear_recenter.py
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d
  research/b122-2d3c-linearized-shear-recenter-route.md
cd5a77a5d7a909e5af1510981a9d49ce95adcbd4a8e4415a877a7ab58f093579
  /tmp/b122_route_hostile_review.md
```

The last artifact is the review of the pre-repair route bytes.  I verified
that the current route implements all four required repairs: equation (9) is
now exact with the minus sign; raw versus projected shear cancellation is
distinguished; the three-block statement is limited to construction of the
center; and the proposed computation is called a design sketch rather than
an immutable experiment.

## 1. Independent exact reconstruction

I reconstructed the B56 datum from its frozen generator without importing
the B122 certificate builder.  The split returned

```text
|supp U0|=44,       |supp P0|=40,       |supp S0|=4,
U0=P0+S0.
```

Every coefficient of `U0`, hence of both projections, passed the Hermitian
reflection check, and every coefficient was transverse to its Fourier mode.
The positive shear rows were exactly

```text
S_(0,0,1)=(1,0,0),       S_(0,0,2)=(2/9,0,0),
```

with their negative Hermitian partners.  Direct exact arithmetic gives

```text
A(S0)=2(1+2/9)=22/9,
D(S0)=2(1+2(2/9))=26/9,
||S0||_(coeff,L2)^2=2(1+(2/9)^2)=170/81.
```

The independently reproduced field digests match the proof:

```text
U0   090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
P0   adb959aa53bd637e94a316e6ebd6859989cf5871fb22dc1d5a3bac6c55bcb1ab
S0   1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690
```

## 2. Raw interaction versus Leray cancellation

For a vertical shear `S0=s(z)e_1`,

```text
(S0 dot grad)S0=0,
S0 cross curl(S0)=grad(|S0|^2/2).
```

Thus the rotational vector need not be zero even though its Leray projection
is zero.  The exact convolution replay produced eight nonzero raw modes, at
vertical grades

```text
-4,-3,-2,-1,1,2,3,4,
```

and every raw vector projected to zero mode by mode.  Its canonical digest
was

```text
a404bf167ed248c49bb4bd0f06b9c8737213ccec0435aee536449c35aaf9b33f.
```

The projected field was empty with the SHA-256 empty-field digest, and the
separate nonlinear call also returned empty support.  Equations (8) and (15)
therefore make the correct projected claim and do not confuse it with raw
cancellation.

## 3. Linearization sign and factor two

With

```text
B(a,d)=P_L[a cross curl(d)],
Q(a,d)=(B(a,d)+B(d,a))/2,
```

the Frechet derivative is

```text
DN(p)b=B(p,b)+B(b,p)=2Q(p,b).
```

The paired vector identity gives

```text
p cross curl(b)+b cross curl(p)
=grad(p dot b)-(p dot grad)b-(b dot grad)p.
```

After Leray projection this is exactly the negative-convective formula in
the proof.  I recomputed `B(p,b)+B(b,p)`, the two separately projected
advective terms, and `2Q(p,b)` through separate hostile-probe functions for
each initial grade.  All three exact fields agreed.

The four independent output rows each had 40 nonzero modes, no off-grade
mode, and these digests:

```text
-2  2b049f3aa215b4800ca48760a0fa976e8ceff206d17b72adc38ccb6b9859f27d
-1  7bf9900173728124450535985648b192f02e0dc8ea8fa9e1127b90cb03ce14fe
 1  ddcd744d739f50ae3df073c508a3648750af9e274765019533b788c3c2119c26
 2  1d9e516553030b79e9bb06910639ed658367272f8df6972262fbf2a067aa9b29
```

The certificate's internal `_symmetric_bilinear` path is definition-level:
it constructs `Q` as one half of the paired rotational derivative.  That
makes its internal factor-two comparison algebraically tautological rather
than a second numerical implementation.  This is not a theorem defect: the
factor is the definition of the symmetric polarization, the frozen ledger
owns the literal factor, and the independent hostile reconstruction above
checked the two ordered `B` terms explicitly.

## 4. Grade preservation and Hermitian reduction

If `p=E_0p` and `b=E_mb`, each ordered convolution has vertical frequency
`0+m=m`.  Both the Laplacian and Leray multiplier are diagonal in Fourier
space.  Therefore

```text
E_n DN(p)E_m=0 for n!=m
```

holds for every grade-zero base field, not merely for the four launch
oracles.  No forcing couples the four homogeneous linear grade equations.
Their initial support consequently remains in `{-2,-1,1,2}` for all finite
times.

The B56 datum is real, its grade-zero projection is real, and the standard
2D3C evolution preserves reality.  The linear grade operators therefore
commute with Fourier conjugation.  Uniqueness gives

```text
b_(-n)(-k_h)=conj(b_n(k_h)),
```

so evolving only `b_1` and `b_2` is exact.  The launch oracle's negative
outputs were also exact Hermitian reflections of the positive outputs.

Equation (13) has the correct terms.  Since `p=(v,theta)` is independent of
the vertical coordinate,

```text
(p dot grad)b_n=(v dot grad_h+i n theta)b_n,
(b_n dot grad)p=(b_(n,h) dot grad_h)p,
```

and the displayed divergence constraint and grade-dependent projector are
the exact convective form of equation (2).

## 5. Residual sign, source sign, and source support

For `c=p+b`, equations (2) give the coefficient ledger

```text
c_t-Delta c:       Q(p,p)+2Q(p,b)+0Q(b,b),
Q(c,c):            Q(p,p)+2Q(p,b)+ Q(b,b).
```

Hence

```text
c_t-Delta c-Q(c,c)=-Q(b,b).
```

Substituting `u=c+w` in `u_t=Delta u+Q(u,u)` moves the residual to the other
side and yields

```text
w_t=Delta w+DN(c)w+Q(b,b)+Q(w,w),
```

so the residual sign `-1` and correction-source sign `+1` are both correct.

The pairwise sum set of `{-2,-1,1,2}` is exactly
`{-4,-3,-2,-1,0,1,2,3,4}`.  Leray does not change output frequency.  The
proof states a subset, not equality, so cancellation can only make the
actual source smaller.  At `t=0`, the exact projected shear calculation in
Section 2 gives `Q(b(0),b(0))=0`.

## 6. Analytic-premise boundary

A grade-zero divergence-free field can be written `p=(v,theta)`.  Its
horizontal part is the unforced periodic two-dimensional Navier--Stokes
solution, and its third component is a passive advected-diffusive scalar.
For the smooth finite-Fourier initial datum, standard 2D regularity and
parabolic smoothing give a global smooth `p`.

With that prescribed smooth base, each grade equation for `b_n` is a linear
uniformly parabolic system plus smooth first- and zeroth-order terms and the
order-zero Leray multiplier.  Standard linear energy/parabolic theory gives
a unique smooth solution on every finite interval.  These facts justify the
existence and exact algebraic definition of the center; they do not supply
the quantitative Fourier-tail, strain, gain, or source-size bounds still
needed downstream.  The proof says exactly that.

## 7. Locks, executable gates, and mutations

All 12 paths in `SOURCE_LOCKS` match their declared SHA-256 values.  The
source-lock digest reconstructed as

```text
224120f4fbaa7e7b0ab9fd896f35db5334ec71a87608a27f1a45b36ed77dab42,
```

and the mathematical digest reconstructed as

```text
9c3c3a1c47f5930537e99b879275cfbf68e45b2ff3e79150de1ed1e1f56455ad.
```

The focused frozen replay returned `21 passed in 0.17s`, with `69,096 KiB`
maximum RSS and zero swap.  Ruff lint and the focused formatting check both
passed.  The canonical all-source strict-mypy command passed 172 source
files.  A narrow single-file mypy invocation is not an eligible replacement
for that canonical gate because it presents the locally installed
`ns_persistence` dependency without its source and reports it as untyped.

The model validator compares every nested ledger against an independently
rebuilt expected ledger, so unenumerated nested mutations are rejected as
well as the explicit mutation matrix.  The tests explicitly reject source
lock/digest drift, top-level support and digest changes, altered analytic
premises, false numerical-validation status, removal of any nonclaim, sign
or factor changes, off-grade support, oracle digest drift, false identity
flags, source-grade expansion, false initial-zero status, extra fields, and
boolean-for-integer coercion.  Literal fields additionally pin the factor,
maximum grade, and truth values.

## 8. Truth boundary

Every proof nonclaim is represented in the frozen `NONCLAIMS` tuple and is
also enforced by exact tuple equality.  The prose does not claim numerical
validation of `p` or `b`, a trajectory bound, a bound on `Q(b,b)`, signed
gain, endpoint entry, a nonlinear graph radius, B95/B106 entry, arbitrary
data, or a Clay solution.

B122 is therefore suitable for permanent sealing as an **exact algebraic
recenter theorem only**.  The next hard step remains quantitative: validate
the actual `p+b` center and close the signed nonautonomous source-to-solution
gain, including low grades and causal return.
