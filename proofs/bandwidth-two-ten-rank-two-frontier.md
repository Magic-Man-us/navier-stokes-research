# Plane-basis reduction of the ten-mode rank-two frontier

## Certified statement

Let

```text
B2={k in Z^3\{0}: max_i |k_i| <= 2}
```

and identify `k` with `-k` by Hermitian reality. The exhaustive size-ten certificate in
`bandwidth-two-ten-rank-three-obstruction.md` leaves 63 canonical frontier supports with ten
positive representatives. Exactly 58 have support rank two. This note makes a second, invertible
choice of transverse coordinates on those 58 supports and proves the following finite reduction.

Suppose `u` is a real, divergence-free trigonometric polynomial with exact Hermitian support one
of those 58 representatives, and suppose every actual absent Fourier component of `DS(u)`
vanishes. Impose the generic unique-pair consequences already proved by the size-ten
classification. Then exact integer tensor reconstruction in the plane-adapted basis gives

```text
 2  stretching-identically-zero
51  propagation-kills-S
 5  residual systems.
```

The first pass leaves the five residual canonical indices

```text
8, 17, 34, 44, 49.
```

A second exact-algebra pass, recorded below, completely classifies those five:

```text
indices 8,34,49   exact row-module certificates force S=0
index 44          exact support is impossible on the only nonzero-S rank locus
index 17          an explicit exact-support field has S nonzero
```

Thus 57 of the 58 rank-two frontier systems force `S(u)=0`; index 17 is an exact nonzero-`S`
solution of every actual-absent equation. An independent Cartesian reconstruction verifies it.
The occupied equations do not vanish: there is an exact tangent direction with `DE=DD=0` and
`DS=-71/22`. The field is also in the globally regular 2D3C class. It is not a stationary
maximizer, a singular trajectory, or a proof of the Clay problem.

## Why the plane basis loses no fields

Let the rank-two support span the real plane `n^perp`, where `n` is its nonzero primitive integer
normal. Every supported `k` obeys `n dot k=0`. The two vectors

```text
n cross k,  n
```

both lie in `k^perp`, are orthogonal, and are nonzero. More quantitatively,

```text
|n cross k|^2 = |n|^2 |k|^2,
(n cross k) dot n = 0,
det Gram(n cross k,n) = |n|^4 |k|^2 > 0.                 (1)
```

Since `k^perp` is two-dimensional, they form a basis. Every divergence-free coefficient at a
positive representative therefore has a unique expression

```text
u_k=A_k(n\times k)+B_k n.                                (2)
```

This is an invertible linear coordinate change, not an ansatz and not an additional planarity
assumption. The implementation uses `n cross canonical(k)` at both signs so that negative-mode
coordinates are the complex conjugates of positive-mode coordinates. If (2) is instead used
literally at signed `k`, Hermitian reality reads

```text
A_{-k}=-conjugate(A_k),  B_{-k}=conjugate(B_k).           (3)
```

The two conventions differ only by the invertible sign change in (3).

## Generic restrictions and exact support

For every unordered signed pair `p+q=-r` with absent `r`, a unique pair representation and three
distinct shell lengths give the generic two-mode planarity conclusion. On a rank-two support,
every such pair plane is the support plane itself. Consequently both endpoint coefficients have
zero normal coordinate:

```text
B_p=B_q=0.
```

The regression reconstructs those unique pairs directly for each support. It retains only `A_k`
at every generic-constrained mode and retains both `A_k,B_k` elsewhere. Because the support is
exact, the sole retained `A_k` at a constrained mode is nonzero. At an unconstrained mode the
pair `(A_k,B_k)` cannot vanish simultaneously.

The earlier size-ten test used a deterministic ambient transverse basis at unconstrained modes.
Its rank-two taxonomy is reproduced before the new basis is used:

```text
 2  stretching-identically-zero: indices 9,35
24  propagation-kills-S:         indices
    0-7,10-16,18-21,32,36,53-55
32  residual cycles.
```

