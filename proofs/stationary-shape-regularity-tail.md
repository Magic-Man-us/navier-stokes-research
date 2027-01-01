# Stationary-shape regularity and the general negative Hessian tail

## Scope

This note removes the finite-Fourier-support hypothesis from the negative-tail
theorem in [saturation-hessian-tail.md](saturation-hessian-tail.md). A full weak
stationary shape in `H2` automatically lies in `H3`. Its saturation Hessian is
strictly negative on all sufficiently high Fourier modes after two explicit
tail corrections are retained.

The theorem is conditional on full stationarity. It does not prove that a
stationary shape or maximizer exists, does not prove quotient coercivity, and
does not provide the nonlinear remainder estimate needed for a local maximum
in the `H2` topology. It gives no Osgood barrier or unconditional continuation
theorem and does not solve the Clay Millennium problem.

Let the periodic cube have side length `L`. Work with real, mean-zero,
divergence-free fields and set

```text
(f,g)_E = <curl f,curl g>_L2,       ||f||_E^2=(f,f)_E,
Lambda = -Delta,                    N(v)=P(v cross curl v).
```

For `v in H2` with positive stretching, define

```text
e = (1/2)||v||_E^2 > 0,
S = (v,N(v))_E > 0,
D = (v,Lambda v)_E = ||v||_(homogeneous H2)^2 > 0,

Theta(v) = 27 S^4/(256 gamma e^3 D^3).                     (1)
```

All stationarity identities below are initially tested against smooth
mean-zero divergence-free trigonometric polynomials. This avoids assuming the
regularity that the first theorem proves.

## Weak stationarity bootstraps `H2` to `H3`

Write

```text
omega = curl v,       eta = curl h.
```

The vortex-stretching form and its first variation are

```text
S(v) = integral omega_i omega_j partial_j v_i dx,

DS(v)[h] = integral [
    eta_i omega_j partial_j v_i
  + omega_i eta_j partial_j v_i
  + omega_i omega_j partial_j h_i
] dx.                                                        (2)
```

On a periodic divergence-free mean-zero field,
`||grad h||_L2=||eta||_L2=||h||_E`. Hölder's inequality gives

```text
|DS(v)[h]| <= C_S(v)||h||_E,

C_S(v)
  = 2||omega||_L4 ||grad v||_L4 + ||omega||_L4^2.            (3)
```

The constant is finite because `v in H2` implies
`omega,grad v in H1`, and `H1` embeds into `L4` on the
three-dimensional torus.

Assume that `v` is a full weak stationary point of `log Theta`. The first
variation is

```text
4 DS(v)[h]/S - 3(v,h)_E/e - 6(h,Lambda v)_E/D = 0.           (4)
```

For `v in H2`, the last pairing in (4) is a distributional pairing on the
smooth test space; it is not assumed in advance to be bounded in the
enstrophy norm. Equations (3)--(4) prove the extension

```text
|(h,Lambda v)_E|
  <= (D/6)[4C_S(v)/S + 3||v||_E/e] ||h||_E.                 (5)
```

Finite Fourier polynomials are dense in the mean-zero enstrophy Hilbert
space. Riesz representation, equivalently testing each Fourier mode and
summing the resulting square coefficients, now gives

```text
||Lambda v||_E = ||v||_(homogeneous H3)
  <= (D/6)[4C_S(v)/S + 3sqrt(2e)/e].                        (6)
```

Thus every `H2` full weak stationary shape lies in homogeneous `H3`. Mean zero
converts this to inhomogeneous `H3`. If `kappa_0=2pi/L`, then for the standard
Fourier Sobolev norm

```text
||v||_H3
  <= (1+kappa_0^(-2))^(3/2) ||v||_(homogeneous H3).          (7)
```

In three dimensions, `H3` embeds into `W^(1,infinity)`. Therefore

```text
M_v = ||grad v||_(L-infinity,op) + 2||omega||_L-infinity
```

is finite for every shape covered by the theorem. This is a datum-dependent
conclusion; (6) contains `C_S(v)/S` and is not a uniform bound on an `H2` ball
where `S` may approach zero.

## The corrected tail for infinite support

Let `P_(>=rho)` be the orthogonal Fourier projection onto physical wave
numbers `|kappa_k|>=rho`, and define

```text
epsilon_1(rho) = ||P_(>=rho) v||_E,
epsilon_3(rho) = ||P_(>=rho) Lambda v||_E.                  (8)
```

