# Moving shape-gradient evolution and the exact commutator frontier

## Scope and smooth domain

This note derives the actual evolution of

```text
h=grad_E^T log(S/D),       g=grad_E^T log Theta
```

along a smooth normalized periodic Navier--Stokes trajectory.  It keeps the viscous
Laplacian, the cubic-stretching Hessian commutator, the moving endpoint frame, and the
translation-quotient connection separate.  An exact algebraic family then proves that the
second derivative of the cubic stretching cannot be reconstructed from the complete state and
moving-frame first jet.

Every PDE identity below is asserted for smooth real mean-zero divergence-free fields on the
periodic cube.  Whenever an enstrophy-Riesz representative is used, its displayed differential
is assumed to extend to the enstrophy dual at the state in question.  This is automatic for the
finite-Fourier calculations and is not claimed on the bare `H1` enstrophy sphere.  Projection
identities involving a moving span are local to intervals on which its rank is constant.

The final countermodel is homogeneous and exact but is not the incompressible Navier--Stokes
nonlinearity.  None of the identities supplies the scale-uniform commutator estimate needed for
continuation, and nothing here proves global regularity, finite-time blowup, or the Clay
Millennium problem.

## Differential geometry of the two gradients

Use the enstrophy inner product and normalized shape conventions

```text
(v,v)_E=1,       P_v xi=xi-(v,xi)_E v,
S=(v,N(v))_E>0,  D=(v,Lambda v)_E>0,       Lambda=-Delta.
```

Let `s(v)` and `H_S(v)[xi]` be the smooth enstrophy-Riesz representatives

```text
(s,eta)_E=DS(v)[eta],
(H_S[xi],eta)_E=D^2S(v)[xi,eta].                           (1)
```

The cubic and quadratic homogeneity identities are

```text
(v,s)_E=3S,       H_S[v]=2s,
DD(v)[xi]=2(xi,Lambda v)_E.                               (2)
```

On the unit sphere, direct tangent projection gives

```text
h=s/S-2Lambda v/D-v,
q:=grad_E^T log D=2Lambda v/D-2v,
g=4h+q=4s/S-6Lambda v/D-6v.                              (3)
```

For any smooth ambient direction `xi`, define the linear expressions

```text
A_v[xi]
 =P_v{ H_S[xi]/S
       -DS[xi]s/S^2
       -2Lambda xi/D
       +2DD[xi]Lambda v/D^2
       -xi },                                             (4)

Q_v[xi]
 =P_v{ 2Lambda xi/D
       -2DD[xi]Lambda v/D^2
       -2xi }.                                            (5)
```

If `xi` is tangent, these are the covariant derivatives

```text
A_v[xi]=nabla_xi h,       Q_v[xi]=nabla_xi q.              (6)
```

The ambient extension in (4) is useful because homogeneity gives the exact radial identity

```text
A_v[v]=-h.                                                 (7)
```

Consequently every smooth tangent curve `v(s)` with velocity `V_s` satisfies

```text
nabla_s h=A_v[V_s],
nabla_s g=4A_v[V_s]+Q_v[V_s].                              (8)
```

Equations (1)--(8) are statewise identities.  In particular, the evolution of `h` genuinely
contains `D^2S`; differentiating only `S`, `D`, `Y`, and `Z` as scalar observations does not make
that Hessian disappear.

## Actual physical-time and palinstrophy-time equations

For a smooth Navier--Stokes solution write

```text
u=cv,       c=sqrt(2E),
y=3cS/(nu D)-3,       a=cS-nu D=nu D y/3,
d tau/dt=2nu D/3.                                         (9)
```

The normalized physical-time velocity and the nonsingular palinstrophy-time velocity are

```text
V_t=v_t=cN-nu Lambda v-av,
V_tau=v_tau=yY+3Z/2,                                      (10)

Y=N/(2S)-v/2,       Z=N/S-Lambda v/D.                     (11)
```

