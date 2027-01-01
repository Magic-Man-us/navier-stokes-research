# Cutoff flux and the scale-critical kinetic frontier

## Exact scope

This note starts from the finite normalized kinetic identity in the B28 bridge and determines what
the nonlinear cutoff flux can and cannot supply. The pointwise Fourier estimates, the explicit
three-mode family, the redundancy statements, the covering-dilation obstruction, and the adaptive
cutoff theorem below are exact. The final Euclidean-localization paragraph is explicitly proposed,
not sealed.

All exact statements are for smooth real mean-zero divergence-free fields on a fixed periodic
three-torus. The inner product is the repository's per-volume Fourier coefficient sum. Put

```text
A=-P_Leray Delta,                 ||A^(1/2)v||_2=1,
K=(1/2)||v||_2^2,                D=||Av||_2^2,
S=(A^(1/2)v,A^(1/2)N(v))_2>0.
```

Let `P_q` be the sharp Stokes projector onto wavenumbers `|k|<=q`, let `Q_q=I-P_q`, and define

```text
K_q=(1/2)||P_qv||_2^2,           L_q=||A^(1/2)P_qv||_2^2,
Phi_q=(P_qv,P_qN(v))_2,          e_>q=||A^(1/2)Q_qv||_2^2.
```

Thus `0<=e_>q<=1`. Constants below depend only on the fixed torus and Fourier convention. The
symbol `q` is a wavenumber; the corresponding Stokes eigenvalue is `q^2`.

This note proves no weak chain rule, fixed finite observation theorem, continuation theorem, or
global regularity result.

## Universal tail-flux theorem

Let `C_6` be a fixed mean-zero Sobolev constant such that

```text
||f||_L6<=C_6||A^(1/2)f||_2.
```

Euler energy cancellation and self-adjointness of `P_q` give

```text
Phi_q=(P_qv,N(v))_2=-(Q_qv,N(v))_2=-b(v,v,Q_qv),              (1)
```

up to the immaterial sign convention for `N`. Spectral support and Sobolev give

```text
||Q_qv||_2<=q^(-1)e_>q^(1/2),
||Q_qv||_L6<=C_6 e_>q^(1/2),
||Q_qv||_L3<=C_6^(1/2)q^(-1/2)e_>q^(1/2).                    (2)
```

Using `||v||_L6<=C_6` and `||grad v||_2=1` in (1) proves the pointwise estimate

```text
boxed:
|Phi_q|<=C_Phi q^(-1/2) e_>q^(1/2)
       <=C_Phi q^(-1/2),                  C_Phi=C_6^(3/2).    (3)
```

This is already stronger than any growing Bernstein estimate for the flux. It is a statement
about nonlinear energy transfer, not a replacement for the modal enstrophy Bernstein inequality.

For one fixed smooth field, `e_>q->0`, so (3) also gives

```text
q^(1/2)Phi_q->0.                                             (4)
```

The same conclusion holds in finite-time `L^p` for a fixed **smooth** normalized path by dominated
convergence applied to the tail factor in (3). For a weak path this sentence is not automatic: one
must separately justify the trilinear identity (1), measurability of the normalized tail, and an
integrable dominating function. Even when justified, the conclusion is not uniform over all
unit-enstrophy fields and does not promote a temporal `L^p` record to `Linf`.

## A bounded-`D` refinement for the sharp projector

The sharp projector admits a stronger estimate when `D` is kept explicit. Set

```text
ell=P_(q/2)v,                    g=Q_(q/2)v,
h=Q_qv.
```

The Fourier supports give `b(ell,ell,h)=0`. Let `C_A` be an Agmon constant and `C_B` a Fourier
counting constant for

```text
||ell||_Linf<=C_A D^(1/4),
||grad ell||_Linf<=C_B q^(1/2)D^(1/2).                        (5)
```

The required high-frequency estimates are

```text
||g||_2<=4q^(-2)D^(1/2),       ||grad g||_2<=2q^(-1)D^(1/2),
||h||_2<=q^(-2)D^(1/2),
||h||_L3<=C_6^(1/2)q^(-3/2)D^(1/2).                          (6)
```

