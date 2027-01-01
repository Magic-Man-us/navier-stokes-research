# Planar one-shell collisions cannot form a branching balance gadget

## Exact scope and conclusion

Let a real planar divergence-free base have Hermitian Fourier support

```text
P=-P subset {p in Z^2: |p|^2=r^2},             r>0,       (1)
```

and let a real passive scalar have Hermitian support on the strictly higher shell

```text
S=-S subset {k in Z^2: |k|^2=R^2},             R>r.       (2)
```

Every support coefficient is understood to be nonzero. An edge is called active only when its
actual Fourier coupling is nonzero. Under these hypotheses:

1. the induced same-shell transport graph on the radius-`R` scalar shell is an undirected union
   of paths and cycles and has degree at most two;
2. every first-generation output has active source multiplicity at most two;
3. every off-diagonal collision in the first stretching form links the two active scalar seeds by
   a nonzero two-step route through their common output;
4. if no distinct active seed pair collides at a nonzero-gap first output, then
   `Q>0 whenever Ab!=0`.

Consequently, a packet with `Q=0, C!=0` must contain an active colliding seed pair at a
nonzero-gap first output, and those two seeds are at mutual complete-coupling distance at most
two. Same-shell collisions alone cannot cancel the positive radial leakage because their radial
weight is zero.

This rules out a branching collision gadget made entirely from the planar one-shell same-shell
graph or from one first-generation collision layer. It does not rule out a separate terminal at
distance at least three from the balancing pair on a longer path or cycle. Nor does it say that
the full off-shell iterated graph can branch only twice: that graph can branch with degree four
after one step. Thus this is not a centered-P1 theorem or counterexample, a regularity criterion,
a finite-time blowup construction, a global regularity result, or a solution of the Clay problem.

## Fourier conventions

Write the base velocity coefficients as `v_p in C^2`, with

```text
p dot v_p=0,                 v_(-p)=conj(v_p),             (3)
```

and the scalar coefficients as `b_(-k)=conj(b_k)`. For

```text
A=-v dot grad,              H=-Delta,                     (4)
```

the transported coefficient at a first-generation output is

```text
g_m=hat(Ab)(m)
   =sum_(p+k=m) c(p,k)b_k,
c(p,k)=-i(v_p dot k).                                      (5)
```

Only the nonvanishing of `c` matters in the graph arguments. Define the radial defect

```text
d_m=|m|^2-R^2.                                             (6)
```

The first stretching jet of the passive component is the exact signed quadratic form

```text
Q=(Ab,(H-R^2)Ab)=sum_m d_m |g_m|^2.                       (7)
```

The next mixed operator term used by the launch-jet program is

```text
C=3((H-R^2)Ab,A^2b).                                      (8)
```

In particular, `C!=0` implies that `Ab` has a nonzero-gap coefficient.

## Same-shell degree is at most two

Fix a scalar seed `k` with `|k|^2=R^2`. A base step `p` stays on the scalar shell exactly when

```text
|p|^2=r^2,
|k+p|^2=R^2
 iff k dot p=-r^2/2.                                      (9)
```

In the real plane, the radius-`r` circle and the affine line in (9) have at most two intersection
points. The integer base support and its active subset cannot contain more. Hence every vertex
of the induced same-shell graph has degree at most two.

Hermitian symmetry makes every active geometric edge reversible. If `l=k+p` and
`v_p dot k!=0`, then

```text
v_(-p) dot l
 =conj(v_p) dot (k+p)
 =conj(v_p dot k)!=0,                                     (10)
```

where divergence freedom removed `v_p dot p`. The graph is therefore undirected. Every finite
undirected graph of maximum degree two is a disjoint union of isolated vertices, paths, and
cycles. In particular, no same-shell vertex is a branching junction.

The bound is sharp. With `r^2=10`, `R^2=25`, and `k=(-5,0)`, the active steps
`p=(1,-3)` and `p=(1,3)` reach the two same-shell neighbors `(-4,-3)` and `(-4,3)`.

## First-output source multiplicity is at most two

Fix any first-generation output `m`. Every representation `m=k+p` with the two prescribed shell
radii satisfies

```text
|p|^2=r^2,
|m-p|^2=R^2
 iff m dot p=(|m|^2+r^2-R^2)/2.                          (11)
```

For `m!=0`, this is again the intersection of a circle with an affine line, so there are at most
two geometric representations and hence source multiplicity at most two. For `m=0`, a
representation would require `r=R`, which the strict order in (2) excludes.

The strict order also excludes a collision between a seed and its own Hermitian conjugate. If
`k+p=-k+q`, then

```text
2R=|2k|=|q-p|<=2r,                                      (11a)
```

contrary to `R>r`.

The doubled circle-line discriminant is

```text
Delta(m)=4r^2|m|^2-(|m|^2+r^2-R^2)^2.                    (12)
```

Its negative, zero, and positive signs give a miss, tangency, and secancy over the real plane.
Tangency need not be active. For example, `r^2=1`, `R^2=4`, `m=(3,0)` has the unique geometric
representation `p=(1,0)`, `k=(2,0)`, but its divergence-free coupling vanishes because `p` and
`k` are parallel. At the excluded boundary `R=r`, the output `m=0` has many geometric
representations `k=-p`; every one is likewise inactive because `v_p dot p=0`.