The second quantity is finite by (6). Both quantities tend to zero as
`rho` tends to infinity.

For a tail variation `t=P_(>=rho)t` in the `H2` form domain, the complete
Hessian from [saturation-hessian-tail.md](saturation-hessian-tail.md) is

```text
H_v[t,t]
  = 4D^2S[t,t]/S - 4DS[t]^2/S^2
    - 3||t||_E^2/e + 3De[t]^2/e^2
    - 6(t,Lambda t)_E/D + 3DD[t]^2/D^2.                    (9)
```

Unlike the finite-support case, `De[t]` and `DD[t]` need not vanish. Fourier
orthogonality gives the exact bounds

```text
|De[t]| <= epsilon_1(rho)||t||_E,
|DD[t]| <= 2epsilon_3(rho)||t||_E.                         (10)
```

The cubic Hessian obeys

```text
|D^2S(v)[t,t]| <= 2M_v||t||_E^2,                           (11)
```

and the physical cutoff gives

```text
(t,Lambda t)_E >= rho^2||t||_E^2.                          (12)
```

Dropping only the nonpositive term `-4DS[t]^2/S^2` in (9) and applying
(10)--(12) yields

```text
H_v[t,t] <= -c_rho^(infinity)||t||_E^2,

c_rho^(infinity)
  = 6rho^2/D + 3/e - 8M_v/S
    - 3epsilon_1(rho)^2/e^2
    - 12epsilon_3(rho)^2/D^2.                              (13)
```

The first term in (13) tends to positive infinity, `M_v` is finite, and both
tail corrections tend to zero. Hence there is a finite `rho_0(v)` such that

```text
c_rho^(infinity) > 0       for every rho >= rho_0(v).       (14)
```

This proves a strictly negative high-frequency Hessian tail for every `H2`
full weak stationary shape, with no finite-support assumption.

## Form domain, gauges, and the valid quotient split

The Hessian is a quadratic form on `H2`; the term
`(h,Lambda h)_E` is unbounded in the enstrophy norm. The estimate (13) is an
enstrophy-norm upper bound on that form. It does not turn the Hessian into a
bounded operator on `H1`, and it does not by itself control the nonlinear
Taylor remainder in the `H2` topology.

At full stationarity, invariance makes the Hessian annihilate the actual gauge
space

```text
G_v = span{v,partial_1 v,partial_2 v,partial_3 v},           (15)
```

with zero and dependent translation generators removed. The `H3` bootstrap
places every generator in the `H2` form domain.

For infinite-support `v`, the gauge space is not contained in an ordinary
finite Fourier-low space `L_rho`. Therefore the finite-support decomposition
`L_rho intersect G_v^(perp_E)` cannot simply be reused. A valid construction
is

```text
K_rho = L_rho + G_v,
U_rho = K_rho^(perp_E),
Q_rho = K_rho intersect G_v^(perp_E).                       (16)
```

Then `Q_rho` is finite-dimensional, `U_rho` lies in both the Fourier tail and
the gauge-horizontal space, and every gauge-horizontal form-domain vector has
an enstrophy-orthogonal decomposition `q+t` with `q in Q_rho` and
`t in U_rho`.

If a finite quotient calculation proves

```text
H_v[q,q] <= -a_rho||q||_E^2       on Q_rho,
```

and `beta_rho` bounds the matching low--tail cross form, then the strict Schur
condition

```text
a_rho c_rho^(infinity) > beta_rho^2                         (17)
```

gives the same two-by-two coercivity constant as in the finite-support
theorem. Equation (17) remains a proof obligation, not a conclusion of this
note.

## Finite co-index consequence and remaining obstruction

Choose `rho` satisfying (14). Every subspace of the `H2` form domain on which
`H_v[h,h]>=0` injects under Fourier-low projection into the finite-dimensional
space `L_rho`; a nonzero vector in the projection kernel would be a strictly
negative tail vector. Thus `log Theta` has finite nonnegative co-index, or
equivalently `-log Theta` has finite Morse index, on the `H2` form domain.
The negative tail also gives infinitely many negative directions for
`log Theta` itself.

This is a structural reduction, not the desired barrier. For each fixed
stationary shape, the nonnegative Hessian and quotient-low calculation reduce
to a finite-dimensional space. Existence or classification of stationary
shapes and the nonlinear remainder or dynamical-exit problem remain
infinite-dimensional. None of those conclusions follows from the `H2`-to-`H3`
bootstrap or the tail sign alone.
