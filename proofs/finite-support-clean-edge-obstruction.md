# A finite-support obstruction from nearest points on exposed edges

## Scope

Let `K=-K` be the exact nonzero Fourier support of a real Hermitian, mean-zero,
divergence-free trigonometric polynomial on the three-torus. This note proves an exact no-go
theorem when one support vertex belongs to two exposed edges in independent radial planes. The
edges may be populated by additional support points: the nearest supported point to the common
vertex still generates a uniquely represented absent sum. The earlier criterion using two
support-clean exposed edges is the special case in which each nearest point is the other endpoint.
The algebraic one-sided theorem used after that geometric reduction applies to any noncollinear
unique supported pair; it does not depend on the pair lying on an exposed edge.

The result is an outer necessary condition for stationarity, not a classification of arbitrary
finite supports. It does not provide a continuum estimate, prove regularity or blowup, or solve
the Navier--Stokes equations.

## Definitions and outer condition

Put `P=conv(K)`. An edge `E=[p,w]` is support-clean when

```text
K intersect E={p,w}.
```

It is exposed when a real linear functional `ell` has `E` as its complete maximizing face on
`P`. Outer stationarity means

```text
DS(v)[h]=0
```

for every real divergence-free mean-zero variation whose signed Fourier support is disjoint from
`K`. For the fixed-ray saturation functional this is necessary at an absent mode whenever
`S(v) != 0`, and in particular on the physical positive-production branch `S(v)>0`, because the
energy and palinstrophy first variations vanish there.

The conclusions below do not assume that the cubic stretching is positive. The unconditional
statement is about the defined `DS`-outer property. It obstructs stationarity of the fixed-ray
saturation functional only when `S(v) != 0`; its physically relevant branch is `S(v)>0`. At
`S(v)=0`, the derivative of the `S(v)^4` numerator vanishes without requiring `DS(v)[h]=0`.

## The nearest-supported-point lemma

Let `P` be three-dimensional, let `p` be a vertex, and let `E=[p,w]` be an incident exposed edge.
Parameterize it by

```text
x(t)=p+t(w-p),                 0<=t<=1.
```

The finite parameter set

```text
T_E={t in [0,1]: x(t) in K}
```

contains zero and one. Put

```text
tau=min(T_E minus {0}),        q=x(tau).
```

**Lemma.** The modes `p` and `q` are noncollinear, `p+q` is absent, and `{p,q}` is the unique
unordered pair of supported modes summing to `p+q`.

**Proof.** Let `ell` expose `E` and let its maximum on `P` be `M`. Central symmetry gives minimum
`-M`. If `M=0`, then `ell` vanishes on the full-dimensional `P`, contradicting that it exposes the
proper face `E`; hence `M>0`. Therefore

```text
ell(p+q)=2M>M,
```

so `p+q` lies outside `P` and is absent from `K`.

If `a,b in K` and `a+b=p+q`, then each of `ell(a)` and `ell(b)` is at most `M`, while their sum is
`2M`. Both modes therefore lie on `E`. Write `a=x(alpha)` and `b=x(beta)`, where `alpha,beta` belong
to `T_E`. Comparing their affine parameters gives

```text
alpha+beta=tau.
```

If both parameters were positive, minimality of `tau` would give
`alpha+beta>=2 tau>tau`. Thus one is zero and the other is `tau`, proving
`{a,b}={p,q}`.

Finally, if `q=lambda p`, then `M=ell(q)=lambda ell(p)=lambda M`. Since `M>0`, this forces
`lambda=1`, contrary to `q!=p`. Thus the modes are noncollinear. `QED`

The support-clean condition is the special case `T_E={0,1}`. The lemma needs no emptiness
assumption on the rest of the edge.

## The support-independent one-sided unique-pair theorem

**Theorem.** Let `v` be a real Hermitian, mean-zero, divergence-free trigonometric polynomial with
exact finite support `K`. Let `p,q in K` be noncollinear, suppose `p+q` is absent, and suppose
`{p,q}` is the unique unordered pair in `K` summing to `p+q`. If

```text
|p| != |q|              and              |p| != |p+q|.
```

If the actual-absent `DS` equations vanish, then

```text
v_hat(p) in span_C{p,q}.
```

Symmetrically, if

```text
|q| != |p|              and              |q| != |p+q|,
```

then `v_hat(q) in span_C{p,q}`. No comparison between the other two lengths is needed in either
one-sided statement. In particular, the conclusion at `p` still holds on the rank-drop branch
`|q|=|p+q|`, and the conclusion at `q` still holds when `|p|=|p+q|`.

## The mixed-helicity block and its sign

**Proof.**

Use the [mixed-helicity unique-pair block](single-triad-stationarity-obstruction.md) with its
second input renamed

```text
q'=-q.
```

In that block the absent difference and its unique supported pair are

```text
m=p-q'=p+q,             {p,-q'}={p,q}.
```

