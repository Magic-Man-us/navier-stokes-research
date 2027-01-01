# An active two-triad common fiber cannot form the reduced rate circuit

## Exact theorem and scope

Use coefficient-sum Parseval on the three-torus, `Lambda=-Delta`, and the B25 material endpoint
convention. There is a four-real-parameter family of Hermitian divergence-free Fourier shapes,
with rational formulas for its constrained amplitudes squared, that has the fixed raw invariants

```text
q=4816,                         S=312,                         D=23500.       (1)
```

The family varies both resonant triads, rather than moving energy only through spectator shells.
Nevertheless, at every admissible state in this family satisfying the B25 threshold condition
`C=0`, its reduced stretching rate obeys the exact uniform bound

```text
r_S < -23935128/89740625 < 0.                                  (2)
```

Consequently, all reduced vectors `(r_S,C_tau)` lie in one strict open half-plane. No three of
them can admit positive Farkas multipliers that annihilate both coordinates, regardless of the
values or signs of `C_tau`. Thus this complete active two-triad family cannot supply the common
fiber circuit needed to obstruct every positive local weight `Phi(S,D,C)`.

This is a family-specific algebraic obstruction. It does not prove that `r_S<0` on every `C=0`
Fourier state, nor does it address weights using other variables or history. It gives no
one-trajectory persistence, continuation, blowup, or regularity theorem and does not solve the
Clay Millennium problem.

## The Fourier family

Start from these six positive representatives; negative modes are their conjugates:

```text
(1,0,0) -> (       0,   3-3i,  -1-3i),
(0,1,0) -> (    -2-i,      0,   -2+i),
(1,1,0) -> (     1+2i, -1-2i,      -1),
(0,0,1) -> (    -3+3i,      0,       0),
(1,2,0) -> (   12-12i,  -6+6i,    6-4i),
(0,2,1) -> (     10+5i,   -2-i,    4+2i).
```

Scale these representatives, in the displayed order, by

```text
x, y, z, a, u, b exp(i theta).                                 (3)
```

Take nonzero real `x,y,z`, choose

```text
u   = {39/(yz)+4x}/43,
a^2 = {145-56x^2-20y^2-33z^2}/36,
b^2 = {4671-11z^2-4120u^2}/1500,                               (4)
```

and require `a^2>0` and `b^2>0`. Take the positive real square roots for `a,b`; changing the
sign of `b` is already included by shifting `theta` by `pi`, while the disconnected negative-`a`
branch obeys the same calculation. The admissibility estimate below proves that `u` is also
nonzero. Multiplication by scalar coefficients preserves transversality and Hermitian symmetry.
Because `x,y,a` never vanish, the
occupied `(100),(010),(001)` wavevectors span three dimensions and every admitted state has rank
three. Thus `x,y,z,theta` are the four real parameters, with `u,a,b` determined by (4). For
rational `x,y,z`, the formulas for `u,a^2,b^2` are rational but the field coefficients and phase
root can be algebraic.

The six single-mode enstrophy contributions before scaling are exactly

```text
mode       (100) (010) (110) (001) (120) (021)
energy       56    20    44    36   4120  1500.                (5)
```

Exact enumeration of all signed zero-sum triples in the full Hermitian support, modulo permutation
and simultaneous sign reversal, gives precisely

```text
{(-110),(010),(100)},
{(-120),(010),(110)}.                                           (6)
```

Their `S` coefficients are `-32,344`, and their corresponding
`T=(Lambda w,N(w))_E` coefficients are `-96,1464`. Hence

```text
S=-32xyz+344yzu,
T=-96xyz+1464yzu.                                             (7)
```

The definition of `u` in (4) makes `S=312`. Substituting `a^2,b^2` and the shell eigenvalues into
the quadratic moments gives `q=4816` and `D=23500`, proving (1). The free phase `theta` changes the
material threshold scalar and its rate but changes none of these three common-fiber invariants.
As a direct guard against omitting a resonance, the regression reconstructs the full nonlinear
field at the four distinct rational twist phases `(3/5,0),(0,3/5),(-3/5,0),(0,-3/5)` and obtains
`S=312,T=1368` at each one, exactly matching the sum of the two enumerated triad-orbit
contributions.

## Exact elimination of the spectral moments

Put `X=xyz`. Eliminating `u,a^2,b^2` using (4) reduces the next spectral moment and the weighted
stretching cubic to

```text
Q=||Lambda w||_E^2=116920-132z^2,
T=(57096+1728X)/43.                                           (8)
```

