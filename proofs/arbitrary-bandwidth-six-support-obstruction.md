# An arbitrary-bandwidth obstruction through six representative modes

## Scope and theorem

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. Choose one mode from each antipodal
pair as a positive Hermitian representative, and suppose that the real span of `K` has dimension
three. Define the actual-absent characters by

```text
A(K) = (-(K+K)) \ (K union {0}).
```

Since `K=-K`, the set is unchanged if the leading minus is removed. The minus records that a
supported pair summing to `w` contributes to the derivative at character `-w`.

**Theorem.** If `K` has at most six positive Hermitian representative modes and both transverse
components of `DS(u)` vanish at every character in `A(K)`, then

```text
S(u)=0.
```

There is no Fourier-bandwidth bound. This is an outer necessary-system theorem for exact finite
support. It does not solve the occupied equations, classify full stationarity, pass to infinite
support, describe dynamics, or prove regularity or blowup. It does not solve the Clay Millennium
problem.

The results through five representatives are proved in the adjacent arbitrary-bandwidth files.
It therefore suffices to treat exactly six pairs.

## Local inputs and the chosen triad

The proof uses the three exact inputs recorded in the five-pair proof.

1. A generic unique block is an absent output with one noncollinear pair representation whose
   two input lengths and output length are pairwise distinct. Its two transverse outer equations
   put both supported coefficients into the complex plane of the pair.
2. Two planar coefficients kill the complete symmetrized stretching contribution of their
   active triad.
3. If generic blocks put one exact nonzero coefficient in two distinct planes through its
   wavevector, divergence freedom makes that coefficient zero. Exact support is contradicted.

Every non-equal-shell noncollinear triad has at least two generic differences. This is the
support-independent Gram calculation in the five-pair proof. Fix such a triad and label it

```text
p+q+r=0,                  L=span_R{p,q}.
```

Choose two generic differences, say `d=p-q` and `e=p-r`. If either remains absent and uniquely
represented, its generic block kills this triad. A surviving triad must protect both differences.
There are three additional antipodal pairs. Let `t` be the number of their representatives in
`L`; this is independent of the representative signs.

Occupied outputs, old-plus-extra representations, extra-plus-extra representations, repeated
inputs, and all signs are included below. An extra mode that occupies a planar difference or
pairs with a planar mode to represent it is planar. Two off-plane inputs can represent a planar
output only when their normal components cancel.

## The exact finite shell lemma

Several branches reduce to a finite formal additive core. The following exact procedure is used
as a lemma, not as a bounded-wave-number search.

Choose a formal rank-three basis `(a,p,q)`. Its Gram data use one convention throughout:

```text
g=(A,P,Q,X,Y,C)=(|a|^2,|p|^2,|q|^2,2a.p,2a.q,2p.q),
|alpha*a+beta*p+gamma*q|^2
 = alpha^2*A+beta^2*P+gamma^2*Q
   +alpha*beta*X+alpha*gamma*Y+beta*gamma*C.               (1)
```

For a specified formal core, reconstruct the complete signed support and every unordered pair
sum, including repeated inputs. Retain every noncollinear absent output having one
representation. Such an edge may stay generic only if its plane normal conflicts with no other
generic edge at a shared exact-supported mode and it does not put two old triad coefficients in
`L`. Extend every compatible generic set to a maximal one. Every remaining edge must be
non-generic, so at least one of

```text
|x|^2=|y|^2,     |x+y|^2=|x|^2,     |x+y|^2=|y|^2         (2)
```

holds. Each is a rational linear row in `g`. Branch on the three rows, reduce exactly over the
rationals, discard rank six, and deduplicate the terminal row spaces.

This is exhaustive. If an actual generic set is not maximal, extend it; the actual Gram vector
satisfies every nongeneric row imposed outside that maximal extension. A nonzero positive
semidefinite matrix in the row space separates the terminal Gram subspace from the positive
definite cone. The regression constructs and verifies each separator. Remaining spaces are
handled explicitly below. Equation (1) is also checked against direct integer vectors, including
the Gram determinant identity, so no factor-of-two convention is implicit.

Because the cores are formal integer combinations, this lemma has no bandwidth parameter.

## Case `t=0`: three off-plane protectors

Each protected planar difference needs two off-plane inputs. Two two-element subsets of three
extras share an input. After relabeling the extras and changing their representative signs, the
two representations have exactly one of the forms

