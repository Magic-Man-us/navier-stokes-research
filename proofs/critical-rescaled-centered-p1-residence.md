# Critical rescaling and bounded-coefficient centered P1 residence

## Exact scope

This packet continues B39 outside its fixed-cutoff compact core. The minimal eligible cutoff is
rescaled to unit frequency and its parabolic window to unit time. The division-free signal and the
entire centered-P1 ratio are exactly invariant. On that critical scale, a uniform bound for the
rescaled nonlinear coefficient gives a uniform right-half residence theorem. Consequently every
positive-margin countersequence for the minimal bank must make that coefficient diverge.

The coefficient is physical amplitude divided by the square root of the cutoff. B29's
ray-invariant shape hypotheses do not bound it, and a common physical energy ceiling still permits
it to grow. The final causal-chain calculation is an abstract acceptance oracle showing why
growing interaction depth can defeat a centered reverse-Holder estimate. It is not a
Navier--Stokes construction.

Nothing here proves centered P1 without the coefficient bound, constructs a centered
Navier--Stokes counterexample, supplies a critical Morrey estimate, crosses a terminal time, proves
global regularity, or solves the Clay problem.

Work at unit viscosity. For a centered physical trajectory `u`, normalize only by its center
enstrophy:

```text
c=sqrt(X(u(theta_*)))>0,
w(s)=u(theta_*+s)/c,
w_s=cN(w)-Lambda w,                 X(w(0))=1.              (1)
```

The constant `c` in (1) is not removed by a Navier--Stokes symmetry.

## Exact critical rescaling

Let `q>=1` be one fixed Fourier cutoff on the centered window. Put

```text
Omega_q=(R/(2pi q Z))^3,
tau=q^2s,
V(y,tau)=q^(-1/2)w(y/q,tau/q^2).                           (2)
```

On the expanding torus use the fixed-density pairing

```text
(f,g)_(Omega_q)=(2pi)^(-3) integral_(Omega_q) f dot g dy.   (3)
```

This is deliberately not the per-volume average on `Omega_q`. Direct substitution gives

```text
V_tau=alpha N(V)-Lambda V,             alpha=c/sqrt(q).     (4)
```

The homogeneous observables scale exactly as

```text
X_V=X_w,                   P_V=q^(-2)P_w,
T_V=q^(-3/2)T_w,
E_1(V)=q^2E_q(w),          F_1(V)=q^(1/2)F_q(w),
L_1(V)=L_q(w).                                             (5)
```

Here the subscript `1` means the sharp unit-frequency projector on `Omega_q`; it corresponds
exactly to the cutoff `q` on the original torus. If

```text
B_q(w)=2T_wE_q/X_w-F_q,
mathcal B_1(V)=2T_VE_1/X_V-F_1,
```

then

```text
mathcal B_1(V)=q^(1/2)B_q(w).                              (6)
```

The palinstrophy factor cancels that square root. Thus

```text
boxed:
mathcal J_1(V)
 :=P_V^(1/4)X_V^(-5/4)mathcal B_1(V)
 =J_q(w).                                                   (7)
```

The centered window becomes `[-c_0,c_0]`, and changing variables in time gives

```text
boxed:
q^2 integral_(-c_0q^-2)^(c_0q^-2)J_q(w(s))^2ds
 =integral_(-c_0)^(c_0)mathcal J_1(V(tau))^2dtau.           (8)
```

No constant or power of `q` remains in the P1 ratio.

The rescaled local-energy identity is also exact:

```text
(E_1)_tau=alpha F_1-L_1=cF_q-L_q.                          (9)
```

Equation (9) is an important consistency check on every factor in (4)--(6).

## Minimal-bank normalized shell

Let `q` be the smallest member of a fixed dyadic bank `q_0 2^j` satisfying

```text
q>=eta sqrt(D),                 D=P_w(0),                   (10)
```

and put

```text
d=P_V(0)=D/q^2.                                             (11)
```

If `q>q_0`, failure of the predecessor gives

```text
1/(4eta^2)<d<=1/eta^2.                                     (12)
```

If `q=q_0`, the normalized spectral gap `D>=1` instead gives
`q_0^(-2)<=d<=eta^(-2)`. Consequently every minimal selector lies in one shell

```text
0<d_-<=d<=d_+<infinity,                                    (13)
```

where the constants depend only on `eta,q_0`.

At the center, the B29 quantities are invariant under (2):

```text
sigma=T_V/d^(3/4),
Gamma_q=d(2E_1-F_1/T_V),
mathcal J_1(0)=sigma Gamma_q.                               (14)
```

