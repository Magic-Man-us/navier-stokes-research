# The saturation Hessian and its negative Fourier tail

## Scope

This note gives the complete Hessian of the fixed-ray cubic-saturation
functional and proves a datum-dependent negative-tail estimate for a smooth
finite-Fourier-support stationary shape. It reduces strict full-space
coercivity to a finite quotient Hessian and an explicit Schur condition. It
does not construct a full-space stationary shape, prove a uniform quotient
estimate, or establish an infinite-dimensional local maximum.

The result is conditional and local. It does not prove an unconditional
regularity theorem, an Osgood barrier, or a global Navier--Stokes statement. It
does not solve the Clay Millennium problem and makes no novelty claim.

Let the periodic cube have side length `L` and volume `V=L^3`. Work with real,
smooth, mean-zero, divergence-free fields. Use

```text
(f,g)_E = <curl f,curl g>_L2,       ||f||_E^2=(f,f)_E,
Lambda = -Delta,                    N(v)=P(v cross curl v).
```

For a shape `v` with positive stretching, define

```text
e = (1/2)(v,v)_E,
S = (v,N(v))_E > 0,
D = (v,Lambda v)_E > 0,

Theta(v) = 27 S^4/(256 gamma e^3 D^3).                     (1)
```

Only the logarithm matters below; the fixed positive prefactor in (1) drops
out.

## Full second variation

For admissible variations `h,g`, the first variations are

```text
De[h] = (v,h)_E,
DS[h] = (h,N(v))_E + (v,N'_v[h])_E,
DD[h] = 2(h,Lambda v)_E.                                   (2)
```

The quadratic forms have second variations

```text
D^2 e(v)[h,g] = (h,g)_E,
D^2 D(v)[h,g] = 2(h,Lambda g)_E.                            (3)
```

Differentiating the cubic term in (2) gives the exact symmetric expansion

```text
D^2 S(v)[h,g]
  = (h,N'_v[g])_E + (g,N'_v[h])_E
    + (v,N''_v[h,g])_E.                                    (4)
```

If `N(v)=B(v,v)` for the repository's bilinear convolution, then

```text
N'_v[h] = B(h,v)+B(v,h),
N''_v[h,g] = B(h,g)+B(g,h).
```

There is no truncation to the support of `v` in (4).

Combining (2)--(4) yields the full bilinear Hessian

```text
D^2 log Theta(v)[h,g]
  = 4{D^2S[h,g]/S - DS[h]DS[g]/S^2}
    - 3{(h,g)_E/e - De[h]De[g]/e^2}
    - 3{2(h,Lambda g)_E/D - DD[h]DD[g]/D^2}.                (5)
```

For the amplitude direction `h=g=v`, homogeneity gives
`De=2e`, `D^2e=2e`, `DS=3S`, `D^2S=6S`, `DD=2D`, and
`D^2D=2D`; equation (5) then gives `-12+6+6=0`, as required.

## A complete bound for the cubic Hessian

Put

```text
omega = curl v,       eta = curl h.
```

Periodic integration by parts and incompressibility give the vortex-stretching
form

```text
S(v) = integral omega_i omega_j partial_j v_i dx.
```

Expanding this cubic expression at `v+epsilon h` gives

```text
(1/2)D^2S(v)[h,h]
  = integral [
      eta_i eta_j partial_j v_i
      + eta_i omega_j partial_j h_i
      + omega_i eta_j partial_j h_i
    ] dx.                                                   (6)
```

Define the datum-dependent multiplier

```text
M_v = ||grad v||_(L-infinity,op) + 2||omega||_L-infinity.   (7)
```

For a periodic divergence-free mean-zero `h`,
`||grad h||_L2=||curl h||_L2=||h||_E`. Hölder's inequality in
the three terms of (6) therefore proves

```text
|D^2 S(v)[h,h]| <= 2 M_v ||h||_E^2.                        (8)
```

Because (4) is a symmetric real bilinear form, the diagonal estimate and the
spectral theorem, equivalently polarization of its self-adjoint operator, also
give

```text
|D^2 S(v)[h,g]| <= 2 M_v ||h||_E ||g||_E.                  (9)
```

### Computable finite-Fourier majorant

The physical wave number, not the integer label, is

