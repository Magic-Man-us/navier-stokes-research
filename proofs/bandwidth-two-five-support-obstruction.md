# A bandwidth-two obstruction through five representative modes

## Scope and theorem

Let

```text
B_2={k in Z^3: max_j |k_j|<=2} minus {0}.
```

Let `u` be a real Hermitian divergence-free trigonometric polynomial whose exact signed Fourier
support `K=-K` lies in `B_2`. The complete potentially nonzero absent set for the first variation
of cubic stretching is

```text
A(K)=(-(K+K)) minus (K union {0}).                         (1)
```

This definition includes holes inside `B_2`; it is not only the exterior `B_4\B_2` shell.

**Theorem.** If `K` has at most five positive Hermitian representative modes and both transverse
components of `DS(u)` vanish at every mode in `A(K)`, then

```text
S(u)=0.                                                    (2)
```

This is an exact finite-dimensional support theorem. It does not classify six-mode supports,
dense bandwidth-two fields, arbitrary finite Fourier support, the inner stationary equations, or
continuum extremizers. It proves neither regularity nor blowup and does not solve the Clay
Millennium problem.

## Exact tensor and the generic unique-pair branch

Select the positive representative of a signed mode pair by requiring its first nonzero
coordinate to be positive. At each signed mode `k`, use the same integer transverse basis as at
its positive representative. After removing the common factor `i`, the exact contraction is

```text
T(a,b,c)=|k_a|^2 b_a . [b_b cross (k_c cross b_c)]
```

when the three signed wavevectors sum to zero, and zero otherwise. Differentiating the complete
cubic in all three slots gives the two quadratic covectors at each absent character.

Suppose an absent character has the unique unordered supported representation `{p,q}`. If

```text
|p|, |q|, |p+q| are pairwise distinct,                     (3)
```

the exact mixed-helicity unique-pair theorem has only three real branches: the coefficient at
`p` is zero, the coefficient at `q` is zero, or both coefficients lie in the common complexified
wave plane `span_C{p,q}`. Exact support excludes the first two branches. Call (3) a *generic
unique block*.

Here is the branch calculation. Put `P=|p|`, `Q=|q|`, and `d=|p+q|`. In a common planar helical
gauge, write the two coefficients as `(a_+,a_-)` and `(b_+,b_-)`. Direct expansion of the two
outer polarization rows from `T`, after suppressing a common nonzero geometry factor, gives
fixed-input determinants

```text
4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2,
4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(b_+-b_-)^2.                (3a)
```

If the first coefficient is not planar, the first determinant is nonzero under (3), so the two
outer equations force the second coefficient to be zero. Exact support rules that out; hence the
first coefficient is planar. The symmetric determinant gives the same conclusion for the second.
In this gauge `a_+=a_-` and `b_+=b_-` mean exactly that the corresponding divergence-free vectors
lie in `span_C{p,q}`. This argument does not divide by an individual helicity coordinate.

Three elementary consequences close the finite enumeration:

1. **Equal shell.** If all three wave lengths in an active triad agree, every helical monomial
   has three curl eigenvalues chosen from `{L,-L}`. Two repeat, so its Vandermonde and stretching
   coefficient vanish.
2. **Two planar endpoints.** If two coefficients of an active rank-two triad lie in its wave
   plane, that triad's stretching coefficient is zero for every value of the third coefficient.
   If the third vector is normal to the plane, each symmetrized contraction is zero by planar
   parity; if it is planar, the sum is the two-dimensional enstrophy cancellation. The exact
   tensor test checks both components coefficient by coefficient.
3. **Conflicting pair planes.** If one coefficient `u_k` belongs to `span_C{k,p}` and
   `span_C{k,q}` for distinct planes, their intersection is `span_C{k}`. Divergence freedom gives
   `u_k perpendicular k`, hence `u_k=0`, contradicting exact support.

## The complete exterior bandwidth-two census

The dense cube `B_2` has 62 positive representatives, 124 signed modes, and 248 Hermitian real
coordinates. Its quadratic sumset reaches `B_4`. The exterior `B_4\B_2` has 302 positive
representatives, 604 signed characters, and 1,208 real rows.

The exact pair counts and complexified row ranks are