The unique sum produced by the valuation is therefore exactly the block's absent mode, not its
negative by mistake. The block writes the two complex equations at `-m`; outer stationarity
supplies those equations, and the equations at `m` are their Hermitian conjugates.

Put

```text
P0=|p|,       Q0=|q'|=|q|,       d=|m|=|p+q|.
```

The block's two fixed-input determinants, up to a common nonzero geometric factor, are

```text
4 P0^2 Q0 d (P0^2-Q0^2)(P0^2-d^2)(a_+-a_-)^2,
4 P0 Q0^2 d (P0^2-Q0^2)(d^2-Q0^2)(gamma-delta)^2.
```

The hypotheses make `p` and `q'` noncollinear. Exact Hermitian support makes the coefficients at
`p` and `q'=-q` nonzero. The hypotheses at `p` make the first determinant nonzero whenever
`a_+!=a_-`; importantly, its factors contain no `(Q0^2-d^2)`. The two equations would then force
the coefficient at `q'` to vanish, contradicting exact support. Hence `a_+=a_-`, which says
exactly that

```text
v_hat(p) in span_C{p,q'}=span_C{p,q}.
```

This conclusion does not divide by either helicity coordinate, so it does not discard a vanishing
helicity component. Interchanging `p` and `q` and using the second determinant proves the
symmetric endpoint statement; its nonzero length factors require only `Q0!=P0` and `Q0!=d`.
`QED`

### Hostile Cartesian orientation check

The committed test does not use the determinant formulas as an oracle. It independently expands
the fully symmetrized cubic coefficient

```text
sum_permutations |k_0|^2 v_0 dot (v_1 cross (k_2 cross v_2))
```

in integer transverse bases. For

```text
p=(2,0,0),       q=(-1,1,0),       -(p+q)=(-1,-1,0),
```

the squared-length triple is `(4,2,2)`, so this is precisely the formerly omitted `Q0=d!=P0`
branch. With flattened input monomials `(a_0 b_0,a_0 b_1,a_1 b_0,a_1 b_1)`, the two output rows
are

```text
(0,0,0,4),       (0,0,4,0).
```

Thus exact support at `q` forces the out-of-plane coordinate `a_1` at `p` to vanish, including
when either coordinate of the `q` coefficient vanishes. Swapping the inputs gives squared lengths
`(2,4,2)` and rows

```text
(0,0,0,4),       (0,4,0,0),
```

which force the out-of-plane coordinate at the second endpoint to vanish. The test fixes the
absent output orientation and every sign in these raw rows, and consumes neither (9)--(10) nor
the determinant factorization.

## The two-edge obstruction

**Theorem.** Suppose two incident exposed edges at `p` have nearest supported points `q,r`,

```text
det(p,q,r) != 0,

|p| != |q|,       |p| != |p+q|,
|p| != |r|,       |p| != |p+r|.
```

Then no real Hermitian divergence-free field with exact support `K` is `DS`-outer stationary.

**Proof.** Applying the nearest-supported-point lemma and then the one-sided unique-pair theorem
to both edges gives

```text
v_hat(p) in span_C{p,q},
v_hat(p) in span_C{p,r}.
```

Since the three real vectors are linearly independent,

```text
span_C{p,q} intersect span_C{p,r}=span_C{p}.
```

Thus `v_hat(p)=alpha p` for some complex `alpha`. Divergence freedom gives

```text
0=p dot v_hat(p)=alpha |p|^2,
```

so `v_hat(p)=0`. This contradicts exact support.
`QED`

## The vertex-plane corollary

For each incident edge `e=[p,w_e]`, let `q_e` be its nearest other supported point and put

```text
Pi_e=span_R{p,q_e}.
```

Call the edge `p`-generic when `|p|` differs from both `|q_e|` and `|p+q_e|`. At every vertex of a
rank-three `DS`-outer support, all `p`-generic incident-edge radial planes coincide. Indeed, two
different `p`-generic planes would give `det(p,q_e,q_f)!=0` and the two-edge theorem would
contradict exact support.

The incident-edge directions at a vertex of a three-dimensional polytope span `R^3`: the tangent
cone is generated by those directions and contains the full-dimensional set `P-p`. Moreover,

```text
q_e-p=tau_e(w_e-p),
```

so the nearest-point radial planes carry the same directions as the edges. The radial planes of
all incident edges therefore cannot coincide. Consequently:

- if no `p`-generic edge exists, every incident edge has `|p|=|q_e|` or `|p|=|p+q_e|`;
- if a `p`-generic plane `Pi_*` exists, every incident edge with `Pi_e!=Pi_*` has one of those
  equalities, and at least one such edge exists.

Thus every vertex `p` of a rank-three `DS`-outer support has a nearest supported point `q_e` on
some incident edge such that

```text
|p|=|q_e|                 or                 |p|=|p+q_e|.       (*)
```

Full dimensionality guarantees an incident pair with nonzero determinant, but does not guarantee
that both edges in such a pair are `p`-generic. For example, in the anisotropic octahedron

```text
K=+-{2e_1,e_2,2e_3},       p=2e_1,
```

