# B68 Phase-1 pilot design

## Performance contract

The operation is a cold, local, one-process reconstruction of `c0` through `c4`, followed by five
representative output buckets. The buckets are the first, last, median, and two densest buckets not
already selected. Each bucket owns at most `8,192` representative modes. Memory is the primary
metric; wall and process CPU time are secondary. Raw samples and exact bucket records remain in the
run directory.

The command is deliberately not part of the test suite:

```bash
env PYTHONPATH=/tmp/b68-g4-pilot \
  ./.venv/bin/python \
  /tmp/b68-g4-pilot/b68_g4_pilot.py cold-pilot \
  --output-directory /tmp/b68-g4-pilot/results/cold-01 \
  --worker-count 1
```

The output directory must be a new direct child of `/tmp/b68-g4-pilot/results`. Phase 1 does not
support resume. A failed gate leaves an incomplete raw JSONL ledger as negative evidence, and any
retry must use a fresh output directory. The ledger flushes and `fsync`s every append. Successful
canonical bucket artifacts, the density table, and the summary use a same-directory temporary file,
file `fsync`, atomic replace, and directory `fsync`.

Before an output directory is created, the harness verifies
[`freeze-manifest.json`](freeze-manifest.json). That fixed external manifest locks the harness,
test, design, findings, and all four directly executed B57/B42/exact/moving source files. It also
requires a tracked-clean repository and permits only the recorded protected untracked inventory.
The manifest digest and observed untracked paths are retained in the environment event and
successful summary. Arbitrary current file hashes are not accepted as a freeze.

## Exact contraction

The coefficient is

```text
g4[e] = D2S(c0)[c4,e] + D2S(c1)[c3,e] + DS(c2)[e].
```

For `k=p+q`, the mixed contribution is

```text
C(p,q) = (|k|^2-|q|^2)(v x J_p u)
       + (|k|^2-|p|^2)(u x J_q v)
       + (|p|^2-|q|^2) J_k(u x v).
```

The `c2,c2` component enumerates unordered off-diagonal pairs once. Its diagonal is
`3|p|^2(u x J_pu)` at `2p`; the test proves the ordered formula has `C(p,p)=2D(p)`. All three raw
components merge before the single Leray projection. Zero output is handled by a separate exact
pass and must contain exactly `4,441` records with zero vector sum.

Only representative nonzero output modes are retained. A canonical signed digest feeds negative
conjugates in reverse representative order first, then representatives in forward order. The
adapted squared norm uses the exact weight `4394^2/(4394^2+|k|^2)` and an online binary exact sum.

## Buckets and retained state

The `c0+c4` representative envelope is rebuilt exactly and must have `932,105` modes. Consecutive
chunks of `8,192` modes produce exactly `114` half-open lexicographic buckets. Mixed and unordered
self-pair enumeration uses translation-invariant bisect bounds. The pair-count prepass reuses the
retained sorted item arrays.

The complete ordered 114-row density table is retained atomically. Its representative-key total is
`932,105`, and its exact component pair-count sums must be
`(7,507,654, 19,128,389, 13,980,121)`. The first, last, median, and two densest selections are
derived from those frozen rows; the table digest and sums are repeated in the summary.

Each selected bucket writes sorted representative records to
`bucket-NNN.representatives.exact`. The JSONL ledger records the component pair counts, raw and
projected supports, signed field digest, adapted norm, artifact digest, wall time, CPU time, and a
projection-coexistence size sample.

The retained ledger covers every coefficient field, curl field, and sorted item array. It records
support, exact digest, shallow bytes, a bounded `2,048`-item deep-size sample and extrapolation, and
the protocol-5 byte count of that bounded sample. Both the graph walk and counting-sink pickle are
sample-only measurements; neither traverses or serializes a complete retained structure. The
dedicated zero pass reuses the already prepared item and curl arrays.

## Memory monitor

The monitor reads `/proc/meminfo` and every identified process-tree `smaps_rollup`. Both RSS and PSS
are mandatory for the root and every descendant; a missing process file or counter fails the run.
It records tree RSS/PSS, `MemAvailable`, swap use, scratch size, elapsed wall time, and process CPU
time every `0.25` seconds, including immediate and final samples. Monitor-thread failure and a gate
reached only by the final sample propagate before any successful summary can be written. It sets a
fail-closed flag at any declared gate. The exact recurrence and bucket loops check that flag at
bounded left-mode boundaries.

No repository cache is cleared or mutated. The harness uses a local single-process recurrence
instead of changing B57's hard-coded worker global.

## Focused verification

```bash
./.venv/bin/python \
  -m pytest -q /tmp/b68-g4-pilot/test_b68_g4_pilot.py

./.venv/bin/ruff \
  check /tmp/b68-g4-pilot/b68_g4_pilot.py /tmp/b68-g4-pilot/test_b68_g4_pilot.py

./.venv/bin/mypy \
  --strict --ignore-missing-imports \
  /tmp/b68-g4-pilot/b68_g4_pilot.py /tmp/b68-g4-pilot/test_b68_g4_pilot.py
```
