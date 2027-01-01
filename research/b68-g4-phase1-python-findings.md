# B68 Phase-1 findings

Scope is limited to [b68_g4_pilot.py](b68_g4_pilot.py),
[test_b68_g4_pilot.py](test_b68_g4_pilot.py), the two design/finding notes, and the external
[`freeze-manifest.json`](freeze-manifest.json). The repository was read only. The cold coefficient
recurrence and five-bucket pilot were not run, and `/tmp/b68-g4-pilot/results` is absent.

## Frozen inputs

- Repository HEAD: `80a8e11d4e3849c367827d88b00eebf92ec485d6`.
- B67 packet commit: `132aae3ae776114304b7f78ce68adea3c262f161`.
- B67 proof SHA-256: `8c8b48831c5f637bb61d0cc9b54716d32c1ad6bf14c193bc2657b0714f1ba862`.
- B67 test SHA-256: `1ded1d4883bee82423070f863da9bdae186c40701b3c0b76b8e15add56dfdae4`.
- Coefficient supports: `44, 658, 7478, 58142, 341258`.
- Coefficient digests are hard-coded in the harness and checked after reconstruction.
- The fixed external manifest locks every harness/document byte plus the four directly executed
  B57/B42/exact/moving source files. A future cold run records its manifest digest and rejects any
  tracked repository change or unrecorded untracked path before creating output.
- The sealed B68 support inventory has `81,236,769` complete pair records, `4,441` zero-output
  records, and `932,105` representative nonzero modes. Its source artifact is
  `/tmp/b67-g3-scout/b68-support-ledger.json`, SHA-256
  `3d1a126eeb0e8899096a2fddec9b1ee47f15233694c13456c2fa18900e461562`.

## Capacity evidence

The only proven resource values are prior workloads, not this pilot.

- The sealed B57 32-worker coefficient replay took `453.716985699255` seconds, reached
  `112,010,153,984` tree RSS bytes and `27,596,119,040` tree PSS bytes. The metrics artifact
  SHA-256 is `ba068130411fcaf36e67566217ea1571299a296a455a5e7f0472afe10d93a78a`.
- The B68 support-only prepass took `467.35596586111933` seconds and reported a parent maximum RSS
  of `4,271,448` KiB. That prepass did not build the exact covector.
- These values justify a one-worker pilot. They do not prove that the new pilot fits its gates.

The Phase-1 gates are declared before measurement: launch only at `MemAvailable >= 96 GiB`, abort
below `32 GiB`, abort on any swap growth, require tree PSS below `48 GiB`, and tree RSS below
`72 GiB`. A passing cold run is still required to establish capacity.

## Phase-1 evidence boundary

The direct contraction small witness equals both a naive enumeration and the stock
stretching-gradient action. Its representative support is `12`; its canonical signed digest is
`c9f434822aa22a443b53ccddda6b742b086324dee1492dfba81601d45d94707f`. The adapted-norm digest is
`fcf0418526477390fdfa9c5679f5abdfb3c257875863c2c03db17a868bfbad0f`. All `20` witness zero
records cancel exactly.

Nineteen focused tests pass. Contract tests additionally exercise bounded-only size/pickle
sampling, missing-PID rejection,
late final-sample abort propagation, non-resumable output policy, density-table sum and selection
forgeries, and manifest digest forgery. They do not reconstruct `c0` through `c4`.

## Remaining risk

The monitor is sampled every `0.25` seconds. Main-thread abort checks occur between left-mode
blocks. The largest recurrence block has `58,142` right modes; a memory excursion inside one block
can only be acted on at its end. Pickle and dictionary graph sizes are bounded-sample estimates,
explicitly not complete serialized sizes or measured heap totals.

A failed directory is incomplete negative evidence only. There is no checkpoint/resume contract,
and retrying in that directory is forbidden. The exact 114-row density table is a required atomic
artifact with component sums `(7,507,654, 19,128,389, 13,980,121)`; no large run has yet produced
that artifact.

## Scanner review

The Python inventory SHA-256 is
`b6b97088b0243ed10bc3f676825ba4a0779e68cd21d83d7c2a09021459fb1836`. Its incomplete-annotation
review sites are scanner false positives; strict mypy accepts every function. The two broad
exception sites in monitor stop/thread handling and the CLI failure-translation boundary own the
fail-closed translation. The thread and CLI log once; stop propagates its final-sample failure.

The Pydantic inventory SHA-256 is
`cc2ae62535f94cb124154f8b89863ac41f160598c68d4d46fef821cd0578ef51`. Its only finding is the
required nullable `BucketBoundary.upper_exclusive` field. Omission must fail; explicit `None`
identifies the final half-open bucket.