Both velocities are tangent, and `V_t=(2nu D/3)V_tau`.  Thus the first exact form of the moving
gradient equations is simply

```text
nabla_t h=A_v[cN-nu Lambda v-av],
nabla_t g=4A_v[V_t]+Q_v[V_t],                              (12)

nabla_tau h=A_v[yY+3Z/2],
nabla_tau g=4A_v[V_tau]+Q_v[V_tau].                        (13)
```

No singular log-enstrophy clock occurs in (12)--(13), so they remain valid at `y=0` while the
solution is smooth and `S>0`.

To expose the viscous operator, set

```text
J_v=A_v[N(v)].                                             (14)
```

Define the cubic Hessian--Laplacian commutator first in weak form:

```text
(K_S(v),xi)_E
 :=D^2S(v)[Lambda v,xi]-DS(v)[Lambda xi]                  (15)
```

for every smooth test direction `xi`.  When the Riesz representatives in (1) are available,

```text
K_S=H_S[Lambda v]-Lambda s.                               (16)
```

Substituting (4), using (7), and comparing `A_v[Lambda v]` with `P_v Lambda h` gives the exact
physical-time equation

```text
nabla_t h
 =-nu P_v Lambda h+a h+cJ_v
   -(nu/S)P_v K_S
   +nu DS[Lambda v] P_v s/S^2
   -2nu DD[Lambda v] P_v Lambda v/D^2.                    (17)
```

Since `c=nu D(y+3)/(3S)`, multiplication by `dt/dtau=3/(2nu D)` gives

```text
nabla_tau h
 =-[3/(2D)]P_v Lambda h+(y/2)h+[(y+3)/(2S)]J_v
   -[3/(2 D S)]P_v K_S
   +[3DS[Lambda v]/(2 D S^2)]P_v s
   -[3DD[Lambda v]/D^3]P_v Lambda v.                      (18)
```

There is a shorter intrinsic version.  Put

```text
ell=Lambda v-Dv=P_v Lambda v,       kappa=3/(2D).
```

Then `Z=2Y-ell/D`, and hence

```text
V_tau=(y+3)Y-kappa ell.                                   (19)
```

Define the normalized Hessian--diffusion defect

```text
C_H=A_v[ell]-P_v Lambda h.                                (20)
```

Equations (13) and (19) are exactly equivalent to

```text
boxed:
nabla_tau h+kappa P_v Lambda h
 =(y+3)nabla_Y h-kappa C_H.                               (21)
```

The defect in (20) is not a name for an omitted term.  Equations (4), (7), and (16) expand it as

```text
C_H
 =D h+P_v{K_S/S
           -DS[Lambda v]s/S^2
           +2DD[Lambda v]Lambda v/D^2}.                   (22)
```

Thus the apparent heat term in (21) is accompanied by a defect with the same differential
order.  A proof must estimate the complete right side; retaining only the favorable Laplacian
would be an invalid sign argument.

## Full gradient-energy identities

Metric compatibility applied to (8) gives, in either clock `s=t` or `s=tau`,

```text
(1/2)d||h||_E^2/ds=(h,A_v[V_s])_E,
(1/2)d||g||_E^2/ds=(g,4A_v[V_s]+Q_v[V_s])_E.              (23)
```

Pairing (17) with `h` and using the Riesz identities in (1) gives the expanded physical-time
law

```text
(1/2)d||h||_E^2/dt
 =-nu(h,Lambda h)_E+a||h||_E^2+c(h,J_v)_E
   -(nu/S)(h,K_S)_E
   +nu DS[Lambda v]DS[h]/S^2
   -nu DD[Lambda v]DD[h]/D^2.                             (24)
```

On the smooth mean-zero domain the favorable term is exactly

```text
(h,Lambda h)_E
 =||Lambda^(1/2)h||_E^2
 =||Lambda h||_L2^2.                                      (25)
```

The corresponding nonsingular `tau` identity is

