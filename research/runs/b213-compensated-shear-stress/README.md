# B213 exact evidence packet

This directory contains the canonical machine-readable evidence for the
B213 compensated shear-stress theorem.

## Files

- `b213-certificate.json`: strict exact theorem ledger, rational multiplier
  checks, block identities, stationary-root corollary, truth boundary, and
  runtime-source binding.
- `b213-summary.json`: SHA-256 closure over the source, proof, research
  record, this README, certificate, and test.

## Rebuild and verify

From the repository root:

```bash
uv run python -m ns_persistence.certification.compensated_shear_stress \
  build . research/runs/b213-compensated-shear-stress/b213-certificate.json
uv run python -m ns_persistence.certification.compensated_shear_stress \
  summary . research/runs/b213-compensated-shear-stress/b213-summary.json
uv run python -m ns_persistence.certification.compensated_shear_stress \
  verify . research/runs/b213-compensated-shear-stress/b213-summary.json
```

## Certified scope

For every \(s>3/2\) and every smooth zero-horizontal-average solenoidal
field \(h\), the packet proves

\[
|\langle\Pi_hN(h),g_0\rangle|
\le C_s\|h\|_{L^2}\|DN(v_0)h\|_{H^s},
\qquad v_0=(\cos z+\cos2z)e_1.
\]

For exact stationary eigenstate roots near \(v_0\), it proves

\[
|\beta|
\le C_s\|r\|_X^2
\bigl(\|\Pi_hv-v_0\|_X+\|r\|_X\bigr)
\le C_s\|v-v_0\|_X^3,
\qquad r=(I-\Pi_h)v.
\]

The proof is standalone.  It uses an exact meromorphic multiplier whose
double-root singularity cancels, a simple-pole trace lemma, direct transverse
identities, a streamwise-zero Hardy estimate, and half-lattice block
summation.  B212 numerics are not load-bearing evidence.

## Truth boundary

This is a local stationary tangency theorem.  It does not exclude smooth
flat roots or branches, produce a uniform isolation radius, control a
Navier--Stokes trajectory, prove all-data regularity, claim a Clay solution,
or claim literature novelty.
