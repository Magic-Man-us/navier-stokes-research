# B214 exact evidence packet

This directory contains the canonical machine-readable evidence for the B214
uniform supercubic stationary-root modulus.

## Files

- `b214-certificate.json`: strict theorem ledger, exact normalization checks,
  dependency closure, compactness and cancellation proof chain, obstruction
  ledger, and truth boundary.
- `b214-summary.json`: SHA-256 closure over the dependency proofs, B214 source,
  proof, research record, this README, certificate, and hostile test.

## Rebuild and verify

From the repository root:

```bash
uv run python -m ns_persistence.certification.supercubic_stationary_root_modulus \
  build . research/runs/b214-supercubic-stationary-root-modulus/b214-certificate.json
uv run python -m ns_persistence.certification.supercubic_stationary_root_modulus \
  summary . research/runs/b214-supercubic-stationary-root-modulus/b214-summary.json
uv run python -m ns_persistence.certification.supercubic_stationary_root_modulus \
  verify . research/runs/b214-supercubic-stationary-root-modulus/b214-summary.json
```

## Certified scope

For every fixed `s>3/2`, define the compactness modulus

\[
\omega_s(t)=\sup\{\|(I-P_K)q\|_{H^{s+1}}:
\|q\|_{H^{s+2}}\le1,\ \|DN(v_0)q\|_{H^s}\le t\}.
\]

The proof establishes `omega_s(t)->0`.  Every exact stationary eigenstate
root near `v0=(cos z+cos 2z)e1` obeys

\[
|\beta|\le C_s\delta^3
\left(\omega_s(C_s\delta)+\delta^2\right)=o(\delta^3),
\qquad \delta=\|v-v_0\|_{H^{s+2}}.
\]

The proof uses B213 only for its diagonal compensated estimate.  The cross
term is controlled directly after exact `xi=0` block extraction and a Hardy
cancellation at the critical roots.  No globally bounded graph factor is
assumed.

## Truth boundary

This is a local stationary-root tangency theorem.  The compactness argument
has no quantitative power rate, and the packet does not prove a quartic bound,
exclude smooth flat roots or branches, establish local isolation, control a
Navier--Stokes trajectory, prove all-data regularity, claim a Clay solution,
or claim literature novelty.
