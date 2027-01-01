# Conditional compactness and a uniform stationary Hessian tail

## Scope

This note proves a finite-to-infinite compactness lemma for a scale-tight class
of normalized shapes. The hypotheses use the **full enstrophy-dual residual**:
the Euler--Lagrange equation is tested against every smooth real,
mean-zero, divergence-free direction. A residual formed only from selected
Fourier modes is not covered.

The new estimate absorbs the positive square of the dissipation variation into
the negative dissipative Hessian form. It therefore uses an `H2` tail of the
base field rather than the `H3` tail in
[stationary-shape-regularity-tail.md](stationary-shape-regularity-tail.md). Full
residual control supplies a uniform `H3` bound, which makes that `H2` tail
uniform over the sequence.

The result is conditional on a positive stretching floor and a normalized
`H2` bound. Those are substantive hypotheses. In particular, the result does
not prove that full stationary shapes exist or do not exist, does not classify
their finite-dimensional quotient Hessians, does not prove an Osgood bound,
and does not solve the Clay Millennium problem.

## Real Fourier setting and norms

Work on the flat periodic cube `T_L^3` of side length `L`. Let

```text
kappa_k = (2pi/L) k,       k in Z^3,
kappa_0 = 2pi/L.
```

All fields are real, mean-zero, and divergence-free. Thus their complex
Fourier coefficients satisfy Hermitian symmetry, but the underlying Hilbert
spaces and all variations in the theorem are real. Testing a single complex
Fourier coefficient is only shorthand for testing its real and imaginary
Hermitian combinations. The projections below preserve Hermitian symmetry.

For `m>=0`, use homogeneous norms

```text
||v||_(dot H^m)^2 = sum_(k != 0) |kappa_k|^(2m) |v_hat(k)|^2.   (1)
```

The common Parseval factor can be included in every norm and pairing without
changing any argument. Set

```text
(f,g)_E = <curl f,curl g>_L2,
||v||_E = ||v||_(dot H1),
Lambda = -Delta,
e(v) = (1/2)||v||_E^2,
S(v) = (v,N(v))_E,
D(v) = (v,Lambda v)_E = ||v||_(dot H2)^2.                      (2)
```

Mean zero makes each homogeneous norm equivalent to its inhomogeneous
counterpart, with constants depending only on `L`. In particular,

```text
D(v) >= kappa_0^2 ||v||_E^2,       ||Lambda v||_E=||v||_(dot H3).  (3)
```

For `S(v)>0`, the amplitude-invariant shape functional is

```text
Theta(v) = 27 S(v)^4/[256 gamma e(v)^3 D(v)^3].                (4)
```

## Full residual and uniform constants

Let `T_(sigma,0)` be the real mean-zero divergence-free trigonometric
polynomials. For `v in H2` with `S(v)>0`, define on this test space

```text
R_v[h]
  = 4 DS(v)[h]/S(v)
    - 3(v,h)_E/e(v)
    - 6(h,Lambda v)_E/D(v).                                   (5)
```

The final pairing is initially distributional. Define

```text
r(v) = sup {|R_v[h]| : h in T_(sigma,0), ||h||_E=1},           (6)
```

with `r(v)=infinity` if (5) has no continuous extension to the
enstrophy Hilbert space. Thus finiteness of (6), unlike a finite list of
Galerkin equations, is itself a full-dual hypothesis.

Fix constants `B_L,J_L<infinity` such that every real mean-zero
divergence-free field in the indicated spaces obeys

```text
max(||curl v||_L4,||grad v||_L4) <= B_L ||v||_(dot H2),

||grad v||_(L-infinity,op) + 2||curl v||_L-infinity
  <= J_L ||v||_(dot H3).                                      (7)
```

Their finiteness follows from `H1 -> L4`, `H3 -> W^(1,infinity)`, and
mean-zero norm equivalence on the fixed torus.

