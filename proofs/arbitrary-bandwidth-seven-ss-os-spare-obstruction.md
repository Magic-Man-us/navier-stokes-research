# The arbitrary-bandwidth `SS/OS+off-plane-spare` obstruction

## Scope

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian,
mean-zero, divergence-free trigonometric polynomial on the three-torus.
Assume that `K` has seven positive antipodal representatives and contains a
chosen noncollinear, non-equal-shell active triad

```text
p+q+r=0.
```

This note treats only the shared-protector-pair normal forms in which all four
extra representatives lie outside `L=span(p,q)`. After signs and relabeling,
the two forms are

```text
SS:  a+b=p-q,             a+c=p-r,
OS:  a+b=p-q,            -a+c=p-r,                       (1)
```

with an unused off-plane spare `d`. The labels `SS` and `OS` record whether
the shared representative `a` occurs with the same or opposite sign.

**Theorem.** In either normal form (1), if both transverse components of
`DS(u)` vanish at every actual-absent character, then `S(u)=0` or exact
support is contradicted.

This is an `SS/OS+off-plane-spare` theorem and does not prove the arbitrary-seven theorem.
It uses the already sealed arbitrary-six obstruction for the six-mode core.
It does not treat a planar spare, star/path representation graphs, the
`t=1/2` spare-breaking cases, or the `t=3` rank-raiser. It has no implication
for infinite support, Navier--Stokes evolution, global regularity, blowup, or
the Clay Millennium problem.

## Formal coordinates and complete breaker set

Use `(a,p,q)` as a formal basis. The two cores are

```text
p=(0,1,0),       q=(0,0,1),       r=(0,-1,-1),
a=(1,0,0),       b=(-1,1,-1),
c_SS=(-1,2,1),   c_OS=(1,2,1),
d=(alpha,beta,gamma),               alpha!=0.             (2)
```

The condition `alpha!=0` says specifically that the spare is off `L`; it is
not merely a rank-three condition on the whole support. Antipodal sign lets
us retain `alpha>0` when enumerating exceptional spares.

For one six-mode core `K_0`, construct every unordered signed pair fiber with
repetition. Let

```text
A_0={s in K_0+K_0 : s!=0 and s notin K_0}.                (3)
```

There are `50` signed old actual-absent sums in SS and `54` in OS. Adding
`+-d` can alter an old absent fiber or its absence status only in one of the
following ways:

1. `d` occupies the old character, so `d=+-s`;
2. a new mixed pair contains `d`, so `+-d+z=s` for signed `z in K_0`;
3. a repeated spare pair occurs, so `+-2d=s`.

Opposite spare signs sum to zero, and these exhaust all pairs containing the
spare. Therefore the complete, parameter-free breaker set is obtained by
canonicalizing

```text
{s, s/2, s-z : s in A_0, z in +-K_0},                   (4)
```

then deleting zero, old antipodal collisions, invalid exact seven-supports,
and `alpha=0`. Exact `Fraction` reconstruction gives

```text
SS: 85 points,
OS: 93 points.                                            (5)
```

With fractions serialized as numerator-denominator pairs in compact sorted
JSON, their SHA-256 digests are

```text
SS ef8a17ff3bcda1766d06dfe56c8de98188b06878dcf334a5d50f305f3fd72944
OS 4ca700169d1eb6823d4f622f15421b8126d64a52c45f57c948c50f75f2eac8e4
```

Outside (4), every old actual-absent fiber and its absence status is literal.
No new noncollinear active triad uses `d`: an equation `d+x+y=0` puts `d` at
an old pair sum and is in (4), while `d+d+z=0` is collinear and contributes
zero stretching. Thus

```text
S(K_0 union {+-d})=S(K_0).                                (6)
```

The old absent equations reduce literally to those of the six-mode core.
The sealed arbitrary-six theorem therefore gives `S=0` or contradicts exact
core support. It remains only to close every point in (5).

## Exact shell/plane classification at the breakers

At each breaker, the regression reconstructs the complete signed support and
every unordered pair fiber with repetition. A noncollinear singleton
actual-absent block is generic only after its two input shells and output
shell have been proved pairwise distinct. Such a block forces both input
coefficients into its real pair plane, complexified. Two nonparallel directed
planes at one exactly supported mode contradict exact support.

