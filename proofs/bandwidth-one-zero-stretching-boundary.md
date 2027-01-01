# The exact zero-stretching component and its bandwidth-one tangent cone

## Scope

This note classifies the complete second-order Lyapunov--Schmidt tangent cone at one
zero-stretching face--axis field. The calculation is exact over
`Q(sqrt(2),sqrt(3))`. It proves the rank and kernel of the outer linearization, derives a
minimal set of quadratic compatibility equations, proves that their real zero set is the union
of five linear cones, and factors the first cubic stretching coefficient on every cone. It then
identifies exact two-mode and rank-three outer-system zero-stretching components, continues the
two cubic-degenerate cones through declared canonical quartic lifts, and classifies the localized
compatibility ideals on the two genuine canonical order-five branches through order nine.

Three displayed quadratic optimizations are deliberately narrower: each minimizes the leading
outer residual over the higher-order corrections above one fixed tangent vector. They are fixed-
fiber certificates, **not global projective infima** over their cones. Likewise, the order-five
factor below belongs to one selected canonical lift. The later saturation theorem localizes away
from its `A=0` tangent overlap and retains every remaining kernel coordinate through the stated
finite order.
Nothing here proves a neighborhood residual gap, excludes every bandwidth-one stationary shape,
addresses arbitrary Fourier support, proves convergence of a formal curve, constructs a
Navier--Stokes stationary shape, proves regularity or blowup, or solves the Clay Millennium
problem.

## Fourier and coordinate conventions

Let `V=(2 pi)^3`. Positive Fourier representatives are selected by requiring the first nonzero
coordinate to be positive. For a representative `k`, choose the coordinate vector `e_j` for which
`|k_j|` is least, breaking ties by the least index, and put

```text
b_1(k)=e_j cross k,                 b_2(k)=k cross b_1(k).
```

The four real coordinates at `k` multiply `b_1`, `i b_1`, `b_2`, and `i b_2` in the positive
Fourier coefficient; the negative coefficient is its conjugate. In this convention the base is

```text
p(x)=V^(-1/2) (sqrt(3) cos(y+z), 2^(-1/2) cos x, 2^(-1/2) cos x).       (1)
```

Equivalently, its only positive coefficients are

```text
p_hat(0,1,1)=(sqrt(3)/2,0,0),      modal energy 3/4,
p_hat(1,0,0)=(0,1,1)/(2sqrt(2)),   modal energy 1/4.                    (2)
```

Thus `K(p)=1`. Direct substitution already shows that the two active pairs do not form a
stretching triad, so `S(p)=0`.

## Independently derived exact oracle

The focused test does not import a coefficient table or any reconnaissance artifact. It builds
all 13 positive bandwidth-one representatives and all 62 positive bandwidth-two representatives,
adds their Hermitian conjugates, and contracts the integer transverse vectors directly. For
signed records `a,b,c`, it uses

```text
T(a,b,c)=<curl u_a, curl(u_b cross curl u_c)>,
```

when the signed wave vectors close and zero otherwise. Summing the three positions of a variation
and symmetrizing the two active inputs produces 248 exact quadratic matrices: 52 inner and 196
outer. Their 6,432 nonzero entries are rational integers before the field amplitudes are inserted.

The oracle represents `Q(sqrt(2),sqrt(3))` in the basis

```text
1, sqrt(2), sqrt(3), sqrt(6)
```

with four `Fraction` coefficients. Gaussian integer arithmetic is used for the complex Fourier
vectors. Hence every zero, rank, factorization, and KKT residual below is an equality in an exact
field, not a floating-point tolerance. Rebuilding the convolution gives

```text
K(p)=1,       S(p)=0,       D S_tilde(p)=0 in all 248 real coordinates. (3)
```

The last identity includes all 196 absent bandwidth-two directions.

## Outer linearization and its full kernel

Let `q` be the vector of 196 outer first variations and

```text
B=D q(p): R^52 -> R^196.
```

Exact row reduction gives

```text
rank B=38,                         dim ker B=14.                         (4)
```

The following list is a complete basis of the kernel; a mode followed by coordinate indices means
the corresponding real quadratures in the convention above:

```text
(0,1,-1): 2,3                     two coordinates
(0,1, 1): 0,1,2,3                four coordinates
(1,-1,-1): 2,3                   two coordinates
(1,0, 0): 0,1,2,3                four coordinates
(1,1, 1): 2,3                    two coordinates.                      (5)
```

