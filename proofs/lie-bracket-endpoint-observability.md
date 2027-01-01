# Lie-bracket endpoint observability and the first hidden commutator direction

## Scope

This note gives an exact statewise extension of the two scalar endpoint observations

```text
B=dH(Y),       C=dH(Z),       H=log(S/D).
```

Exactness of `dH` converts antisymmetrized directional derivatives of `B` and `C` into the
evaluation of `dH` on the Lie bracket `[Y,Z]`.  For the normalized Navier--Stokes endpoint
fields, the component of this bracket outside `span{Y,Z}` is exactly the normal part of an
Euler--Laplacian commutator.  Iterating the identity gives a finite-dimensional, statewise
Lie-flag reconstruction theorem.

This is not a trajectory observability theorem.  One unforced Navier--Stokes trajectory follows
only `V_tau=yY+3Z/2`; it does not provide independent `Y` and `Z` derivatives at the same state.
No cutoff-uniform bracket rank, frame lower bound, tame infinite-dimensional estimate, or
continuation inequality is proved here.  Nothing in this note proves global regularity,
finite-time blowup, or the Clay Millennium problem.

All Navier--Stokes identities are asserted for smooth real mean-zero divergence-free periodic
fields with `S>0`, on a constant-rank stratum of both the displayed endpoint frame and the
translation orbit.  The exact certificates use finite Hermitian Fourier fields, where all
derivatives are finite-dimensional.

## Exactness removes the antisymmetric Hessian

Let `M` be a finite-dimensional Riemannian manifold, `H` a smooth scalar, and `X,U` smooth vector
fields.  Write

```text
b_X=dH(X).
```

With the bracket convention

```text
[X,U]=nabla_X U-nabla_U X=DU[X]-DX[U],
```

the scalar chain rule and symmetry of the Hessian give

```text
X(b_U)-U(b_X)
 =Hess H(X,U)+dH(nabla_X U)
  -Hess H(U,X)-dH(nabla_U X)
 =dH([X,U]).                                               (1)
```

In particular,

```text
boxed: Y(C)-Z(B)=dH([Y,Z]).                                (2)
```

This cancellation is unavailable to a single symmetric second derivative.  It works because
`h=grad H` is an exact one-form and the two directional derivatives are antisymmetrized.

Equation (1) is recursive.  If a Lie word `X_I` has already been generated from `Y,Z`, then

```text
b_[X,X_I]=X(b_X_I)-X_I(b_X),       X in {Y,Z}.             (3)
```

Thus the evaluation of `dH` on every finite Lie word is a statewise derivative of earlier scalar
observations.  This statement does not say that those independent derivatives are present in the
time series of one deterministic trajectory.

## Two-amplitude polarization by actual local solutions

At a fixed smooth normalized shape `v` with `S>0`, every `y_i>-3` determines the positive
physical amplitude

```text
c_i=nu D(y_i+3)/(3S).
```

The initial datum `u_i(0)=c_i v` has an actual local smooth Navier--Stokes solution.  Its
normalized shape velocity in palinstrophy time is

```text
V_tau^(i)=y_iY+3Z/2.
```

Therefore, for any smooth scalar observable `f` defined near `v`, its two initial rates satisfy

```text
r_i=f_tau^(i)=y_iY(f)+(3/2)Z(f).
```

If `y_1!=y_2`, exact polarization gives

```text
Y(f)=(r_1-r_2)/(y_1-y_2),
Z(f)=(2/3)(y_1r_2-y_2r_1)/(y_1-y_2).                     (3a)
```

The convenient pair `y_0=0`, `y_1=1` reduces this to

```text
Y(f)=f_tau^(1)-f_tau^(0),       Z(f)=(2/3)f_tau^(0).
```

Taking `f=B,C` in (2) produces the directly checkable formula

```text
dH([Y,Z])=
 C_tau^(1)-C_tau^(0)-(2/3)B_tau^(0).                     (3b)
```

This is an initial-rate theorem for two genuine auxiliary solutions, not a fictitious independent
control at one solution.  If the common-state two-amplitude oracle is available throughout a
neighborhood, it reconstructs the derivations `Y(f)` and `Z(f)` for every already known smooth
scalar `f`.  Reapplying it to the reconstructed scalar fields and antisymmetrizing recursively
generates the action of every finite Lie word.  A single target trajectory supplies only one
combination `yY+3Z/2` at each visited state.  It neither supplies the neighborhood restart oracle
nor transfers bounds from the auxiliary solutions to the target trajectory.