Compatible generic plane labels are extended to maximal sets. Every excluded
generic edge is then branched on all three nongeneric alternatives

```text
|x|^2=|y|^2,
|x+y|^2=|x|^2,
|x+y|^2=|y|^2.                                            (7)
```

The calculation uses exact RREF, discards rank-six Gram systems, and
deduplicates row spaces. A nonzero positive-semidefinite functional in a row
space separates that space from the positive-definite Gram cone. The maximal
plane-set search deliberately omits the stronger old-plane pruning used in
the six-mode proof, so this census is conservative.

The exact totals are

| form | maximal plane sets | terminal Gram spaces | PSD-closed | open |
| --- | ---: | ---: | ---: | ---: |
| SS | 3,797 | 449 | 443 | 6 |
| OS | 3,816 | 323 | 319 | 4 |

For each spare, the normalized manifest record is

```text
(d,(number of edges,number of maximal sets,number of spaces,PSD count),open count).
```

The manifest and open-payload SHA-256 digests are

```text
SS manifest 9b6f9e011cb15fc9fbce056a063b91567c8da7ad97649cdc6058b847cbccdcfa
SS open     c9b18b6fcdaa990b1e58ea65d9e5450d1d0a41c30eeaec993b53c35744251223
OS manifest 968e7481c0264acabb9b0868a1eba8cb99b7baff76180c5ec9685ddb330d7afa
OS open     ff889d38a84ece167f79b5aad6e508a9032ab5ca7c8d75d43f7472c130244810
```

Hashes are regression evidence, not the reason the finite census is
complete. Completeness comes from the symbolic derivation (3)--(4), literal
fiber reconstruction, and all-three-way branching in (7).

## The ten open Gram rays

Write

```text
g=(A,P,Q,X,Y,C)
 =(|a|^2,|p|^2,|q|^2,2a.p,2a.q,2p.q).                    (8)
```

Every open RREF gives `P=-C>0`; normalize `C=-1`. Put

```text
D_4(g)=4det(G)=4APQ+XYC-A C^2-P Y^2-Q X^2
              =(2det[a,p,q])^2.                          (9)
```

The SS rays are

| spare `d` | normalized `g` | `D_4(g)` |
| --- | --- | ---: |
| `(1,-3,0)` | `(5/2,1,5/2,3,-3/2,-1)` | `9/4` |
| `(1,-1,-2)` | `(5/2,5/2,1,9/2,0,-1)` | `9/4` |
| `(1,1,2)` | `(5/8,5/8,5/8,9/8,-9/8,-1)` | `9/256` |
| `(2,-4,0)` | `(16/7,1,16/7,20/7,-10/7,-1)` | `684/343` |
| `(2,-2,-2)` | `(16/7,16/7,1,29/7,-1/7,-1)` | `684/343` |
| `(2,0,2)` | `(16/25,16/25,16/25,29/25,-28/25,-1)` | `684/15625` |

The OS rays are

| spare `d` | normalized `g` | `D_4(g)` |
| --- | --- | ---: |
| `(1,1,2)` | `(5/2,1,5/2,0,-9/2,-1)` | `9/4` |
| `(2,0,2)` | `(8/3,1,8/3,0,-14/3,-1)` | `4` |
| `(2,1,2)` | `(3,1,3,0,-5,-1)` | `8` |
| `(2,2,2)` | `(8/3,1,8/3,0,-14/3,-1)` | `4` |

All Sylvester minors of these ten displayed rays are strictly positive.

### Three SS rays excluded by a scale-invariant `3`-adic obstruction

It is not enough to observe that a normalized value in the last column is
nonsquare: multiplying a Gram ray by `lambda` multiplies `D_4` by
`lambda^3`. We instead retain the scale.

If a normalized ray `g` had a rational lattice realization `lambda g`, then
`lambda^3 D_4(g)/4` would be a rational square. This fixes the square class of
`lambda`. For the last three SS rays, representatives of that square class
are respectively

```text
lambda_0=532, 532, 1900.                                  (10)
```

Rescaling rational coordinates by the rational square relating `lambda` to
`lambda_0` would realize `lambda_0 g`. We rule those out.