All 14 displayed columns of `B` are zero. The complementary 38 columns have exact rank 38, which
proves completeness. The oracle also contracts the stretching Hessian against every pair of
these basis vectors and obtains

```text
D^2 S(p)[h_1,h_2]=0              for all h_1,h_2 in ker B.             (6)
```

For `u=p+epsilon h`, equations (3)--(6) imply

```text
S(u)=epsilon^3 S(h),       q(u)=epsilon B h+epsilon^2 q(h).
```

For a curve `p+epsilon h+epsilon^2 j+epsilon^3 r+...`, finite leading quotient requires

```text
<p,h>=0,       B h=0,       q(h)+B j=0.                                (7)
```

## Exact second-order compatibility ideal

After imposing the energy tangent in (7), use the following 13 independent kernel coordinates:

```text
x0 =(0,1,-1):2      x1 =(0,1,-1):3
x2 =(0,1, 1):0      x3 =(0,1, 1):1      x4 =(0,1,1):3
x5 =(1,-1,-1):2     x6 =(1,-1,-1):3
x7 =(1,0,0):0       x8 =(1,0,0):1       x9 =(1,0,0):2      x10=(1,0,0):3
x11=(1,1,1):2       x12=(1,1,1):3.
```

The eliminated coordinate is

```text
(0,1,1):2 = (sqrt(6)/12)(x7-x9).                                      (8)
```

The same exact row operations used in (4) solve the 38 pivot equations in (7). Of the remaining
158 rows, 26 are nonzero quadratics. Row reduction in the 91-dimensional quadratic-monomial
space gives rank 14 and the following monic basis. Put `c=5sqrt(6)/14`:

```text
x0 x2, x0 x5, x0 x6, x0 x11, x0 x12,
x1 x2, x1 x5, x1 x6, x1 x11, x1 x12,                                (9)

x2 x5 + x3 x6 + c[x5(x7+x9)-x6(x8+x10)],
x2 x6 - x3 x5 + c[x5(x8+x10)+x6(x7+x9)],
x2 x11-x3 x12-c[x11(x7+x9)-x12(x8+x10)],
x2 x12+x3 x11-c[x12(x7+x9)+x11(x8+x10)].
```

Because the row operations are invertible, the 26 compatibility rows vanish exactly when the 14
quadratics (9) vanish. Their linear independence proves minimality among homogeneous quadratic
generating rows. There is no degree-one compatibility condition; the first-order system was
already exhausted by the rank-38 calculation.

## The five-cone real zero set

Write

```text
A=(x0,x1),        z=x2+i x3,          r=x5+i x6,
L=(x7+x9)+i(x8+x10),                  m=x11+i x12.
```

The last four equations in (9) are exactly the real and imaginary parts of

```text
r(conjugate(z)+cL)=0,                 m(z-cL)=0.                        (10)
```

The first ten say that both entries of `A` multiply each of
`x2,x5,x6,x11,x12`. Over the reals, the complete zero set is therefore the union

```text
C_L:  x2=0, r=0, m=0,                                      dimension 8,
C_00: A=0, r=0, m=0,                                      dimension 7,
C_01: A=0, r=0, z=cL,                                     dimension 7,
C_10: A=0, m=0, conjugate(z)=-cL,                          dimension 7,
C_11: A=0, z=cL, conjugate(z)=-cL,                         dimension 8. (11)
```

All dimensions are before projectivization. The coordinates `x4` and the two differences
`x7-x9`, `x8-x10` are free wherever they have not otherwise been constrained.

Both inclusions in (11) are elementary and exact. Substitution makes every generator (9) zero on
each displayed subspace. Conversely, if `A` is nonzero, the first ten equations force
`x2=r=m=0`, giving `C_L` (notice that `x3` remains free). If `A=0`, each complex product in (10)
vanishes precisely when one of its two complex factors vanishes. The four choices give
`C_00,C_01,C_10,C_11`. Explicit free-coordinate substitutions in the test verify every inclusion
and dimension. Each cone has a point outside every other cone, so none is contained in another.

## Cubic Lyapunov--Schmidt functional

Solve the pivot part of `q(h)+Bj=0` for the unique nonkernel part of `j`; its kernel part is still
free. Equation (6) makes that freedom disappear from the cubic denominator. The first possible
stretching coefficient is

