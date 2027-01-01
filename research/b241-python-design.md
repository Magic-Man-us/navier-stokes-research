# B241 Python design

## Architecture

B241 is a strict Pydantic falsifier layered on the B234 profile sampler, B235
reflection/residual pipeline, B238 mode-keyed comparisons, sealed B240
baseline, and support-aware B239 exact tail.

The report binds the full B240 commit, raw report, payload, and final-row
identities. It assembles the maximum (17,224) matrix once, takes three
principal slices, and wraps the maximum matrix directly without a copy.

Numerical reliability and the finite hypothesis are separate booleans. A
reliability failure makes the ladder uninterpretable. A reliable branch with
a failed strict residual gate produces the canonical
`FINITE_VERTICAL_EXTENSION_FALSIFIED` verdict. The report validator rejects a
canonical payload that silently changes that failure into a pass.

## Exact-tail correction

B239 previously parameterized Ny while retaining its original Nz=128 shift
starts. B241 adds support-aware functions that derive the first positive and
negative omitted shifts from Nz before recomputing both geometric moments.
The original B239 and B240 values remain unchanged, while B241 certifies its
larger Nz=224 support against a 1e-148 cap.

## Test contract

- canonical equal-step schedule and threshold mutation rejection;
- direct maximum-matrix object identity;
- one assembly, three slices, and four compression calls;
- byte-for-byte canonical replay and exact B240 first-row reproduction;
- independent row, comparison, ratio, and rebound reconstruction;
- signed Nz=224 tail geometry, rational digest, and cap;
- baseline, tail, verdict, and outer report tampering rejection;
- explicit truth-boundary exclusions for full residual, sequence, kernel, and
  PDE claims.
