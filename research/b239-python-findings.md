# B239 Python findings

## Result

The exact rational certificate reconstructs

~~~text
normalized analytic tail < 5773 / 10^156 < 1 / 10^152.
~~~

The bound uses the correct NumPy signed grid endpoints. For candidate support
|m|<=128, positive exterior outputs start with profile shift 3968 and negative
exterior outputs start with absolute profile shift 3969.

## Repaired findings

Development and independent review found three implementation-only defects:

1. The geometric first-moment unit test expected 80/27; direct exact summation
   gives 32/9. The production formula was correct and the test was repaired.
2. Eight canonical integer constants were initially inferred as plain int and
   did not satisfy strict mypy at Literal model fields. They now carry explicit
   Literal annotations.
3. One proof formula contained a form-feed character introduced while
   escaping a LaTeX fraction. The control character was removed and a scan
   confirms no remaining form feeds.

No mathematical cap or persisted tail digest changed.

## Verification

~~~text
focused B239 pytest             10 passed
adjacent B233--B239 pytest      63 passed in 264.56s
repository Ruff lint            passed
focused Ruff format             passed
repository strict mypy          341 source files passed
git diff --check                passed
hostile theorem review          GO
~~~

The repository-wide format check reports 40 older files that the current Ruff
would reformat. None is a B239 file, so they were preserved. Both B239 source
files pass the focused format gate.

The deterministic Python scanner parsed 383 files and 9,318 functions. It
reported the unchanged 844 existing review sites: 843 incomplete annotations
and one broad exception. No finding references B239.

The deterministic Pydantic scanner parsed 383 files, 1,967 models, 16,637
fields, and 2,598 boundary calls with zero parse errors. Its 198 existing
review sites remain 176 model_construct calls, 21 required nullable fields,
and one function-local TypeAdapter. No finding references B239.

## Scope

The passing certificate concerns only the infinite analytic profile outside
the 8192 grid. It does not certify B238's sampled retained-grid action, a full
residual, a cofinal cutoff sequence, an adjoint kernel, source
incompatibility, a stationary root, trajectory control, global regularity, or
the Clay problem.