## The compactness and uniform-tail theorem

### Theorem 1

Let `(v_j)` be a sequence in `H2_(sigma,0)` satisfying

```text
||v_j||_E = 1,              e_j=1/2,
S_j >= s_0 > 0,
D_j <= D_0 < infinity,
r(v_j) <= r_0 < infinity.                                      (8)
```

Define

```text
H_* = D_0/6 [r_0 + 12 B_L^2 D_0/s_0 + 6],
M_* = J_L H_*.                                                  (9)
```

Then all of the following hold.

1. Every `v_j` belongs to homogeneous, hence inhomogeneous, `H3`, and

   ```text
   ||v_j||_(dot H3) <= H_*.                                    (10)
   ```

2. A subsequence converges to some `v in H3_(sigma,0)` strongly in H2 and
   weakly in H3. It retains `||v||_E=1`, `S(v)>=s_0`, and `D(v)<=D_0`. If
   additionally `r(v_j)->0`, then `v` is a full weak stationary shape:
   `R_v[h]=0` for every `h in T_(sigma,0)`.

3. For the physical Fourier projection `P_(>=rho)`, put

   ```text
   epsilon_1,j(rho) = ||P_(>=rho) v_j||_E,
   tau_2,j(rho) = ||P_(>=rho) v_j||_(dot H2).                  (11)
   ```

   Uniformly in `j`,

   ```text
   epsilon_1,j(rho) <= sqrt(D_0)/rho,
   tau_2,j(rho) <= H_*/rho.                                   (12)
   ```

4. Let `H_j=D^2 log Theta(v_j)` be the Hessian quadratic form on `H2`. For
   every

   ```text
   rho >= 2H_*/kappa_0                                         (13)
   ```

   define

   ```text
   c_*(rho) = 3rho^2/D_0 + 6 - 8M_*/s_0 - 12D_0/rho^2.         (14)
   ```

   If `c_*(rho)>0`, then every real `t in H2_(sigma,0)` with
   `t=P_(>=rho)t` satisfies the uniform tail estimate

   ```text
   H_j[t,t] <= -c_*(rho)||t||_E^2.                             (15)
   ```

   The expression in (14) is strictly increasing in `rho>0` and tends to
   infinity. Hence one cutoff `rho_*`, depending only on
   `(L,s_0,D_0,r_0)`, makes (15) hold for every `j` and every
   `rho>=rho_*`.

### Proof of the uniform `H3` bound

The first-variation estimate from
[stationary-shape-regularity-tail.md](stationary-shape-regularity-tail.md) is

```text
|DS(v)[h]| <= C_S(v)||h||_E,

C_S(v)
  = 2||curl v||_L4 ||grad v||_L4 + ||curl v||_L4^2.            (16)
```

Equations (7)--(8) give

```text
C_S(v_j) <= 3B_L^2 D_j <= 3B_L^2D_0.                          (17)
```

Rearrange (5), use `e_j=1/2`, and apply (6), (16), and Cauchy--Schwarz:

```text
|(h,Lambda v_j)_E|
 <= D_j/6 [r_0 + 4C_S(v_j)/S_j + 6] ||h||_E
 <= H_* ||h||_E.                                               (18)
```

The smooth real trigonometric polynomials are dense in the real enstrophy
space. Riesz representation therefore shows that `Lambda v_j` belongs to that
space and has norm at most `H_*`. Equivalently,
`||v_j||_(dot H3)<=H_*`. This proves (10) without presupposing `H3` regularity.

### Proof of compactness and passage to the limit

The fixed-torus Rellich theorem makes a bounded `H3` set precompact in `H2`.
After taking a subsequence,

```text
v_j -> v strongly in H2,       v_j -> v weakly in H3.          (19)
```

