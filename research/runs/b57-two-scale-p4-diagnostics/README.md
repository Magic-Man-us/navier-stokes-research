# B57 two-scale quartic diagnostics replay

This directory records machine-dependent telemetry for the exact two-cutoff diagnostic replay.
The canonical interval ledger is `proofs/b57-two-scale-p4-diagnostics.json`.

The reviewed scout command was

```bash
.venv/bin/python tests/b57_two_scale_p4_diagnostics_generator.py \
  --scout /tmp/task57-p4-diagnostics.json /tmp/task57-p4-diagnostics-metrics.json
```

Both pre-run reviewers marked the exact scout bytes RUN SAFE. The scout reproduced all five sealed
field support counts and digests before constructing either chart. After inspection, the two
primitive-series digests and the false passage boolean were frozen, and the raw ledger was promoted
without a field replay:

```bash
.venv/bin/python tests/b57_two_scale_p4_diagnostics_generator.py \
  --write-from-scout /tmp/task57-p4-diagnostics.json
```

Run hashes:

```text
22a615ca7ef5fc8dc1cd84d56d9bd18abf0a63a41eea1792bee09659953a5555  raw/canonical interval ledger
a81e1af7fb06b4dc86a877904bbd78f7496e2c4f403b087dfccc6022428a4fd3  telemetry
```

The false passage outcome is not a failed computation. Both bridge `H_gamma` lower bounds and both
right-endpoint `H_gamma` lower bounds are positive. The certified result is therefore sustained
positive orientation on both windows and an obstruction to the inherited B55 down-crossing
schedule.
