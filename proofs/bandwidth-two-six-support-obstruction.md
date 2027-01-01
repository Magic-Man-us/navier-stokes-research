# A bandwidth-two obstruction through six representative modes

## Exact scope and theorem

Let

```text
B_2={k in Z^3: max_j |k_j|<=2} minus {0}.
```

Let `u` be a real Hermitian divergence-free trigonometric polynomial with exact signed Fourier
support `K=-K` contained in `B_2`. The complete potentially nonzero absent set for the first
variation of cubic stretching is

```text
A(K)=(-(K+K)) minus (K union {0}).                         (1)
```

This is the actual-support set. It includes holes inside `B_2`, not only characters outside the
bounding cube.

**Theorem.** If `K` has at most six positive Hermitian representative modes and both transverse
components of `DS(u)` vanish at every character in `A(K)`, then

```text
S(u)=0.                                                    (2)
```

This is a finite-dimensional theorem about one necessary absent-mode derivative system. It does
not classify seven-representative support, dense bandwidth-two fields, arbitrary finite Fourier
support, the occupied-mode equations, full stationarity, or continuum extremizers. It proves
neither regularity nor blowup and does not solve the Clay Millennium problem.

## The planarity-incidence certificate

For a unique unordered supported pair `{p,q}` whose sum produces an absent derivative character,
put `P=|p|`, `Q=|q|`, and `d=|p+q|`. Suppose `p,q` are noncollinear and `P,Q,d` are pairwise
distinct. In a common planar helical gauge, direct expansion of the two outer covectors gives the
fixed-input determinants

```text
4 P^2 Q d (P^2-Q^2)(P^2-d^2)(a_+-a_-)^2,
4 P Q^2 d (P^2-Q^2)(d^2-Q^2)(b_+-b_-)^2.                 (3)
```

If the first coefficient is nonplanar, the first determinant is nonzero and the outer equations
force the second coefficient to vanish. Exact support excludes that branch. The symmetric
argument applies to the first coefficient, so

```text
u_p,u_q belong to span_C{p,q}.                             (4)
```

Attach the primitive normal of this pair plane to both supported endpoints. Three exact
consequences drive the enumeration:

1. If a supported mode receives two distinct normals, its coefficient lies in two distinct
   radial planes. Their intersection is `span_C{k}`; divergence freedom then forces the
   coefficient to vanish, contradicting exact support.
2. If all three wave lengths of an active triad agree, its helical Vandermonde is zero.
3. If two coefficients in an active triad carry its wave-plane normal, their symmetrized
   stretching contraction is zero for every value of the third coefficient.

Thus a label conflict excludes exact support, while a support whose every active triad satisfies
item 2 or 3 has `S=0`. These statements are support-independent; the exhaustive computation below
only supplies their incidence hypotheses.

## Populated exposed edges

The geometric certificate does not require the interior of an exposed edge to be empty. Let `p`
be a vertex of `conv(K)`, let `E` be an incident exposed edge, and let `q` be the nearest other
supported point to `p` along `E`. An exposing functional shows that if

```text
a+b=p+q,
```

then `a,b` both lie on `E`: the sum has twice the strict face maximum. Parametrize the edge ray
from `p` by `t>=0`, with `q` at the smallest positive supported parameter `t_q`. The equation
becomes `t_a+t_b=t_q`. Minimality leaves only the unordered pair `{p,q}`. The same exposing
functional shows that `p+q` is absent.

Consequently, if `|p|,|q|,|p+q|` are pairwise distinct, the nearest populated-edge pair supplies
(4). Two incident exposed edges with nearest modes `q,r` and `det(p,q,r)!=0` impose distinct
radial planes and contradict exact support at `p`.

Of the 4,959 six-support conflict orbits below, 4,939 have this local populated-edge certificate.
The remaining 20 close by the more general planarity-incidence graph. The two counts are not
interchangeable.

The populated-edge dependency is `finite-support-clean-edge-obstruction.md`, commit
`098a5f9b9e28d61c941eef0442059c9943e86eb6`, with SHA-256
`49e66d66dd895d4f2a0860e7cebf505e630b2e84594434b00884a3ac0a968d7b`.

## Exhaustive six-support universe

There are 62 positive representatives in `B_2`, hence

```text
C(62,6)=61,474,519.                                       (5)
```

The cube contains 534 unoriented noncollinear signed triads. Adjoining three representatives to
each triad and deduplicating exact 62-bit support masks gives

```text
15,678,039 supports containing a noncollinear triad,
45,796,480 supports containing no noncollinear triad.
```

The second class has no nonzero incompressible stretching monomial. For every support in the first
class, the regression reconstructs all twelve signed modes, every active triad, every unordered
pair sum, and all of (1). Its exact first split is

