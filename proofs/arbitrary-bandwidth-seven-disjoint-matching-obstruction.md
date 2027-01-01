# The `t=0` disjoint-matching seven-mode obstruction

## Scope

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. Assume that `K`
has seven positive antipodal representatives, spans `R^3`, and contains a
noncollinear triad `p+q+r=0`. This note treats only the `t=0 disjoint matching`
normal form

```text
a+b=p-q,                 c+d=p-r,                         (1)
```

where `a,b,c,d` are four distinct off-plane representatives. It proves the
following narrow statement.

**Theorem.** Under (1), if both transverse components of `DS(u)` vanish at
every actual-absent character, then `S(u)=0` or exact support is contradicted.

This does not prove the arbitrary-seven theorem. In particular it does
not treat `SS/OS+spare`, star/path representation graphs, `t=1/2`
spare-breaking, or the `t=3` rank-raiser case. It has no implication for
infinite support, evolution, regularity, or the Clay Millennium problem.

## Exact coordinates and local inputs

Use `(a,p,q)` as a formal basis. Then

```text
p=(0,1,0),       q=(0,0,1),       r=(0,-1,-1),
a=(1,0,0),       b=(-1,1,-1),
c=(alpha,beta,gamma),
d=(-alpha,2-beta,1-gamma),          alpha!=0.              (2)
```

The nonzero condition on `alpha` is precisely the rank-three condition. Write

```text
(A,P,Q,X,Y,C)=(|a|^2,|p|^2,|q|^2,2a.p,2a.q,2p.q).         (3)
```

We use three already proved local facts.

1. A noncollinear singleton absent pair whose two input shells and output
   shell are pairwise distinct forces both exact-supported coefficients into
   its real pair plane, complexified.
2. Two distinct directed pair planes through one supported mode contradict
   exact support. A connected two-sided plane-label component is planar.
3. A nonzero positive-semidefinite quadratic form in a shell-row space
   separates that space from the positive-definite Gram cone.

All pair fibers below are unordered, include repeated inputs, retain both
signs, and exclude zero and occupied outputs before a singleton inference is
made.

## The finite additive arrangement

Every signed supported mode in (2) has the affine form

```text
h+n*c,                    n in {-1,0,1},                  (4)
```

with integral planar `h`. Pair sums have `n in {-2,-1,0,1,2}`. Compare every
pair sum with every other pair sum, every signed supported mode, and zero. If
the two `n` values differ, equality fixes `(alpha,beta,gamma)` rationally. If
they agree, equality is structural or impossible. Thus every nonstructural
collision, occupied output, zero mode, repeated-input coincidence, or
antipodal duplication belongs to one finite affine arrangement.

The exact reconstruction in the regression gives

```text
331  raw parameter points,
226  exact-support-valid points with alpha!=0.             (5)
```

Its valid-point distribution is

```text
alpha = +-1:       41 each,
alpha = +-2,+-1/2: 28 each,
alpha = +-3,+-1/3:  8 each.                               (6)
```

We first work on the complement of this arrangement. Every block named below
is therefore literally singleton and actual-absent.

## The unprotected old difference

The two matchings in (1) protect `p-q` and `p-r`. The remaining old difference
`q-r` is unique. If its three shells are pairwise distinct, its block forces
the coefficients at `q,r` into the old plane and kills the only active triad
on the noncollision stratum. Hence only its three nongeneric alternatives need
consideration. Put

```text
R=|r|^2=P+Q+C,       T=|q-r|^2=P+4Q+2C.                   (7)
```

If `T=Q!=R`, the old-plane label at `r` forbids every off-plane label there.
Both signs of `a+-r` and `b+-r` are singleton, so this forces

```text
A=B=R,       C=-(P+3Q)/2,       R=(P-Q)/2.                (8)
```

Positive definiteness of the old Gram gives

```text
4PQ-C^2=(P-Q)(9Q-P)/4>0,
```

so `Q<P<9Q`. But `a+b=p-q` and the triangle inequality give

```text
(3P+5Q)/2=|p-q|^2=|a+b|^2<=4R=2(P-Q),
```

which requires `P>=9Q`, a contradiction.

