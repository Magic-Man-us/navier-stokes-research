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

from ns_persistence.certification import pressure_riccati_kinetic_storage_no_go as storage

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-kinetic-storage-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-kinetic-storage-no-go.md"
BRIDGE = ROOT / "research/post-horizon-theorem-bridge.md"
CHARTER = ROOT / "research/clay-program-charter.md"
JOURNAL = ROOT / "research/journal.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-kinetic-storage-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-kinetic-storage-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-kinetic-storage-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_kinetic_storage_no_go"
type InvalidCall = Callable[[], storage.NegativeHeatLayerValues]
type ExpectedErrorMessage = str


def test_turnover_source_packet_is_authenticated_without_mutation() -> None:
    source = storage.build_pressure_riccati_kinetic_storage_no_go().source

    assert source.source_schema == "pressure-riccati-turnover-window-no-go-v1"
    assert source.source_mathematical_sha256 == storage.SOURCE_MATHEMATICAL_SHA256
    assert (
        source.instantaneous_source_mathematical_sha256
        == storage.INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256
    )
    assert source.true_three_dimensional_periodic_trajectory
    assert source.negative_branch_certified
    assert source.exact_values_reconstructed_from_authenticated_fourier_source


def test_exact_negative_witness_split_has_positive_heat_layer_coefficient() -> None:
    initial = storage.build_pressure_riccati_kinetic_storage_no_go().initial_values

    assert initial.kinetic_energy.as_fraction() == 12
    assert initial.enstrophy.as_fraction() == 18
    assert initial.palinstrophy.as_fraction() == 60
    assert initial.stretching.as_fraction() == -4
    assert initial.pressure_numerator.as_fraction() == Fraction(536, 3)
    assert initial.viscous_numerator.as_fraction() == 16
    assert initial.r.as_fraction() == Fraction(-2, 9)
    assert initial.h.as_fraction() == Fraction(268, 27)
    assert initial.g.as_fraction() == Fraction(4, 27) > 0


def test_same_torus_heat_layer_covariance_records_every_power() -> None:
    scaling = storage.build_pressure_riccati_kinetic_storage_no_go().scaling

    assert scaling.physical_solution == "u_(a,n)(t,x)=a*V^eta(nu*n^2*t,n*x)"
    assert scaling.heat_layer_parameter == "eta=a/(nu*n)"
    assert scaling.rescaled_equation == "V_s=Delta(V)+eta*N(V)"
    assert scaling.frequency_domain == "n_is_a_positive_integer"
    assert scaling.kinetic_energy_powers == "a^2*n^0"
    assert scaling.r_powers == "a^1*n^1"
    assert scaling.pressure_qcal_powers == "a^2*n^2"
    assert scaling.viscous_qcal_powers == "nu*a*n^3"
    assert scaling.physical_time_powers == "nu^-1*n^-2"
    assert scaling.integrated_pressure_powers == "a^2*nu^-1*n^0"
    assert scaling.integrated_viscous_powers == "a^1*n^1"
    assert scaling.integrated_constant_powers == "nu^1*n^-2"
    assert scaling.h_definition == "H(V)=Q_p(V)/E(V)"
    assert scaling.g_definition == "G(V)=Q_nu(V)/E(V)+r(V)*P(V)/E(V)"


@pytest.mark.parametrize(
    ("amplitude", "viscosity", "frequency", "c0", "lambda1"),
    (
        (Fraction(1), Fraction(1), 1, Fraction(), Fraction(1)),
        (Fraction(3, 5), Fraction(1, 100), 17, Fraction(7, 3), Fraction(2)),
        (Fraction(11, 7), Fraction(5, 13), 10**6, Fraction(10**3), Fraction(7, 5)),
    ),
)
def test_exact_initial_heat_layer_values_match_direct_scaling(
    amplitude: Fraction,
    viscosity: Fraction,
    frequency: storage.PositiveInteger,
    c0: Fraction,
    lambda1: Fraction,
) -> None:
    values = storage.exact_negative_heat_layer_values(amplitude, viscosity, frequency, c0, lambda1)

    assert values.eta.as_fraction() == amplitude / (viscosity * frequency)
    assert values.physical_r.as_fraction() == Fraction(-2, 9) * amplitude * frequency
    assert values.physical_r_positive_part_squared.as_fraction() == 0
    assert values.physical_pressure_qcal.as_fraction() == (
        Fraction(268, 27) * amplitude**2 * frequency**2
    )
    assert values.physical_viscous_qcal.as_fraction() == (
        Fraction(4, 27) * viscosity * amplitude * frequency**3
    )
    assert values.integrated_pressure_per_rescaled_time.as_fraction() == (
        Fraction(268, 27) * amplitude**2 / viscosity
    )
    assert values.integrated_viscous_per_rescaled_time.as_fraction() == (
        Fraction(4, 27) * amplitude * frequency
    )
    assert values.integrated_constant_per_rescaled_time.as_fraction() == (
        c0 * viscosity * lambda1**2 / frequency**2
    )
    assert values.kinetic_energy_per_volume.as_fraction() == 12 * amplitude**2


