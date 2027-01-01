# Physical ratios and the parabolic-Morrey frontier

## Exact scope

This note rewrites the fixed-multiplier centered identity entirely in physical variables. It then
separates three facts which can otherwise be conflated:

1. the quotient of two centered physical observations recovers the amplitude only algebraically;
2. every fixed compact low pass is blind to a complete invariant family of local histories; and
3. the intrinsic full-state signal `Q=c sigma/nu` has an energy-controlled global `L^2` history,
   whereas pointwise amplitude control requires its critical `L^4` history or an additional
   parabolic concentration estimate. The measured quotient defining `Q` is unavailable at its
   zero-gap degeneracies.

All differentiations are exact for smooth, real, mean-zero, divergence-free solutions on the
fixed periodic three-torus, with the repository's per-volume Fourier normalization. Finite
Galerkin solutions are included. The scalar concentration examples below are **not Navier--Stokes
trajectories**. No weak enstrophy chain rule, cutoff-uniform reverse-Holder theorem, or global
regularity theorem is asserted. In particular, this packet does not prove the missing P1 estimate
and does not solve Navier--Stokes regularity.

Write

```text
u_t=N(u)-nu Lambda u,                 N(u)=-P_Leray((u dot grad)u),
K_phys=(1/2)||u||_2^2,
X=||Lambda^(1/2)u||_2^2,             c=sqrt(X),
P=||Lambda u||_2^2,                  T=(Lambda u,N(u))_2.
```

On an interval where `X>0`, put `u=cv` and normalize

```text
||Lambda^(1/2)v||_2=1,
D=||Lambda v||_2^2=P/X,
S=(Lambda v,N(v))_2=T/c^3,
sigma=S/D^(3/4)=T/(X P)^(3/4).                         (1)
```

The positive-stretching chart is `S>0`; later we treat `S<=0` directly. The physical and shape
clocks are

```text
theta=nu(t-t_0),                    d tau/d theta=2D/3.       (2)
```

## Fixed multiplier in physical variables

Let `a_q` be any fixed real self-adjoint Fourier multiplier. It may be sharp or smooth, but it is
held fixed while differentiating. Define the physical observables

```text
E_(a,q)=(1/2)(a_q u,u)_2,
L_(a,q)=(a_q u,Lambda u)_2,
F_(a,q)=(a_q u,N(u))_2.                                    (3)
```

Self-adjointness and commutation with `Lambda` give the directly weakly meaningful local-energy
identity

```text
dE_(a,q)/dt=F_(a,q)-nu L_(a,q).                             (4)
```

For compactly supported or finite-rank multipliers, every term in (4) can be tested directly in
the standard weak formulation. What follows additionally differentiates `X` and is therefore a
smooth/Galerkin calculation, not a Leray weak-solution chain rule.

The physical enstrophy balance is

```text
dX/dt=2(T-nu P).                                            (5)
```

Set

```text
K_(a,q)=E_(a,q)/X,
Lshape_(a,q)=L_(a,q)/X,
Phi_(a,q)=F_(a,q)/c^3.
```

Since `d/dtheta=nu^(-1)d/dt`, the quotient rule applied to (3)--(5) yields

```text
(K_(a,q))_theta
 =F_(a,q)/(nu X)-L_(a,q)/X
  -2E_(a,q)(T-nu P)/(nu X^2).                              (6)
```

The centered residual and kinetic gap used in B29--B32 are

```text
R_(a,q)=2D K_(a,q)-Lshape_(a,q)-(K_(a,q))_theta,
Gamma_(a,q)=D(2K_(a,q)-Phi_(a,q)/S).                        (7)
```

Substitution into (7), with no inequality, gives the two physical formulas

```text
boxed:
X R_(a,q)=2T E_(a,q)/(nu X)-F_(a,q)/nu,                    (8)

boxed:
X Gamma_(a,q)=2P E_(a,q)/X-P F_(a,q)/T.                    (9)
```

Equation (9) is written on `T!=0`; its cross-multiplied form remains algebraic without division by
`T`. Comparing (8) and (9) gives

```text
boxed:
R_(a,q)=T Gamma_(a,q)/(nu P).                              (10)
```

This is the physical-variable version of `R=(z/3)Gamma`, because

```text
z=y+3=3cS/(nu D)=3T/(nu P).                                (11)
```

No multiplier choice has created new amplitude information in (10). Indeed, wherever
`Gamma_(a,q)!=0` and `sigma!=0`, direct substitution of (1) gives

```text
c=nu D^(1/4)R_(a,q)/(sigma Gamma_(a,q)).                   (12)
```

The differentiated normalized rate inside `R` already depends on `c` through the shape trajectory;
rewriting that rate in physical variables uses `X=c^2` and `dX/dt`. By contrast, `D`, `sigma`, and
`Gamma` are ray-invariant at a fixed shape and are not themselves the source of amplitude
sensitivity. Thus (12) is a tautological amplitude substitution, not an independent weak
reconstruction formula.

## Full local-history blindness of a fixed compact low pass

Assume now that the multiplier is compactly supported:

```text
a(s)=0 for s>=beta.                                        (13)
```

Let `v_0` be any finite Fourier field with positive stretching and no zero mode. For an integer
`n`, define the covering

```text
v_n(x)=n^(-1)v_0(nx).                                      (14)
```

The repository normalization gives

```text
||Lambda^(1/2)v_n||_2=||Lambda^(1/2)v_0||_2,
S(v_n)=S(v_0),
supp(v_n) subset n Z^3.                                    (15)
```

Choose `n` so that every nonzero point of `n Z^3` lies outside the multiplier support, for
example `n>beta q`. The subspace of mean-zero divergence-free fields supported on `n Z^3` is
invariant under both `Lambda` and the quadratic Fourier convolution in `N`. Hence the unique
smooth local solution launched from `u_0=c_0v_n` remains in that subspace for its whole smooth
lifespan. On that complete local history,

```text
a_q u=0,
E_(a,q)=L_(a,q)=F_(a,q)=dE_(a,q)/dt=0.                     (16)
```

Changing `c_0>0` changes the physical amplitude while preserving (16). This is stronger than a
one-time collision: a single fixed compact low pass can be blind to the full local history. It is
not a statement about a growing bank, a noncompact profile, or a multiplier whose cutoff follows
the solution.

## The quotient signal

Where `Gamma_(a,q)!=0`, define

```text
boxed:
Q=D^(1/4)R_(a,q)/Gamma_(a,q).                              (17)
```

Equations (1), (10), and (11) give the multiplier-independent identity

```text
Q=D^(1/4)z/3=c sigma/nu.                                  (18)
```

The right side of (18) defines an intrinsic extension across zeros of `Gamma`; the measured ratio
in (17) itself does not. This distinction is essential at an invisible multiplier or a vanishing
kinetic gap.

Suppose on a physical interval that

```text
|sigma|<=C_sigma.                                          (19)
```

The kinetic-energy inequality

```text
K_phys(t)+nu integral_(t_0)^t c(s)^2 ds<=K_phys(t_0)        (20)
```

and `dtheta=nu dt` imply the exact global estimate

```text
integral Q(theta)^2 dtheta
 =nu^(-1) integral c(t)^2 sigma(t)^2 dt
 <=C_sigma^2 K_phys(t_0)/nu^2.                             (21)
```

Thus energy gives an `L^2_theta` bound for `Q`, provided (19) is available. It gives no pointwise
bound and no `L^4_theta` bound.

## A direct critical `L^4` continuation estimate

The amplitude equation in shape time is

```text
(log c)_theta=Dy/3.                                        (22)
```

Using `z=y+3` and (18), this becomes the exact identity

```text
(log c)_theta=Q D^(3/4)-D.                                 (23)
```

Put `x=D^(1/4)>0`. For any real `Q`, elementary maximization gives

```text
Qx^3-x^4 <=27 Q_+^4/256,                                  (24)
```

with equality for `Q>0` exactly at `x=3Q/4`; for `Q<=0` the supremum over `x>=0` is zero, reached
only at the boundary `x=0`. Therefore every smooth normalized chart interval satisfies

```text
boxed:
c(theta)<=c(theta_0)
 exp{(27/256) integral_(theta_0)^theta Q_+(s)^4 ds}.         (25)
```

Consequently, finite critical `L^4_theta` history of the intrinsic signal in (18) prevents
amplitude blowup on that interval. This follows directly from the exact amplitude dynamics; it
does not need a separately quoted cubic-enstrophy inequality. Standard smooth-solution
continuation may then be invoked only with its usual hypotheses. Estimate (21) is one full power
short of (25).

## Why a P1 record still needs parabolic Morrey control

B30's proposed reverse-Holder estimate concerns

```text
J_q=D^(1/4)R_q=Gamma_q Q.                                  (26)
```

The energy estimate (21) controls `Q`, not `J_q`. A positive lower bound for `Gamma_q` converts a
pointwise bound for `J_q` into one for `Q`, as B30 requires, but `L^2(Q)` gives no `L^2(J_q)` or
parabolic concentration bound without an additional upper or Carleson estimate for `Gamma_q`.
The scalar calculation below proves the stronger logical point that even a hypothetical global
`L^2` estimate for the **same** scalar appearing in P1 would still be insufficient. Identifying
the abstract scalar simultaneously with `Q` and `J` corresponds only to the special ledger
`Gamma=1`; it is not asserted for the actual B30 variables.

Consider the analytic scalar family

```text
J_A(theta)=A sech(q_A^2(theta-theta_0)),
q_A=A^2,                                                    (27)
```

where `A>=1`. Its height, parabolic width, and global mass are

```text
||J_A||_infinity=A,
q_A^(-2)=A^(-4),
integral_R J_A^2 dtheta=2/A^2.                              (28)
```

For a fixed window constant `c_0>0`, put `x=q_A^2(theta-theta_0)`. Direct integration gives

```text
q_A^2 integral_(theta-c_0 q_A^(-2))^(theta+c_0 q_A^(-2))
             J_A(s)^2 ds
 =A^2[tanh(x+c_0)-tanh(x-c_0)].                            (29)
```

