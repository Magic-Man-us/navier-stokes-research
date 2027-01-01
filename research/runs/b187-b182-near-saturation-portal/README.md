# B187 evidence packet

This directory stores the exact certificate and evidence summary for the B182
near-saturation final-arc portal theorem.

Build and verify:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.b182_near_saturation_portal \
  build . research/runs/b187-b182-near-saturation-portal/b187-certificate.json

.venv/bin/python -B -m \
  ns_persistence.certification.b182_near_saturation_portal \
  summary . \
  proofs/b187-b182-near-saturation-final-arc-portal.md \
  research/b187-b182-near-saturation-portal.md \
  research/runs/b187-b182-near-saturation-portal/README.md \
  research/runs/b187-b182-near-saturation-portal/b187-certificate.json \
  research/runs/b187-b182-near-saturation-portal/b187-summary.json
```

The certificate is conditional on an assumed smooth B182 preimage. It proves a
necessary portal only: `F=0`, `0<=sigma<1/3`, and `theta>19/20` strictly before
the B182 target. It proves no preimage existence or exclusion, dynamics,
continuation, regularity, blowup, or Clay result.
