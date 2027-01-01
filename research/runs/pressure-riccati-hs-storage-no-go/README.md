# Pressure--Riccati storage no-go below H5/2: evidence

This directory seals an analytic theorem with a machine-replayed exact Fourier source and exact
rational scaling exponents. It proves only that, for every fixed finite `theta` and
`0<=s<5/2`, no single n-independent endpoint functional uniformly bounded on one whole
local `H^s` ball can repair the dangerous-region candidate inequality in either orientation.

The certificate authenticates the localized dangerous-storage packet and the exact
pressure--Riccati Fourier packet, including both transitive evidence summaries. It reconstructs
`w=v-(1/6)v(3x)`, its twenty signed modes, pressure-source zero mode, all exact invariants, the
`n^-3` Jacobian, and the rational exponent gates.

The compact witness, localization scale, common uniform interval, and uniform constants are
analytic existentials from the proof, not finite or numerical enclosures.

Build and verify from the repository root:

```bash
uv run python -m ns_persistence.certification.pressure_riccati_hs_storage_no_go \
  build research/runs/pressure-riccati-hs-storage-no-go/pressure-riccati-hs-storage-no-go.json
uv run python -m ns_persistence.certification.pressure_riccati_hs_storage_no_go \
  summary . research/runs/pressure-riccati-hs-storage-no-go/pressure-riccati-hs-storage-no-go-summary.json
uv run python -m ns_persistence.certification.pressure_riccati_hs_storage_no_go \
  verify . research/runs/pressure-riccati-hs-storage-no-go/pressure-riccati-hs-storage-no-go-summary.json
```

The result does not cover `s=5/2`, an n-dependent functional, storage unbounded on every local
`H^s` ball in the covered range, history storage, fixed positive physical horizons, continuation
control, Tao's negative oracle, or any Clay conclusion.
