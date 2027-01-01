# A finite-observation criterion needs an amplitude-sensitive shape record

## Exact scope

The B27 aggregate raw history controls a low-frequency norm of the normalized shape covector

```text
h=grad_E^T H,                    H=log(S/D).
```

B27 is amplitude-normalized. Balakrishna--Biswas use a different observation: an
essential-in-time upper bound for finitely many modes or nodes of the **physical velocity**. This
note gives the exact change of variables between those objects, identifies a conditional
amplitude-blind locus in the B27 scalar, and derives a second kinetic scalar that removes that
one-coordinate degeneracy.

The first logical simplification is that the physical amplitude is already the full enstrophy
norm: `u=c_phys v` and `||v||_E=1` give `||u||_E=c_phys`. A uniform bound obtained by a valid
weak-limit theorem would therefore give `u in Linf V` directly, up to the fixed Parseval factor.
That is the standard continuation boundary; a finite-low-mode theorem would then be redundant.
The Balakrishna--Biswas theorem is retained only as an external comparison quantifying what a
genuinely finite physical observation would have to satisfy.

No current B27 theorem supplies the tail, chart, nondegeneracy, or full-interval hypotheses needed
to bound either amplitude-sensitive rate below. This note proves no new continuation or
regularity theorem and does not solve the Clay Millennium problem.

All repository shape norms and inner products below are enstrophy norms. To avoid collisions,
`C_BB` denotes the unspecified dimensionless constant in the cited regularity criterion,
`c_phys=sqrt(2E)` is physical enstrophy amplitude, and `c_win` is the B27 parabolic-window
constant.

## Current primary-source comparison and its exact boundary

The current Balakrishna--Biswas reformulation is arXiv:2603.17322. It considers the
three-dimensional Navier--Stokes equations on the periodic cube `Omega=[0,L]^3`, with zero spatial
mean and time-independent forcing `f`. It denotes the `L2` norm by `|.|`, the `H1` norm by
`||.||`, and calls a weak solution regular on `[0,T]` when its `H1` norm is bounded there.

In the modal case the source sets `I_hu=P_Nu`, with `h comparable to lambda_N^(-1/2)`, and defines

```text
M_h,[t_0,T]^2
 =ess sup_(t_0<=t<=T) ||grad P_Nu(t)||_L2^2.                    (BB1)
```

Section 5 contains two automatically numbered theorems, so its second theorem is Theorem 5.2.
It assumes `u(0) in V`, takes `t_0 in (0,T_*)` inside the initial strong interval, and states that
regularity is equivalent to the existence of one fixed `h>0` satisfying

```text
max {nu lambda_1,
     W_h^4/nu^3,
     C_BB ||u(t_0)||^4/nu^3}
 <=nu/(4 C_BB h^2),

W_tilde_h^2
 =C_BB |f|^2/(nu^2 lambda_1)+C_BB M_h,[t_0,T]^2.               (BB2)
```

The source prints `W_h` in the maximum but defines `W_tilde_h` immediately after it. This note
reads those as the same intended quantity and records the repair rather than hiding it. In the
unforced case, (BB2) then becomes

```text
max {nu lambda_1,
     C_BB^2 M_h^4/nu^3,
     C_BB ||u(t_0)||^4/nu^3}
 <=nu/(4 C_BB h^2).                                            (BB3)
```

Conditional on the explicit `W_h=W_tilde_h` reading above, and for this one theorem and this one
constant, (BB3) is exactly equivalent to all three conditions

```text
h^2<=1/(4 C_BB lambda_1),
M_h^4<=nu^4/(4 C_BB^3 h^2),
h^2<=nu^4/(4 C_BB^2 ||u(t_0)||^4).                             (BB4)
```

Equivalently, the exact modal ceiling and lower-cutoff obligations are

```text
M_h^2<=nu^2/(2 C_BB^(3/2)h),
1/h>=max {2 sqrt(C_BB lambda_1),
          2 C_BB ||u(t_0)||^2/nu^2}.                           (BB5)
```

Here `h comparable to lambda_N^(-1/2)` is the source's scale convention, not an equality with a
fixed comparison constant. Equations (BB4)--(BB5) are exact algebra conditional on the theorem's
chosen `h`; they do not turn that comparability into an exact spectral cutoff.