The constraints of being real, mean-zero, and divergence-free are closed.
Strong `H2` convergence passes the enstrophy norm and `D` to the limit. It also
passes `S`: the first derivatives of `v_j` converge in `H1` and hence in `L4`,
so every difference in the cubic integrand has two uniformly bounded `L4`
factors and one strongly convergent factor.

For the same reason, for every fixed smooth `h`,

```text
DS(v_j)[h] -> DS(v)[h].                                        (20)
```

The first two pairings in (5) pass under strong `H2` convergence. The last one
does as well for a fixed smooth test, since it is the `dot H2` pairing of `h`
and `v_j`. If `r(v_j)->0`, then

```text
|R_(v_j)[h]| <= r(v_j)||h||_E -> 0.                            (21)
```

The positive denominator `S_j>=s_0` and (3) prevent degeneracy. Taking the
limit in (5) proves `R_v[h]=0` on the entire smooth real test space.

### Proof of the uniform tails

For `|kappa_k|>=rho`, the Fourier weights give

```text
epsilon_1,j(rho)^2
 <= rho^(-2) ||P_(>=rho)v_j||_(dot H2)^2
 <= D_0/rho^2,

tau_2,j(rho)^2
 <= rho^(-2) ||P_(>=rho)v_j||_(dot H3)^2
 <= H_*^2/rho^2.                                               (22)
```

This proves (12). Notice that a bounded `H3` sequence need not have a uniform
`H3` tail. Estimate (22) instead gives the needed uniform `H2` tail.

### Proof of the absorbed `DD` estimate and coercivity

For a tail direction `t=P_(>=rho)t`, set

```text
T = (t,Lambda t)_E = ||t||_(dot H2)^2.                         (23)
```

The complete Hessian is

```text
H_j[t,t]
 = 4D^2S(v_j)[t,t]/S_j - 4DS(v_j)[t]^2/S_j^2
   - 6||t||_E^2 + 12De(v_j)[t]^2
   - 6T/D_j + 3DD(v_j)[t]^2/D_j^2.                            (24)
```

Here `De(v_j)[t]=(v_j,t)_E` and
`DD(v_j)[t]=2(t,Lambda v_j)_E`. Fourier orthogonality and
Cauchy--Schwarz at the `dot H2` level give

```text
|De(v_j)[t]| <= epsilon_1,j(rho)||t||_E,

|(t,Lambda v_j)_E|
 = |(t,Lambda P_(>=rho)v_j)_E|
 <= T^(1/2) tau_2,j(rho).                                     (25)
```

Consequently the last two terms in (24) satisfy the absorbed DD Hessian
inequality

```text
-6T/D_j + 3DD(v_j)[t]^2/D_j^2
 <= -6/D_j [1 - 2 tau_2,j(rho)^2/D_j] T.                      (26)
```

Normalization and (3) give `D_j>=kappa_0^2`. Under (13), equations
(12) and (26) imply

```text
tau_2,j(rho)^2 <= D_j/4,

-6T/D_j + 3DD(v_j)[t]^2/D_j^2 <= -3T/D_j
 <= -3rho^2/D_0 ||t||_E^2.                                   (27)
```

The cubic Hessian estimate and (7), (10) give

```text
|D^2S(v_j)[t,t]| <= 2M_j||t||_E^2,
M_j <= M_*.                                                    (28)
```

Drop the nonpositive `-4DS(v_j)[t]^2/S_j^2` term from (24). Combining
(12), (25), (27), and (28) yields

```text
H_j[t,t]
 <= [8M_*/s_0 - 6 + 12D_0/rho^2 - 3rho^2/D_0] ||t||_E^2
 = -c_*(rho)||t||_E^2.                                        (29)
```

This is (15). It is tail coercivity only. No low-mode quotient gap, Schur
complement, or nonlinear Taylor remainder follows from it.

## Galerkin residual-gap bridge

### Proposition 2

Let `v in H3_(sigma,0)` be a normalized full stationary shape with `S(v)>0`,
and let `P_(<=N)` be any increasing Hermitian Fourier cutoff. For all
sufficiently large `N`, define

