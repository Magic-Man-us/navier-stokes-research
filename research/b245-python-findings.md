# B245 Python findings

## Artifact identities

~~~text
B245 source SHA-256
cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85

B245 numerical SHA-256
5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126

B245 payload SHA-256
df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af

B245 report SHA-256
4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a
~~~

## Reproduction findings

The small dense sentinel reports zero observed relative Frobenius defect for
the retained block matrix, `low_low`, `low_high`, and `high_low`. Its refined
primal and adjoint relative residuals are `4.3222e-13` and `4.2596e-13`.

The canonical Ny=17 row uses 13 centered blocks with the exact dimension
sequence frozen in the tests. It reproduces B244's corrected margin with an
absolute difference below `2.5e-21`. Its sampled weighted proxy differs from
B244 only in the last displayed floating digits.

The stable-v2 four-row report build completed in 80.86 seconds wall time,
used 16,852,548 KiB peak RSS, and used no swap. The initial uncentered scratch
partition independently obtained the same margins within floating roundoff,
including a Ny=129 margin of `7.565631775983318e-8` versus the permanent
centered result `7.56563177597209e-8`.

The pre-review focused B245 suite passed eight tests in 77.12 seconds with
16,858,344 KiB peak RSS and no swap. Stable-v2 final measurements are recorded
below after rerunning the repaired artifact.

Stable-v2 focused verification passes nine tests in 76.51 seconds with
16,884,212 KiB peak RSS and no swap. The added test seals every direct source
identity. The repaired cotamper test changes a structurally valid diagnostic,
recomputes both numerical and payload digests, and is rejected by the frozen
numerical identity.

The full B233--B245 chain passes 115 tests in 438.71 seconds with 19,552,384
KiB peak RSS and zero process swaps. Repository Ruff, focused formatting,
and strict mypy over 353 source files pass.

The Python scanner parses 395 files and 9,540 functions. Its 844 historical
findings contain no B245 location. The Pydantic scanner parses 395 files,
2,023 models, 17,165 fields, and 2,713 boundary calls with no parse errors. It
reports 204 review prompts, six at B245 locations. Five intentionally required
nullable fields encode first-row versus successor-row evidence and are checked
by the model validator; omission must fail. The sixth is the hostile test's
deliberate `model_construct` used to create a coherently cotampered payload
that ordinary construction must not permit. None is an unreviewed production
defect. After the stable-v2 documentation repair, both final exact-byte
reviewers reproduced the frozen identities and returned `GO` with no
actionable finding. One independently reran the nine focused tests,
repository Ruff, focused formatting, strict mypy over 353 source files, and
the diff check.

## Mathematical findings

The exact result is stronger than a performance optimization: every centered
block Schur pivot inherits the `3 beta / 2` accretivity floor. This proves
existence of the block-LDU recursion and the same `2/(3 beta)` pivot inverse
bound in exact arithmetic.

The binary64 result is negative for the candidate mechanism. The corrected
finite margin rises

~~~text
1.8902505300e-8
4.9759564650e-8
7.5241604129e-8
7.5656317760e-8.
~~~

Meanwhile the weighted sampled-model product proxy falls from `0.741274` to
`0.00364109`. The ratio improves from 39.2 million to 48,126 but does not
close. The Ny=129 horizontal weighted exterior is below `7.54e-7`, while the
vertical component remains near `6.0e-6`.

The tested finite horizontal boundary caused much of B244's apparent near-null
and residual obstruction. Removing it across these four rows does not reveal a
kernel: it reveals a larger finite margin. This does not reject behavior beyond
Ny=129. The remaining falsifiable axis is vertical.

## Hostile review repairs

Two independent production reviewers returned `NO-GO` on schema v1 while
approving the block mathematics and numerical signs. Stable v2 repairs all
reported blockers:

1. the verdict is `TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING`, not a
   categorical kernel-route falsification;
2. B233, B234, B235, B241, and B244 direct source identities are all sealed;
3. the numerical evidence has its own frozen SHA-256, so coherent numerical,
   numerical-digest, and payload-digest cotampering is rejected without a
   20 GB validation replay;
4. primal and dual common-support response changes are separate;
5. near-null overlaps are constrained to the unit interval.

## Scope

B245's exact statements concern finite analytic block structure and
factorization under the B233 coefficient hypotheses. Its continuation values
remain sampled binary64 diagnostics. It proves no analytic residual bound,
directed singular margin, infinite-cutoff convergence, adjoint kernel, source
compatibility, stationary root, trajectory control, regularity theorem, or
Clay solution.