The last two expressions are used only in the positive chart `T_V>0`. Their division-free form is
`mathcal J_1=d^(1/4)mathcal B_1`.

## Bounded-alpha residence theorem

Fix positive `eta,q_0,sigma_0,gamma,c_0,A`. There are constants `tau_*>0` and `kappa>0`, depending
only on these parameters, with the following property.

Let a smooth real, mean-zero, divergence-free centered window satisfy (1), use the minimal selector
(10), and suppose at its center

```text
sigma>=sigma_0,             Gamma_q>=gamma,
alpha=c/sqrt(q)<=A.                                        (15)
```

Then on the right-half interval `0<=tau<=min{tau_*,c_0}`,

```text
boxed:
mathcal J_1(V(tau))>=kappa mathcal J_1(V(0))>0.             (16)
```

In particular the centered-P1 ratio is at most

```text
[kappa^2 min{tau_*,c_0}]^(-1).                             (17)
```

Only the right half of the centered window is used.

### Uniform local bounds on expanding tori

The fixed-density homogeneous Sobolev and Agmon constants on `Omega_q` are independent of `q`.
Equations (13) and `X_V(0)=1` therefore give one common strong interval for (4), with

```text
sup_(0<=tau<=h)(X_V+P_V)<=M_A.                              (18)
```

Heat-semigroup smoothing and the `H^2` product bound for `N(V)` give

```text
||V(tau)-V(0)||_(Hdot1)<=C_A tau^(1/2),
||V(tau)-V(0)||_(Hdot(3/2))<=C_A tau^(1/4).                 (19)
```

The second estimate transfers the stretching cubic. Since (13)--(15) imply

```text
T_V(0)>=sigma_0 d_-^(3/4)=:t_0>0,                          (20)
```

shrinking `h` uniformly gives positive `T_V` and two-sided control of `X_V`. The critical
stretching inequality

```text
|T_V|<=C X_V^(3/4)P_V^(3/4)                               (21)
```

then gives a positive lower bound for `P_V`; (18) gives the upper bound.

### The unit-cutoff bracket cannot leave instantly

Skew symmetry gives the sharp-tail form

```text
F_1=-b(V,V,Q_1V),                                          (22)
```

where `Q_1=I-P_1`. Because `Q_1` has frequencies at least one, scale-uniform Sobolev estimates give

```text
|F_1(V)|<=C X_V^(3/2),
|F_1(V)-F_1(W)|<=C_M||V-W||_(Hdot1).                       (23)
```

Although `E_1` itself may grow with the volume of `Omega_q`, its derivative does not. From (9),
`0<=L_1<=X_V`, and (18), (23),

```text
|E_1(tau)-E_1(0)|<=C_A tau.                                (24)
```

Put

```text
A_V=2T_V/X_V,             mathcal B_1=A_VE_1-F_1.           (25)
```

At the center, (13)--(15) give the division-free floor

```text
mathcal B_1(0)
 =d^(-1/4)mathcal J_1(0)
 >=d_+^(-1/4)sigma_0gamma=:b_0>0.                          (26)
```

Equations (19), (20), and the `X_V` control make `A_V(tau)/A_V(0)` uniformly close to one. Use
`A_V(0)E_1(0)=mathcal B_1(0)+F_1(0)` together with the uniform bound in (23). More explicitly, if
`r=A_V(tau)/A_V(0)`, then

```text
mathcal B_1(tau)
 =r mathcal B_1(0)+(r-1)F_1(0)
  +A_V(tau)[E_1(tau)-E_1(0)]-[F_1(tau)-F_1(0)].             (26a)
```

Thus no upper bound for `E_1(0)` enters: the potentially large product is replaced by the center
bracket plus the uniformly bounded center flux. Choosing the common time small enough in (19),
(23), and (24) yields

```text
mathcal B_1(tau)>=mathcal B_1(0)/2.                         (27)
```

The two-sided `P_V,X_V` bounds and (27) prove (16).

## Exact countersequence consequence

Consider a sequence using the minimal bank with uniform center margins

```text
sigma_n>=sigma_0>0,               Gamma_(q_n)>=gamma>0.     (28)
```

If its centered-P1 ratios diverge, (16)--(17) exclude every subsequence on which
`alpha_n=c_n/sqrt(q_n)` is bounded. Therefore

```text
boxed:
c_n/sqrt(q_n)->infinity.                                  (29)
```

