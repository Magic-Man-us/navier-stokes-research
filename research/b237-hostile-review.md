# B237 hostile review record

## Review surface

Two independent read-only reviews covered:

- B235's new read-only residual-kernel protocol;
- B237's strict configuration, runner, comparisons, and truth boundary;
- the exact signed 8192-minus-4096 frequency census;
- the persisted 107,426-line comparison report;
- six independent B237 tests and the adjacent B235--B237 suite;
- design, findings, proof boundary, and research interpretation.

The mathematical reviewer recomputed the frequency set, disjoint masks,
normalization, overlaps, relative changes, pass rule, and key raw-report
values. The implementation reviewer checked sealed B235/B236 compatibility,
the one-assembly principal-slice path, schema reconstruction, digest, test
coverage, typing, scanners, and proof flags.

## Findings and repairs

The implementation review returned `GO`. The first mathematical review found
that the findings artifact still contained only its pre-run state; the
canonical results and decision were appended. Its rereview then caught one
order-of-magnitude prose error: `5.50e-12` is more than three, not four, orders
below `1e-8`. It also required stating that singular-value drift was recorded
but was not a frozen pass criterion. Both repairs are present. Final rereview
returned `GO`.

No numerical artifact, pass criterion, implementation path, or theorem
boundary changed during review.

## Final verdict

```text
GO
```

Both reviewers agree that B237 establishes only binary64 sampling stability
for three finite candidates. It provides no outward infinite-tail bound,
kernel theorem, source result, stationary root, trajectory, regularity result,
or Clay solution.

## Verification

```text
root B237 suite: 6 passed in 3.24s
adjacent B235+B236+B237: 20 passed in 8.91s
independent adjacent replay: 20 passed
Ruff: clean
Ruff format: clean
strict mypy: clean
git diff --check: clean
Python/Pydantic scanner findings at B237 paths: zero
```

## Final artifact identities

```text
proof:
f85d629684c7fd5a40ac8e1b00cb2c4322acf3c0d885a64de4f4a41abd9c4ec9

research record:
86e1ed110e2e754104ab608cd02c61efaedcf7fad6dc4bea8a7e40bbda51126f

report:
0f51a152778566b362f446a523462f3fe5e787b4a63a2ffcdc082922a5abb789

B235 protocol seam:
3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c

B237 implementation:
9a55b27e1296f4faa5e3d5a01839a7f382348431a4d8ca186b2724d372b9481a

test:
1ed5fae4450900f7c16155f0791357b0e2ea1dd1aa503214f04c13961735cc56
```
