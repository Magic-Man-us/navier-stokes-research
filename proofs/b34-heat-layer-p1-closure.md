# The B34 heat layer converges and satisfies a family-uniform P1

## Exact scope

This packet closes the question left open by B34--B35 for the specific isolated-wave family. On
every fixed rescaled interval, the actual smooth Navier--Stokes trajectories have a uniform `H^2`
approximation by the frequency-dependent isolated heat evolution, and their centered scalar
converges to the profile predicted by the first three jets. A logarithmically growing rescaled
interval then joins that boundary layer to ordinary strong stability near the B13 trajectory.
Consequently the entire B34 sequence satisfies a common forward, launch-time reverse-Holder
estimate at `q=3`.

This is a family-specific smooth theorem. It does **not** prove P1 uniformly over arbitrary
solutions, cutoffs, Galerkin dimensions, or weak limits. It does not control the positive Jordan
variation introduced in B35, close the adaptive B30 amplitude theorem, prove continuation or
global regularity, or solve the Clay Millennium problem.

Work at unit viscosity with

```text
x_theta=N(x)-Lambda x,             N(x)=P_Leray(x cross curl x). (1)
```

The B34 data are

```text
w_n=a_nw_0+b_ne_n,
a_n=(n^2-1)/(n^2+1),               b_n=2/(n^2+1),          (2)
```

where the exact B13 base `w_0` and isolated plane wave `e_n` have the norms recorded in B34.

## Exact norm convergence and the common strong interval

The base and high pair have disjoint Fourier supports. Since
`a_n-1=-2/(n^2+1)`, exact orthogonality gives

```text
||w_n-w_0||_2^2=856/(n^2+1)^2,
||w_n-w_0||_(Hdot^1)^2=672/(n^2+1).                       (3)
```

Thus `w_n->w_0` strongly in `H^1`. The Pythagorean normalization and the palinstrophy formula give

```text
||w_n||_(Hdot^1)^2=168,
||w_n||_(Hdot^2)^2
 =652a_n^2+168n^4b_n^2<1324.                              (4)
```

The inhomogeneous `H^2` norms are therefore uniformly bounded as well. Standard periodic `H^2`
local well-posedness supplies constants `T_*>0` and `M<infinity`, independent of `n`, such that
every trajectory `x_n` exists on `[0,T_*]` and

```text
sup_n sup_(0<=theta<=T_*) ||x_n(theta)||_(H^2)<=M.         (5)
```

This is a local theorem on a bounded `H^2` family, not a global a priori bound.

## A uniform Sobolev Duhamel estimate

On the three-torus the bilinear map obeys

```text
||N(f)||_(H^1)<=C_N||f||_(H^2)^2,                         (6)
```

and the heat semigroup gains one derivative:

```text
||exp(-tLambda)g||_(H^2)<=C_H t^(-1/2)||g||_(H^1).        (7)
```

The first estimate follows from the Sobolev multiplier law
`H^2 times H^1 -> H^1`; the second is the spectral maximum of
`|k|exp(-t|k|^2)`. Duhamel's formula and (5)--(7) give

```text
||integral_0^theta exp(-(theta-r)Lambda)N(x_n(r))dr||_(H^2)
 <=2C_HC_NM^2 sqrt(theta).                                (8)
```

Put `theta=s/n^2`. The high pair is one Laplacian eigenfunction, so its linear evolution is exact:

```text
exp(-sLambda/n^2)b_ne_n=b_nexp(-s)e_n.                    (9)
```

The finite base satisfies

```text
||a_nexp(-sLambda/n^2)w_0-w_0||_(H^2)
 <=2||w_0||_(H^2)/n^2+S||w_0||_(H^4)/n^2                 (10)
```

for `0<=s<=S`. Combining (8)--(10) proves the actual-trajectory decomposition

```text
boxed:
x_n(s/n^2)=w_0+b_nexp(-s)e_n+rho_n(s),

sup_(0<=s<=S)||rho_n(s)||_(H^2)
 <=[2||w_0||_(H^2)+S||w_0||_(H^4)]/n^2
   +2C_HC_NM^2 sqrt(S)/n.                                (11)
```

The bound is explicit in `S`; it has no hidden exponential constant. In particular it holds both
for every fixed `S` and for `S_n=log n`, where the right side tends to zero.

## The actual fast-layer profile

Let

```text
bar x_n(s)=w_0+b_nexp(-s)e_n.                             (12)
```

For `n>=5`, exact support separation and `N(e_n)=0` give

```text
bar X_n=168+168n^2b_n^2exp(-2s),
bar P_n=652+168n^4b_n^2exp(-2s),
bar T_n=2,
bar E_(3,n)=23,             bar F_(3,n)=0,
bar delta_(3,n)=46/bar X_n.                               (13)
```

Here

```text
X=||Lambda^(1/2)x||_2^2,       P=||Lambda x||_2^2,
T=(Lambda x,N(x))_2,
E_3=(1/2)||P_3x||_2^2,         F_3=(P_3x,P_3N(x))_2,
delta_3=2E_3/X-F_3/T.                                    (14)
```

The needed statement is uniform local Lipschitz continuity, not mere pointwise continuity on an
infinite-dimensional bounded set. If `f,g` lie in one `H^2` ball, the Sobolev product estimate and
the contraction of `P_3` give

