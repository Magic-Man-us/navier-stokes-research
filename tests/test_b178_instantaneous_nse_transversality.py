from __future__ import annotations

import hashlib
import json
import shutil
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_restricted_residual import radial_support
from ns_persistence.certification.stationary_shape_nse_transversality import (
    A4_LATTICE_BOUND,
    A4_SQRT_BOUND,
    CENTER_X_NORM_BOUND,
    CENTRAL_SIGMA_LOWER,
    COMBINED_DRIFT_MULTIPLIER,
    EXPECTED_CENTER_X_NORM_SQUARED,
    EXPECTED_DEPENDENCIES,
    EXPECTED_MATRIX_COLUMNS,
    EXPECTED_Q32_SQUARED,
    EXPECTED_SEMANTIC_ROWS,
    FULL_MATRIX_DRIFT_MULTIPLIER,
    LINEAR_BLOCK_DRIFT_MULTIPLIER,
    NONLINEAR_DRIFT_MULTIPLIER,
    PROMOTED_ARTIFACT_PATHS,
    ROOT_RADIUS,
    TRANSVERSALITY_TARGET,
    B178DependencyPaths,
    B178EvidenceSummary,
    B178InstantaneousNSETransversalityCertificate,
    DirectVerifierResult,
    build_b178_instantaneous_nse_transversality,
    build_b178_summary,
    certified_transversality_gap,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/runs/b178-instantaneous-nse-transversality"
DIRECT_SOURCE = EVIDENCE / "b178-direct-transversality.py"
DIRECT_RESULT = EVIDENCE / "b178-direct-transversality.json"
CERTIFICATE = EVIDENCE / "b178-instantaneous-nse-transversality.json"
SUMMARY = EVIDENCE / "b178-summary.json"
PROOF = ROOT / "proofs/b178-instantaneous-nse-transversality.md"
README = EVIDENCE / "README.md"

EXPECTED_CERTIFICATE_SHA256 = "58ada4b35842a8cf92a4104e13fec9718be505008c57294cce8f3728c7d89f98"
EXPECTED_SUMMARY_SHA256 = "c68590abe86dd78f69a0f2b33f304d4f68bbade0e6e3c03b15e7efd2a49f748b"
EXPECTED_MATHEMATICAL_SHA256 = "137141e09387b4420ecf852e36bd12c11b14e08ab8a776b42da820d54e7ea22b"
EXPECTED_ARTIFACT_HASHES = {
    "src/ns_persistence/certification/stationary_shape_nse_transversality.py": (
        "ca1e779431acdd2fea3d79304d62962a775638e1e4a8f90b17afd39e472030e0"
    ),
    "proofs/b178-instantaneous-nse-transversality.md": (
        "960dd4371b7279742b22c756cc8dd3b565bc3cfbccffec376cb4f50d4a5da545"
    ),
    "research/runs/b178-instantaneous-nse-transversality/README.md": (
        "daedd585614f9b5cdd1d06908c054f50acca88cd6aca21010199a4ca646867fd"
    ),
    "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.py": (
        "f763c6f367ff2065d7d2be388f698740de5a53ca3fd65ef49dac1bec94835aad"
    ),
    "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json": (
        "1e1208737a5962b28ebc39a478f8c29b6ad437f0d7b675e39866092498656827"
    ),
    (
        "research/runs/b178-instantaneous-nse-transversality/"
        "b178-instantaneous-nse-transversality.json"
    ): ("58ada4b35842a8cf92a4104e13fec9718be505008c57294cce8f3728c7d89f98"),
}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B178InstantaneousNSETransversalityCertificate:
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    result = B178InstantaneousNSETransversalityCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )
    assert result.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return result


def _direct() -> DirectVerifierResult:
    assert (
        _sha256(DIRECT_RESULT)
        == EXPECTED_ARTIFACT_HASHES[
            "research/runs/b178-instantaneous-nse-transversality/b178-direct-transversality.json"
        ]
    )
    return DirectVerifierResult.model_validate_json(DIRECT_RESULT.read_text(), strict=True)


def _summary() -> B178EvidenceSummary:
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    result = B178EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    _assert_summary_artifact_hashes(result)
    return result


def _assert_summary_artifact_hashes(summary: B178EvidenceSummary) -> None:
    if {row.path: row.sha256 for row in summary.artifacts} != EXPECTED_ARTIFACT_HASHES:
        raise ValueError("the independently locked B178 artifact map drifted")