```text
S_3=S(h)+D^2 S(p)[h,j].                                                (12)
```

Let

```text
a=x7+x9,       b=x8+x10,
r=r_R+i r_I,   m=m_R+i m_I.
```

Independent exact substitution of the solved quadratic `j` into (12) gives

```text
C_L:   S_3=0,
C_00:  S_3=0,
C_01:  S_3=(10sqrt(6)/21)[(5a^2-b^2)m_I-6ab m_R],
C_10:  S_3=(10sqrt(6)/21)[6ab r_R+(b^2-5a^2)r_I],
C_11:  S_3=(10sqrt(6)/21)b^2(r_I-m_I).                                (13)
```

Thus the exact `S_3=0` locus is the whole of `C_L` and `C_00`; on `C_01` and `C_10` it is the
zero set of the displayed cubic; and on `C_11` it is

```text
b=0  or  r_I=m_I.                                                       (14)
```

No numerical factorization is used in obtaining (13).

## Fixed-fiber quadratic certificates

At cubic order the outer residual is

```text
q_3=2Q(h,j)+B r.                                                        (15)
```

For a fixed `h`, the kernel part of `j` and the nonkernel part of `r` are the effective variables.
The enstrophy-dual norm of (15) is a positive-semidefinite weighted Gram quadratic, because its
weights are

```text
1/[2 |k|^2 |b_sigma(k)|^2]
```

on the 196 real outer coordinates. Adding the energy constraint
`<p,j>=-K(h)/2`, homogenizing by `S_3=1`, and adjoining two multipliers gives a 55-dimensional
linear KKT system. An exact solution with zero residual is a global minimum of this convex
quadratic for that fixed fiber.

For `C_01`, take the positive-mode coefficients in the integer transverse basis to be

```text
h_(0,1,1)=(5sqrt(6)/7)b_1,
h_(1,0,0)=b_1+b_2,
h_(1,1,1)=i(sqrt(6)/6)b_2,                                             (16)
```

with conjugates. Then `K(h)=447/49`, the nonkernel solution has
`j_(1,1,1)=i(10sqrt(3)/9)b_1`, and `S_3=200/21`. Exact solution of the full fixed-fiber KKT system
gives

```text
min ||q_3||_*^2/|S_3|^2 = 197/2025,        ||q_3||_*/|S_3|=sqrt(197)/45. (17)
```

The reflected `C_10` witness has `S_3=-200/21` and the same value. For `C_11`, take

```text
h_(0,1,1)=i(5sqrt(6)/7)b_1,
h_(1,0,0)=i(b_1+b_2),
h_(1,-1,-1)=i(sqrt(6)/6)b_2.                                          (18)
```

It has `K(h)=447/49`, `S_3=40/21`, and exact fixed-fiber square

```text
197/81.                                                                (19)
```

The test rebuilds every Gram entry, solves all three KKT systems in exact arithmetic, verifies all
55 equations with zero residual, and recovers (17)--(19). These numbers do not compare different
choices of `h`; in particular, they are not lower bounds on the projective cones and do not prove
a positive local gap.

## The exact two-mode zero-stretching component

Let `W` be the full real eight-dimensional Hermitian coefficient space supported on

```text
plus or minus (0,1,1),             plus or minus (1,0,0),               (20)
```

with all four real transverse coordinates free at each positive representative. The exact oracle
introduces eight independent polynomial variables, reconstructs every convolution coefficient,
and obtains coefficient by coefficient

```text
q_outer(u)=0,                      S(u)=0                 for every u in W. (21)
```

This is stronger than a finite Taylor cancellation. Every quadratic output of `q_outer` and every
cubic coefficient of `S` vanishes as a polynomial in the eight variables. Some
inner bandwidth-one variations may remain, so (21) is an exact outer-system statement and not
full bandwidth-one stationarity.

The base `p` lies on the unit-energy sphere in `W`. Its energy tangent inside `W` is seven-
dimensional and is exactly `C_00`: in the coordinates of (9),

```text
A=0, r=0, m=0,
(x2,x3,x4,x7,x8,x9,x10) free,
(0,1,1):2=(sqrt(6)/12)(x7-x9).                                      (22)
```