The current TeX has a separate modal-notation defect: line 426 prints
`||grad Iu||=|grad P_Nu|^2`, whose two sides have different homogeneity, while lines 457--459 use
the squared gradient norm in (BB1) and a Fourier sum with one Stokes-eigenvalue weight. This note
uses the invariant quantity in (BB1). The historical arXiv:2211.15048 instead prints two
eigenvalue powers for its `V`-norm Fourier form and has different criterion constants. None of
those historical constants are used in (BB2)--(BB5). Exact source anchors and hashes are recorded in
`sources/README.md`.

## The B27 scalar sees the amplitude only through `B`

On a smooth positive-production shape chart, write

```text
(v,v)_E=1,                 u=c_phys v,
S=(v,N(v))_E>0,            D=(v,Lambda v)_E>0,

Y=N/(2S)-v/2,              Z=N/S-Lambda v/D,
B=dH(Y),                   C=dH(Z),
h=grad_E^T H.                                                     (5)
```

Use the exact viscous clock `theta=nu(t-t_0)`. B27 gives

```text
W=v_theta
 =-Lambda v+[(y+3)D/(3S)]N(v)-(yD/3)v,

y+3=3 c_phys S/(nu D).                                           (6)
```

Because `h` is tangent to the unit-enstrophy sphere, `(h,v)_E=0`. The two definitions in (5)
give, without an estimate,

```text
(h,N)_E=2SB,
(h,Lambda v)_E=D(2B-C).                                          (7)
```

Pairing (6) with `h` and using (7) proves

```text
H_theta=(h,W)_E
       =-D(2B-C)+[2D(y+3)/3]B
       =D[C+(2/3)yB].                                            (8)
```

Thus, whenever `B!=0`,

```text
y=(3/(2B))[H_theta/D-C],

c_phys
 =nu D(y+3)/(3S)
 =(nu/S){D+[H_theta-DC]/(2B)}.                                   (9)
```

On the repository's `2pi`-periodic cube, let `C_P>0` be the fixed Parseval-convention factor
satisfying

```text
||w||_V(source)=C_P ||w||_E(repository).                         (10)
```

For volume-integrated enstrophy on both sides `C_P=1`; for the repository's coefficient-sum
(per-volume) convention compared with the source's integral on the same `[0,2pi]^3` cube,
`C_P=(2pi)^(3/2)`. A comparison on another side length first requires the corresponding coordinate
and wavenumber rescaling. This fixed conversion must not be confused with a dynamical estimate.
For the same low Fourier projection as in (BB1), amplitude normalization now gives the exact modal
transfer

```text
||P_Nu||_V=C_P c_phys ||P_Nv||_E.                               (11)
```

Equations (8)--(11) are an algebraic bridge, not yet an observation theorem.

### Conditional `B=0` amplitude degeneracy

The denominator in (9) is essential. Conditional on the existence of normalized shape data with
`S,D>0` and `B=0`, fix that shape and hence `C`. Then (8) reduces to

```text
H_theta=DC                                                        (12)
```

for every `y>-3`, while

```text
c_phys=nu D(y+3)/(3S)                                            (13)
```

varies strictly with `y`. Hence even the **full signed** instantaneous `H_theta` would be blind to
the physical amplitude on such a locus. A bound for `G=||P_*h||_E` cannot cure the algebraic
defect: it is an upper bound for a shape covector norm, whereas (9) needs a lower bound for its
directional pairing `B=(h,Y)_E`.

This is a conditional pointwise calculation, not a certified Navier--Stokes counterfamily: no
literal divergence-free Fourier shape with `S>0,B=0` is constructed here. It does show that the
algebraic inverse itself requires either a realizability theorem excluding `B=0`, temporal
dynamics, another scalar, or quantitative nondegeneracy.

## B27 already bounds the low-pass scalar pointwise

The B27 direct-sum hypotheses are

```text
bar h=a+r,                     q=kappa a+z,
||a(s)||_E<=G,
||r||_(Linf E)<=R,             ||z||_(Linf E)<=Z.                 (14)
```

