# B169 forced-regularity evidence

This directory freezes the exact arithmetic certificate for the forced
stationary-shape regularity theorem in
[`proofs/b169-forced-stationary-shape-regularity.md`](../../../proofs/b169-forced-stationary-shape-regularity.md).
The certificate contains no floating values or numerical root evidence.

Status: **analytic bootstrap only**. The packet proves that the stated forced
`H2` shape equation implies `H3`, including the finite unit-mode multiplier
bound. It certifies no constrained root, full stationary point, Ward matrix,
local maximum, sharp constant, trajectory theorem, Navier--Stokes regularity
theorem, or Clay result.

## Locked inputs

```text
8e3a2a772a6278fbf41dfa69e8432f51a7a7fd4d540fe27fba7fac936cbca214  proofs/b169-forced-stationary-shape-regularity.md
60d4e7f903ded8b4e876a8c2b74f4b21e10e3de3f657ae93c329efeee22a3cf2  src/ns_persistence/certification/forced_stationary_regularity.py
4dc1c6235855c7997a881968d13ddb09ae0f5396e3d1c76003f758442d17246b  research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json
```

The test hard-codes these digests independently; it does not trust a digest map
read from the certificate or this README.

## Reproduction

From the repository root:

```bash
PYTHONPATH=src python - <<'PY'
from pathlib import Path

from ns_persistence.certification.forced_stationary_regularity import (
    ForcedRegularityCertificate,
    build_forced_regularity_certificate,
)

path = Path(
    "research/runs/b169-forced-regularity/"
    "b169-forced-regularity-certificate.json"
)
frozen = ForcedRegularityCertificate.model_validate_json(path.read_text(), strict=True)
assert frozen == build_forced_regularity_certificate()
print(frozen.truth_boundary.verdict)
PY

sha256sum \
  proofs/b169-forced-stationary-shape-regularity.md \
  src/ns_persistence/certification/forced_stationary_regularity.py \
  research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json

uv run pytest tests/test_b169_forced_stationary_regularity.py -q
```

Expected verdict:

```text
ANALYTIC_BOOTSTRAP_ONLY
```
