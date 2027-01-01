# B57 attenuated two-scale quartic replay

This directory records only machine-dependent telemetry for the exact quartic recurrence run. The
canonical mathematical ledger is `proofs/b57-two-scale-p4-certificate.json`.

The clean command was

```bash
.venv/bin/python tests/b57_two_scale_p4_generator.py \
  --scout /tmp/task57-p4-ledger.json /tmp/task57-p4-metrics.json
```

The scout froze the support, field digests, Wiener table, residual, and telemetry. Hostile review
then found that its first mixing-cap scalar had incorrectly squared coefficient norms. That raw
tail scalar was quarantined. No field replay was needed: the corrected generator rebuilt the cap,
denominator, and tail from the frozen Wiener table using the proved linear bound
`C_mix=2 sum M_(3,n)H^n`, then validated and promoted the repaired payload without decimal
conversion:

```bash
.venv/bin/python tests/b57_two_scale_p4_generator.py \
  --write-from-scout /tmp/task57-p4-ledger.json
```

Evidence hashes from the run:

```text
9b1c9961ecd026218ad1f8f5d5578e8d695a69ca727dcb12510627360426b65a  quarantined raw scout ledger
ba068130411fcaf36e67566217ea1571299a296a455a5e7f0472afe10d93a78a  raw metrics
42451755ee0aac6691fc996a9a7869eee251fd57c50e06cf192cdf77aa60139e  repaired canonical certificate
```

An earlier attempt was interrupted after the architecture review caught that the B55 lattice
constant could not be reused at `L_c=4394`. It produced no ledger or promoted artifact. The clean
run recomputed `C_lat(4394)=1,647,721` before evaluating the bootstrap.

Aggregate RSS is recorded because it was requested, but it double-counts fork-shared pages. The
aggregate PSS sample is the physical-memory estimate used for later safety decisions.