Consequently its signed aggregate record obeys the pointwise bound

```text
|M_J(s)|=|(bar h(s),q(s))_E|
 <=kappa G^2+(Z+kappa R)G+RZ.                                   (15)
```

This is not an additional hypothesis. B27 also proves, with

```text
beta(c_win)=(1/2)sqrt(1-exp(-4c_win)),
A_err=Z+kappa R,                 B_err=RZ,
```

the quadratic inverse

```text
G<=G_hat
 :=[A_err+sqrt(A_err^2+4 kappa beta(c_win)
                      (B_err+K_* mathcal M_J))]
    /[2 kappa beta(c_win)].                                      (16)
```

Combining (15)--(16) gives the explicit observable envelope

```text
|M_J(s)|
 <=U_J
 :=kappa G_hat^2+(Z+kappa R)G_hat+RZ.                            (17)
```

Because `G_hat` is the positive root in (16), it satisfies

```text
kappa beta(c_win)G_hat^2
 =(Z+kappa R)G_hat+RZ+K_* mathcal M_J.
```

The same pointwise envelope therefore has the exact observation-explicit form

```text
U_J=kappa[1+beta(c_win)]G_hat^2-K_* mathcal M_J.                 (18)
```

For a complete low-pass partition, put

```text
h_tilde=Pi_s^S h,                     W_tilde=Pi_s^S W,
P=P_*,                                P_perp=I-P.
```

Parallel transport is an isometry and `M_J=(P h_tilde,P R_0 W_tilde)_E`. Orthogonality of `P`
gives the exact complement identity

```text
H_theta-M_J
 =(P_perp h_tilde,P_perp W_tilde)_E
  +(P h_tilde,P(I-R_0)W_tilde)_E.                               (19)
```

Define

```text
E_*
 :=||P_perp h_tilde||_(Linf E)||P_perp W_tilde||_(Linf E)
   +||P h_tilde||_(Linf E)||P(I-R_0)W_tilde||_(Linf E).          (20)
```

Then (17)--(20) imply

```text
|H_theta|<=H_hat:=U_J+E_*.                                      (21)
```

The low-pass `Linf` estimate is thus already explicit from the B27 field assumptions. The open
physical comparison consists of the field products in `E_*`, not an intrinsic `L2`-to-`Linf` gap
for `M_J`. The field `Linf` assumptions in (14) and the estimates making `E_*` finite remain
independent analytic hypotheses; the quadratic inverse does not manufacture them.

## Algebraic amplitude implication and the missing weak formulation

The derivation so far is valid on a smooth positive-production shape chart. To use it for an
unforced periodic Leray--Hopf solution on `[0,T]`, a new approximation-stability theorem would
have to establish, without first assuming the desired regularity:

1. measurable representatives of the normalized chart quantities and absolute continuity or a
   distributional chain rule sufficient to justify (6)--(9) almost everywhere;
2. a Galerkin-stable meaning for the transported B27 decomposition and (19), rather than the
   current smooth-window construction;
3. one uniform bound for the total signed error `H_theta-M_J`; separate scalar bounds for
   `Tail_>` and `Xi_tr/pr` or the stronger transported field-product estimate `E_*` are alternative
   sufficient routes, not equivalent norm statements;
4. one uniform `H_hat` and, almost everywhere on `[0,T]`,

   ```text
   S>=s_0>0,        D<=d_0,        |B|>=b_0>0,        |C|<=c_0.
   ```

If such a theorem existed, (9) and (21) would give, almost everywhere on the full interval,

```text
c_phys
 <=c_hat_H
 :=(nu/s_0){d_0+[H_hat+d_0 c_0]/(2b_0)}.                        (22)
```

Because `||u||_V=C_P c_phys`, (22) is already the full physical bound

```text
ess sup_(0<=t<=T) ||u(t)||_V<=C_P c_hat_H.                       (23)
```

The last implication is elementary, but the proposed hypotheses contain a more basic redundancy.
Let `K_phys=(1/2)||u||_L2^2=c_phys^2 K`. The Leray energy inequality and the Fourier
Cauchy--Schwarz inequality `1<=2DK`, proved again in (26) below, give