A rational Householder reflection sends any rational vector to any other
rational vector of the same nonzero norm. For each of the first two scaled
rays, fix the norm-`532` vector as

```text
v=(18,12,8).
```

An orthogonal rational basis for `v` perpendicular is

```text
e_0=(2,-3,0),       |e_0|^2=13,
e_1=(12,8,-39),     |e_1|^2=1729.                         (11)
```

Subtracting the prescribed component parallel to `v` from the other relevant
basis vector gives, in the two cases,

```text
13s^2+1729t^2=17328/133,
13s^2+1729t^2=1083.                                      (12)
```

For the third ray, fix the norm-`1216` vector as `v=(24,24,8)` and use the
orthogonal perpendicular basis

```text
e_0=(1,-1,0),       |e_0|^2=2,
e_1=(1,1,-6),       |e_1|^2=38.
```

The remaining norm equation is

```text
2s^2+38t^2=3477/16.                                      (13)
```

After division by `13,13,2`, the left sides of (12)--(13) are
`s^2+133t^2`, `s^2+133t^2`, and `s^2+19t^2`. In every case the second
coefficient is `1 mod 3`, so a nonzero represented rational has even
`3`-adic valuation: the two terms have unequal even valuations, or their
unit parts cannot cancel because `-1` is not a square modulo `3`. The right
sides have `3`-adic valuation `1`. This contradiction excludes all three
rays over `Q`, hence over the integer Fourier lattice.

### Two OS rays excluded by a sum-of-two-squares descent

For either OS ray with `D_4=4`, rational determinant forces `lambda` to be a
rational square. A rational orthogonal Householder map and this rational
scale send `p` to the first coordinate axis. The equations `X=0` and
`A/P=8/3` then require rational `y,z` with

```text
y^2+z^2=8/3.                                              (14)
```

Writing `y=Y/D`, `z=Z/D` in lowest integers gives

```text
3(Y^2+Z^2)=8D^2.
```

Modulo `3`, first `3` divides `D`; after substituting `D=3D_1`, another
reduction modulo `3` forces `3` to divide both `Y` and `Z`, contradicting
lowest terms. Thus neither ray has a rational lattice realization.

The remaining five rays do have lattice realizations. They form two exact
support orbits, closed next by first-principles `DS` tensors.

## Gram rigidity and transport to the five fixtures

It remains to justify that closing one displayed integer fixture closes every
rational or integer realization on the same open ray. This is stronger than
exhibiting one realization. The census gives exactly five independent rows
for each of the ten open Gram systems. Consequently each open nullspace is
one-dimensional, and positive definiteness fixes its sign: if `B` is the
matrix with columns `(a,p,q)` for any realization and `B_0` is the listed
fixture matrix for that ray, then

```text
B^T B=lambda g,       B_0^T B_0=lambda_0 g,
c=lambda/lambda_0>0.                                      (B1)
```

Both matrices are rational and nonsingular. Taking determinants in (B1)
gives

```text
c^3=(det(B)/det(B_0))^2.                                  (B2)
```

For every prime, (B2) says that three times its valuation in `c` is even.
Since `2` and `3` are coprime, every valuation of `c` is even. Hence
`c=s^2` for a positive rational `s`. Define

```text
O=(1/s) B B_0^{-1}.                                       (B3)
```

Equation (B1) gives `O^T O=I`, so `O` is a rational orthogonal matrix,
possibly with determinant `-1`, and

```text
B=s O B_0.                                                (B4)
```

Every named mode, including the spare, is a fixed formal linear combination
of `(a,p,q)`. Thus the map `F=sO` sends the entire signed fixture support to
the entire signed realized support. It is injective, so it bijects every
unordered pair fiber, including repeated pairs, and preserves whether the
pair sum is zero, occupied, or actual-absent. Moreover

```text
|F x|^2=s^2|x|^2.
```

It therefore preserves all shell equalities and inequalities, as well as
noncollinearity. In particular, a singleton fiber is generic before transport
if and only if it is generic after transport. The complete pair-fiber and
shell arguments below apply to every realization, not just to the displayed
integer coordinates.

Coefficients and test polarizations transport by `u -> Ou`. Conversely, an
arbitrary coefficient on the realized support pulls back by `O^T`.
Divergence-freeness, nonvanishing exact support, and Hermitian conjugacy are
preserved because `O` is real orthogonal. Finally, for the stripped tensor in
(18), modes transform by `k -> sOk` and vectors by `h -> Oh`. The identity