```text
(1/2)d||h||_E^2/dtau
 =-[3/(2D)](h,Lambda h)_E+(y/2)||h||_E^2
   +[(y+3)/(2S)](h,J_v)_E
   -[3/(2 D S)](h,K_S)_E
   +[3DS[Lambda v]/(2 D S^2)]DS[h]
   -[3DD[Lambda v]/(2D^3)]DD[h].                          (26)
```

Equations (24)--(26) display the exact obstruction: the negative Laplacian term is real, but
neither the Euler Hessian term nor the commutator and normalization terms currently have a
scale-uniform absorbable bound.

## The moving `W=span{Y,Z}` split

Let an interval be chosen on which `W(v)=span{Y(v),Z(v)}` has constant rank.  Define

```text
L(alpha,beta)=alpha Y+beta Z,       G=L*L,
p=(B,C)^T=L*h,       alpha=G^dagger p,
h_W=L alpha,         h_perp=h-h_W.                         (27)
```

For a clock `s`, write

```text
(nabla_s L)alpha
 =alpha_1 nabla_(V_s)Y+alpha_2 nabla_(V_s)Z.              (28)
```

Differentiating the orthogonal projection, rather than freezing the frame, gives

```text
boxed:
(1/2)d||h_perp||_E^2/ds
 =(h_perp,A_v[V_s])_E
  -(h_perp,(nabla_s L)alpha)_E.                            (29)
```

The derivatives of `alpha` make no contribution because `h_perp` is orthogonal to `W`.
The second term in (29) is the exact moving-frame rotation.  Omitting it replaces the actual
trajectory by a frozen-state calculation.

Substitution of (18) turns (29) into the explicit `tau`-time absorption frontier.  Since
`q=2Lambda v/D-2v` lies in `W`, tangency and orthogonality give

```text
(h_perp,Lambda v)_E=0,       (h_perp,s)_E=S||h_perp||_E^2.
```

Writing `h=h_perp+h_W` then yields

```text
(1/2)d||h_perp||_E^2/dtau
 =-[3/(2D)]||Lambda^(1/2)h_perp||_E^2
   -[3/(2D)](h_perp,Lambda h_W)_E
   +{y/2+3DS[Lambda v]/(2 D S)}||h_perp||_E^2
   +[(y+3)/(2S)](h_perp,J_v)_E
   -[3/(2 D S)](h_perp,K_S)_E
   -(h_perp,(nabla_tau L)alpha)_E.                        (29a)
```

Thus even the orthogonal energy retains five unclosed effects beside its favorable diffusion:
the `Lambda h_W` cross term, the scalar normalization coefficient, the Euler Hessian packet,
the cubic commutator, and moving-frame rotation.  The commutator is not the only term at the
ultraviolet weight of the dissipation.

For the sharp-quotient gradient let

```text
m=L*g=4p+G(4,-2)^T,       beta=G^dagger m,
g_perp=g-L beta.                                           (30)
```

Because `q=4Y-2Z` belongs to `W`, one has `g_perp=4h_perp`.  Both of the following forms are exact:

```text
(1/2)d||g_perp||_E^2/ds
 =(g_perp,4A_v[V_s]+Q_v[V_s])_E
  -(g_perp,(nabla_s L)beta)_E,                             (31)

(1/2)d||g_perp||_E^2/ds
 =16{(h_perp,A_v[V_s])_E
     -(h_perp,(nabla_s L)alpha)_E}.                        (32)
```

Equations (29)--(32) apply with `V_t` or `V_tau`.  A positive Gram determinant controls the
instantaneous coordinates, but these identities show that it does not control rotation of the
observed subspace.

## Translation quotient and its connection term

Translations act isometrically on the normalized sphere and leave `S`, `D`, `H`, and `Theta`
invariant.  On an interval where the translation-orbit tangent space

```text
T(v)=span{partial_1 v,partial_2 v,partial_3 v}
```

