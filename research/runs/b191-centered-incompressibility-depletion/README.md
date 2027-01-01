# B191 evidence packet

This directory stores the B191 exact nonsharp incompressibility-depletion
certificate and summary. It verifies B190's standalone summary and its seven
frozen B190 artifacts before building the B191 mathematical payload.

Build and verify:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.centered_incompressibility_depletion \
  build . research/runs/b191-centered-incompressibility-depletion/b191-certificate.json

.venv/bin/python -B -m \
  ns_persistence.certification.centered_incompressibility_depletion \
  summary . \
  proofs/b191-centered-incompressibility-depletion.md \
  research/b191-centered-incompressibility-depletion.md \
  research/runs/b191-centered-incompressibility-depletion/README.md \
  research/runs/b191-centered-incompressibility-depletion/b191-certificate.json \
  research/runs/b191-centered-incompressibility-depletion/b191-summary.json
```

The packet certifies the nonsharp `49/50` non-strict centered depletion and
the closed stated small-data continuation region. Its strict endpoint argument
uses `q=delta`, where `S=0` and `theta=-3delta` is strictly below the interior
optimized envelope; it does not claim `0<0` at a vanishing centered vector. It
does not certify a sharp constant, an all-data continuation theorem, a
saturating field, blowup, regularity, or a Clay result.