This check matters: the new result is a coordinate refinement of the same 58 masks, not a new
frontier or a changed generic classification.

## Exact row reconstruction and propagation

For every support the test constructs all 20 signed occupied characters and the complete actual
absent set

```text
A(K)={-(p+q): p,q in K union -K, p+q != 0,
                 -(p+q) not in K union -K}.              (4)
```

It evaluates both plane-adapted transverse variations at every character of (4). Its integer
contraction is the same raw tensor used by the preceding certificates:

```text
T((k,a),(p,b),(q,c))
 = 1_{k+p+q=0} |k|^2 a dot (b cross (q cross c)).         (5)
```

The derivative rows symmetrize the variation through all three slots of (5) and both orders of
the two field inputs. The stretching polynomial is reconstructed independently as one third of
the contracted first variation. There is no numerical tolerance and no runtime computer algebra
system.

Propagation uses only implications valid over the complex numbers and their Hermitian partners:

1. A restricted outer row with one remaining monomial `cXY=0`, `c!=0`, forces either factor to
   vanish when the other is already known nonzero. A square `cX^2=0` forces `X=0`.
2. A zero coordinate also zeros its Hermitian mate.
3. If one coordinate at an unconstrained exact-support mode is zero, its other coordinate is
   nonzero.
4. Once every monomial of the exact restricted stretching polynomial contains a certified zero
   factor, `S=0`.

No rank-two case reaches an exact-support contradiction in this pass. The coordinate refinement
does, however, close exactly the following 27 cases that were residual in the generic basis:

```text
22-31, 33, 37-43, 45-48, 50-52, 56-57.                  (6)
```

Together with the original 24 propagation closures and two polynomial identities, (6) gives the
`2 + 51 + 5` split stated above.

Across the 58 plane records the test reconstructs 1,746 nonzero outer rows and 616 nonzero
stretching monomials. The deterministic propagation trace has 378 steps. The complete canonical
serialization of supports, bases, rows, stretching polynomials, propagation traces, zero sets,
and residual polynomials has SHA-256

```text
f27390c5bf01c7344d10418b9a8cd2f5a6c612394f42c54ce2c595e705ee36c3. (7)
```

## The common 12-point ladder

The remaining five supports are not unrelated accidents. Let

```text
a=(0,0,1)
```

and take either the axis step `b=(0,1,0)` or the face-diagonal step `b=(1,-1,0)`. Define the
12-point ladder

```text
L(a,b)={a,2a}
       union {b+j a: -2 <= j <= 2}
       union {2b+j a: -2 <= j <= 2}.                     (8)
```

Every residual support is `L(a,b)` with one of three two-point hole templates removed:

```text
H1={2b-a,2b+a},
H2={2a,2b},
H3={b-2a,b+2a}.                                          (9)
```

The exact correspondence is

```text
index   step b       holes
  8     axis         H1
 17     axis         H2
 34     diagonal     H1
 44     diagonal     H2
 49     diagonal     H3.
```

For the axis metric, the `H3` realization is cube-rotation equivalent to `H1`, so it does not add
a sixth orbit. For the diagonal metric it is distinct. The regression constructs (8) and (9)
from integer vector addition, checks every support equality, and checks the primitive support
normal.

## Exact closure of indices 8, 34, and 49

After propagation, each of these three systems is linear in the 20 signed planar coordinates:

```text
M(B,conjugate(B)) A=0.                                  (10)
```

Rows below are numbered from zero after identically zero rows have been deleted. Capital letters
denote Hermitian conjugates. For indices 8 and 34 put

```text
x=B_a,  y=B_(b-a),  z=B_(b+a),  X=conjugate(x),
Y=conjugate(y), Z=conjugate(z),  D=xy-zX.
```

For index 49 use `x=B_b`, `y=B_(b-a)`, `z=B_(b+a)` and the same capital convention, and put
`D=xY-zX`.

The following Cramer certificates avoid every hidden genericity assumption. In each row of the
table, let `R` be the indicated 14 rows and `C` the indicated 14 columns of `M`; `Q=det M[R,C]`.