```text
K_phys(t)<=K_phys(0),
c_phys^2=K_phys/K<=2D K_phys(0).                               (EN1)
```

Consequently the assumed uniform ceiling `D<=d_0` already gives the full bound

```text
ess sup c_phys<=sqrt(2d_0 K_phys(0)).                           (EN2)
```

without `H_theta`, B27, `B`, `C`, or a finite observation. Equations (22)--(23) are therefore a
correct algebraic implication but not a new continuation route. Current B27 estimates are still
less suitable for a weak proof: their concrete `R,Z` bounds require smooth `H^(3+sigma)` chart and
constant-rank hypotheses. Using those smooth-window quantities to build the missing weak theorem
would be circular.

The apparently weaker conversion hypothesis `D/S<=rho_0` is also already sufficient. The sealed
periodic cubic inequality in [the fixed-ray theorem](fixed-ray-tangential-obstruction.md) gives,
under `(v,v)_E=1` on the `2pi` cube,

```text
S<=(sqrt(2)/pi)D^(3/4).
```

Therefore `S>0` and `D/S<=rho_0` imply

```text
D<=(sqrt(2)rho_0/pi)^4=4rho_0^4/pi^4,                           (EN3)
```

and (EN1) closes again. Any nonredundant physical-amplitude argument must avoid assuming a
uniform `D` ceiling or a uniform `D/S` ceiling; the first scale-critical stretching ratio not
forcing bounded `D` is `S/D^(3/4)`.

### Redundant but exact current-source comparison

For comparison only, fix the current source's `t_0 in (0,T_*)`, one modal `h>0`, and its
corresponding projection `P_N`. Equation (11), (22), and `||P_Nv||_E<=1` imply

```text
M_h,[t_0,T]<=M_hat_h:=C_P c_hat_H.                            (CMP1)
```

If this same fixed `h` satisfies all three current-source conditions

```text
h^2<=1/(4 C_BB lambda_1),
M_hat_h^4<=nu^4/(4 C_BB^3 h^2),
h^2<=nu^4/(4 C_BB^2 ||u(t_0)||^4).                           (CMP2)
```

then (BB4) holds and, conditional on the recorded `W_h=W_tilde_h` symbol repair, the unforced modal
reading of Balakrishna--Biswas Theorem 5.2 applies. The quantifiers are essential: one `h` must
work for the essential supremum over the entire fixed interval `[t_0,T]`; a cutoff depending on
time or a family of local windows is not enough.

This implication is logically redundant, not a shortcut: (CMP1) was obtained from the stronger
full-enstrophy bound (23). The value of the comparison is diagnostic--a genuinely finite physical
observation would need to verify (CMP2) without first reconstructing the full amplitude.

## A second scalar removes only the ray-coordinate degeneracy

The conditional `B=0` calculation suggests augmenting the observation rather than trying to force
a universal lower bound for `B`. Let

```text
K=K(v)=(1/2)||v||_L2^2>0
```

be normalized kinetic energy. The exact palinstrophy-clock identity and clock conversion are

```text
K_tau=-yK-3/(2D),                 d tau/d theta=2D/3.             (24)
```

Therefore

```text
K_theta=-1-(2D/3)yK,
(log K)_theta=-2Dy/3-1/K.                                      (25)
```

The unit-enstrophy normalization and Fourier Cauchy--Schwarz inequality give

```text
1=(sum_k |k|^2 |v_hat(k)|^2)^2<=2DK.                            (26)
```

At a fixed shape, the amplitude-coordinate Jacobian of the two signed scalar rates is

```text
d_y(H_theta,K_theta)=(2D/3)(B,-K),
||d_y(H_theta,K_theta)||_2
 =(2D/3)sqrt(B^2+K^2)>=(2DK/3)>=1/3.                            (27)
```

Thus the augmented pair has a uniform `y`-coordinate direction even on the conditional `B=0`
locus. In fact, `K_theta` alone recovers

```text
y=-3(K_theta+1)/(2DK).
```

Inserting this into (6) gives the exact physical amplitude formula

```text
c_phys
 =(nu D/S)[1-(K_theta+1)/(2DK)].                                 (28)
```

