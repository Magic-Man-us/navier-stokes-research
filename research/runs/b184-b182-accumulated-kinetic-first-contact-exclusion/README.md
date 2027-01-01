# B184 evidence packet

This directory stores the exact certificate for the B182 accumulated kinetic-
fuel first-contact exclusion.

The certificate locks the B181--B183 inputs and reconstructs:

- the energy/fuel identity `dY/dkappa=b`;
- the general first-contact fuel bound;
- the exact B182 ray-reference cancellation;
- the rational upper bound `E_ref/nu^2<U<5`;
- the contradiction between available fuel `<1` and required height `>3`;
- the strict truth boundary: first-contact exclusion only, not forward
  nonreachability or global regularity.

The summary verifier additionally rehashes every B184 artifact and direct
dependency, invokes B183's verifier for its complete declared closure, reparses
the B183 root premise, and checks the frozen B184 mathematical digest and truth
boundary.

Build command:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.certification.b182_first_contact_fuel_obstruction \
  build . \
  research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/\
b184-b182-accumulated-kinetic-first-contact-exclusion.json
```

Build and independently verify the six-artifact summary:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.certification.b182_first_contact_fuel_obstruction \
  summary . \
  proofs/b184-b182-accumulated-kinetic-first-contact-exclusion.md \
  research/b184-b182-accumulated-kinetic-first-contact-exclusion.md \
  research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/README.md \
  research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/\
b184-b182-accumulated-kinetic-first-contact-exclusion.json \
  research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/\
b184-summary.json
```