Expanding `b(v,v,h)` and applying (5)--(6) gives

```text
|b(ell,g,h)|
 <=2C_A D^(5/4)q^(-3),

|b(g,ell,h)|
 <=4C_B D^(3/2)q^(-7/2),

|b(g,g,h)|
 <=4C_6^(3/2)D^(3/2)q^(-7/2).                               (7)
```

Consequently

```text
boxed:
|Phi_q|
 <=2C_A D^(5/4)q^(-3)
   +4(C_B+C_6^(3/2))D^(3/2)q^(-7/2).                         (8)
```

If `q>=D^(1/2)`, the second term is bounded by a constant multiple of the first scale and

```text
|Phi_q|<=C_D D^(5/4)q^(-3).                                  (9)
```

This refinement is diagnostically useful, but a uniform `D` ceiling is not a new regularity
hypothesis: the energy inequality already turns it into a physical enstrophy bound below.

## Exact `q^(-3)` sharp-projector family at bounded `D`

The leading `q^(-3)` power in (8) cannot be improved for a sharp radial projector while keeping
only unit enstrophy and bounded `D`. On the `2pi` torus fix an integer `n>=2` and the modes

```text
p=(0,1,0),                 k=(n,0,0),
r=(n,-1,0),                k=p+r.
```

Define a raw Hermitian field by the displayed positive-side coefficients

```text
vhat_n(p)=(1,0,0),
vhat_n(k)=i n^(-2)(0,1,0),
vhat_n(r)=n^(-3)(1,n,0),                                    (10)
```

and their conjugates. Every coefficient is perpendicular to its mode. For the sharp cutoff
`q=n`, the modes `p,k` are retained and `r` is excluded. Direct convolution gives

```text
Phi_n^raw=-2(n^2-1)/n^5.                                    (11)
```

The raw squared enstrophy norm and dissipation are

```text
G_n
 =2[1+n^(-2)+(n^2+1)^2/n^6],

D_n^raw
 =2[2+(n^2+1)^3/n^6].                                      (12)
```

For the unit-enstrophy field `w_n=v_n/G_n^(1/2)`, therefore,

```text
D(w_n)=D_n^raw/G_n<3,

n^6|Phi_n(w_n)|^2
 =4(n^2-1)^2/[n^4G_n^3]
 ->1/2.                                                       (13)
```

Thus `D(w_n)` stays bounded while `n^3|Phi_n(w_n)|->1/sqrt(2)`. No bound of the form
`|Phi_q|<=C q^(-3-epsilon)` with a constant depending only on a uniform `D` ceiling can hold for
any `epsilon>0`. This exact family concerns sharp-cutoff flux only; it is planar and makes no
positive-stretching claim.

## Why flux cancellation does not repair modal Bernstein scaling

For every spectral cutoff,

```text
||A^(1/2)P_qu||_2^2<=q^2||P_qu||_2^2<=q^2||u||_2^2.          (14)
```

A divergence-free field supported on one shell `|k|=q` attains equality in the first comparison.
After replacing `q` by `2q`, its modal enstrophy grows by exactly four at fixed kinetic norm.
Therefore energy alone cannot replace the `q^2` in (14) by order `q`. Estimate (3) improves a
different object, the signed nonlinear flux.

## A uniform `D` ceiling is already an amplitude bound

Fourier Cauchy--Schwarz at unit enstrophy gives

```text
1<=2DK.                                                       (15)
```

Writing `u=c_phys v`, physical kinetic energy is

```text
K_phys=c_phys^2 K.
```

The unforced Leray energy inequality and (15) imply, at every time where the normalized shape is
defined,

```text
c_phys^2<=2D K_phys(0).                                      (16)
```

Hence the hypothesis `D<=d_0` already gives

```text
boxed:
c_phys^2<=2d_0 K_phys(0).                                   (17)
```

No shape-rate observation is used.

## A `D/S` ceiling is also redundant

Define the exact periodic stretching constant in the repository normalization by

```text
C_T
 :=sup {S(v)/D(v)^(3/4): ||A^(1/2)v||_2=1, S(v)>0}.          (18)
```

