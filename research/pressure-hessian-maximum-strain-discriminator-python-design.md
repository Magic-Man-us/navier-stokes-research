# Pressure-Hessian maximum-strain discriminator: Python design

## Owned boundary

One certification module owns exact reconstruction, the strict certificate schema, artifact
hashing, and the `build`, `summary`, and `verify` CLI commands. The proof and research documents
own the analytic Dini-Osgood argument. Tests own independent mutation, source-authentication,
clean-copy, and exact-regression checks. No existing source is modified.

## Exact reconstruction

The module will authenticate the sealed pressure-Riccati and quartic-pressure certificates and
their summaries. It will reconstruct, with Gaussian-rational sparse Fourier convolution, a new
six-mode phase-rotated witness derived from the quartic source pattern:

1. `Q`, `R_A`, `S`, `Omega`, `omega`, `Hdev`, and `Hess p` on the exact six-mode field;
2. pressure symmetry, trace, zero mode, structured curl, divergence, and full-Hessian row curl;
3. both direct-material and closed-form fields for `D_t Q`, `D_t R_A`, and `D_t X`;
4. exact restricted-Euler cancellation in `D_t(4Q^3+27R_A^2)` while retaining both viscous trace
   contractions;
5. the nilpotent one-shell shear guard with machine amplitude `M=2`.

Every stored rational is reduced. Field equality is coefficientwise after zero coefficients are
removed. Compact field digests bind canonical ordered mode/component encodings without storing
large intermediate fields.

## Pydantic contract

All persisted records are immutable strict `BaseModel` values with `extra="forbid"`, validated
defaults, and instance revalidation. Cross-field validators reconstruct exact mathematics and
reject semantic mutation even if a caller recomputes the outer mathematical digest. JSON is read
through `model_validate_json`; serialization uses `model_dump_json`. There are no aliases,
nullable fields, discriminated variants, secrets, subclass disclosure, or settings.

## Evidence and truth boundary

The canonical artifact order is fixed. Summary verification first verifies both predecessor
summaries, then reconstructs the stored certificate, then hashes every declared artifact. A copied
packet must replay without the original working tree.

Machine truth stops at exact finite-Fourier identities and the shear guard. The continuum maximum
lemma, Dini derivative, Osgood comparison, strain continuation implication, any universal
maximum-point pressure inequality, and any averaged/Tao comparison remain analytic or unproved as
stated by their individual flags.

## Tests

- Red-green: an exact pressure-closure build assertion fails against a scaffolded unimplemented
  builder, then passes after reconstruction is implemented.
- Independently assert `Delta p=2Q`, the nonzero structured curl/divergence identities, and full
  Hessian row-curl compatibility.
- Assert direct and closed material fields agree and both viscous trace contractions are present.
- Assert the exact shear values and reject pressure/source division on its `B=0` branch.
- Reject missing, extra, coerced, noncanonical rational, digest, truth-promotion, artifact-order,
  source-summary, and byte-hash mutations.
- Rebuild certificate and summary byte-for-byte and repeat `build`, `summary`, and `verify` in a
  clean copied dependency closure.

## Non-goals

The packet does not define an averaged or Tao operator, prove the Dini-Osgood hypothesis, certify
generic continuum maximizers, establish a BMO estimate, control a continuation norm for arbitrary
data, or prove regularity, blowup, novelty, or a Clay result.
