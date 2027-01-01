# Two-direction splitting of the sharp-quotient residual

## Scope and domain

This note identifies exactly what the two shape--ray scalars

```text
B=DH(v)[Y(v)],       C=DH(v)[Z(v)]
```

observe about the full sharp-quotient residual.  They determine its projection onto
`span{Y,Z}`, including the degenerate case through a Moore--Penrose pseudoinverse, but they do not
control the orthogonal component.  A finite-dimensional algebraic model shows that even a
perfectly conditioned two-direction Gram matrix can coexist with an arbitrarily large invisible
residual.

All differential identities below are asserted at a smooth normalized shape where `S>0`, `D>0`,
and the displayed differentials extend continuously to the enstrophy dual.  Equivalently, one may
work first on a stronger Sobolev manifold on which the functionals are smooth and then assume the
required enstrophy-dual extensions.  The functional `D` is not continuous on the bare `H1`-type
enstrophy sphere, so no global `C1` claim on that sphere is made.

The countermodel is algebraic.  Its quadratic map is not the incompressible Navier--Stokes
nonlinearity, and its curves are not asserted to be Navier--Stokes trajectories.  Nothing here
proves a continuation theorem or a Clay Millennium claim.

## Exact tangent-gradient identities

Let

```text
(v,v)_E=1,
S=(v,N(v))_E>0,       D=(v,Lambda v)_E>0,

H=log(S/D),
Y=N(v)/(2S)-v/2,
Z=N(v)/S-Lambda v/D.                                      (1)
```

Both `Y` and `Z` are tangent to the normalized enstrophy sphere.  For every smooth tangent
variation `xi`, self-adjointness of `Lambda` gives

```text
D log D(v)[xi]=2(xi,Lambda v)_E/D.                         (2)
```

The ambient enstrophy gradient in (2) is `2 Lambda v/D`.  Its inner product with `v` is `2`, so
tangent projection yields

```text
grad_E^T log D=2 Lambda v/D-2v.                            (3)
```

The definitions in (1) give, without any dynamical assumption,

```text
4Y-2Z
=2N/S-2v-2N/S+2Lambda v/D
=2Lambda v/D-2v.
```

Therefore

```text
boxed:  grad_E^T log D=4Y-2Z.                              (4)
```

On the normalized sphere, the fixed-ray sharp quotient has

```text
f=log Theta=constant+4log S-3log D
                 =constant+4H+log D.                       (5)
```

Combining (4)--(5) proves the second exact identity

```text
boxed:  grad_E^T f=4 grad_E^T H+4Y-2Z.                     (6)
```

These are statewise differential identities.  They do not assert that either gradient has a
uniform enstrophy-dual norm along an ultraviolet sequence.

## Exact Gram and orthogonal decomposition

Put

```text
h=grad_E^T H,       g=grad_E^T f,
W=span{Y,Z},        q=4Y-2Z.                               (7)
```

Let `L:R^2 -> W` be the synthesis map

```text
L(alpha,beta)=alpha Y+beta Z
```

and let

```text
G=L*L=[[a,b],[b,c]],
a=||Y||_E^2,       b=(Y,Z)_E,       c=||Z||_E^2.           (8)
```

The two endpoint scalars are exactly the analysis coordinates of `h`:

```text
p=L*h=(B,C)^T.                                              (9)
```

Here and below `L*` denotes the Hilbert adjoint, while `G^dagger` denotes the Moore--Penrose
pseudoinverse.  Since `p` lies in the range of `G`, the orthogonal projection is

```text
P_W h=L G^dagger p.                                        (10)
```

Let `s=(4,-2)^T`, so that `q=Ls`.  Equation (6) gives

```text
m=L*g=4p+Gs
  =(4B+4a-2b, 4C+4b-2c)^T,                                (11)

P_W g=L G^dagger m.                                        (12)
```

Because `q` lies in `W`, the unobserved components obey

```text
P_(W perp)g=4P_(W perp)h.                                  (13)
```

Equations (10)--(13) give the exact norm decompositions

```text
||h||_E^2=p^T G^dagger p+||P_(W perp)h||_E^2,

boxed:
||g||_E^2=m^T G^dagger m+16||P_(W perp)h||_E^2.            (14)
```

