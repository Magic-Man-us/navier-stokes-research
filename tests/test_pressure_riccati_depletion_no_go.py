from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Literal

import pytest
from pydantic import ValidationError

from ns_persistence.certification import pressure_riccati_depletion_no_go as riccati

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-depletion-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-depletion-no-go.md"
BRIDGE = ROOT / "research/post-horizon-theorem-bridge.md"
CHARTER = ROOT / "research/clay-program-charter.md"
JOURNAL = ROOT / "research/journal.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-depletion-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-depletion-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-depletion-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_depletion_no_go"
type ExactFunctionName = Literal[
    "positive_values",
    "negative_values",
    "positive_amplitude",
    "negative_amplitude",
    "margin",
]
type ExpectedErrorMessage = str


def test_source_is_the_certified_connected_rank_three_continuum_field() -> None:
    source = riccati.build_pressure_riccati_depletion_no_go().source

    assert source.source_mathematical_sha256 == riccati.QUARTIC_WITNESS_MATHEMATICAL_SHA256
    assert source.smooth_trigonometric_polynomial
    assert source.real
    assert source.mean_zero
    assert source.divergence_free
    assert source.conjugate_pair_interaction_graph_connected
    assert source.lattice_rank == 3
    assert source.determinant_witness == 1


def test_exact_convolution_reconstructs_riccati_invariants_per_torus_volume() -> None:
    invariants = riccati.build_pressure_riccati_depletion_no_go().invariants

    assert invariants.normalization.endswith("volume_(2pi)^3")
    assert invariants.enstrophy.as_fraction() == 18
    assert invariants.palinstrophy.as_fraction() == 60
    assert invariants.stretching.as_fraction() == 4
    assert invariants.euler_stretching_derivative.as_fraction() == Fraction(536, 3)
    assert invariants.laplacian_stretching_derivative.as_fraction() == -16
    assert tuple(value.as_fraction() for value in invariants.euler_directional_terms) == (
        Fraction(168),
        Fraction(-472, 3),
        Fraction(168),
    )
    assert invariants.euler_enstrophy_derivative.as_fraction() == 4
    assert invariants.laplacian_enstrophy_derivative.as_fraction() == -60


def test_material_pressure_and_viscous_routes_match_directional_derivatives() -> None:
    invariants = riccati.build_pressure_riccati_depletion_no_go().invariants

    assert invariants.pressure_strain_square_term.as_fraction() == 168
    assert invariants.pressure_hessian_term.as_fraction() == Fraction(32, 3)
    assert (
        invariants.pressure_strain_square_term.as_fraction()
        + invariants.pressure_hessian_term.as_fraction()
        == invariants.euler_stretching_derivative.as_fraction()
    )
    assert tuple(value.as_fraction() for value in invariants.laplacian_directional_terms) == (
        Fraction(-8),
        Fraction(),
        Fraction(-8),
    )
    assert invariants.viscous_laplacian_vorticity_term.as_fraction() == -16
    assert invariants.viscous_laplacian_strain_term.as_fraction() == 0
    assert invariants.directional_and_material_routes_agree


def test_true_ns_riccati_identity_and_truth_boundary_are_explicit() -> None:
    certificate = riccati.build_pressure_riccati_depletion_no_go()

    assert certificate.identity.enstrophy_identity == "E_prime=R-nu*P"
    assert certificate.identity.riccati_identity.endswith("+nu*r*P/E]-r^2")
    assert certificate.identity.true_ns_material_identity_certified
    assert certificate.truth_boundary.true_three_dimensional_periodic_state
    assert not certificate.truth_boundary.trajectory_dependent_corrector_refuted
    assert not certificate.truth_boundary.time_integrated_depletion_refuted
    assert not certificate.truth_boundary.global_regularity_certified
    assert not certificate.truth_boundary.finite_time_blowup_certified
    assert not certificate.truth_boundary.clay_problem_solved


