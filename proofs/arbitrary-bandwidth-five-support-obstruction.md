# An arbitrary-bandwidth obstruction through five representative modes

## Scope and theorem

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. Choose one mode from each antipodal
pair as a positive Hermitian representative, and assume that the real span of `K` has dimension
three. Write

```text
A(K) = (-(K+K)) \ (K union {0})
```

for the actual-absent Fourier characters. Since `K=-K`, this equals
`(K+K) minus (K union {0})`; the leading minus records the Fourier-character convention.
Below, a pair sum is named by its output `z`; its actual character is `-z`, with the antipodal
equation supplied by Hermitian symmetry.

**Theorem.** Suppose `K` has exactly five positive Hermitian representative modes. If both
transverse components of `DS(u)` vanish at every character in `A(K)`, then

```text
S(u)=0.
```

Together with `arbitrary-bandwidth-four-support-obstruction.md`, this proves the same statement
for at most five representative modes. There is no Fourier-bandwidth bound. This is only an outer
necessary-system theorem for exact finite support. It does not classify the occupied equations,
full stationarity, infinite support, dynamics, regularity, or blowup, and it does not solve the
Clay Millennium problem.

## Local inputs

Three exact facts from the mixed-helicity calculation will be used.

1. If a noncollinear supported pair `{x,y}` uniquely represents an absent output and
   `|x|`, `|y|`, and `|x+y|` are pairwise distinct, the actual-absent equations and exact support
   force both coefficients into `span_C{x,y}`. Call this a *generic unique block*.
2. If two coefficients of an active noncollinear triad lie in its complex wave plane, the
   complete symmetrized stretching contribution of that triad is zero.
3. If one exact nonzero coefficient is forced into two distinct planes through its wavevector,
   their intersection is its radial line. Divergence freedom then forces that coefficient to be
   zero, a contradiction.

An equal-shell triad has zero stretching independently: its three curl eigenvalues take only the
two values `{L,-L}`, so every helical Vandermonde vanishes.

## Two generic differences

Let `p+q+r=0` be noncollinear. Put

```text
P=|p|^2, Q=|q|^2, C=p.q, R=|r|^2=P+Q+2C.
```

Suppose the difference `d=p-q` is generic, meaning that `P`, `Q`, and `|d|^2` are pairwise
distinct. Then at least one of

```text
e=p-r=2p+q,             f=q-r=p+2q                       (1)
```

is also generic.

Indeed, non-genericity of `e` gives one of

```text
P=R: C=-Q/2,   |e|^2=P: C=-(3P+Q)/4,   |e|^2=R: C=-3P/2,
```

while non-genericity of `f` gives one of

```text
Q=R: C=-P/2,   |f|^2=Q: C=-(P+3Q)/4,   |f|^2=R: C=-3Q/2.
```

The nine pairings respectively imply

```text
P=Q;  P=-Q;  Q=0;
Q=-P; P=Q and C=-P; P=5Q/3 and C=-3Q/2;
P=0;  Q=5P/3 and C=-3P/2; P=Q and C=-3P/2.
```

The first contradicts genericity of `d`; the next three and the seventh contradict positivity;
the fifth has zero Gram determinant; and the sixth, eighth, and ninth have negative Gram
determinant. This proves the claim. Consequently every non-equal-shell triad has at least two
generic differences: start with the generic difference supplied by the elementary three-length
lemma and apply the claim.

## Complete protection taxonomy

Fix a non-equal-shell active triad and choose a generic difference `d=p-q`. In the signed support
of the triad alone, `d` is absent and its only unordered representation, including repeated
inputs, is `{p,-q}`. If that block remains unique in the five-pair support, it puts two triad
coefficients in the wave plane and kills the triad. A surviving block must therefore be occupied
or multiply represented by the two extra antipodal pairs.

There are exactly two cases.

### One planar protector and one rank raiser

If an extra mode occupies `d`, pairs with an old triad mode to represent `d`, or represents `d`
twice as a repeated input, that extra lies in the triad plane `L=span_R{p,q}`. If only one extra is
used, rank three puts the other extra `b` outside `L`. A pair using `b` and a planar mode cannot
sum to `d`. Thus every one-planar protection has, after changing the protector's sign, one of the
six forms

```text
a = p-q, 2p-q, p-2q, 2p, -2q, or (p-q)/2.                (2)
```

