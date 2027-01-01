from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import cast

import pytest
from pydantic import ValidationError

from ns_persistence.certification import (
    pressure_riccati_localized_dangerous_storage_no_go as localized,
)

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-localized-dangerous-storage-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-localized-dangerous-storage-no-go.md"
BRIDGE = ROOT / "research/post-horizon-theorem-bridge.md"
CHARTER = ROOT / "research/clay-program-charter.md"
JOURNAL = ROOT / "research/journal.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-localized-dangerous-storage-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-localized-dangerous-storage-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-localized-dangerous-storage-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_localized_dangerous_storage_no_go"
type InvalidCall = Callable[[], localized.LocalizedScalingValues]
type ExpectedErrorMessage = str


def _source_observables() -> localized.AbstractLargeTorusObservables:
    return localized.AbstractLargeTorusObservables(
        kinetic_energy=Fraction(12),
        enstrophy=Fraction(18),
        palinstrophy=Fraction(60),
        stretching=Fraction(4),
        pressure_numerator=Fraction(536, 3),
        viscous_numerator=Fraction(-16),
    )


def _parameters(
    frequency: localized.PositiveInteger,
    *,
    storage_radius_squared: Fraction = Fraction(10**6),
) -> localized.LocalizedScalingParameters:
    return localized.LocalizedScalingParameters(
        theta=Fraction(0),
        eta=Fraction(1),
        viscosity=Fraction(2, 5),
        frequency=frequency,
        c0=Fraction(7, 3),
        lambda1=Fraction(5, 2),
        storage_radius_squared=storage_radius_squared,
        observables=_source_observables(),
    )


def _ball_parameters(
    frequency: localized.PositiveInteger,
) -> localized.LocalizedScalingParameters:
    return localized.LocalizedScalingParameters(
        theta=Fraction(0),
        eta=Fraction(1),
        viscosity=Fraction(1),
        frequency=frequency,
        c0=Fraction(0),
        lambda1=Fraction(1),
        storage_radius_squared=Fraction(1, 16),
        observables=localized.AbstractLargeTorusObservables(
            kinetic_energy=Fraction(1),
            enstrophy=Fraction(1),
            palinstrophy=Fraction(1),
            stretching=Fraction(1),
            pressure_numerator=Fraction(3),
            viscous_numerator=Fraction(0),
        ),
    )


def test_dangerous_subquadratic_source_packet_is_authenticated() -> None:
    source = localized.build_pressure_riccati_localized_dangerous_storage_no_go().source

    assert source.source_schema == "pressure-riccati-dangerous-subquadratic-storage-no-go-v1"
    assert source.source_mathematical_sha256 == localized.SOURCE_MATHEMATICAL_SHA256
    assert source.positive_periodic_source_reconstructed
    assert source.periodic_pressure_source_zero_mode
    assert source.connected_rank_three_source


def test_machine_and_analytic_evidence_are_separated() -> None:
    certificate = localized.build_pressure_riccati_localized_dangerous_storage_no_go()

    assert certificate.periodic_localization.evidence_kind == (
        "analytic_proof_not_numerical_enclosure"
    )
    assert certificate.periodic_localization.localization_scale_frozen_before_frequency
    assert not certificate.periodic_localization.finite_localization_scale_computed
    assert not certificate.periodic_localization.compact_witness_coefficients_recorded
    assert certificate.pressure_localization.theorem_proved_analytically
    assert not certificate.pressure_localization.numerical_pressure_error_enclosed
    assert certificate.expanding_torus.local_constants_existential
    assert not certificate.expanding_torus.numerical_c_rho_delta_certified
    assert not certificate.truth_boundary.finite_compact_witness_constructed


