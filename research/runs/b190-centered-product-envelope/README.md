# B190 evidence packet

This directory stores the exact centered product-envelope certificate and
its evidence summary.

Build and verify:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.centered_product_envelope \
  build . research/runs/b190-centered-product-envelope/b190-certificate.json

.venv/bin/python -B -m \
  ns_persistence.certification.centered_product_envelope \
  summary . \
  proofs/b190-centered-product-envelope-small-data.md \
  research/b190-centered-product-envelope-small-data.md \
  research/runs/b190-centered-product-envelope/README.md \
  research/runs/b190-centered-product-envelope/b190-certificate.json \
  research/runs/b190-centered-product-envelope/b190-summary.json
```

The packet proves an exact statewise envelope and global continuation for
the strict small-data class `E(0)H(0)<pi^4 nu^4`. It excludes the assumed
smooth B182 preimage as a sealed B187 corollary. It does not cover equality,
unrestricted data, all canonical contacts, cubic-envelope attainability,
blowup, or the Clay problem.