```text
same sign:       a+b=p-q,        a+c=p-r,                  (SS)
opposite sign:   a+b=p-q,       -a+c=p-r.                  (OS)
```

Representations using disjoint extra pairs would need four extras. An occupied, old-plus-extra,
or repeated-extra protection is planar and belongs to another value of `t`. Thus `SS` and `OS`
are the complete zero-planar normal forms.

### Same-sign core

Use

```text
p=(0,1,0), q=(0,0,1), r=(0,-1,-1),
a=(1,0,0), b=(-1,1,-1), c=(-1,2,1).
```

The shell lemma finds 12 unique edges, 15 maximal compatible generic sets, and 39 distinct
terminal spaces, all of rank five. Thirty-six have exact positive-semidefinite separators.
There are three positive-definite rays. In the doubled-dot convention (1), they are

```text
lambda*(11,5,11,14,-19,-11),
lambda*(5,11,5,14,-7,-11),
lambda*(11,5,5,14,5,1),                  lambda>0.          (3)
```

Their determinant is `27*lambda^3/2`. They are genuine Euclidean cores and must not be discarded
by a shell census. At `lambda=6`, exact integer realizations and one restricted singleton outer
row for each are:

| ray | `(p,q,r ; a,b,c)` | absent character `k`, transverse `h` | surviving row |
| --- | --- | --- | --- |
| 1 | `(-5,-2,1),(4,7,1),(1,-5,-2) ; (-7,-4,-1),(-2,-5,1),(1,7,4)` | `k=(-11,-11,-2)`, `h=(1,1,-11)` | `71280 U_{-a}U_q=0` |
| 2 | `(-7,-4,1),(2,5,1),(5,-1,-2) ; (-5,-2,-1),(-4,-7,1),(-7,-1,4)` | `k=(-14,-5,5)`, `h=(-5,0,-14)` | `71280 U_{-c}U_{-p}=0` |
| 3 | `(-5,-2,1),(-2,1,-5),(7,1,4) ; (-7,-4,-1),(4,1,7),(-5,1,-2)` | `k=(-14,-5,-5)`, `h=(5,0,-14)` | `-71280 U_{-a}U_r=0` |

For every row the two named signed inputs sum to `-k`. The six generic unique blocks first put
one scalar amplitude at each signed mode into its own forced plane; their normals form a
three-plane perfect matching, not one common plane. The displayed coefficient is a direct sum
of all six tensor permutations in primitive real transverse bases. Exact support makes both
factors nonzero, so every ray is impossible. This corrects the earlier census: the same-sign
core has exactly three positive-definite terminals, not zero.

### Opposite-sign core

Replace the last extra by `c=(1,2,1)`. The shell lemma finds 15 unique edges, 14 maximal
compatible sets, and 24 terminal spaces. Twenty-three have exact positive-semidefinite
separators. The only positive-definite terminal is the five-shell family

```text
|a|^2=|b|^2=|c|^2=|q|^2=|r|^2=Q,     |p|^2=P,
p.q=-P/2,       a.p=0,       a.q=-(Q+2P)/2,                (4)
```

whose Gram determinant is

```text
P*(3Q^2-5PQ-4P^2)/4.
```

Positive definiteness therefore requires `Q/P>(5+sqrt(73))/6>13/6`. In the exact gauge

```text
p=(u,0,0),
b=(3u/2,v,0),       c=(3u/2,-v,0),
a=(0,w,z),
v^2=Q-9P/4,         wv=P-Q/2,          w^2+z^2=Q,
```

the two equal-shell unique blocks `{a,c}` and `{a,-b}` have common transverse direction
`W=(0,z,v-w)`. Put

```text
e0=(1,0,0),             e1=(0,1,-w/z).
```

Rank three gives `z!=0`, so `(e0,e1)` is a basis of `a`-transverse coefficients. A direct
six-permutation tensor expansion, before any cancellation, gives the two numerator covectors in
the basis `(e0,z*e1)` as `(X,Y)` and `(-X,Y)`. Reducing only by the two shell relations in (4)
gives

```text
X=-(9/2)u^2*z*(Q-P),        Y=3u*(Q-P)*K,
K=v*z^2-w*(3Q/2-P),         vK=Q*(6Q-13P)/4.
```