```text
kappa_k = (2 pi/L) k.                                      (10)
```

Let `v_k=V^(1/2) v_hat(k)` be the orthonormal Fourier coefficient, so

```text
v(x) = V^(-1/2) sum_k v_k exp(i kappa_k.x),
||v||_E^2 = sum_k |kappa_k|^2 |v_k|^2.                     (11)
```

For finite signed Hermitian support `mathcal S`, define

```text
A_v = V^(-1/2) sum_(k in mathcal S) |kappa_k| |v_k|.        (12)
```

Each matrix Fourier coefficient of `grad v` has operator norm at most
`|kappa_k||v_k|`, and
`|i kappa_k cross v_k|=|kappa_k||v_k|`. Hence

```text
||grad v||_(L-infinity,op) <= A_v,
||omega||_L-infinity <= A_v,
M_v <= 3 A_v.                                               (13)
```

Thus (8) has a completely computable constant for every displayed exact
finite-support datum. On the `2 pi` cube, `kappa_k=k`; for any other `L`, using
integer mode length in (10)--(13) would give the wrong powers of `2 pi/L`.

## Exact gradient support and the strict low--tail split

Let `mathcal S=-mathcal S` be the signed support of `v`. The first-variation
gradient from (2) is supported in

```text
Gamma = mathcal S union (mathcal S + mathcal S).            (14)
```

The first term of `DS` sees `N(v)` in the pair sum. For the second term,
pairing `N'_v[h]` with `v` requires the support of `h` to lie in
`mathcal S-mathcal S=mathcal S+mathcal S`. The `e` and `D` gradients lie in
`mathcal S`.

Choose a physical radius satisfying

```text
rho > max_(k in Gamma) |kappa_k|.                           (15)
```

Split the real divergence-free Fourier space orthogonally in enstrophy as

```text
L_rho = {h: supp h subset {|kappa_k| < rho}},
T_rho = {h: supp h subset {|kappa_k| >= rho}}.              (16)
```

The strict endpoints in (15)--(16) matter: a mode with
`|kappa_k|=rho` belongs to the tail. Condition (15) puts all of `Gamma` in the
finite-dimensional low space. For every `t in T_rho`, Fourier orthogonality and
(14) give

```text
De[t]=DS[t]=DD[t]=0.                                       (17)
```

This conclusion would be false for an arbitrary split that left a generated
gradient mode in the tail.

## Datum-dependent negative tail

Set `H_v=D^2 log Theta(v)`. Equations (5), (8), and (17) give, for
`t in T_rho`,

```text
H_v[t,t]
  = 4D^2S[t,t]/S - 3||t||_E^2/e - 6(t,Lambda t)_E/D.
```

The physical cutoff implies
`(t,Lambda t)_E >= rho^2||t||_E^2`. Consequently

```text
H_v[t,t] <= -c_rho ||t||_E^2,

c_rho = 6rho^2/D + 3/e - 8M_v/S.                           (18)
```

For every fixed finite-support datum with `S>0`, `c_rho` is positive once
`rho` is sufficiently large. This is a datum-dependent tail theorem, not a
uniform theorem over a Sobolev ball.

## The actual quotient and the low--high coupling

Assume now that `v` is a full stationary point of `Theta`, meaning (2) gives
`D log Theta(v)[h]=0` for every admissible `h`. The exact continuous symmetries
are positive amplitude and spatial translation. Their infinitesimal gauge
space is

```text
G_v = span{v} + span{partial_1 v, partial_2 v, partial_3 v}. (19)
```

Only the amplitude and actual translation generators are quotiented: zero or
linearly dependent translation vectors do not artificially add dimensions.
For example, a planar datum can have `partial_3v=0`. At a full stationary
point, invariance implies that the Hessian annihilates `G_v`.

Because (15) places the support of every gauge vector in `L_rho`, use the
enstrophy-horizontal finite space

```text
L_rho^q = L_rho intersect G_v^(perp_E).                     (20)
```

Suppose an exact finite matrix calculation proves

```text
H_v[l,l] <= -a ||l||_E^2       for every l in L_rho^q,      (21)
```

with `a>0`. For `l in L_rho^q` and `t in T_rho`, equations
(5), (9), and (17), together with Fourier orthogonality, reduce the cross block
to

