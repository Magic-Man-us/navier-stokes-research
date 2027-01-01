from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import pressure_hessian_maximum_strain_discriminator as gate
from ns_persistence.certification import pressure_riccati_depletion_no_go as riccati

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-hessian-maximum-strain-discriminator.md"
RESEARCH = ROOT / "research/pressure-hessian-maximum-strain-discriminator.md"
DESIGN = ROOT / "research/pressure-hessian-maximum-strain-discriminator-python-design.md"
FINDINGS = ROOT / "research/pressure-hessian-maximum-strain-discriminator-python-findings.md"
EVIDENCE = ROOT / "research/runs/pressure-hessian-maximum-strain-discriminator"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-hessian-maximum-strain-discriminator.json"
SUMMARY = EVIDENCE / "pressure-hessian-maximum-strain-discriminator-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_hessian_maximum_strain_discriminator"


def test_source_certificates_and_summaries_are_authenticated_transitively() -> None:
    source = gate.build_pressure_hessian_maximum_strain_discriminator().source
    paths = set(gate.SOURCE_DEPENDENCY_PATHS)

    assert source.pressure_source_mathematical_sha256 == gate.PRESSURE_SOURCE_SHA256
    assert source.quartic_source_mathematical_sha256 == gate.QUARTIC_SOURCE_SHA256
    assert source.pressure_source_summary_required
    assert source.pressure_source_transitive_closure_required
    assert source.quartic_source_summary_required
    assert source.quartic_source_transitive_closure_required
    assert gate.PRESSURE_SOURCE_SUMMARY_PATH in paths
    assert gate.QUARTIC_SOURCE_SUMMARY_PATH in paths
    assert gate.PRESSURE_SOURCE_CERTIFICATE_PATH in paths
    assert gate.QUARTIC_SOURCE_CERTIFICATE_PATH in paths


def test_six_mode_source_is_exact_real_divergence_free_and_rank_three() -> None:
    field = gate._source_field()
    certificate = gate.build_pressure_hessian_maximum_strain_discriminator().pressure_closure

    assert len(field) == 6
    assert certificate.source_lattice_rank == 3
    assert certificate.determinant_witness == 1
    assert certificate.positive_source_modes == "(1,0,0);(0,1,0);(1,0,1)"
    assert certificate.positive_source_coefficients == "(0,-i,-i);(-i,0,-i);(-i,-i,i)"
    gate._validate_source_field(field)
    damaged = dict(field)
    damaged[(2, 0, 0)] = damaged.pop((1, 0, 0))
    with pytest.raises(ValueError, match="modes drifted"):
        gate._validate_source_field(damaged)


def test_scalar_derivative_is_exact_and_drops_directional_zero_modes() -> None:
    field: riccati.ScalarField = {
        (2, -3, 0): (Fraction(1, 2), Fraction(-1, 3)),
        (0, 1, 0): (Fraction(7), Fraction(5)),
    }

    assert gate._scalar_derivative(field, 0) == {(2, -3, 0): (Fraction(2, 3), Fraction(1))}


def test_true_pressure_closure_and_nonzero_structured_curl_reconstruct() -> None:
    field = gate._source_field()
    q_field = gate._q_field(riccati._gradient(field))
    hdev = gate._deviatoric_hessian_from_q(q_field)
    full_hessian = gate._matrix_add(hdev, gate._diagonal_matrix(q_field, Fraction(2, 3)))
    source = riccati._pressure_source(field)
    certificate = gate.build_pressure_hessian_maximum_strain_discriminator().pressure_closure

    assert source == gate._scalar_scale(q_field, Fraction(2))
    assert q_field.get((0, 0, 0), riccati.ZERO) == riccati.ZERO
    assert certificate.q_support_count == 12
    assert certificate.hdev_support_count == 12
    assert certificate.closure_residual_support_count == 0
    hdev_curl = gate._scalar_add(
        gate._scalar_derivative(gate._matrix_component(hdev, 0, 0), 2),
        gate._scalar_scale(
            gate._scalar_derivative(gate._matrix_component(hdev, 0, 2), 0), Fraction(-1)
        ),
    )
    full_curl = gate._scalar_add(
        gate._scalar_derivative(gate._matrix_component(full_hessian, 0, 0), 2),
        gate._scalar_scale(
            gate._scalar_derivative(gate._matrix_component(full_hessian, 0, 2), 0),
            Fraction(-1),
        ),
    )
    assert hdev_curl[(0, 0, 1)] == (Fraction(), Fraction(2, 3))
    assert full_curl == {}


