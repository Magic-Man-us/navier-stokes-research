# B241 hostile reviews

## Final verdict

**GO.** Two independent reviewers found no remaining mathematical, numerical,
implementation, artifact, or scope defect after one fail-closed schema repair.
Neither reviewer edited the implementation or canonical report.

## Independent reconstruction

Both reviews reconstructed the sealed B240 commit, raw report, payload, and
final-row identities. Fresh canonical replay matched the persisted artifact:

~~~text
report SHA-256
0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f

payload SHA-256
875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3
~~~

The reviewers independently reconstructed all four rows, three mode-keyed
comparisons, component ratios, one-assembly/three-slice execution, direct
maximum-matrix reuse, numerical reliability pass, and finite-hypothesis
failure. The two failure triggers are the 192-to-224 total ratio
1.0087148820 and the endpoint total ratio 0.9857669449 above the frozen 0.98
limit.

The support-aware exact tail independently reconstructs omitted shifts
3872/3873, value approximately 6.9429196017e-149, and rational digest

~~~text
1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148.
~~~

## Repaired integrity finding

The first hostile pass proved that B241 did not bind every cutoff row's
recorded FFT grid to the configured 8192 grid. A forged final row could claim
grid 4096, recompute the outer digest, and retain the truth flag saying the
8192-grid tail covered every row.

The payload validator now rejects any row whose `fft_vertical_grid` differs
from `configuration.vertical_grid`. A regression test changes the final row
to 4096, rebuilds the nested models, recomputes the payload digest, and
requires rejection. The reviewer independently replayed that exact attack;
it now fails closed. Final hostile rereview returned GO.

## Verification

- 20 focused B239--B241 tests pass.
- The 26-test adjacent B239--B241 suite passes in 71.87 seconds.
- Repository Ruff lint and strict mypy pass.
- Focused Ruff formatting passes.
- Both deterministic scanners have zero B241 findings or parse errors.
- `git diff --check` passes.

The final reviews preserve the boundary: this is a reliable negative result
for one pilot-informed finite schedule. It is not a full analytic residual,
cofinal-limit theorem, kernel decision, trajectory estimate, regularity
theorem, or Clay solution.