```text
index  rows R                              columns C
8,34   0-11,13,14                         0,1,2,3,5,7,8,11,12,14,16,17,18,19
49     0-3,5-14                           0,1,2,3,4,8,9,10,11,15,16,17,18,19
```

Direct sparse determinant expansion gives the fully factored denominators

```text
Q8  = 2250167726112768 z^5 y^5 (xy-zX)(xZ-XY),
Q34 = 36147354243125699288236032 z^5 y^5 (xy-zX)(xZ-XY),
Q49 = -30660702259794119931985920 z^5 y^4 Y^3 (xY-zX).  (11)
```

For every column outside `C`, the 15 by 15 determinant obtained by appending the stretching row
and that column is identically zero. Equivalently, if `N_j` is the Cramer numerator obtained by
replacing column `j` of `M[R,C]^T` with the restriction of the stretching row, then the exact
polynomial row-module identity is

```text
Q S = sum_(j in R) N_j R_j.                              (12)
```

The test expands all three determinants and all 18 augmented determinants over the integer
polynomial ring. Therefore (12) proves `S=0` wherever `Q` is nonzero, with no numerical rank
decision.

The factors of (11) are covered without division. For 8 and 34, exact-support endpoint rows give
`y=0` if and only if `z=0`; on that branch the stretching polynomial is identically zero. For 49
the Hermitian-mate endpoint rows give the same equivalence and conclusion. It remains to take
`y,z` nonzero and `D=0`.

If `x=0`, one outer row reduces respectively to

```text
 11 conjugate(A_(b-2a)) Y=0,   index 8,
-56 conjugate(A_(b-2a)) Y=0,   index 34,
 76 conjugate(A_(2b-a)) Y=0,   index 49.                 (13)
```

Each displayed `A` is a generic-forced endpoint and hence nonzero under exact support; `Y` is
nonzero on this branch. Thus (13) is a contradiction. If `x` is nonzero, impose `D=0` and its
Hermitian mate by the Laurent substitutions

```text
8,34: z=xy/X, z-bar=XY/x,
49:   z=xY/X, z-bar=Xy/x.
```

The remaining row-module identities collapse to

```text
21 xX S = -X^3 R8 - x^3 R9,                              index 8,
 9 xX S = -X^3 R8 - x^3 R9,                              index 34,       (14)
```

and, for index 49,

```text
36 xX y^2 Y^2 S
 = -y^3 X^4 R5 +4y^3 X^3Y R6 +4x^2 yXY^3 R7 -x^3XY^3 R8
   -xy^3X^3 R9 +4xy^3X^2Y R10 +4x^3yY^3 R11 -x^4Y^3 R12. (15)
```

Every multiplier on the left of (14)--(15) is proved nonzero before it is used. The committed
test verifies these Laurent-polynomial identities column by column. Equations (11)--(15) exhaust
all branches and prove `S=0` for indices 8, 34, and 49.

## Exact-support exclusion for index 44

Write

```text
x=B_a, y=B_(b-a), w=B_b, z=B_(b+a)
```

and again use capitals for conjugates. Forced endpoint rows first show that `x,y,z` are
simultaneously zero or simultaneously nonzero. In the zero case another forced row gives `w=0`,
and every stretching monomial vanishes.

On the nonzero branch, the reconstructed 24 by 20 matrix has four literal zero columns
`e6,e9,e10,e13` in its kernel and the polynomial kernel vector

```text
-Z e5-Y e7+y e12+z e14.                                 (16)
```

Since `z` is nonzero, these five vectors are independent. All use only unforced columns. Thus the
rank is at most 15, and deleting any one of the 12 forced columns leaves rank at most 14.
Consequently an exact-support kernel vector can exist only where the full rank is at most 14: if
the rank were 15, the five displayed vectors would span the kernel and every forced coordinate
would be zero. Two explicit 15 by 15 Fitting minors, using columns

```text
0,1,2,3,4,5,7,8,11,12,15,16,17,18,19,
```

