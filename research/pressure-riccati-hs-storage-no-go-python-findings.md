# Pressure--Riccati storage no-go below H5/2: Python findings

Status: implemented, independently audited, and sealed for commit.

## Repository facts

- The checkout is based on `ebd67d2d10b905d1abc65e3d68048e10106891ef` and supports Python 3.12+
  with Pydantic 2.12.5, pytest 9.0.2, Ruff 0.15.7, and strict mypy 1.19.1.
- The nearest certificate implementation is
  `pressure_riccati_localized_dangerous_storage_no_go.py`. It uses frozen strict Pydantic v2
  models, reduced rational pairs, literal theorem statements, a digest over named mathematical
  sections, ordered artifact hashes, source-summary replay, and a three-command build/summary/verify
  CLI.
- Its exact scaling helper includes the `n^-3` Jacobian and all raw pressure--Riccati powers, but
  its theorem fixes `eta` and therefore only reaches locally `L2`-bounded storage.
- `pressure_riccati_depletion_no_go.py` owns the Gaussian-rational Fourier algebra needed for the
  new source. Its private structural validator is not reusable unchanged because it requires
  exactly ten signed modes.

## New exact source

For the authenticated ten-mode field `v`, the twenty-mode field

```text
w(x)=v(x)-(1/6)v(3x)
```

has disjoint supports and exact per-torus-volume observables

```text
K=37/3, E=45/2, P=195, R=7/2,
Qp=150377/546, Qnu=2,
r=7/45, H=150377/12285, G=194/135.
```

The pressure-Poisson source has zero Fourier mode exactly zero. The new packet must independently
replay these facts and structurally check all twenty modes for Hermitian reality, nonzero support,
and transversality. It may truthfully say that the support contains the authenticated connected
rank-three subfield; it must not silently reuse the ten-mode support-count assertion.

## Boundary between replay and proof

The finite checker can certify the Fourier source, rational invariants, pressure zero mode,
perfect-power realization of rational exponents, exact scaling powers, canonical hashes, and
transitive evidence closure. It cannot compute the compact witness, the localization scale, a
common rescaled interval, positive constants `rho` and `g`, the pressure bound, or the uniform
Sobolev constants. Those remain analytic theorem inputs proved in the companion proof.

No equivalent exact composite or endpoint theorem for every `0<=s<5/2` was found in the current
research, proof, certification, or test history. Existing history/material-jet results instead
show that scalar time histories do not control the full residual without covector-jet and
ultraviolet estimates. Existing Tao-filter records do not provide an executable averaged operator
or a pressure-specific discriminator.

## Baseline and scanner evidence

The baseline general AST scanner parsed 461 Python files with no parse errors and reported 1,480
repository-wide review sites, mostly in frozen snapshots and the large evaluator test. After the
new packet, it parsed 463 files with no parse errors. It marked eight fully annotated Pydantic
methods in the new module as annotation review sites because it does not interpret their `Self`
return annotations; strict mypy verifies those annotations. The isolated `uv --script` Pydantic
scan could not fetch its dependency in the network-restricted environment, so it was run with the
project interpreter instead. The focused scan found 16 models, 160 fields, ten boundary calls, no
parse errors, and zero findings.

The final repository-wide scans parsed 463 Python files with no parse errors.
The general scanner reported 1,488 review sites, including the same eight
target `Self` false positives. The Pydantic scanner found 2,761 models, 22,879
fields, 3,813 boundary calls, and 374 pre-existing repository review items,
with no finding in the new module.

## Red--green and replay record

The required pre-module focused collection failed with exit code 2 because
`pressure_riccati_hs_storage_no_go` did not exist. The first contract slice
then passed 15 tests with five deselected. After all review repairs, the full
focused packet passed 20 tests and its current-byte clean-copy replay passed.
The final adjacent seven-packet regression passed 165 tests.

Canonical build, summary, and verify replay passed. Targeted Ruff, Ruff format
check, and strict mypy passed. The mathematical payload SHA-256 is
`58b88a805694c728e9e3ca45367e3fb18d764b3277c49c30defe747df89baff4`;
the canonical certificate SHA-256 is
`8283efd7544a0475118d94e29564b504677aea66127ac483ebb1237b21ace392`.
The summary hash is recorded outside this summary-hashed findings file to avoid
a self-referential evidence record.

## Independent review record

The mathematical audit independently derived the two-scale polynomial,
including the mixed `Qp` contribution, and checked the compactification,
uniform interval, exponent window, endpoint contradiction, and exact
`H^(5/2)` ceiling. It found and caused repairs to per-volume normalization, the
`(R_star,Z)` quantifier, the `r,G` versus `H` continuity wording, and the
genuinely three-dimensional compact-support argument.

The implementation audit checked exact rational validation, both transitive
source closures, semantic mutation, artifact order, and clean-copy replay. The
final hostile review applied the code-review workflow, repeated the exact
convolution and an independent `32^3` Fourier/Poisson calculation, and found no
remaining actionable mathematical, certification, scope, or test defect.
