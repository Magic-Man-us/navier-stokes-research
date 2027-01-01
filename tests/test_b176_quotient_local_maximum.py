from __future__ import annotations

import copy
import hashlib
import shutil
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_quotient_local_maximum import (
    EXPECTED_DEPENDENCIES,
    EXTENDED_RADIUS,
    K3_TARGET,
    ORIGINAL_RADIUS,
    PROMOTED_ARTIFACT_PATHS,
    QUADRATIC_DROP,
    ROOT_COERCIVITY,
    SEALED_B175_COMMIT,
    SEALED_B175_TAG,
    SLICE_RADIUS,
    UNIFORM_SLICE_COERCIVITY,
    UNIFORM_SLICE_FLOOR,
    WARD_SIGMA_GAP,
    B176EvidenceSummary,
    B176QuotientLocalMaximumCertificate,
    build_b176_quotient_local_maximum,
    build_b176_summary,
    dependency_artifacts,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIRECTORY = ROOT / "research/runs/b176-quotient-local-maximum"
CERTIFICATE_PATH = EVIDENCE_DIRECTORY / "b176-quotient-local-maximum.json"
SUMMARY_PATH = EVIDENCE_DIRECTORY / "b176-summary.json"
PROOF_PATH = ROOT / "proofs/b176-quotient-local-maximum.md"
README_PATH = EVIDENCE_DIRECTORY / "README.md"

EXPECTED_CERTIFICATE_SHA256 = "6c517cdb948643a3b1037ea0b312bf11232e8d23a79cc1b8f5e2c1cc2fd3e73d"
EXPECTED_SUMMARY_SHA256 = "33035440a9e698129d3710482c875bc6a0b455b22b672991b69236d5565ca97c"
EXPECTED_MATHEMATICAL_SHA256 = "35730506a9e50882ccad71a1efc66350752754ce616640575fa6ae07b58521ac"
EXPECTED_ARTIFACT_HASHES = {
    "src/ns_persistence/certification/stationary_quotient_local_maximum.py": (
        "052195b7b6c6b693062cf49b865431a0bbadac4836e037a573df1e3cb059cf81"
    ),
    "proofs/b176-quotient-local-maximum.md": (
        "44080c2c00511ae587d0e9e1e81da6b80cc98193845dcc8fed564dab24162a47"
    ),
    "research/runs/b176-quotient-local-maximum/README.md": (
        "278e571f2fbf5119118fa120049f9832b2bc58cceff7279d8d64411ace84a09b"
    ),
    "research/runs/b176-quotient-local-maximum/b176-quotient-local-maximum.json": (
        "6c517cdb948643a3b1037ea0b312bf11232e8d23a79cc1b8f5e2c1cc2fd3e73d"
    ),
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B176QuotientLocalMaximumCertificate:
    assert _sha256(CERTIFICATE_PATH) == EXPECTED_CERTIFICATE_SHA256
    certificate = B176QuotientLocalMaximumCertificate.model_validate_json(
        CERTIFICATE_PATH.read_text(), strict=True
    )
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return certificate


def _summary() -> B176EvidenceSummary:
    assert _sha256(SUMMARY_PATH) == EXPECTED_SUMMARY_SHA256
    summary = B176EvidenceSummary.model_validate_json(SUMMARY_PATH.read_text(), strict=True)
    assert {row.path: row.sha256 for row in summary.artifacts} == EXPECTED_ARTIFACT_HASHES
    return summary


def _mutation(
    mutate: Callable[[dict[str, Any]], None],
) -> dict[str, Any]:
    payload = copy.deepcopy(_certificate().model_dump())
    mutate(payload)
    return payload


def _copy_dependencies(target: Path) -> None:
    for _, relative_path, _ in EXPECTED_DEPENDENCIES:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def test_b176_exact_radius_and_taylor_arithmetic() -> None:
    assert ORIGINAL_RADIUS == Fraction(1917, 10**12)
    assert SLICE_RADIUS == Fraction(1, 10**12)
    assert EXTENDED_RADIUS == Fraction(959, 500_000_000_000)
    assert ORIGINAL_RADIUS + SLICE_RADIUS == EXTENDED_RADIUS
    assert ROOT_COERCIVITY - K3_TARGET * SLICE_RADIUS == UNIFORM_SLICE_COERCIVITY
    assert UNIFORM_SLICE_COERCIVITY == Fraction(83_318_293, 10**9)
    assert UNIFORM_SLICE_COERCIVITY > UNIFORM_SLICE_FLOOR == Fraction(1, 13)
    assert UNIFORM_SLICE_FLOOR / 2 >= QUADRATIC_DROP == Fraction(1, 26)


def test_b176_certificate_rebuilds_from_sealed_b175() -> None:
    certificate = _certificate()
    rebuilt = build_b176_quotient_local_maximum(ROOT)
    assert rebuilt == certificate
    assert rebuilt.model_dump_json(indent=2) + "\n" == CERTIFICATE_PATH.read_text()


def test_b176_summary_rebuilds_and_locks_independent_artifact_map() -> None:
    summary = _summary()
    rebuilt = build_b176_summary(ROOT, CERTIFICATE_PATH)
    assert rebuilt == summary
    assert rebuilt.model_dump_json(indent=2) + "\n" == SUMMARY_PATH.read_text()
    assert tuple(EXPECTED_ARTIFACT_HASHES) == PROMOTED_ARTIFACT_PATHS
    for relative_path, expected_hash in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_hash
    assert summary.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256


def test_b176_locks_the_sealed_b175_commit_tag_and_exact_dependencies() -> None:
    certificate = _certificate()
    assert certificate.source.sealed_b175_commit == SEALED_B175_COMMIT
    assert certificate.source.sealed_b175_tag == SEALED_B175_TAG
    assert (
        tuple((row.role, row.path, row.sha256) for row in certificate.source.dependencies)
        == EXPECTED_DEPENDENCIES
    )
    assert (
        tuple((row.role, row.path, row.sha256) for row in dependency_artifacts(ROOT))
        == EXPECTED_DEPENDENCIES
    )


def test_b176_dependency_replay_fails_closed_on_missing_or_changed_bytes(tmp_path: Path) -> None:
    _copy_dependencies(tmp_path)
    missing_path = tmp_path / EXPECTED_DEPENDENCIES[0][1]
    missing_path.unlink()
    with pytest.raises(FileNotFoundError):
        dependency_artifacts(tmp_path)

    _copy_dependencies(tmp_path)
    changed_path = tmp_path / EXPECTED_DEPENDENCIES[1][1]
    changed_path.write_bytes(changed_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        dependency_artifacts(tmp_path)


@pytest.mark.parametrize(
    "role",
    ["extended_d3_center_source", "extended_d3_interval_source"],
)
def test_b176_extended_d3_helper_drift_fails_closed(tmp_path: Path, role: str) -> None:
    _copy_dependencies(tmp_path)
    relative_path = next(
        path for observed_role, path, _ in EXPECTED_DEPENDENCIES if observed_role == role
    )
    changed_path = tmp_path / relative_path
    changed_path.write_bytes(changed_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        dependency_artifacts(tmp_path)


def test_b176_slice_uses_only_finite_observable_analyticity_on_h2() -> None:
    certificate = _certificate()
    slice_ledger = certificate.slice
    assert slice_ledger.b_is_finite_fourier_observable
    assert slice_ledger.finite_observable_slice_map_analytic
    assert not slice_ledger.full_translation_action_c1_on_h2
    assert slice_ledger.normalized_representative_continuous_in_h2
    assert not slice_ledger.h3_neighborhood_required
    assert not slice_ledger.h4_neighborhood_required
    assert slice_ledger.quotient_projection_open


def test_b176_imports_full_criticality_coercivity_ward_and_h3_gates() -> None:
    gates = _certificate().b175_gates
    assert gates.root_exists
    assert gates.full_stationarity == "DlogTheta(w)=0_in_X*"
    assert not gates.restricted_only_stationarity_used
    assert gates.root_coercivity.as_fraction() == ROOT_COERCIVITY
    assert gates.fixed_slice_local_coercivity
    assert gates.ward_sigma_lower.as_fraction() == WARD_SIGMA_GAP > 0
    assert gates.ward_matrix_invertible
    assert gates.root_in_h3
    assert gates.translation_tangents_in_x


def test_b176_kernel_and_truth_boundary_are_exactly_narrow() -> None:
    certificate = _certificate()
    assert certificate.hessian_kernel.hessian_kernel == "ker(D2logTheta(w))=G_w"
    assert certificate.hessian_kernel.quotient_hessian_strictly_negative
    assert not certificate.hessian_kernel.h4_used
    assert certificate.quotient.log_theta_quotient_local_strict_maximum
    assert certificate.quotient.theta_quotient_local_strict_maximum
    assert certificate.truth.exact_stationary_shape_exists
    assert certificate.truth.quotient_local_strict_maximum_certified
    assert certificate.truth.hessian_kernel_is_exact_gauge_tangent
    assert not certificate.truth.global_maximality_certified
    assert not certificate.truth.sharp_constant_certified
    assert not certificate.truth.navier_stokes_stationary_solution_certified
    assert not certificate.truth.navier_stokes_trajectory_theorem_proved
    assert not certificate.truth.nse_regularity_proved
    assert not certificate.truth.clay_problem_solved


@pytest.mark.parametrize(
    "mutate",
    [
        lambda row: row["slice"].__setitem__("full_translation_action_c1_on_h2", True),
        lambda row: row["slice"].__setitem__("b_is_finite_fourier_observable", False),
        lambda row: row["slice"].__setitem__("b_map", "arbitrary_H2_coordinate_map"),
        lambda row: row["b175_gates"].__setitem__(
            "full_stationarity", "restricted_stationarity_only"
        ),
        lambda row: row["b175_gates"].__setitem__("restricted_only_stationarity_used", True),
        lambda row: row["b175_gates"].__setitem__("ward_matrix_invertible", False),
        lambda row: row["b175_gates"]["ward_sigma_lower"].__setitem__("numerator", 0),
        lambda row: row["b175_gates"].__setitem__("root_in_h3", False),
        lambda row: row["hessian_kernel"].__setitem__(
            "regularity_used", "w_in_H2_is_enough_for_a_C1_H2_translation_orbit"
        ),
        lambda row: row["truth"].__setitem__("global_maximality_certified", True),
        lambda row: row["truth"].__setitem__("clay_problem_solved", True),
    ],
)
def test_b176_rejects_false_theorem_promotions(
    mutate: Callable[[dict[str, Any]], None],
) -> None:
    with pytest.raises(ValidationError):
        B176QuotientLocalMaximumCertificate.model_validate(_mutation(mutate), strict=True)


def test_b176_rejects_taylor_radius_or_digest_mutations() -> None:
    def change_radius(row: dict[str, Any]) -> None:
        row["taylor"]["extended_radius"]["numerator"] += 1

    def change_k3(row: dict[str, Any]) -> None:
        row["taylor"]["k3"]["upper"]["numerator"] += 1

    def change_digest(row: dict[str, Any]) -> None:
        row["mathematical_sha256"] = "0" * 64

    for mutate in (change_radius, change_k3, change_digest):
        with pytest.raises(ValidationError):
            B176QuotientLocalMaximumCertificate.model_validate(_mutation(mutate), strict=True)


def test_b176_rejects_unknown_or_nested_forged_fields() -> None:
    top_level = _mutation(lambda row: row.__setitem__("global_maximum", True))
    nested = _mutation(lambda row: row["truth"].__setitem__("proof_complete", True))
    with pytest.raises(ValidationError):
        B176QuotientLocalMaximumCertificate.model_validate(top_level, strict=True)
    with pytest.raises(ValidationError):
        B176QuotientLocalMaximumCertificate.model_validate(nested, strict=True)


def test_b176_summary_rejects_missing_or_unknown_artifact_rows() -> None:
    missing = copy.deepcopy(_summary().model_dump())
    missing["artifacts"] = missing["artifacts"][:-1]
    with pytest.raises(ValidationError, match="artifact set drifted"):
        B176EvidenceSummary.model_validate(missing, strict=True)

    unknown = copy.deepcopy(_summary().model_dump())
    unknown["artifacts"] += ({"path": "untracked-proof.json", "sha256": "0" * 64},)
    with pytest.raises(ValidationError, match="artifact set drifted"):
        B176EvidenceSummary.model_validate(unknown, strict=True)


def test_b176_summary_digest_map_is_not_self_authorizing() -> None:
    payload = copy.deepcopy(_summary().model_dump())
    payload["artifacts"][0]["sha256"] = "0" * 64
    parsed = B176EvidenceSummary.model_validate(payload, strict=True)
    assert {row.path: row.sha256 for row in parsed.artifacts} != EXPECTED_ARTIFACT_HASHES


def test_b176_proof_and_replay_readme_preserve_the_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    readme = README_PATH.read_text()
    assert "jointly strongly continuous on `H2`" in proof
    assert "not `C1` as a map into `H2`" in proof
    assert "four fixed unit-mode `X`-coordinate" in proof
    assert "`Df(w)=0 in X*`" in proof
    assert "strict local maximum of both\n`log Theta` and `Theta` on `Omega+/G`" in proof
    assert "It proves no global maximum" in proof
    assert "or Clay claim" in proof
    assert "cmp /tmp/b176-quotient-local-maximum.json" in readme
    assert "cmp /tmp/b176-summary.json" in readme
    assert "PYTHONDONTWRITEBYTECODE=1" in readme
    assert "does not claim a global" in readme