The cancellations in `Q` are the structural feature of this support: all dependence on `x,y,u`
disappears after imposing the common `q,D,S` constraints.

At the threshold `C=0`, the sealed B25 identity gives `r_S=r_D`. Direct differentiation of `D`
along the threshold endpoint direction gives

```text
r_S=r_D
   =3q {T/(SD)-Q/D^2}
   =3q (DT-SQ)/(S D^2).                                      (9)
```

No calculation of `C_tau` or the normal-residual rate is needed if the right side of (9) has a
fixed strict sign.

## The admissibility bound

Positivity of the shell-one spectator in (4) gives

```text
56x^2+20y^2+33z^2 < 145.                                    (10)
```

Applying arithmetic-geometric mean to the three positive terms yields

```text
X^2
 < 145^3/(27*56*20*33)
 = 609725/199584
 < 4,                                                        (11)
```

so `-2<X<2`. The constraint in (4) therefore gives

```text
yzu=(39+4X)/43 > 31/43 > 0.                                  (12)
```

Thus `u` cannot vanish, and both signed triad orbits in (6) remain genuinely active throughout
the family. Equation (10) also gives

```text
z^2 < 145/33 < 5.                                           (13)
```

Using (1) and (8), the numerator in (9) is

```text
43(DT-SQ)
 =-226842720+40608000X+1770912z^2
 <-226842720+2(40608000)+5(1770912)
 =-136772160.                                                (14)
```

Substitution into (9) proves the strict rational bound

```text
r_S
 < 3(4816)(-136772160)/(43*312*23500^2)
 = -23935128/89740625.                                      (15)
```

At `x=y=z=u=a=1`, `b=3/5`, write the exact B25 phase law as

```text
C(theta)=C_0+C_c cos(theta)+C_s sin(theta).
```

With `R^2=C_c^2+C_s^2` and `Delta=R^2-C_0^2>0`, its two algebraic unit-circle roots are

```text
cos(theta)_plusminus=-C_0 C_c/R^2 plusminus {-C_s/R^2} sqrt(Delta),
sin(theta)_plusminus=-C_0 C_s/R^2 plusminus { C_c/R^2} sqrt(Delta).  (16)
```

The executable regression checks exactly that both points lie on the unit circle, satisfy
`C(theta)=0`, and have

```text
r_S=r_D=-161405832/448703125.                               (17)
```

The rational phase `theta=0` is used only to reconstruct phase-independent quantities; it is not
a threshold state. The regression reconstructs (5)--(8) with `Fraction`, checks (10)--(15), and
replays the algebraic threshold identities (16)--(17).

## Corrected numerical search

The search first evaluates the cheap threshold residual `r_S-r_D=(3/2)C`, bisects every detected
phase zero, and computes the full material `C_tau` jet only for retained roots. Every candidate is
checked against the common raw invariants in (1).

```text
search                    coarse phase-grid cap*    C=0 roots       r_S range
13^3 local grid                     54925               2118      [-.3658373,-.3468325]
12000-state deterministic pass     204000                560      [-.4104311,-.3347533]
combined                           258925               2678      [-.4104311,-.3347533]

* caps for the initial phase grids, including inadmissible points rejected before a full phase
  sweep; excludes bisection evaluations and the final full-rate replay at each retained root
```

The local grid has `C_tau` range approximately `[-580513.9,387127.3]`, so the second coordinate
does attain both signs. The absence of a circuit comes specifically from the strict `r_S`
half-plane. The deterministic broad pass used seed `270027`.

An earlier 31-by-31 exploratory output used the scaled shell-five energy as the unscaled modal
normalization and therefore failed to hold `q,S,D` fixed. It was deleted and is intentionally
absent from the frozen artifacts. Only the corrected formulas (4), invariant checks, sources, and
outputs are preserved.

These numerical results motivated the elimination but are not used to prove (2).

## Sharp next target

Spectator-only transfers failed in B26, and the present two-resonance active support fails by the
exact cancellation in (8) plus the positivity budget (10). One next bounded target for this
scalar-rescaling ansatz is to add a third genuinely active resonance with a different
shell-eigenvalue ratio. Its purpose is precise:
after enforcing common `q,D,S` and `C=0`, the additional triad must prevent `Q` from collapsing to
a function of one remaining squared scale and allow `DT-SQ` to cross zero inside the positive
spectator-energy region. Only after that sign crossing should `C_tau`, the Farkas multipliers, and
the weighted `r_0` margin be evaluated. This is not a necessity for the unrestricted problem:
richer active phase or polarization families could evade the present scalar-rescaling cancellation
without adding a third resonance.
