# B211 exact evidence packet

This directory contains the canonical machine-readable evidence for the B211
horizontal-gate escape and inverse no-go result.

## Files

- `b211-certificate.json`: exact mathematical payload, full normalized
  convolution witness, rational projected-family witness, dependency ledger,
  theorem boundaries, and runtime source binding.
- `b211-summary.json`: SHA-256 closure over the source, proof, research record,
  this README, certificate, and tests.

## Rebuild and verify

From the repository root:

```bash
uv run python -m ns_persistence.certification.horizontal_gate_escape_no_go \
  build . research/runs/b211-horizontal-gate-escape-no-go/b211-certificate.json
uv run python -m ns_persistence.certification.horizontal_gate_escape_no_go \
  summary . research/runs/b211-horizontal-gate-escape-no-go/b211-summary.json
uv run python -m ns_persistence.certification.horizontal_gate_escape_no_go \
  verify . research/runs/b211-horizontal-gate-escape-no-go/b211-summary.json
```

## Certified scope

The packet proves the exact identity

\[
\Pi_hN(v)=\Pi_hN(Qv)
\]

and the explicit local root bound

\[
|\beta|\le2\|Q(v-v_0)\|_2^2.
\]

It independently enumerates the full convolution of the specified Hermitian
high pairs. Only (\pm e_3,\pm2e_3) survive in the horizontal projection.
An exact rational amplitude family cancels those four outputs and fixes the
Rayleigh quotient at (5/2), but a nonhorizontal coefficient at
((N,N,-2N)) is nonzero. The family is therefore explicitly not a root.

For any genuine convergent nonzero-
\(\beta) root sequence, the packet proves the stronger sequential condition

\[
\beta_j/\|Q(v_j-v_0)\|_X^2\to0.
\]

It also proves double-zero toroidal quasimodes, compact nonclosed range, an
exact Fourier inverse witness, an abstract weighted-
\(\ell^2) polynomial escape model, and a high-frequency tail envelope whose
onset degenerates like (1/|\beta|).

## Dependency and truth boundary

The builder pins every B208 and B210 artifact by SHA-256 and invokes both
canonical dependency verifiers. The certificate binds the actual imported
runtime source through `Path(__file__).resolve()`. Literal hashes in that
source independently anchor the proof, research record, and this README.

The full nonhorizontal equations are unsolved. This packet contains no exact
nonzero-
\(\beta) Navier--Stokes root, no branch, no continuation result, no all-data
regularity result, no Clay claim, and no novelty claim.
