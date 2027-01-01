# B230 Python design

## Observable contract

Add one deterministic certificate builder and CLI for the fixed normalized
point-layer parameter point.  The output records exact rational parameters,
B227 root enclosures, the normalized two-row trace determinants, the normalized
three-row source-span determinants, and an exact digest over the mathematical
payload.

## Types and invariants

- Reuse B227's exact rational and rational-interval evidence models.
- Use a strict, frozen Pydantic v2 output model with forbidden extra fields.
- Require each trace determinant to exclude zero and each source-span
  determinant to be strictly negative.
- Require the phase order `+pi/4`, `-pi/4` and reconstruct the mathematical
  SHA-256 digest during validation.
- Keep interval Taylor-series objects private and fully typed.  Every operation
  delegates to B227's exact `Fraction` endpoints and outward rounding.

## Implementation entries and tests

1. **Adjacent first-order flow.** Implement `M=-A^-1 C` and test by exact
   rational substitution that `A M+C=0`.
2. **Fundamental/source-span reduction.** Encode `Phi'=M Phi`, `Phi(z0)=I` in
   the certificate truth ledger.  Propagate fourth-order interval jets and
   form `L0`, `L1`, and `L2`.  Test the exact parameter ledger and strict signs.
3. **Boundary artifact.** Serialize with `model_dump_json()`, reconstruct the
   digest on load, and test that tampering is rejected.

The red gate calls an explicit not-yet-implemented certificate boundary and
must fail with its `NotImplementedError`, not an import or collection error.
Green requires exact sign reconstruction, not a stored Boolean.

## Side effects, compatibility, and performance

Only the explicit CLI writes a caller-selected JSON path.  Validators perform
no I/O.  No existing public API, dependency, schema, or file changes.  The
calculation is a small fixed-order exact interval evaluation, so no performance
optimization or cache is needed.

## Non-goals

No uniform parameter box, uniform finite-width threshold, numerical
fundamental integration, global periodic/monodromy compatibility,
remaining-shell closure, stationary root, trajectory, regularity theorem, or
Clay claim.