If `T=R!=Q`, the old-plane label at `q` similarly forces
`|c|^2=|d|^2=Q`. Now `C=-3Q`, positive definiteness gives
`P>9Q/4`, while

```text
4P-5Q=|p-r|^2=|c+d|^2<=4Q
```

gives `P<=9Q/4`. Therefore the only remaining case is

```text
Q=R,                       C=-P.                          (9)
```

The old triad is equal-shell if also `P=Q`; that branch already has zero
stretching. Below take `P!=Q`.

## Noncollinear cross pairs

Assume first that no endpoint from `{a,b}` is collinear with an endpoint from
`{c,d}`. Both signs of all four cross pairs are unique. Whenever their input
norms differ, the opposite-sign lemma supplies a two-sided plane edge. The
resulting graph is `K_(2,2)` with precisely the equal-shell edges removed.

All four off-plane vectors cannot lie in one plane: such a plane would contain
both independent sums `a+b=p-q` and `c+d=p-r`, hence it would equal the old
plane, contrary to the modes being off-plane. The only disconnected shell
patterns are therefore:

1. all four norms equal;
2. one norm class of size three and one singleton;
3. two cross-matched norm classes of size two.

The `3+1` patterns are impossible. If the singleton is `a` or `b`, its
opposite-sign old block connects it to `r`, while its two cross edges connect
it to both `c,d`. That component contains `r` and `c+d=p-r`, hence also `p`
and the old plane. The cases with singleton `c` or `d` are symmetric, using
`q` and `a+b=p-q`.

### The cross-matched patterns

Both signs at `r` imply that one of `a,b` has shell `Q`; both signs at `q`
imply the same for one of `c,d`. In a cross-matched pattern, each protector
pair consequently has one `Q`-shell endpoint and one endpoint on a common
shell `v!=Q`.

Each protector component contributes exactly one directed label at `p`.
There cannot be two because `det(p,a,b)` and `det(p,c,d)` are nonzero. If
there were none, then either both endpoints would satisfy their output-shell
equality, whose sum is positive, or the `v` endpoint would have shell `P` and
the `Q` endpoint would satisfy `Q+2x.p=0`. The other endpoint would then have
`2y.p=3P+Q>2P`, contradicting Cauchy because `|y|^2=P`. Thus the two selected
cross-component planes at `p` agree.

The off-shell-to-old components give the following complete table. The last
column lists the possible `alpha` values after intersecting with the four
`p`-plane equations

```text
gamma=0,       gamma=1,       gamma=alpha,       gamma=alpha+1.   (10)
```

| `Q`-shell endpoints | component equations | possible `alpha` |
| --- | --- | --- |
| `a,c` | `beta=2`, `gamma=2alpha+2` | `-1,-1/2,-2,-1` |
| `b,d` | `beta=-alpha`, `gamma=-alpha-1` | `-1,-2,-1/2,-1` |
| `a,d` | `beta=0`, `gamma=2alpha-1` | `1/2,1,1,2` |
| `b,c` | `beta=2-alpha`, `gamma=2-alpha` | `2,1,1,1/2` |

Every point in this table lies in the finite arrangement.

### The all-equal pattern

Now impose

```text
A=B=|c|^2=|d|^2=Q=R.                                     (11)
```

As above, each protector component has exactly one `p` label. Add the two
output-shell equalities for the inactive endpoints to the five rows in (11).
For the four possible active endpoint pairs, every `6x6` minor has the shown
unit factor. Saturating by that factor gives the displayed reduced Groebner
basis:

| active pair | plane equation | common unit factor | saturated basis |
| --- | --- | --- | --- |
| `a,c` | `gamma=0` | `alpha+1` | `beta, alpha-1` |
| `a,d` | `gamma=1` | `alpha-1` | `beta-2, alpha+1` |
| `b,c` | `gamma=alpha` | `alpha-1` | `beta-1, alpha+1` |
| `b,d` | `gamma=alpha+1` | `alpha+1` | `beta-1, alpha-1` |

The four saturated points are in the finite arrangement. The only continuous
loci are one endpoint swap of

```text
alpha=-1,                 gamma=0.                        (12)
```

On (12), put `t=Q/P`. The all-equal rows give

