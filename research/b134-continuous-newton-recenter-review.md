# Independent review: B134 continuous Newton recentering

Date: 2026-08-29
Verdict: **GO**, within the theorem-design and exact-diagnostic scope below

## Frozen review chain

The exact scratch and both independent review stages were frozen before
promotion:

```text
0e43bedb813669c5ffde3336691f403b5b48d8fe083ceea17ac3ef165c47d284
  b134_continuous_newton_recenter_scratch.md
b792f815c664a71bb8a5fb7122856fc347f337b4d506c02d378b66594b986d58
  b134_continuous_newton_recenter_review.md       REVISE
eea29c4c0ef39e34c6c878c82fd26e2670cdd7235452f7957e1d925091251cc2
  b134_continuous_newton_recenter_review_v2.md    GO
4907dc0c5a500ea570739644ea53999825cea5349e896a99810dd6325c1a056b
  proofs/b134-continuous-newton-recenter.md
```

The permanent proof changes only status, paths, provenance, and the diagnostic's
transition from pending to a repository-local self-contained certificate. Its
mathematical claims and nonclaim boundary agree with the repaired reviewed
scratch. The permanent certificate source-locks this proof and this review.

## Closure of the first review finding

The sole first-review defect is closed. The repaired statement distinguishes

```text
Z             complete vector space of zero-initial-trace corrections;
A=v_0+Z       affine space of paths with fixed datum U_0;
F:A->Y        continuous residual map;
DF(v_n):Z->Y  linearization on correction directions;
S_n:Y->Z      uniformly bounded right inverse.
```

Thus `h_n=-S_n r_n` lies in `Z`, each finite center lies in `A`, summability
makes the partial correction sums Cauchy in complete `Z`, and translation by
`v_0` gives convergence in `A`. Continuity of `F:A->Y`, together with residual
convergence, identifies the affine limit as a zero having the same initial
datum. No derivative is taken outside the stated domain, and the centers are
not incorrectly declared to have zero trace.

With `a=beta R^2`, `theta=a epsilon_0<1`, and
`epsilon_(n+1)<=a epsilon_n^2`, induction gives

```text
epsilon_n<=theta^(2^n)/a,
||h_n||_Z<=R epsilon_n.
```

The proof correctly requires a smoothing pair if derivative loss prevents use
of one fixed Banach-space pair.

## Exact mathematics rechecked

- From `(c_2)_t=Delta c_2+E_2Q(c_2,c_2)` and
  `g_2=(I-E_2)Q(c_2,c_2)`, the residual is `F(c_2)=-g_2`; the first correction
  is driven by `+g_2`.
- Bilinearity gives
  `F(v+h)=F(v)+DF(v)h-Q(h,h)`. A correction satisfying
  `DF(v_n)h_n=-F(v_n)` therefore leaves exactly
  `F(v_n+h_n)=-Q(h_n,h_n)`.
- B125 supplies globally smooth `v_0=c_2`. Each finite correction is a forward
  linear parabolic equation with previously constructed smooth coefficients
  and forcing. This constructs every finite approximate center without a
  circular assumption of the full nonlinear solution.
- Seminormwise in the Frechet topology of smooth divergence-free fields,
  `r_n=O(t^q)` and zero correction trace imply `h_n=O(t^(q+1))`, hence
  `r_(n+1)=O(t^(2q+2))`.
- From exact `q_0=1`, the recurrence is `q_(n+1)=2q_n+2` and
  `q_n=3*2^n-2`. At the first correction,
  `h_0'(0)=0`, `h_0''(0)=G_1`, and
  `r_1=-(1/4)Q(G_1,G_1)t^4+O(t^5)`.

## Exact diagnostic

The hostile review reconstructed only the 44 literal B56 launch rows with a
fresh standard-library Gaussian-rational convective kernel
`-P[(u dot grad)v]`. It did not call the B132 rotational nonlinear routine.
The permanent self-contained replay reproduces:

```text
B56 launch          44 modes
B56 launch digest   090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4

G_1 support         160
G_1 grades          {-4,-3,3,4}
G_1 digest          3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508

Q(G_1,G_1) support  6350
Q(G_1,G_1) grades   {-8,-7,-6,-1,0,1,6,7,8}
Q(G_1,G_1) digest   140707a25028e50b1b42161c859c17478f09316bd567ad60dd24b77f4d929d68
zero wavevector      exact zero
```

The deterministic strongest row is the positive imaginary part at
`(6591,-6591,0)`, component index 1, with numerator

```text
91556785087488083318679344660330990264112553197843563290531181641341294424330013788042407515776000
```

and denominator

```text
115284685662771379318040156014111653020358255479259086987470230684543.
```

It is nonzero, so the first corrected residual has exact order four.

## Scope audit

- The B92--B93 full-PDE horizon remains exactly
  `2003/1920000000000000`, approximately `1.0432291666e-12`. B134 does not
  extend it.
- B130 remains a conditional Volterra/radii architecture. None of its missing
  residual, evolution, tail, resolvent, radius, endpoint, or B95 gates is
  promoted to a fact.
- B133 remains theorem design. Its weighted domains, analytic center tail,
  signed core, core-tail portals and Schur margin, directed response, and
  nonlinear closure remain obligations.
- The exact jet and conditional lemma provide no correction-size bound, no
  common B56 right-inverse constant, no Newton convergence for B56, no full
  B56 solution to `T3`, `T35`, or `T4`, no B95 entry or global continuation,
  no arbitrary-data theorem, no singularity or blowup result, and no Clay
  Millennium solution.
- The proposed signed-core preflight is falsifiable. Floating output would be
  design evidence, not a theorem.

## Verdict

**GO** applies only to the promoted theorem-design packet, the exact Newton
sign and launch-order identities, the certified finite Fourier diagnostic, and
the correctly typed conditional affine-space convergence lemma. It is not a
certificate of a missing B130, B133, B95, or PDE-continuation obligation and is
not authorization to launch a trajectory or allocate a grid.
