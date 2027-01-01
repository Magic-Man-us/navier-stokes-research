# B238 hostile review record

## Review surface

Two independent hostile reviews covered the B238 configuration and pass rule,
one-assembly vertical ladder, sealed B237 binding, mode-keyed comparisons,
phase optimization, admitted-shell energy, complete report, independent tests,
numerical interpretation, and truth boundary.

The mathematical reviewer recomputed every overlap, retained defect, admitted
fraction, residual ratio, and gate. The implementation reviewer additionally
performed a co-tampering attack on the first row and its self-stored digest,
checked performance call counts, and reran static, typing, scanner, and replay
gates.

## Findings and repairs

Four fail-closed issues were repaired:

1. The report originally bound its first row only to a digest stored in the
   same payload. B238 now freezes both B237's canonical payload digest and the
   canonical `(13,64)` row digest. A test changes the row, recomputes both row
   and payload digests, and verifies rejection.
2. One findings sentence said B238 “proves” the collar decrease. It now says
   this finite binary64 ladder shows the decrease numerically.
3. A separate nondirected tail estimate was not reconstructible from B238's
   scoped artifacts and was removed. Only the reproducible analytic-tail next
   task remains.
4. The maximum-matrix identity test did not prove the production call pattern.
   The report replay now asserts one assembly, five wrapper calls, four
   principal slices, and one direct maximum-matrix reuse.

Final rereviews returned `GO`. No canonical numerical value or frozen pass
criterion changed.

## Final verdict

```text
GO
```

B238 is a coherent finite vertical-cutoff reconnaissance. It proves no joint
cutoff limit, infinite tail, adjoint kernel, source incompatibility,
stationary root, trajectory, regularity result, or Clay solution.

## Verification

```text
root B238 suite: 6 passed in 10.44s
independent B238 replay: 6 passed in 10.91s
adjacent B235--B238: 26 passed in 19.77s
Ruff: clean
Ruff format: clean
strict mypy: clean
git diff --check: clean
Python/Pydantic scanner findings at B238 paths: zero
```

## Final artifact identities

```text
proof:
7774178ce97b2106d5103f36b3fb82bd54515f049de023a185f63d4879a96266

research record:
3cccee500da2785982e5da18ae298ad80730bed96030001bc1c15b48ebf77c99

report:
029d28b5232553ff8ee1f15c85b6c85dbae01aafb97c14488eb1b05daaa10a26

implementation:
2e5804e2ae92c4481120035624fa0222b44832b192b74f5a572b71fd4078f37c

test:
6a6c513907870dc35bc4d50f85d64578e40aba330a45927389c7938a8465c1bc
```
