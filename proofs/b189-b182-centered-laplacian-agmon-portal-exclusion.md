# B189: centered-Laplacian/Agmon exclusion of the B187 portal

## Statement and scope

Assume a smooth, mean-zero, unforced periodic three-dimensional Navier--Stokes
trajectory has a B182 preimage in the sense sealed by B187. B189 proves that
this is impossible, conditional on the explicit vector Agmon lemma stated in
Section 2. Thus the specific smooth B182 preimage is excluded.

This is not a statement about arbitrary smooth Navier--Stokes data or arbitrary
continuation. It does not prove global regularity, rule out blowup, or solve the
Clay problem.

## 1. B187 portal input

Put

```text
H = ||u||_2^2/2,  E = ||grad u||_2^2/2,  D = ||Delta u||_2^2,
x = D/(2E),       rho = E/nu^2,
theta = nu^3 E'/(gamma E^3),  gamma = 27/(8*pi^4).
```

B187, after its own standalone verifier succeeds, supplies a portal strictly
before the B182 target with

```text
F=0,  0<=sigma<1/3,  theta>19/20,
rho = (E_ref/nu^2) exp(sigma).
```

It also supplies the exact comparisons `E_ref/nu^2<1003/250` and
`exp(1/3)<=67/48`. Consequently

```text
rho < (1003/250)(67/48) = 67201/12000 < 6.                 (1)
```

Since `theta>19/20`, one has `E'>0`. The standard cubic estimate then gives

```text
x < 16 rho^2/pi^4 < 16*6^2/3^4 = 64/9,                   (2)
```

where only `pi>3` is used in the final comparison.

## 2. Centered identity and external vector Agmon lemma

Use the NSE convention `A=-Delta` and `N(u)=-P[(u dot grad)u]`, and put
`a=E/H`. Then `E'=S-nu D` with `S=<Au,N>`. Energy cancellation `<u,N>=0`
gives the exact
identity

```text
S = <(A-a)u, N(u)>,
||(A-a)u||_2^2 = D - 2E^2/H.                               (3)
```

In particular, the nonnegative squared norm in (3) gives `x>=E/H`, so the
right-hand side of the normalized estimate below is nonnegative.

The only published analytic input is the scalar periodic Agmon estimate with
constant `sqrt(2)/pi`, Appendix A, equations (A.7) and (A.14), of Lu Lu and
Charles R. Doering, *Limits on Enstrophy Growth for Solutions of the
Three-dimensional Navier--Stokes Equations*, DOI `10.1512/iumj.2008.57.3716`.
Its primary-source bytes are not vendored in this repository. B189 therefore
does not claim to replay or rehash that source.

The vector step is local and is written out here. For every point with
`u(x)!=0`, choose the fixed unit vector `e=u(x)/abs(u(x))` and apply the
published scalar estimate to the scalar field `e dot u`. At that point
`abs(u(x))=e dot u(x)`, while the scalar component's `L2`, gradient, and
Laplacian norms are at most the corresponding vector norms. Taking the
supremum in `x` gives the vector estimate with no `sqrt(3)` loss. This local
fixed-direction extension and (3) yield

```text
Lambda^2 <= 1 - (E/H)/x,
Lambda = abs(S)/[(2^(5/4)/pi) E^(3/4) D^(3/4)].            (4)
```

For a mean-zero field `H<=E`, so `E/H>=1`. Combining (2) and (4),

```text
Lambda^2 <= 1-(E/H)/x <= 1-1/x < 1-9/64 = 55/64,
Lambda^4 < (55/64)^2 = 3025/4096 < 19/20.                (5)
```

All comparisons in (1), (2), and (5) are exact rational comparisons in the
certificate.

## 3. Exact one-variable calculation

The normalized cubic/Young estimate has the form

```text
theta <= 4 Lambda q^(3/4) - 3q,  q>0.                    (6)
```

For `Lambda>0`, differentiation gives

```text
d/dq [4 Lambda q^(3/4)-3q] = 3 Lambda q^(-1/4)-3,
```

whose sole critical point is `q=Lambda^4` and whose value is `Lambda^4`.
For `Lambda=0` the supremum is `0` as `q` decreases to zero. Thus

`theta<=Lambda^4`. This contradicts the portal lower bound in (5):

```text
theta > 19/20 > 3025/4096 > theta.
```

Therefore no assumed smooth B182 preimage exists, conditional on the stated
published scalar Agmon estimate and local vector extension. B189 does not
construct a trajectory, prove an arbitrary continuation theorem, or address
the 3D Navier--Stokes Clay problem.

## 4. Independent direct centered sign barrier

The contradiction also follows without using (6). Put

```text
alpha=E/H,  t=x/alpha,  p=E*H/nu^4=rho^2/alpha.
```

At a portal `E'>0`; the centered estimate therefore has `t>1` and gives

```text
p > (pi^4/16) t^3/(t-1)^2.                                (7)
```

Elementary differentiation shows `t^3/(t-1)^2>=27/4` for `t>1`, with its
minimum at `t=3`. Thus `p>27*pi^4/64>2187/64` using `pi>3`. On the other
hand `alpha>=1`, so the portal bound in (1) gives

```text
p<=rho^2<(67201/12000)^2<2187/64.                         (8)
```

The final comparison is exact by cross multiplication. Equations (7)--(8)
are an independent sign-barrier contradiction and retain the same specific
B182-preimage scope as the preceding route.