```text
w_N = P_(<=N)v / ||P_(<=N)v||_E.                              (30)
```

Then `w_N` is a real normalized finite Fourier polynomial and

```text
w_N -> v strongly in H3,
r(w_N) -> 0.                                                   (31)
```

#### Proof

Fourier summability gives `P_(<=N)v->v` in `H3`; its enstrophy norm tends to
one, so the normalization in (30) preserves this convergence. The map
`v -> DS(v)` is locally Lipschitz from `H2` into the enstrophy dual. Indeed,
expanding the difference of the two quadratic first variations and applying
`H1 -> L4` gives

```text
||DS(a)-DS(b)||_(E*)
 <= C_L (||a||_H2+||b||_H2)||a-b||_H2.                        (32)
```

The enstrophy and stretching gradients are continuous in the same topology.
The dissipative gradient satisfies

```text
sup_(||h||_E=1) |(h,Lambda(a-b))_E| = ||a-b||_(dot H3).        (33)
```

Since `S(w_N)->S(v)>0` and `D(w_N)->D(v)>0`, equations (32)--(33) prove
convergence of the complete residual in `E*`. Its limit is zero by full
stationarity.

Suppose, for example, a normalized full stationary `v` satisfied
`S(v)>=s_0` and `D(v)<=D_0`. Its truncations eventually satisfy

```text
S(w_N)>=s_0/2,       D(w_N)<=2D_0.                             (34)
```

Therefore a certified uniform finite-polynomial gap

```text
r(w) >= delta(s_0,D_0) > 0                                   (35)
```

on the relaxed class in (34), over every Fourier degree and support
cardinality, would exclude such an infinite-support full stationary shape.
This is the precise finite-to-infinite use of the lemma.

An assertion that every finite polynomial merely has `r(w)>0` is not enough:
the positive values may tend to zero. Nor does an obstruction through a fixed
number of support pairs supply (35).

## Why scale control is necessary

### A separated-shell sequence

Let `V=L^3`, `kappa_n=2pi n/L`, and set

```text
z_n(x) = sqrt(2/V) kappa_n^(-1) (0,sin(kappa_n x_1),0).        (36)
```

It is real, mean-zero, and divergence-free, and direct integration gives

```text
||z_n||_E=1,       D(z_n)=kappa_n^2,       S(z_n)=0.           (37)
```

Let `w` be a fixed normalized positive-stretching trigonometric polynomial
whose integer Fourier support has coordinate bandwidth `b`. Fix `0<alpha<1`
and, for `n>2b`, set

```text
v_n = sqrt(1-alpha^2) w + alpha z_n.                           (38)
```

The two supports are enstrophy- and dissipation-orthogonal. A mixed cubic term
would require either one shell mode to be the negative sum of two base modes,
or two shell modes to have a nonzero base mode as their negative sum. Both are
impossible when `n>2b` and the base is mean-zero. Hence

```text
||v_n||_E=1,
S(v_n)=(1-alpha^2)^(3/2)S(w)>0,
D(v_n)=(1-alpha^2)D(w)+alpha^2 kappa_n^2 -> infinity.          (39)
```

This is an explicit Fourier-shell failure of compactness under enstrophy
normalization and a stretching floor. It is not asserted to be stationary or
near-stationary; its purpose is to isolate the missing `D_0` control.

### Exact integer-dilation symmetry of stationarity

For a positive integer `n`, let `T_n v(x)=v(nx)`. The exact laws are

```text
e(T_n v)=n^2e(v),       S(T_n v)=n^3S(v),
D(T_n v)=n^4D(v),       Theta(T_n v)=n^(-6)Theta(v).           (40)
```

If `v` is normalized, put `v_n=n^(-1)T_n v`. Amplitude invariance and (40)
give