the edges toward `+-e_2` are `p`-generic and share `span_R{e_1,e_2}`, while the independent edges
toward `+-2e_3` are not `p`-generic because their endpoint length equals `|p|`.

### Bandwidth-two corner consequence

Now suppose `K` is contained in

```text
B_2={k in Z^3: max_j |k_j|<=2} minus {0}
```

and `p=(2 epsilon_1,2 epsilon_2,2 epsilon_3)` is a corner, with each `epsilon_j` equal to `+-1`.
For any `q in B_2`, put `r_j=epsilon_j(p_j+q_j)=2+epsilon_j q_j`. Then each `r_j` is an integer in
`[0,4]`. If `|p+q|=|p|`, then

```text
r_1^2+r_2^2+r_3^2=12.
```

The only three squares of integers in `[0,4]` summing to 12 are `4+4+4`. Hence every `r_j=2`,
which forces `q=0`, excluded from the support. The second alternative in (*) is therefore
impossible at a bandwidth-two corner. Every corner vertex of a rank-three `DS`-outer support must
have an incident edge whose nearest other supported point `q_e` satisfies

```text
|q_e|=|p|.
```

Since a bandwidth-two lattice point has squared length 12 only when all of its coordinates have
absolute value two, this necessary neighbor is another corner. This is a support-incidence
condition only; it does not by itself supply or classify an outer-stationary field.

## An exact support-populated witness

Take

```text
p=(0,0,2),       q=(1,0,1),       a=(2,0,0),
r=(0,1,1),       b=(0,2,0),
K=+-{p,q,a,r,b}.
```

This is the octahedral support `+-{2e_1,2e_2,2e_3}` with `q` and `r` inserted into two incident
edges. The functionals `(1,0,1)` and `(0,1,1)` expose `[p,a]` and `[p,b]`. Their supported edge
sets are respectively

```text
{p,q,a},                  {p,r,b},
```

so neither edge is support-clean. In both cases the inserted midpoint is the nearest other
supported point to `p`. The sums

```text
p+q=(1,0,3),              p+r=(0,1,3)
```

are absent and have the unique supported representations `{p,q}` and `{p,r}`. Both squared-length
triples are `(4,2,10)`, and `det(p,q,r)=2`. The two-edge theorem therefore excludes `DS`-outer
stationarity for every exact-support field on this populated support.

## A positive-stretching clean-edge witness

The hypotheses are nonempty and permit positive stretching. Take

```text
p=(0,0,2),       q=(1,0,0),
r=(0,1,0),       s=(-1,-1,0),
K=+-{p,q,r,s}.
```

Define the positive-representative coefficients by

```text
v_hat(p)=(4,-2,0),
v_hat(q)=(0,0,-1),
v_hat(r)=(1,0,0),
v_hat(s)=(0,0,-i),
```

and set `v_hat(-k)=conjugate(v_hat(k))`. Every displayed coefficient is nonzero and perpendicular
to its wavevector. In the repository's normalized Fourier coefficient convention, direct exact
Gaussian-rational convolution gives

```text
S=2.
```

With an unnormalized torus integral, the corresponding common volume factor must be restored; no
zero or nonzero conclusion changes.

The integer functionals

```text
(2,-1,1),       (-1,2,1)
```

expose exactly `[p,q]` and `[p,r]`. The unique absent sums are `(1,0,2)` and `(0,1,2)`, both with
squared-length triple `(4,1,5)`, and `det(p,q,r)=2`.

A self-contained test reconstructs `curl`, Leray projection, the quadratic convolution, its
linearization, and all real absent-mode covectors with `Fraction` Gaussian arithmetic. In the
coordinate order

```text
(basis_0 real, basis_0 imaginary, basis_1 real, basis_1 imaginary),
```

it obtains

```text
DS_(1,0,2)=(0,16,0,0),
DS_(0,1,2)=(0,48,0,80).
```

The complete generated absent inventory contains 26 signed modes, or 13 Hermitian pairs, and nine
representative covectors are nonzero. Thus the witness has positive stretching but is not outer
stationary, as the theorem requires.

## Exact outer inventory and truth boundary

For a field with finite support `K`, the cubic-gradient Fourier support lies in `K+K`. Under the
mean-zero convention the complete potentially nontrivial absent set is

```text
(K+K) minus (K union {0}).
```

Checking only modes outside a convenient bounding cube is weaker because absent modes inside that
cube may still carry the gradient.

The theorem now handles support-populated exposed edges through their nearest supported points and
retains the endpoint conclusion on the opposite-length equality branch. It does not resolve the
two branches in which the length at the endpoint being tested equals another block length, or
extract a contradiction from coplanar edge planes alone. The corner consequence is necessary,
not sufficient, and does not reduce the separately enumerated eight-representative frontier. The
result does not classify arbitrary finite support, prove existence or nonexistence of a continuum
extremizer, or turn outer stationarity into full stationarity. It proves neither global regularity
nor finite-time blowup and does not solve the Clay Millennium problem.