def test_frequency_limit_is_heat_dominated_at_fixed_kinetic_radius() -> None:
    low = storage.exact_negative_heat_layer_values(
        Fraction(2), Fraction(3), 5, Fraction(7), Fraction(11)
    )
    high = storage.exact_negative_heat_layer_values(
        Fraction(2), Fraction(3), 500, Fraction(7), Fraction(11)
    )

    assert high.eta.as_fraction() < low.eta.as_fraction()
    assert high.integrated_viscous_per_rescaled_time.as_fraction() == (
        100 * low.integrated_viscous_per_rescaled_time.as_fraction()
    )
    assert high.integrated_pressure_per_rescaled_time == (low.integrated_pressure_per_rescaled_time)
    assert high.kinetic_energy_per_volume == low.kinetic_energy_per_volume
    assert high.integrated_constant_per_rescaled_time.as_fraction() == (
        low.integrated_constant_per_rescaled_time.as_fraction() / 10_000
    )


def test_local_heat_limit_and_storage_class_are_explicit() -> None:
    certificate = storage.build_pressure_riccati_kinetic_storage_no_go()
    local = certificate.local_heat_limit
    endpoint = certificate.storage_class

    assert local.solution_class == "unique_H^5_strong_solutions_hence_classical"
    assert local.limit_solution == "V^0(s)=exp(s*Delta)(-v)"
    assert local.convergence_topology == "C([0,c];H^3(T^3))"
    assert local.uniform_negative_r
    assert local.uniform_positive_g
    assert local.uniform_bounded_h
    assert local.horizon_kind == "existential_not_numerically_certified"
    assert endpoint.bound == "sup_(smooth_w:||w||_2<=R)|Z(w)|=M_Z(R)<infinity"
    assert endpoint.regularity_of_z_required == "none"
    assert endpoint.endpoint_difference_bound == "abs(Z(u(T))-Z(u(0)))<=2*M_Z(R)"
    assert "uniform_for_0<=eta<=eta0" in local.uniform_constant_definition


def test_theorem_quantifiers_and_truth_boundary_are_narrow() -> None:
    certificate = storage.build_pressure_riccati_kinetic_storage_no_go()

    assert "every_finite_theta" in certificate.no_go.quantifiers
    assert "fixed_finite_C0" in certificate.no_go.quantifiers
    assert "all_sufficiently_large_integers_n" in certificate.no_go.quantifiers
    assert certificate.no_go.threshold_dependence == "n0=n0(a,nu,lambda1,C0,Z,M_Z(R),v)"
    assert "tends_to_positive_infinity_linearly_in_n" in certificate.no_go.lower_bound
    assert certificate.no_go.either_endpoint_orientation_refuted
    assert certificate.truth_boundary.literal_all_state_storage_bound_refuted
    assert not certificate.truth_boundary.dangerous_region_only_storage_bound_refuted
    assert not certificate.truth_boundary.frequency_sensitive_storage_refuted
    assert not certificate.truth_boundary.general_history_term_refuted
    assert not certificate.truth_boundary.global_regularity_certified
    assert not certificate.truth_boundary.finite_time_blowup_certified
    assert not certificate.truth_boundary.clay_problem_solved


