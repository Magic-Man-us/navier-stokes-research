# B246 hostile review

## Review contract

Two independent reviewers inspected the exact functional analysis, primal and
adjoint signs, norm domains, finite sufficient gate, sampling obstruction,
dependency ledger, strict Pydantic artifact, tests, and documentation. Neither
reviewer edited the production files.

## Initial NO-GO findings

Both initial reviews rejected promotion. Their actionable findings were:

1. the alias witness vanishes on ideal exact nodes but not on B234's actual
   binary64 values of `2*pi*j/8192`, so it could not support an unchanged-byte
   claim;
2. `eta_N` must be the full high-to-high operator norm
   `Pi_N H_Q -> E_N H_Q`, not an eight-column low-space synthesis norm;
3. B227 was used by the mathematical route but omitted from the direct
   dependency ledger;
4. coordinated payload cotampering and theorem/dependency drift needed
   independent rejection tests;
5. several validation descriptions attributed structural proof obligations to
   arithmetic model validators.

These were scope, domain, provenance, and integrity defects. They did not
invalidate the repaired compact-Galerkin theorem, but they did make the first
packet unsealable.

## Repairs

The final packet:

1. confines the no-go to ideal exact uniform samples and freezes
   `b234_binary64_sample_bytes_proved_unchanged=false`;
2. records `epsilon_N` and `kappa_N` as low-space synthesis norms while
   recording `eta_N` on the complete finite high input space;
3. seals B227 and every direct B233, B234, B244, and B245 source/report/payload
   dependency used by the result;
4. rejects coherent one-ULP payload cotampering, dependency drift, theorem
   drift, missing fields, extra fields, and false truth claims;
5. separates derivation statements from the arithmetic identities enforced by
   the validator.

The hostile `model_construct` in the test suite deliberately bypasses normal
Pydantic validation only to manufacture an invalid coherent payload. The
production report path never uses it.

## Independent theorem rereview

The final theorem reviewer independently re-derived:

- compactness and skew-adjointness of
  `T=D_Q^(-1/2) Q A_q Q D_Q^(-1/2)`;
- the signs in the primal and adjoint factorizations and both exterior
  residual identities;
- the domains of `epsilon_N`, `kappa_N`, and `eta_N`;
- operator-norm convergence only for jointly exhausting rectangles;
- the strict implication
  `delta_dual*delta_primal < beta*mu` from the finite corrected Schur margin to
  exact Feshbach and full-operator invertibility;
- the ideal exact-node alias arithmetic and the explicit failure of binary64
  byte invisibility.

The reviewer returned `GO` with no actionable theorem, scope, sign, domain, or
integrity finding. The production reviewer separately rebuilt the report and
returned `GO` with no actionable implementation or evidence finding.

## Exact-byte identities

~~~text
source SHA-256
09a8e0b645429018e74ea6297576eb8b65ee796bb9d6707965e8cf1e20d27131

test SHA-256
11cb2f6e477e68f75c79f5ddb06fabe6a8b799090d108645dbfab329e681ebac

payload SHA-256
a52da39c30defb6c8aa0aeb36a5f0a8b479ce10c1520510f7642b4da5908c4c5

report SHA-256
6592e3400138afead5c9f7d0058a3b69722a893b80e3210bfa50880fc8acece4
~~~

Both final reviewers reproduced these identities.

## Final verification

- Twelve focused B246 tests pass in 0.17 seconds.
- The B233--B246 transitive suite passes 127 tests in 225.54 seconds
  (`3:45.86` wall time), with 19,534,572 KiB maximum RSS and zero process swaps.
- Repository Ruff passes.
- Focused Ruff formatting passes.
- Strict mypy passes over 355 source and test files.
- Python scanner: 397 files, 9,572 functions, 844 historical findings, zero
  B246 findings, and zero parse errors.
- Pydantic scanner: 397 files, 2,032 models, 17,275 fields, 2,735 boundary
  calls, 205 review prompts, and zero parse errors. Its sole B246 prompt is the
  intentional hostile-test `model_construct` described above.
- A fresh report rebuild is byte-identical to the persisted report.
- `git diff --check` passes.

## Final scope

B246 proves an abstract energy-normalized compact-Galerkin convergence theorem,
an exact residual remainder identity, a directed finite sufficient gate, and a
no-go for analytic-tail control from ideal exact samples alone over B233's full
smooth profile class.

It does not direct the intended B234 profile tail or the finite B245 margin,
close the sufficient gate, decide an adjoint kernel, establish source
compatibility, construct a stationary solution, control a trajectory, prove
Navier--Stokes regularity, or solve the Clay problem.