```text
(A,P,Q,X,Y,C)/P=(t,1,t,beta,beta-2-t,-1).                 (13)
```

Away from the additive breakpoints, the inactive `p` equations give either
`t=beta-3` or `t=-beta`. In the first case the leading `2x2` Gram minor is

```text
-[(beta-2)^2+8]/4<0.
```

In the second it is `-beta(beta+4)/4`, so positivity could only occur for
`-4<beta<0`; there the full determinant is

```text
(beta^3-2beta^2+11beta-4)/4<0,
```

because the cubic is strictly increasing and its value at zero is negative.
Thus no noncollision point on (12) has a positive-definite Gram.

## Endpoint-collinear loci

Endpoint swaps reduce the four possible collinear cases to

```text
c=lambda*a,       beta=gamma=0,       lambda!=0,+-1.       (14)
```

The exclusions are rank loss and duplicate antipodal support. The old-shell
argument still gives (9). At `p`, only the planes from `a,c` can agree; the
other three determinants are `-1,-lambda,lambda+1`. Hence `b,d` are inactive.

The noncollinear cross inequality edges are `a-d,b-c,b-d`. Component
planarity permits exactly three shell patterns:

```text
A=B=|d|^2=Q,     |c|^2!=Q;                               (15a)
B=|c|^2=|d|^2=Q, A!=Q;                                   (15b)
A=|d|^2=s,       B=|c|^2=lambda^2*s=t,                   (15c)
```

with exactly one of `s,t` equal to `Q` in (15c). In (15a), the component
`q-c-b` contains

```text
p=q+b+c/lambda,
```

and forces an off-plane mode into the old plane. In (15b), the component
`r-a-d` contains `p=r+lambda*a+d` and gives the same contradiction.

For (15c), first suppose both inactive `p` blocks use their output-shell
equalities. The two `6x6` determinants are

```text
(lambda^2-1)(5lambda^2-13lambda+2),
-(lambda^2-1)(2lambda^2-13lambda+5).                      (16)
```

At each of the four quadratic roots, the normalized `A` entry is strictly
negative. For the first quadratic this follows from

```text
A=25(2-lambda)/(23lambda-22),
```

with the small root below `22/23` and the large root above `2`; the reciprocal
argument gives the second quadratic.

If `s=Q` and `t=P`, the determinant is

```text
lambda(lambda^3-6lambda^2+2lambda-3).                     (17)
```

Positive definiteness requires `lambda^2=P/Q<4`. The cubic is negative for
`lambda<=0`; for `0<=lambda<=2`, use `lambda^3<=2lambda^2` to bound it by
`-4lambda^2+2lambda-3<0`. Hence (17) cannot vanish in the positive-definite
range. The reciprocal case `t=Q,s=P` has determinant

```text
-(3lambda^3-2lambda^2+6lambda-1).                         (18)
```

Its cubic is strictly increasing and has its unique zero in `(0,1/2)`, while
positive definiteness requires `|lambda|>1/2`. This closes (14) without a
division by a variable factor.

## Exact finite closure

At each of the 226 valid arrangement points, the regression reconstructs the
complete signed support, all unordered pair fibers with repetition, every
noncollinear two-sided generic singleton edge, every maximal compatible plane
set, and all three nongeneric shell choices for each excluded edge. It does
not use old-triad killing to prune the graph, so its closure is conservative.
The totals are

```text
11,590  maximal compatible plane sets,
   878  terminal Gram row spaces,
   864  spaces with exact nonzero PSD separators,
    14  open spaces.                                      (19)
```

The normalized manifest SHA-256 is

```text
d390e56db32ed424c3af2bc00039129c84327c2c61649e47e77d9e64d77859ec
```

A literal `2^15` traversal independently agrees with the maximal-set
algorithm on an open point. The 14 open spaces are exactly

```text
alpha=-1, gamma=0,
beta in {-2,-1,1,3/2,2,4,5},                              (20)
```

and their `c<->d` partners. The pair swap acts by `beta -> 3-beta`, reducing
the six noncentral cases to `beta=-2,-1,1`. At `beta=3/2`, (13) has `t=1`, so
every supported representative has the same shell and every active triad has
zero stretching.