## Finite Lie-flag reconstruction

Let `P_v xi=xi-(v,xi)_E v` be the sphere-tangent projector.  The translation orbit map, its
Gram matrix, and the horizontal tangent projector are

```text
T_v a=sum_(j=1)^3 a_j partial_jv,       Gamma_v=T_v^*T_v,
R_v=P_v-T_v Gamma_v^(-1)T_v^*.                         (3c)
```

These formulas apply on a constant-orbit-rank stratum with `det Gamma_v>0`.  They are executable
on Fourier fields because

```text
(partial_jv)_hat(k)=i k_j v_hat(k).
```

Translation equivariance makes every ambient Hall word `X_I` descend to the quotient.  Its
horizontal representative is `F_I=R_vX_I`; horizontal projection is performed before every
Gram matrix or residual projection below.  Choose a finite collection `F_1,...,F_m` and define

```text
L a=sum_i a_i F_i,       G=L*L,       b_i=dH(F_i).         (4)
```

The Moore--Penrose projection formulas are

```text
P_F h=L G^dagger b,
||P_F h||^2=b^T G^dagger b.                               (5)
```

They are basis independent.  The translation-invariant gradient `h` is horizontal.  If the
selected flag spans the horizontal tangent space, (5)
reconstructs `h` exactly.  More quantitatively, if its frame operator satisfies

```text
L L* >= mu I,       mu>0,
```

then

```text
||h||^2 <= mu^(-1)||b||^2.                                (6)
```

Equations (3)--(6) are a complete finite-dimensional statewise observability theorem.  Applying
them along increasing Galerkin cutoffs would require a cutoff-independent positive `mu`, control
of the bracket observations, and a treatment of rank-changing strata.  None follows from the
algebraic projection formula.

## The first Navier--Stokes bracket

On the unit enstrophy sphere, set

```text
p=N(v)-S v,       ell=Lambda v-Dv,
Y=p/(2S),         Z=p/S-ell/D=2Y-ell/D,                   (7)
```

where

```text
S=(v,N(v))_E,       D=(v,Lambda v)_E,       Lambda=-Delta.
```

Put `Y_bar=R_vY`, `Z_bar=R_vZ`, let `P_Wbar` be the enstrophy-orthogonal projection onto
`W_bar=span{Y_bar,Z_bar}`, and define the ambient-to-quotient-normal projector

```text
Q_v=R_v-P_Wbar.
```

Thus `Q_v` first removes the sphere radial and translation-orbit components and then removes the
horizontal endpoint plane.  In particular, it is defined on the raw ambient field appearing
below.  Differentiating (7), using the quadratic identity `DN_v[v]=2N(v)`, and discarding only
terms annihilated by `Q_v` gives

```text
Q_v[Y,ell]
 =[1/(2S)] Q_v{Lambda N(v)-DN_v[Lambda v]},

boxed:
Q_v[Y,Z]
 =[1/(2 S D)] Q_v{DN_v[Lambda v]-Lambda N(v)}.            (8)
```

The terms omitted between the full bracket and the last expression are annihilated by `Q_v`;
they may be radial, translation-vertical, or in `W_bar`.  Equation (8) is an exact
quotient-projected equality, not a principal-symbol approximation.  It identifies the first new
horizontal-normal direction as the Euler--Laplacian commutator seen through the moving endpoint
plane.

If `nabla^q_XU=R_vnabla_XU` is the quotient connection and
`II_X U=Q_v(nabla^q_X U)` is the second fundamental form of `W_bar`, then the same identity is

```text
Q_v[Y,Z]=II_(Y_bar) Z_bar-II_(Z_bar) Y_bar.              (9)
```

Consequently (2) observes `dH` paired with the antisymmetric normal-curvature vector.  It does not
observe the self and symmetric curvature components that occur in the moving normal-energy
equation.

Successive brackets contain increasing powers of `Lambda`, so an infinite-dimensional version
requires a tame Sobolev or Gevrey scale rather than the bare enstrophy sphere.

## Why frame gauges and scalar block weights do not close the estimate

Work in the horizontal quotient bundle.  Write `P=P_Wbar`, `Q=R_v-P`, `z=Ph`, and `w=Qh`.
Differentiation of `P^2=P` shows that `nabla^qP` is off-diagonal, and the quotient normal
connection gives

```text
nabla_V^perp w=Q nabla_V^q h-II_V z,

(1/2)V||w||^2=(w,nabla_V^q h)-(w,II_V z).                (10)
```