Periodic Sobolev estimates make `C_T<infinity`, and its definition gives

```text
S<=C_T D^(3/4).                                              (19)
```

Suppose `rho=D/S<=rho_0`. Then

```text
D<=rho_0 S<=C_T rho_0 D^(3/4),

boxed:
D<=C_T^4 rho_0^4.                                           (20)
```

Combining (17) and (20) gives

```text
c_phys^2<=2K_phys(0)C_T^4 rho_0^4.                           (21)
```

Thus a uniform `D/S` ceiling is already sufficient before `K_theta` is observed. More generally,
any ceiling for `D^alpha/S` with `alpha>3/4` forces a `D` ceiling by (19). The exponent `3/4` is
the first scale-critical one that does not do so algebraically.

## Fixed-cutoff blindness under exact covering dilation

Let `v` be any finite-support normalized state with `S(v)>0`, and let `m_*>0` be the smallest
occupied wavenumber. Under the repository's exact integer covering dilation

```text
(U_n v)(x)=n^(-1)v(nx),                                     (22)
```

one has

```text
||U_nv||_E=1,
K(U_nv)=n^(-2)K(v),
D(U_nv)=n^2D(v),
S(U_nv)=S(v).                                                (23)
```

For every fixed `q`, choose `n` with `nm_*>q`. Then

```text
P_qU_nv=0,
K_q(U_nv)=0,
Phi_q(U_nv)=0.                                               (24)
```

The finite kinetic Jacobian is consequently exactly zero:

```text
partial_y(K_q)_theta
 =(D/3)[Phi_q/S-2K_q]=0.                                    (25)
```

No uniform pointwise amplitude-recovery theorem for this fixed-cutoff kinetic record follows from
unit enstrophy and positive stretching alone. This obstruction is stronger than failure of a flux
upper bound: the complete projected observation is zero. A uniform lower bound `K_q>=k_0>0` would
remove (24), but it is itself already an amplitude bound because

```text
c_phys^2K_q<=K_phys(0)
```

implies `c_phys^2<=K_phys(0)/k_0`.

## The scale-critical full kinetic defect

Put

```text
sigma=S/D^(3/4),                     z=y+3>0.                 (26)
```

The exact full kinetic identity is

```text
K_theta=-1-(2D/3)yK.                                        (27)
```

Therefore

```text
1-(K_theta+1)/(2DK)=1+y/3=z/3.                              (28)
```

Define the scale-critical signed-rate defect

```text
J_crit
 :=D^(1/4)[1-(K_theta+1)/(2DK)]
  =D^(1/4)z/3.                                               (29)
```

The physical amplitude factorizes exactly as

```text
boxed:
c_phys=nu J_crit/sigma.                                     (30)
```

Consequently

```text
sigma>=sigma_0>0,             |J_crit|<=J_0
```

implies

```text
c_phys<=nu J_0/sigma_0.                                     (31)
```

Unlike a ceiling for `D/S`, the lower bound for `sigma=S/D^(3/4)` does not algebraically cap `D`.
An ordinary bound for `|K_theta+1|` controls `y` by (15), but it does not force the `D^(-1/4)`
decay of `z` required in (29).

## Adaptive cutoff theorem

First freeze one real cutoff `q>0`. Every derivative `(K_q)_theta` in this section means the
derivative of

```text
K_q(v(theta))=(1/2)||P_qv(theta)||_2^2
```

with that projector held fixed while `theta` varies. For this fixed projector, the finite kinetic
identity can be written in the centered form

```text
(K_q)_theta
 =-L_q+2DK_q-(Dz/3)delta_q,

delta_q:=2K_q-Phi_q/S.                                      (32)
```

Equivalently, with

```text
R_q:=2DK_q-L_q-(K_q)_theta|_(q frozen),
Gamma_q:=D delta_q,
```

one has the exact identities

```text
R_q=(z/3)Gamma_q,
D^(1/4)z/3=D^(1/4)R_q/Gamma_q.                              (33)
```

Assume the scale-critical stretching floor

```text
sigma=S/D^(3/4)>=sigma_0>0.                                 (34)
```

Now work at one fixed state and choose the real target wavenumber

