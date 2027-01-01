# B241 Python findings

## Canonical identities

~~~text
B240 commit
eee02708a97c464f61f7bdff2d7e0376902e5812

B240 report
1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc

B240 payload
3f4f38231b5460d1dad7a587dd99f9c324ed5ee751e54412512e2f2aba74f0cf

B240 (17,128) row
98c4d88de9490b420cc5c60602262c89dc0be81825d4c7afb5bee7da874f046c

B241 payload
875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3

B241 report
0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f
~~~

## Development findings

The original step-16 pilot produced nonmonotone vertical and total
components. An independent Nz=224 scout then found a second total rebound.
The canonical schedule was therefore frozen as an equal-step negative test,
not relaxed into a positive endpoint test and not truncated at the favorable
Nz=192 minimum.

The B235 membership booleans are not used because they describe B235's
original sweep families. B241 instead validates its own exact cutoff census,
sealed baseline, selected parity, singular separations, phase-invariant
candidate coherence, and full FFT-resolved residuals.

The exact-tail code required a mathematical correction before reuse. Enlarging
Nz changes both the support multiplier and the first omitted shifts. At
Nz=224 the correct starts are 3872/3873, and the resulting tail digest is
`1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148`.

## Verification so far

- 12 B239 tests pass.
- 20 combined B239--B241 tests pass.
- The 26-test adjacent B239--B241 suite passes in 71.87 seconds.
- Focused Ruff lint, formatting, and strict mypy pass on four changed Python
  files.
- Repository Ruff lint and strict mypy over 345 source/test files pass.
- The Python scanner parsed 387 files and reported its 844 historical findings
  with zero B241 findings or parse errors.
- The Pydantic scanner parsed 387 files and reported its 198 historical review
  findings with zero B241 findings or parse errors.
- The canonical B241 run exits zero in 49.40 seconds with 19,383,488 KiB peak
  RSS.

## Scope

The failed finite hypothesis says that branch coherence and alternating
rectangle extension do not imply monotone residual decay on this schedule. It
does not rule out another schedule or prove a statement about the infinite
operator. The retained-grid coefficient enclosure is the next theorem gate.