def test_localized_covariance_records_every_power_and_domain_map() -> None:
    scaling = localized.build_pressure_riccati_localized_dangerous_storage_no_go().scaling

    assert scaling.domain_map == "y=n*(x-x0)_from_T_2pi_to_T_(2pi*n)"
    assert scaling.domain_map_is_diffeomorphism
    assert scaling.jacobian == "dx=n^-3*dy"
    assert scaling.kinetic_energy_powers == "b^2*n^-3=nu^2*eta^2*n^-1"
    assert scaling.enstrophy_powers == "b^2*n^-1=nu^2*eta^2*n^1"
    assert scaling.palinstrophy_powers == "b^2*n^1=nu^2*eta^2*n^3"
    assert scaling.stretching_powers == "b^3*n^0=nu^3*eta^3*n^3"
    assert scaling.r_powers == "b^1*n^1=nu^1*eta^1*n^2"
    assert scaling.pressure_numerator_powers == "b^4*n^1=nu^4*eta^4*n^5"
    assert scaling.viscous_numerator_powers == "b^3*n^2=nu^3*eta^3*n^5"
    assert scaling.qcal_powers == "b^2*n^2=nu^2*eta^2*n^4"
    assert scaling.integrated_margin_powers == "nu^1*eta^2*n^2"
    assert scaling.integrated_constant_powers == "nu^1*n^-2"
    assert scaling.l2_radius_squared_powers == "nu^2*eta^2*n^-1"


def test_exact_localized_values_match_independent_fraction_arithmetic() -> None:
    parameters = _parameters(11)
    values = localized.exact_localized_scaling_values(parameters)
    observables = parameters.observables
    n = parameters.frequency
    b = parameters.viscosity * parameters.eta * n
    jacobian = Fraction(1, n**3)
    source_r = observables.stretching / observables.enstrophy
    h = observables.pressure_numerator / observables.enstrophy
    g = (
        observables.viscous_numerator / observables.enstrophy
        + source_r * observables.palinstrophy / observables.enstrophy
    )
    physical_r = b * n * source_r
    qcal = b**2 * n**2 * (h + g / parameters.eta)

    assert values.domain_jacobian.as_fraction() == jacobian
    assert values.physical_amplitude.as_fraction() == b
    assert values.physical_kinetic_energy.as_fraction() == (
        b**2 * jacobian * observables.kinetic_energy
    )
    assert values.physical_enstrophy.as_fraction() == (b**2 * observables.enstrophy / n)
    assert values.physical_palinstrophy.as_fraction() == (b**2 * n * observables.palinstrophy)
    assert values.physical_stretching.as_fraction() == b**3 * observables.stretching
    assert values.physical_r.as_fraction() == physical_r
    assert values.physical_pressure_numerator.as_fraction() == (
        b**4 * n * observables.pressure_numerator
    )
    assert values.physical_viscous_numerator.as_fraction() == (
        b**3 * n**2 * observables.viscous_numerator
    )
    assert values.physical_qcal.as_fraction() == qcal
    assert values.physical_candidate_margin.as_fraction() == qcal
    assert values.integrated_margin_per_rescaled_time.as_fraction() == (
        qcal / (parameters.viscosity * n**2)
    )
    assert values.integrated_constant_per_rescaled_time.as_fraction() == Fraction(35, 726)
    assert values.l2_radius_squared.as_fraction() == Fraction(96, 275)


def test_nonzero_theta_is_subtracted_from_the_physical_margin() -> None:
    values = localized.exact_localized_scaling_values(
        localized.LocalizedScalingParameters(
            theta=Fraction(200),
            eta=Fraction(4),
            viscosity=Fraction(2, 3),
            frequency=5,
            c0=Fraction(0),
            lambda1=Fraction(1),
            storage_radius_squared=Fraction(10**6),
            observables=_source_observables(),
        )
    )

    assert values.physical_candidate_margin.as_fraction() == Fraction(40_000, 729)
    assert values.physical_candidate_margin.as_fraction() == (
        values.physical_qcal.as_fraction()
        - 200 * values.physical_r_positive_part_squared.as_fraction()
    )