def _mutated_certificate(mutate: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(_certificate().model_dump_json())
    mutate(payload)
    return payload


def _mutated_direct(mutate: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    payload: dict[str, Any] = json.loads(_direct().model_dump_json())
    mutate(payload)
    return payload


def _copy_dependencies(target: Path) -> None:
    for _, relative_path, _ in EXPECTED_DEPENDENCIES:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def _promote_truth(field: str) -> Callable[[dict[str, Any]], None]:
    def mutate(row: dict[str, Any]) -> None:
        row["truth"][field] = True

    return mutate


def test_b178_direct_result_reparses_and_locks_rows() -> None:
    direct = _direct()
    assert direct.matrix_columns == EXPECTED_MATRIX_COLUMNS
    assert direct.normalization == "vtilde_hat=sqrt(V)*v32_hat=c/sqrt(Q32)"
    assert direct.raw_q_squared.as_fraction() == EXPECTED_Q32_SQUARED
    assert direct.normalized_x_norm_squared.as_fraction() == EXPECTED_CENTER_X_NORM_SQUARED
    assert tuple(row.precision_bits for row in direct.precisions) == (128, 160, 192)
    support = radial_support(32)
    for precision in direct.precisions:
        observed = tuple(
            (
                row.mode,
                row.component,
                row.basis,
                row.phase,
                row.rho32_representative_index,
                row.rho32_parameter_index,
                row.shell_squared,
                row.ordered_signed_pair_count,
            )
            for row in precision.rows
        )
        assert observed == EXPECTED_SEMANTIC_ROWS
        assert all(row.lower.as_fraction() > 0 for row in precision.ldl_pivots)
    for mode, component, _, _, representative, parameter, shell, _ in EXPECTED_SEMANTIC_ROWS:
        assert support[representative] == mode
        assert parameter == 4 * representative + component
        assert sum(value * value for value in mode) == shell


def test_b178_certificate_and_summary_rebuild_byte_identically() -> None:
    certificate = _certificate()
    rebuilt = build_b178_instantaneous_nse_transversality(
        B178DependencyPaths(root=ROOT, direct_result=DIRECT_RESULT)
    )
    assert rebuilt == certificate
    assert rebuilt.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    assert (
        tuple((row.role, row.path, row.sha256) for row in rebuilt.source.dependencies)
        == EXPECTED_DEPENDENCIES
    )

    summary = _summary()
    rebuilt_summary = build_b178_summary(
        ROOT, PROOF, README, DIRECT_SOURCE, DIRECT_RESULT, CERTIFICATE
    )
    assert rebuilt_summary == summary
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple(EXPECTED_ARTIFACT_HASHES) == PROMOTED_ARTIFACT_PATHS
    for relative_path, expected_hash in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_hash


def test_b178_dependency_replay_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependencies(tmp_path)
    (tmp_path / EXPECTED_DEPENDENCIES[0][1]).unlink()
    paths = B178DependencyPaths(
        root=tmp_path, direct_result=tmp_path / EXPECTED_DEPENDENCIES[-1][1]
    )
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        build_b178_instantaneous_nse_transversality(paths)

    _copy_dependencies(tmp_path)
    changed = tmp_path / EXPECTED_DEPENDENCIES[7][1]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        build_b178_instantaneous_nse_transversality(paths)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda row: row.__setitem__("normalization", "missing_sqrt_V"),
        lambda row: row["matrix_columns"].__setitem__(0, "-Nhat(vtilde_hat)"),
        lambda row: row["precisions"][2]["rows"][0].__setitem__("component", 1),
        lambda row: row["precisions"][2]["rows"][0].__setitem__("phase", "Im"),
        lambda row: row["precisions"][2]["rows"][0].__setitem__("rho32_parameter_index", 1),
        lambda row: row["precisions"][2]["rows"][0].__setitem__("ordered_signed_pair_count", 1),
        lambda row: row["precisions"][2]["rows"][0]["entries"][0]["lower"].__setitem__(
            "numerator",
            row["precisions"][2]["rows"][0]["entries"][0]["lower"]["numerator"] + 1,
        ),
        lambda row: row.__setitem__("gram_shift", "M^T*M-(1/25)*I6"),
        lambda row: row["precisions"][2]["ldl_pivots"][5]["lower"].__setitem__("numerator", -1),
        lambda row: row.__setitem__("direct_pair_formula", "wrong_cross_product"),
        lambda row: row.__setitem__("outer_leray_removed_only_after_transverse_pairing", False),
        lambda row: row.__setitem__("hermitian_row_factor", "2"),
        lambda row: row.__setitem__("extra_hermitian_factor_applied", True),
        lambda row: row.__setitem__("derivative_formula", "partial_j_hat=-i*k_j*c_k"),
        lambda row: row.__setitem__("laplacian_formula", "Lambda_hat=|k|*c_k"),
    ],
)
def test_b178_direct_normalization_row_gram_and_operator_mutations_fail_closed(
    mutate: Callable[[dict[str, Any]], None],
) -> None:
    with pytest.raises(ValidationError):
        DirectVerifierResult.model_validate_json(json.dumps(_mutated_direct(mutate)), strict=True)


