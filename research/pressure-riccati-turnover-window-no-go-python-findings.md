# Pressure--Riccati turnover-window no-go Python findings

Status: frozen pre-implementation inventory. This is an engineering record;
the theorem and its analytic hypotheses belong in the proof packet.

## Existing authority

Commit `a836d9f` seals the exact instantaneous pressure--Riccati packet. Its
mathematical payload digest is
`bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67`.
The packet certifies a smooth, real, mean-zero, divergence-free periodic
rank-three field `v` with

```text
E(v)=18, P(v)=60, R(v)=4,
Q_p(v)=536/3, Q_nu(v)=-16
```

per torus volume. It also certifies the exact amplitude formulas for `+A v`
and `-A v`. Those seven existing source, proof, evidence, and test artifacts
are hash-bound and remain byte-unchanged.

## Repository search

No existing packet proves persistence of the pressure--Riccati obstruction on
an amplitude-scaled nonlinear turnover interval. The closest records concern
short-time sign persistence for other observables, inviscid limits at an
Euler boundary, scalar endpoint cancellations, finite dynamic frames, and
initial temporal jets. None combines the exact pressure--Riccati margins with
the covariance `u_A(t)=A U^(nu/A)(A t)`.

## Mathematical implementation boundary

The exact algebra is finite and machine-checkable:

```text
E(AU)=A^2 E(U), P(AU)=A^2 P(U), R(AU)=A^3 R(U),
r(AU)=A r(U), Q_p(AU)=A^4 Q_p(U), Q_nu(AU)=A^3 Q_nu(U),
Qcal_nu(AU)=A^2 Qcal_(nu/A)(U).
```

The strict inviscid initial margins are

```text
positive: 4(201-theta)/81 for theta<201,
negative: 268/27 with r=-2/9.
```

The existence of a common rescaled interval is an analytic lemma, not a
finite computation: standard periodic Euler/NS local well-posedness and the
vanishing-viscosity limit in a sufficiently strong Sobolev topology make
`r` and `Qcal_epsilon` jointly continuous while `E` stays positive. The
certificate must label this input and must not manufacture a numerical value
for the existential horizon.

## Exact conclusion and ceiling

For fixed physical `nu>0`, `lambda1>0`, finite `C0>=0`, and either
`theta<201` on the positive ray or finite `theta` on the negative ray, there
are `c>0` and `A0>0` such that every `A>=A0` yields a local smooth true
periodic Navier--Stokes trajectory whose candidate margin is positive
throughout `[0,c/A]`. Consequently its unweighted integral is positive.

This closes the "initial instant only" loophole for that same statewise
closure. It does not refute endpoint/storage terms of order `A`, weights that
vanish or depend on amplitude, fixed physical-time averages, arbitrary
history functionals, global regularity, blowup, or a Clay case.

## Runtime and baseline

The project uses Python 3.12+, Pydantic v2 strict models, `Fraction` exact
arithmetic, canonical JSON, Ruff, and strict mypy. The preceding packet passed
32 focused tests and 48 focused-plus-adjacent tests. The repository-wide suite
remains baseline-blocked by two tests that inject another checkout into
`sys.path` and by pre-existing sealed B180 artifact drift. This packet will
run focused, adjacent, static, replay, scanner, and hostile-review gates
without claiming a repository-wide green state.

## Red-green evidence

The first focused collection failed because
`pressure_riccati_turnover_window_no_go` did not exist. After implementation,
the final focused suite passed 31 tests. The final focused-plus-adjacent
instantaneous and quartic suite passed 79 tests.

Ruff check, Ruff format check, and strict mypy passed on the new module and
test. Canonical CLI build, summary generation, verification, and clean copied-
root replay passed. The final mathematical payload SHA-256 is
`e41ebb884755c0ec46fb77ad093ac4724df5a529b9f53d9d74152b28a2995b61`.
The certificate file SHA-256 is
`b3453200030bc3af1fda41f5458b2eb96417e25c260da5820a7d8dd886b545a4`;
the evidence-summary SHA-256 is
`e045bbcb3498f12221582065e64d5a552fdcdc9666a2b7ac59caebe323726d24`.

The final general scanner parsed 455 Python files with zero parse errors and
reported 1,458 review prompts: 1,400 incomplete-annotation prompts and 58
broad-exception prompts. Its seven target prompts concern fully annotated
Pydantic validators whose `self` and return annotations are present; Ruff and
strict mypy accept the file. The Pydantic scanner parsed the same 455 files
with zero errors, retained 374 repository-baseline findings, and reported no
target-file finding.

## Independent review

The mathematical audit confirmed every covariance exponent, both branch
quantifiers, the uniform local `H^5` estimate, the `H^3` inviscid limit, and
continuity of all observables. It required the proof to name the unique strong
solution class, display the two differential inequalities, include the source
witness explicitly, and distinguish proof from certificate metadata.

The hostile review then caught one substantive transcription defect: the
displayed `H^3` difference inequality omitted the plus sign before the
`epsilon` forcing term. The proof was repaired and the hash-bound summary was
regenerated. Final hostile verification reproduced 31 focused and 79 adjacent
passes, clean Ruff and mypy gates, canonical replay, and clean diff whitespace.
Its verdict was `no actionable findings`.