Thus, after removing the common nonzero factor `3u*(Q-P)/z`, the actual two covectors in
`(e0,e1)` are

```text
-(3/2)u*z^2*x + K*y=0,
-(3/2)u*z^2*x - K*y=0,
K=v*z^2-w*(3Q/2-P),       vK=Q*(6Q-13P)/4.                 (5)
```

Their determinant is `+3u*z^2*K`. Here `u,v,z,K` are nonzero on the positive-definite range:
`Q/P>(5+sqrt(73))/6>13/6` gives `Q>P` and `6Q-13P>0`. Adding and subtracting (5) therefore forces
both coordinates of the exact-supported coefficient at `a` to vanish. The exact regression
constructs the two covectors from the trilinear tensor over `Q[u,v,w,z]` and verifies all three
reductions by ideal-membership certificates; the scalar factor is not checked in isolation.
Thus the opposite-sign core is impossible.

## Case `t=1`: one planar and two off-plane extras

The two off-plane extras can protect at most one planar difference; write that representation

```text
a+b=p-q.
```

If the planar extra protects the second selected difference `p-r`, its complete occupied,
old-plus-extra, and repeated-input list is, up to sign,

```text
p-r,  2p-r,  p-2r,  2p,  -2r,  (p-r)/2.                  (6)
```

The half mode is retained only when it is a lattice vector. The six formal cores have respectively

| protector | unique edges | maximal compatible sets | terminal spaces |
| --- | ---: | ---: | ---: |
| `p-r` | 16 | 14 | 27 |
| `2p-r` | 18 | 15 | 12 |
| `p-2r` | 18 | 15 | 5 |
| `2p` | 12 | 14 | 20 |
| `-2r` | 15 | 14 | 22 |
| `(p-r)/2` | 18 | 15 | 10 |

Of the 96 terminal spaces, 95 have exact positive-semidefinite separators. The remaining space
has generator

```text
g=(8,2,8,8,-4,-2)
```

in convention (1); its Gram determinant is zero and it realizes the equality `a=2p`. Hence no
rank-three positive-definite core survives.

There is one other logical possibility: one planar extra protects both selected old differences,
while the off-plane pair protects neither. The signed protection list forces the planar mode to
be `s=2p` after relabeling. Choose `a` off `L` and first write the other off-plane mode without a
plane assumption:

```text
b=alpha*a+beta*p+gamma*q,             alpha!=0.           (F)
```

Before setting `gamma=0`, consider every mixed character `x+h`, with signed
`x in +-{a,b}` and `h in +-{p,q,r,2p}`. If the character is occupied by the other off-plane
mode, or if the other off-plane mode plus an old planar mode represents it, rearrangement gives

```text
a+-b=w,             w in (+-{p,q,r,2p})-(+-{p,q,r,2p}).   (C)
```

Occupation by a planar mode is impossible in `R^3/L`. Occupation by the same signed extra would
give `h=0`, while occupation by its antipode would put twice an off-plane mode in `L`; both are
impossible. Two planar inputs likewise have zero quotient and cannot represent a mixed
character. With one off-plane input, using the same signed extra gives only the original pair;
reversing its sign is impossible for the same reason, and using the other extra rearranges to
(C).

It remains to compare alternatives having two off-plane inputs. An antipodal pair has zero
quotient and is impossible. A repeated nontrivial input gives, after signs and possibly swapping
`a,b`,

```text
2b=a+h,             h in +-{p,q,r,2p}.                    (R)
```

For two distinct inputs, compare the sign of the occurrence of the target's off-plane mode. If
the signs agree, cancellation would make the other off-plane mode planar, impossible. If they
are opposite, that target mode is doubled and the equality rearranges to (R). Thus the zero-,
one-, and two-off-plane cases exhaust all signed pairs and yield only (C), (R), or the original
representation.

The exact additive arrangement verifies this taxonomy independently. Comparing all signed
unordered pair sums with repetition, all signed supported modes, and zero in the full form (F)
gives 175 parameter points. Exact support and `alpha!=0,gamma!=0` leave 52. Thirty-six have
`alpha=+-1` and normalize into nine of the thirteen collision cores (C) tabulated below, with
four sign/orientation points per core. The other sixteen have `alpha in {+-2,+-1/2}` and are
exactly the repeated forms (R). Their raw triples are