This includes dependent or vanishing directions.  If `Y,Z` are independent, put

```text
Delta=ac-b^2>0.
```

Then (10) becomes the explicit formula

```text
P_W h=[(cB-bC)/Delta]Y+[(aC-bB)/Delta]Z,                   (15)
```

and `G^dagger=G^(-1)=Delta^(-1)[[c,-b],[-b,a]]` in (12)--(14).

Thus `B` and `C` observe precisely the component of `grad_E^T H` in `W`.  Equivalently, after the
known correction in (11), they observe precisely the component of the sharp-quotient residual in
`W`.  Along the autonomous shape--ray trajectory,

```text
v_sigma=Y+[3/(2(4x-3))]Z,

DH[v_sigma]=B+[3/(2(4x-3))]C.                              (16)
```

This explains why `B` is the Euler-endpoint logarithmic rate and `C` is the threshold crossing
scalar.  Neither scalar tests `P_(W perp)h`.

The Gram data always give the rigorous lower bound

```text
||grad_E^T f||_E^2 >=m^T G^dagger m.                       (17)
```

They give equality, and hence full observability, if one additionally knows `h in W`, equivalently
`g in W`.  A quantitative alignment estimate for the orthogonal component would also suffice.
Without such an assumption, a positive Gram determinant or a uniform lower eigenvalue for `G`
controls only the observed projection.  It gives no upper bound for the full residual.

## An exact algebraic countermodel on `S^3`

Work in `R^4` with its standard inner product and unit sphere.  Let

```text
v=e_0
```

and define the self-adjoint operator

```text
Lambda = [[ 1, 2,-1,0],
          [ 2, 8, 0,0],
          [-1, 0, 4,0],
          [ 0, 0, 0,1]].                                  (18)
```

It is strictly positive definite.  Indeed, for `x=(x_0,x_1,x_2,x_3)`,

```text
x^T Lambda x
=8(x_1+x_0/4)^2+4(x_2-x_0/4)^2+x_0^2/4+x_3^2.             (19)
```

For an arbitrary real parameter `M`, define the homogeneous quadratic map

```text
N_M(x)
 =(x_0^2+x_0x_1-(3/2)x_0x_2+M x_0x_3,
   2x_0^2,
   0,
   0),                                                     (20)

S_M(x)=(x,N_M(x)),       D(x)=(x,Lambda x).                (21)
```

At `v=e_0`,

```text
N_M(v)=e_0+2e_1,       Lambda v=e_0+2e_1-e_2,
S_M(v)=D(v)=1,

Y=e_1,       Z=e_2,       G=I_2.                           (22)
```

For a tangent vector `xi=xi_1e_1+xi_2e_2+xi_3e_3`, direct differentiation gives

```text
DS_M(v)[xi]=3xi_1-(3/2)xi_2+M xi_3,
DD(v)[xi]=4xi_1-2xi_2.                                     (23)
```

Consequently the exact tangent gradients are

```text
grad^T log S_M=3e_1-(3/2)e_2+M e_3,
grad^T log D=4e_1-2e_2,

h=grad^T H=-e_1+(1/2)e_2+M e_3.                            (24)
```

The two observations and the full residual are therefore

```text
B=-1,       C=1/2,

Df[Y]=4B+4=0,       Df[Z]=4C-2=0,

g=grad^T f=4M e_3,       ||g||=4|M|.                       (25)
```

The directions are orthonormal and their Gram determinant is exactly one, while the observed
residual projection vanishes and the orthogonal residual is arbitrarily large.  Hence no function
of `B`, `C`, and the two-direction Gram matrix can upper-bound the full residual.

The map `N_M` in (20) is only an algebraic homogeneous quadratic model.  It is not an
incompressible Navier--Stokes nonlinearity, does not satisfy the PDE's additional cancellation
identities, and does not define a Navier--Stokes trajectory.  The model proves only that the
gradient identities and Gram data, by themselves, do not imply the missing coercivity.  A PDE
proof would have to supply precisely the additional alignment or orthogonal-control estimate that
(14) exposes.