@pytest.mark.parametrize(
    ("amplitude", "viscosity"),
    (
        (Fraction(1), Fraction(1)),
        (Fraction(7, 5), Fraction(3, 11)),
        (Fraction(10**6), Fraction(1, 100)),
    ),
)
def test_positive_ray_formulas_are_exact(amplitude: Fraction, viscosity: Fraction) -> None:
    values = riccati.exact_positive_ray_values(amplitude, viscosity)

    assert values.r.as_fraction() == Fraction(2, 9) * amplitude
    assert values.r_squared.as_fraction() == Fraction(4, 81) * amplitude**2
    assert values.qcal_nu.as_fraction() == (
        Fraction(268, 27) * amplitude**2 - Fraction(4, 27) * viscosity * amplitude
    )
    assert values.qcal_over_r_squared.as_fraction() == 201 - 3 * viscosity / amplitude


@pytest.mark.parametrize(
    ("amplitude", "viscosity"),
    (
        (Fraction(1), Fraction(1)),
        (Fraction(9, 4), Fraction(5, 13)),
        (Fraction(10**5), Fraction(1, 100)),
    ),
)
def test_negative_ray_has_zero_r_positive_part_and_unbounded_qcal(
    amplitude: Fraction, viscosity: Fraction
) -> None:
    values = riccati.exact_negative_ray_values(amplitude, viscosity)

    assert values.r.as_fraction() == Fraction(-2, 9) * amplitude
    assert values.r_positive_part_squared.as_fraction() == 0
    assert values.qcal_nu.as_fraction() == (
        Fraction(268, 27) * amplitude**2 + Fraction(4, 27) * viscosity * amplitude
    )


@pytest.mark.parametrize(
    ("theta", "c0", "viscosity", "lambda1"),
    (
        (Fraction(-(10**6)), Fraction(), Fraction(1), Fraction(1)),
        (Fraction(), Fraction(7, 5), Fraction(3, 11), Fraction(2)),
        (Fraction(200), Fraction(10**6), Fraction(1, 100), Fraction(7, 3)),
        (Fraction(201) - Fraction(1, 10**9), Fraction(2), Fraction(5, 17), Fraction(1)),
    ),
)
def test_constructed_positive_amplitude_violates_every_theta_below_201(
    theta: Fraction,
    c0: Fraction,
    viscosity: Fraction,
    lambda1: Fraction,
) -> None:
    amplitude = riccati.exact_positive_violating_amplitude(theta, c0, viscosity, lambda1)

    assert riccati.exact_candidate_margin(amplitude, viscosity, theta, c0, lambda1) > 0


@pytest.mark.parametrize(
    ("theta", "c0", "viscosity", "lambda1"),
    (
        (Fraction(-(10**9)), Fraction(), Fraction(1), Fraction(1)),
        (Fraction(), Fraction(7, 5), Fraction(3, 11), Fraction(2)),
        (Fraction(10**30), Fraction(10**6), Fraction(1, 100), Fraction(7, 3)),
    ),
)
def test_constructed_negative_amplitude_violates_for_every_finite_theta(
    theta: Fraction,
    c0: Fraction,
    viscosity: Fraction,
    lambda1: Fraction,
) -> None:
    amplitude = riccati.exact_negative_violating_amplitude(c0, viscosity, lambda1)

    assert riccati.exact_candidate_margin(-amplitude, viscosity, theta, c0, lambda1) > 0