Equivalently, `(log K)_theta=-2Dy/3-1/K` and `d(log K)(Y)=-1`. Formula (28) removes division by
`B`, but its shape factor `2DK` is only uniformly nonvanishing by (26), and its physical conversion
still contains `D/S`. If an independent weak-limit theorem proved, almost everywhere on the same
full interval,

```text
|K_theta+1|<=J_0,                 S>=s_0>0,        D<=d_0,       (29)
```

then (26) and (28) give the stronger full-amplitude estimate

```text
c_phys<=c_hat_K:=nu d_0(1+J_0)/s_0,
ess sup ||u||_V<=C_P c_hat_K.                                  (30)
```

This reaches the full `Linf V` continuation boundary algebraically, without hypotheses on `B`,
`C`, `U_J`, or `E_*`. But it is not an improvement: the `D<=d_0` assumption already closes by
(EN1)--(EN2). For the redundant finite-mode comparison, (11) gives `M_h<=C_P c_hat_K`; if that value
replaces `M_hat_h` in (CMP2), the same conditional reading of current Theorem 5.2 applies.

The uniform lower bound in (27) is only conditioning in `y`, not in physical amplitude. Since
`dy/dc_phys=3S/(nu D)`, the physical Jacobian is

```text
d_(c_phys)(H_theta,K_theta)=(2S/nu)(B,-K).                       (KJ)
```

Under the exact critical dilation `U_n v=n^(-1)v(nx)`, `S` and `B` are invariant while
`D` becomes `n^2D` and `K` becomes `n^(-2)K`. Thus the kinetic component of (KJ) loses physical
amplitude sensitivity like `n^(-2)`. A finite theorem needs a scale-sensitive ingredient; the
uniform `y`-Jacobian alone cannot supply it.

### The finite projection introduces a nonlinear flux

Let `P=P_q` be the finite low Stokes spectral projector through one cutoff, commuting with
`Lambda`, and put

```text
K_P=(1/2)||Pv||_L2^2,      L_P=||Pv||_E^2,
Phi_P=(Pv,P N(v))_L2.
```

Pairing (6) with `Pv` in `L2` gives the exact finite-mode law

```text
(K_P)_theta
 =-L_P+[D(y+3)/(3S)]Phi_P-(2Dy/3)K_P,                          (KP1)

partial_y (K_P)_theta
 =(D/3)[Phi_P/S-2K_P].                                        (KP2)
```

For `P=I`, Euler energy cancellation gives `Phi_I=0`, while `L_I=1`, recovering (25). For finite
`P`, the coefficient in (KP2) has no lower bound from the present data and can vanish algebraically
when `Phi_P=2SK_P`. The normalized kinetic tail itself is small,

```text
0<=K-K_P<=(2 lambda_next)^(-1)||P_perp v||_E^2
          <=1/(2 lambda_next).                                 (KP3)
```

but its time derivative contains the flux `Phi_P` and is not controlled by (KP3). A finite
approximation to signed `K_theta` therefore requires a cutoff-uniform nonlinear-flux estimate and
quantitative nondegeneracy, together with the weak chain rule and fixed-cutoff/full-interval
obligations. “Kinetic-tail control” alone is insufficient.

There is also an exact fixed-cutoff obstruction. Start from any sealed smooth positive-stretching
finite-Fourier datum and apply the enstrophy-isometric covering dilation

```text
U_n v(x)=n^(-1)v(nx).
```

The [threshold-crossing theorem](threshold-local-trajectory-crossings.md) proves
`S(U_n v)=S(v)>0` and `D(U_n v)=n^2D(v)`. For every fixed cutoff `q`, choose `n` so every occupied
mode lies above `q`. Then exactly

```text
P_q U_n v=0,        K_q=0,        Phi_q=0,
partial_y(K_q)_theta=0.                                             (KP4)
```

Thus no fixed finite cutoff is uniformly amplitude-sensitive on the present normalized class. A
uniform lower bound for `K_q` would avoid (KP4), but it too already bounds physical amplitude by
`c_phys^2 K_q<=K_phys(0)`. The missing theorem must be scale-critical or multiscale, not a fixed
cutoff plus a hidden low-mode mass floor.