has constant rank, let `Pi_v` be its orthogonal projector and `R_v=I-Pi_v`.  The gradients `h`,
`q`, and `g` are horizontal.  Restrict further to an interval on which the quotient endpoint
frame below has constant rank.  Define

```text
F_1=Y,       F_2=Z,       e_i=R_v F_i,
L_Q(alpha)=sum_i alpha_i e_i,       G_Q=L_Q*L_Q.           (33)
```

The quotient connection on horizontal fields is

```text
D_s^Q xi=R_v nabla_(V_s)xi.                               (34)
```

Differentiating `e_i=R_vF_i` yields the full connection formula

```text
D_s^Q e_i
 =R_v nabla_(V_s)F_i
  -R_v(nabla_(V_s)Pi_v)Pi_vF_i.                           (35)
```

The second term is forced by motion of the translation orbit.  It vanishes only under an
additional horizontality or symmetry condition; it cannot silently be dropped.

Because `h` is horizontal,

```text
(h,e_1)_E=B,       (h,e_2)_E=C.                           (36)
```

Let `alpha_Q=G_Q^dagger(B,C)^T`, `h_Qperp=h-L_Q alpha_Q`.  The exact quotient form of (29) is

```text
(1/2)d||h_Qperp||_E^2/ds
 =(h_Qperp,R_v A_v[V_s])_E
  -sum_i alpha_(Q,i)(h_Qperp,D_s^Q e_i)_E.                (37)
```

Expanding (35) separates the two connection effects:

```text
(1/2)d||h_Qperp||_E^2/ds
 =(h_Qperp,R_v A_v[V_s])_E
  -sum_i alpha_(Q,i)(h_Qperp,R_v nabla_(V_s)F_i)_E
  +sum_i alpha_(Q,i)
       (h_Qperp,R_v(nabla_(V_s)Pi_v)Pi_vF_i)_E.           (38)
```

The second line is endpoint-frame rotation and the third is the translation-quotient projector
connection.  The analogous `g_Qperp` formula follows from (31), and
`g_Qperp=4h_Qperp` because the horizontal part of `q` is `4e_1-2e_2`.

## Exact dilation covariance

For an integer `n>=1`, define the periodic dilation

```text
U_n v(x)=n^(-1)v(nx).                                      (39)
```

It is an isometry for the enstrophy metric.  Fourier support arithmetic and homogeneity give

```text
S(U_n v)=S(v),                  D(U_n v)=n^2D(v),
s(U_n v)=U_n s(v),              h(U_n v)=U_n h(v),
q(U_n v)=U_n q(v),              g(U_n v)=U_n g(v),
Y(U_n v)=U_nY(v),               Z(U_n v)=U_nZ(v),          (40)

A_(U_n v)[U_n xi]=U_n A_v[xi],
K_S(U_n v)=n^2U_nK_S(v).                                  (41)
```

Equation (41) is asserted for scaled smooth directions; the Fourier-generated Riesz
representatives lie on the scaled sublattice.  If the ray coordinate `y` is held fixed at the
same viscosity, then `c_n=n^2c`.  Consequently

```text
V_(tau,n)=U_nV_tau,       nabla_tau h_n=U_n nabla_tau h,
V_(t,n)=n^2U_nV_t,       nabla_t h_n=n^2U_n nabla_t h.    (42)
```

Translation spans, their projectors, and the quotient frame map covariantly under `U_n` after
irrelevant rescaling of the generators `partial_j(U_nv)`.  Hence every `tau`-time term in
(37)--(38) is dilation invariant.  In particular,

```text
[1/D(U_nv)]P Lambda h(U_nv)=U_n[(1/D)P Lambda h],
[1/(D(U_nv)S)]P K_S(U_nv)=U_n[(1/(DS))P K_S].             (43)
```

The favorable diffusion and the cubic commutator therefore have exactly the same ultraviolet
weight.  Dilation alone cannot absorb the second by the first.

## Exact first-jet no-go isolating `D^2S`

Work algebraically in `R^4` with its Euclidean inner product and unit sphere.  Put `v=e_0` and

