# Centered P1 cannot fail inside a compact normalized core

## Exact scope

This packet turns B37--B38 into a compactness dichotomy for the still-open centered P1 problem.
After normalizing the enstrophy at the center of a candidate window, no centered-P1 countersequence
can keep all of the cutoff, physical amplitude, normalized palinstrophy, and centered signal margin
inside one compact set. Under P2 and a common kinetic-energy ceiling, this reduces to cutoff escape
or collapse of the intrinsic signal `mu=J_q`, equal to `sigma Gamma_q` wherever that positive chart
is defined. For the minimal dyadic selector, cutoff escape is exactly normalized-`H^2` escape.

This is a necessary-condition theorem for a hypothetical countersequence, not a proof of centered
P1. It does not give cutoff-uniform equicontinuity, construct an ultraviolet counterexample,
control weak or terminal limits, prove continuation or global regularity, or solve the Clay
Millennium problem.

Work at unit viscosity. Let `u_n` be smooth mean-zero divergence-free trajectories on centered
windows

```text
I_n=[theta_n-c_0q_n^(-2),theta_n+c_0q_n^(-2)].              (1)
```

The cutoffs are taken from a sharp lattice bank or a fixed dyadic bank, so only finitely many
distinct projectors occur when `q_n` is bounded. Put

```text
X_n=X(u_n(theta_n)),       c_n=sqrt(X_n)>0,
w_n(s)=u_n(theta_n+s)/c_n.                                 (2)
```

This is a fixed amplitude normalization, not a Navier--Stokes scaling symmetry. The normalized
trajectory solves

```text
partial_s w_n=c_nN(w_n)-Lambda w_n,
X(w_n(0))=1.                                                (3)
```

## The ratio survives normalization

For any field `u=cw`, the physical observables scale as

```text
X(u)=c^2X(w),       P(u)=c^2P(w),       E_q(u)=c^2E_q(w),
T(u)=c^3T(w),       F_q(u)=c^3F_q(w),   B_q(u)=c^3B_q(w).
```

Thus the division-free signal satisfies

```text
J_q(u)=cJ_q(w).                                              (4)
```

The constant factor cancels from the centered-P1 ratio, with no change of time:

```text
J_(q_n)(u_n(theta_n))^2
 /[q_n^2 integral_(I_n)J_(q_n)(u_n)^2]

=J_(q_n)(w_n(0))^2
 /[q_n^2 integral_(-c_0q_n^-2)^(c_0q_n^-2)J_(q_n)(w_n)^2]. (5)
```

At the normalized center define the intrinsic, division-free margin first:

```text
D_n=P(w_n(0)),
mu_n:=J_(q_n)(w_n(0))=D_n^(1/4)B_(q_n)(w_n(0)).             (6)
```

Where `T(w_n(0))!=0`, also put

```text
sigma_n=T(w_n(0))/D_n^(3/4),
Gamma_n=D_n delta_(q_n)(w_n(0)).
```

Then the algebraic identities at `X=1` are

```text
mu_n=sigma_n Gamma_n,
B_(q_n)(w_n(0))=D_n^(-1/4)mu_n.                            (7)
```

The intrinsic `mu=J_q` is the exact compactness margin and remains defined at chart-boundary
limits where `T=0`. Inside the chart, separate control of either `sigma` or `Gamma` is insufficient
if the other is allowed to compensate by diverging.

## Compact-core exclusion theorem

Fix finite `Q,C,D_bar` and positive `mu_0,c_0`. Consider all centered windows satisfying

```text
1<=q_n<=Q,       0<c_n<=C,       1<=D_n<=D_bar,
mu_n>=mu_0.                                                   (8)
```

There is a constant `C_P1=C_P1(Q,C,D_bar,mu_0,c_0)` such that every such window obeys centered
P1.

To prove it, first note that the unit-enstrophy center data have a common inhomogeneous `H^2`
bound:

```text
D_n<=||w_n(0)||_(H^2)^2<=D_n+3.                             (9)
```

The upper inequality uses the zero-mean spectral gap and the Fourier norm
`sum(1+|k|^2)^2|hat w(k)|^2`. Hence the center data are precompact in `H^1`. Bounded cutoffs have a
subsequence with one fixed projector, and `c_n` has a convergent subsequence in `[0,C]`.

Local `H^2` theory for

```text
w_s=cN(w)-Lambda w,             0<=c<=C,                    (10)
```

gives one common forward interval and one common `H^2` bound. The mixed difference estimate is
jointly uniform in the coefficient and the field: on an `H^2` ball of radius `M` and for
`0<=c,d<=C`,

```text
||cN(f)-dN(g)||_2
 <=C_(C,M)||f-g||_(H^1)+C_M|c-d|.                          (10a)
```

Indeed, the left side splits exactly as
`c[N(f)-N(g)]+(c-d)N(g)`. If `w` and `v` have coefficients `c` and `d`, respectively, their
difference `z=w-v` therefore satisfies

```text
z_s=-Lambda z+c[N(w)-N(v)]+(c-d)N(v),
sup_(0<=s<=h)||z(s)||_(H^1)
 <=C(||z(0)||_(H^1)+|c-d|).                                (10b)
```

The standard heat-semigroup estimate and the integrable `(s-r)^(-1/2)` kernel give (10b), uniformly
on the common interval. Interpolation with the common `H^2` bound then gives uniform `H^(3/2)`
stability, including the heat limit `c=0`. Consequently `T` and `X` are uniformly continuous,
while fixed-cutoff `E_q,F_q` are uniformly continuous by finite-rank Bernstein estimates. No
cutoff-uniform estimate is used here.

