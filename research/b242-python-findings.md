# B242 Python findings

## Canonical identities

~~~text
B241 commit
0154275944c9d624c0e1ebad902baf20d2a91019

B241 report
0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f

B242 payload
2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5

B242 report
ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7
~~~

## Directed evidence

| shift | sample width | max coefficient error | zero moment | first moment | induced bound |
|---:|---:|---:|---:|---:|---:|
| 1 | 6.246e-27 | 2.41856152086e-19 | 5.3259842734333e-17 | 9.37819394699664e-14 | 3.2124463515238388e-12 |
| 2 | 2e-30 | 8.132251e-24 | 2.472191019e-21 | 5.106955994301e-18 | 8.7925793479629e-17 |
| 3 | 6.247e-27 | 2.42364781653e-19 | 5.3209077839683e-17 | 9.363752376617612e-14 | 1.0850629362221739e-12 |

The exact induced sum is
`103142333124947813/24000000000000000000000000000`, approximately
`4.297597213539492e-12`.

The exact rational secondary terms are approximately:

~~~text
heat truncation     2.6466907507854587e-41
wrapped alias       2.2278045302931853e-148
beta discrepancy    1.0558047258903581e-20
~~~

The persisted outward total is `4.297597233539493e-12`.

## Development findings

The first alias proposal bounded only omitted grid shifts and did not preserve
the derivative multiplier after cyclic wrapping. The corrected proof uses
`r in [-4320,4319]`, `k=wrap(r)`, maps `+4096` to `-4096`, and includes the
mandatory `8192` correction on wrapped rows.

The first production artifact exposed a separate packaging defect: exact
alias fractions longer than 4,300 decimal digits made strict JSON replay
fail. The final digest-plus-outward-bound representation is both exact and
replayable.

The preliminary arithmetic quoted a sampled total of
`3.9493431930346667e-12`. Direct substitution first corrected that
transcription, and hostile review then found that a one-per-grid moment census
did not match the declared 8,640-shift linear-convolution proof. The final
census counts the 448 reused representatives and gives the exact fraction
above.

## Verification

- Ten focused B242 tests pass in 9.19 seconds.
- The 36-test adjacent B239--B242 suite passes in 82.53 seconds.
- Focused Ruff lint, formatting, and strict mypy pass.
- Repository Ruff lint and strict mypy over 347 files pass.
- `git diff --check` passes.
- The Python scanner parses 389 files and reports 844 historical findings,
  with zero B242 findings or parse errors.
- The Pydantic scanner parses 389 files, 1,990 models, 16,891 fields, and
  2,658 boundary calls. Its 198 historical findings contain zero B242
  locations and there are no parse errors.
- The canonical certificate run exits zero in 8.30 seconds with 92,544 KiB
  peak RSS.
- Strict artifact reload exactly equals a fresh construction.
- Two independent final hostile rereviews return `GO`.

## Scope

B242 is an operator bridge, not a floating-point candidate-action replay. The
full analytic candidate residual and every infinite-dimensional conclusion
remain open.
