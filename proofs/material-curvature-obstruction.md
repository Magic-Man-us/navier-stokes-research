# Material curvature and the full-stationarity obstruction

## Scope

This note derives the complete third material derivative of enstrophy, the exact
second material derivative of logarithmic cubic saturation, and the weak
Euler--Lagrange condition for the fixed-ray shape functional. It then evaluates
the two existing exact witnesses and one restricted stationary triad. The
calculations expose tests that a future full-space stationary candidate must
pass.

The two known witnesses are not full-space stationary points. The restricted
triad calculation does not establish full-space stationarity. Hessian
nonpositivity at a full local maximum is a variational tautology, not a decay
estimate. This note does not prove an unconditional regularity theorem, claim a
new variational extremizer, or establish novelty. It does not solve the Clay
Millennium problem.

Work on the cube of side length `2 pi`, with volume `V=(2 pi)^3`, unless a
general side length is explicitly retained. All fields are smooth, real,
mean-zero, and divergence-free. Set

```text
Lambda = -Delta,
F(u) = N(u) - nu Lambda u,
(a,b)_E = <curl a,curl b>_L2,
E(u) = (1/2)(u,u)_E,
R(u) = E'(u) = (u,F(u))_E.
```

Here `N(u)=P(u cross curl u)` is the repository's projected quadratic
nonlinearity. Its derivative is denoted by `N'_u`.

## Complete third material derivative

Along a smooth Navier--Stokes solution, define the first three material velocity
fields by

```text
F = N(u) - nu Lambda u,
G = N'_u[F] - nu Lambda F,
H = 2N(F) + N'_u[G] - nu Lambda G.                          (1)
```

The first line is `u'=F`, and differentiating it gives `u''=G`. Since `N` is
quadratic,

```text
d/dt {N'_u[F]} = N''_u[F,F] + N'_u[G]
                 = 2N(F) + N'_u[G].
```

Thus `u'''=H`; no projection back to the initial Fourier support is permitted.
Three applications of the product rule now give

```text
E'   = (u,F)_E,
E''  = (F,F)_E + (u,G)_E,
E''' = 3(F,G)_E + (u,H)_E.                                 (2)
```

The coefficient `3` is forced: if
`u(t)=u+tF+t^2G/2+t^3H/6+O(t^4)`, the coefficient of `t^3` in
`(1/2)(u(t),u(t))_E` is `(u,H)_E/6+(F,G)_E/2`.

### Support required by an independent oracle

Let the signed Hermitian Fourier support of `u` be `mathcal S`, with coordinate
bandwidth `b`. Quadratic convolution first gives

```text
supp F subset mathcal S union (mathcal S + mathcal S),
supp G subset supp F union (mathcal S + supp F),
supp H subset supp G union (supp F + supp F) union (mathcal S + supp G).  (3)
```

Consequently the respective bandwidths are at most `2b`, `3b`, and `4b`.
The repository's strict mask retains a mode only when `abs(k_i)<N/3`.
Retaining every possible coefficient of `H` therefore requires

```text
4b < N/3,        equivalently N > 12b.                       (4)
```

Equality is insufficient because a mode with coordinate `4b` lies on the
excluded strict boundary. For the bandwidth-one witnesses, `N=14,26,38` are
all valid independent oracle sizes.

## The full first variation of the shape functional

For a nonconstant shape `v` with positive stretching, write

```text
e = (1/2)(v,v)_E,
S = (v,N(v))_E > 0,
D = (v,Lambda v)_E > 0.
```

Maximizing cubic saturation along the positive ray gives

```text
c_theta = 4 nu D/(3S),
Theta(v) = 27 S^4/(256 gamma e^3 D^3).                       (5)
```

For every smooth mean-zero divergence-free variation `h`, direct
differentiation yields

```text
De(v)[h] = (v,h)_E,
DS(v)[h] = (h,N(v))_E + (v,N'_v[h])_E,
DD(v)[h] = 2(h,Lambda v)_E,

D log Theta(v)[h]
  = 4{(h,N(v))_E + (v,N'_v[h])_E}/S
    - 3(v,h)_E/e - 6(h,Lambda v)_E/D.                       (6)
```