Equation (7) and (8) give the center bracket floor

```text
B_(q_n)(w_n(0))>=D_bar^(-1/4)mu_0=:b_0>0.                  (11)
```

Compactness and the preceding continuity give `h>0`, independent of the member of the compact
core, such that on `[0,h]`

```text
B_(q_n)(w_n(s))>=b_0/2,       X_-<=X(w_n(s))<=X_+,
P(w_n(s))<=M^2.                                             (12)
```

The zero-mean spectral gap gives `P>=X`. Therefore the normalized division-free signal has a
uniform positive lower bound on `[0,h]` and a finite upper bound at the center:

```text
0<j_-<=J_(q_n)(w_n(s)),             J_(q_n)(w_n(0))<=j_+.  (13)
```

Only the right half of the centered window is needed. Put

```text
ell=min{h,c_0/Q^2}.                                         (14)
```

Then `[0,ell]` lies in every right half-window, and `q_n>=1`, so

```text
boxed:
J_(q_n)(w_n(0))^2
 <=[j_+^2/(ell j_-^2)]q_n^2
   integral_(-c_0q_n^-2)^(c_0q_n^-2)J_(q_n)(w_n(s))^2ds.   (15)
```

This proof never evolves backward from the center.

## Exact escape statement

Suppose a centered countersequence has its ratio in (5) tend to infinity and its centers lie in
the positive signal component `mu_n>0`. The compact-core theorem implies

```text
boxed:
q_n+c_n+D_n+mu_n^(-1) ->infinity.                          (16)
```

Equivalently, no subsequence may keep `q_n,c_n,D_n` bounded while keeping `mu_n` bounded away from
zero. This compactness formulation is stronger and more precise than claiming one term must have a
full-sequence limit.

### Adding P2 and an energy ceiling

Full-window P2 gives at the center

```text
D_n<=(q_n/eta)^2.                                           (17)
```

If the physical kinetic energies at the centers satisfy `K(u_n(theta_n))<=K_0`, Fourier
Cauchy--Schwarz gives

```text
X_n^2<=2K(u_n(theta_n))P(u_n(theta_n))
     =2K(u_n(theta_n))D_nX_n,
c_n^2=X_n<=2K_0D_n.                                        (18)
```

Thus bounded `q_n` automatically bounds both `D_n` and `c_n`. Every energy-bounded P2
countersequence must satisfy the compactness alternative

```text
boxed:
q_n+mu_n^(-1)->infinity.                                   (19)
```

In words: no subsequence can keep both the cutoff bounded and the intrinsic margin `mu_n` away
from zero. Inside the positive chart this margin equals `sigma_nGamma_n`. A fixed-cutoff
countersequence must approach the division-free signal boundary.

### Minimal dyadic selector

For the smallest dyadic bank element above `eta sqrt(D_n)`, once the selector is above its base
scale,

```text
eta sqrt(D_n)<=q_n<2eta sqrt(D_n).                          (20)
```

Hence `q_n->infinity` if and only if `D_n->infinity`. By (9), this is exactly loss of normalized
`H^2` compactness. Under the energy ceiling, the escape alternative becomes

```text
boxed:
D_n+mu_n^(-1)->infinity.                                   (21)
```

If B29's margins `sigma_n>=sigma_0>0` and `Gamma_n>=gamma_eta>0` both hold, then
`mu_n>=sigma_0gamma_eta`; only the ultraviolet `D_n,q_n,||w_n||_(H^2)` escape remains.

For an arbitrary eligible but nonminimal bank, `q_n` can diverge while `D_n` stays bounded. That
is over-resolution, not normalized-`H^2` loss, and cannot be silently identified with (20).

## B38 realizes the necessary margin collapse

The B38 launch family has a fixed cutoff and bounded amplitude. Its exact formulas give

```text
D_n->25,                     Gamma_n->25,
n^2sigma_n->2/(5sqrt(10)),   n^2mu_n->sqrt(10).             (22)
```

Thus `mu_n->0` while every compactness quantity in (8), except the signal margin, remains bounded.
B38 proves that compactness alone does not supply a uniform `mu` floor and that margin collapse is a
genuine forward escape mechanism. Because B38 is a forward endpoint family rather than a centered
countersequence, it does not prove that a positive `mu_0` is necessary for centered P1 or that this
escape channel is sufficient for centered failure.

## Truth boundary

- The theorem excludes every compact fixed-cutoff core using the forward half of the centered
  window. It does not assume backward well-posedness.
- With P2 and a common energy ceiling, the remaining centered search is forced into cutoff escape
  or intrinsic `mu=J_q` collapse. In the positive chart this is `sigma Gamma_q` collapse. With a
  minimal selector and uniform B29 margins, only ultraviolet
  normalized-`H^2` loss remains.
- Without a common energy ceiling, `c_n->infinity` is a separate physical-amplitude escape and must
  remain in (16).
- Fixed-cutoff compactness says nothing uniform as `q->infinity`; the Bernstein constants for
  `F_q` grow with `q`. This is the first unavoidable cutoff-uniform obstruction.
- No centered counterexample, P1 proof, critical Morrey estimate, weak compactness theorem,
  terminal continuation, global regularity, or Clay solution follows.
