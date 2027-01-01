# B134 continuous Newton recentering through the stiff launch layer

Date: 2026-08-29
Status: permanent theorem-design packet with one exact launch certificate; not a PDE continuation theorem

## Frozen provenance

This packet promotes, without changing its mathematical claims, the repaired
scratch and its two independent reviews:

```text
0e43bedb813669c5ffde3336691f403b5b48d8fe083ceea17ac3ef165c47d284
  b134_continuous_newton_recenter_scratch.md
b792f815c664a71bb8a5fb7122856fc347f337b4d506c02d378b66594b986d58
  b134_continuous_newton_recenter_review.md       REVISE
eea29c4c0ef39e34c6c878c82fd26e2670cdd7235452f7957e1d925091251cc2
  b134_continuous_newton_recenter_review_v2.md    GO
```

The permanent certificate is
`tests/test_b134_continuous_newton_recenter.py`. It contains its own literal
B56 launch, independent exact Gaussian-rational algebra, permanent source
locks, mutation negatives, and the theorem-design truth boundary. It imports
neither temporary artifacts nor private helpers from another test.

## 1. Purpose and prior certified horizon

B131 and B132 do not show that the B56 trajectory is badly behaved. They show
that two positive-norm a posteriori tests are badly matched to centers whose
full-equation defect starts in a large exterior channel. For the exact B125
center,

```text
F(c_2):=(c_2)_t-Delta c_2-Q(c_2,c_2)=-g_2,
g_2(0)=0,                         g_2'(0)!=0.
```

Feeding `g_2` directly into DR1 or MP3 destroys those sufficient criteria.
The proposed pivot removes the signed defect by solving the linearized
equation it actually drives, then recenters and repeats. This is Newton's
method in path space, not another scalar residual estimate.

B92--B93 already construct the actual full-PDE mild solution through exactly

```text
2003/1920000000000000 = 1.043229166666...e-12.
```

B134 neither replaces nor extends that certified horizon. It designs a better
center for a possible bridge toward `T3`, `T35`, or `T4`.

## 2. Exact continuous-Newton identity and signs

Let

```text
F(v)=v_t-Delta v-Q(v,v),
DF(v)h=h_t-Delta h-DN(v)h,
DN(v)h=Q(v,h)+Q(h,v).
```

Suppose `v_n` is a smooth divergence-free path with fixed initial datum
`v_n(0)=U_0`, put `r_n=F(v_n)`, and define

```text
DF(v_n)h_n=-r_n,                    h_n(0)=0,             (2.1)
v_(n+1)=v_n+h_n.                                          (2.2)
```

Exact bilinearity gives

```text
F(v_n+h_n)
 =F(v_n)+DF(v_n)h_n-Q(h_n,h_n)
 =-Q(h_n,h_n),                                            (2.3)
r_(n+1)=-Q(h_n,h_n).                                     (2.4)
```

There is no omitted cross term. At `v_0=c_2`, the conventional residual is
`-g_2`, so the correction is driven by `+g_2`:

```text
(h_0)_t=Delta h_0+DN(c_2)h_0+g_2,       h_0(0)=0,         (2.5)
F(c_2+h_0)=-Q(h_0,h_0).                                  (2.6)
```

B125 makes `c_2` globally smooth. Inductively, every finite successor exists
uniquely and smoothly on each finite time interval because its correction is
a forward linear parabolic problem with a previously constructed smooth
coefficient and smooth forcing. This constructs globally defined finite
approximate centers; it neither assumes nor proves convergence to a full
nonlinear Navier--Stokes solution.

## 3. Launch-order squaring

In the Frechet space of smooth divergence-free fields, interpreted seminorm
by seminorm, if `r_n(t)=O(t^q)`, the zero initial trace and Duhamel formula give

```text
h_n(t)=O(t^(q+1)),
r_(n+1)(t)=O(t^(2q+2)).
```

Starting at the exact order `q_0=1`, the guaranteed recurrence is

```text
q_(n+1)=2q_n+2,       q_n=3*2^n-2,

residual orders:      1, 4, 10, 22, 46, ...
correction orders:    2, 5, 11, 23, 47, ... .            (3.1)
```

These are lower bounds if an exceptional leading quadratic coefficient
vanishes. For the first B125 correction it does not vanish. With
`G_1=g_2'(0)`, differentiation of (2.5) gives

```text
h_0'(0)=0,        h_0''(0)=G_1,
h_0(t)=(1/2)G_1 t^2+O(t^3),
r_1(t)=-(1/4)Q(G_1,G_1)t^4+O(t^5).                       (3.2)
```