Adjoining the omitted energy-normal coordinate restores rank eight and all of `W`. Thus `C_00`
is the tangent representation of an exact normalized zero-stretching component, not evidence for
a positive quotient gap.

## Exact order-three compatibility on the cubic-degenerate cones

For

```text
u=p+epsilon h+epsilon^2 j+epsilon^3 r+epsilon^4 s+...,
```

the next equations are

```text
q_2 = q(h) + B j = 0,              <p,j>=-K(h)/2,
q_3 = 2 Q(h,j) + B r = 0,          <p,r>=-<h,j>.                        (23)
```

The nonkernel part of `j` is the exact pivot solution of `q_2=0`. Write its remaining 13
energy-tangent kernel coordinates as `z0,...,z12` in the order used for
`x0,...,x12` in (9).

On `C_L`, use

```text
(y0,...,y7)=(x0,x1,x3,x4,x7,x8,x9,x10).                               (24)
```

In particular, `x2=0` while `x3=y2` is free. Put

```text
A_L=y2-c(y5+y7),                 B_L=c(y4+y6).
```

Exact cokernel row reduction of `q_3` gives the following 14 generators:

```text
y_i[y2 y3+(sqrt(3)/4)z2],
y_i z5, y_i z6, y_i z11, y_i z12                         (i=0,1),

A_L z5-B_L z6,       B_L z5+A_L z6,
A_L z11-B_L z12,     B_L z11+A_L z12.                                (25)
```

The universal exact correction is

```text
z2=-(4sqrt(3)/3)y2 y3,           z5=z6=z11=z12=0.                      (26)
```

The coefficient matrix in the `z` variables has rank 5 when `(y0,y1)` is nonzero, rank 4 when
`y0=y1=0` and `(A_L,B_L)` is nonzero, and rank 0 when
`y0=y1=A_L=B_L=0`. These are respectively an open stratum in `P^7`, a
`P^5` minus `P^3` stratum, and a `P^3` stratum.

On `C_00`, use

```text
(y0,...,y6)=(x2,x3,x4,x7,x8,x9,x10),
U=y3+y5,        V=y4+y6,        D=y1-cV,        A_plus/minus=y0 plus/minus cU.
```

The six generators are

```text
y0 z0,                         y0 z1,
A_plus z5+D z6,               -D z5+A_plus z6,
A_minus z11-D z12,             D z11+A_minus z12.                     (27)
```

The two complex blocks have exact determinants `A_plus^2+D^2` and
`A_minus^2+D^2`. Hence the rank is

```text
2 I[y0 nonzero] + 2 I[(A_plus,D) nonzero] + 2 I[(A_minus,D) nonzero].  (28)
```

It is 6 generically. Rank 4 consists of the hyperplane `y0=0` away from the rank-zero
`P^3`, together with the two `P^4` pieces `D=A_plus=0` or `D=A_minus=0` with `y0` nonzero.
Rank 0 is `y0=U=D=0`, a `P^3`; rank 2 cannot occur. The universal exact correction on this cone
is `z=0`. In both (26) and (27), the energy-normal part of `j` enforces the first equation in
(23) exactly.

## Canonical quartic lifts and the order-five factor

The following continuation makes a declared choice in every surviving kernel fiber. On `C_L`, use
(26) and choose the order-three kernel correction

```text
w2=(4sqrt(6)/9)y2 y3(y4-y6),      w5=w6=w11=w12=0.                     (29)
```

On `C_00`, choose `z=w=0`. The nonkernel corrections are always obtained by the same exact pivot
elimination, while energy normalization imposes

```text
<p,r>=-<h,j>,
<p,s>=-<h,r>-(1/2)<j,j>.                                              (30)
```

Independent multivariate expansion then proves, on both selected lifts,

```text
q_2=q_3=q_4=0,                     S_3=S_4=0,                           (31)

S_4 = D^2 S(p)[h,r] + (1/2)D^2 S(p)[j,j] + D S(h)[j],
q_4 = q(j) + 2 Q(h,r) + B s.
```

Thus quartic numerator and denominator both vanish; there is no positive `q_4/S_4` certificate.
For the selected `C_L` lift, the order-five cokernel has exactly two independent generators

```text
y0 y2 y3 H,                        y1 y2 y3 H,                          (32)
```

where

```text
H=y0^2+y1^2+(1/2)y2^2+y3^2
  +(3/8)y4^2-(1/4)y4 y6+(1/4)y5^2+(3/8)y6^2+(1/4)y7^2.                (33)
```