```text
(Ox) cross (Oy)=det(O) O(x cross y)
```

is used twice in the nested cross product, so the orientation signs cancel
even when `det(O)=-1`. Directly,

```text
T((sOk,Oh),(sOl,Ou),(sOm,Ov))
   =s^3 T((k,h),(l,u),(m,v)).                              (B5)
```

The same nonzero factor `s^3` multiplies every term and every grouped
six-permutation row. Thus a two-row determinant is multiplied by the nonzero
factor `s^6`; the SS conjugate-row mismatch is likewise unchanged. The
fixture contradictions below transport without division by any target
amplitude.

Here is the explicit application of (B4)--(B5) to all five surviving ray
entries:

| form and spare | `lambda_0` | fixture columns `(a,p,q)` | closure |
| --- | ---: | --- | --- |
| SS `(1,-3,0)` | `4` | `(3,1,0); (2,0,0); (-1,0,3)` | common orbit |
| SS `(1,-1,-2)` | `4` | `(0,1,3); (-1,0,3); (2,0,0)` | common orbit |
| SS `(1,1,2)` | `16` | `(-3,-1,0); (-3,0,-1); (3,0,-1)` | common orbit |
| OS `(1,1,2)` | `4` | `(0,1,3); (2,0,0); (-1,0,-3)` | common orbit |
| OS `(2,1,2)` | `2` | `(-2,-1,-1); (0,-1,1); (1,2,1)` | second OS orbit |

The next two sections reconstruct the fixture fibers and tensors. Equations
(B1)--(B5) then close every rational realization of each of these five rays,
and hence every integer Fourier-lattice realization.

## The common two-shell exceptional orbit

The first three SS rays and the first OS ray are realized by the bases

```text
SS scale 4:  a=(3,1,0),    p=(2,0,0),   q=(-1,0,3),
SS scale 4:  a=(0,1,3),    p=(-1,0,3),  q=(2,0,0),
SS scale 16: a=(-3,-1,0),  p=(-3,0,-1), q=(3,0,-1),
OS scale 4:  a=(0,1,3),    p=(2,0,0),   q=(-1,0,-3).
```

After an `x<->z` coordinate swap in the third line, their canonical signed
supports are one orbit:

```text
K_*={(0,1,+-3),(1,0,+-3),(2,0,0),(3,+-1,0)}.             (15)
```

Literal fiber reconstruction shows that the only singleton blocks whose two
input shells and output shell are pairwise distinct are

```text
R_K(5,+-1,0)={{(2,0,0),(3,+-1,0)}}.                       (16)
```

Their shells are `(4,10,26)` and their normals are parallel to the `z` axis.
They force the coefficients at `(3,1,0)` and `(3,-1,0)` onto the nonzero
real lines

```text
l_+=(-1,3,0),            l_-=(1,3,0).                    (17)
```

For modes summing to zero, define the stripped tensor

```text
T((k,h),(l,u),(m,v))
 =|k|^2 h.[u cross (m cross v)].                          (18)
```

Every row below is the sum of (18) over all six permutations of the three
mode-vector pairs. Thus the calculation reconstructs the full symmetrized
`DS` tensor; it does not load stored coefficient rows.

For SS use

```text
a=(3,1,0), p=(2,0,0), q=(-1,0,3), r=(-1,0,-3),
b=(0,-1,-3), c=(0,-1,3), d=(-3,1,0).
```

At `x=(1,0,-3)=-q`, take the real transverse basis

```text
E_0=(0,3,0),             E_1=(9,0,3).                    (19)
```

The complete fibers and derivative data are

```text
R_K(4,1,-3)={{x,(3,1,0)}},
k=(-4,-1,3), h=(0,3,1), forced line l_+;

R_K(-4,1,3)={{(-3,1,0),-x}},
k=(4,-1,-3), h=(0,3,-1), forced line l_-.
```

The six-permutation rows on `(E_0,E_1)` are

```text
(-288,-3840),            (-288,3840).                    (20)
```

