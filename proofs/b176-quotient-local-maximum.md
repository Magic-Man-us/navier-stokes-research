# B176 quotient-local strict maximum

## Result and boundary

Let

```text
X = real mean-zero divergence-free dot H2(T3),
Omega+ = {u in X : S(u)>0},
f(u) = log Theta(u),
G = R x T3,
(s,y).u = exp(s) tau_y u.
```

The sealed B175 theorem supplies a shape `w in H3`, full criticality
`Df(w)=0 in X*`, the closed fixed slice `K=ker B`, and

```text
-D2f(w)[k,k] > (20830183/250000000)||k||X^2,   k in K.
```

It also proves that the four-by-four Ward matrix

```text
J = B Gamma_raw(w),
Gamma_raw(w)=(w,partial_1 w,partial_2 w,partial_3 w),
```

has smallest singular value strictly larger than
`999999994249/2000000000000`.

This packet proves that the class `[w]` is a strict local maximum of both
`log Theta` and `Theta` on `Omega+/G`. It also proves

```text
ker D2f(w) = span{w,partial_1 w,partial_2 w,partial_3 w}.
```

The conclusion is local on the quotient. It proves no global maximum, sharp
constant, stationary Navier--Stokes solution, trajectory theorem, NSE
regularity theorem, or Clay claim.

## Functional domain and symmetry

The stretching `S` is a continuous cubic polynomial on `X`; enstrophy and
dissipation are continuous quadratic polynomials. Hence `Omega+` is open and
`f` is `C3` there. Positive amplitude and translation preserve `Omega+` and

```text
f(exp(s) tau_y u)=f(u).
```

Indeed `S`, `e`, and `D` have amplitude degrees three, two, and two, so the
degree in `4 log S-3 log e-3 log D` is `12-6-6=0`. Translation invariance
follows from the periodic integrals. Since the exponential is strictly
increasing, `f` and `Theta` have the same strict maxima.

## Why the ordinary H2 action inverse theorem is invalid

The action `(y,u) -> tau_y u` is jointly strongly continuous on `H2`, but it
is not `C1` as a map into `H2`. Its formal translation derivative is
`partial_j u`, which belongs only to `H1` for a generic `H2` field. Therefore
one may not apply the Banach inverse-function theorem directly to

```text
(s,y,k) -> exp(s) tau_y(w+k)          into H2.
```

Passing to an `H3` neighborhood does not repair the same-space action: its
translation derivative costs `H4`. No such full-action differentiability is
used below.

## The finite-observable H2 slice

The map `B:X->R4` consists of four fixed unit-mode `X`-coordinate
evaluations. Put

```text
K = ker B,
Sigma_w = {u:B(u)=B(w)} = w+K.
```

Consider only the four gauge equations

```text
Psi(u,s,y) = B(exp(s) tau_y u)-B(w).                         (1)
```

Although the full action is not differentiable on `H2`, (1) is real analytic
on `X x R4`. For a selected mode `k`, translation merely rotates its two real
phase coordinates:

```text
B_i(tau_y u)
 = cos(k.y) B_i(u) +/- sin(k.y) B_i_perp(u),
```

where both coordinate covectors are continuous on `X`. Thus only finitely
many sine/cosine functions and continuous linear covectors occur.

At `(w,0,0)`,

```text
D_(s,y) Psi(w,0,0) = B Gamma_raw(w) = J.                    (2)
```

B175 proves that `J` is invertible. The parameterized Banach implicit-function
theorem applied to (1), with `u in X` as the Banach parameter and `(s,y) in
R4` as the solved variable, gives an `H2` neighborhood `U` of `w` and unique
small continuous parameters `s(u),y(u)` such that

```text
N(u) = exp(s(u)) tau_(y(u)) u = w+k(u),
k(u) in K.                                                   (3)
```

Joint strong continuity of translations on `H2` makes `N` continuous. The
proof needs neither a differentiable full action nor an `H3` or `H4`
neighborhood.

## Directed Taylor radius

B175 bounds the distance from the exact `v12` center to `w` strictly by

```text
R = 1917/1000000000000.
```

This packet replays its exact rational denominator and third-derivative
formulas on the enlarged radius

```text
rho = 1/1000000000000,
R' = R+rho = 959/500000000000.
```

The replay proves that the enstrophy, dissipation, and stretching denominator
floors remain positive and

```text
|D3f(u)[a,b,c]| < 2439000 ||a||X ||b||X ||c||X              (4)
```

throughout that ball. Thus for `k in K`, `||k||X<=rho`, and `0<=t<=1`,

```text
-D2f(w+t k)[k,k]
 >= (c_root-2439000 rho)||k||X^2
 = (83318293/1000000000)||k||X^2
 > (1/13)||k||X^2.                                         (5)
```

Full criticality removes the linear Taylor term. The integral remainder and
`integral_0^1 (1-t)dt=1/2` give

```text
f(w+k)-f(w)
 = integral_0^1 (1-t)D2f(w+t k)[k,k]dt
 < -(1/26)||k||X^2                                         (6)
```

for every nonzero `k in K` of norm at most `rho`.

Shrink `U` in (3) so that `||k(u)||X<=rho`. Invariance and (6) yield

```text
f(u)=f(N(u))<=f(w)-(1/26)||k(u)||X^2.
```

Equality holds exactly when `k(u)=0`, which is equivalent to `u` lying in the
`G`-orbit of `w`. The quotient map is open because the saturation of an open
set is the union of its group translates. Hence the image of `U` is a
quotient neighborhood on which `[w]` is the unique maximizing class.

## Exact Hessian kernel

B175's `H3` bootstrap places every generator

```text
w, partial_1 w, partial_2 w, partial_3 w
```

in `X`. Therefore each one-parameter orbit through `w` is `C1` into `X`; no
second orbit derivative and no `H4` regularity is required. Invariance sends
the full critical point `w` to full critical points, so

```text
Df(g.w)=0 in X*.
```

Differentiating this identity once along each orbit gives

```text
D2f(w)[gamma]=0 in X*,   gamma in G_w,                      (7)
G_w=span{w,partial_1 w,partial_2 w,partial_3 w}.
```

Invertibility of `B Gamma_raw(w)` implies `B|G_w` is an isomorphism onto
`R4`, and consequently

```text
X = K direct_sum G_w.                                      (8)
```

For `h=k+gamma`, equations (7)--(8) give
`D2f(w)[h,h]=D2f(w)[k,k]`. Fixed-slice strict negativity then shows that a
Hessian-kernel vector has `k=0`. Thus the kernel is exactly `G_w`, and the
induced quotient Hessian is strictly negative.

## Frozen evidence

The certificate independently locks the sealed B175 Python source, proof,
certificate, and summary at commit `657983bcaf029b6f60d7ec0c91be2832775b5388`,
tag `breakthrough-175-stationary-shape-root`. It also locks the exact current
bytes of `stationary_center_bridge.py` and `stationary_tail_multiplier.py`,
whose constants and directed interval helpers are used by the enlarged-radius
`D3` replay. It reparses B175 and rejects restricted-only stationarity, a
singular Ward matrix, missing `H3` regularity, any drift in the certified
coercivity, and any drift in either imported replay helper.

The conclusion is exactly `EXACT_QUOTIENT_LOCAL_STRICT_MAXIMUM_ONLY`.