The identity

```text
H=y0^2+y1^2+(1/2)y2^2+y3^2
  +(1/4)(y4^2+y5^2+y6^2+y7^2)+(1/8)(y4-y6)^2
```

proves positive definiteness. Away from the origin, the projective zero set of (32) is therefore

```text
{y0=y1=0} union {y2=0} union {y3=0},                                  (34)
```

with projective dimensions 5, 6, and 6. The first branch is contained in the exact two-mode
component (20). The other two are genuine three-mode quadrature branches for this canonical lift.
At this stage the factor is not the saturated noncanonical kernel-fiber ideal classified below.

## An exact rank-three outer-system component

Call the last two branches in (34) `Y2={y2=0}` and `Y3={y3=0}`. There is a stronger exact
interpretation of `Y2`. Let `U` be the eight-real-dimensional Hermitian coefficient space with
the following positive-mode coordinate support:

```text
(0,1,-1): 2,3,       (0,1,1): 2,3,       (1,0,0): 0,1,2,3.           (35)
```

An independent eight-variable contraction of the tensor constructed above gives, coefficient by
coefficient,

```text
q_outer(u)=0,                         S(u)=0                  for every u in U. (36)
```

The base `p` belongs to `U`. The seven-dimensional unit-energy tangent of `U` at `p` is exactly
`Y2`: adjoining the energy-normal direction `p` gives an exact rank-eight coordinate matrix on
the support (35). The three positive wave vectors in (35) have determinant of absolute value two,
so generic members have rank-three Fourier support; this component is not a planar or `2D3C`
artifact.

Equation (36) remains an outer-system statement. Active inner derivative rows are nonzero as
polynomials. Moreover, the interaction of the `(1,0,0):0` and `(0,1,1):2` coordinates has a
nonzero divergence-free projection at `(1,1,1)`, outside (35), so `U` is not invariant under the
Navier--Stokes quadratic evolution. It is neither full bandwidth-one stationarity nor a family of
Navier--Stokes solutions.

## Saturated compatibility through order nine

Now localize both `Y2` and `Y3` to `(y0,y1) != (0,0)`. The deleted set is only the tangent overlap
with `C_00`; its unsaturated higher-order fibers are not identified with either localized family.
After deleting the zero branch coordinate, relabel the seven base coordinates as `y0,...,y6`.
At every successive order retain the eight kernel coordinates

```text
0,1,3,4,7,8,9,10.                                                     (37)
```

For compatibility orders four through nine, exact cokernel elimination always gives 14 rows.
After localization their ideals have the graph form

```text
I_n=<G_n,c5,c6,c11,c12>,                                               (38)
```

where `c` is the fresh 13-coordinate kernel variable at that order. The coefficient of `c2` in
`G_n`, the term count of `G_n`, and deterministic exact-polynomial hashes are:

| `n` | coefficient of `c2` | terms | `Y2` SHA-256 | `Y3` SHA-256 |
| --- | ---: | ---: | --- | --- |
| 4 | `sqrt(3)/4` | 2 | `9079b8561307f54abf55dc0e4fac9b21b3b1f2dc44a92816cc9e2fcb1c0d2dfd` | `597ef8385e9a9283963c462ae7f9c61d495bdb3f59c9ff4074ab77a3d39e1919` |
| 5 | `-3sqrt(6)/8` | 5 | `bcc62339a62736cc145878d15a89c6e9a6bc79bd3c8e3c3f75344c8b21b90aea` | `21ca83a47ec151773335823001937ed180dbf1949caaeaf4e00a6bd5a0ba30a3` |
| 6 | `3sqrt(3)/32` | 18 | `61f1580b5249371e31676a1e98091e193e8e4cfc30c32fe0e44a782628863575` | `b77ee8cdddfab773954397ead99e83692572cefe19bdb5cce7980ad11deb57a9` |
| 7 | `-3sqrt(6)/64` | 55 | `054d5c9ecb6e78f10f5d7ce39f09fda43e98941a66a9d88bf16503a317f7fb28` | `a07da9db80d2c227238e8bec616c78bec6655185a72db5780fb06d7c8035a95d` |
| 8 | `3sqrt(3)/128` | 170 | `46c1540f98831ea1632e9333b3691abfd8c0ad1a6bb24b0df1bbcc040d8ac9e0` | `625c87d8c52277a3b34e0dbef538daa1ac0049121cb8fc684e3c1f3ad3046c92` |
| 9 | `-9sqrt(6)/1280` | 470 | `ec3990bc310d12ff992b60b5782b80502e13452f367bbb6ffa3ee62becc67031` | `b32f058eba185139b1a9b2671732b3aeb92f3c2d042f8405cbe135b51a04ce6b` |