Gram whitening or parallel transport can remove the skew connection inside `W`, but it cannot
change `P`, `II`, or the last pairing in (10).  Changing to another metric normal connection adds
only a skew normal endomorphism, whose pairing with `w` is zero.

The natural block-weighted family

```text
E_gamma=(1/2)||w||^2+(gamma/2)||z||^2
```

satisfies

```text
V E_gamma
 =(w+gamma z,nabla_V^q h)+(gamma-1)(w,II_V z).           (11)
```

Frame curvature cancels only for `gamma=1`, which recovers the already obstructed full-gradient
energy.  With a frozen projector, the Laplacian cross term cancels only for `gamma=-1`, when the
quadratic form is indefinite.  Therefore no positive scalar block weight simultaneously removes
both sources.  This does not exclude an operator-valued, nonlocal, or history-dependent energy.

## Two exact Fourier evaluations

Apply (2), (5), and (8) to the two four-representative rank-three Hermitian states from the exact
moving-gradient commutator certificate.  The translation generators are evaluated by multiplying
each Fourier coefficient by `i k_j`.  Their exact Gram matrices are

```text
Gamma_-=
 [[2/9,  1/18, 0],
  [1/18, 1/3,  0],
  [0,    0,    1/2]],       det Gamma_-=23/648>0,

Gamma_+=
 [[49/50, 23/25, 18/25],
  [23/25, 47/50, 18/25],
  [18/25, 18/25, 18/25]],  det Gamma_+=387/31250>0.       (12)
```

Both translation orbits therefore have rank three, and positivity persists on a neighborhood of
each state.  Apply `R_v` to `Y`, `Z`, and `[Y,Z]` before forming the quotient endpoint flag.  For
the adverse state,

```text
det Gram(Y_bar,Z_bar)=698112/8303,
||P_(span{Y_bar,Z_bar})^perp h||_E^2=983127/2020.
```

Let `W_bar_perp` be the horizontal representative of `[Y,Z]` after Gram--Schmidt removal of
`Y_bar,Z_bar`.  Then

```text
||W_bar_perp||_E^2=75907611/145844,
(h,W_bar_perp)_E=-1312065/7676,

||P_(span{Y_bar,Z_bar,R_v[Y,Z]})^perp h||_E^2
 =672485526/1561885>0.                                   (13)
```

For the opposite state the corresponding exact quotient values are

```text
det Gram(Y_bar,Z_bar)=22026225/83248,
||P_(span{Y_bar,Z_bar})^perp h||_E^2
 =750826777685/71364969,

||W_bar_perp||_E^2=36685406515625/8635161249,
(h,W_bar_perp)_E=-2651195077625/785014659,

||P_(span{Y_bar,Z_bar,R_v[Y,Z]})^perp h||_E^2
 =165584839365644/21130794153>0.                         (13a)
```

Thus the first horizontally projected bracket is genuinely new at both quotient states and
detects part of the previously hidden gradient, but the rank-three quotient flag is not complete.

## Exact Lie flags through bracket depth three

Use the sign convention from (1) and define the Hall-type words

```text
W=[Y,Z],
U=[Y,W],       V=[Z,W],
A=[Y,U],       F=[Z,U]=[Y,V],       C_3=[Z,V].           (14)
```

The equality defining `F` is the Jacobi identity: since `W=[Y,Z]`, the remaining Jacobi term is
`[W,W]=0`.  The regression verifies both constructions of `F` fieldwise.

The certificate constructs these fields rather than storing their Fourier coefficients.  A
recursive exact dual number `(a,a_dot)` implements the rational chain rule.  Lifting every
Fourier coefficient of `v` to `(v,xi)` and extracting the dual component gives `DX(v)[xi]`.
Because the scalar entries of one dual number may themselves be dual numbers, the same operation
recursively reconstructs all words in (14) with complete `Fraction` arithmetic.

No Fourier box is imposed.  Give `Y,Z` bracket depth zero, so `W=[Y,Z]` has bracket depth one.  If
`K=-K` is the original signed support, a Hall word of bracket depth `m` has support inside

```text
K union (K+K) union ... union ((m+2)K).
```

This follows inductively because `N` is quadratic, `DN` adds one copy of `K`, `Lambda` preserves
support, and every normalization factor is scalar.  Thus depth-one `W` uses the full first
endpoint jet, `U,V` use the full second jet, and `A,F,C_3` use the full third jet.  The recursive
convolution enumerates every generated mode.  The exact signed support counts are