```text
q_*=eta D^(1/2),                  eta>=1.                    (35)
```

On a discrete torus, replace `q_*` by the smallest admissible spectral cutoff `q_bar>=q_*`. This
upward rounding only decreases every inverse power of the cutoff in the estimates below. Freeze
`P_(q_bar)` when evaluating `(K_(q_bar))_theta` and `R_(q_bar)` at the selected state. To keep the
notation readable, write this frozen rounded cutoff as `q` below.

Fourier interpolation and the kinetic tail estimate give

```text
2K>=1/D,
||Q_qv||_2^2<=q^(-2)<=eta^(-2)/D,
D(2K_q)>=1-eta^(-2).                                        (36)
```

The bounded-`D` flux estimate (8), (34), and `q>=eta D^(1/2)` give the sharper dimensionless bound

```text
D|Phi_q|/S
 <=[2C_A eta^(-3)
    +4(C_B+C_6^(3/2))eta^(-7/2)]/sigma_0.                    (37)
```

Combining (36)--(37) proves

```text
boxed:
Gamma_q:=D delta_q>=gamma_eta,

gamma_eta
 :=1-eta^(-2)
   -[2C_A eta^(-3)
     +4(C_B+C_6^(3/2))eta^(-7/2)]/sigma_0.                   (38)
```

For comparison, the universal estimate (3) separately gives the weaker fallback

```text
Gamma_q
 >=1-eta^(-2)-C_Phi/(sigma_0 eta^(1/2)).                    (38a)
```

Choose `eta>=1` so that the sharper `gamma_eta` in (38) is positive. If the frozen-cutoff centered
critical record at the selected state also satisfies

```text
D^(1/4)|R_q|<=R_0,                                          (39)
```

then (30), (33), (34), and (38) give

```text
boxed:
c_phys<=nu R_0/(sigma_0 gamma_eta).                          (40)
```

This is a scale-uniform **statewise** amplitude theorem at each smooth positive-stretching state
satisfying (34) and (39). It avoids a `D` ceiling and a `D/S` ceiling. It is not yet a time-dependent
observation theorem. If one differentiates a moving sharp projector `P_(q(theta))`, eigenvalue
crossings create jump/distribution terms. A smooth moving filter instead creates an explicit
`partial_qP_q q_theta` term. Neither term occurs in (32), whose derivative is frozen-cutoff.

There are further weak-solution obstructions. The normalized quantity `D=||Av||_2^2` need not be
finite or measurably selectable for a Leray--Hopf representative, and its Galerkin values need not
stabilize as resolution grows. Consequently the statewise choice `q_*=eta D^(1/2)` has no proved
weak or Galerkin-stable meaning. The entire theorem is restricted to `S>0` because `sigma` and the
normalized positive-stretching/palinstrophy-clock chart otherwise fail. Turning (40) into a weak
theorem requires a weak-safe definition of `D`, a measurable and approximation-stable cutoff rule,
the extra moving-projector terms or a legitimate frozen-window construction, one full-interval
centered-rate bound, and terminal-time control.

## Proposed, not sealed: Euclidean localization and the next obstruction

Euclidean localization has the formal unit-enstrophy scaling

```text
v_n(x)=n^(1/2)V(n(x-x_0)),
D(v_n)~n^2,                 S(v_n)~n^(3/2),
Phi_(nq_0)(v_n)~n^(-1/2).                                  (41)
```

For a divergence-free compactly supported profile with nonzero continuum flux across `q_0`, this
would saturate the exponent in (3) while keeping `sigma=S/D^(3/4)` at constant scale. The scaling
calculation is exact, but this note does not seal the required nonzero-flux profile, torus
periodization, or sharp-projector convergence. They remain a proposed counterexample packet.

The next genuine fixed-observation question is therefore not whether `Phi_q` has an upper bound;
(3) answers that. It is whether any fixed finite observable can recover the adaptive centered
record in (39) without assuming a low-mode mass floor, a `D` ceiling, or a `D/S` ceiling, each of
which already controls physical amplitude by energy. The exact covering-dilation family (22)--(25)
shows that the present `K_q` observable cannot do so on the full normalized class.
