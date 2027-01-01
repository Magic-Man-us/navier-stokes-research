# B107 exact forced critical reachability: final hostile review

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The frozen B107 executable independently reconstructs the physical B56 launch,
the exact split `U0=P0+S0`, the cross forcing `F=DN(P0)S0`, and the full
physical operator

```text
A=-Lambda+DN(U0).
```

The support counts and canonical exact-field digests reproduce through
`A^3F`.  For each of the four basis-1 phase records reported as the dominant
coordinates of B85's 2,264-dimensional critical component, the selected exact
coordinate vanishes in `F,AF,A^2F` and is nonzero in `A^3F`, with the
reported sign and fraction digest.

The inference boundary is correctly narrow.  B107 proves nonzero projections
onto four reported coordinate axes.  It does not prove that any coordinate
unit vector lies in the four-vector Krylov span, that the complete floating
Ritz vector has nonzero forced overlap, that a time-integrated response has
positive or large gain, or that the full leaking operator is unstable.  The
report states these nonclaims explicitly and does not use the exact
reachability result to promote B85's floating finite-compression eigenvalue.

## Frozen pre-promotion reviewed bytes

```text
/tmp/b107_forced_critical_reachability.md
054360fcdc5780a925782ba06fac40083be0e2567357d71c393309608fee9433

/tmp/test_b107_forced_critical_reachability.py
757f92f6a2db72b733286a58675bc00c6aa00f29d54101841d96073930757614
```

Both digests matched before the review and before each independent hostile
reconstruction.

The promoted stable proof and executable bytes are:

```text
proofs/b107-forced-critical-reachability.md
dbf03b75ebc6f1c11b46fd68419421c68002ed3224ced536840f1ce156d03e4f

tests/test_b107_forced_critical_reachability.py
67b747b4f86ce40c02e5567b4525e2b88e5a754e24c5b031e828a0fde103130e
```

The proof changes only the accepted normalization, inference-boundary,
permanent-path, and verification wording.  The executable adds the B107 proof
lock, renames the source-lock test, and imports the already-used moving-field
helper directly so canonical mypy does not see a transitive `Any`.  The exact
Krylov fields, coordinate records, and frozen digests are unchanged.

## Findings

No actionable findings.

## 1. Source and launch reconstruction

All six frozen upstream permanent source locks match current bytes.  The
promoted executable additionally locks the B107 proof at the digest above:

```text
tests/test_b56_attenuated_two_scale_launch.py
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d

tests/test_finite_support_clean_edge_obstruction.py
a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346

proofs/b96-first-picard-entry-frontier.md
c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4

tests/test_b96_first_picard_entry_frontier.py
08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b

research/b85-one-hop-closure-spectral-frontier.md
4a0dd59025b4076fd5993c85972ca2542b12e24141a59d33bc75f25d2c957b0d

research/b87-independent-dynamical-route-audit.md
039de5cfbbe82525c3b8966fdb9a0785a4eabdd526bed51862aacce089ee49a8
```

The independent probe did not call the B107 `_chain()` helper.  Starting
from the locked B56 constructor, it recovered:

```text
support(U0)     44
support(P0)     40
support(S0)      4
P0 intersect S0 empty
P0+S0           U0 exactly
U0 digest
090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4.
```

Here `P0` is the complete vertical-grade-zero field and `S0` is the
complete horizontal-mean field.  Every launch mode is owned by exactly one
piece.  No launch row is omitted.

The repository nonlinear derivative is

```text
DN(v)w
 =Pi[w cross curl(v)+v cross curl(w)].
```

The probe reconstructed both placements and obtained the exact equality

```text
DN(P0)S0=DN(S0)P0=2Q(P0,S0).
```

Thus the factor of two in the polarized notation is present.  Replacing the
forcing by one half of this field preserved support but changed the exact
field digest and was rejected.

## 2. Full-operator Krylov reconstruction

Each hostile-probe step independently applied

```text
r -> DN(U0)r-Lambda r
```

using all 44 launch modes.  It did not substitute the planar-only operator.
The exact ledger reproduced:

| field | nonzero support | SHA-256 |
| --- | ---: | --- |
| `F` | 160 | `7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2` |
| `AF` | 3,156 | `664b88314d6d039a0b5e43de6fc85c2305a7f3447d97e86c2eb6aaa59f173ae7` |
| `A^2F` | 35,962 | `d4e75eee708f687cb428436d9b9c502dadd77716de8d409ae7f8bbd5af56d55c` |
| `A^3F` | 263,050 | `9f31e9a2596fde0f77169548f1c2e5604b6b1f5b84c32b4e37e4238f4ee41199` |

The field accumulator removes exact-zero vectors.  These are counts of
nonzero exact Fourier coefficients, not candidate dictionary keys.

Omitting `S0` from the operator already changes the `AF` digest.  Therefore
the frozen full-chain digest cannot accidentally be reproduced by a
planar-only or grade-preserving action.

## 3. B85 coordinates and exact minimal selected phase depth

For a mode `k`, the review rebuilt the repository's two exact integer
transverse vectors.  B85's `basis 1` is the second, zero-based vector
`e1(k)`.  Because the frame is orthogonal but not normalized, the complex
coordinate is exactly

```text
dot(e1(k),u_hat(k))/dot(e1(k),e1(k)).
```

The B85 refinement computes its floating Ritz vector only after choosing the
exact 2,264-record component, then maps each local top-vector index back as
`records[component[index]]`.  Hence the four record identities are exact
members of the reported critical component even though their displayed Ritz
amplitudes and the Ritz eigenvalue are floating.

The selected phase reconstruction is:

| mode | basis/phase | depths 0--2 | sign at depth 3 | fraction digest |
| --- | --- | --- | ---: | --- |
| `(6841,-7022,-4)` | basis 1, imaginary | exactly zero | positive | `8a2ccb2b0fc4c00807186ea78ddc6d1069259b9f637a795e897fc5cf74cec02f` |
| `(6841,-7022,+4)` | basis 1, imaginary | exactly zero | negative | `49b6b26f4701f2c025cfbb48737547a2ba585f5cef1a70c374d89b29497a1733` |
| `(250,-4825,-4)` | basis 1, real | exactly zero | negative | `13e9af3e458eb8018e89559cada7a35b4d10307f325cad950a683b1eb9144104` |
| `(250,-4825,+4)` | basis 1, real | exactly zero | positive | `4fb8e12b1e3d17e6e04cc9aa095fe1724f8a48b6079d60918e9e10afe737a394` |

The first pair of reduced fractions has numerator/denominator bit lengths
`407/374`; the second pair has bit lengths `550/519`.  Thus nonzero status
is not a floating underflow or tolerance decision.

All four Fourier modes already occur in `A^2F`, but their selected phase
coordinate is exactly zero there and the opposite basis-1 phase is nonzero.
The exact first depth is therefore phase-sensitive.  A support-only
calculation would incorrectly report depth two.

The title's word “axes” must retain this precise interpretation: four
coordinate projections of `A^3F` are nonzero.  The calculation does not
show that the individual coordinate unit vectors themselves belong to
`span{F,AF,A^2F,A^3F}`.

## 4. Physical and normalized scaling

With the B87 convention

```text
U(t)=L v(s),   s=L^2 t,   L=4394,
```

the normalized equation is

```text
v_s=L^-1 N(v)-L^-2 Lambda v.
```

Writing `U0=L c0` gives the exact operator identity

```text
A_phys
 =DN(U0)-Lambda
 =L DN(c0)-Lambda
 =L^2 [L^-1 DN(c0)-L^-2 Lambda]
 =L^2 A_norm.
```

For normalized split fields `p0,s0`, the normalized forced term is
`F_norm=L^-1 DN(p0)s0`, while

```text
F_phys=DN(Lp0)(Ls0)=L^2 DN(p0)s0=L^3 F_norm.
```

Consequently

```text
A_phys^j F_phys=L^(2j+3) A_norm^j F_norm,   j=0,1,2,3.
```

Every factor is strictly positive.  The exact physical computation therefore
preserves both zero and nonzero status of every normalized B85 coordinate.
Using `L` rather than `L^2` for the operator scaling was one of the hostile
mutations and was rejected.

This scaling does not transfer a magnitude bound or gain estimate without
also transforming time and input/output norms.  B107 claims only the
zero/nonzero reachability invariant.

## 5. Key inference audit

The exact result is

```text
ell_i(F)=ell_i(AF)=ell_i(A^2F)=0,
ell_i(A^3F) != 0
```