```text
                         W       U,V       A,F,C_3
adverse witness          26      70,70     136,136,136
opposite witness         26      78,78     142,142,142.
```

Every word in the following flags is horizontally projected by `R_v`.  In the order

```text
Y_bar, Z_bar, W_bar, U_bar, V_bar, A_bar, F_bar, (C_3)_bar,
```

complete exact Gram--Schmidt gives the adverse-state pivots

```text
165919/92,
2792448/59896759,
75907611/145844,
7189358472850176/112768097,
5699901580194240/6886673931851,
388972120196140755298992/108896026523,
10726015495386338332010975526912/53653782955766883617123,
0.                                                       (15)
```

The opposite-state pivots are

```text
812457/172,
7342075/131076396,
36685406515625/8635161249,
39016810613534852734375/207102913493553,
29730734722189834033203125/13161487661401277465487,
56175036998007355395992974658776077452433593750
 /3887056466186529355892672965237773,
211648842940129815741451591083314796152356476157226562500
 /221708551340103795697005567617032959777299839779,
170114153952809851354916070445611762889302211987431640625000
 /55979561233016717666704735323788711848864324162922560173. (16)
```

Each nonzero pivot multiplies the preceding quotient Gram determinant.  Therefore the quotient
ranks at maximum bracket depths zero, one, two, and three are exactly

```text
adverse state:  2,3,5,7,
opposite state: 2,3,5,8.                                  (17)
```

In particular, the full adverse depth-three Gram determinant is zero, while its first seven
pivots are positive; its rank is exactly seven.  All eight opposite-state pivots are positive.
The exact squared residuals after projecting `h` onto each quotient flag are

```text
maximum bracket depth       0                         1
adverse             983127/2020             672485526/1561885
opposite    750826777685/71364969   165584839365644/21130794153

maximum bracket depth       2                         3
adverse       405522520098/1508255215
              1692078098939498388009/6336758608753133545
opposite      204474487556728770493492/27399845119970151045
              113372716564268942864464400584482706268594417501861856
              /17419689364767728778743405613630644519864546507513.
                                                               (18)
```

Every entry in (18) is strictly positive.  The quotient Lie flag therefore detects successively
more of `h` but remains incomplete at both actual PDE states through bracket depth three.  These
two evaluations neither prove eventual failure nor eventual closure of the infinite flag.  No
bracket of depth four is claimed here.

Integer critical dilation `U_n v=n^(-1)v(nx)` transports `Y`, `Z`, every iterated bracket, and
`h` by the same enstrophy isometry.  Moreover

```text
partial_j(U_n v)=n U_n(partial_jv),
```

so the translation subspace and horizontal projector are transported covariantly.  Hence all
quotient Lie-word Gram entries, observations, ranks, and residual norms in (13)--(18) are
invariant.  Equivariance of two vector fields implies equivariance of their bracket by the chain
rule, and induction handles every word.  Fixed-depth quotient incompleteness therefore persists
at arbitrarily high Fourier frequency.

## Exact warning against first-bracket closure

The repaired homogeneous `S^3` counterfamily from the moving-gradient certificate has, at its
base point,

```text
Y=e_1,       Z=e_2,       h_perp=R e_3,
[Y,Z]=-(15/2)e_1-(7/2)e_2 in W,
dH([Y,Z])=23/4.                                           (19)
```

The bracket and its observation are independent of the arbitrary nonzero residual `R` and the
varying cubic-Hessian parameter `M`.  Hence exactness alone does not force the first bracket to
recover `h_perp`.  This is an algebraic warning, not a Navier--Stokes counterexample; the two
Fourier states above show only that the actual PDE bracket is nontrivial and still incomplete.

## Remaining theorem target

The route left open by this certificate is sharply defined:

1. prove that a quotient Lie flag generated by `Y,Z` spans the relevant tangent directions on
   every dangerous state, or identify an invariant exceptional set;
2. prove a Galerkin-cutoff-uniform lower frame bound;
3. control the recursively generated bracket observations along the one available deterministic
   trajectory, despite the lack of independent `Y` and `Z` controls;
4. close derivative loss, rank changes, and the infinite-dimensional limit;
5. combine the result with the exact enstrophy and kinetic-energy budgets to obtain a continuation
   criterion for every smooth datum.

Until all five steps are proved, Lie-bracket observability is a statewise structural advance and
a new research direction, not a solution of three-dimensional Navier--Stokes regularity.
