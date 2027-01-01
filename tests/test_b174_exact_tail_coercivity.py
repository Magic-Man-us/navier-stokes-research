from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_tail_coercivity import (
    COERCIVITY_TARGET,
    EXPECTED_COMBINED_COEFFICIENT,
    EXPECTED_COMBINED_TAIL_CONTRIBUTION,
    EXPECTED_LOWER_BOUND,
    EXPECTED_MARGIN,
    B174DependencyPaths,
    B174EvidenceSummary,
    B174TailCoercivityCertificate,
    build_b174_tail_coercivity,
    canonical_dependency_paths,
    tail_coercivity_lower_bound,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b174-exact-tail-coercivity"
CERTIFICATE = EVIDENCE / "b174-exact-tail-coercivity.json"
SUMMARY = EVIDENCE / "b174-summary.json"

EXPECTED_MATHEMATICAL_SHA256 = "6375186a1ed8ef4a4921b8c2de8c0abb214db387d77f26d3fb2d4e68bf62c95f"
EXPECTED_SUMMARY_SHA256 = "98866419ab9eb64b9929c80e30eedb0ebb0252795dfb53223e8b3667433563d4"
EXPECTED_ARTIFACT_HASHES = (
    (
        "src/ns_persistence/certification/stationary_tail_coercivity.py",
        "a6baa3abb509fc0850180b0a6b61c4558e4f14e14c67d021f74dc13971eb7a50",
    ),
    (
        "proofs/b174-exact-tail-coercivity.md",
        "347c54366c73466e994ba7c51093001dffd11cd66968874c540825edc1172f92",
    ),
    (
        "research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json",
        "d6e4fa060bb8d0657f7e09cf665e3f5fcf09513fca590fd7b43657e3366ca405",
    ),
)
EXPECTED_DEPENDENCY_HASHES = (
    (
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "research/runs/b168-directed-tail/b168-direct-scan.cpp",
        "01fd71f28cbae633e5d389e1289957c30f8c76a5df859e71f035c38119306353",
    ),
    (
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "research/runs/b170-canonical-center/b170-direct-triad-scan.cpp",
        "1b9e0d9c0fabc343c699c36474a2b16312f09793196e27b9ff8814c84ce9a46e",
    ),
    (
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
)

# Hostile mutation tests intentionally operate on unvalidated JSON trees.
type JsonPayload = dict[str, Any]
type PayloadMutation = Callable[[JsonPayload], None]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> JsonPayload:
    raw = json.loads(CERTIFICATE.read_text())
    if not isinstance(raw, dict):
        raise TypeError("the B174 certificate must be a JSON object")
    return raw


def _load_certificate() -> B174TailCoercivityCertificate:
    return B174TailCoercivityCertificate.model_validate_json(CERTIFICATE.read_text(), strict=True)


def test_b174_tail_coercivity_fraction_reconstructs_exactly() -> None:
    lower = tail_coercivity_lower_bound(
        Fraction(3_332_934, 1_000_000),
        Fraction(1_194_791, 1_000_000),
        Fraction(10_709, 250_000),
        Fraction(47_638_013, 45_200_000),
        12,
    )
    assert lower == EXPECTED_LOWER_BOUND
    assert lower - Fraction(11, 25) == EXPECTED_MARGIN
    assert lower > COERCIVITY_TARGET


def test_b174_frozen_certificate_strictly_reconstructs_from_dependencies() -> None:
    frozen = _load_certificate()
    replay = build_b174_tail_coercivity(canonical_dependency_paths())
    assert replay.model_dump() == frozen.model_dump()
    assert replay.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert tuple((row.path, row.sha256) for row in replay.source.artifacts) == (
        EXPECTED_DEPENDENCY_HASHES
    )


def test_b174_exact_terms_endpoints_and_truth_boundary() -> None:
    certificate = _load_certificate()
    assert certificate.coercivity.dissipation_contribution.as_fraction() == Fraction(
        1_000_000, 555_489
    )
    assert (
        certificate.coercivity.combined_e_coefficient_lower.as_fraction()
        == EXPECTED_COMBINED_COEFFICIENT
        == Fraction(-280_956_994_951_415, 1_445_836_900_547)
    )
    assert (
        certificate.coercivity.combined_tail_contribution.as_fraction()
        == EXPECTED_COMBINED_TAIL_CONTRIBUTION
        == Fraction(-280_956_994_951_415, 208_200_513_678_768)
    )
    assert certificate.coercivity.combined_e_coefficient_strictly_negative is True
    assert certificate.coercivity.lower_bound.as_fraction() == EXPECTED_LOWER_BOUND
    assert certificate.coercivity.strict_margin.as_fraction() == EXPECTED_MARGIN
    assert certificate.endpoints.cutoff == 12
    assert certificate.endpoints.cutoff_squared == 144
    assert certificate.truth.analytic_pure_tail_coercivity_at_v12_certified is True
    assert certificate.truth.low_block_coercivity_certified is False
    assert certificate.truth.low_collar_cross_bound_certified is False
    assert certificate.truth.stationary_root_certified is False
    assert certificate.truth.nse_regularity_proved is False
    assert certificate.truth.clay_problem_solved is False
    assert certificate.truth.b172_dependency_used is False


def test_b174_summary_independently_locks_artifacts_and_truth() -> None:
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = B174EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    assert summary.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert summary.exact_combined_e_coefficient_lower == "-280956994951415/1445836900547"
    assert summary.exact_combined_tail_contribution == "-280956994951415/208200513678768"
    observed = tuple((row.path, row.sha256) for row in summary.artifacts)
    assert observed == EXPECTED_ARTIFACT_HASHES
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256
    assert summary.truth_boundary.stationary_root_certified is False
    assert summary.truth_boundary.local_maximality_certified is False
    assert summary.truth_boundary.nse_regularity_proved is False
    assert summary.truth_boundary.clay_problem_solved is False


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("cutoff", 13),
        ("cutoff_squared", 143),
        ("multiplier_upper", {"numerator": 47_638_012, "denominator": 45_200_000}),
        ("dissipation_upper", {"numerator": 1_666_466, "denominator": 500_000}),
        ("enstrophy_upper", {"numerator": 1_194_790, "denominator": 1_000_000}),
        ("stretching_lower", {"numerator": 10_708, "denominator": 250_000}),
        ("multiplier_endpoint_role", "lower"),
        ("dissipation_endpoint_role", "lower"),
        ("enstrophy_endpoint_role", "lower"),
        ("stretching_endpoint_role", "upper"),
        ("center_support", "rho12_closed_ball"),
        ("tail_support", "sampled_modes_only"),
    ),
)
def test_b174_rejects_cutoff_and_endpoint_mutations(field: str, forged: object) -> None:
    payload = _payload()
    payload["endpoints"][field] = forged
    with pytest.raises(ValidationError):
        B174TailCoercivityCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("full_negative_hessian", "+D2logTheta=forged"),
        ("pure_tail_disjointness", "De(v12)[t]=DD(v12)[t]=1"),
        ("enstrophy_second_variation", "D2e[t,t]=2*||t||_E^2"),
        ("dissipation_second_variation", "D2D[t,t]=||t||_X^2"),
        ("stretching_second_variation_bound", "abs(D2S)<=M*||t||_E^2"),
        ("tail_fourier_weight", "||t||_E^2<=||t||_X^2/K"),
        ("favorable_rank_one_term", "4*DS(v12)[t]^2/S^2<=0"),
        ("favorable_rank_one_dropped_as_complete_square", False),
        ("stretching_log_factor", -4),
        ("stretching_hessian_factor", 1),
        ("enstrophy_log_factor", -3),
        ("enstrophy_hessian_factor", 2),
        ("dissipation_log_factor", -3),
        ("dissipation_hessian_factor", 1),
        ("final_stretching_loss_factor", -8),
        ("final_enstrophy_factor", -3),
        ("final_dissipation_factor", -6),
        ("pre_tail_conversion_bound", "Q(t)>=6/D*||t||_X^2"),
        ("endpoint_combination", "C_lo=3/e_hi+8*M_hi/S_lo"),
        ("combined_coefficient_sign", "C_lo>0"),
        ("negative_tail_conversion", "C_lo*||t||_E^2<=C_lo*||t||_X^2/K^2"),
        ("tail_conversion_applied_only_after_combining", False),
        ("coercivity_formula", "6/D_hi+3/(e_hi*K^2)-8*M_hi/(S_lo*K^2)"),
    ),
)
def test_b174_rejects_every_factor_and_sign_mutation(field: str, forged: object) -> None:
    payload = _payload()
    payload["factors"][field] = forged
    with pytest.raises(ValidationError):
        B174TailCoercivityCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("dissipation_contribution", {"numerator": 999_999, "denominator": 555_489}),
        (
            "combined_e_coefficient_lower",
            {"numerator": -280_956_994_951_414, "denominator": 1_445_836_900_547},
        ),
        ("combined_e_coefficient_strictly_negative", False),
        (
            "combined_tail_contribution",
            {"numerator": -280_956_994_951_414, "denominator": 208_200_513_678_768},
        ),
        ("lower_bound", {"numerator": 11, "denominator": 25}),
        ("target", {"numerator": 10, "denominator": 25}),
        ("strict_margin", {"numerator": 1, "denominator": 100}),
        ("strict_target_proved", False),
    ),
)
def test_b174_rejects_arithmetic_ledger_mutations(field: str, forged: object) -> None:
    payload = _payload()
    payload["coercivity"][field] = forged
    with pytest.raises(ValidationError):
        B174TailCoercivityCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    "field",
    (
        "exact_restricted_residual_certified",
        "low_block_coercivity_certified",
        "low_collar_cross_bound_certified",
        "stationary_root_certified",
        "local_maximality_certified",
        "ward_multiplier_elimination_certified",
        "nse_regularity_proved",
        "clay_problem_solved",
        "b172_dependency_used",
    ),
)
def test_b174_rejects_false_proof_promotions(field: str) -> None:
    payload = _payload()
    payload["truth"][field] = True
    with pytest.raises(ValidationError):
        B174TailCoercivityCertificate.model_validate(payload, strict=True)