## The Bernstein route stops at a small-data boundary

One might try to verify the finite-mode ceiling in (BB5) from the energy inequality alone. Put

```text
U_0=ess sup_(t_0<=t<=T) |u(t)|_L2.
```

For a Stokes spectral projection, Bernstein's inequality is the exact spectral estimate

```text
M_h^2<=lambda_N U_0^2.
```

Because the current source specifies only `h comparable to lambda_N^(-1/2)`, make its hidden
comparison explicit by fixing `C_h` with `lambda_N<=C_h/h^2`. Then

```text
M_h^2<=C_h U_0^2/h^2.                                           (31)
```

Combining (31) with the exact modal ceiling (BB5) succeeds only if

```text
U_0^2<=nu^2 h/(2 C_BB^(3/2) C_h),
```

or equivalently

```text
h>=2 C_BB^(3/2) C_h U_0^2/nu^2.                                (32)
```

But the other two parts of Theorem 5.2 require the upper cutoff bound

```text
h<=min {1/(2 sqrt(C_BB lambda_1)),
        nu^2/(2 C_BB ||u(t_0)||^2)}.                             (33)
```

Thus the crude energy-to-low-mode estimate asks for `h` large while the theorem asks for `h`
small. Their overlap is a small-data condition, not a general large-data bridge. Sending the
cutoff to higher frequency makes (31) grow like `h^(-2)`, faster than the allowed `h^(-1)` in
(BB5).

## Why the determining-wavenumber theorem does not close the gap

Cheskidov--Dai--Kavlie define a solution-dependent determining wavenumber by requiring, for some
`2<r<3`, both

```text
lambda_p^(-1+3/r)||u_p||_Lr<c_r nu        for every p>q,
lambda_q^(-1)||u_<=q||_Linf<c_r nu.                           (34)
```

Their theorem says that two weak solutions agreeing below the larger of their determining
wavenumbers converge asymptotically; on the weak global attractor, the corresponding backward
agreement yields equality. It is not a finite-interval regularity criterion for one solution.

B27 controls neither all high velocity shells in (34) nor the low-velocity `Linf` Reynolds
number. Moreover, bounded determining wavenumber is itself equivalent to regularity in that
framework. Thus this theorem supplies no missing implication from `M_J` or `G_hat`; it instead
confirms that the determining-mode route would require an independent high-velocity-tail theorem.

## Exact implication map and remaining bridge

The theorem-to-theorem chain is now explicit:

```text
(mathcal M_J,R,Z) --B27--> G_hat --(17)--(18)--> pointwise low M_J bound

pointwise low M_J bound
 + transported high-field bound
 + projector-defect bound
 --(19)--(21)--> H_theta bound

H_theta bound
 + positive S floor
 + D,C ceilings
 + B nondegeneracy
 --(9)--> full physical amplitude bound

full physical amplitude bound
 + ||u||_V=C_P c_phys
 --standard continuation--> regularity.
```

The diagram displays an algebraic implication, not a new criterion: its `D` ceiling already
reaches the last line through (EN1)--(EN2). Likewise, the full signed `K_theta` identity removes
the conditional `B=0` degeneracy in `y`, but the hypotheses in (29) are already sufficient through
their `D` ceiling. A genuinely finite `K_P` record also introduces the flux and possible vanishing
coefficient in (KP1)--(KP2).

The external finite-observation comparison is separate:

```text
finite physical modal M_h bound
 + one fixed h satisfying (BB4)
 --conditional W_h=W_tilde_h reading of current Theorem 5.2--> regularity.
```

The strongest nonredundant target exposed here is not another upper bound for the normalized
covector `G`, nor a `D` ceiling in disguise. It is either a direct finite physical-modal estimate
that improves the energy/Bernstein `h^(-2)` growth to the `h^(-1)` ceiling in (BB5), or a
weak-solution-safe scale-sensitive observation that controls physical amplitude without assuming
uniform `D` or `D/S`. Any projected kinetic-rate version must additionally control `Phi_P`, prove
nondegeneracy in (KP2), and survive fixed-cutoff, full-interval, terminal-window, and weak-limit
passage. None of those statements is contained in current B27 or B28.