The permanent independent certificate reconstructs from 44 literal B56 rows:

```text
B56 launch support  44
B56 launch digest   090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4

G_1 support         160
G_1 grades          {-4,-3,3,4}
G_1 digest          3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508

Q(G_1,G_1) support  6350
Q(G_1,G_1) grades   {-8,-7,-6,-1,0,1,6,7,8}
Q(G_1,G_1) digest   140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68
mean mode            exact zero
```

Its deterministic strongest scalar is the positive imaginary part of
component index 1 at `(6591,-6591,0)`, with exact value

```text
91556785087488083318679344660330990264112553197843563290531181641341294424330013788042407515776000
----------------------------------------------------------------------------------------------- .
115284685662771379318040156014111653020358255479259086987470230684543
```

Therefore the first corrected residual has exact order four. The return grades
`-1,0,1` must remain explicit; no permanent exterior gap is inferred.

## 4. Conditional convergence gate on the correct affine domain

Let `Z` be a complete vector space of zero-initial-trace corrections, let
`A=v_0+Z` be the affine space of paths with fixed datum `U_0`, and let `Y` be a
residual space. Assume `F:A->Y` is continuous and

```text
||Q_path(a,b)||_Y<=beta ||a||_Z ||b||_Z                  (4.1)
```

for `a,b in Z`. Assume every Newton linearization used by the iteration is a
map `DF(v_n):Z->Y` with a right inverse `S_n:Y->Z` satisfying

```text
DF(v_n)S_n=I,          ||S_n||_(Y->Z)<=R.                 (4.2)
```

Choose `h_n=-S_n r_n`, write `epsilon_n=||r_n||_Y`, and set
`theta=beta R^2 epsilon_0`. Then

```text
||h_n||_Z<=R epsilon_n,
epsilon_(n+1)<=beta R^2 epsilon_n^2,
epsilon_n<=theta^(2^n)/(beta R^2)   when theta<1.         (4.3)
```

The correction norms are summable in complete `Z`, so the partial sums
converge in `Z` and `v_n` converges in the affine space `A`. Continuity of
`F:A->Y` identifies the limit as a zero of `F` with the same initial datum.
This is conditional: it does not assert that one common `R` exists for B56.
In a derivative-lost scale, (4.1)--(4.2) must be replaced by a corresponding
smoothing pair, not silently imposed on one space.

## 5. Relation to B130 and B133

The intended architecture remains:

```text
finite signed core          validates each directed correction h_n,
graph/vertical analytic tail bounds the infinite complement,
Newton recentering          squares the certified residual,
matrix-free Volterra bound  controls the remaining nonlinear error,
B95 traces                  provide the final global handoff.
```

B130 is still a conditional Volterra/radii architecture. B133 is still theorem
design with unproved weighted domains, analytic center tail, signed core,
core-tail portals and Schur margin, directed response, and nonlinear closure.
B134 imports none of those obligations as facts. Computing a directed Newton
correction still requires a rigorous local inverse or evolution bound for the
nonlinear remainder around the corrected center.

## 6. Falsifiable next preflight

Before extending B127 or allocating a full `N=96` state, freeze a tiny first
slab and compare on exactly the same mode/time domain:

1. `c_2`;
2. `c_2+h_0`, with `h_0` solving (2.5);
3. `c_2+h_0+h_1`, with `DF(c_2+h_0)h_1=Q(h_0,h_0)`.

For each center, certify the complete residual including time and Fourier
tails, launch order and first exact coefficient, signed directed response,
B133 core-tail portals, the B130 nonlinear radius inequality, and any B106
endpoint traces. Predeclared outcomes are
`NewtonResidualSquaringPass`, `LinearResponseGateFailure`,
`AnalyticTailGateFailure`, `NonlinearRadiiGateFailure`, and
`ResourceGateFailure`. Scaling is allowed only after directed interval
residual shrinkage; a floating reduction is design evidence, not a theorem.

## 7. Missing obligations and truth boundary

Still missing are a certified finite/infinite evolution operator for (2.1), an
analytic center tail for exact `c_2`, interval time reconstruction, core-tail
Schur bounds, a nonlinear contraction radius, and a B95 endpoint.

This packet supplies no bound on any correction size, no common B56
right-inverse bound, no Newton convergence for B56, no full B56 solution
through `T3`, `T35`, or `T4`, no B95 entry or global continuation, no
arbitrary-data theorem, no singularity or blowup statement, and no Clay
Millennium solution. Its exact claims are the Newton sign identity, finite
linear-parabolic construction, launch-order recurrence, certified finite
Fourier diagnostic, and the explicitly conditional affine-space lemma above.
