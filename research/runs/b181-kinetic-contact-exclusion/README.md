# B181 evidence: kinetic contact exclusion

## What is certified

B181 combines the kinetic-energy budget for the unforced projected periodic NSE
with the exact B180 bounds on the B175 stationary shape. It proves two statements.

1. Any forward-reachable (`t>=0`) positive-amplitude point on the
   amplitude/translation orbit of the certified shape with `E>=E0` has `F<0`.
   For `0<x<=3/4`, this follows
   directly from `theta<=0`; for `x>3/4`, it follows from the kinetic bound.
   Equality and `F>0` are both excluded; a first-crossing assumption is not used.
2. The exact artificial state/reference pair in B180 has no smooth forward NSE
   preimage with initial enstrophy `E0=E_ref`: it requires `r>51200`, while the
   kinetic budget permits only `r<5/2` at that state.

The exact core is

```text
(2E)^2 <= 2HD,
H(t)<=H(0)<=E0,
r=E/E0<=E/H<=D/(2E),
F/C0=theta*r-(1+z),
z>=0 and F>=0 => 1+z<=theta*D/(2E),
theta<1/51200 and D/(2E)<5/2,
1+z<1/20480<1: contradiction.
```

Here `E0=E(0)>0`, so `C0>0`. Thus `F>=0` itself implies `Acal>0`, `E'>0`, and
`theta>0`; positive saturation is not silently assumed in the contact chain.
No additional cubic estimate is used in the B181 contact chain. The imported
B180 `Theta` bound retains its dependence on the earlier periodic cubic
estimate.

## Evidence design

The certificate depends only on four sealed B180 artifacts: source, proof,
certificate, and summary. It checks their exact SHA-256 values, reparses the
B180 certificate and summary through local strict schemas, and rehashes every
artifact named by the sealed B180 summary. It imports no B180 implementation.

The eager package execution closure contains exactly fourteen pre-B181 project
modules. B181 records and verifies those bytes in its source ledger; the B181
module is promoted separately as a summary artifact. The test suite independently
observes a fresh literal `python -B -m ... build` process and requires the
observed project-module set to be those fourteen modules plus B181 itself.

All decisive inequalities are recomputed with `fractions.Fraction`. JSON
mutation tests cross the real strict Pydantic boundary and assert the intended
error locations. Test-side dependency and execution maps are literal and
independent of source constants.

## Sealed input

```text
B180 commit: 9112e094ffdbe226560626cfa95eb9daac33f2bb
B180 tag: breakthrough-180-state-reference-contact-obstruction
source:  71199ce6c9dc37541db484fdbc781f769d55f27a6b28a96090061cffedba0787
proof:   e61f683a5503bffd146a805ca01e2dc5465c4968b14b7a5c30a736a6a7066b26
cert:    d45fcb67441ee91ee50f9e9970ff80a44e475dc79469129ef699517914942d4d
summary: e1462b994a25bc747d5edb824aebd889626a760535b5edc957706b9dbe547f0f
```

## Rebuild

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.stationary_shape_kinetic_contact_exclusion \
  build . \
  research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json

PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -B -m \
  ns_persistence.certification.stationary_shape_kinetic_contact_exclusion \
  summary . \
  proofs/b181-kinetic-contact-exclusion.md \
  research/runs/b181-kinetic-contact-exclusion/README.md \
  research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json \
  research/runs/b181-kinetic-contact-exclusion/b181-summary.json
```

## Verification

```bash
PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b181_kinetic_contact_exclusion.py
PYTHONDONTWRITEBYTECODE=1 uv run pytest -p no:cacheprovider -q \
  tests/test_b180_state_reference_contact_obstruction.py \
  tests/test_b181_kinetic_contact_exclusion.py
uv run ruff check \
  src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py \
  tests/test_b181_kinetic_contact_exclusion.py
uv run mypy \
  src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py \
  tests/test_b181_kinetic_contact_exclusion.py
```

## Truth boundary

Verdict:

```text
EXACT_KINETIC_BUDGET_EXCLUSION_OF_CANONICAL_CONTACTS_ON_THE_B175_POSITIVE_AMPLITUDE_TRANSLATION_ORBIT_ONLY
```

This does not prove a universal barrier, reachability or non-reachability away
from this orbit/pair, global continuation, blowup, Navier--Stokes regularity, or
the Clay problem.