The last form is present only when it is an integer lattice mode. The list follows by writing
`a+x=d` for `x` among the six old signed modes; the choices producing `p` or `q` are not new
representatives. It includes occupied and repeated-input protection.

For every nonzero planar supported mode `x`, both `b+x` and `b-x` are absent and uniquely
represented. A second representation with two planar inputs has the wrong normal component; a
representation using `-b` would put `2b` in `L`; and repeated uses of `b` have normal component
equal to twice the nonzero normal component of `b`. If `B=|b|^2` differs from `X=|x|^2`, at least
one of these two blocks is generic. Writing
`c=b.x`, non-genericity of the plus block requires

```text
c in {-X/2,-B/2},
```

whereas non-genericity of the minus block requires `c in {X/2,B/2}`. These sets are disjoint.
Therefore exact support forces all planar modes whose squared length differs from `B` to be
collinear; otherwise two generic blocks put the coefficient at `b` in distinct planes.

Apply this to the triad. Since it is not equal-shell, exactly two old modes must have squared
length `B`. Relabel them `p,r`, leaving `q` off shell. Then

```text
P=R=B,       C=-Q/2,       P!=Q.                           (3)
```

The protector in (2) must either have squared length `P` or be collinear with `q`. Substitution in
(3) gives

| protector | squared length | possible escape |
| --- | ---: | --- |
| `p-q` | `P+2Q` | none |
| `2p-q` | `4P+3Q` | none |
| `p-2q` | `P+6Q` | none |
| `2p` | `4P` | none |
| `-2q` | `4Q` | collinear with `q` |
| `(p-q)/2` | `(P+2Q)/4` | shell only if `2Q=3P` |

For `a=-2q`, the outputs `a+p` and `a+r` are absent and uniquely represented even in the full
support. If `P!=4Q`, both blocks are generic: their output squared lengths are `P+6Q`. They force
the coefficients at `p` and `r` into `L`, killing the original triad. The apparent exception
`P=4Q` cannot occur on the integer lattice. In that case

```text
|p cross q|^2 = P Q-C^2 = 15 (Q/2)^2.                     (4)
```

Here `Q/2` is an integer because `C=-Q/2` is an integer. No integer vector has squared length
`15n^2`: after removing common powers of four, the equation would express a number congruent to
seven modulo eight as a sum of three squares.

The half-difference escape `2Q=3P` is impossible for the same reason. Integrality of
`C=-3P/4` makes `P/4` an integer, while

```text
|p cross q|^2 = 15 (P/4)^2.                               (5)
```

Thus the one-planar branch always contradicts exact support or kills the chosen triad.

### Two off-plane protectors

If both extras participate in a representation of the planar mode `d`, their normal components
must cancel. After independent sign choices write

```text
a+b=p-q,                 a,b not in L.                     (6)
```

The modes `a,p,q` are linearly independent. Direct coordinates in this basis show that the only
new nonzero pair collisions induced by (6), apart from `+-d`, are

```text
a+q=p-b,                 a-p=-q-b                          (7)
```

and their antipodes. In particular, both old differences in (1) remain absent and uniquely
represented by `{p,-r}` and `{q,-r}`. Occupation by an extra is impossible because those
differences are planar; one-extra/one-old and repeated-extra representations have a nonzero
normal component; and the only two-extra planar sums are `+-d`.

By the two-generic-differences lemma, at least one of `e,f` is generic. Its unique block forces
two coefficients of the original triad into `L`, so that triad also has zero stretching.

## Conclusion

Every active triad is now closed separately. Equal-shell triads vanish by the helical
Vandermonde. For a non-equal-shell triad, a generic difference is either unique and kills the
triad, or its complete five-pair protection lies in one of the two cases above, which again kills
the triad or contradicts exact support. Collinear closing triples have zero contraction by
divergence freedom. Hence every cubic contribution vanishes and `S(u)=0`.

## Exact hostile regression

The deterministic regression reconstructs signed supports and all unordered pair sums with
repeated inputs. It checks 102,048 ordered generic lattice triads with `p,q in B_3`, including
15,264 one-planar protector cores. It also checks 39,552 two-off-plane core occurrences
formed from `p,q in B_1` and `a in B_2`, for 79,104 exact representation checks of the two old
differences. An independent formal-basis check records exactly the pair collisions in (6)--(7).

These bounded counts are hostile checks for sign, shell, occupation, and representation errors.
The arbitrary-bandwidth result comes from the finite normal-form and integer-lattice arguments,
not from the bounded boxes.