```text
15,678,039  triad-containing supports,
     1,417  all-even supports,
15,563,102  supports whose active triads all close immediately,
   113,520  raw survivors,
     5,191  proper-cube survivor orbits.                    (6)
```

The 1,417 all-even triad-containing supports divide by two to supports in `B_1`. There are another
299 all-even six-subsets in the no-triad class. The parity test checks that no nonzero one-coset
case is hidden in the 1,417 all-even count. On contributing even characters,
`A(2K')=2A(K')`, and each tensor row gains only a nonzero common dilation factor. Vanishing
therefore descends to the sealed global bandwidth-one theorem in
`bandwidth-one-outer-system-reduction.md`, tag `breakthrough-8-bandwidth-one-no-go`, commit
`58777862b1ef97e1ee468b338111e9ce59530bd6`, SHA-256
`4d7d9fc734ff30ef42dd12da12bc61d728b9d6a577a958fd3de19f05b071a030`.

The orbit sizes and proper-cube stabilizers are

```text
orbit size  3, stabilizer 8:    4 orbits,
orbit size  6, stabilizer 4:   76 orbits,
orbit size 12, stabilizer 2:  801 orbits,
orbit size 24, stabilizer 1: 4310 orbits.                  (7)
```

Indeed,

```text
4*3+76*6+801*12+4310*24=113,520.
```

The regression independently applies all 24 rotations to every canonical support, so the four
size-three orbits really have stabilizer order eight.

## First per-orbit reduction

Applying the planarity-incidence certificate to the complete actual absent set gives

```text
distinct pair planes force a zero supported mode: 4,959,
all active triads have zero stretching:               222,
initially unresolved:                                  10. (8)
```

For every one of the 5,191 orbits, the exact ledger contains its support, positive half of (1),
support rank, active triads, every generic unique block, stabilizer data, and first certificate.
Its SHA-256 is

```text
d7cc918c5bd4bb3417cf003c989395b726b248db732634e56adf687d6df8f0e1.
```

The ten provisional exceptions comprise nine rank-two supports and one rank-three support.

## Restricted tensor for the ten exceptions

For a rank-two support, let `n` be its primitive support-plane normal. A mode already constrained
by (4) keeps one coordinate multiplying `n cross k`. An unconstrained mode keeps that planar
coordinate and a normal coordinate multiplying `n`. Negative-mode coordinates are Hermitian
conjugates in the same canonical basis. The regression expands every absent derivative row and
the complete stretching cubic in this integer coordinate system.

The ten canonical supports close as follows:

| index | positive support | exact closure |
|---:|---|---|
| 0 | `(0,0,1),(0,0,2),(0,1,-2),(0,1,-1),(0,1,0),(0,2,-2)` | singleton rows |
| 1 | `(0,0,1),(0,0,2),(0,1,-1),(0,1,0),(0,1,1),(0,2,0)` | restricted cubic zero |
| 2 | `(0,0,1),(0,0,2),(1,-1,-2),(1,-1,-1),(1,-1,0),(2,-2,-2)` | singleton rows |
| 3 | `(0,0,1),(0,0,2),(1,-1,-1),(1,-1,0),(1,-1,1),(2,-2,0)` | Hermitian cycle I |
| 4 | `(0,0,1),(1,-1,-1),(1,-1,0),(2,-2,-2),(2,-2,-1),(2,-2,0)` | singleton rows |
| 5 | `(0,0,2),(0,1,-1),(0,1,1),(0,2,-2),(0,2,0),(0,2,2)` | restricted cubic zero |
| 6 | `(0,0,2),(1,-1,-1),(1,-1,1),(2,-2,-2),(2,-2,0),(2,-2,2)` | restricted cubic zero |
| 7 | `(0,1,-2),(1,-1,1),(1,0,-1),(2,-2,2),(2,-1,0),(2,0,-2)` | Hermitian cycle II |
| 8 | `(0,1,-1),(0,2,-2),(1,-2,1),(1,-1,0),(1,0,-1),(2,-2,0)` | restricted cubic zero |
| 9 | `(0,1,-1),(1,-2,-1),(1,-1,-2),(1,-1,2),(1,2,-1),(2,-1,-1)` | rank-three contradiction |

Four restricted stretching polynomials are identically zero. In three other rank-two cases, a
singleton absent row is a nonzero forced-planar amplitude times one remaining normal coordinate.
Those rows force normal coordinates to vanish, and every stretching monomial contains one of the
forced-zero coordinates.

### Hermitian cycle I

For support 3, use nonzero planar amplitudes `A,B,C,D` and remaining normal amplitudes `e,f`. Four
raw integer rows, divided by their common nonzero factors, are