@pytest.mark.parametrize(
    ("function_name", "arguments", "message"),
    (
        ("positive_values", (Fraction(), Fraction(1)), "amplitude must be positive"),
        ("negative_values", (Fraction(-1), Fraction(1)), "amplitude must be positive"),
        ("positive_values", (Fraction(1), Fraction()), "viscosity must be positive"),
        (
            "positive_amplitude",
            (Fraction(201), Fraction(), Fraction(1), Fraction(1)),
            "theta must be less than 201",
        ),
        (
            "negative_amplitude",
            (Fraction(-1), Fraction(1), Fraction(1)),
            "C0 must be nonnegative",
        ),
        (
            "negative_amplitude",
            (Fraction(), Fraction(), Fraction(1)),
            "viscosity must be positive",
        ),
        (
            "negative_amplitude",
            (Fraction(), Fraction(1), Fraction()),
            "lambda1 must be positive",
        ),
        (
            "margin",
            (Fraction(), Fraction(1), Fraction(), Fraction(), Fraction(1)),
            "signed amplitude must be nonzero",
        ),
    ),
)
def test_public_exact_functions_reject_values_outside_their_domains(
    function_name: ExactFunctionName,
    arguments: tuple[Fraction, ...],
    message: ExpectedErrorMessage,
) -> None:
    with pytest.raises(ValueError, match=message):
        if function_name == "positive_values":
            riccati.exact_positive_ray_values(*arguments)
        elif function_name == "negative_values":
            riccati.exact_negative_ray_values(*arguments)
        elif function_name == "positive_amplitude":
            riccati.exact_positive_violating_amplitude(*arguments)
        elif function_name == "negative_amplitude":
            riccati.exact_negative_violating_amplitude(*arguments)
        else:
            riccati.exact_candidate_margin(*arguments)


def test_strict_models_reject_extra_fields_unreduced_values_and_broader_truth() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        riccati.ExactRational.model_validate({"numerator": 1, "denominator": 2, "unexpected": True})
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        riccati.ExactRational(numerator=2, denominator=4)

    payload = riccati.build_pressure_riccati_depletion_no_go().model_dump()
    payload["truth_boundary"]["global_regularity_certified"] = True
    with pytest.raises(ValidationError):
        riccati.PressureRiccatiDepletionNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte_and_rejects_resigned_forgery() -> None:
    certificate = riccati.build_pressure_riccati_depletion_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    payload = certificate.model_dump()
    payload["invariants"]["stretching"]["numerator"] = 5
    forged_mathematics = {name: payload[name] for name in riccati.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(forged_mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="pressure Riccati exact invariants drifted"):
        riccati.PressureRiccatiDepletionNoGoCertificate.model_validate(payload)


def test_summary_rebuilds_byte_for_byte_and_locks_canonical_artifact_order() -> None:
    summary = riccati.build_pressure_riccati_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        riccati.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert riccati.verify_pressure_riccati_evidence_summary(ROOT, SUMMARY) == summary


def test_summary_verifier_rejects_artifact_hash_mutation(tmp_path: Path) -> None:
    payload = riccati.build_pressure_riccati_evidence_summary(ROOT).model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = riccati.PressureRiccatiEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")

    with pytest.raises(ValueError, match="does not match repository bytes"):
        riccati.verify_pressure_riccati_evidence_summary(ROOT, forged_path)


def test_summary_model_rejects_noncanonical_artifact_order() -> None:
    payload = riccati.build_pressure_riccati_evidence_summary(ROOT).model_dump()
    artifacts = list(payload["artifacts"])
    artifacts[0], artifacts[1] = artifacts[1], artifacts[0]
    payload["artifacts"] = tuple(artifacts)

    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        riccati.PressureRiccatiEvidenceSummary.model_validate(payload)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        Path("proofs/pressure-riccati-depletion-no-go.md"),
        Path("research/pressure-riccati-depletion-no-go.md"),
        Path("research/runs/pressure-riccati-depletion-no-go/README.md"),
        Path("tests/test_pressure_riccati_depletion_no_go.py"),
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


def test_documents_preserve_scope_falsifier_and_surviving_target() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    bridge = " ".join(BRIDGE.read_text().split())
    charter = " ".join(CHARTER.read_text().split())
    journal = " ".join(JOURNAL.read_text().split())
    evidence = " ".join(EVIDENCE_README.read_text().split())

    assert "no Clay conclusion" in proof
    assert "trajectory-dependent or time-integrated signed pressure corrector" in proof
    assert "theta<201" in proof
    assert r"literal \(r_+\)-bound for every finite \(\theta\)" in proof
    assert "not a global regularity theorem" in research
    assert "full continuum convolution" in evidence
    assert "pressure--Riccati no-go is sealed" in bridge
    assert "Pressure--Riccati" in charter
    assert "pressure--Riccati" in journal
