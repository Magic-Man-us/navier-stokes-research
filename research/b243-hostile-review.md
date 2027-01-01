# B243 hostile reviews

## Final verdict

**GO.** Two independent production reviews found no remaining mathematical,
implementation, artifact, testing, or scope defect. Neither reviewer edited
the implementation or artifact.

The final exact-byte identities are:

~~~text
source SHA-256
32390af7998afdc943e26080f69c52d264af4863532c5dbb363ecf35e2778aa5

action SHA-256
acc81eaa75b01208f3269059258d348bb346ea6a80a16f395bb0d2d76762fe47

payload SHA-256
c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8

report SHA-256
f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9
~~~

Both reviewers reproduced the full analytic enclosure

~~~text
1.2036223840735629500950779166e-4
<= ||L_infinity u_*|| / ||u_*||
<= 1.20362247002550763808e-4.
~~~

## Mathematical and arithmetic audit

The reviews independently checked:

- the unique B241 `(17,224)` row, source candidate, exact-dyadic ledger,
  coefficient census, and exact rational norm;
- inverse and forward FFT signs and normalization;
- the `+4096 -> -4096` signed representative and rational `n/ell` multiplier;
- equivalence of the physical-space `correction - transport` action to the
  exact algebraic B242 coefficient formula;
- exact-dyadic diffusion with `lambda=5/2`;
- directed fixed-point products, divisions, and rational square roots;
- projection of only the mean mode while hashing all output rectangles;
- coefficient counts, Pythagorean component identities, outgoing shell
  partition, and Nyquist-edge census;
- the B242 reverse/forward triangle bounds and B239 orthogonal tail;
- the strictly positive one-candidate theorem gate and all negative scope
  flags.

One reviewer independently replayed the builder and compared every principal
component with the B241 binary64 diagnostic. The other had previously checked
the fixed-interval prototype operation by operation. The only remaining
coverage limitation is that there is no second schoolbook convolution of all
335,871 nonmean outputs; independent local schoolbook sentinels cover the
wrap, rational multiplier, diffusion, and FFT sign, while the full interval
FFT and action digest replay deterministically.

## Repaired review findings

The prototype converted exact squared bounds to binary64 square roots for
printing. Production instead persists exact rational squared bounds and uses
integer-square-root enclosures at scale `1e24`.

The first production draft selected the last B241 row positionally, omitted
some arithmetic-source bindings, skipped the mean in the action digest, and
stored only three component totals. Those gaps were repaired before the
canonical artifact: the row is selected uniquely, every source and artifact
identity is frozen, all 335,872 rectangles are hashed, and exact exterior,
shell, edge, and mean diagnostics are reconstructed.

The first tail validator used a chained comparison that could fail to reject
some display-bound drift. Separate exact-equality and strict-tail gates now
close it.

The final hostile pass returned a documentation-only `NO-GO` on three items:

1. a displayed B242 upper decimal rounded downward;
2. an arithmetic-ledger name that could be read as denying the NumPy origin
   of the sealed profile arrays;
3. findings that had not yet been updated with completed verification.

The final bytes use the outward value `4.2975972335394922084e-12`, explicitly
treat the NumPy-produced values as sealed exact-dyadic inputs without assuming
their accuracy, and record all final gates. Exact-byte rereview then returned
`GO` with no actionable findings.

## Verification

- Nine focused tests pass in 34.32 seconds.
- The 45-test adjacent B239--B243 suite passes in 87.71 seconds.
- Repository Ruff lint passes.
- Strict mypy passes over 349 source/test files.
- Focused Ruff formatting and `git diff --check` pass.
- The Python scanner parses 391 files and reports 844 historical findings,
  with zero B243 findings or parse errors.
- The Pydantic scanner parses 391 files, 2,002 models, 16,979 fields, and
  2,681 boundary calls. Its 198 historical findings contain zero B243
  locations and there are no parse errors.

The `GO` is only for the exact residual of one finite dyadic candidate. It is
not a uniform singular-value lower bound, an adjoint-kernel absence theorem, a
cofinal sequence, a stationary root, a trajectory estimate, a regularity
theorem, or a Clay solution.
