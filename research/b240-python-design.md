# B240 Python design

## Architecture

B240 is a strict Pydantic report layered on the existing B234 profile sampler,
B235 reflection/Feshbach/residual pipeline, B238 dimension-aware comparison
helpers, and B239 exact tail formula.

The canonical report owns:

- one frozen configuration and pilot-informed threshold model;
- the sealed B238 payload and final-row identities;
- three complete B235 cutoff rows;
- two B240-specific horizontal comparison models with from/to Ny fields;
- exact final component ratios and vertical share;
- the Ny=17 exact analytic-tail digest and cap;
- a fail-closed truth boundary.

The maximum assembly is retained while one smaller principal slice is solved
at a time. Only the maximum compression reuses the matrix without copying.
The report does not make that claim for NumPy advanced-index slices.

## Gate design

The pilot established that Ny=13,15,17 follows one coherent odd block and
that the run fits comfortably in memory. The final canonical thresholds were
then tightened and frozen. They gate:

- selected odd parity, singular gap, solve/action defects, and Nyquist edge;
- phase-invariant low, high, and full candidate coherence;
- admitted-shell energy and candidate norm changes;
- consecutive horizontal and total decay;
- final horizontal, vertical, total, and vertical-share balance.

Auxiliary singular values and B233 proxy changes are persisted but not used as
surrogates for the actual residual.

## Exact-tail extension

B239 now exposes a support-parameterized exact function. Its original Ny=13
certificate and digest remain unchanged. B240 calls the same rational formula
at Ny=17, freezes the resulting exact fraction digest, and proves the cap
below 1e-152 in its payload validator.

## Test contract

- canonical configuration and threshold mutation rejection;
- direct maximum-matrix identity;
- one assembly, two principal slices, three compression calls;
- exact replay of the sealed B238 baseline;
- persisted numerical rows and independent mode-keyed comparison replay;
- odd block, gap, edge, consecutive, endpoint, and exact-tail gates;
- source, row, tail, and payload tampering rejection;
- truth-boundary exclusion of full residual, sequence, kernel, and PDE claims.
