# B243 Python findings

## Canonical identities

~~~text
B241 payload
875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3

B241 final row
06ece88b134c041085ecdd9385f558a100326c24c09ecd4af33058e9b958b9bc

B241 source candidate
fb1571e416ab53365f7c2d7deff2fd9d36d9996247e27065edc3f0b1527c418b

exact dyadic coefficient ledger
7ca4a7a340e778e71372f7596f41c459902cccb934931716058eaa18e78d3b64

B243 complete action intervals
acc81eaa75b01208f3269059258d348bb346ea6a80a16f395bb0d2d76762fe47

B243 source
32390af7998afdc943e26080f69c52d264af4863532c5dbb363ecf35e2778aa5

B243 payload
c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8

B243 report
f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9
~~~

## Directed evidence

| component | lower normalized residual | upper normalized residual |
|---|---:|---:|
| interior | 1.7648385713196173e-8 | 1.7648385713196239e-8 |
| horizontal exterior | 1.1944052650428252742e-4 | 1.19440526504282527867e-4 |
| vertical exterior | 1.4867070521135080351e-5 | 1.4867070521135090675e-5 |
| total cyclic | 1.20362242704953528549e-4 | 1.20362242704953530268e-4 |

The largest output endpoint width is `7.82694756e-22`; the normalized total
width is `1.719e-21`. The preprojection mean modulus is below `8.7e-23`.

The Nyquist-edge exterior energy fraction is enclosed by

~~~text
3.5849256066658608264e-26
3.5876874386278886758e-26.
~~~

The three outgoing horizontal squared residuals are approximately
`7.88169593718e-9`, `3.98248893150e-14`, and `6.38430360955e-9` and sum
exactly, endpoint by endpoint, to the horizontal exterior squared interval.

## Analytic combination

~~~text
cyclic lower                  1.20362242704953528549e-4
cyclic upper                  1.20362242704953530268e-4
B242 retained defect upper < 4.2975972335394922084e-12
B239 outside-grid cap        1e-148
full analytic lower          1.2036223840735629500950779166e-4
full analytic upper          1.20362247002550763808e-4
~~~

The lower endpoint is strictly greater than `1e-4`; the upper is below
`1.3e-4`. The exact candidate is therefore not a kernel vector.

## Development findings

The first prototype printed binary64 square roots of exact squared intervals.
Those decimals were diagnostic only and hid a small real width. Production
stores the squared rational bounds and derives both square-root endpoints by
integer squaring.

The first production draft selected the last B241 row positionally and bound
only the report file. The final version requires a unique `(17,224)` row and
freezes the report, payload, final row, source candidate, exact dyadic ledger,
and every arithmetic source.

A chained comparison in the first draft would have failed to reject some
outside-grid display-bound drift. It was split into independent equality and
strict-tail tests before the artifact was generated.

The prototype omitted the mean from the action digest and retained only three
component sums. Production hashes all 335,872 output intervals, separately
records the projected mean, and persists exterior, shell, and Nyquist-edge
diagnostics with exact partition validators.

## Verification

- Canonical builder: 33.67 seconds wall, 274,852 KiB peak RSS.
- Nine focused B243 tests: 34.32 seconds.
- Focused Ruff lint and formatting pass.
- Strict mypy passes for the B243 source and test.
- The 45-test adjacent B239--B243 suite passes in 87.71 seconds.
- Repository Ruff lint and strict mypy over 349 files pass.
- `git diff --check` passes.
- The Python scanner parses 391 files and 9,475 functions. Its 844 historical
  findings contain zero B243 locations and there are no parse errors.
- The Pydantic scanner parses 391 files, 2,002 models, 16,979 fields, and
  2,681 boundary calls. Its 198 historical findings contain zero B243
  locations and there are no parse errors.
- Two independent production reviews return final `GO`. The last hostile pass
  first required only the outward decimal, exact-input wording, and completed
  verification repairs recorded above; exact-byte rereview then found no
  actionable issue.

## Scope

B243 closes one candidate, not the operator kernel. It provides no uniform
lower bound, cofinal sequence, stationary root, trajectory estimate,
regularity theorem, or Clay solution.