```text
(-2,-1,-1),(-2,0,-1),(-2,0,1),(-2,1,1),
(-1/2,-1/2,-1/2),(-1/2,0,-1/2),(-1/2,0,1/2),(-1/2,1/2,1/2),
(1/2,-1/2,-1/2),(1/2,0,-1/2),(1/2,0,1/2),(1/2,1/2,1/2),
(2,-1,-1),(2,0,-1),(2,0,1),(2,1,1).
```

After signs and swapping the extras, their four planar forms are `h=q,-q,r,-r`. Each has
`(unique,maximal,terminal; PSD)=(18,14,11;11)`. Thus all 176 terminal spaces have exact
positive-semidefinite separators. The four leaf digests, in that order, are

```text
c7fa962b1de16731bed151ea56256b0f7f371ad53325adbca599dea91beb4cc0,
947e637a2b8e8ce63e0c872f3715f0107129cd7ef9afee6b44ca24a898ea174d,
6287738b8c105ee5e7e4c93565991590d360c7d68376592ea38c79dce7086eed,
9d149ad44c5373e5bf65a7de0e163a5ea4b95d6bf1bf15f7385548fbb458639a.
```

The transparent sixteen-row nested-tuple manifest digest is
`fa00a9aa39e1e2d4832ec262a37ad61e4997f7b0841948199828f8e8ba0f906d`. Forms (R) with
`h=+-p,+-2p` already have `gamma=0` and enter the later two-parameter special-point table.

By construction, every mixed character is absent and uniquely represented off the 175-point
arrangement. It remains to justify the plane inference on that collision-free complement. For a
unique opposite pair `x+h,x-h`, put `U=|x|^2,V=|h|^2,D=2x.h`. If `U!=V`, nongenericity of the
plus block forces `D=-U` or `-V`, whereas nongenericity of the minus block forces `D=U` or `V`.
Positivity therefore makes at least one sign generic.

Suppose first that `|a|^2=P=|p|^2`. Because the old triad is not equal-shell, at least one of
`q,r` is off the `P` shell, and `s=2p` is also off it. These are two nonparallel directions, so
the opposite-pair lemma puts the exact-supported coefficient at `a` in two distinct planes. Their
intersection is `span_C{a}`; divergence freedom makes the coefficient zero, a contradiction.
Thus `|a|^2!=P`, and the same argument gives `|b|^2!=P`.

Consequently at least one of each pair `p+-a` and `p+-b` is generic on the collision-free
complement. Both generic blocks constrain the exact-supported coefficient at `p`. If
`span_C{p,a}` and `span_C{p,b}` were distinct, their intersection and divergence freedom would
make that coefficient zero. Hence

```text
det(p,a,b)=0.
```

Since `det(p,a,b)=gamma*det(p,a,q)` and the second factor is nonzero, `gamma=0`. Only now write

```text
b=alpha*a+beta*p,             alpha!=0.
```

The collision-free case cannot be discarded. For example, `alpha=3/5,beta=8/5` admits the
positive-definite formal Gram `(8,2,8,0,0,-2)`. All twelve edges

```text
a+-q, a+-r, a+-s, b+-q, b+-r, b+-s                         (7)
```

are then unique and the four generic `p+-a,p+-b` edges share the allowed radial plane.

Here is the exact chamber closure. Encode every signed mode as `h+n*b`, with `h` an integer
combination of `(a,p,q)` and `n` in `{-1,0,1}`. Equality of two signed pair sums with different
`n` fixes both `(alpha,beta)` rationally; equality with the same `n` is either structural or
impossible. Comparing all pair sums, supported outputs, zero, and repeated inputs produces 63
exceptional parameter points. Removing `alpha=0`, zero modes, and duplicate antipodal pairs
leaves 40: 16 cross-collision points and 24 noncollision special points. The latter are

```text
(-3,0),
(-2,-2),(-2,-1),(-2,0),(-2,1),(-2,2),
(-1/2,-1),(-1/2,-1/2),(-1/2,0),(-1/2,1/2),(-1/2,1),
(-1/3,0),(1/2,-1),(1/2,1),(2,-2),(2,2),
(1/3,0),(1/2,-1/2),(1/2,0),(1/2,1/2),
(2,-1),(2,0),(2,1),(3,0).                                 (8)
```

The additive arrangement alone does not detect when two radial planes become equal. The complete
determinant audit supplies the missing stratification. If `h,k` are planar support modes, then