for four exact coordinate functionals `ell_i`.  It rules out only the claim
that those B85 records are inaccessible by support, vertical grade, or the
frozen full-operator Krylov graph.

It does **not** establish any of the following:

1. `e_i` belongs to the four-vector Krylov subspace for any coordinate unit
   vector `e_i`;
2. the exact forcing has nonzero inner product with B85's floating Ritz
   eigenvector or its left Ritz vector;
3. the time-dependent B104 forcing has a nonzero response at a specified
   endpoint;
4. the relevant finite-horizon forced-response norm is large;
5. the positive Ritz value belongs to the full infinite operator; or
6. the large B85 leakage can be ignored.

Even a nonzero Taylor/Krylov coefficient can be canceled by other terms at a
particular time.  More importantly, B85's zero-extended Ritz vector has the
already recorded floating omitted residual about `344.3`, roughly five
times its `68.9` compressed value.  Reachability of four high-mass axes does
not repair that leakage defect.

The B107 report states the same boundary in its verdict and consequence
sections.  It requires either inclusion of the reachable B85 component and
its outgoing leakage or a rigorous portal-transfer bound.  It does not assert
Ritz-vector excitation, positive gain, spectrum, or instability.  This is the
correct inference.

An unrelated scratch screen,
`/tmp/b107_b85_phase_reachability_screen.py`, uses the opposite phase labels
for these four modes.  It is not source-locked, cited, or used by the frozen
B107 report/test, and it was excluded from the evidence chain.  The frozen
B107 executable and this independent review use the phases listed in B85.

## 6. Hostile mutations

Independent probe:

```text
/tmp/b107_hostile_probe.py
SHA-256
2df84d327f93aae071c9f9b8522987bac7207f0dff9d5fdb0041287c92a4b9ca
```

It rejected all eight targeted mutations:

1. omitting `S0` from the full operator;
2. losing the polarization factor by replacing `F` with `F/2`;
3. promoting mode support at depth two to selected-phase reachability;
4. promoting the selected coordinate from depth two;
5. substituting transverse basis zero for basis one;
6. changing a depth-three reduced-fraction digest;
7. using `L` rather than `L^2` for operator normalization; and
8. adding a Ritz-gain inference to a ledger containing only exact fields and
   coordinate projections.

Probe result:

```text
exit 0
mutations rejected 8/8
wall 98.42 s
maximum RSS 1,201,996 KiB
swaps 0.
```

Focused Ruff check and format-check passed for the final probe bytes.

## 7. Clean verification

Commands and results:

```text
PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python -m pytest -q \
  tests/test_b107_forced_critical_reachability.py

6 passed in 99.07s
exit 0
wall 103.75 s
maximum RSS 1,239,700 KiB
swaps 0

.venv/bin/ruff check tests/test_b107_forced_critical_reachability.py
All checks passed!

.venv/bin/ruff format --check tests/test_b107_forced_critical_reachability.py
1 file already formatted

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m py_compile \
  tests/test_b107_forced_critical_reachability.py
exit 0

PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -v \
  .venv/bin/python -m pytest -q \
  tests/test_b95_lattice_shear_wiener_basin.py \
  tests/test_b96_first_picard_entry_frontier.py \
  tests/test_b106_intermediate_handoff_frontier.py \
  tests/test_b107_forced_critical_reachability.py

34 passed in 101.44s
exit 0
wall 105.90 s
maximum RSS 1,244,428 KiB
swaps 0

.venv/bin/mypy --no-incremental \
  --cache-dir=/tmp/ns-mypy-b107-final src tests
Success: no issues found in 161 source files
```

The six pytest cases comprise the proof/upstream-source-lock gate, the full-chain
support/digest gate, and four independently parametrized phase-coordinate
gates.  The full `A^3F` field is cached only within the process; the hostile
probe rebuilt it in a separate process.

## Final truth boundary

B107 proves an exact frozen-time forced-Krylov statement for four coordinate
functionals of the full physical launch linearization.  Those coordinates
first become nonzero in `A^3F`, and normalization preserves that fact.

It proves no trajectory response, time-integrated gain, Ritz-vector overlap,
full-operator eigenvalue or instability, nonlinear remainder bound, B95
entry, continuation theorem, arbitrary-data regularity result, or Clay
statement.