The exact hyperbolic identity

```text
sech(x)^2/[tanh(x+c_0)-tanh(x-c_0)]
 =[1+sinh(c_0)^2/cosh(x)^2]/sinh(2c_0)
 <=1/[2 tanh(c_0)]                                         (30)
```

shows that the pointwise reverse-Holder shape

```text
|J_q(theta)|^2
 <=C_P1 q^2 integral_(theta-c_0q^(-2))^(theta+c_0q^(-2))
                 |J_q(s)|^2 ds                             (P1)
```

holds for the whole family with the uniform constant `C_P1=1/[2tanh(c_0)]`. Nevertheless, its
global `L^2` mass tends to zero while its supremum tends to infinity. The scale is not arbitrary:
at a signal value `Q=A`, equality in (24) has

```text
D^(1/2)=x^2=9A^2/16,
q_A=(16/9)D^(1/2),                                         (31)
```

so the spike width `A^(-4)` is precisely a parabolic `q_A^(-2)` width at the critical optimizer.

The signal mismatch can be made explicit. If the energy-controlled intrinsic spike is
`Q_A=A sech(A^4 theta)` but a constant gap on that packet is `Gamma_A=A^2`, then

```text
J_A=Gamma_A Q_A,
integral_R Q_A^2 dtheta=2/A^2,
integral_R J_A^2 dtheta=2A^2.                              (31a)
```

Multiplication by the constant gap preserves the P1 ratio while reversing the global-mass trend.
Thus energy control of `Q` supplies no history control of `J` without a separate gap estimate.

These scalar spikes are not Navier--Stokes trajectories. They prove only that P1 plus a global
`L^2` estimate cannot, as scalar logic, imply a pointwise record.

Let `I` be the trajectory interval and define the admissible set of full centered windows

```text
A_I={(q,theta):
     [theta-c_0q^(-2),theta+c_0q^(-2)] subset I
     and P1 is asserted at (q,theta)}.                      (32)
```

Define the parabolic Morrey quantity on exactly those pairs:

```text
M_(c_0)(J)^2
 :=sup_((q,theta) in A_I)
    q^2 integral_(theta-c_0q^(-2))^(theta+c_0q^(-2))
             |J_q(s)|^2 ds.                                (33)
```

P1 immediately gives

```text
sup_((q,theta) in A_I)|J_q(theta)|^2
 <=C_P1 M_(c_0)(J)^2.                                      (34)
```

For the converse direction, define the window hull

```text
A_I^+={(q,s):there exists (q,theta) in A_I with
              |s-theta|<=c_0q^(-2)}.                       (35)
```

A pointwise bound on that larger set gives

```text
M_(c_0)(J)^2
 <=2c_0 sup_((q,s) in A_I^+)|J_q(s)|^2.                    (36)
```

Thus P1 plus a finite parabolic Morrey record controls the eligible centers, while a pointwise
bound on the window hull controls the Morrey record. This is a two-domain comparison, not a
literal equivalence on `A_I`; it becomes an equivalence only under an additional window-stability
or full-interval pointwise hypothesis. The missing analytic content is precisely a cutoff-uniform
estimate of (33); repackaging the energy `L^2` bound (21) does not supply it. This note does not
prove the missing P1 estimate either. Windows meeting an endpoint or a bank switch require a
separate one-sided or restarted statement; they are not hidden in `A_I`.

## The nonpositive-stretching chart

The physical amplitude balance can be written without division by `S`:

```text
(log c)_theta=cS/nu-D.                                     (37)
```

Therefore, on every interval with

```text
S<=0,
```

one has

```text
(log c)_theta<=-D<0.                                       (38)
```

Such chart intervals strictly decrease amplitude. Any dangerous growth must occur in the
positive-stretching chart, where (17)--(25) apply subject to the stated nondegeneracy or intrinsic
extension.

## Truth boundary

- Equations (4) and (8)--(12) are exact fixed-multiplier physical identities for smooth or finite
  Galerkin solutions. Equation (4) alone has a direct weak local-energy reading for suitable
  multipliers. **No weak enstrophy chain rule** is asserted for (5)--(12).
- The amplitude expression (12) is tautological because its normalized inputs already contain
  `c`; it is not a new finite-observation inversion.
- The covering argument proves blindness only for one fixed compact low pass. It does not defeat
  an unbounded adaptive bank or a multiplier without compact Fourier support.
- The `L^2` bound (21) is conditional on the scale-invariant bound (19). It is not an `L^4` bound.
- Equation (25) is a conditional continuation estimate for a smooth trajectory with finite
  intrinsic `L^4` signal. It does not construct that estimate from energy.
- The scalar family (26) is an analytic obstruction to a scalar inference, not a family of PDE
  solutions. P1 and the parabolic Morrey record both remain additional hypotheses.
- Nothing here closes the cutoff-uniform concentration, weak-compactness, or reconstruction gap,
  and the packet does not solve Navier--Stokes regularity.
