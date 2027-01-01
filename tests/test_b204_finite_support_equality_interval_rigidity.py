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

from ns_persistence.certification import finite_support_equality_interval_rigidity as b204

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py"
PROOF = ROOT / "proofs/b204-finite-support-equality-interval-rigidity.md"
RESEARCH = ROOT / "research/b204-finite-support-equality-interval-rigidity.md"
EVIDENCE = ROOT / "research/runs/b204-finite-support-equality-interval-rigidity"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b204-certificate.json"
SUMMARY = EVIDENCE / "b204-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "7e30039db9219e6f13eea8500f2fa1dbc1c9b0c7cba5a1010eb3f57808f98356"


def _certificate() -> b204.B204FiniteSupportEqualityIntervalRigidityCertificate:
    return b204.build_b204_finite_support_equality_interval_rigidity()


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
) -> b204.B204FiniteSupportEqualityIntervalRigidityCertificate:
    return b204.B204FiniteSupportEqualityIntervalRigidityCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_equality_reduction_and_reverse_heat_witness_are_exact() -> None:
    assert b204.exact_equality_algebra_witness() == (
        Fraction(1),
        Fraction(4),
        Fraction(4),
        Fraction(2),
        Fraction(3),
        Fraction(6),
        Fraction(36),
        Fraction(1, 2),
        Fraction(2),
        Fraction(3),
        Fraction(1),
        Fraction(12),
        Fraction(),
        Fraction(-1),
        Fraction(2),
        Fraction(-2),
        Fraction(1),
        Fraction(-2),
        Fraction(1),
        Fraction(6),
        Fraction(12),
        Fraction(12),
        Fraction(-2),
        Fraction(-3, 2),
        Fraction(),
    )
    witness = _certificate().mathematics.equality_algebra_witness

    assert witness.lambda_value.as_fraction() == (
        witness.enstrophy.as_fraction() / witness.kinetic_energy.as_fraction()
    )
    assert witness.x.as_fraction() == (
        witness.dissipation.as_fraction() / (2 * witness.enstrophy.as_fraction())
    )
    assert witness.alpha.as_fraction() == 2 * witness.viscosity.as_fraction() * (
        witness.x.as_fraction() - witness.lambda_value.as_fraction()
    )
    assert witness.energy_pairing_with_nonlinearity.as_fraction() == 0
    assert (
        witness.low_centered_multiplier.as_fraction(),
        witness.high_centered_multiplier.as_fraction(),
    ) == (
        2 * witness.viscosity.as_fraction() * witness.low_m_multiplier.as_fraction(),
        2 * witness.viscosity.as_fraction() * witness.high_m_multiplier.as_fraction(),
    )
    assert witness.gamma_prime_at_zero.as_fraction() == Fraction(-2)
    assert witness.low_mode_time_rate.as_fraction() == Fraction(-3, 2)
    assert witness.high_mode_time_rate.as_fraction() == 0


def test_forbidden_rate_witness_is_exact_and_strict() -> None:
    assert b204.exact_forbidden_rate_witness() == (
        Fraction(1),
        Fraction(4),
        Fraction(9),
        Fraction(8),
        Fraction(1),
        Fraction(3),
        Fraction(2),
        Fraction(5),
        Fraction(1, 2),
        Fraction(-6, 5),
    )
    witness = _certificate().mathematics.forbidden_rate_witness

    assert witness.maximum_input_pair_rate.as_fraction() < witness.forbidden_rate.as_fraction()
    assert witness.strict_rate_gap.as_fraction() == witness.minimum_shell.as_fraction() > 0
    assert witness.right_coefficient_multiplier.as_fraction() == Fraction(-6, 5) < 0
    assert witness.lowest_output_coefficient_is_nonzero
    assert witness.left_coefficient_is_zero


def test_full_convolution_identity_includes_absent_outputs_and_no_truncation() -> None:
    convolution = _certificate().mathematics.full_convolution

    assert convolution.ordered_bilinear_term == (
        "B_k(v_p,v_q)=P_k(v_p_cross_(i*kappa_q_cross_v_q))"
    )
    assert convolution.rate_identity.startswith("sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)=")
    assert "when_v_k=0" in convolution.absent_outputs
    assert convolution.no_galerkin_truncation


