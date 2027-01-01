# B107 exact forced reachability of the B85 critical axes

Date: 2026-08-29

## Verdict

The full frozen-launch linearization has nonzero projections onto all four
dominant coordinate axes reported for the B85 critical component at exact
Krylov depth three.

Let

```text
U0=P0+S0,
F=DN(P0)S0=2Q(P0,S0),
A=-Lambda+DN(U0).
```

Exact Gaussian-rational convolution gives

```text
support(F,AF,A^2F,A^3F)=(160,3156,35962,263050).          (1)
```

For each of B85's four dominant real-coordinate records, its coordinate is
exactly zero in `F`, `AF`, and `A^2F`, and exactly nonzero in `A^3F`.  Thus the
B85 sector cannot be discarded from the B104 finite-horizon input-output core
on a support-unreachability or vertical-grade argument.

This coordinate statement does not put any coordinate unit vector in the
four-vector span `span{F,AF,A^2F,A^3F}`.  In particular, it supplies no
controllability rank theorem.

This is a reachability theorem, not a gain or instability theorem.  B85's
positive Ritz value remains floating evidence for a noninvariant finite
compression; B107 does not prove a full-operator eigenvalue, nonzero overlap
with that Ritz eigenvector, growth of the forced response, nonlinear remainder
control, B95 entry, global continuation, or a Clay result.

## Frozen sources

The executable fails closed on:

| artifact | SHA-256 |
| --- | --- |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `tests/test_finite_support_clean_edge_obstruction.py` | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `research/b85-one-hop-closure-spectral-frontier.md` | `4a0dd59025b4076fd5993c85972ca2542b12e24141a59d33bc75f25d2c957b0d` |
| `research/b87-independent-dynamical-route-audit.md` | `039de5cfbbe82525c3b8966fdb9a0785a4eabdd526bed51862aacce089ee49a8` |

The B85 source identifies the four dominant records and their membership in
its 2,264-dimensional strongly connected critical component.  The B87 source
audits the physical/normalized relation.  B107 independently reconstructs the
physical B56 launch and every exact Krylov coefficient used below.

## Exact operator and normalization

The repository convention is

```text
Q(v,w)=(P[v cross curl(w)]+P[w cross curl(v)])/2,
DN(v)w=2Q(v,w).
```

The B56 launch splits into 40 planar modes and four horizontal-mean shear
modes.  The forcing `F=DN(P0)S0` therefore has 160 nonzero modes.  Every action
uses the complete 44-mode launch:

```text
A r=DN(U0)r-Lambda r.                                    (2)
```

No planar-only grade-preserving operator is substituted in (2).

B87 proves the normalized equation under

```text
U(t)=L v(s),       s=L^2 t,       L=4394.
```

Writing `U0=L c0` gives

```text
A_phys
 =DN(U0)-Lambda
 =L DN(c0)-Lambda
 =L^2 [L^-1 DN(c0)-L^-2 Lambda]
 =L^2 A_norm.                                             (3)
```

If `P0=L p0` and `S0=L s0`, the normalized forced term is
`F_norm=L^-1 DN(p0)s0`, whereas

```text
F_phys=DN(Lp0)(Ls0)=L^2 DN(p0)s0=L^3 F_norm.              (4)
```

Therefore, at Krylov depth `j`,

```text
A_phys^j F_phys=L^(2j+3) A_norm^j F_norm,   j=0,1,2,3.    (5)
```

Every factor is strictly positive.  Equations (3)--(5) preserve exact zero
and nonzero status but do not transfer a gain bound without also transforming
time and input/output norms.  The physical exact computation below therefore
answers the narrow B85 reachability question without importing a floating
matrix.

## Exact Krylov ledger

The canonical permanent field digests are:

| field | support | SHA-256 |
| --- | ---: | --- |
| `F` | 160 | `7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2` |
| `AF` | 3,156 | `664b88314d6d039a0b5e43de6fc85c2305a7f3447d97e86c2eb6aaa59f173ae7` |
| `A^2F` | 35,962 | `d4e75eee708f687cb428436d9b9c502dadd77716de8d409ae7f8bbd5af56d55c` |
| `A^3F` | 263,050 | `9f31e9a2596fde0f77169548f1c2e5604b6b1f5b84c32b4e37e4238f4ee41199` |

For a representative Fourier mode `k`, let `(e0(k),e1(k))` be the repository's
exact orthogonal integer transverse frame.  A B85 real coordinate is the real
or imaginary part of

```text
<e1(k),u_hat(k)>/<e1(k),e1(k)>.                          (6)
```

The four dominant B85 records and the exact SHA-256 digests of their reduced
nonzero `A^3F` fractions are:

| mode | phase of basis-1 coordinate | sign in `A^3F` | exact fraction digest |
| --- | --- | ---: | --- |
| `(6841,-7022,-4)` | imaginary | positive | `8a2ccb2b0fc4c00807186ea78ddc6d1069259b9f637a795e897fc5cf74cec02f` |
| `(6841,-7022,+4)` | imaginary | negative | `49b6b26f4701f2c025cfbb48737547a2ba585f5cef1a70c374d89b29497a1733` |
| `(250,-4825,-4)` | real | negative | `13e9af3e458eb8018e89559cada7a35b4d10307f325cad950a683b1eb9144104` |
| `(250,-4825,+4)` | real | positive | `4fb8e12b1e3d17e6e04cc9aa095fe1724f8a48b6079d60918e9e10afe737a394` |

The executable proves the corresponding four coordinates are zero at depths
zero, one, and two before checking the nonzero reduced numerator at depth
three.  The modes themselves already occur in `A^2F`, but only in the opposite
sine/cosine phase coordinate.  This is why a support-only calculation would
have produced the wrong minimal depth.

Here “reaches an axis” means only that the corresponding coordinate
projection is nonzero.  It does not mean that the coordinate unit vector
belongs to the four-vector Krylov span.

## Consequence for B104

B104's actual frozen starting pair must be

```text
A_full(0)=-Lambda+DN(P0+S0),
B_full(0) contains F.                                    (7)
```

Equations (1)--(7) prove that a block-Arnoldi or Riccati core based only on the
planar grade-one and grade-two B99 blocks omits a forced direction that reaches
the four dominant B85 critical axes after three applications of the full
operator.  Any valid finite-horizon certificate must therefore do one of the
following:

1. include the reachable B85 component and its outgoing leakage in the signed
   finite core; or
2. provide a rigorous transfer bound charging the complete portal through
   those coordinates.

Declaring the B85 sector unreachable is no longer an admissible simplification.

The theorem does not determine the size of the time-integrated transfer.  A
Krylov coordinate can be nonzero while its finite-horizon gain is small, and
different Krylov contributions can cancel.  Conversely, B85's floating
positive compression value cannot be promoted to a PDE instability because
the finite space leaks.  Those quantitative questions remain the next step.

## Permanent verification artifact and accepted status

```text
tests/test_b107_forced_critical_reachability.py
```

The pre-promotion executable candidate had SHA-256
`757f92f6a2db72b733286a58675bc00c6aa00f29d54101841d96073930757614`.
The permanent executable adds this proof's source lock, so its final stable
hash is recorded in `README.md`, the research journal, and the final hostile
review rather than embedded here; this avoids a circular proof/test hash
dependency.

The accepted clean replay reconstructed all 263,050 third-depth coefficients:

```text
6 passed in 94.92 s
wall 99.36 s
maximum RSS 1,239,088 KiB
swaps 0.
```

An independent separate-process hostile probe rebuilt the launch split, full
operator chain, all coordinate phases, normalization factors, and digests.  It
rejected eight of eight mutations:

```text
wall 98.42 s
maximum RSS 1,201,996 KiB
swaps 0.
```

Ruff check/format and Python compilation passed for both frozen artifacts.
The accepted permanent hostile review is
`research/b107-final-certificate-review.md`.
