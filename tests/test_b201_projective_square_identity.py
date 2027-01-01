from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import projective_square_identity as b201

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/projective_square_identity.py"
PROOF = ROOT / "proofs/b201-projective-square-identity.md"
RESEARCH = ROOT / "research/b201-projective-square-identity.md"
EVIDENCE = ROOT / "research/runs/b201-projective-square-identity"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b201-certificate.json"
SUMMARY = EVIDENCE / "b201-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "84f44cef1168c9b30aca9a34588e9644b3c9feef600397a56a6095d613d3102c"


def _certificate() -> b201.B201ProjectiveSquareIdentityCertificate:
    return b201.build_b201_projective_square_identity()


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _mapping(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _sequence(payload: JsonObject, name: str) -> list[object]:
    value = payload[name]
    assert isinstance(value, list)
    return value


def _resign_mathematics(payload: JsonObject) -> None:
    mathematics = _mapping(payload, "mathematics")
    payload["mathematical_sha256"] = hashlib.sha256(
        JSON_OBJECT_ADAPTER.dump_json(mathematics)
    ).hexdigest()


def _validate_certificate(
    payload: JsonObject,
) -> b201.B201ProjectiveSquareIdentityCertificate:
    return b201.B201ProjectiveSquareIdentityCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_exact_pointwise_witness_reconstructs_both_square_identities() -> None:
    assert b201.exact_moment_witness() == (
        Fraction(2),
        Fraction(10),
        Fraction(34),
        Fraction(3),
        Fraction(21, 2),
        Fraction(17),
        Fraction(2, 3),
        Fraction(5, 2),
        Fraction(9, 10),
        Fraction(3, 5),
        Fraction(3),
        Fraction(9),
        Fraction(17, 20),
        Fraction(-3, 5),
        Fraction(17, 4),
        Fraction(25),
        Fraction(15, 4),
    )
    witness = _certificate().mathematics.pointwise

    assert witness.witness_phi_speed_squared.as_fraction() == Fraction(17, 4)
    assert witness.witness_alignment_quotient.as_fraction() == Fraction(15, 4)
    assert (
        witness.witness_enstrophy.as_fraction()
        * witness.witness_centered_action.as_fraction()
        / witness.witness_viscosity.as_fraction()
        == 2 * witness.witness_log_rate.as_fraction()
        + witness.witness_alignment_quotient.as_fraction()
    )


def test_self_contained_fisher_comparison_has_exact_constants_and_direction() -> None:
    certificate = _certificate()
    comparison = certificate.mathematics.fisher_comparison

    assert certificate.schema_version == "b201-projective-square-identity-v2"
    assert comparison.modewise_factor == 2
    assert comparison.final_factor == 4
    assert comparison.witness_two_d_centered_action.as_fraction() == Fraction(17)
    assert comparison.witness_four_e_x_centered_action.as_fraction() == Fraction(17)
    assert comparison.summed_bound == ("I_N<=2*inner(n,Ln)/E=2*D*A_c=4*E*x*A_c")
    assert comparison.pointwise_consequence == "I_N/x<=4*E*A_c"
    assert comparison.integrated_consequence == ("Fisher<=4*J_so_finite_J_implies_finite_Fisher")
    assert certificate.mathematics.continuation.relation_to_fisher.startswith(
        "self_contained_I_N/x<=4E*A_c"
    )


def test_abstract_two_shell_path_exactly_saturates_geometric_toll() -> None:
    assert b201.exact_abstract_sharpness_values() == (
        Fraction(1, 4),
        Fraction(5, 6),
        Fraction(7, 4),
        Fraction(7, 2),
        Fraction(6),
        Fraction(1, 2),
        Fraction(1, 2),
        Fraction(2),
        Fraction(),
    )
    saturator = _certificate().mathematics.abstract_sharpness

    assert saturator.x_end.as_fraction() == 2 * saturator.x_start.as_fraction()
    assert (
        saturator.variance_action_over_log_q.as_fraction()
        + 1
        + saturator.projective_speed_over_log_q.as_fraction()
        == saturator.geometric_q_over_log_q.as_fraction()
    )
    assert saturator.alignment_defect.as_fraction() == 0
    assert not saturator.nse_trajectory


def test_exact_two_shell_shear_reconstructs_signed_cancellation() -> None:
    assert b201.exact_shear_values() == (
        Fraction(2),
        Fraction(10),
        Fraction(34),
        Fraction(5, 2),
        Fraction(9, 10),
    )
    shear = _certificate().mathematics.shear_no_go

    assert shear.centered_action.as_fraction() == 0
    assert shear.speed_over_viscosity_squared.as_fraction() == Fraction(9, 4)
    assert shear.projective_density_over_viscosity.as_fraction() > 0
    assert shear.variance_density_over_viscosity.as_fraction() > 0
    assert (
        shear.projective_density_over_viscosity.as_fraction()
        + shear.log_rate_over_viscosity.as_fraction()
        + shear.variance_density_over_viscosity.as_fraction()
        == shear.differential_identity_sum.as_fraction()
        == 0
    )


def test_integrated_toll_continuation_scaling_and_truth_scope() -> None:
    mathematics = _certificate().mathematics

    assert mathematics.integrated.completed_square == "J=2*log(x_b/x_a)+R_with_R>=0"
    assert mathematics.integrated.upward_toll == "x_b=q*x_a_q>1_implies_J>=2*log(q)"
    assert mathematics.continuation.total_action_bound_proved is False
    assert mathematics.normalization_scaling.arbitrary_real_fixed_torus_replication_claimed is False
    assert mathematics.residual_gap.geometric_gap_excluded
    assert not mathematics.residual_gap.nse_gap_resolved
    assert mathematics.truth.exact_two_log_upward_toll_certified
    assert mathematics.truth.conditional_centered_action_continuation_certified
    assert not mathematics.truth.stronger_than_two_nse_toll_certified
    assert not mathematics.truth.total_centered_action_bound_certified
    assert not mathematics.truth.all_data_global_regularity_certified
    assert not mathematics.truth.clay_problem_solved
    assert not mathematics.truth.literature_novelty_claimed


def test_resigned_mathematical_and_truth_mutations_are_rejected() -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    pointwise = _mapping(mathematics, "pointwise")
    _mapping(pointwise, "witness_alignment_norm")["numerator"] = 24
    _resign_mathematics(payload)
    with pytest.raises(ValidationError, match="pointwise witness drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    fisher = _mapping(mathematics, "fisher_comparison")
    _mapping(fisher, "witness_four_e_x_centered_action")["numerator"] = 16
    _resign_mathematics(payload)
    with pytest.raises(ValidationError, match="Fisher comparison constants drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    sharpness = _mapping(mathematics, "abstract_sharpness")
    _mapping(sharpness, "x_end")["numerator"] = 5
    _resign_mathematics(payload)
    with pytest.raises(ValidationError, match="abstract sharpness ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    shear = _mapping(mathematics, "shear_no_go")
    _mapping(shear, "initial_v")["denominator"] = 11
    _resign_mathematics(payload)
    with pytest.raises(ValidationError, match="exact shear ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    _mapping(mathematics, "abstract_sharpness")["nse_trajectory"] = True
    _resign_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "mathematics",
        "abstract_sharpness",
        "nse_trajectory",
    )

    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    _mapping(mathematics, "truth")["total_centered_action_bound_certified"] = True
    _resign_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "mathematics",
        "truth",
        "total_centered_action_bound_certified",
    )


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b201.build_b201_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b201.verify_b201_summary(ROOT, SUMMARY) == summary


def test_fresh_module_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.projective_square_identity",
            "build",
            str(certificate.relative_to(standalone)),
        ),
        cwd=standalone,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.projective_square_identity",
            "summary",
            ".",
            str(summary.relative_to(standalone)),
        ),
        cwd=standalone,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()


def test_summary_verifies_in_root_containing_only_b201_artifacts(tmp_path: Path) -> None:
    standalone = tmp_path / "b201-only"
    for _, relative_path in b201.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    summary = standalone / SUMMARY.relative_to(ROOT)
    shutil.copy2(SUMMARY, summary)

    assert not (
        standalone / "src/ns_persistence/certification/spectral_fisher_action_continuation.py"
    ).exists()
    assert not (
        standalone / "src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py"
    ).exists()
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.projective_square_identity",
            "verify",
            ".",
            str(summary.relative_to(standalone)),
        ),
        cwd=standalone,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )


def test_summary_rejects_artifact_path_and_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b201.verify_b201_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b201.verify_b201_summary(ROOT, forged)


def test_proof_and_research_preserve_scope_and_next_gate() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "J=2\\log(x_b/x_a)+R" in proof
    assert "J\\ge 2\\log q" in proof
    assert "I_N\\le\\frac{2(n,Ln)}E" in proof
    assert "\\frac{I_N}{x}\\le4E\\mathcal A_c" in proof
    assert "\\operatorname{Fisher}[a,b]\\le4J[a,b]" in proof
    assert "globally smooth periodic Navier--Stokes shear" in proof
    assert "is not a Navier--Stokes trajectory" in proof
    assert "finite centered action is a conditional hypothesis" in research
    assert "does not bound total centered action" in research
    assert "No all-data global regularity, Clay solution, or novelty claim" in research
    assert "R[a,b]\\ge\\delta\\log(x_b/x_a)" in research
    assert "B198" not in proof + research
    assert "B199" not in proof + research