def test_rigidity_helicity_blocker_and_truth_boundary_are_narrow() -> None:
    mathematics = _certificate().mathematics
    rigidity = mathematics.finite_support_rigidity
    helicity = mathematics.infinite_support_helicity
    truth = mathematics.truth

    assert rigidity.forbidden_rate == "sigma_star=m+2M"
    assert "2M<m+2M" in rigidity.left_side_ceiling
    assert "(m-M)*a_M*v_k0" in rigidity.right_side_coefficient
    assert not rigidity.arbitrary_single_shell_fields_have_zero_nonlinearity
    assert helicity.shellwise_conclusion == (
        "there_is_a_real_constant_c_such_that_h_r=c*a_r_on_every_occupied_shell"
    )
    assert "no_maximal_shell" in helicity.blocker
    assert "high_high_to_low" in helicity.next_gate
    assert truth.finite_support_rigidity_certified
    assert truth.equality_forces_single_shell_plus_zero_nonlinearity
    assert not truth.arbitrary_single_shell_zero_nonlinearity_certified
    assert truth.infinite_support_shellwise_helicity_constraint_certified
    assert not truth.infinite_support_rigidity_certified
    assert not truth.uniform_residual_gap_certified
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("algebra", "equality algebra witness drifted"),
        ("rate", "forbidden-rate witness drifted"),
        ("convolution", "Input should be"),
        ("single_shell", "Input should be False"),
        ("infinite", "Input should be False"),
    ],
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "algebra":
        witness = _mapping(mathematics, "equality_algebra_witness")
        _mapping(witness, "high_shell_squared_norm")["numerator"] = 3
    elif mutation == "rate":
        witness = _mapping(mathematics, "forbidden_rate_witness")
        _mapping(witness, "maximum_input_pair_rate")["numerator"] = 7
    elif mutation == "convolution":
        convolution = _mapping(mathematics, "full_convolution")
        convolution["no_galerkin_truncation"] = False
    elif mutation == "single_shell":
        rigidity = _mapping(mathematics, "finite_support_rigidity")
        rigidity["arbitrary_single_shell_fields_have_zero_nonlinearity"] = True
    else:
        assert mutation == "infinite"
        truth = _mapping(mathematics, "truth")
        truth["infinite_support_rigidity_certified"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_is_strict_frozen_and_rejects_unreduced_rationals() -> None:
    certificate = _certificate()
    assert certificate.__class__.model_config["frozen"] is True
    assert certificate.__class__.model_config["strict"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b204.B204FiniteSupportEqualityIntervalRigidityCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        b204.ExactRational.model_validate({"numerator": 2, "denominator": 4}, strict=True)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b204.build_b204_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b204.verify_b204_summary(ROOT, SUMMARY) == summary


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
            "ns_persistence.certification.finite_support_equality_interval_rigidity",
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
            "ns_persistence.certification.finite_support_equality_interval_rigidity",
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


def test_summary_verifies_in_root_containing_only_b204_artifacts(tmp_path: Path) -> None:
    standalone = tmp_path / "b204-only"
    for _, relative_path in b204.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    summary = standalone / SUMMARY.relative_to(ROOT)
    shutil.copy2(SUMMARY, summary)

    assert not (
        standalone / "src/ns_persistence/certification/projective_square_identity.py"
    ).exists()
    assert not (
        standalone / "src/ns_persistence/certification/euler_invariant_residual_gap.py"
    ).exists()
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.finite_support_equality_interval_rigidity",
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
        b204.verify_b204_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b204.verify_b204_summary(ROOT, forged)


def test_proof_and_research_preserve_full_pde_scope_and_truth_boundary() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "u(t)=\\frac{A_0}{A(\\tau)}e^{\\nu L\\tau}v" in proof
    assert "including when `v_k=0`" in proof
    assert "\\sigma_*=m+2M" in proof
    assert "\\frac{2\\nu}{A_0}(m-M)a_Mv_{k_0}\\ne0" in proof
    assert "does not say that every single-shell field has zero nonlinearity" in proof
    assert "h_r=c a_r" in proof
    assert "no maximal shell" in research
    assert "high--high-to-low" in research
    assert "no uniform residual gap" in research
    assert "no continuation theorem" in research
    assert "no Clay result" in research
    assert "no literature-novelty claim" in research


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, SUMMARY)

    assert all(path.is_file() for path in expected)
