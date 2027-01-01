from __future__ import annotations

import hashlib
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal

import pytest
from pydantic import BaseModel, ConfigDict, Field, Strict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b165-global-sign"

type ArtifactName = str
type JsonText = str

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInt = Annotated[int, Strict(), Field(ge=1)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]

STRICT_MASK = "abs(k_i)<N/3 componentwise"
FLOATING_BOUNDARY = (
    "floating deterministic candidates only; localized rows are numerical Euclidean "
    "lower-bound candidates, not rigorous enclosures or upper bounds"
)


class FrozenRun(BaseModel):
    # Full-byte hash locks cover timers and optimization history outside this focused schema.
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)


class FinalInvariants(FrozenRun):
    e: PositiveFloat
    D: PositiveFloat
    S: PositiveFloat
    d_normalized: PositiveFloat
    phi_normalized: PositiveFloat


class Optimization(FrozenRun):
    termination: Literal["line_search_failure", "iteration_budget"]
    final: FinalInvariants


class RunEvidence(FrozenRun):
    driver_sha256: Sha256Digest
    grid: PositiveInt
    side: PositiveFloat
    side_multiple_2pi: PositiveInt
    strict_mask_semantics: Literal["abs(k_i)<N/3 componentwise"]
    target_d: PositiveFloat
    seed_radius: PositiveFloat
    seed_kind: Literal["b3"]
    random_seed: Literal[165]
    compact_optimization: bool
    optimization: Optimization
    wall_seconds: PositiveFloat
    truth_boundary: Literal[
        "floating deterministic candidates only; localized rows are numerical Euclidean "
        "lower-bound candidates, not rigorous enclosures or upper bounds"
    ]


class FrozenSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class MethodSummary(FrozenSummary):
    driver_sha256: Sha256Digest
    deterministic_seed: Literal[165]
    static_variational_search: Literal[True]
    time_integrator_applicable: Literal[False]
    strict_mask_semantics: Literal["abs(k_i)<N/3 componentwise"]
    one_thread_blas: Literal[True]


class CapRow(FrozenSummary):
    result_file: ArtifactName
    grid: Literal[20, 26]
    phi_normalized: PositiveFloat
    stretching_S: PositiveFloat
    dissipation_D: PositiveFloat
    termination: Literal["line_search_failure"]


class CapRefinement(FrozenSummary):
    absolute_phi_drift: PositiveFloat
    relative_phi_drift: PositiveFloat
    original_b3_phi: PositiveFloat
    relative_improvement_over_b3: PositiveFloat


class EuclideanRow(FrozenSummary):
    result_file: ArtifactName
    grid: Literal[48, 64, 80, 96]
    side_multiple_2pi: Literal[4]
    physical_spacing: PositiveFloat
    retained_signed_lattice_modes: PositiveInt
    real_transverse_dof: PositiveInt
    phi_lower_candidate: PositiveFloat
    d_normalized: PositiveFloat
    termination: Literal["iteration_budget"]


class MatchedSpacingBoxCheck(FrozenSummary):
    base_result_file: ArtifactName
    comparison_result_file: ArtifactName
    physical_spacing: PositiveFloat
    absolute_phi_drift: PositiveFloat
    relative_phi_drift: PositiveFloat


class Discriminator(FrozenSummary):
    best_finite_cap_phi: PositiveFloat
    best_euclidean_lower_candidate: PositiveFloat
    cap_to_euclidean_candidate_ratio: PositiveFloat
    candidate_gap: PositiveFloat
    euclidean_candidate_fraction_of_cap: PositiveFloat


class TruthBoundary(FrozenSummary):
    euclidean_values_are: Literal["floating_lower_bound_candidates_only"]
    euclidean_upper_bound_proved: Literal[False]
    strict_excess_proved: Literal[False]
    finite_cap_global_maximum_proved: Literal[False]
    continuum_convergence_proved: Literal[False]
    proof_claim: Literal[False]


class SummaryEvidence(FrozenSummary):
    schema_version: Literal["b165-global-sign-preflight-v1"]
    scope: Literal["floating_deterministic_reconnaissance_no_proof"]
    method: MethodSummary
    cap_rows: tuple[CapRow, CapRow]
    cap_refinement: CapRefinement
    euclidean_lower_candidates: tuple[
        EuclideanRow,
        EuclideanRow,
        EuclideanRow,
        EuclideanRow,
    ]
    matched_spacing_box_check: MatchedSpacingBoxCheck
    discriminator: Discriminator
    truth_boundary: TruthBoundary


def _read(name: ArtifactName) -> JsonText:
    return (EVIDENCE / name).read_text()


def _run(name: ArtifactName) -> RunEvidence:
    return RunEvidence.model_validate_json(_read(name), strict=True)


