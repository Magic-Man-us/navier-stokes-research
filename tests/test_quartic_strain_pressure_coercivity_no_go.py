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

from ns_persistence.certification import quartic_strain_pressure_coercivity_no_go as quartic

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/quartic-strain-pressure-coercivity-no-go.md"
RESEARCH = ROOT / "research/quartic-strain-pressure-coercivity-no-go.md"
EVIDENCE = ROOT / "research/runs/quartic-strain-pressure-coercivity-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "quartic-strain-pressure-coercivity-no-go.json"
SUMMARY = EVIDENCE / "quartic-strain-pressure-coercivity-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.quartic_strain_pressure_coercivity_no_go"


def test_exact_field_is_real_divergence_free_pair_connected_and_rank_three() -> None:
    certificate = quartic.build_quartic_strain_pressure_coercivity_no_go()

    assert certificate.support.smooth_trigonometric_polynomial
    assert certificate.support.real
    assert certificate.support.mean_zero
    assert certificate.support.divergence_free
    assert certificate.support.conjugate_pair_interaction_graph_connected
    assert certificate.support.lattice_rank == 3
    assert certificate.support.determinant_witness == 1
    assert certificate.support.positive_mode_count == 5
    assert certificate.support.signed_mode_count == 10
    assert certificate.support.shared_mode == (1, 0, 0)
    assert certificate.support.first_triad == ((1, 0, 0), (0, 1, 0), (-1, -1, 0))
    assert certificate.support.second_triad == ((1, 0, 0), (0, 0, 1), (-1, 0, -1))
    assert certificate.support.first_projected_euler_interaction.endswith("(0,0,-2i)")
    assert certificate.support.second_projected_euler_interaction.endswith("(0,-2i,0)")


def test_pressure_hessian_route_reconstructs_exact_quartic_identity() -> None:
    identity = quartic.build_quartic_strain_pressure_coercivity_no_go().identity

    assert identity.n4_over_volume.as_fraction() == Fraction(2038, 15)
    assert identity.d4_over_volume.as_fraction() == Fraction(774)
    assert identity.pressure_source_zero_mode.as_fraction() == 0
    assert identity.pressure_hessian_trace_maximum.as_fraction() == 0
    assert identity.diffusion_nonnegative
    assert identity.exact_f4_identity_certified
    assert identity.n4_scope.endswith("not_the_pressure_contribution_alone")


def test_independent_euler_and_laplacian_routes_match_pressure_identity() -> None:
    identity = quartic.build_quartic_strain_pressure_coercivity_no_go().identity

    assert identity.direct_euler_f4_derivative_over_volume.as_fraction() == Fraction(2038, 15)
    assert identity.direct_laplacian_f4_derivative_over_volume.as_fraction() == Fraction(-774)
    assert identity.euler_route_matches_pressure_route
    assert identity.laplacian_route_matches_diffusion_route


def test_parity_and_amplitude_scaling_are_exact() -> None:
    scaling = quartic.build_quartic_strain_pressure_coercivity_no_go().scaling

    assert scaling.negated_n4_over_volume.as_fraction() == Fraction(-2038, 15)
    assert scaling.negated_d4_over_volume.as_fraction() == Fraction(774)
    assert scaling.doubled_n4_over_volume.as_fraction() == 32 * Fraction(2038, 15)
    assert scaling.doubled_d4_over_volume.as_fraction() == 16 * Fraction(774)
    assert scaling.n4_is_odd
    assert scaling.d4_is_even
    assert scaling.n4_amplitude_degree == 5
    assert scaling.d4_amplitude_degree == 4


@pytest.mark.parametrize(
    ("coefficient", "viscosity"),
    (
        (Fraction(), Fraction(1)),
        (Fraction(7, 5), Fraction(3, 11)),
        (Fraction(10**6), Fraction(1, 100)),
    ),
)
def test_exact_amplitude_violates_every_finite_coercivity_coefficient(
    coefficient: Fraction,
    viscosity: Fraction,
) -> None:
    amplitude = quartic.exact_violating_amplitude(coefficient, viscosity)
    n4, d4 = quartic.exact_scaled_quartic_values(amplitude)

    assert amplitude > coefficient * viscosity * Fraction(5805, 1019)
    assert n4 > coefficient * viscosity * d4