Writing the coefficient at `x` as `Q_0 E_0+Q_1 E_1`, exact support makes the
two forced-line scalars nonzero. The first row gives
`Q_0=-(40/3)Q_1`; Hermitian conjugacy and the second row give
`bar(Q_0)=(40/3)bar(Q_1)`. Conjugate the first equality and subtract to get
`Q_1=Q_0=0`, contradicting exact support. No target amplitude was divided.

For OS use

```text
a=(0,1,3), p=(2,0,0), q=(-1,0,-3), r=(-1,0,3),
b=(3,-1,0), c=(3,1,0), d=(0,1,-3).
```

At `x=(1,0,3)=-q`, take

```text
E_0=(0,-3,0),            E_1=(9,0,-3).
```

The literal singleton fibers at `(4,1,3)` and `(4,-1,3)`, with the
corresponding derivative polarizations and lines in (17), produce

```text
(-288,3840)=96(-3,40),
( 288,3840)=96( 3,40).                                   (21)
```

Their determinant is

```text
-2,211,840 != 0.                                         (22)
```

After dividing only the two nonzero forced-line scalars, (21) forces the
coefficient at `x` to vanish, again contradicting exact support.

## The second OS exceptional orbit

The OS ray `d=(2,1,2)`, `D_4=8` is not excluded arithmetically. At scale `2`
it has the integer realization

```text
a=(-2,-1,-1),       p=(0,-1,1),       q=(1,2,1),
r=(-1,-1,-2),       b=(1,-2,1),       c=(-1,-1,2),
d=(-2,1,1).                                             (23)
```

Its canonical support is

```text
K_**={(0,1,-1),(1,-2,1),(1,1,-2),(1,1,2),
      (1,2,1),(2,-1,-1),(2,1,1)}.                        (24)
```

The complete generic singleton fibers are precisely

```text
R_K(2,0,-2)={{-p,-d}},       R_K(2,-2,0)={{p,-d}},
R_K(1,2,-3)={{-p,-c}},       R_K(1,-3,2)={{p,b}}.         (25)
```

Their shell triples are `(2,6,8)` or `(2,6,14)`, and every pair plane has
normal parallel to `n=(1,1,1)`. In particular, exact support forces the
coefficients at `b,c` onto the nonzero lines

```text
l_b=b cross n=(-3,0,3),
l_c=c cross n=(-3,3,0).                                  (26)
```

Now target `a` with transverse basis

```text
E_0=(0,-1,1),            E_1=(1,0,-2).                   (27)
```

Two further complete singleton actual-absent fibers are

```text
R_K(a-b)={{a,-b}},       a-b=(-3,1,-2),
R_K(a+c)={{a, c}},       a+c=(-3,-2,1).                  (28)
```

For the first, take derivative mode `(3,-1,2)` and polarization
`h=(0,-2,-1)`; for the second, take derivative mode `(3,2,-1)` and
`h=(0,1,2)`. Summing (18) over all six permutations with the forced lines
in (26) gives the covectors

```text
(-96,-24),               (-96,216).                      (29)
```

Their determinant is `-23,040`, so after division only by the nonzero
coefficients on `l_b,l_c`, they force both coordinates of the coefficient at
`a` to vanish. This contradicts exact support and closes the final lattice
ray.

There is a redundant closure on the same orbit. In the canonical labeling of
(24), target `x=(1,1,2)=-r` and write

```text
u_x=delta_0(0,-2,1)+delta_1(5,-1,-2),
u_b=beta(3,0,-3),               beta!=0.                 (30)
```

The literal fibers `{-b,x}` and `{b,x}` have pair sums `(0,3,1)` and
`(2,-1,3)`. Using derivative polarizations `(0,-1,3),(10,0,0)` for the
first and `(0,-3,-1),(10,2,-6)` for the second, their complete
six-permutation row pairs are

```text
(-120,-240), (600,1200),
(0,0),       (-2160,-480).                               (31)
```

Hermitian conjugacy and exact support reduce (31) to

```text
bar(beta)(delta_0+2delta_1)=0,
beta(9delta_0+2delta_1)=0.                               (32)
```

The coefficient matrix has determinant

```text
1*2-2*9=-16 != 0,                                        (33)
```

which independently forces `u_x=0`.

Equations (2)--(33) exhaust the two normal forms (1). The other seven-mode
topologies listed in the scope remain open.
