# B147 signed energy-adjoint hostile review

Date: 2026-08-30
Status: mathematical and certificate review GO; external seal pending

## Reviewed claim

For the frozen B56 datum, B147 rejects every nonnegative scalar multiplier
that enforces the universal full-state Rayleigh comparison for the fixed
backward-heat covector representing `-Im u_k0,x`. The review does not authorize
a claim about reachable-set estimates, time-dependent multimode covectors,
matrix- or mode-weighted energies, extra moments, a stronger signed endpoint,
or any regularity conclusion.

## Mathematical findings and repairs

### Physical versus complexified pair

The first pair-block proposal treated independent complex variables as though
they supplied a lower witness. That relaxation is outward for an upper
envelope, but its extremizer need not satisfy Hermitian reality. The final
theorem instead uses the physical quartet at `+/-p,+/-(k0-p)`.

Independent replay confirmed

```text
E=4 lambda,
D=2 lambda(lambda+2),
b_Psi=1690 lambda,
Lambda_*>=(845/2)q-(lambda+2)beta.
```

The separate physical unit-mode field gives `Lambda_*>=-2 beta`.

### Reachability scope

The universal supremum is sufficient, and necessary for the declared
pointwise full-state quadratic comparison. It is not necessary for an
estimate proved only on trajectories reachable from the frozen datum. The
proof, preflight, README, journal, model field, and truth boundary now say
`universal full-state Rayleigh comparison` and explicitly preserve
reachable-set estimates as an open route.

### Initial multiplier

The first theorem statement used `beta(0)=0`, although a nonnegative terminal
energy multiplier permits `beta(0)>0`. The corrected hypothesis is
`beta(0)>=0`. The Gronwall calculation only gains the nonnegative term
`beta(0)exp(-A delta)`, and the dual endpoint inequality drops the
nonnegative terminal energy term. All exact constants remain unchanged.

Independent mathematical re-review returned GO after these repairs. It found
no remaining sign, Hermitian-factor, normalization, comparison-direction,
Gronwall, fraction, or scope defect.

## Certificate findings and repairs

The initial implementation had three evidence defects.

1. It imported B146 constants without consuming a predecessor certificate.
   The public builder now strictly JSON-revalidates a complete B146
   certificate and derives the launch-energy and target-cap fields from it.
2. The terminal Riesz identity was represented only by booleans. The final
   ledger reconstructs `P_k0 e_x` and checks the full Hermitian pairing on four
   probes spanning the real transverse fiber.
3. The source-lock tuple was empty and the mutation coverage was narrower than
   documented. The final test freezes the B144--B147 transitive evidence and
   owns mutations of the selected pair, shell counts, endpoint grid bracket,
   terminal half factor, source ledger, obstruction flag, outcome, truth
   boundary, predecessor digest, and top digest.

The restricted set contains 32 low modes with exact shell counts `6,12,8,6`.
One selected physical witness legitimately ends the stop gate because the
full envelope is a supremum; additional witnesses cannot lower the established
lower bound.

## Exact result

The frozen lower comparison is

```text
beta(T4)
>77660404629864384627
 /3275903770113872717000000.
```

Using only the attached B146 bracket `S>868276^2` gives

```text
beta(T4)S
>3659276781833916369347178351147
 /204743985632117044812500
=17872450.66338059....
```

The exact positive excess above the B146 signed cap is

```text
14144389976624173662926931633565867
/818975942528468179250000000.
```

The mathematical payload digest is

```text
6126b1d59f7466f4d5a48896820d8d0cf4476ca04093547e5505fc9d3a03d894.
```

## Verification

The final predecessor-backed mathematical and mutation gate passed five tests
with the source-lock test deselected in 437.96 seconds. Repository Ruff passed.
Strict mypy passed on 201 Python files. Owned formatting passed. Both
deterministic scanners parsed 201 files without errors, retained the existing
415 general and 159 Pydantic review sites, and reported zero findings on the
B147-owned paths. `git diff --check` passed.

The source-lock test is deliberately run separately after this review file and
all other evidence bytes are frozen. The annotated git tag supplies the seal
for the B147 test file itself.

Verdict: GO for `RestrictedWitnessObstruction` after the isolated source-lock
gate matches, and NO-GO for any reachable-set, richer-dual, endpoint-
improvement, trajectory, continuation, arbitrary-data, global-regularity, or
Clay promotion.
