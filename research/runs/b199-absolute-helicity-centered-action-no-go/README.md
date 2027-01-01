# B199 evidence packet

This directory freezes the executable evidence for the exact absolute-helicity local
no-go and centered-action lower toll.

## Artifacts

- `b199-certificate.json` contains the typed exact mathematical payload and its
  mathematical SHA-256 digest.
- `b199-summary.json` hashes the source, proof, research record, this evidence README,
  the certificate, and the mutation/replay test.

## Rebuild

From the repository root:

```bash
PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.absolute_helicity_centered_action_no_go \
  build \
  research/runs/b199-absolute-helicity-centered-action-no-go/b199-certificate.json

PYTHONPATH=src .venv/bin/python -m \
  ns_persistence.certification.absolute_helicity_centered_action_no_go \
  summary . \
  proofs/b199-absolute-helicity-centered-action-no-go.md \
  research/b199-absolute-helicity-centered-action-no-go.md \
  research/runs/b199-absolute-helicity-centered-action-no-go/README.md \
  research/runs/b199-absolute-helicity-centered-action-no-go/b199-certificate.json \
  research/runs/b199-absolute-helicity-centered-action-no-go/b199-summary.json
```

## Verification

```bash
.venv/bin/pytest -q tests/test_b199_absolute_helicity_centered_action_no_go.py
.venv/bin/ruff check \
  src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py \
  tests/test_b199_absolute_helicity_centered_action_no_go.py
.venv/bin/ruff format --check \
  src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py \
  tests/test_b199_absolute_helicity_centered_action_no_go.py
.venv/bin/mypy \
  src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py \
  tests/test_b199_absolute_helicity_centered_action_no_go.py
```

The focused test includes an independent strict-dealiased \(N=36\) spectral replay,
full-support centered-action regression, re-signed mathematical mutations, artifact
mutations, and fresh-copy byte replay.

## Scope

The certified no-go is local and applies to endpoint/variation charges by one positive
absolute-helicity quadratic on one globally smooth 2D3C trajectory. The Fisher/action
result is a general pointwise comparison, and the doubling result is a conditional
lower toll. No cumulative upper budget, B195 trajectory doubling, all-data
continuation, global regularity, Clay result, or novelty claim is included.