```text
Lambda=[[ 1, 2,-1,0],
        [ 2, 8, 0,0],
        [-1, 0, 4,0],
        [ 0, 0, 0,1]].                                    (44)
```

This matrix is positive definite by the completed-square identity in the earlier
two-direction proof.  Fix a nonzero rational `R`.  For an arbitrary rational `M`, define the
homogeneous quadratic map

```text
N_(R,M)(x)
 =(x_0^2+x_0x_1-(3/2)x_0x_2+R x_0x_3+M x_2x_3,
   2x_0^2,0,0),                                           (45)

S_(R,M)(x)=(x,N_(R,M)(x))
 =x_0^3+3x_0^2x_1-(3/2)x_0^2x_2
   +R x_0^2x_3+M x_0x_2x_3.                              (46)
```

At `e_0`, the `M` perturbation in (45) and its first derivative both vanish.  Thus
`N_(R,M)(e_0)`, `DN_(R,M)(e_0)`, `S_(R,M)(e_0)`, and `DS_(R,M)(e_0)` are all independent of `M`
when `R` is fixed.  Direct calculation gives

```text
S=D=1,       N=e_0+2e_1,       Lambda v=e_0+2e_1-e_2,
Y=e_1,       Z=e_2,
h=-e_1+e_2/2+R e_3,       q=4e_1-2e_2,       g=4R e_3,
B=-1,        C=1/2.                                       (47)
```

At the threshold `y=0`,

```text
V_tau=3e_2/2.                                              (48)
```

Because the value and first derivative of `N_(R,M)` are fixed at the base point, not only the
statewise frame but also its moving first jet

```text
nabla_(V_tau)Y=(9/4)e_1-(3/4)e_2,
nabla_(V_tau)Z=-(3/2)e_1-3e_2                              (49)
```

is independent of `M`.  Every state value in (47)--(49), including the first scalar material
derivative `H_tau=(h,V_tau)=3/4`, is therefore identical across the family.  Derivatives of
`B,C` and second frame jets are not claimed to be fixed; they already contain the missing second
jet.

The first varying jet is the second differential of the cubic stretching.  Among the quantities
entering the first gradient-evolution law, all `M` dependence is through `D^2S`.  Higher jets and
the global quadratic map also vary, but they do not enter that law.  The Hessian at the base
point is

```text
Hess S_(R,M)(e_0)
 =[[ 6,6,-3,2R],
   [ 6,0, 0,0],
   [-3,0, 0,M],
   [2R,0, M,0]].                                          (50)
```

Equations (15)--(16) and (50) give

```text
K_S=(21/2,-24,6,R-M),                                     (51)

A_v[V_tau]
 =(0,-21/4,-87/8,9R/4+3M/2).                             (52)
```

Moreover `J_v`, `DS[Lambda v]`, `DD[Lambda v]`, `s`, and the moving frame jet are all fixed.
In the expanded equation (18), the complete `M` dependence is exactly

```text
-[3/(2 D S)]P_v K_S=+(3M/2)e_3.                           (53)
```

Here `W=span{e_1,e_2}`, `h_perp=R e_3`, and the frame-rotation term in (29) has zero pairing with
`h_perp`.  Therefore the exact orthogonal energy law itself varies with `M`:

```text
(1/2)d||h_perp||^2/dtau
 =R(9R/4+3M/2).                                           (54)
```

Thus the value and first derivative of the quadratic vector field at the base state, both
endpoint directions, their moving first frame jet, and the first scalar observations do not
determine either the moving shape gradient or its orthogonal energy derivative.  The missing
datum is precisely `D^2S`, equivalently the commutator component in (51).

The family (44)--(46) is an algebraic no-go, not a Navier--Stokes counterexample.  It proves that
first-jet and frame identities alone cannot close (21), (29), or (38).  A successful PDE argument
must use a specifically incompressible estimate for `K_S` and the other terms, with constants
uniform under (39); no such estimate is proved here.