```text
16 e D       =  7 f C,
16 conj(e) D =  7 B f,
 5 e C       =  8 A f,
 8 conj(A) f = -5 conj(e) B.                              (9)
```

If `f=0`, the third equation and exact support give `e=0`. Otherwise the first two equations give
`|B|=|C|`. With

```text
Z=conj(C)f+conj(f)B,
S/4=e Z-conj(e Z),
```

the last two equations and their Hermitian conjugates give

```text
Z=5 e (|C|^2-|B|^2)/(8 A)=0.
```

Thus `S=0` on this cycle.

### Hermitian cycle II

For support 7, use nonzero planar amplitudes `P,D,W,X` and normal amplitudes `e,f`. The four rows
are

```text
16 e X       =  9 f W,
16 conj(e) X =  9 P f,
11 e W       = 24 f D,
24 conj(f) D =-11 conj(P) e.                              (10)
```

If `f=0`, the third equation gives `e=0`; otherwise the first two give `|P|=|W|`. Since

```text
Z=conj(W)f+conj(f)P,
-S/36=e Z-conj(e Z),
```

the last two rows give

```text
Z=11 e (|W|^2-|P|^2)/(24 D)=0.
```

Again `S=0`.

### The rank-three sign contradiction

The four generic blocks in support 9 share primitive normal `n=(1,-1,-1)` and force the modes

```text
(0,1,-1), (1,-1,2), (1,2,-1)
```

into `n perp`. Write the nonzero coefficient at `a=(0,1,-1)` as
`A*(n cross a)=A*(2,1,1)`. At `f=(2,-1,-1)`, the integer transverse basis is

```text
(0,1,-1), (2,2,2),
```

with coordinates `F0,F1`. The polarization-zero absent rows at `(-2,0,2)` and `(2,-2,0)` have
raw coefficients

```text
-32 A F0-80 A F1,
 32 A conj(F0)-80 A conj(F1).                             (11)
```

After division by common factors these are

```text
A*(2 F0+5 F1)=0,
A*(2 conj(F0)-5 conj(F1))=0.
```

Exact support gives `A!=0`. Conjugating the second equation and combining it with the first gives
`F0=F1=0`, contradicting exact support at `f`. This orbit has no exact-support solution of the
absent derivative system, regardless of `S`.

The final ten-orbit ledger includes every restricted row, integer vector, Fraction-valued
stretching coefficient, actual absent mode, and closure. Its SHA-256 is

```text
d38a57ed861ab6d99113fbd2b28448e55f8060c45b360cd10c5aabd1c733195e.
```

This gives four zero restricted cubics, three singleton closures, two Hermitian-cycle closures,
one rank-three contradiction, and no unresolved orbit.

## Exact-support branches and dependencies

The tensor restrictions first use exact support to exclude coefficient-zero branches. If a
nominal six-representative coefficient is zero, its actual support has at most five positive
representatives and is covered by `bandwidth-two-five-support-obstruction.md`, commit
`a8928c5703f968613f3c4931aa44db5ece278e86`, SHA-256
`a677e6093e55e78d1d907dce37c6603e04912fb1e400751461bd7f901c8d8ff9`.
Together with the all-even bandwidth-one dependency, this proves (2) for every support size from
zero through six.

## Exact reproduction

The repository regression uses only the Python standard library for exact conclusions. It imports
the committed five-support geometry helpers through normal pytest module loading, reads no
`/tmp` artifact, and imports neither NumPy nor SciPy. It regenerates both promoted ledgers in
memory.

```text
uv run pytest -q tests/test_bandwidth_two_six_support_obstruction.py
uv run ruff check tests/test_bandwidth_two_six_support_obstruction.py
uv run mypy tests/test_bandwidth_two_six_support_obstruction.py
```

An independent hostile enumeration checker reproduced the census, orbit/stabilizer distribution,
actual absent sets, and all first-stage certificates; its SHA-256 is
`bcfb2cec5c58c566b530081e5084e4695ae379ba3b64e5edbf92fce981e9cd20`. A separate raw-tensor checker
reproduced every restricted row and cubic term in the ten exceptions; its SHA-256 is
`c9560365ee09285aba80e89cca0cbd8d0f825ea8ccac25c5a8eb3790e0096940`. Both hostile reviews reported
no finding. Repository integration remains an orchestrator decision.

## First unresolved support size

A bandwidth-two counterexample to (2), if one exists, requires at least seven positive
representatives, fourteen signed modes, twenty-eight Hermitian real coefficient coordinates,
mixed parity, and enough multiply represented absent sums to escape both incidence and exceptional
row closures. No such example is constructed here.
