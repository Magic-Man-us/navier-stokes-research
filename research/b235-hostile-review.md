# B235 hostile review record

## Review surface

Independent read-only reviews covered:

- `proofs/drafts/b235-near-null-exterior-residual.md`;
- `research/b235-separated-near-null-residual.md`;
- `research/b235-python-design.md` and `research/b235-python-findings.md`;
- `src/ns_persistence/experiments/b235_separated_near_null_residual.py`;
- `tests/test_b235_separated_near_null_residual.py`;
- the persisted 3 MiB B235 JSON report.

The mathematical review checked the graph-candidate sign, Schur identity,
Pythagorean residual split, exterior Fourier formula, analytic-tail interface,
reflection dimensions, compact-resolvent kernel implication, and numerical
interpretation. A separate implementation reviewer checked principal slicing,
reflection bases, FFT action and indexing, masks, normalization, graph/cross
operator norms, strict coefficient census, digest replay, tests, and truth
flags.

## Findings and repairs

The exact mathematical proof interface received `GO` on its first hostile
review. The numerical prose received `REVISE` for three overstatements:

1. exterior/interior ratios span 3.7--5.3 decimal orders, not uniformly five;
2. the tested vectors are exterior-residual dominated, but the decreasing odd
   subsequence prevents calling the entire trend a truncation artifact;
3. B233's invertibility proxy requires `||K||`, which the first report omitted.

The report now computes the FFT-resolved cross norm, complete B233 defect
proxy, and proxy-to-singular-value ratio. The prose records the exact ratio
range and preserves the live `Ny=11,13` question. Mathematical rereview
returned `GO`.

The implementation review found two design promises beyond the emitted
evidence: the design claimed parity-energy/exterior-reflection fields and a
hand-derived coefficient test. The contract now names only the selected
parity/gap, candidate reflection defects, and the dense padded-action
comparison actually present. The repository scanner separately found seven
untyped Pydantic validator receivers; all were explicitly annotated, returning
the B235 scanner delta to zero.

The coefficient schema was also strengthened during root review. Low/high
norms, total norm, pivot value and defect, full high-mode census, cutoff
dimensions, sweep membership, singular selection, and outgoing shell distances
now reconstruct during validation. An incomplete high vector has a dedicated
rejection test.

## Final verdict

```text
GO
```

The independent implementation reviewer replayed the full 99,000-line report
from current source and found no actionable issue. Both reviews agree that the
result is binary64 reconnaissance without an infinite-tail enclosure,
invertibility decision, kernel theorem, source result, root, trajectory, or
regularity conclusion.

## Verification

```text
root focused replay: 10 passed in 21.42s
independent replay: 10 passed in 15.41s
Ruff: clean
Ruff format: clean
strict mypy: clean
git diff --check: clean
Python/Pydantic scanner findings at B235 paths: zero
```

## Final artifact identities

```text
proof:
e38cfa0538e0602812f244194be352849a35c69a1305b3a7c49ae4553aa09464

research record:
410b0a06692a32dcf0e97b622ce5334fbb85392d2e1839b45cea7d8b5722b50d

report:
f641499a178f66f6b7daf8170cbea61618662ea7803ce2b4290b4c83cd9b426d

implementation:
9eebb324099186c6bf04882e67ede8fd7643089bd01ace497f6bb62fc51ed8f8

test:
07a06bdef2ab187983158da6feb9e835022113e48c260be6aabab51b4ee887b8
```