```text
||v_n||_E=1,       S(v_n)=S(v),       D(v_n)=n^2D(v),
Theta(v_n) = n^(-6) Theta(v).                                 (41)
```

If `v` is full stationary, so is every `v_n`. To see this for all tests rather
than only dilated ones, note first that the Fourier support of `v_n`, and hence
the support of every term in its first variation, lies in the sublattice
`nZ^3`. Tests off that sublattice pair to zero. Every sublattice test is
`T_n h` for a real Hermitian test `h`, and differentiating
`log Theta(T_n(v+epsilon h))=log Theta(v+epsilon h)-6log n`
together with amplitude invariance transfers stationarity exactly. The same
calculation shows

```text
r(n^(-1)T_n v)=r(v)                                            (42)
```

for normalized positive-stretching `v` with finite full residual.

Thus full stationarity plus an `S` floor cannot control `D` unless the
stationary class is empty. A fixed positive lower threshold for `Theta` does
exclude this particular replicated sequence, because its `Theta` decays like
`n^(-6)`. It does not exclude concentration at the critical local scaling.

### Localized critical scaling

Let `W` be a smooth compactly supported divergence-free field on `R3`, with
`||W||_E=1` and `S(W)>0`. For a point `x_0` in a flat torus chart and all
sufficiently large real `lambda`, define, without a cutoff,

```text
V_lambda(x) = lambda^(1/2) W(lambda(x-x_0))                    (43)
```

on its scaled compact support and extend it by zero. Compact support makes the
extension smooth. Divergence freedom is preserved, and the mean is zero because
`integral W_i = integral div(y_i W)=0`. Exact Euclidean change of variables
inside the chart gives

```text
||V_lambda||_E^2 = ||W||_E^2 = 1,
D(V_lambda) = lambda^2 D(W),
S(V_lambda) = lambda^(3/2) S(W),
Theta(V_lambda) = Theta(W).                                   (44)
```

This localized critical scaling is the remaining ultraviolet concentration
branch: a positive `Theta` threshold does not supply the `D_0` hypothesis.
Equation (44) is only a scaling obstruction and does not assert that the
localized profiles are stationary. Controlling this branch would require a
rescaled `R3` profile compactness and rigidity theorem, not the fixed-torus
Rellich argument above.

## Full stationarity versus actual-absent equations

For a finite Fourier polynomial, an actual-absent direction is outside the
occupied support. Its enstrophy and dissipation first variations vanish, so
full stationarity implies `DS=0` in that direction. The converse is false.
The actual-absent `DS=0` equations are insufficient because they omit all
occupied-mode equations and do not bound the distribution
`h -> (h,Lambda v)_E` in the enstrophy dual. Consequently they give neither
the `H3` bootstrap (18) nor the compactness and uniform-tail conclusions.
For an infinite support there may be no actual-absent lattice direction at all.

## Relation to trajectory efficiency

If a trajectory field is amplitude-normalized by `v=u/||u||_E`, then

```text
D(v) = D(u)/||u||_E^2                                         (45)
```

is a normalized mean squared Fourier scale. The theorem therefore separates a
scale-tight stationary-profile branch, where finite residual gaps could apply,
from an ultraviolet branch requiring concentration analysis.

Nothing here proves that a large value or a super-Osgood spike of
`A(t)=L nu E'(t)/E(t)^2` produces a small full residual. Tangential material
stationarity supplies only one tested direction, not (5). The theorem also
does not provide the low-mode quotient gap, a nonlinear Hessian remainder, a
dynamical exit time, or the pointwise Osgood envelope needed for continuation.

## What the tests certify

The companion tests independently check the algebraic constants in (9),
(14), and (26), the Fourier tail weights, separated-shell support
orthogonality, the integer-dilation exponents and sublattice support, the
localized scaling exponents, and this note's scope statements. The tests do
not test Rellich compactness or turn the analytic passage-to-the-limit argument
into a finite computation.