For the other three representatives, positive definiteness of (13) is

```text
beta=-2: t>(5+sqrt(57))/2,
beta=-1: t>4,
beta= 1: t>1.                                             (21)
```

Here is a first-principles reconstruction of the remaining tensor rows. For
any nonzero mode `x`, put

```text
Pi_x(y)=|x|^2*y-(x.y)*x.                                  (22)
```

Write `R_K(w)` for the complete unordered signed-input fiber at pair sum `w`.
The fibers, reconstructed with repetition, give

```text
R_K(r-d)={{r,-d}},        R_K(r+b)={{r,b}},
R_K(p+b)={{p,b}},         R_K(p+d)={{p,d}}.               (23)
```

All four sums are nonzero and unoccupied. The last two blocks have input
shells `1,t` and output shell `t+4-beta`, so they are generic throughout the
positive-definite intervals (21). They force the coefficients at `b,d` onto

```text
F_b=Pi_b(p),              F_d=Pi_d(p).                    (24)
```

These are lines in one plane because `b+d=(3-beta)p`. At the target `r`, use
the transverse basis

```text
E_0=Pi_r(a),              E_1=Pi_r(p).                    (25)
```

It is a basis because `det(r,a,p)=-1` in the formal coordinates and the Gram
matrix is positive definite. Set

```text
k_d=d-r,       h_d=Pi_(k_d)(p),
k_b=-r-b,      h_b=Pi_(k_b)(a).                           (26)
```

The reference vectors in (26) are not collinear with their output modes, so
both variations are nonzero. For three mode-vector pairs whose modes sum to
zero, the stripped tensor is

```text
T((x,u),(y,v),(z,w))
 = |x|^2*((u.z)*(v.w)-(u.w)*(v.z)).                        (27)
```

This is exactly `|x|^2 u.[v cross (z cross w)]`. Sum (27) over all six
permutations and define the two covectors on the coordinates `(E_0,E_1)` by

```text
C_d[i] = sum_(sigma in S_3)
  T(sigma((k_d,h_d),(r,E_i),(-d,F_d))),
C_b[i] = sum_(sigma in S_3)
  T(sigma((k_b,h_b),(r,E_i),( b,F_b))).                   (28)
```

Thus (28) is the complete symmetrized `DS` tensor, not a stored determinant
payload. Write `f=t^2-5t-8`. Exact polynomial expansion gives

```text
beta=-2:
  C_d=(9/4)t(2t-3)f * (t-7,2),
  C_b=3t(t-4)f * (3t-16,-4),

beta=-1:
  C_d=(3/2)t(t+1)(t-1)(t-4) * (3(t-4),5),
  C_b=9t(t+1)(t-3)(t-4) * (t-4,-1),

beta=1:
  C_d=(9/2)t^3(t-1) * (t,1),
  C_b=3t^2(t-1)^2 * (3t-4,-1).                            (29)
```

Consequently the exact determinants, including normalization, are

```text
beta=-2: (-135/2)t^2(2t-3)(t-4)(t-6)(t^2-5t-8)^2,
beta=-1: (-108)t^2(t+1)^2(t-1)(t-3)(t-4)^3,
beta= 1: (-54)t^5(t-1)^4.                                (30)
```

For `beta=-2`, the lower endpoint in (21) is the positive root of `f` and is
strictly greater than `6`; every determinant factor in (30) is therefore
nonzero. For `beta=-1` and `beta=1`, this follows directly from `t>4` and
`t>1`. Individual covector components in (29) may vanish--for example,
`C_d[0]=0` at `beta=-2,t=7`--but the nonzero determinant still makes the two
covectors independent.
Exact support makes the scalar coefficients on the one-dimensional lines
`F_d,F_b` nonzero. The two actual-absent equations are consequently
independent covectors on `u_r`, forcing both coordinates in (25) to vanish.
This contradicts exact support. The regression derives every entry in (29)
from (23)--(28), checks the determinant constants in (30), and separately
retains the integer fixture ratios `t=37,13/2,27/2` as direct sign checks.

Equations (5)--(30) exhaust the disjoint-matching normal form. All other
seven-mode protector topologies listed in the scope remain open.
