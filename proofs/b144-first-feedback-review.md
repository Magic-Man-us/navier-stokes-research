# B144 exact signed first-feedback review

Date: 2026-08-30
Verdict: GO for the two-term signed prefix; NO-GO for any full-response or endpoint promotion

> **Superseded final-byte verdict (2026-08-30).** This review is preserved as
> the record for the original B144 bytes. The later B145 signed-replay audit
> found an inherited `abs(Decimal)` ambient-precision defect in B144's
> magnitude calculation. The corrected proof, implementation, and test have
> SHA-256 `bf4df71398357ab92074e991ee216ff9b6f459665f92d2786c3bc85e1e9e4fc6`,
> `01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9`,
> and `47e594551ca015b3b615a258accbf6cd9033f989f9dec26401015c74896e58c0`;
> their mathematical digest is
> `51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8`.
> Exact symbolic fields and signed component intervals did not change, and
> the first-feedback growth conclusion survives. Statements below about final
> endpoint agreement refer to superseded magnitude bytes.

## Reviewed artifacts

- `proofs/b144-first-feedback.md`
- `src/ns_persistence/certification/first_feedback.py`
- `tests/test_b144_first_feedback.py`
- `research/b144-python-findings.md`
- `research/b144-python-design.md`
- the added exact symbolic and directed-Decimal aliases in
  `src/ns_persistence/types.py`

## Independent exact replay

An independent temporary implementation reconstructed the complete B96/B116
inputs, derived the one-step reverse target ancestry, evaluated both ordered
rotational interactions, transformed the target source by exact Duhamel
normal form, and aggregated signed coefficients before Decimal evaluation.
Its exact row counts, field digests, and endpoint intervals agree with the
permanent certificate.

A separate 180-digit positive-series Volterra evaluator, rather than the
certificate's divided-difference normal form, agreed with every nonzero free
and first-feedback component beyond 140 digits. The permanent implementation
also evaluates the original forcing at 150 digits; all nondegenerate values
fall strictly inside the 90-digit outward intervals and all structural zeros
agree exactly.

## Corrections required by review

Review found three material documentation or arithmetic defects before the
packet was accepted.

1. The first scratch ledger subtracted the per-mode B106 cap with ordinary
   Decimal arithmetic. That used the ambient 28-digit context and rounded its
   claimed lower bound upward by about `1.64e-25`. The permanent certificate
   now computes the lower endpoint with `DOWNWARD.subtract` and the upper
   endpoint with `UPWARD.subtract`. The proof uses only the repaired interval.
2. The first proof wording called the two executable rows `Q(a,y0)` and
   `Q(y0,a)`. The code correctly evaluates the unsymmetrized rotational form
   `C`. The final proof states the normalization explicitly:

   ```text
   Q(x,y)=[C(x,y)+C(y,x)]/2,
   Q(a,y)+Q(y,a)=C(a,y)+C(y,a).
   ```

   This locks the factor of two.
3. The first proof said all 18 direct component checks were strictly interior.
   Six third-component intervals are exactly `[0,0]`. The final statement
   distinguishes the 12 strict nondegenerate enclosures from the six exact
   structural zeros.

Review also required the necessary cancellation quantity to be described as
the aggregate omitted response `w-y0-y1`, not as an analytic Fourier tail.
It owns all higher same-core linear feedback and the nonlinear response. The
final proof uses the aggregate wording throughout.

## Structural checks

- The correction sign follows by direct substitution into the PDE.
- Reverse ancestry is selected from the target and complete center before any
  coefficient pruning.
- Both ordered rotational interactions are retained.
- Equal symbolic rows are aggregated with exact Gaussian rationals.
- The direct and transformed Duhamel evaluations are independent.
- The positive and negative target cores are exact Hermitian conjugates.
- Every retained source and response is exactly transverse.
- The B106 pair cap is divided by two only after Hermitian symmetry is proved.
- Every truth-boundary promotion is rejected by strict Pydantic validation.
- The production module imports no test module or temporary artifact.
- The owned type aliases, production module, proof, design, findings, and all
  upstream proof bytes are source-locked by the test.

## Causal remainder theorem review

The Schur identity follows by exact block substitution. Under the stated
half-order causal kernel bounds, the convolution identity
`kappa_1/2*kappa_1/2=kappa_1` and the ordered time simplex give

```text
||M^n d||<=D(abT)^n/n!.
```

The exponential-tail remainder therefore does not require `abT<1`. The proof
correctly treats the constants as hypotheses. It does not claim that the
current center has certified diagonal inverses, portals, or a finite value of
`abT`.

## Hostile scope and resource review

Hostile review approved the bounded target computation but rejected a finite
closed inverse. Repeated center shifts generate an infinite lattice and
unbounded vertical grades, so no finite witness core is invariant. A later
full second-step support already has 71,878 modes; a dense interval inverse
would require more than 20.6 billion scalar entries. The viable successor is
a small signed core with matrix-free analytic complement bounds, not a dense
closure.

## Final truth boundary

B144 proves that the first signed linear feedback fails to cancel, and in fact
enlarges, the B121 critical prefix. It does not bound all higher linear
chains, the nonlinear correction, or the complete endpoint. It proves no
trajectory through `T4`, B106 box, B95 entry, continuation, global regularity,
or solution of the Navier--Stokes Millennium problem.
