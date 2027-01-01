# B149 executable-certificate design

Date: 2026-08-30
Status: implemented and verified

## Certificate boundary

The certificate owns exactly two results:

1. the B148 one-dimensional cubic family admits an infinite heat-block normal
   form on Leray--Hopf energy space; and
2. that storage plus scalar total energy fails an exact quartic full-state
   comparison below the B146 budget.

It does not represent the other cubic families or any regularity conclusion.

## Model graph

`B149SourceReplayLedger` strictly attaches the B148 certificate, launch
support digest, launch-energy bracket, and B146 signed cap. Both signs of the
explicit family horizontal coordinate are checked against the launch.

`HeatBlockNormalFormLedger` reconstructs the all-index heat polynomial, two
nonresonant examples, the `n=-1` resonant polynomial atom, zero initial
values, and the exact ODE residual.

`InfiniteFamilyConvergenceLedger` freezes the symmetrized tensor identity,
constants `2`, `4`, and `M3=11888704`, the rational inverse-square bound, the
three weighted norms, endpoint and quartic majorants, heat-rate truncation,
Fourier coefficient chain-rule basis, and every limit mechanism. The
validator reconstructs all numerical inequalities; the proof owns the
universal algebra and dominated-convergence argument.

`QuarticLadderLedger` performs three exact bilinear evaluations. It also
enumerates the raw witness's nine pair-sum modes and freezes the only possible
block-replacement parameters. This prevents a favorable residual from being
silently omitted.

`QuarticScalarObstructionLedger` reconstructs the comparison window,
polynomial lower bound, integrating-factor integral, retention, endpoint
multiplier, launch cost, and exact gap above B146.

`B149TruthLedger` makes all higher promotion flags literal false.

## Verification gates

The root test must strictly rebuild the complete B148 predecessor, replay the
frozen B56 launch, validate every mathematical ledger, reject mutations, and
match the frozen mathematical digest. Source locks are a separate fast test
because the predecessor reconstruction is expensive.

Repository gates are Ruff lint, owned formatting, strict mypy, deterministic
general and Pydantic scanners, source locks, and clean staged-diff checks.
