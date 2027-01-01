# B146 tail-allowance hostile review

Date: 2026-08-30
Status: final exact-byte replay green

## Scope

Three independent passes attacked the B146 theorem, constants, and certificate
boundary. The reviewed claim is deliberately finite: for the frozen B56 datum,
every real mean-zero periodic Leray--Hopf solution obeys the projected dynamic
cap, omitted-response annulus, and signed transverse halfspace at `T4`. The
review does not authorize strong existence, uniqueness, B106 entry, B95 entry,
continuation, global regularity, arbitrary-data regularity, or a Clay claim.

## Material findings and repairs

### Circular ramp-window gate

The first executable used the dynamic coefficient cap to show that the
backward scalar-comparison window fit inside `[0,T4]`. That was circular because
the same comparison proves the dynamic cap. The builder now uses the earlier
static Hermitian coefficient cap. The round-trip validator checks the stronger
inequality with the frozen lower bracket `868276^2<S`, so the time window is
certified independently of the conclusion.

The proof also now derives the ramp duration explicitly from the logistic
comparison. Pair energy gives `R/sqrt(S)<=1/sqrt(2)`, where
`artanh(x)<2x`, and exact cross multiplication proves the resulting static-cap
duration is below `T4`.

### B145 evidence attachment

The first B146 builder copied the B145 magnitude and imaginary-component
intervals while recording only B145's expected top digest. That allowed the
B146 focused test to pass without replaying or consuming a B145 certificate.

The public builder now requires a `B145SecondFeedbackCertificate`, performs a
strict JSON round-trip revalidation of the entire nested payload, checks the
sealed top digest, and derives both the magnitude and signed component interval
from the validated depth-two endpoint. A rehashed endpoint-forgery test changes
the predecessor target and requires rejection.

Strict Python-dict revalidation was tried and rejected during review because
Pydantic serializes exact `Fraction` values as strings. Strict JSON revalidation
is the actual certificate serialization contract and correctly revalidates
those rational fields.

### Finite hypotheses

The builder now reconstructs mean zero and exact Hermitian symmetry of the
launch and checks that both signs of the critical target are absent from both
the launch and the exact center. The earlier unused statement that the launch
lattice remains invariant for every weak solution was removed. The dynamic
energy argument needs only the full mean-zero integer-lattice spectral gap.

Analytic statements such as the fixed-coefficient weak Duhamel lemma, Leray--
Hopf scope, Volterra convergence theorem, and radial support optimality are
human-checked theorem dependencies rather than consequences of a stored
boolean. Their proof and upstream files are therefore part of the source-lock
gate.

### Documentation precision

The defect forcing rates and kernel maximum rates are now stated separately:

```text
15223014 <= r <= 3686196908,
15223014 <= max(|k|^2,r) <= 7179321452.
```

The design now records seven ledgers, a mutation of both annulus endpoints,
and the external commit/tag seal for the B146 test rather than claiming a test
can lock its own bytes.

## Mathematical verdict

Independent exact review confirmed the fixed-mode Cauchy deletion, the
backward history-series direction, `K_+>sqrt(lambda)`, the weighted-energy
coefficients, strict monotonicity of the twenty-term function, the signed
transverse component conversion, and both signed halfspace constants.

No theorem-breaking mathematical defect remains after the static-window
repair. Final review found one last evidence gap in the word-two obstruction;
the permanent source ledger now reconstructs the target Gamma coordinate,
shortest radius, both ordered witnesses, unique unordered witness, physical
pair, and canonical digest.

## Final verification

The frozen mathematical payload is

```text
31a928d3d6efb0b06c40fa5feffd98d513833f90012336261e753dc0d6372476.
```

The final focused replay passed all 11 tests in 436.43 seconds. The timed
process took 7:20.89 wall time, peaked at 1,894,132 KiB resident memory, and
exited zero. The isolated 28-file source-lock gate passed in 0.33 seconds.
Owned Ruff formatting and lint, strict mypy, and diff checks passed.
Repository-wide Ruff and strict mypy passed on 199 Python files. Both
deterministic scanners parsed the repository without errors, retained the
existing 415 general and 159 Pydantic review sites, and reported zero findings
on the owned B146 paths.

An optional complete `pytest tests` run was stopped manually after reaching
45% with no failures because one later historical test remained silent well
beyond its known packet runtimes and its process state was not inspectable
from a second shell. This is recorded as an incomplete diagnostic, not a full
suite pass. The final B146 promotion gate and source-lock gate are complete.

Verdict: GO for the finite B146 theorem and NO-GO for any B106, strong-solution,
continuation, global-regularity, arbitrary-data, or Clay promotion.
