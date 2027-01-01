# B179: smooth stationary shape and strictly negative initial NSE curvature

## Scope

Let

```text
T3 = (R/(2*pi*Z))^3,
Lambda = -Delta,
X = real mean-zero divergence-free dot H2(T3),
f = log Theta.
```

Let `w` be the exact B175 stationary shape. B175 proves

```text
Df(w)=0 in X*.
```

B169 supplies `w in H3` before any translation Ward identity, B176 supplies the
exact amplitude-translation Hessian kernel and the direct sum `X=K direct_sum
G_w`, and B178 supplies an `L2` lower bound for the NSE vector field modulo
`G_w`. This packet combines those sealed statements. It proves that `w` lies in
every finite Sobolev space and that `f` has a strictly negative second
right-derivative at time zero along the local NSE solution launched from any
positive multiple of `w`.

This is a local theorem. It does not give an explicit time horizon, global
trajectory control, global continuation, blowup, Navier--Stokes regularity, or
a Clay solution.

## Conventions and the zero mode

Write `omega=curl w`. The symbol `Pi_0` denotes the mean-zero solenoidal Fourier
projection:

```text
(Pi_0 z)_hat(k) = (I-k tensor k/|k|^2) z_hat(k),   k != 0,
(Pi_0 z)_hat(0) = 0.
```

Thus no inverse of `|k|^2` is used at the zero mode. For the exact B175 root,

```text
e(w) = (1/2)||w||E^2,
S(w) = integral omega_i omega_j partial_j w_i dx > 0,
D(w) = (w,Lambda w)E = ||w||X^2,
f(w) = constant + 4 log S(w) - 3 log e(w) - 3 log D(w).
```

## Exact first variation of stretching

For a smooth solenoidal test field `h`, direct differentiation gives

```text
DS(w)[h]
 = integral [
     (curl h)_i omega_j partial_j w_i
     + omega_i (curl h)_j partial_j w_i
     + omega_i omega_j partial_j h_i
   ] dx.
```

Integrating both curl terms and the last derivative by parts yields

```text
DS(w)[h] = L2_pair(F_S(w),h),

F_S(w)
 = curl((omega dot grad)w)
   + curl((grad w)^T omega)
   - div(omega tensor omega).                                  (1)
```

Because `div omega=0`, the third term is also
`-(omega dot grad)omega`. Equation (1) retains all three terms. Since the test
field is mean-zero and solenoidal,

```text
DS(w)[h] = L2_pair(Pi_0 F_S(w),h).                             (2)
```

The remaining variations are

```text
De(w)[h] = (w,h)E,
DD(w)[h] = 2(h,Lambda w)E.                                    (3)
```

The factor `2` in (3) is what changes the last logarithmic coefficient from
`-3` to `-6`. Full B175 stationarity therefore says

```text
0
 = 4 DS(w)[h]/S
   - 3(w,h)E/e
   - 6(h,Lambda w)E/D.                                        (4)
```

Using `(a,b)E=L2_pair(a,Lambda b)` and (2), equation (4) becomes, in
distributions,

```text
(6/D)Lambda^2 w = (4/S)Pi_0 F_S(w) - (3/e)Lambda w.
```

Hence the exact elliptic identity is

```text
Lambda^2 w
 = (2D/(3S)) Pi_0 F_S(w) - (D/(2e)) Lambda w.                 (5)
```

The signs and the coefficients in (5) come from the `4,-3,-6` ledger. In
particular, the `F_S` term is positive and the lower-order `Lambda w` term is
negative.

## Bootstrap to every finite Sobolev order

B169 and B175 give `w in H3`. Suppose for an integer `s>=3` that `w in H^s`.
Then

```text
omega, grad w in H^(s-1).
```

On the three-dimensional torus, `H^(s-1)` is a Banach algebra because
`s-1>3/2`. Each product inside the curls and divergence in (1) therefore lies
in `H^(s-1)`, and the one exterior derivative gives

```text
F_S(w) in H^(s-2).
```

The projection `Pi_0` is bounded on every Sobolev space, while
`Lambda w in H^(s-2)`. The mean-zero inverse `Lambda^(-2)` gains four
derivatives. Applying it to (5) gives

```text
w in H^(s+2).                                                  (6)
```

Starting at `H3`, (6) gives `H5,H7,...`; Sobolev nesting supplies every
intermediate finite order. Thus

```text
w in H^m for every finite integer m,
```