| type | signed blocks | pairs | rank |
|---|---:|---:|---:|
| `(0,0,3)` | 6 | 25 | 2 |
| `(0,0,4)` | 6 | 13 | 2 |
| `(0,1,3)` | 24 | 20 | 2 |
| `(0,1,4)` | 24 | 10 | 2 |
| `(0,2,3)` | 24 | 15 | 2 |
| `(0,2,4)` | 24 | 8 | 2 |
| `(0,3,3)` | 12 | 10 | 2 |
| `(0,3,4)` | 24 | 5 | 2 |
| `(0,4,4)` | 12 | 3 | 1 |
| `(1,1,3)` | 24 | 16 | 2 |
| `(1,1,4)` | 24 | 8 | 2 |
| `(1,2,3)` | 48 | 12 | 2 |
| `(1,2,4)` | 48 | 6 | 2 |
| `(1,3,3)` | 24 | 8 | 2 |
| `(1,3,4)` | 48 | 4 | 2 |
| `(1,4,4)` | 24 | 2 | 2 |
| `(2,2,3)` | 24 | 9 | 2 |
| `(2,2,4)` | 24 | 5 | 2 |
| `(2,3,3)` | 24 | 6 | 2 |
| `(2,3,4)` | 48 | 3 | 2 |
| `(2,4,4)` | 24 | 2 | 2 |
| `(3,3,3)` | 8 | 4 | 2 |
| `(3,3,4)` | 24 | 2 | 2 |
| `(3,4,4)` | 24 | 1 | 2 |
| `(4,4,4)` | 8 | 1 | 0 |

Characters have disjoint monomial supports, so the total exact row rank is

```text
1208-12-2*8=1180.                                         (4)
```

For the unique extreme block

```text
r=(3,4,4), p=(-1,-2,-2), q=(-2,-2,-2),
```

direct contraction gives

```text
q_0=-4096 x_0 y_1+3712 x_1 y_0,
q_1=-384 x_0 y_0.                                         (5)
```

Put `A=x_0 y_1`, `B=x_1 y_0`, `C=x_0 y_0`, and `F=32A-29B`. The identities

```text
32 A^2=A F+29(x_1 y_1)C,
29 B^2=-B F+32(x_1 y_1)C
```

give the real radical

```text
sqrt_R(<F,C>)=<A,B,C>
 =<x_0,x_1> intersect <y_0,y_1> intersect <x_0,y_0>.       (6)
```

The nonzero branch in (6) is precisely the common-wave-plane branch.

## Four positive representatives

There are exactly 534 unoriented noncollinear signed triads in `B_2`. On each exact
three-representative support, a generic unique absent difference kills its triad by the two
planar-endpoint rule, or an equal-shell triad vanishes by its Vandermonde; the exact enumeration
leaves no exception. Supports with fewer representatives contain no noncollinear triad and hence
no nonzero stretching monomial.

Now adjoin every possible fourth positive representative to all 534 triads and rerun the same
test using the full four-pair actual support.

Proper-cube canonicalization leaves exactly five candidate support orbits:

```text
(0,1,-1), (0,2,-2), (2,1,2), (2,2,1)       squares 9,2,9
(1,-2,1), (1,1,0), (2,-1,1), (2,2,0)       squares 6,6,2
(1,-2,0), (1,1,0), (2,-1,0), (2,2,0)       squares 5,5,2
(0,1,-2), (1,0,2), (1,1,0), (2,2,0)        squares 2,5,5
(0,1,0), (1,0,0), (1,1,0), (2,2,0)         squares 2,1,1.
```

Each has one unoriented noncollinear triad and two further generic unique blocks. Those blocks
force the equal-length pair into the common rank-two support plane. Direct tensor substitution
kills both polarizations of the remaining coefficient. Thus every four-representative exact
support has zero stretching under (1).

## Five positive representatives

There are

```text
C(62,5)=6,471,002
```

five-pair supports. Exactly 878,526 contain a noncollinear triad; the other 5,592,476 have no
stretching monomial. Reconstructing every signed support, every active triad, every unordered pair
sum, and the complete set (1) gives

```text
878,526  triad-containing candidates,
    771  all-even supports,
874,503  supports whose every triad is already killed,
  3,252  raw survivors,
    190  proper-cube survivor orbits.                       (7)
```