def test_frequency_decade_has_the_localized_scaling_ratios() -> None:
    low = localized.exact_localized_scaling_values(_parameters(7))
    high = localized.exact_localized_scaling_values(_parameters(70))

    assert high.physical_kinetic_energy.as_fraction() == (
        low.physical_kinetic_energy.as_fraction() / 10
    )
    assert high.physical_enstrophy.as_fraction() == (10 * low.physical_enstrophy.as_fraction())
    assert high.physical_palinstrophy.as_fraction() == (
        1000 * low.physical_palinstrophy.as_fraction()
    )
    assert high.physical_stretching.as_fraction() == (1000 * low.physical_stretching.as_fraction())
    assert high.physical_pressure_numerator.as_fraction() == (
        100_000 * low.physical_pressure_numerator.as_fraction()
    )
    assert high.physical_viscous_numerator.as_fraction() == (
        100_000 * low.physical_viscous_numerator.as_fraction()
    )
    assert high.physical_r.as_fraction() == 100 * low.physical_r.as_fraction()
    assert high.physical_qcal.as_fraction() == 10_000 * low.physical_qcal.as_fraction()
    assert high.physical_candidate_margin.as_fraction() == (
        10_000 * low.physical_candidate_margin.as_fraction()
    )
    assert high.integrated_margin_per_rescaled_time.as_fraction() == (
        100 * low.integrated_margin_per_rescaled_time.as_fraction()
    )
    assert high.integrated_constant_per_rescaled_time.as_fraction() == (
        low.integrated_constant_per_rescaled_time.as_fraction() / 100
    )
    assert high.l2_radius_squared.as_fraction() == (low.l2_radius_squared.as_fraction() / 10)


def test_ball_gate_compares_squared_radius_to_squared_radius() -> None:
    outside = localized.exact_localized_scaling_values(_ball_parameters(31))
    boundary = localized.exact_localized_scaling_values(_ball_parameters(32))

    assert outside.l2_radius_squared.as_fraction() == Fraction(2, 31)
    assert outside.storage_radius_squared.as_fraction() == Fraction(1, 16)
    assert outside.ball_entry_floor == 32
    assert not outside.inside_storage_ball
    assert boundary.l2_radius_squared.as_fraction() == Fraction(1, 16)
    assert boundary.ball_entry_floor == 32
    assert boundary.inside_storage_ball


def test_storage_and_truth_boundaries_are_exact() -> None:
    certificate = localized.build_pressure_riccati_localized_dangerous_storage_no_go()
    storage = certificate.storage_class
    truth = certificate.truth_boundary

    assert storage.ball_entry_condition == "R_n^2<=R_star^2"
    assert storage.pointwise_finiteness_alone_sufficient is False
    assert certificate.no_go.either_endpoint_orientation_refuted
    assert certificate.no_go.arbitrary_locally_bounded_quadratic_coefficient_refuted
    assert truth.dangerous_region_locally_L2_bounded_storage_refuted
    assert truth.arbitrary_quadratic_locally_L2_bounded_storage_refuted
    assert not truth.storage_unbounded_on_every_local_L2_ball_refuted
    assert not truth.derivative_sensitive_storage_refuted
    assert not truth.history_term_refuted
    assert not truth.fixed_positive_physical_horizon_refuted
    assert not truth.continuation_norm_controlled
    assert not truth.global_regularity_certified
    assert not truth.clay_problem_solved


