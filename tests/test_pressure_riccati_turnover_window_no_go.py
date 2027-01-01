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

from ns_persistence.certification import pressure_riccati_turnover_window_no_go as turnover

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-turnover-window-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-turnover-window-no-go.md"
BRIDGE = ROOT / "research/post-horizon-theorem-bridge.md"
CHARTER = ROOT / "research/clay-program-charter.md"
JOURNAL = ROOT / "research/journal.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-turnover-window-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-turnover-window-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-turnover-window-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_turnover_window_no_go"


def test_source_packet_is_authenticated_without_mutating_it() -> None:
    source = turnover.build_pressure_riccati_turnover_window_no_go().source

    assert source.source_schema == "pressure-riccati-depletion-no-go-v1"
    assert source.source_mathematical_sha256 == turnover.SOURCE_MATHEMATICAL_SHA256
    assert source.smooth_trigonometric_polynomial
    assert source.true_three_dimensional_periodic_state
    assert source.local_smooth_ns_initial_datum


def test_exact_turnover_covariance_records_every_scaling_power() -> None:
    scaling = turnover.build_pressure_riccati_turnover_window_no_go().scaling

    assert scaling.rescaled_solution == "u_A(t,x)=A*U^(nu/A)(A*t,x)"
    assert scaling.rescaled_equation == "U_s=N(U)+epsilon*Delta(U)"
    assert scaling.epsilon == "epsilon=nu/A"
    assert scaling.enstrophy_amplitude_power == 2
    assert scaling.palinstrophy_amplitude_power == 2
    assert scaling.stretching_amplitude_power == 3
    assert scaling.logarithmic_stretching_amplitude_power == 1
    assert scaling.pressure_numerator_amplitude_power == 4
    assert scaling.viscous_numerator_amplitude_power == 3
    assert scaling.qcal_amplitude_power == 2
    assert scaling.physical_time_amplitude_power == -1
    assert scaling.integrated_margin_amplitude_power == 1
    assert scaling.integrated_constant_amplitude_power == -1


@pytest.mark.parametrize(
    "theta",
    (
        Fraction(-(10**6)),
        Fraction(),
        Fraction(200),
        Fraction(201) - Fraction(1, 10**12),
    ),
)
def test_positive_euler_margin_is_exact_and_strict_below_201(theta: Fraction) -> None:
    assert turnover.exact_positive_euler_margin(theta) == Fraction(4, 81) * (201 - theta) > 0


@pytest.mark.parametrize(
    ("theta", "epsilon"),
    (
        (Fraction(), Fraction()),
        (Fraction(1), Fraction(3, 7)),
        (Fraction(200), Fraction(1, 100)),
    ),
)
def test_positive_scaled_initial_values_include_exact_viscous_correction(
    theta: Fraction, epsilon: Fraction
) -> None:
    values = turnover.exact_positive_scaled_initial_values(theta, epsilon)

    assert values.r.as_fraction() == Fraction(2, 9)
    assert values.r_positive_part_squared.as_fraction() == Fraction(4, 81)
    assert values.qcal_epsilon.as_fraction() == Fraction(268, 27) - Fraction(4, 27) * epsilon
    assert values.candidate_margin.as_fraction() == (
        Fraction(4, 81) * (201 - theta) - Fraction(4, 27) * epsilon
    )


@pytest.mark.parametrize("epsilon", (Fraction(), Fraction(3, 7), Fraction(10**6)))
def test_negative_scaled_initial_values_have_no_theta_term(epsilon: Fraction) -> None:
    values = turnover.exact_negative_scaled_initial_values(epsilon)

    assert values.r.as_fraction() == Fraction(-2, 9)
    assert values.r_positive_part_squared.as_fraction() == 0
    assert values.qcal_epsilon.as_fraction() == Fraction(268, 27) + Fraction(4, 27) * epsilon
    assert values.candidate_margin.as_fraction() == values.qcal_epsilon.as_fraction() > 0


@pytest.mark.parametrize(
    ("amplitude", "viscosity", "c0", "lambda1"),
    (
        (Fraction(5), Fraction(1), Fraction(), Fraction(1)),
        (Fraction(10**6), Fraction(1, 100), Fraction(7, 3), Fraction(2)),
        (Fraction(17, 3), Fraction(5, 11), Fraction(10**3), Fraction(7, 5)),
    ),
)
def test_integral_scaling_separates_order_a_margin_from_order_inverse_a_allowance(
    amplitude: Fraction,
    viscosity: Fraction,
    c0: Fraction,
    lambda1: Fraction,
) -> None:
    values = turnover.exact_integral_scaling(amplitude, viscosity, c0, lambda1)

    assert values.epsilon.as_fraction() == viscosity / amplitude
    assert values.rescaled_margin_multiplier.as_fraction() == amplitude
    assert values.constant_allowance_per_rescaled_time.as_fraction() == (
        c0 * viscosity**2 * lambda1**2 / amplitude
    )
    assert values.rescaled_constant_density.as_fraction() == (
        c0 * (viscosity / amplitude) ** 2 * lambda1**2
    )
    assert (
        values.rescaled_margin_multiplier.as_fraction()
        * values.rescaled_constant_density.as_fraction()
        == values.constant_allowance_per_rescaled_time.as_fraction()
    )


def test_local_analytic_lemma_is_labeled_and_has_no_fake_numeric_horizon() -> None:
    local = turnover.build_pressure_riccati_turnover_window_no_go().local_continuity

    assert local.sufficient_initial_regularity == "v_in_H^5(T^3)_divergence_free"
    assert local.solution_class == "unique_H^5_strong_solutions"
    assert local.convergence_topology == "C([0,c];H^3(T^3))"
    assert local.common_rescaled_interval_exists
    assert local.denominator_stays_positive
    assert local.pressure_map_is_continuous
    assert local.horizon_kind == "existential_not_numerically_certified"
    assert local.input_status == "standard_local_Euler_NS_wellposedness_and_inviscid_limit"