def test_b178_lattice_drift_and_volume_arithmetic() -> None:
    certificate = _certificate()
    assert Fraction(89, 9) + 18 + Fraction(5, 24) == A4_LATTICE_BOUND == Fraction(2023, 72)
    assert A4_LATTICE_BOUND < A4_SQRT_BOUND**2
    assert EXPECTED_CENTER_X_NORM_SQUARED < CENTER_X_NORM_BOUND**2
    nonlinear = A4_SQRT_BOUND * (2 * CENTER_X_NORM_BOUND + ROOT_RADIUS)
    assert nonlinear < NONLINEAR_DRIFT_MULTIPLIER == 20
    assert LINEAR_BLOCK_DRIFT_MULTIPLIER**2 > 3
    assert NONLINEAR_DRIFT_MULTIPLIER + LINEAR_BLOCK_DRIFT_MULTIPLIER == 22
    assert COMBINED_DRIFT_MULTIPLIER == 22 < FULL_MATRIX_DRIFT_MULTIPLIER == 27
    assert certified_transversality_gap() == CENTRAL_SIGMA_LOWER - 27 * ROOT_RADIUS
    assert certified_transversality_gap() > TRANSVERSALITY_TARGET == Fraction(1, 26)
    assert certificate.formula.radius_transfer_identity == (
        "||sqrt(V)*(w_hat-v32_hat)||X_seq=||w-v32||X_physical<r0"
    )
    assert certificate.formula.selected_rows_are_ell2_seq_orthonormal_coordinates
    assert certificate.theorem.residual_sequence_identity == (
        "M_seq(wtilde_hat)*(a/sqrt(V),-alpha,c1,c2,c3,-nu)=sqrt(V)*R_hat"
    )
    assert certificate.theorem.final_parseval_conversion == (
        "||sqrt(V)*R_hat||ell2_seq=||R||L2_physical"
    )


@pytest.mark.parametrize(
    "mutate",
    [
        lambda row: row["formula"].__setitem__("volume", "V=1"),
        lambda row: row["formula"].__setitem__("sequence_x_norm", "physical_X"),
        lambda row: row["formula"].__setitem__("radius_transfer_identity", "missing_sqrt_V"),
        lambda row: row["formula"].__setitem__(
            "selected_rows_are_ell2_seq_orthonormal_coordinates", False
        ),
        lambda row: row["gram"]["shift"].__setitem__("denominator", 25),
        lambda row: row["drift"]["a4_upper"].__setitem__("numerator", 2024),
        lambda row: row["drift"].__setitem__("a4_below_49", False),
        lambda row: row["drift"]["center_x_norm_upper"].__setitem__("numerator", 182),
        lambda row: row["drift"]["root_distance"].__setitem__("numerator", 4),
        lambda row: row["drift"]["linear_multiplier_upper"].update(
            {"numerator": 3, "denominator": 2}
        ),
        lambda row: row["drift"]["combined_multiplier_upper"].__setitem__("numerator", 21),
        lambda row: row["drift"]["full_matrix_drift_target"].__setitem__("numerator", 26),
        lambda row: row["theorem"].__setitem__("scaled_coefficient_vector", "missing_a/sqrt(V)"),
        lambda row: row["theorem"].__setitem__("residual_sequence_identity", "physical_M_identity"),
        lambda row: row["theorem"].__setitem__("selected_rows_contract_ell2_seq", False),
        lambda row: row["source"].__setitem__("b175_root_radius_and_truth_reparsed", False),
    ],
)
def test_b178_volume_gram_and_drift_mutations_fail_closed(
    mutate: Callable[[dict[str, Any]], None],
) -> None:
    with pytest.raises(ValidationError):
        B178InstantaneousNSETransversalityCertificate.model_validate_json(
            json.dumps(_mutated_certificate(mutate)), strict=True
        )


def test_b178_truth_boundary_and_false_proof_mutations() -> None:
    truth = _certificate().truth
    assert truth.exact_instantaneous_nse_transversality_certified
    assert truth.amplitude_translation_tangency_excluded_at_b175_root
    false_fields = (
        "fixed_shape_trajectory_result_from_b177_reproved",
        "short_time_nse_trajectory_control_proved",
        "general_nse_trajectory_excluded",
        "blowup_proved",
        "nse_regularity_proved",
        "clay_problem_solved",
    )
    assert all(not getattr(truth, field) for field in false_fields)
    for field in false_fields:
        with pytest.raises(ValidationError):
            B178InstantaneousNSETransversalityCertificate.model_validate_json(
                json.dumps(_mutated_certificate(_promote_truth(field))),
                strict=True,
            )
    with pytest.raises(ValidationError):
        B178InstantaneousNSETransversalityCertificate.model_validate_json(
            json.dumps(
                _mutated_certificate(
                    lambda row: row["truth"].__setitem__(
                        "exact_instantaneous_nse_transversality_certified", False
                    )
                )
            ),
            strict=True,
        )


def test_b178_summary_missing_row_and_digest_mutations_fail_closed() -> None:
    missing: dict[str, Any] = json.loads(_summary().model_dump_json())
    missing["artifacts"].pop()
    with pytest.raises(ValidationError):
        B178EvidenceSummary.model_validate_json(json.dumps(missing), strict=True)
    changed: dict[str, Any] = json.loads(_summary().model_dump_json())
    changed["artifacts"][0]["sha256"] = "0" * 64
    parsed = B178EvidenceSummary.model_validate_json(json.dumps(changed), strict=True)
    with pytest.raises(ValueError, match="artifact map drifted"):
        _assert_summary_artifact_hashes(parsed)