factor exactly as

```text
17116895955581678282342400 x Y y^4 z^7 (85w^2+152zy),
-166278417854222017599897600 x w Y y^4 z^6 (5x^2+7zY). (17)
```

Their row sets are respectively `0,1,2,3,5,6,7,10,11,12,13,14,15,17,19` and
`1,2,3,5,6,7,8,10,11,12,13,14,15,17,19`. The test expands both sparse determinants exactly.
All monomial factors in (17) are nonzero on this branch, so the two core factors and their
Hermitian conjugates vanish:

```text
85w^2+152zy=0,       5x^2+7zY=0.                         (18)
```

Taking absolute values in (18) gives

```text
119 |w|^2=152 |x|^2.                                    (19)
```

Fourier translation along the independent `a,b` directions makes `x,w` positive real. Equations
(18) then make `y,z` real. Homogeneous amplitude scaling sets `x=1`, so every point on this locus
has the exact parametrization

```text
y=t,  z=-5/(7t),  w=sqrt(152/119),  t real and nonzero. (20)
```

Because the specialized matrix is real, split `A` into real and imaginary sectors. In the
positive-mode order

```text
a,b-2a,b-a,b,b+a,b+2a,2b-2a,2b-a,2b+a,2b+2a,
```

the forced positions are `1,5,6,7,8,9`. The real sector has the two kernel vectors `e0,e3`.
The rows `0,2,3,5,6,7,10,11` and columns `1,2,4,5,6,7,8,9` have pivot determinant

```text
-206561083392000000/(343t),                              (21)
```

so its rank is exactly eight and those two vectors span its kernel. The imaginary sector has
kernel

```text
span{e0,e3,(0,0,-7t^2/5,0,1,0,0,0,0,0)}.
```

Rows `0,2,3,5,6,7,11` and columns `1,2,5,6,7,8,9` have determinant

```text
203843174400000 sqrt(4522) (7t^2+5)/(40817t^3),          (22)
```

which is nonzero for real nonzero `t`. Its rank is exactly seven and the displayed three vectors
span its kernel. Every vector in either sector has all six forced coordinates zero. This
contradicts exact support, so index 44 has no exact-support point on its nonzero branch.

## The exact index-17 field and the occupied obstruction

Index 17 is different. For its axis ladder with holes `H2`, take `n=(1,0,0)` and list the ten
positive modes and plane coordinates as follows. The table gives the real scalar `a_k` in
`A_k=i a_k` and the real normal coordinate `B_k`.

```text
k          a_k          B_k
a          1             1
b-2a       1408/243      0
b-a        49984/2187    1
b          0             1
b+a        0            -27/44
b+2a      -32/9          0
2b-2a      1936/729      0
2b-a       1408/243      0
2b+a      -32/9          0
2b+2a      1             0
```

Hermitian conjugation defines the negative modes. Every positive coefficient has `(A_k,B_k)`
nonzero. Reconstructing all 60 signed actual-absent characters and both plane-basis covectors at
each gives 120 exact zeros, while the stripped plane-basis normalization is

```text
S_stripped=-71 i/22.                                    (23)
```

An independent Cartesian reconstruction uses

```text
u_k=(B_k,-i a_k k_z,i a_k k_y).                          (24)
```

It checks exact divergence freedom, Hermitian reality, all 20 occupied signed coefficients, and
all 120 real Hermitian derivatives. It builds curl, convolution, and Leray projection in Cartesian
coordinates rather than reusing the plane rows. Under the physical convention
`S=<curl u,curl P(u cross curl u)>`, it gives

```text
S=71/22.                                                 (25)
```

The sign difference between (23) and (25) is exactly the Fourier `i` in curl, not a numerical or
normalization ambiguity.

The actual-absent equations are not the occupied stationarity equations. At occupied mode `b`,
take the Hermitian direction whose positive coefficient is `i(0,0,1)`. With
`E=||curl u||^2/2` and the committed positive-Laplacian dissipation normalization, direct exact
reconstruction gives