```text
|X(f)-X(g)|+|P(f)-P(g)|+|T(f)-T(g)|
 +|E_3(f)-E_3(g)|+|F_3(f)-F_3(g)|
 <=C_M||f-g||_(H^2).                                      (15a)
```

On a subregion with positive `X,T` floors, the quotient and product rules give the same uniform
local Lipschitz control for `delta_3` and `J_3`. Equations (11)--(13) therefore prove, uniformly
for `0<=s<=S`,

```text
X_n(s/n^2)->168,
P_n(s/n^2)->652+672exp(-2s),
T_n(s/n^2)->2,
E_(3,n)(s/n^2)->23,
F_(3,n)(s/n^2)->0,
delta_(3,n)(s/n^2)->23/84.                               (15)
```

Use the division-free physical signal

```text
J_q
 =P^(1/4)X^(-5/4)[2TE_q/X-F_q]
 =P^(1/4)X^(-5/4)T delta_q.                               (16)
```

It agrees with `D^(1/4)R_q` on the positive chart but remains meaningful without dividing by
`T`. Since the limits in (15) are positive, (16) gives the uniform profile theorem

```text
boxed:
J_(3,n)(s/n^2)/J_(3,n)(0)
 ->[(163+168exp(-2s))/331]^(1/4)                           (17)
```

on every fixed `0<=s<=S`. This is the B35 candidate profile for the actual nonlinear trajectories,
not merely for their Taylor jets.

## A two-regime bridge across one common window

Take `S_n=log n` and `theta_n=(log n)/n^2`. Equation (11) and the high-mode part of (12) give

```text
||rho_n||_(Linf(0,S_n;H^2))=O(sqrt(log n)/n),
||b_nexp(-S_n)e_n||_(H^2)=O(1/n).                         (18)
```

Also `x_0(theta_n)->w_0` in `H^2`. Hence

```text
x_n(theta_n)-x_0(theta_n)->0       strongly in H^2.        (19)
```

The exact reference (13) has, uniformly for `0<=s<=S_n`,

```text
bar T_n=2,       bar delta_(3,n)>0,
bar D_n=bar P_n/bar X_n<1324/168=331/42<9.                (20)
```

Equations (11), (18), and continuity transfer strict positive `T,delta_3` floors and a strict
`D<9` margin to `x_n` on `[0,theta_n]` for all sufficiently large `n`.

Choose `h>0` so small that the B13 trajectory `x_0` has the same strict floors and `D<9` on
`[0,h]`. The `H^2` difference estimate, obtained by pairing the restarted difference equation
with `Lambda^2(x_n-x_0)` and using the locally Lipschitz form of (6), gives

```text
sup_(theta_n<=theta<=h)||x_n(theta)-x_0(theta)||_(H^2)
 <=exp(CM^2h)||x_n(theta_n)-x_0(theta_n)||_(H^2).          (19a)
```

The constant is independent of `theta_n->0`. Equations (19) and (19a) transfer the base floors to
`x_n` on `[theta_n,h]`. Thus there are `N`, `j_*>0`, and `j^*<infinity` such that for `n>=N`,

```text
0<j_*<=J_(3,n)(theta)<=j^*,
T_n(theta)>0,       delta_(3,n)(theta)>0,       D_n(theta)<9
                                                        (21)
```

throughout `[0,h]`. Each of the finitely many indices `5<=n<N` has the same strict properties at
zero by B34, so continuity and a final shrinking of `h` extend (21), with adjusted constants, to
the entire sequence.

Set `c_0=9h`. The cutoff `q=3` satisfies the `eta=1` scale condition `D<q^2` on `[0,h]`, while the
actual family-specific gap floors in (21) supply eligibility. They imply the family-uniform
forward endpoint estimate

```text
boxed:
J_(3,n)(0)^2
 <=C_P1 3^2 integral_0^(c_0 3^(-2)) J_(3,n)(theta)^2 dtheta,

C_P1=(j^*)^2/(c_0j_*^2),             n>=5.               (22)
```

The same bounds give the corresponding reverse-Holder estimate on any smaller centered subwindow
contained in `[0,h]`, with its own window constant.
For B30's stronger condition `D<=(q/eta)^2`, the fixed choice `q=3` has a uniform initial margin
only for `eta<sqrt(378/331)`; `eta=1` is covered by (20). A larger coercive `eta`, an adaptive bank,
or a cutoff-uniform theorem is not obtained here.

## Truth boundary

- Equations (3)--(4) and (13) are exact rational Fourier identities. The regressions reconstruct
  the complete nonlinear support of the ideal reference rather than assuming that its high wave
  stays isolated.
- Equations (5)--(11) use only standard local `H^2` theory for zero-mean torus fields and an
  explicit heat-semigroup estimate on a uniformly bounded family. They do not assume a global
  high Sobolev norm.
- The logarithmic bridge (18)--(22) proves that B34 is not a counterfamily to P1. It does not prove
  P1 for another family, a general cutoff-uniform residence theorem, or B35's Jordan-variation
  criterion.
- No Galerkin-uniform weak compactness, terminal trace, amplitude bound, continuation theorem,
  global-regularity theorem, or Clay solution follows.