def test_material_invariants_preserve_exact_pressure_and_viscous_terms() -> None:
    invariants = gate.build_pressure_hessian_maximum_strain_discriminator().material_invariants
    expected = (
        (invariants.q_origin, Fraction(-16)),
        (invariants.r_a_origin, Fraction(-24)),
        (invariants.pi_origin, Fraction(-56, 3)),
        (invariants.xi_origin, Fraction(-256, 3)),
        (invariants.euler_q_material_origin, Fraction(160, 3)),
        (invariants.euler_r_a_material_origin, Fraction(256, 3)),
        (invariants.euler_v_material_origin, Fraction(53_248)),
        (invariants.q_viscous_trace_origin, Fraction(44)),
        (invariants.r_a_viscous_trace_origin, Fraction(96)),
    )

    for observed, value in expected:
        assert observed.as_fraction() == value
    assert invariants.viscous_q_contraction == "-nu*trace(A*Delta(A))"
    assert invariants.viscous_r_a_contraction == "-nu*trace(A^2*Delta(A))"
    assert invariants.direct_q_residual_support_count == 0
    assert invariants.direct_r_a_residual_support_count == 0
    assert invariants.restricted_euler_residual_support_count == 0
    assert invariants.full_v_residual_support_count == 0


def test_maximum_strain_identity_is_cross_checked_coefficientwise() -> None:
    maximum = gate.build_pressure_hessian_maximum_strain_discriminator().maximum_strain
    expected = (
        (maximum.x_origin_global_maximum, Fraction(18)),
        (maximum.trace_s_cubed_origin, Fraction(66)),
        (maximum.strain_rotation_square_origin, Fraction(2)),
        (maximum.b_origin, Fraction(-68)),
        (maximum.pressure_alignment_origin, Fraction(-56, 3)),
        (maximum.euler_material_x_origin, Fraction(-148, 3)),
        (maximum.viscous_material_x_origin, Fraction(-54)),
    )

    for observed, value in expected:
        assert observed.as_fraction() == value
    assert maximum.direct_euler_residual_support_count == 0
    assert maximum.direct_viscous_residual_support_count == 0
    assert maximum.rotation_residual_support_count == 0
    assert maximum.exact_formula_residual_support_count == 0


def test_nilpotent_shear_is_an_exact_large_strain_guard() -> None:
    shear = gate.build_pressure_hessian_maximum_strain_discriminator().shear_guard

    assert shear.q.as_fraction() == 0
    assert shear.r_a.as_fraction() == 0
    assert shear.discriminant_v.as_fraction() == 0
    assert shear.x_maximum.as_fraction() == 1
    assert shear.b_at_maximum.as_fraction() == 0
    assert shear.pi_at_maximum.as_fraction() == 0
    assert shear.gradient_s_at_maximum_squared.as_fraction() == 0
    assert shear.laplacian_x_at_maximum.as_fraction() == -2
    assert shear.material_x_at_maximum_for_nu_one.as_fraction() == -2
    assert not shear.pressure_ratio_defined


def test_conditional_dini_osgood_statement_is_noncircular_and_analytic_only() -> None:
    certificate = gate.build_pressure_hessian_maximum_strain_discriminator()
    theorem = certificate.conditional_continuation
    truth = certificate.truth_boundary

    assert theorem.trajectory_interval == "u_is_smooth_on_its_maximal_interval_[0,T*)"
    assert "all_x_in_M(t)" in theorem.pressure_hypothesis
    assert "L1(0,T*)" in theorem.coefficient_hypothesis
    assert "external_to_Y_and_the_target_norm" in theorem.coefficient_hypothesis
    assert "integral_1^infinity_dy/Phi(y)=infinity" in theorem.phi_hypothesis
    assert theorem.named_continuation_norm == "L1_t_Linfinity_x_strain"
    assert theorem.continuation_conclusion_if_hypotheses_hold
    assert theorem.maximum_dini_lemma_analytic_only
    assert theorem.osgood_comparison_analytic_only
    assert theorem.continuation_criterion_analytic_only
    assert not theorem.maximum_point_pressure_hypothesis_proved
    assert not truth.dini_osgood_hypotheses_proved_for_navier_stokes
    assert not truth.actual_averaged_operator_defined
    assert not truth.tao_filter_passed
    assert not truth.named_continuation_norm_controlled_for_all_data
    assert not truth.continuation_proved
    assert not truth.clay_problem_solved


def test_models_fail_closed_on_extra_coerced_and_noncanonical_input() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        gate.ExactRational.model_validate({"numerator": 1, "denominator": 2, "unexpected": 3})
    with pytest.raises(ValidationError, match="valid integer"):
        gate.ExactRational.model_validate({"numerator": "1", "denominator": 2})
    with pytest.raises(ValidationError, match="must be reduced"):
        gate.ExactRational(numerator=2, denominator=4)
    with pytest.raises(ValidationError):
        gate.ExactRational.model_validate({"numerator": True, "denominator": 1})