The hash input is the ASCII encoding of `repr(sorted(G_n.items()))`, where monomials are sorted
integer tuples and coefficients are four `Fraction` coordinates in the field basis used above.
This defines the 170-term `G_8` and 470-term `G_9` certificates without treating a bulk printout
as a readable proof. The test independently rebuilds the Fourier tensor, eliminates the range,
checks every digest, and substitutes each solved graph into all 14 original rows.

The first two manageable generators can also be written explicitly. Put `eta=y2`,
`d=y3-y5`, let `zeta=z3` on `Y2` and `zeta=z4` on `Y3`, and let `omega=w3` on `Y2` and
`omega=w4` on `Y3`. Then

```text
G_4 = eta zeta + (sqrt(3)/4) w2,
G_5 = eta d zeta
      -(3sqrt(2)/2)(eta omega+z3 z4)
      -(3sqrt(6)/8)v2.                                                (39)
```

Every `G_n` in the table is affine-linear in `c2` with the displayed nonzero constant
coefficient and is independent of the other four constrained variables. Therefore the quotient
by (38) is a polynomial ring in the eight coordinates (37). Each localized finite-order ideal is
prime over `Q(sqrt(2),sqrt(3))`, and hence equals its ordinary and complex radicals; the displayed
graph also gives its real zero set directly. There are exactly eight compatible kernel
coordinates at every order.

The compatible-data dimension through `q_8` is 55: seven base parameters and six constrained
eight-dimensional kernel fibers. This is not a full jet count: after solving the `q_8` range
equation, adjoining the fresh unconstrained 13-dimensional order-eight kernel means the
conventional degree-eight jet dimension is 68. Imposing `q_9`
compatibility leaves eight of those coordinates, so the compatible-data dimension through `q_9`
is 63; a fresh order-nine kernel would make the conventional degree-nine dimension 76.

## The all-orders stretching parity

Every coefficient constructed above is supported on active modes satisfying

```text
k_x+k_y odd.                                                          (40)
```

Translation by `pi(1,1,0)` multiplies every such Fourier mode by `-1`, so it sends `u` to `-u`.
Stretching is translation invariant and cubic. Consequently

```text
S(u)=S(translation of u)=S(-u)=-S(u)=0                                (41)
```

for every field in this odd-parity subspace. This proves all Taylor coefficients of stretching
vanish for any formal curve that stays in the subspace, and in particular proves `S_5` through
`S_9` above without relying only on separate cancellations. It does not make the outer
compatibility equations vanish: the graph ideals (38) are still required at each finite order.

## Remaining boundary

Equations (38)--(41) are finite-order compatibility statements plus an all-orders numerator
symmetry. Order ten is the first unclosed compatibility equation. No induction has been proved
for the graph pattern. This does not prove convergence of a compatible formal series; no majorant
estimate is available.
The parity argument also does not prove that every continuation has zero stretching: it applies
to continuations that remain in the odd-parity subspace.
The exact component `U` closes the outer system on `Y2`, but is not dynamically invariant; `Y3`
remains a potentially curved formal branch. The `A=0` higher-order fibers and the other three
cubic branches are separate unresolved problems.

The global cubic comparison across `C_01,C_10,C_11` also remains open. Nothing above proves a
positive root or quotient gap, full bandwidth-one stationarity or nonexistence, a continuum
extremizer, regularity or blowup, or a solution of the Clay problem.

## Reproduction

Run the independent oracle with

```bash
python -m pytest -q tests/test_bandwidth_one_zero_stretching_boundary.py
```

The test derives the convolution, exact row reductions, cone substitutions, cubic restrictions,
fixed-fiber KKT certificates, both exact outer components, order-three strata, canonical
quartic/order-five reductions, localized prime graph ideals through order nine, and the parity
identity afresh. It has no dependency on `/tmp`, a numerical optimizer, or a stored generated
tensor.