```text
det(a,b,h)=beta*det(a,p,h),
det(b,h,k)=alpha*det(a,h,k).                              (D)
```

Triples not containing `b` are parameter-independent. For the old directions `q,r,s=2p`, the
three determinants with one fixed off-plane mode and two distinct directions are nonzero. In the
first identity of (D), `h=s` is structurally parallel to `p`, while `h=q,r` gives exactly the
factor `beta`. In the second identity the only nonstructural factor is `alpha`, which is already
nonzero. Thus `beta=0` is the sole non-additive continuous plane-degeneracy locus.

For the opposite-pair lemma above, the two nongeneric shell choices are

```text
U=V or V+D=0 or U+D=0,
U=V or V-D=0 or U-D=0.
```

Their nine combinations reduce to seven rational row spaces. Three contain `U=V`; each of the
other four has an explicit nonzero positive-semidefinite functional in its row space.

The continuous locus has a direct closure. On `beta=0`, write `b=alpha*a`, where exact support
requires `alpha!=0,+-1`. Let `pi:R^3 -> R^3/L` be the quotient map. For

```text
x in {a,b},       h in {q,r,s},       epsilon in {+1,-1},
```

the character `x+epsilon*h` is absent, noncollinear, and uniquely represented. Indeed, its two
direct-sum components are both nonzero. Two planar inputs have zero quotient component, while two
off-plane inputs have zero planar component. A mixed representation must use the same signed
planar input `epsilon*h`. The four signed off-plane quotient scalars are
`+1,-1,+alpha,-alpha`; they are distinct under the exact-support exclusions, so the off-plane
input must be `x`. This includes every sign and repeated input.

Fix `x,h` and put `U=|x|^2,V=|h|^2,D=2x.h`. If `U!=V`, nongenericity of the plus block forces
`D=-U` or `D=-V`, while nongenericity of the minus block forces `D=U` or `D=V`. Since `U,V>0`,
both signs cannot be nongeneric. If this produces generic blocks for two distinct members of
`{q,r,s}`, their planes are distinct and meet in `span_R{x}`. The coefficient at `x` lies in both
complexified planes; divergence freedom then makes it zero, contradicting exact support. Avoiding
that contradiction forces `|x|^2` to equal at least two of

```text
|q|^2, |r|^2, |s|^2.
```

Apply this to both `x=a` and `x=b`. Two subsets of a three-element set, each of size at least two,
intersect, so `|a|^2=|b|^2`. But `b=alpha*a`, hence `alpha^2=1`, again contradicting exact
support. The argument is parameter-free and divides by no function of `alpha`; it covers every
rational `alpha!=0,+-1`, including every additive or pivot-denominator exceptional value.

For hostile corroboration, the exact additive breakpoints on `beta=0` are

```text
-3,-2,-1,-1/2,-1/3,0,1/3,1/2,1,2,3.
```

After the three exact-support exclusions, the eight remaining breakpoints and one rational point
in each of the twelve complementary intervals all have the identical
`(unique,maximal,terminal; PSD)=(19,15,22;22)` result. Their common leaf digest is
`56e6677f7f4b2b806c043d5caf7d0dcb495b9872d59dc303a7a343a03a50ce94`, and the twenty-case
manifest digest is `b680c9973dd02cf41ab14eb99af903b1d72ecd8c40f10446014a40fe901d2a32`.
These evaluations corroborate the parameter-free proof; they do not replace it.

On the complement of both the 63 additive points and `beta=0`, there are 21 unique edges and
exactly 13 maximal compatible generic sets. In 12 sets the forced opposite pairs from (7) make
the norm-equality graph on `{a,b,q,r,s}` connected. In the remaining set they connect
`{a,b,q,r}` and leave `s` alone; the forced old edge `{-q,s}` has shell triple
`(Q,4P,Q+6P)` after `Q=|r|^2` gives `2p.q=-P`, so its only positive-definite nongeneric option is
`Q=4P`. Hence every generic positive-definite survivor has

```text
|a|^2=|b|^2=|q|^2=|r|^2=|s|^2=4|p|^2,
|q|^2=4P,                    2p.q=-P.                       (9)
```

In the order (8), their exact `(unique,maximal,terminal; PSD,lattice)` counts are

