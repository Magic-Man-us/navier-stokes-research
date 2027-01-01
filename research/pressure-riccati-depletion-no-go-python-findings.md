# Pressure--Riccati depletion no-go Python findings

Status: pre-implementation inventory. This record describes engineering
evidence, not mathematical evidence by itself.

## Runtime and repository contract

- Project floor: Python `>=3.12`; the active environment reports Python
  `3.14.3`.
- Exact runtime dependency: Pydantic `2.12.5`; NumPy is not needed for the
  proposed certificate.
- Ruff targets Python 3.12 with 100-column lines. Mypy is strict over `src`
  and `tests` with the Pydantic plugin.
- Exact certificates use immutable strict Pydantic v2 models, canonical JSON,
  `Fraction` arithmetic, complete sparse convolution, truth-boundary fields,
  and copied-root replay.

## Baseline

Before edits, the adjacent quartic pressure certificate passed:

```text
16 passed in 16.37s
```

Command:

```text
PYTHONDONTWRITEBYTECODE=1
PYTHONPYCACHEPREFIX=/tmp/ns-riccati-baseline-pycache
UV_CACHE_DIR=/tmp/ns-riccati-uv-cache
uv run pytest -p no:cacheprovider
  tests/test_quartic_strain_pressure_coercivity_no_go.py -q
```

## Scanner evidence

The deterministic Python scanner parsed 451 files with zero parse errors. It
reported 1,443 review sites: 1,385 incomplete-annotation sites and 58 broad
exception sites. The scan includes archived source snapshots and large legacy
test modules. These are baseline review prompts, not automatic violations, and
none occurs in the not-yet-created owned paths.

The Pydantic scanner also parsed 451 files with zero parse errors. It reported
374 baseline review sites: one legacy method, 183 `model_construct` sites, 171
required-nullable fields, and 19 function-local adapters. The proposed packet
uses none of those patterns. The scanner's first `uv --script` attempt could
not resolve PyPI in the restricted network; direct execution with the pinned
project interpreter completed. Its unexpected generated root inventory was
removed before implementation.

## Existing exact authority

The connected rank-three witness is already certified in
`quartic_strain_pressure_coercivity_no_go.py`. Its five positive Fourier modes
and Hermitian completion are exact Gaussian rationals. The new packet may
reuse only those immutable field coefficients and public exact-rational model;
it must independently reconstruct curl, strain, Euler projection, pressure,
the directional derivative of vortex stretching, and every new scalar.

The hand-derived candidate values per torus volume are

```text
E(v)=18
P(v)=60
R(v)=4
DR(v)[N(v)]=536/3
DR(v)[Delta v]=-16
```

An independent coefficient audit further splits
`DR(v)[N(v)]=168+32/3` into strain-square and pressure-Hessian contributions,
and `DR(v)[Delta v]=-16+0` into the two viscous contributions.

## Missing behavior

No durable exact packet currently certifies the identity

```text
r' = Qcal_nu - r^2,
Qcal_nu = [Q_p + nu Q_nu]/E + nu r P/E,
```

or its amplitude-ray obstruction. The saved bridge contains only an audited
working calculation. Promotion requires exact reconstruction, independent
routes, mutation rejection, copied-root replay, proof and research records,
artifact hashes, and an explicit distinction between:

- the literal all-state bound, which the negative ray refutes for every finite
  `theta`; and
- a dangerous-region `r>=0` bound, which the positive ray refutes for every
  `theta<201`.

## Non-goals

The packet will not claim failure of every pressure-Hessian mechanism,
trajectory-dependent or time-integrated estimates, global regularity,
finite-time blowup, or any Clay conclusion. It is a route-elimination theorem
for one instantaneous scalar Riccati proposal.

## Post-implementation verification

The focused packet passes 32 tests, including exact dual-route reconstruction,
positive and negative amplitude quantifiers, strict-model mutation rejection,
canonical byte replay, artifact-hash rejection, noncanonical-order rejection,
and copied-root CLI reconstruction. The focused plus adjacent quartic packet
passes 48 tests after the final review repairs. Ruff, Ruff format, and strict
mypy pass on both owned Python files.

The final general scanner parsed 453 files with zero parse errors and reported
1,451 repository-wide review sites: 1,393 incomplete-annotation prompts and 58
broad-exception prompts. Its eight target prompts are false positives on
Pydantic validators whose `self` and `Self` annotations are complete; Ruff and
strict mypy independently accept them. The final Pydantic scanner parsed the
same 453 files with zero errors, retained the 374 baseline review sites, and
reported no target-file finding.

A repository-wide collection attempt exposed two pre-existing files,
`test_b106_intermediate_handoff_frontier.py` and
`test_b107_forced_critical_reachability.py`, that insert a different absolute
checkout into `sys.path`, causing 26 import-file mismatches. Excluding those
two collected 6,124 tests. The broad run then reached a pre-existing sealed
B180 check whose expected hash for the unchanged
`src/ns_persistence/__init__.py` already differs from this worktree's bytes.
That baseline artifact drift blocks a truthful whole-repository green claim;
it is unrelated to the new packet and is not repaired here.

An independent hostile review found and caused repair of two packet defects:
the noncanonical-order test first mutated a strict tuple as though it were a
list, and two Markdown records contained escaped rather than rendering
backticks. After both repairs and summary regeneration, the reviewer returned
`no actionable findings`. Its independent verification reproduced all 48
focused-plus-adjacent passes, exact agreement with the existing alternate
Euler nonlinearity implementation, clean Ruff and mypy gates, successful CLI
verification, and a clean whitespace diff.