def test_b165_frozen_hashes_and_strict_schema_are_stable() -> None:
    expected = {
        "b165-global-sign-preflight.py.txt": (
            "0f005e3a5ce17633bba39d3e30b2ecfe0e7a6432f260d94b809ade9baddec188"
        ),
        "b163-b3-parameters.json": (
            "a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796"
        ),
        "b165-cap-n20.json": ("9ea67e1eaf14c6aa76b06138d375b9b936fa680422b46144cda1d50e34ffeafd"),
        "b165-cap-n26.json": ("0c53460687cb8716891e8263435ebe8fd1707dfe09379873de8fef061495a584"),
        "b165-euclid-8pi-n48.json": (
            "31429faeeb3c9f43cf37ae61e71537a4e87a6e4c737401b49b2b275ceeb628f9"
        ),
        "b165-euclid-8pi-n64.json": (
            "b70c88e35aa7485e16067d2f58771437f2e56ef3c11631e435780a44b619eacb"
        ),
        "b165-euclid-8pi-n80.json": (
            "799f8e7204863fe287106fe8be85b448e66e5f059e5db384b1d2c75ce03dadfd"
        ),
        "b165-euclid-8pi-n96.json": (
            "0057ba20216a7a02b17c315d68d064ffd0665e00dd6cbd605fdd0b14e8922525"
        ),
        "b165-euclid-10pi-n80.json": (
            "be3fd058e4aa4128bec1255b92c744fcf95ac05ae63886fcc5f9628f557fea0b"
        ),
        "b165-summary.json": ("56fc37a44dd991f5662791e4c56a0dd4a79a99a99b70f3f4c8f1248cfd300fff"),
    }
    for name, digest in expected.items():
        assert hashlib.sha256((EVIDENCE / name).read_bytes()).hexdigest() == digest

    summary = SummaryEvidence.model_validate_json(_read("b165-summary.json"), strict=True)
    assert summary.method.driver_sha256 == expected["b165-global-sign-preflight.py.txt"]
    assert summary.method.strict_mask_semantics == STRICT_MASK


def test_b165_cap_refinement_is_stable() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b165-summary.json"), strict=True)
    n20 = _run("b165-cap-n20.json")
    n26 = _run("b165-cap-n26.json")

    assert (n20.grid, n26.grid) == (20, 26)
    assert not n20.compact_optimization
    assert not n26.compact_optimization
    assert n20.optimization.final.phi_normalized == summary.cap_rows[0].phi_normalized
    assert n26.optimization.final.phi_normalized == summary.cap_rows[1].phi_normalized
    assert abs(
        n26.optimization.final.phi_normalized - n20.optimization.final.phi_normalized
    ) == pytest.approx(summary.cap_refinement.absolute_phi_drift, rel=1e-15)
    assert summary.cap_refinement.absolute_phi_drift < 2.0e-19
    assert summary.cap_refinement.relative_phi_drift < 2.0e-11
    assert summary.cap_refinement.relative_improvement_over_b3 > 8.0e-5


def test_b165_euclidean_rows_are_monotone_lower_candidates() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b165-summary.json"), strict=True)
    rows = summary.euclidean_lower_candidates
    phis = tuple(row.phi_lower_candidate for row in rows)

    assert tuple(row.grid for row in rows) == (48, 64, 80, 96)
    assert all(left < right for left, right in pairwise(phis))
    for row in rows:
        result = _run(row.result_file)
        assert result.compact_optimization
        assert result.side_multiple_2pi == 4
        assert result.optimization.final.phi_normalized == row.phi_lower_candidate
        assert result.optimization.final.d_normalized == row.d_normalized
        assert result.strict_mask_semantics == STRICT_MASK
        assert result.truth_boundary == FLOATING_BOUNDARY


def test_b165_matched_spacing_box_drift_is_recorded() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b165-summary.json"), strict=True)
    check = summary.matched_spacing_box_check
    base = _run(check.base_result_file)
    comparison = _run(check.comparison_result_file)

    assert (base.grid, base.side_multiple_2pi) == (64, 4)
    assert (comparison.grid, comparison.side_multiple_2pi) == (80, 5)
    assert base.side / base.grid == pytest.approx(comparison.side / comparison.grid, abs=1e-16)
    drift = abs(
        comparison.optimization.final.phi_normalized - base.optimization.final.phi_normalized
    )
    assert drift == pytest.approx(check.absolute_phi_drift, rel=1e-15)
    assert 0.02 < check.relative_phi_drift < 0.03


def test_b165_truth_boundary_contains_no_upper_or_strict_excess_claim() -> None:
    summary_text = _read("b165-summary.json")
    summary = SummaryEvidence.model_validate_json(summary_text, strict=True)
    boundary = summary.truth_boundary

    assert boundary.euclidean_values_are == "floating_lower_bound_candidates_only"
    assert not boundary.euclidean_upper_bound_proved
    assert not boundary.strict_excess_proved
    assert not boundary.finite_cap_global_maximum_proved
    assert not boundary.continuum_convergence_proved
    assert not boundary.proof_claim
    assert summary.discriminator.best_euclidean_lower_candidate < (
        summary.discriminator.best_finite_cap_phi
    )

    false_claim = summary_text.replace(
        '"strict_excess_proved": false', '"strict_excess_proved": true'
    )
    unknown_claim = summary_text.replace(
        '"strict_excess_proved": false',
        '"strict_excess_proved": false, "upper_bound": true',
    )
    with pytest.raises(ValidationError):
        SummaryEvidence.model_validate_json(false_claim, strict=True)
    with pytest.raises(ValidationError):
        SummaryEvidence.model_validate_json(unknown_claim, strict=True)