```text
DE(h)=0,  DD(h)=0,  DS(h)=-71/22.                        (26)
```

Thus the field fails stationarity even along the joint `E,D` tangent space. It is a genuine
nonzero-stretching solution of the outer equations, but not a constrained extremizer.

All its wavevectors have first coordinate zero. It is therefore a 2D3C field: three velocity
components depending on only two spatial variables. That invariant Navier--Stokes class is
globally regular by the two-dimensional vorticity mechanism. The exact datum exposes the limit of
the outer-equation sieve; it cannot supply a three-dimensional singularity and is not a Clay
solution.

## Discovery provenance

Computer algebra was used only to discover compact certificates, then removed from the runtime
proof. The sealed exploratory source/output SHA-256 pairs were

```text
row modules   03c9ea7473c12324512eb23f566b86069ade71a7a349ed9e52547130b2d4116e
              770cb95641aab48b225ecd40632b8ef6f5c3657c531be6d3f11e44abc46d749c
Fitting scan  dac8e5b1ed9660cd264a6c0cf5af9cd906105a9d1e7e3144b28ba97fc4e8ce8d
              0a1e97b2d524e578a99e6b531272a048e500a835f1d9d475c89d9d330f70515b
sector scan   c6a772f7120e0e595ddc1e60127ad34aca6a0836e24df6c57b61b8cdd4aca61b
              29fdc2183128b1af3fc516011f6d2762e0c67747c513e5e2ae60c869bb7edeec
Cartesian     fc10806bd1d7bdc82eacad962c2691d259d215f39b649a7ae8776900af753be1
              5570f162e4d958cc6f5b043d8936eb30686411a6ba7b8330593d3166d9821397
```

These hashes are provenance only. The committed regression independently reconstructs and
verifies the exact identities with `Fraction` arithmetic and a small sparse polynomial
determinant evaluator. It imports no CAS and reads no discovery artifact.

## Proper and improper cube symmetries

The exhaustive classifier quotients by the 24 proper signed coordinate permutations. This does
not omit a mirror copy of a Hermitian support. Given an improper signed permutation `Q`, the
matrix `R=-Q` is proper. For every representative pair `{k,-k}`,

```text
{Qk,-Qk}={Rk,-Rk}.                                       (27)
```

Therefore proper and improper cube actions generate exactly the same images after passing to
positive Hermitian representatives. The test verifies this equality for all 58 supports and all
24 paired proper/improper matrices, as well as their determinants `+1` and `-1`.

On vector coefficients an improper transformation changes the orientation sign of the normal
coordinate, but this is again an invertible sign change. The outer equations and the conclusion
`S=0` are invariant. Equation (27) is only a symmetry-completeness statement; it does not identify
the axis and diagonal ladders, whose primitive normals have different Euclidean lengths.

## Reproduction and scope boundary

Run the committed certificate from the repository root:

```bash
uv run pytest -q tests/test_bandwidth_two_ten_rank_two_frontier.py
```

The test reads the 63 sorted masks committed in
`tests/test_bandwidth_two_ten_rank_three_obstruction.py`, verifies that the first 58 and only the
first 58 have rank two, and reconstructs every support, generic restriction, plane basis, actual
absent row, stretching polynomial, and propagation trace. It then expands the Cramer and Fitting
determinants, checks every denominator branch, verifies both index-44 sector kernels and pivot
minors, and performs both index-17 reconstructions. It does not read `/tmp`, a discovery ledger,
a generated certificate, or a CAS cache.

The logical boundary is exact. This certificate completely classifies the 58 specified finite
bandwidth-two rank-two outer systems: 57 force `S=0`, while index 17 has the explicit nonzero value
(25). It also proves by (26), rather than inference from absent modes, that this datum is not
occupied-stationary. Nothing here treats arbitrary support, Fourier tails, three-dimensional
dynamics, scale-uniform Sobolev control, or a blowup mechanism. The lone nonzero field is 2D3C and
globally regular. This finite exact classification is not a proof of the Clay Navier--Stokes
problem.