Full stationarity is the weak condition that the last expression vanish for
every admissible `h`, not merely for variations in a selected helical or
finite-support family.

For finite signed Hermitian support `mathcal S`, the gradient in (6) can only
have support in

```text
mathcal S union (mathcal S + mathcal S).                    (7)
```

Indeed, `N(v)` is supported in the pair sum. In the other cubic term, pairing
`N'_v[h]` with `v` requires the support of `h` to lie in
`mathcal S-mathcal S`; Hermitian symmetry makes this
`mathcal S+mathcal S`. The two quadratic terms are supported on `mathcal S`.
Thus a finite-family residual is not a full residual unless all directions in
(7) have also been tested.

### Exact degeneracies

The functional is homogeneous of degree zero:

```text
Theta(a v) = Theta(v),       a>0.
```

In (6), the amplitude direction `h=v` gives `De=2e`, `DS=3S`, and `DD=2D`, so
`12-6-6=0`. Spatial translations also leave `e,S,D`, and hence `Theta`,
unchanged. Their infinitesimal Fourier directions multiply each coefficient by
`i k_j`; every closed cubic interaction has phase derivative
`i(p_j+q_j+r_j)=0` because `p+q+r=0`.

The amplitude and translation directions are therefore gauge directions. Any
claim of a strictly negative Hessian must first pass to a specified quotient or
horizontal complement; strict negativity on the unreduced space is impossible.

## General material curvature and the stationarity error

On an interval where `R>0`, set

```text
theta = nu^3 R/(gamma E^3),
Q = E E'' - 2R^2.
```

Direct differentiation, without a stationarity assumption, gives

```text
d/dt log theta
  = E''/R - 3R/E
  = (R/E)(Q/R^2 - 1),                                      (8)

C := d^2/dt^2 log theta
  = E'''/R - (E''/R)^2 - 3E''/E + 3(R/E)^2.                (9)
```

Material stationarity is exactly

```text
E''/R - 3R/E = 0
  iff E E'' = 3R^2
  iff Q = R^2.                                               (10)
```

Only under (10) does (9) reduce to

```text
C_stationary = E'''/R - 5E''/E.                             (11)
```

Away from stationarity, the exact error factor is

```text
C = C_stationary
    - (E''/R - 3R/E)(E''/R + R/E).                          (12)
```

Thus substituting (11) for a family-stationary or merely fixed-ray-stationary
shape is an algebraic error unless (10) has independently been proved.

## Exact complete-support evaluations

The following calculations use the Fourier convention and helical coefficients
already fixed in
[exact-rank-three-instantaneous.md](exact-rank-three-instantaneous.md) and
[fixed-ray-tangential-obstruction.md](fixed-ray-tangential-obstruction.md).
Every convolution in (1) is retained. All entries below are exact elements of a
quadratic number field.

### Closed heterochiral triad

Set

```text
s = (sqrt(17)-1)/8
```

in the normalized closed triad and evaluate it at `c=c_theta`. Direct exact
convolution in `Q(sqrt(17))` gives

```text
E/(V nu^2)   = 160 + (352/9)sqrt(17),
R/(V nu^3)   = 3712/27 + (896/27)sqrt(17),
E''/(V nu^4) = 2657792/81 + (644608/81)sqrt(17).
```

For transparency, the two terms in (2) are

```text
3(F,G)_E/(V nu^5) = -2115584/3 - (69285376/405)sqrt(17),
(u,H)_E/(V nu^5)  =  86153216/1215 + (20904448/1215)sqrt(17).
```

Their exact sum is

```text
E'''/(V nu^5)
  = -770658304/1215 - (37390336/243)sqrt(17).                (13)
```

Substitution in (8)--(9) yields

```text
(1/nu) d/dt log theta = 715/6 + (57/2)sqrt(17) > 0,
Q/R^2                  = 138 + 34 sqrt(17),
C/nu^2                 = -933961/30 - (228017/30)sqrt(17) < 0.  (14)
```

In particular, this fixed-ray optimum is not material-stationary.

It is not stationary even in the contained symmetric modal-ratio family. In
that family

```text
Theta(s) = constant * s^2/[(1+s)^3(1+2s)^3],

d/ds log Theta
  = (2-3s-8s^2)/[s(1+s)(1+2s)].                             (15)
```