def test_positive_and_negative_theorem_quantifiers_are_not_conflated() -> None:
    theorem = turnover.build_pressure_riccati_turnover_window_no_go().no_go

    assert "theta<201" in theorem.positive_branch_quantifiers
    assert "c_theta" in theorem.positive_branch_quantifiers
    assert "every_finite_theta" in theorem.negative_branch_quantifiers
    assert "r_+=0" in theorem.negative_branch_conclusion
    assert theorem.pointwise_entire_turnover_window_failure
    assert theorem.unweighted_integral_failure


def test_truth_boundary_leaves_every_broader_mechanism_open() -> None:
    truth = turnover.build_pressure_riccati_turnover_window_no_go().truth_boundary

    assert truth.true_three_dimensional_periodic_trajectory
    assert truth.unweighted_turnover_window_bound_refuted
    assert not truth.arbitrary_time_weight_refuted
    assert not truth.order_a_endpoint_or_storage_corrector_refuted
    assert not truth.fixed_physical_horizon_average_refuted
    assert not truth.every_trajectory_dependent_pressure_mechanism_refuted
    assert not truth.global_regularity_certified
    assert not truth.finite_time_blowup_certified
    assert not truth.clay_problem_solved


@pytest.mark.parametrize(
    ("call", "message"),
    (
        (
            lambda: turnover.exact_positive_euler_margin(Fraction(201)),
            "theta must be less than 201",
        ),
        (
            lambda: turnover.exact_positive_scaled_initial_values(Fraction(), Fraction(-1)),
            "epsilon must be nonnegative",
        ),
        (
            lambda: turnover.exact_negative_scaled_initial_values(Fraction(-1)),
            "epsilon must be nonnegative",
        ),
        (
            lambda: turnover.exact_integral_scaling(
                Fraction(), Fraction(1), Fraction(), Fraction(1)
            ),
            "amplitude must be positive",
        ),
        (
            lambda: turnover.exact_integral_scaling(
                Fraction(1), Fraction(), Fraction(), Fraction(1)
            ),
            "viscosity must be positive",
        ),
        (
            lambda: turnover.exact_integral_scaling(
                Fraction(1), Fraction(1), Fraction(-1), Fraction(1)
            ),
            "C0 must be nonnegative",
        ),
        (
            lambda: turnover.exact_integral_scaling(
                Fraction(1), Fraction(1), Fraction(), Fraction()
            ),
            "lambda1 must be positive",
        ),
    ),
)
def test_public_exact_functions_reject_out_of_domain_values(call: object, message: str) -> None:
    assert callable(call)
    with pytest.raises(ValueError, match=message):
        call()


def test_strict_models_reject_extra_fields_and_broader_truth() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        turnover.ExactRational.model_validate(
            {"numerator": 1, "denominator": 2, "unexpected": True}
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        turnover.ExactRational(numerator=2, denominator=4)

    payload = turnover.build_pressure_riccati_turnover_window_no_go().model_dump()
    payload["truth_boundary"]["clay_problem_solved"] = True
    with pytest.raises(ValidationError):
        turnover.PressureRiccatiTurnoverWindowNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte_and_rejects_resigned_forgery() -> None:
    certificate = turnover.build_pressure_riccati_turnover_window_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    payload = certificate.model_dump()
    payload["initial_margins"]["positive_r"]["numerator"] = 1
    forged_mathematics = {name: payload[name] for name in turnover.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(forged_mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="exact initial margins drifted"):
        turnover.PressureRiccatiTurnoverWindowNoGoCertificate.model_validate(payload)


def test_summary_rebuilds_byte_for_byte_and_rejects_hash_mutation(tmp_path: Path) -> None:
    summary = turnover.build_pressure_riccati_turnover_window_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        turnover.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert (
        turnover.verify_pressure_riccati_turnover_window_evidence_summary(ROOT, SUMMARY) == summary
    )

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = turnover.PressureRiccatiTurnoverWindowEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        turnover.verify_pressure_riccati_turnover_window_evidence_summary(ROOT, forged_path)


def test_summary_rejects_noncanonical_artifact_order() -> None:
    payload = turnover.build_pressure_riccati_turnover_window_evidence_summary(ROOT).model_dump()
    artifacts = list(payload["artifacts"])
    artifacts[0], artifacts[1] = artifacts[1], artifacts[0]
    payload["artifacts"] = tuple(artifacts)

    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        turnover.PressureRiccatiTurnoverWindowEvidenceSummary.model_validate(payload)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        Path(
            "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json"
        ),
        Path("proofs/pressure-riccati-turnover-window-no-go.md"),
        Path("research/pressure-riccati-turnover-window-no-go.md"),
        Path("research/runs/pressure-riccati-turnover-window-no-go/README.md"),
        Path("tests/test_pressure_riccati_turnover_window_no_go.py"),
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


def test_documents_preserve_scope_falsifier_and_next_gate() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    bridge = " ".join(BRIDGE.read_text().split())
    charter = " ".join(CHARTER.read_text().split())
    journal = " ".join(JOURNAL.read_text().split())
    evidence = " ".join(EVIDENCE_README.read_text().split())

    assert "fixed positive interval in rescaled nonlinear time" in proof
    assert "order-A endpoint or storage corrector" in proof
    assert "no Clay conclusion" in proof
    assert "standard local analytic input" in research
    assert "not a global regularity theorem" in research
    assert "turnover-window pressure--Riccati no-go is sealed" in bridge
    assert "turnover-window" in charter
    assert "turnover-window" in journal
    assert "existential, not numerically manufactured" in evidence