```text
(19,15,22;22,0), (18,13,30;29,1), (18,13,24;23,1),
(19,15,22;22,0), (18,13,24;23,1), (18,13,30;29,1),
(18,13,30;29,1), (18,13,24;24,0), (19,15,22;22,0),
(18,13,24;24,0), (18,13,30;29,1), (19,15,22;22,0),
(18,13,30;29,1), (18,13,30;29,1), (18,13,30;29,1),
(18,13,30;29,1),
(19,15,22;22,0), (18,13,24;24,0), (19,15,22;22,0),
(18,13,24;24,0), (18,13,24;23,1), (19,15,22;22,0),
(18,13,24;23,1), (19,15,22;22,0).
```

Thus the exact noncollision special-point census has 608 terminal spaces: 596 have exact
positive-semidefinite separators and the remaining 12 force all relations (9). Its manifest
digest is `ac292669ad40f7a538285d4e77a1ab3fef4ecf02eeec1760e50d063257dadf56`.
The omitted positive-definite fixture has `(unique,maximal,terminal)=(21,13,21)`, contains the
rank-four row space `(A+4C,P+C,Q+4C,X)`, has `4 det(G)=480`, and is closed by the
opposite-pair lemma rather than falsely called a collision.

The 16 cross-collision points in the two-parameter arrangement, and all 36 full-form collision
points invoked in (C), are covered by the following signed collision table. A collision
`a+-b=w` has `w` in the complete difference set of

```text
H=+-{p,q,r,2p}
```

This set has exactly the 13 canonical values

```text
q, 2q, p-q, p, p+q, p+2q, 2p-q, 2p, 2p+q,
2p+2q, 3p, 3p+q, 4p.
```

Their `(unique edges, maximal sets, terminal spaces)` counts are

```text
(14,14,29), (18,14,6),  (12,14,20), (10,13,66),
(14,14,29), (15,14,22), (15,11,10), (16,13,22),
(12,14,20), (18,14,6),  (16,13,18), (15,11,10),
(18,13,18).
```

There are 276 terminal spaces. Exactly 25 force the common relations

```text
Q=4P,                 2p.q=-P.                            (10)
```

They cannot be integer rank-three Grams, because

```text
|p cross q|^2=15*(P/2)^2.
```

The integer `P/2=-p.q` would make `15n^2` a sum of three squares. Removing powers of four leaves
a number congruent to seven modulo eight, impossible by the three-square theorem. The same
argument closes (9). The other 251 collision-table terminal spaces have exact
positive-semidefinite separators. This closes the one-planar branch. Both finite reconstructions
include occupied outputs, repeated inputs, every sign, and every extra-only active triad.

## Case `t=2`: two planar extras and one rank raiser

Let `z` be the lone off-plane mode and put `B=|z|^2`. For every planar supported mode `x`, both
`z+x` and `z-x` are uniquely represented. If `|x|^2!=B`, at least one is generic. Two
noncollinear such modes would put the coefficient at `z` into two distinct planes. Consequently
all planar supported modes off the `B` shell are collinear.

For a non-equal-shell old triad, exactly two old modes, relabeled `p,r`, must lie on the `B`
shell, while `q=-p-r` is off shell. Every planar extra is either on the `B` shell or collinear
with `q`.

This reduction is certified by a complete signed mechanism table. Normalize formal planar
coordinates by

```text
u=(1,0), v=(0,1), w=(-1,-1),
d1=u-v, d2=w-v,
|u|^2=|w|^2=B, |v|^2=Q, 2u.v=-Q.
```

For each target there are 36 protection mechanisms: 4 occupied, 4 repeated-input, 24
old-plus-extra, and 4 extra-plus-extra. The 1,296 ordered pairs give 776 point solutions, 512
inconsistent pairs, 4 fixed-first, and 4 fixed-second families. There are 664 distinct ordered
points; 464 exact-support-valid certificates collapse to 448 distinct valid points. Applying the
rule that every planar extra is either on the `B` shell or collinear with `v` leaves 24 ordered
points in two sign/relabel orbits:

```text
{2v,(u-v)/2},             {(u-v)/2,(u+2v)/2},
B/Q=2/3 in both cases.
```

Since `Q/2=-u.v` is an integer and `B=2Q/3` is an integer, `Q/2=3n`; then
`|u cross v|^2=15n^2`, impossible by the three-square theorem. The only one-free family fixes
one extra at `2v`.

