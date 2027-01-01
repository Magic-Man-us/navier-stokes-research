# B227 Python design

## Observable contract

`build_b227_point_layer_resonance_certificate()` will return a frozen strict
Pydantic output model containing two phase-root certificates.  Each root is
enclosed by rational endpoints, has opposite certified phase-residual signs at
the endpoints, has a strictly negative phase derivative on the whole root
interval, and has a strictly positive rational enclosure of the B226 `r4`
coefficient at `B=1`.

## Arithmetic design

- All load-bearing endpoints are `fractions.Fraction` values.
- `pi` is enclosed by the Machin identity and alternating rational arctangent
  remainders.
- `sqrt(3/2)` uses predeclared 30-decimal rational endpoints verified by exact
  squaring.  The Machin enclosure for `pi` is likewise coarsened outward to
  predeclared 30-decimal rational endpoints after exact containment checks.
- `exp`, `sinh`, and `cosh` divide the nonnegative argument by `2^6`, use a
  24-term rational Taylor sum with an explicit geometric tail bound, and then
  apply six directed interval squarings.
- `sin` and `cos` use consecutive 20-term alternating Taylor sums on the certified
  range `0 <= 2x < 1`.
- Interval operations take the hull of exact rational endpoint operations.
  Every operation is rounded outward to the exact `10^-45` rational grid,
  preventing denominator growth without losing enclosure.  There is no binary
  floating-point arithmetic in the certificate path.

## Model boundary

The Pydantic models are immutable output evidence.  They use
`extra="forbid"`, strict validation, and numerator/denominator rational records
so persisted JSON replays without coercive ambiguity.  Arithmetic stays in
ordinary typed functions and tuples because it is trusted internal behavior,
not an external validation boundary.

## Finite-width theorem payload

The certificate records the explicit B218 hypotheses: the layer density is a
fixed even nonnegative `C_c^infinity((-1,1))` probability density, its Fourier
multiplier is `m_epsilon(n)=integral rho(t) cos(n epsilon t) dt`, and the
response is

`q_epsilon(x)=integral rho(t) q0(x-epsilon*t) dt`.

On compact neighborhoods of the two certified roots, differentiation under
the integral gives `q_epsilon -> q0` in `C4`.  The phase, simple roots, and
`r4` then converge, proving positive `r4` for all sufficiently small positive
widths.  The theorem is existential in the width threshold and profile-local;
it does not provide a uniform numerical threshold over all layer shapes.

## Tests and gates

1. Red: importing the missing B227 module must fail.
2. Green: the builder must certify both root and `r4` signs.
3. Replay: persisted JSON must strictly validate and equal a fresh build.
4. Mutation: reversing one sign or widening a root across a derivative zero
   must be rejected.
5. Determinism: two builds and their mathematical digests must agree.
6. Focused pytest, Ruff check/format, strict mypy, and B227-only scanner passes.

There is no public schema compatibility effect outside the new B227 evidence
model and no I/O except the explicit CLI write boundary.
