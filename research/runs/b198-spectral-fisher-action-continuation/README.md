# B198 evidence

Verdict: `EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY`.

Schema v2 is the corrected raw-Fourier normalization. The unsealed v1 draft omitted the torus
volume factor and is not valid evidence.

This directory contains a deterministic exact certificate and its byte-locked artifact summary.
The proof derives the spectral-current identities, the `8 log(q)` Fisher toll, the direct endpoint
bound with no factor 2, the conditional `H^1` continuation consequence, the exact scaling table,
and the kinetic-budget no-go. Its spectral ledger uses physical `L^2` pairings and raw Fourier
coefficients with the torus-volume factor explicit in both `p_k` and `j_k`.

Build and verify from the repository root:

```bash
python -B -m ns_persistence.certification.spectral_fisher_action_continuation \
  build . research/runs/b198-spectral-fisher-action-continuation/b198-certificate.json
python -B -m ns_persistence.certification.spectral_fisher_action_continuation \
  summary . research/runs/b198-spectral-fisher-action-continuation/b198-summary.json
python -B -m ns_persistence.certification.spectral_fisher_action_continuation \
  verify . research/runs/b198-spectral-fisher-action-continuation/b198-summary.json
```

The certificate is self-contained and imports no B192, B195, or B196 theorem bytes. The standard
periodic `H^1` blow-up alternative is stated explicitly as a premise rather than disguised as new
content.

Truth boundary: the packet does not prove Fisher-action finiteness for arbitrary data, construct
an NSE trajectory, prove unconditional continuation, prove or exclude blowup, solve the Clay
problem, or claim literature novelty.