Before pairing mechanisms for the remaining extra, both ladder targets must be shown to require
protection. The characters `z+-2v` are absent, unique, and noncollinear: a second representation
would need the same lone off-plane input and hence the same signed planar input. If `B!=4Q`, the
opposite-pair lemma makes at least one block generic and puts the exact-supported coefficient at
`2v` in `span_C{z,v}`. The alternative `B=4Q` is impossible on the integer lattice because

```text
|u cross v|^2=BQ-(u.v)^2=15*(Q/2)^2,
```

where `Q/2=-u.v` is an integer, so the three-square theorem applies.

The base support represents each of `2v-u` and `2v-w` exactly once. Their shell triple is

```text
(4Q,B,B+6Q).
```

With `B!=4Q`, an unprotected target is therefore generic and puts the same coefficient at `2v`
in the complexification of `L`. But `span_C{z,v} intersect L_C=span_C{v}`; divergence freedom
at `2v` would make that coefficient zero. Exact support is contradicted. Thus both ladder targets
require protection, and the following paired mechanism census is logically forced.

For the remaining support `+-{u,v,w,2v}` there are 20 signed mechanisms per target at `2v-u`
and `2v-w`. Of 400 pairs only 4 are consistent. Their common orbits are `2v` and `3v`; distinct
support excludes the first, so the last planar extra is `3v`. Finally the characters
`u-3v,w-3v` each have exactly one representation, with norm triples
`(9Q,B,B+12Q)`; a surviving nongeneric block therefore requires `B=9Q`. The two exact table
digests are `c4f680aba9f2436547696050b529bcd811facf36e72441ff72e8ea831ddc9480`
and `2907d7f9a358d68f21bd9a9f81c45dd59ac4baebffb992555beb6b17006ab3e0`; the executable combined
manifest digest is `41a897a7122dd76cbb8450f37292dc2e9f678f8392e698deb98e074bcb8afe03`.

Thus the only non-lattice terminal is the axial ladder

```text
K=+-{p,q,r,-2q,3q,z},
|p|^2=|r|^2=|z|^2=B,       |q|^2=Q,       p.q=-Q/2.       (11)
```

It remains to close `B=9Q`. Write

```text
x=z.q,              y=z.p,              z.r=-(x+y).
```

An exact stacked calculation of the two transverse rows at `z+p` and `-z+p` shows that their
coefficient block has a nonzero kernel precisely when

```text
(y^2-B^2/4)*(x*y+BQ/2)=0.                                (12)
```

The factor in (12) has a transparent general certificate. Normalize `Q=1,B=9` and work in

```text
Q(sqrt(35))[x,y,g] /
  (g^2-9+x^2+(x+2y)^2/35),
q=(1,0,0), p=(-1/2,sqrt(35)/2,0),
z=(x,(x+2y)/sqrt(35),g).
```

Use `(q cross z) cross z` on the forced `z` line and the transverse basis
`((0,0,1),(sqrt(35),1,0))` at `p`. Stack the complete six-permutation cross-projected blocks at
`-(z+p)` with inputs `(z,p)` and at `z-p` with inputs `(-z,p)`. Of the fifteen `2 by 2` minors,
six within a single block vanish identically. Every one of the nine cross-block minors is exactly
divisible by

```text
F=(y^2-81/4)*(x*y+9/2).
```

Three quotient minors are

```text
M03/F = 18*sqrt(35)*g*(4x^2-1),
M14/F = (18/35)*sqrt(35)*g*(4(x+2y)^2-1225),
M25/F = 72*sqrt(35)*g^3.
```

Rank three is exactly `g!=0`. Hence `F!=0` makes `M25` nonzero, while `F=0` makes all fifteen
minors zero. This proves both necessity and sufficiency of (12) without a sampled realization.

The corresponding `r` block has a nonzero kernel precisely when

```text
((x+y)^2-B^2/4)*(BQ/2-x*(x+y))=0.                        (13)
```

The omitted common factors are nonzero multiples of `B`, the rank-three Gram determinant, and
the relevant nonzero shell factors. Both second factors lead to a non-positive Gram. If exactly
one first factor vanishes, the other equation gives

```text
x/Q=(-9s+-3*sqrt(17))/4,                 s in {1,-1},
```

which is irrational, whereas `x/Q` is a ratio of integers. If both first factors vanish,
Cauchy--Schwarz excludes opposite signs and leaves exactly