At the displayed `s`, (15) equals

```text
(19-5sqrt(17))/4 < 0,
```

where the strict sign follows from `25*17=425>361=19^2`.

### Exact qualitative rank-three witness

For the five representative modes and helicities in
[exact-rank-three-instantaneous.md](exact-rank-three-instantaneous.md),

```text
e/V = 7,       S/V = sqrt(2),       D/V = 22,
c_theta = (44sqrt(2)/3)nu.
```

At this amplitude, exact convolution in `Q(sqrt(2))` gives

```text
E/(V nu^2)   = 27104/9,
R/(V nu^3)   = 85184/27,
E''/(V nu^4) = 562136960/81 + (419786752/405)sqrt(2),

3(F,G)_E/(V nu^5)
  = -40814310592/135 - (20344665088/405)sqrt(2),
(u,H)_E/(V nu^5)
  = 283893638336/2187 + (304330402816/10935)sqrt(2),

E'''/(V nu^5)
  = -1886490966272/10935 - (48995110912/2187)sqrt(2).        (16)
```

Therefore

```text
(1/nu) d/dt log theta
  = 507404/231 + (4928/15)sqrt(2) > 0,
Q/R^2
  = 253823/121 + (1568/5)sqrt(2),
C/nu^2
  = -61425369007808/12006225 - (588659776/405)sqrt(2) < 0.  (17)
```

This witness is also not stationary in the connected five-mode helical family.
Let `h_a` scale the conjugate pair at `a=(1,0,0)` and let `h_b` scale the pair at
`b=(0,1,0)`. Both pairs have the same norm and wave-number length. Consequently
the direction `h_a-h_b` has `De=DD=0`. Exact cubic bookkeeping gives `DS=S`:
the active mixed triad is linear in the `a` coefficient, while the `b`
variation has zero stretching derivative at this shape. Equation (6) gives

```text
D log Theta[h_a-h_b] = 4.                                  (18)
```

For sufficiently small variations all five mode pairs remain nonzero, so (18)
is an interior tangent of the same connected rank-three support, not a
support-deletion direction.

## A restricted exact stationary triad

Equation (15) has one positive root,

```text
s_* = (-3 + sqrt(73))/16.                                  (19)
```

The numerator derivative at this point is
`-3-16s_*=-sqrt(73)<0`, while the denominator in (15) is positive. Hence (19)
is a strict local maximum within this one-parameter helical-triad family.

The complete material calculation nevertheless gives

```text
E'''/(V nu^5)
  = -761080832/1215 - (89196544/1215)sqrt(73),

(1/nu) d/dt log theta
  = 364/3 + (44/3)sqrt(73) > 0,

Q/R^2 = 150 + 17sqrt(73),

C/nu^2
  = -906268/27 - (535012/135)sqrt(73) < 0.                 (20)
```

Thus family stationarity does not make the first material derivative vanish:
the Navier--Stokes tangent leaves the one-dimensional family. This example
cannot be inserted into the stationary reduction (11).

## What local maximality does and does not prove

Let `f=log theta` on a smooth manifold of admissible fields where `R>0`. Along
the Navier--Stokes trajectory,

```text
d^2/dt^2 f(u(t))
  = Hess f(u)[F,F] + Df(u)[G].                              (21)
```

At a full stationary point, `Df(u)=0`. If that point is also a full local
maximum, elementary second-order calculus gives

```text
C = Hess f(u)[F,F] <= 0.                                   (22)
```

This is the local-maximum Hessian nonpositivity tautology. It supplies no
strict constant, permits `Hess f(u)[F,F]=0`, and gives no time-uniform exit or
decay estimate. At a maximum only inside a helical or finite-support family,
(22) controls the family tangent space only. It says nothing about the actual
material direction when `F` or its enstrophy-tangential part leaves that space.

The next meaningful target is therefore not another observation of a negative
number. It is a strict quotient Hessian estimate after removing the exact
amplitude and translation gauges, in an explicitly named topology, together
with control of the infinite Fourier tail and propagation for a quantitative
time interval. A finite-band computation cannot establish that coercivity or
tail control by itself. None of (13)--(20) proves uniform immediate depletion,
an Osgood barrier, or any unconditional continuation result.
