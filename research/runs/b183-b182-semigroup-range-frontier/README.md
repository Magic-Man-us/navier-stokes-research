# B183 evidence packet

This directory contains the machine-readable certificate for the exact B182
semigroup-range frontier.

The certificate reconstructs and validates:

- the sealed B181--B182 dependency hashes;
- the critical backward scaling;
- the exact linear inverse-heat radius `sigma<1/4` and its axis obstruction at
  and beyond the endpoint;
- `32<z_*<100` and `E_ref/E_*<2^-32`;
- the exact endpoint backward enstrophy slope bound;
- an actual first upward heat-ray contact in the negative-production sector;
- the exact quadratic that screens every passive-scalar amplitude on a fixed
  2D3C trajectory;
- the exact B46 all-amplitude positive-production exclusion on the full B52
  common horizon;
- the strict truth boundary denying any nonlinear preimage, range
  obstruction, dangerous first contact, regularity, or Clay claim.

Build commands:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.certification.b182_semigroup_range_frontier \
  build . \
  research/runs/b183-b182-semigroup-range-frontier/b183-b182-semigroup-range-frontier.json

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.certification.b182_semigroup_range_frontier \
  summary . \
  proofs/b183-b182-semigroup-range-frontier.md \
  research/b183-b182-semigroup-range-frontier.md \
  research/runs/b183-b182-semigroup-range-frontier/README.md \
  research/runs/b183-b182-semigroup-range-frontier/b183-b182-semigroup-range-frontier.json \
  research/runs/b183-b182-semigroup-range-frontier/b183-summary.json
```

The numerical 2D3C rows in the research record are orientation only and are
not theorem evidence.
