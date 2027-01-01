# B239 Python design

## Owned result

B239 owns one deterministic theorem packet for the B234 infinite analytic
heat profile. It bounds the vertical action outside NumPy's signed 8192
frequency grid for any input supported in the B238 (Ny,Nz)=(13,128)
rectangle.

The implementation intentionally does not load or intervalize B238's 6,938
candidate coefficients. The support-only estimate divides by the input norm,
so the candidate cancels from the bound. This makes the theorem stronger and
removes binary64 candidate values from its premises.

## Model boundary

The certificate contains four fail-closed ledgers:

1. TailGeometry freezes the B238 source artifact and reconstructs the
   asymmetric first omitted profile shifts.
2. AnalyticProfileBounds reconstructs the elementary rational chain from the
   B234 heat profile to three coefficient caps.
3. ExactTailBound reconstructs the two one-sided geometric moments, freezes
   their canonical rational digests, and checks the final strict cap.
4. TruthBoundary separates the analytic tail theorem from the sampled
   resolved operator, the full residual, and all downstream PDE claims.

All models are strict, frozen, extra-forbid Pydantic v2 models. Validators are
I/O-free. The test boundary, not a model validator, reads the B238 report and
checks its raw SHA-256.

## Arithmetic

The initially considered design used outward Taylor intervals for exp and
cosh. B239 instead uses exact coarse rational inequalities. This avoids a new
transcendental implementation and remains sufficient because the first
omitted profile shifts are 3968 and 3969.

The exact final rational has approximately four thousand digits in both its
numerator and denominator. Persisting those integers would obscure the
certificate. The code therefore hashes the canonical numerator/denominator
text and persists the digest. Every verifier reconstructs the full rational
before accepting the digest or cap.

## Verification contract

- exact reconstruction of the elementary profile bounds;
- exact asymmetric geometric moments;
- exact final normalized bound and mathematical digest;
- invalid geometric-ratio rejection;
- source and derived-bound co-tampering rejection;
- strict persisted artifact equality;
- frozen truth-boundary exclusions;
- focused Ruff, format, strict mypy, and pytest;
- adjacent B233--B239 replay;
- deterministic Python and Pydantic scanner deltas of zero on B239 paths.

## Deferred gate

A full analytic residual certificate must bind the retained-grid action. That
requires a directed comparison among the infinite analytic profile, the exact
96-term analytic profile, and B238's sampled binary64 circulant DFT operator.
This is separate from the now-closed outside-grid tail.