def test_semantic_mutation_fails_even_with_recomputed_digest() -> None:
    certificate = gate.build_pressure_hessian_maximum_strain_discriminator()
    payload = certificate.model_dump()
    payload["pressure_closure"]["hdev_divergence"] = "partial_j(Hdev_ij)=0"
    mathematics = {name: payload[name] for name in gate.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        gate.PressureHessianMaximumStrainDiscriminator.model_validate(payload)

    payload = certificate.model_dump()
    payload["pressure_closure"]["q_zero_mode"]["numerator"] = 1
    mathematics = {name: payload[name] for name in gate.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="pressure closure reconstruction changed"):
        gate.PressureHessianMaximumStrainDiscriminator.model_validate(payload)

    payload = certificate.model_dump()
    payload["truth_boundary"]["tao_filter_passed"] = True
    with pytest.raises(ValidationError):
        gate.PressureHessianMaximumStrainDiscriminator.model_validate(payload)

    payload = certificate.model_dump()
    payload["source"]["pressure_source_mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="pressure Riccati source changed"):
        gate.PressureHessianMaximumStrainDiscriminator.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte() -> None:
    certificate = gate.build_pressure_hessian_maximum_strain_discriminator()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()


def test_summary_rebuilds_and_rejects_hash_and_order_mutation(tmp_path: Path) -> None:
    summary = gate.build_pressure_hessian_maximum_strain_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        gate.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert gate.verify_pressure_hessian_maximum_strain_evidence_summary(ROOT, SUMMARY) == summary

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = gate.PressureHessianMaximumStrainEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        gate.verify_pressure_hessian_maximum_strain_evidence_summary(ROOT, forged_path)

    payload = summary.model_dump()
    payload["artifacts"] = tuple(reversed(payload["artifacts"]))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        gate.PressureHessianMaximumStrainEvidenceSummary.model_validate(payload)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        *(Path(path) for path in gate.SOURCE_DEPENDENCY_PATHS),
        PROOF.relative_to(ROOT),
        RESEARCH.relative_to(ROOT),
        DESIGN.relative_to(ROOT),
        FINDINGS.relative_to(ROOT),
        EVIDENCE_README.relative_to(ROOT),
        Path("tests/test_pressure_hessian_maximum_strain_discriminator.py"),
    )
    for relative_path in relative_paths:
        destination = copied_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    copied_certificate = copied_root / CERTIFICATE.relative_to(ROOT)
    copied_summary = copied_root / SUMMARY.relative_to(ROOT)
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(copied_root / "src")
    environment["PYTHONDONTWRITEBYTECODE"] = "1"

    for command in (
        ("build", str(copied_certificate)),
        ("summary", str(copied_root), str(copied_summary)),
        ("verify", str(copied_root), str(copied_summary)),
    ):
        subprocess.run(
            [sys.executable, "-B", "-m", MODULE_NAME, *command],
            check=True,
            capture_output=True,
            text=True,
            env=environment,
        )

    assert copied_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert copied_summary.read_bytes() == SUMMARY.read_bytes()

    source_summary_path = copied_root / gate.PRESSURE_SOURCE_SUMMARY_PATH
    source_summary = json.loads(source_summary_path.read_text())
    source_summary["artifacts"][0]["sha256"] = "0" * 64
    source_summary_path.write_text(json.dumps(source_summary, indent=2) + "\n")
    failed_replay = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            MODULE_NAME,
            "verify",
            str(copied_root),
            str(copied_summary),
        ],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    assert failed_replay.returncode != 0
    assert "does not match repository bytes" in failed_replay.stderr


def test_documents_preserve_scope_and_evidence_boundaries() -> None:
    documents = tuple(
        path.read_text() for path in (PROOF, RESEARCH, DESIGN, FINDINGS, EVIDENCE_README)
    )
    for document in documents:
        assert "\t" not in document
    proof, research, design, findings, evidence = (
        " ".join(document.split()) for document in documents
    )

    assert "A_ij=partial_j u_i" in proof
    assert "Hdev is not row-curl-free" in proof
    assert "all spatial maximizers" in proof
    assert "external to" in proof
    assert "analytic-only" in proof
    assert "does not pass the Tao filter" in proof
    assert "nilpotent shear" in research
    assert "No averaged or Tao operator" in research
    assert "canonical artifact order" in design
    assert "scanner" in findings
    assert "machine prefilter" in evidence