This argument concerns a fixed-shell first-generation map. It does not bound the number of later
outgoing edges from an off-shell child. For example, take the base shell
`P={+-(1,0),+-(0,1)}` and the scalar seed `(1,1)`. The active first step `(1,1)->(2,1)` leaves
the scalar shell. From `(2,1)`, all four base steps are active and reach

```text
(3,1), (1,1), (2,2), (2,0).                              (13)
```

This exact example is why the result must not be read as a no-branching theorem for the full
iterated graph.

## Every collision gives a two-step seed connection

Suppose two distinct active sources collide:

```text
m=k+p=l+q,
c(p,k)!=0,                 c(q,l)!=0.                    (14)
```

The first coupling gives the active step `k->m`. Hermitian support contains `-q`, and

```text
v_(-q) dot m
 =conj(v_q) dot (l+q)
 =conj(v_q dot l)!=0.                                    (15)
```

Thus `m->l` is also active. Every off-diagonal term in the expansion of `|g_m|^2` therefore
certifies the nonzero two-step route

```text
k -> m -> l.                                              (16)
```

The output may be on or off the scalar shell. If it is proposed as the terminal itself, its
distance from both seeds is one, not three. Equation (16) does not, however, bound the distance
from this close seed pair to an unrelated terminal elsewhere on a longer path or cycle.

## Collision-free diagonal positivity

Assume now that no distinct active seed pair collides at an output with `d_m!=0`. Collisions with
`d_m=0` disappear from (7), so the nonzero-gap part expands without cross terms:

```text
Q=sum_(k in S) sum_(p in P)
    (r^2+2p dot k)|v_p dot k|^2|b_k|^2.                  (17)
```

Choose one representative from each Hermitian base pair and scalar pair, denoted `P_+` and
`S_+`. For each `(p,k) in P_+ x S_+`, the four terms generated by the two Hermitian pairs have
the same coupling magnitude, and their defects sum to

```text
2[(r^2+2p dot k)+(r^2-2p dot k)]=4r^2.                  (18)
```

Therefore

```text
boxed:
Q=4r^2 sum_(k in S_+) |b_k|^2
          sum_(p in P_+) |v_p dot k|^2 >=0.              (19)
```

Equality holds exactly when every occupied scalar mode is transport-parallel to every populated
base mode, which is equivalent here to `Ab=0`. This qualification matters: a scalar mode parallel
to a shear is occupied but not active, and contributes zero. The correct conclusion is
`Q>0 whenever Ab!=0`, not positivity per occupied seed.

It follows contrapositively that `Q=0` together with `C!=0` requires a distinct active collision
at a nonzero-gap first output. A same-shell collision has `d_m=0`, contributes neither a diagonal
nor an off-diagonal term to (7), and cannot cancel the strictly positive quantity (19).

## Exact B42 positive control

The radius pair `r^2=10`, `R^2=65` attains the collision mechanism. Take base modes

```text
(-3,-1), (-3,1), (3,1), (3,-1)                           (20)
```

with the B42 real divergence-free coefficients, and scalar representatives

```text
(-8,-1), (-8,1), (-7,-4), (-4,-7), (-1,-8)               (21)
```

with their conjugates. The common outputs and radial gaps include

```text
m=(-5,0):  d_m=-40,
  (-8,-1)+(3,1)=(-8,1)+(3,-1),

m=(-11,0): d_m=56,
  (-8,-1)+(-3,1)=(-8,1)+(-3,-1),                         (22)
```

and the two Hermitian reflected outputs. The amplitude vector

```text
(35,35,5,7,16)                                            (23)
```

satisfies the exact B42 identity `Q=0`. The inward collision visibly gives

```text
(-8,-1) -> (-5,0) -> (-8,1),                             (24)
```

with both couplings nonzero. This is a positive control for collision balance and the
two-step conclusion, not a `C!=0` certificate and not a growing-depth terminal construction.

## Executable falsifiers and truth boundary

The companion exact test enumerates every nonempty integer base shell with `r^2<=40` against
every nonempty higher scalar shell with `R^2<=100`. It constructs all active same-shell neighbors
and all active first-generation source lists using integer determinants. Across 650 nonempty
ordered shell pairs, 5 attain same-shell degree two and 312 attain first-output multiplicity two;
none exceed either cap. This finite enumeration is a regression falsifier, not the proof;
equations (9) and (11) prove the universal statements.

The exact repository Fourier engine separately checks (19) on a collision-free Hermitian packet:
a radius-one shear and two radius-five scalar pairs give `Q=12416`. It also reconstructs the B42
balanced witness and its inward and outward double collisions.

What is closed is narrow but useful: planar one-shell same-shell transport has no branching
vertex, a first child has no three-source collision, and every two-source cancellation places its
active seeds within two steps. What remains open is precisely the nonlocal arrangement: a close
balancing pair may coexist with a separate terminal at distance at least three along a longer
path or cycle. Multi-shell planar bases, three-dimensional helical bases, and branching in the
full off-shell iterated transport graph also remain outside this theorem.