```text
H_v[l,t] = 4D^2S[l,t]/S.
```

Define its actual operator norm by

```text
beta = sup |H_v[l,t]|/(||l||_E||t||_E),
```

over nonzero low and tail vectors. It is finite and has the computable coarse
bound

```text
beta <= 8M_v/S.                                             (22)
```

## Schur closure

For `h=l+t` in the horizontal quotient, (18), (21), and (22) give

```text
H_v[h,h]
  <= -a||l||_E^2 + 2beta||l||_E||t||_E
      - c_rho||t||_E^2.                                    (23)
```

The exact strict Schur condition is

```text
a c_rho > beta^2.                                          (24)
```

Under (24), the smaller eigenvalue of the positive two-by-two comparison
matrix is

```text
mu = [a+c_rho-sqrt((a-c_rho)^2+4beta^2)]/2 > 0.             (25)
```

Therefore

```text
H_v[h,h] <= -mu(||l||_E^2+||t||_E^2) = -mu||h||_E^2.       (26)
```

Equality `a c_rho=beta^2` gives `mu=0` and is insufficient. The finite low
matrix, the actual cross norm, and the tail constant must use the same strict
split (16); mixing cutoffs invalidates (23).

## Finite-dimensional instability consequence

Even without (21)--(24), any subspace on which `H_v[h,h]>=0` for every vector
injects into `L_rho`: a nonzero vector with zero low projection lies in the
strictly negative tail and is impossible. Its dimension is therefore at most
`dim L_rho`, or at most `dim L_rho^q` after quotienting the gauges.

This is the unambiguous finite-dimensional conclusion. With the minimization
sign convention, it says that `-log Theta` has finite Morse index. Equivalently,
`log Theta` has finite nonnegative co-index. Under the convention that the
Morse index counts negative directions of `log Theta` itself, the negative tail
makes that index infinite. The sign convention must be stated rather than
calling all three claims "finite Morse index."

## Why the estimate is not uniform on an H2 class

The first attempted uniform tail closure already fails at the term

```text
M_v/S.                                                       (27)
```

In three dimensions, `H^2 does not embed into W^{1,infinity}`. In particular,
there is no bandwidth-independent inequality controlling (7) by an `H^2`
norm. The finite Fourier estimate makes the failure explicit: by
Cauchy--Schwarz,

```text
A_v
  <= V^(-1/2)
     [sum_(0<|kappa_k|<=K) |kappa_k|^(-2)]^(1/2)
     ||v||_(homogeneous H2).                                (28)
```

The lattice sum in (28) diverges as `K` increases in three dimensions. Even an
independent bound for `M_v` would not control (27) on a class where positive
`S` can approach zero. Thus (18) certifies a tail only after the datum, its
physical normalization, and its positive stretching are fixed.

## Why the outermost double mode gives no contradiction

A tempting finite-support no-go argument chooses a mode `k_*` uniquely exposed
by a linear functional on `mathcal S` and tests the stationarity equation at
the outermost `2k_*`. The only pair producing that sum is `(k_*,k_*)`. Its
convective coefficient vanishes because

```text
kappa_(k_*) . v_(k_*) = 0,
```

or, in rotational form, the remaining vector is parallel to `2k_*` and is
removed by the Leray projector. In the adjoint part of `DS`, extremality leaves
only the collinear interaction `(-k_*,2k_*) -> k_*`; both velocity
coefficients are perpendicular to the same line, so that interaction also
vanishes.

Hence the outermost 2k stationarity equation reduces to `0=0`. It neither
proves nor rules out a finite-support extremizer. If the exposed face contains
several modes, the uniqueness premise fails before this cancellation is even
reached.

## Falsifiable next step

For a proposed exact stationary datum, the next proof packet must:

1. verify the full weak gradient on `Gamma`, not only a chosen family;
2. quotient exactly the amplitude and actual translations;
3. compute the finite low Hessian constant `a` and the matching cross norm
   `beta` using one physical cutoff;
4. prove `c_rho>0` and the strict Schur inequality (24); and
5. retain the topology and physical wave-number normalization in any
   neighborhood statement.

This note supplies that conditional route. It does not prove full-space
stationarity, strict quotient coercivity for an existing witness, existence of
a finite-support extremizer, or any unconditional continuation result.