def test_b174_rejects_schema_digest_and_strict_type_mutations() -> None:
    mutations: tuple[PayloadMutation, ...] = (
        lambda payload: payload.update({"schema_version": "b174-v2"}),
        lambda payload: payload.update({"mathematical_sha256": "0" * 64}),
        lambda payload: payload.update({"stationary_root_proved": True}),
        lambda payload: payload["endpoints"].update({"cutoff": 12.0}),
        lambda payload: payload["truth"].update(
            {"analytic_pure_tail_coercivity_at_v12_certified": False}
        ),
        lambda payload: payload["truth"].update({"verdict": "GLOBAL_MAXIMUM"}),
    )
    for mutate in mutations:
        payload = _payload()
        mutate(payload)
        with pytest.raises(ValidationError):
            B174TailCoercivityCertificate.model_validate(payload, strict=True)


def test_b174_revalidates_forged_nested_model_instances() -> None:
    certificate = _load_certificate()
    forged_endpoints = certificate.endpoints.model_copy(update={"cutoff": 13})
    forged_certificate = certificate.model_copy(update={"endpoints": forged_endpoints})
    with pytest.raises(ValidationError):
        B174TailCoercivityCertificate.model_validate(forged_certificate, strict=True)


def test_b174_builder_rejects_mutated_dependency_bytes(tmp_path: Path) -> None:
    dependencies = canonical_dependency_paths()
    forged_certificate = tmp_path / "b168-forged.json"
    forged_certificate.write_bytes(dependencies.b168_certificate.read_bytes() + b"\n")
    forged_paths = B174DependencyPaths.model_validate(
        {
            **dependencies.model_dump(),
            "b168_certificate": forged_certificate,
        },
        strict=True,
    )
    with pytest.raises(ValidationError, match="source closure drifted"):
        build_b174_tail_coercivity(forged_paths)


@pytest.mark.parametrize(
    ("endpoint", "cutoff"),
    (
        (Fraction(0), 12),
        (Fraction(-1), 12),
        (Fraction(1), 0),
        (Fraction(1), -12),
    ),
)
def test_b174_helper_rejects_nonpositive_inputs(endpoint: Fraction, cutoff: int) -> None:
    with pytest.raises(ValueError):
        tail_coercivity_lower_bound(
            endpoint,
            Fraction(1),
            Fraction(1),
            Fraction(1),
            cutoff,
        )


def test_b174_helper_rejects_nonnegative_combined_coefficient() -> None:
    with pytest.raises(ValueError, match="combined E-norm coefficient"):
        tail_coercivity_lower_bound(
            Fraction(1),
            Fraction(1),
            Fraction(1),
            Fraction(1, 100),
            12,
        )
