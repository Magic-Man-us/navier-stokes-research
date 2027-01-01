# B195 evidence

This directory contains the deterministic evidence for the periodic
centered-transfer static-family theorem.

- `b195-certificate.json` is the strict Pydantic mathematical certificate.
- `b195-summary.json` locks the promoted source, proof, research record, this
  README, certificate, and focused test bytes.

Rebuild from the repository root:

```bash
python -B -m ns_persistence.certification.periodic_centered_transfer_no_go \
  build . research/runs/b195-periodic-centered-transfer-no-go/b195-certificate.json
python -B -m ns_persistence.certification.periodic_centered_transfer_no_go \
  summary . proofs/b195-periodic-centered-transfer-no-go.md \
  research/b195-periodic-centered-transfer-no-go.md \
  research/runs/b195-periodic-centered-transfer-no-go/README.md \
  research/runs/b195-periodic-centered-transfer-no-go/b195-certificate.json \
  research/runs/b195-periodic-centered-transfer-no-go/b195-summary.json
```

The scope is a static periodic B182 Gaussian family.  There is no trajectory,
history, reachability, continuation, blowup, or Clay conclusion.