The 771 all-even supports reduce under `k -> k/2` to the separately sealed global bandwidth-one
outer-system theorem in `bandwidth-one-outer-system-reduction.md`, tag
`breakthrough-8-bandwidth-one-no-go`, commit `58777862b1ef97e1ee468b338111e9ce59530bd6`.
The sealed dependency's SHA-256 is
`4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030`.
On the contributing even characters, (1) scales as `A(2K')=2A(K')`, and every tensor row gains
only a nonzero common dilation factor, so row vanishing descends to the bandwidth-one system.
They are not discharged by the four-representative result: they still have five representative
pairs.

The 190 orbit sizes are

```text
14*6+88*12+88*24=3,252.                                   (8)
```

Their active-triad counts are `1:173`, `2:5`, and `3:12`. After the first filter every orbit has
exactly one provisional survivor. Their positive absent-set sizes are

```text
11:12, 13:18, 14:10, 16:3, 18:147.                        (9)
```

Exactly 50 orbits have rank-two wave support. In every non-equal-shell active triad, generic
unique blocks force at least two coefficients into the common support plane, so every active
triad vanishes.

The other 140 have rank-three wave support. Every one has a supported mode constrained by generic
unique blocks to two distinct pair planes. The numbers of conflicting supported modes per orbit
are

```text
1:20, 3:11, 4:109.                                        (10)
```

The conflicting-plane rule contradicts exact support in all 140 cases. Hence the size-five
classification is

```text
all active triads zero:                  50,
distinct pair planes force a zero mode: 140,
unresolved:                               0.              (11)
```

If a coefficient takes a zero branch, its actual support has at most four representatives and is
covered by the preceding case. Equations (7)--(11) prove the theorem through five representatives.

The deterministic five-support orbit digest is
`3fe45a26559d8607ecb93a4b456985f898c5ebc56d0b87ffc4221f1117f51fed`.
The per-orbit reduction digest is
`b988ae96614f27274bc853ca8dd2263bfe1ba1e7334ed6f25bf151ee1b85ca6b`.

## A local shell-thickening obstruction

This last result is separate from the five-support theorem. Let `C=R^52` be the Hermitian `B_1`
coefficient space and `W=R^196` the `B_2\B_1` shell. Let `F(c,w)` be the 1,208 real exterior
covectors in `B_4\B_2`. Then

```text
F(c,0)=0,                  F(c,w)=L_c w+Q(w).             (12)
```

Order the 13 positive `B_1` representatives lexicographically as `k_j`, and set

```text
z_(k_j,0)=(j mod 5+1)+i(2j mod 7+1),
z_(k_j,1)=(3j mod 7+1)+i(5j mod 11+1).
```

All 52 real coordinates are nonzero and the stripped cubic satisfies

```text
S_tilde/i=7114.
```

The core is not an actual-support solution: 84 of 98 positive shell complex rows are nonzero,
beginning with

```text
q_((0,0,2),0)=1912-184i.                                  (13)
```

The integer exterior-versus-shell matrix for `L_c` is `1208 by 196`, has maximum entry 78,400,
and SHA-256

```text
1df948b4a5acdf28d83dc3fb2620f73040a0e3827b7a6c6ec2f3878be2fb813f.
```

A deterministic 196-row minor has determinant

```text
614650793 mod 1000000007.                                 (14)
```

Thus `L_c` is injective over the rationals and reals. Finite-dimensional norm equivalence gives
`||L_c w||>=alpha||w||` for some `alpha>0`; continuity preserves half this bound for nearby
cores, while `||Q(w)||<=M||w||^2`. Equation (12) then forces `w=0` for every sufficiently small
solution. Shrinking the core neighborhood so that (13) stays nonzero excludes actual-support
solutions throughout that neighborhood.

This is one local no-thickening theorem, not a global dense-bandwidth-two theorem.

## Exact reproduction

The standard-library regression reconstructs the tensor, all actual absent sets, the complete
four- and five-representative enumerations, both certificate ledgers, the dense exterior census,
and the local integer minor. It reads no `/tmp` artifact and uses neither NumPy nor SymPy for an
exact conclusion.

```text
uv run pytest -q tests/test_bandwidth_two_five_support_obstruction.py
uv run ruff check tests/test_bandwidth_two_five_support_obstruction.py
uv run mypy tests/test_bandwidth_two_five_support_obstruction.py
```

## First unresolved support size

A bandwidth-two counterexample to (2), if one exists, needs at least six positive representative
modes, twelve signed modes, twenty-four Hermitian real coordinates, mixed parity, and enough
multiply represented absent differences to avoid conflicting pair planes. No such example is
constructed here.
