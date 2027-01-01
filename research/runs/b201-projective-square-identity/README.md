# B201 evidence packet

This directory freezes the executable evidence for the projective square identity,
the direct centered-action toll, conditional continuation, abstract geometric
sharpness, and the exact decaying-shear no-go.

## Artifacts

- b201-certificate.json contains the strict typed mathematical payload and its
  mathematical SHA-256 digest.
- b201-summary.json hashes the source, proof, research record, this evidence README,
  the certificate, and the mutation/replay test. The summary does not hash itself.

## Rebuild

From the repository root:

~~~bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.projective_square_identity \
  build \
  research/runs/b201-projective-square-identity/b201-certificate.json

PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.projective_square_identity \
  summary . \
  research/runs/b201-projective-square-identity/b201-summary.json
~~~

## Verification

~~~bash
.venv/bin/pytest -q tests/test_b201_projective_square_identity.py
.venv/bin/ruff check \
  src/ns_persistence/certification/projective_square_identity.py \
  tests/test_b201_projective_square_identity.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/projective_square_identity.py \
  tests/test_b201_projective_square_identity.py
.venv/bin/mypy \
  src/ns_persistence/certification/projective_square_identity.py \
  tests/test_b201_projective_square_identity.py
~~~

The focused test covers exact rational reconstruction, the self-contained Fisher
comparison, re-signed mathematical and truth-boundary mutations, artifact path/digest
mutations, byte-for-byte artifact rebuilds, and a fresh-copy module replay. A second
isolated replay copies only the six hashed B201 artifacts plus the summary and verifies
success without the B198 or B199 source modules.

## Scope

The abstract equality path is not an NSE trajectory. The shear no-go is an exact
globally smooth NSE trajectory, but it only shows that centered action does not
control unsigned projective speed or variance action. This packet proves no total
centered-action budget, strictly stronger NSE toll, all-data continuation, global
regularity, Clay result, or novelty claim.
