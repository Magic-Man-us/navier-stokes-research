# B234 hostile review record

## Review surface

Two independent read-only reviewers audited:

- `proofs/drafts/b234-periodic-heat-layer-boundary.md`;
- `research/b234-periodic-heat-layer-adjoint-scout.md`;
- `research/b234-python-design.md` and `research/b234-python-findings.md`;
- `src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py`;
- `tests/test_b234_heat_layer_adjoint_scout.py`;
- all three persisted B234 JSON reports.

The mathematical review checked the exact heat mean, winding inequality,
phase primitive, analytic-strip coefficient bounds, compact-layer mismatch,
cutoff interpretation, and every theorem boundary. The implementation review
checked Fourier indexing and sign, Schur sign, low-mode order, response metrics,
deterministic provenance, schema truth flags, and test strength.

## First review findings and corrections

The mathematical review returned `REVISE` because the prose called the odd
cutoff sequence decreasing and attributed the observed alternation to
horizontal parity. The full odd sequence starts at `(3,16)` with a smaller
singular value than `(5,32)`, and every ladder step changes both rectangle
dimensions. The repaired record now discloses the exception, calls the data a
co-varied rectangular-cutoff observation, and requires fixed-direction sweeps
before any parity interpretation.

The implementation review returned `REVISE` for three evidence defects:

1. the original boundary metric was the aggregate Frobenius energy of all
   eight low-basis responses, not the response of the near-null vector;
2. skew-adjointness alone could not detect a global transport-sign mutation,
   and no independent Schur-sign or low-mode-order tests were present;
3. the extended and deep reports were digest-valid but not fully replayed by
   the test suite.

The final schema separates aggregate response energy from the boundary energy
of the actual smallest right singular vector. The prose states that neither is
an exterior residual. Tests now check hand-derived positive and negative
Fourier shifts, exact mode census and low-mode order, an independently
assembled negative Schur complement, and complete equality replays of all
three reports.

## Final verdict

```text
GO
```

Both rereviews found the repairs complete. The late rectangles `(5,32)`,
`(7,48)`, and `(9,64)` show decreasing near-null singular values and candidate
boundary fractions, but the complete odd sequence is not monotone, the cutoff
directions are not separated, and no exterior residual is certified. The
result remains reconnaissance, not an adjoint-kernel theorem.

## Verification

```text
B234 focused replay: 13 passed in 215.13s
Ruff: clean
Ruff format: clean
strict mypy: clean
git diff --check: clean
```

## Final artifact identities

```text
proof:
f188423d326c52f50909a7e19d791a925a3c95a703236b3d853ad6bdfca09f68

research record:
6645437ea23aeb52f9d211898cdf9832d04b8cf57832f220fe34947a8f2d06b2

initial report:
0e2aab6415a0ebc0720915aea74a8884b8bc105b30be20c8a4126db499a86ec9

extended report:
fad4edb25420f0ecf1c0230cd18f34edf424178e2cc6cb0f022047a847d20a50

deep report:
b6a96c4a247144489f9aa862e963ec258781ddfc513f59ae27db22f2b4cbf0bc

implementation:
65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0

test:
c00830aae35d5e441d93e9538a9a0984ca7fda154863e3559961873e89de6e2f
```
