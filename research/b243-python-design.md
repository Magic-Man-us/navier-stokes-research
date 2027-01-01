# B243 Python design

## Typed certificate boundary

The implementation is a strict frozen Pydantic report. File reads and hashing
occur only at builder/dependency boundaries. Validators reconstruct candidate
identity and norm, action evidence, exact energy partitions, B242/B239
composition, strict theorem gates, and the outer payload digest.

The dependency ledger freezes the B227, B234, B235, B239, B241, and B242
source bytes; the B241 report, payload, final-row, source-candidate, and exact
dyadic-ledger digests; and the B242 report and payload. Strict artifact load
replays both the B242 profile certificate and the full B243 action.

## Directed action engine

Fixed complex rectangles reuse B242's signed integer interval primitives at
scale `10^30`. Candidate and sealed NumPy-produced profile binary64 fields
cross the boundary through `Fraction.from_float`, are treated as exact dyadic
inputs, and are enclosed once. Their originating NumPy accuracy is not a
premise; B242 already encloses their difference from the analytic profile.
Roots come from B227's exact rational pi enclosure and B242's directed
recurrence.

The action streams 35 candidate rows into 41 output rows:

~~~text
profile inverse transforms       6
candidate inverse transforms    70
normalized forward transforms   41
total transforms               117
butterflies               6,230,016
row/shift/grid products    1,720,320
output rectangles           335,872
~~~

The fixed-point arrays consume about 276 MB at peak. A direct Fraction
convolution would have required roughly 772 million terms and severe
denominator growth; exact NTT/CRT remains possible but unnecessary at the
observed interval width.

## Exact square roots and diagnostics

Squared moduli and Parseval sums remain exact rationals. Square-root endpoints
are computed with integer `isqrt` after multiplying by `10^48`; the lower
integer is proved below the radicand and the next integer supplies the upper
bound. No binary64 square root appears in certificate endpoints.

Lower and upper squared sums independently reconstruct:

~~~text
total = interior + horizontal exterior + vertical exterior
exterior = horizontal exterior + vertical exterior
horizontal exterior = shell 1 + shell 2 + shell 3
~~~

The edge-energy fraction uses interval division with a strictly positive
exterior lower bound. The action digest covers all output intervals before
the mean is projected.

## Test contract

- fresh report equals the persisted certificate byte-for-byte;
- source candidate, exact dyadic ledger, census, and exact norm are frozen;
- rational square roots are directed and minimal at the fixed scale;
- constant inverse FFT and one-point forward FFT sign/normalization sentinels;
- independent schoolbook `+4096 -> -4096`, `17/3`, and diffusion sentinel;
- full action digest, widths, component values, shell identities, and edge
  census;
- exact B242/B239 analytic composition and positive lower gate;
- dependency, action, and truth co-tampering rejection;
- explicit one-candidate/PDE/Clay truth exclusions.