This includes B39's bounded-cutoff amplitude escape and the ultraviolet branch. In particular, an
actual unit-enstrophy trajectory for which the normalized equation already has coefficient `c=1`
has `alpha=q^(-1/2)` and cannot furnish this countersequence.

The physical energy ceiling does not close (29). At the center,

```text
c_n^2=X(u_n)<=2K_0D_n<=2K_0q_n^2/eta^2,
alpha_n^2<=2K_0q_n/eta^2.                                  (30)
```

Thus energy permits `alpha_n` to diverge like `sqrt(q_n)`. Bounding it by first bounding physical
amplitude would be circular: amplitude control is the intended conclusion of the B29--B33 route.

## Why a fixed launch profile cannot exploit parabolic concentration

The cancellation in (8) has a general scalar form. Suppose `lambda_n->infinity`, `a_n!=0`, `g` is
continuous on `[0,2s_*]`, `g(s_*)!=0`, and

```text
sup_(0<=s<=2s_*)|J_n(s/lambda_n)/a_n-g(s)|->0.              (31)
```

with a fixed nonzero continuous fast profile near a center
`t_n=s_*/lambda_n`. If a centered window lies inside the forward lifespan, then

```text
c_0/q_n^2<=t_n,
L_n:=c_0lambda_n/q_n^2<=s_*.                               (32)
```

Define `g_n(s)=J_n(s/lambda_n)/a_n`. After changing variables, its exact ratio is

```text
[L_n/c_0]g_n(s_*)^2
 /integral_(s_*-L_n)^(s_*+L_n)g_n(s)^2ds.                  (33)
```

Along a subsequence with `L_n->L>0`, (31) makes (33) converge to the same expression with `g` in
place of `g_n`. If `L_n->0`, uniform convergence, uniform continuity of `g`, and `g(s_*)!=0` give
the limit `1/(2c_0)`. Every limit is finite. Thus a launch layer satisfying the fixed-profile
convergence (31) cannot fail centered P1 merely by becoming faster. A counterexample needs an
additional sequence-dependent narrowing profile or another mechanism, such as a delayed
interaction whose depth grows with the sequence.

## Exact growing-depth acceptance oracle

The scalar chain

```text
a_0'=-K^2a_0,
a_j'=-K^2a_j+K^2a_(j-1),          1<=j<=d,
a_0(0)=1,                         a_j(0)=0                  (34)
```

has

```text
a_d(t)=exp(-s)s^d/d!,             s=K^2t.                  (35)
```

Its target peaks at `s=d`, a distance `d` fast-time units after launch. Choose

```text
q_d^2=c_0K^2/d.                                           (36)
```

Then the centered window about `t_*=d/K^2` is exactly `[0,2d/K^2]`. Using the larger full history
only weakens the ratio, and

```text
integral_0^infinity a_d(t)^2dt
 =K^(-2)(2d)!/[2^(2d+1)(d!)^2].                           (37)
```

Consequently the centered ratio is bounded below by

```text
R_d>=exp(-2d)2^(2d+1)d^(2d+1)/[c_0(2d)!]
    ~sqrt(d)/(c_0sqrt(pi)).                                (38)
```

Unlike a fixed fast profile, the peak age is `d` times its local width. This is the first exact
mechanism in the current search that can beat the parabolic prefactor. It is only a scalar oracle.
To realize (34) inside Navier--Stokes one would need a Hermitian divergence-free Fourier chain with
growing depth, near-common heat rates, no shorter convolution paths to the target, a low
observation isolating the terminal amplitude, and positive `T,delta_q` margins. None of those
Fourier realization obligations is proved here.

## Truth boundary

- Bounded `c/sqrt(q)` plus positive minimal-bank margins gives a genuine, cutoff-uniform centered
  residence theorem.
- Every remaining positive-margin countersequence must enter the supercritical amplitude regime
  `c/sqrt(q)->infinity`; energy alone allows that regime.
- Fixed self-similar launch layers satisfying the uniform convergence in (31) are geometrically
  incapable of centered failure by rate acceleration alone. Growing delay relative to spike width
  is one algebraically sufficient scalar mechanism; sequence-dependent profile narrowing remains
  unexcluded.
- Weak expanding-domain limits can lose global enstrophy, low-pass energy, flux, and stretching by
  translation or dichotomy. The theorem uses direct uniform estimates, not a weak-profile limit.
- No growing-depth Navier--Stokes chain, centered counterexample, unconditional P1 theorem,
  continuation theorem, global regularity theorem, or Clay solution follows.