```text
x=0,                 y=+-B/2.                            (14)
```

On (14), normalize `Q=1`. For `sigma in {+1,-1}` choose

```text
q=(1,0,0), p=(-1/2,sqrt(35)/2,0),
z=(0,sigma*9/sqrt(35),g),       g^2=234/35.
```

The generic blocks first put `u_z` on its forced line
`span_C{q,z} intersect z^perp`. Use the sign-dependent transverse bases

```text
p: alpha=(sqrt(35),1,0), beta=sigma*(0,0,1),
r: alpha=(-sqrt(35),1,0), beta=sigma*(0,0,1),
K=477*sqrt(35)/70.
```

Before changing from the natural order `(beta_0,alpha)`, the projected first rows are
`(4293*sqrt(35)/70,-81*sigma*g)` at `p` and its negative at `r`. After the displayed beta sign
and a nonzero row rescaling, both actual covectors are `(-K,9g)` in order `(beta,alpha)`:

```text
9g*alpha_p-K*beta_p=0,       9g*alpha_r-K*beta_r=0.       (15)
```

Multiplying the first equation by `beta_r`, the second by `beta_p`, and subtracting gives
`9g*(alpha_p*beta_r-alpha_r*beta_p)=0`. Rank three gives `g!=0`. The complete old-triad
stretching matrix in `(alpha,beta)` coordinates is

```text
-sigma * [[0,8*sqrt(35)*g],[-8*sqrt(35)*g,0]],
```

so its factor is a nonzero geometric constant times
`alpha_r*beta_p-alpha_p*beta_r` and it vanishes. The exact algebraic regression derives both
signs of the projected covectors and the stretching matrix in
`Q[sqrt(35),g]/(g^2-234/35)`. The derivation cancels only the nonzero scalar multiplying `u_z`
on its exact-support forced line, the line determined by `q,z`. No coordinate of `u_p` or `u_r`,
and no value of `K`, is divided out.

For a direct hostile check, the exact realization

```text
q=(-2,-1,-1), p=(5,-5,-2), r=(-3,6,3), z=(7,2,1)
```

has `Q=6,B=54`; two `z+-p` rows have determinant `17,213,472` and two `z+-r` rows have determinant
`1,188`, so it has no exact-support solution. The special-locus realization

```text
q=(-5,-1,0), p=(1,8,-13), r=(4,-7,13), z=(-3,15,0)
```

has `Q=26,B=234,x=0,y=B/2`. Its exact rows give

```text
B0=0,  Lp=137P0-156P1=0,  Lr=64R0+273R1=0,
137F=Lp*(-351520R0+14904448R1)-32761664P1*Lr,
```

where `S=conj(Qamp)*F-Qamp*conj(F)`. This is a direct integer row-module check of the invariant
closure. An additional row yields `-255060 R1 B1=0`, so this particular realization actually
contradicts exact support.

## Case `t=3`, equal shells, and no triads

If all three extras are planar, the entire support has rank at most two, contrary to the
hypothesis. Equal-shell active triads have zero stretching by the helical Vandermonde. If there
is no noncollinear active triad, every closing triple is collinear and its contraction vanishes
by divergence freedom.

Every active triad is therefore zero separately or exact support is contradicted. Summing the
complete cubic contributions gives `S(u)=0`, proving the theorem.

## What the regression proves

The deterministic regression reconstructs every formal signed core and every pair sum rather
than accepting a handwritten edge list. It checks the exact tables above; the 63-point parameter
arrangement; the full `175 -> 52 -> 36+16` mixed-output partition and all 176 repeated-cross PSD
closures; the complete plane-determinant stratification; the parameter-free direct-sum and shell
certificate on `beta=0`; all twelve hostile intervals and eight valid breakpoints; the 596/12
noncollision special-point split; rational row-space digests; the 95/251/36/23 earlier separator
counts; the forcing bridge into the 1,296- and 400-pair two-planar manifests; all three same-sign
integer singleton rows; both opposite-sign tensor covectors and their shell-ideal reductions; the
general axial quotient-ring minors; both signs of the axial algebraic covectors and stretching
matrix; the axial row-module identities; and direct tensor rows on generic and special axial
realizations.

These computations are exact certificates for finite formal normal forms. They are not a
bounded-bandwidth basis for the theorem, and none of them checks an occupied equation.