@pytest.mark.parametrize(
    ("call", "message"),
    (
        (
            lambda: localized.exact_localized_scaling_values(
                _parameters(cast(localized.PositiveInteger, True))
            ),
            "valid integer",
        ),
        (
            lambda: localized.exact_localized_scaling_values(
                localized.LocalizedScalingParameters(
                    theta=Fraction(201),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(0),
                    lambda1=Fraction(1),
                    storage_radius_squared=Fraction(1),
                    observables=_source_observables(),
                )
            ),
            "less than 201",
        ),
        (
            lambda: localized.exact_localized_scaling_values(
                localized.LocalizedScalingParameters(
                    theta=Fraction(200),
                    eta=Fraction(3),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(0),
                    lambda1=Fraction(1),
                    storage_radius_squared=Fraction(1),
                    observables=_source_observables(),
                )
            ),
            "eta must lie strictly above",
        ),
        (
            lambda: localized.exact_localized_scaling_values(
                localized.LocalizedScalingParameters(
                    theta=Fraction(0),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(0),
                    lambda1=Fraction(1),
                    storage_radius_squared=Fraction(0),
                    observables=_source_observables(),
                )
            ),
            "greater than 0",
        ),
        (
            lambda: localized.exact_localized_scaling_values(
                localized.LocalizedScalingParameters(
                    theta=Fraction(0),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(0),
                    lambda1=Fraction(1),
                    storage_radius_squared=Fraction(1),
                    observables=localized.AbstractLargeTorusObservables(
                        kinetic_energy=Fraction(1),
                        enstrophy=Fraction(1),
                        palinstrophy=Fraction(1),
                        stretching=Fraction(1),
                        pressure_numerator=Fraction(-1000),
                        viscous_numerator=Fraction(0),
                    ),
                )
            ),
            "strict theorem domain",
        ),
        (
            lambda: localized.exact_localized_scaling_values(
                localized.LocalizedScalingParameters(
                    theta=cast(localized.ExactScalar, True),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(0),
                    lambda1=Fraction(1),
                    storage_radius_squared=Fraction(1),
                    observables=_source_observables(),
                )
            ),
            "instance of Fraction",
        ),
    ),
)
def test_exact_helper_rejects_values_outside_the_theorem_domain(
    call: InvalidCall, message: ExpectedErrorMessage
) -> None:
    with pytest.raises(ValueError, match=message):
        call()


def test_semantic_mutations_fail_even_with_recomputed_digest() -> None:
    certificate = localized.build_pressure_riccati_localized_dangerous_storage_no_go()
    payload = certificate.model_dump()
    payload["scaling"]["jacobian"] = "dx=n^-2*dy"
    mathematics = {name: payload[name] for name in localized.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        localized.PressureRiccatiLocalizedDangerousStorageNoGoCertificate.model_validate(payload)

    payload = certificate.model_dump()
    payload["truth_boundary"]["finite_compact_witness_constructed"] = True
    with pytest.raises(ValidationError):
        localized.PressureRiccatiLocalizedDangerousStorageNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte() -> None:
    certificate = localized.build_pressure_riccati_localized_dangerous_storage_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()


def test_summary_rebuilds_and_rejects_hash_mutation(tmp_path: Path) -> None:
    summary = localized.build_pressure_riccati_localized_dangerous_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        localized.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert (
        localized.verify_pressure_riccati_localized_dangerous_evidence_summary(ROOT, SUMMARY)
        == summary
    )

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = localized.PressureRiccatiLocalizedDangerousEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        localized.verify_pressure_riccati_localized_dangerous_evidence_summary(ROOT, forged_path)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        *(Path(path) for path in localized.SOURCE_DEPENDENCY_PATHS),
        PROOF.relative_to(ROOT),
        RESEARCH.relative_to(ROOT),
        EVIDENCE_README.relative_to(ROOT),
        Path("tests/test_pressure_riccati_localized_dangerous_storage_no_go.py"),
    )
    for relative_path in relative_paths:
        destination = copied_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    copied_certificate = copied_root / CERTIFICATE.relative_to(ROOT)
    copied_summary = copied_root / SUMMARY.relative_to(ROOT)
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(copied_root / "src")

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


def test_documents_preserve_evidence_and_scope_boundaries() -> None:
    raw_documents = tuple(
        path.read_text() for path in (PROOF, RESEARCH, BRIDGE, CHARTER, JOURNAL, EVIDENCE_README)
    )
    for document in raw_documents:
        assert "\t" not in document
    proof, research, bridge, charter, journal, evidence = (
        " ".join(document.split()) for document in raw_documents
    )

    assert "Følner multiplier localization" in proof
    assert "R_n^2" in proof
    assert "machine-replayed source and covariance" in proof
    assert "does not solve a Clay case" in proof
    assert "localization scale is selected once and frozen" in research
    assert "derivative-sensitive storage" in research
    assert "localized dangerous-storage no-go is sealed" in bridge
    assert "locally L2-bounded" in charter
    assert "localized dangerous-storage" in journal
    assert "analytic theorem" in evidence