and hence `w` is spatially smooth. This argument does not provide factorial
derivative bounds or an analytic radius, so it does not prove analyticity.

## Local projected NSE from a positive multiple of the root

Fix `A>0` and `nu>0`, and let the smooth local projected NSE solution satisfy

```text
u_t = N(u)-nu Lambda u,
N(u)=Pi_0(u cross curl u),
u(0)=A w.
```

The smooth initial datum gives a unique smooth solution on some nonzero local
interval. Since `S(Aw)=A^3 S(w)>0`, continuity permits shrinking that interval
so that `S(u(t))>0` and `f(u(t))` remains defined. Set

```text
r = A N(w)-nu Lambda w.                                       (7)
```

Quadratic homogeneity of `N` gives

```text
u_t(0) = A^2 N(w)-A nu Lambda w = A r.                        (8)
```

Scale invariance of `f` gives, for positive `A`,

```text
Df(Aw) = A^(-1)Df(w) = 0,
D2f(Aw)[p,q] = A^(-2)D2f(w)[p,q].                             (9)
```

The chain rule, (8), and (9) therefore give

```text
d2/dt2 f(u(t))|0+
 = D2f(Aw)[Ar,Ar] + Df(Aw)[u_tt(0)]
 = D2f(w)[r,r].                                               (10)
```

The factor `A` in (8) cancels exactly against the `A^(-2)` Hessian scaling.

## Transverse component and exact curvature

B176 proves

```text
G_w = span(w,partial_1 w,partial_2 w,partial_3 w),
X = K direct_sum G_w,
D2f(w)[gamma]=0 in X* for gamma in G_w.
```

Decompose the smooth vector `r` uniquely as

```text
r = k+gamma,   k in K,   gamma in G_w.
```

The Hessian-kernel identity gives

```text
D2f(w)[r,r] = D2f(w)[k,k].                                   (11)
```

B178 holds for every real nonlinear coefficient. Choosing its coefficient
`a=A` and using (7) yields

```text
dist_L2(r,G_w) > nu/26.                                      (12)
```

No orthogonality of the B176 direct sum is assumed. The particular gauge
vector `gamma` is merely an admissible competitor in the `L2` distance, so

```text
nu/26
 < dist_L2(r,G_w)
 <= ||r-gamma||L2
 = ||k||L2
 <= ||k||X.                                                   (13)
```

The last inequality uses the mean-zero side-`2pi` Fourier spectrum
`|k|>=1`; its direction is essential.

B175/B176 give the exact fixed-slice root coercivity

```text
-D2f(w)[k,k]
 > (20830183/250000000)||k||X^2.                              (14)
```

Combining (10)--(14), and retaining the square of `26`, gives

```text
d2/dt2 f(u(t))|0+
 < -(20830183/250000000)(nu/26)^2
 = -(20830183/169000000000)nu^2.                              (15)
```

This is the exact B179 curvature theorem.

## Nonquantitative short-time drop

Stationarity also gives

```text
d/dt f(u(t))|0+ = Df(Aw)[Ar] = 0.
```

The local solution is smooth and stays in the positive component after an
interval shrink, so the scalar curve is twice differentiable and

```text
f(u(t))
 = f(Aw) + (1/2)(d2/dt2 f(u(t))|0+)t^2 + o(t^2).
```

Taking a safe half of the Taylor quadratic contribution proves that there is
some `T>0`, not quantified here, such that

```text
0<t<T  implies
f(u(t))
 < f(Aw) - (20830183/676000000000)nu^2 t^2.                  (16)
```

There is also a clean coarser-number strengthening. Exact arithmetic gives

```text
20830183/169000000000 > 1/8788.
```

Continuity of the second derivative permits a further nonquantitative shrink
on which `f''(t)<-nu^2/8788`. Integrating twice from `f'(0)=0` gives

```text
f(u(t)) < f(Aw)-nu^2 t^2/17576.                              (17)
```

Neither (16) nor (17) supplies an explicit or uniform `T`.

## Truth boundary

The exact conclusions are:

- the B175 stationary shape belongs to every finite `H^m` and is spatially
  smooth;
- its analyticity is not certified;
- every local projected NSE solution launched from `A w`, `A,nu>0`, has the
  strict initial curvature (15);
- a nonquantitative short-time drop follows after keeping `S(u(t))>0`.

The packet does not certify an explicit time horizon, a global NSE trajectory,
global continuation, blowup, general regularity, or the Clay problem.