@pytest.mark.parametrize(
    ("call", "message"),
    (
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(), Fraction(1), 1, Fraction(), Fraction(1)
            ),
            "amplitude must be positive",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(), 1, Fraction(), Fraction(1)
            ),
            "viscosity must be positive",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), 0, Fraction(), Fraction(1)
            ),
            "frequency must be positive",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), True, Fraction(), Fraction(1)
            ),
            "frequency must be positive",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                cast(storage.ExactScalar, True), Fraction(1), 1, Fraction(), Fraction(1)
            ),
            "amplitude must be an exact Fraction",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), cast(storage.ExactScalar, True), 1, Fraction(), Fraction(1)
            ),
            "viscosity must be an exact Fraction",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), 1, cast(storage.ExactScalar, True), Fraction(1)
            ),
            "C0 must be an exact Fraction",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), 1, Fraction(), cast(storage.ExactScalar, True)
            ),
            "lambda1 must be an exact Fraction",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), 1, Fraction(-1), Fraction(1)
            ),
            "C0 must be nonnegative",
        ),
        (
            lambda: storage.exact_negative_heat_layer_values(
                Fraction(1), Fraction(1), 1, Fraction(), Fraction()
            ),
            "lambda1 must be positive",
        ),
    ),
)
def test_exact_function_rejects_values_outside_the_theorem_domain(
    call: InvalidCall, message: ExpectedErrorMessage
) -> None:
    with pytest.raises(ValueError, match=message):
        call()


def test_strict_models_reject_extra_fields_unreduced_values_and_broader_truth() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        storage.ExactRational.model_validate({"numerator": 1, "denominator": 2, "unexpected": True})
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        storage.ExactRational(numerator=2, denominator=4)

    payload = storage.build_pressure_riccati_kinetic_storage_no_go().model_dump()
    payload["initial_values"]["kinetic_energy"]["numerator"] = 13
    forged_mathematics = {name: payload[name] for name in storage.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(forged_mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="negative heat-layer values drifted"):
        storage.PressureRiccatiKineticStorageNoGoCertificate.model_validate(payload)

    payload = storage.build_pressure_riccati_kinetic_storage_no_go().model_dump()
    payload["truth_boundary"]["global_regularity_certified"] = True
    with pytest.raises(ValidationError):
        storage.PressureRiccatiKineticStorageNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte_and_rejects_resigned_forgery() -> None:
    certificate = storage.build_pressure_riccati_kinetic_storage_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    payload = certificate.model_dump()
    payload["initial_values"]["g"]["numerator"] = 5
    forged_mathematics = {name: payload[name] for name in storage.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(forged_mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="negative heat-layer values drifted"):
        storage.PressureRiccatiKineticStorageNoGoCertificate.model_validate(payload)


def test_summary_rebuilds_byte_for_byte_and_rejects_hash_mutation(tmp_path: Path) -> None:
    summary = storage.build_pressure_riccati_kinetic_storage_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        storage.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert storage.verify_pressure_riccati_kinetic_storage_evidence_summary(ROOT, SUMMARY) == (
        summary
    )

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = storage.PressureRiccatiKineticStorageEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        storage.verify_pressure_riccati_kinetic_storage_evidence_summary(ROOT, forged_path)


def test_summary_rejects_noncanonical_artifact_order() -> None:
    payload = storage.build_pressure_riccati_kinetic_storage_evidence_summary(ROOT).model_dump()
    artifacts = list(payload["artifacts"])
    artifacts[0], artifacts[1] = artifacts[1], artifacts[0]
    payload["artifacts"] = tuple(artifacts)

    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        storage.PressureRiccatiKineticStorageEvidenceSummary.model_validate(payload)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        Path(
            "research/runs/pressure-riccati-turnover-window-no-go/"
            "pressure-riccati-turnover-window-no-go.json"
        ),
        Path("proofs/pressure-riccati-kinetic-storage-no-go.md"),
        Path("research/pressure-riccati-kinetic-storage-no-go.md"),
        Path("research/runs/pressure-riccati-kinetic-storage-no-go/README.md"),
        Path("tests/test_pressure_riccati_kinetic_storage_no_go.py"),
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


def test_documents_preserve_result_scope_and_next_gate() -> None:
    raw_documents = tuple(
        path.read_text() for path in (PROOF, RESEARCH, BRIDGE, CHARTER, JOURNAL, EVIDENCE_README)
    )
    for document in raw_documents:
        assert "\t" not in document
    assert ",qquad" not in raw_documents[0]
    assert r"\frac{K(v)}{V_0}=12" in raw_documents[0]
    proof, research, bridge, charter, journal, evidence = (
        " ".join(document.split()) for document in raw_documents
    )
    assert "bounded on fixed kinetic-energy balls" in proof
    assert "integer frequency is essential" in proof
    assert r"$\theta$" in proof
    assert "dangerous-region-only" in proof
    assert "no Clay conclusion" in proof
    assert "heat-layer limit" in research
    assert "not a global regularity theorem" in research
    assert "kinetic-ball storage no-go is sealed" in bridge
    assert "kinetic-ball" in charter
    assert "kinetic-ball" in journal
    assert "existential rather than numerically certified" in evidence