def test_initial_f4_growth_threshold_is_exact() -> None:
    viscosity = Fraction(1, 100)
    threshold = viscosity * Fraction(5805, 1019)
    amplitude = threshold + 1
    n4, d4 = quartic.exact_scaled_quartic_values(amplitude)

    assert n4 - viscosity * d4 > 0
    assert quartic.exact_f4_growth_rate_over_volume(amplitude, viscosity) == n4 - viscosity * d4
    no_go = quartic.build_quartic_strain_pressure_coercivity_no_go().no_go
    assert "local_smooth_NS_solution_u_a_with_u_a(0)=a*v" in no_go.initial_growth_statement


@pytest.mark.parametrize(
    ("coefficient", "viscosity", "message"),
    (
        (Fraction(-1), Fraction(1), "coefficient must be nonnegative"),
        (Fraction(), Fraction(), "viscosity must be positive"),
    ),
)
def test_violating_amplitude_rejects_values_outside_the_theorem_domain(
    coefficient: Fraction,
    viscosity: Fraction,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        quartic.exact_violating_amplitude(coefficient, viscosity)


def test_certificate_rebuilds_byte_for_byte_and_rejects_resigned_forgery() -> None:
    certificate = quartic.build_quartic_strain_pressure_coercivity_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    payload = certificate.model_dump()
    payload["identity"]["n4_over_volume"]["numerator"] = 1
    forged_mathematics = {name: payload[name] for name in quartic.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(forged_mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="quartic identity values drifted"):
        quartic.QuarticStrainPressureCoercivityNoGoCertificate.model_validate(payload)


def test_truth_boundary_rejects_broader_pressure_depletion_claim() -> None:
    certificate = quartic.build_quartic_strain_pressure_coercivity_no_go()
    payload = certificate.model_dump()
    payload["truth_boundary"]["all_pressure_hessian_depletion_refuted"] = True

    with pytest.raises(ValidationError):
        quartic.QuarticStrainPressureCoercivityNoGoCertificate.model_validate(payload)


def test_summary_rebuilds_byte_for_byte_and_locks_canonical_artifact_order() -> None:
    summary = quartic.build_quartic_strain_pressure_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        quartic.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert quartic.verify_quartic_strain_pressure_evidence_summary(ROOT, SUMMARY) == summary


def test_summary_verifier_rejects_artifact_hash_mutation(tmp_path: Path) -> None:
    payload = quartic.build_quartic_strain_pressure_evidence_summary(ROOT).model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = quartic.QuarticStrainPressureEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")

    with pytest.raises(ValueError, match="does not match repository bytes"):
        quartic.verify_quartic_strain_pressure_evidence_summary(ROOT, forged_path)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        Path("proofs/quartic-strain-pressure-coercivity-no-go.md"),
        Path("research/quartic-strain-pressure-coercivity-no-go.md"),
        Path("research/runs/quartic-strain-pressure-coercivity-no-go/README.md"),
        Path("tests/test_quartic_strain_pressure_coercivity_no_go.py"),
    )
    for relative_path in relative_paths:
        destination = copied_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    copied_certificate = copied_root / CERTIFICATE.relative_to(ROOT)
    copied_summary = copied_root / SUMMARY.relative_to(ROOT)
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(copied_root / "src")

    subprocess.run(
        [sys.executable, "-B", "-m", MODULE_NAME, "build", str(copied_certificate)],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            MODULE_NAME,
            "summary",
            str(copied_root),
            str(copied_summary),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )
    subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            MODULE_NAME,
            "verify",
            str(copied_root),
            str(copied_summary),
        ],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )

    assert copied_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert copied_summary.read_bytes() == SUMMARY.read_bytes()


def test_documents_preserve_the_scope_and_surviving_target() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    evidence = " ".join(EVIDENCE_README.read_text().split())

    assert "no Clay conclusion" in proof
    assert "trajectory-dependent signed pressure-alignment estimate" in proof
    assert "not the pressure contribution alone" in proof
    assert "u^{(a)}(0)=av" in proof
    assert "not a global regularity theorem" in research
    assert "full continuum convolution" in evidence
