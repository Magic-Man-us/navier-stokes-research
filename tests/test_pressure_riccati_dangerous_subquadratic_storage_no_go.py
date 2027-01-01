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
    pressure_riccati_dangerous_subquadratic_storage_no_go as dangerous,
)

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-dangerous-subquadratic-storage-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-dangerous-subquadratic-storage-no-go.md"
BRIDGE = ROOT / "research/post-horizon-theorem-bridge.md"
CHARTER = ROOT / "research/clay-program-charter.md"
JOURNAL = ROOT / "research/journal.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-dangerous-subquadratic-storage-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-dangerous-subquadratic-storage-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_dangerous_subquadratic_storage_no_go"
type InvalidCall = Callable[[], dangerous.PositiveJointScalingValues]
type ExpectedErrorMessage = str


def test_kinetic_storage_source_packet_is_authenticated() -> None:
    source = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go().source

    assert source.source_schema == "pressure-riccati-kinetic-storage-no-go-v1"
    assert source.source_mathematical_sha256 == dangerous.SOURCE_MATHEMATICAL_SHA256
    assert source.instantaneous_source_mathematical_sha256 == (
        dangerous.INSTANTANEOUS_SOURCE_MATHEMATICAL_SHA256
    )
    assert source.positive_branch_reconstructed
    assert source.true_three_dimensional_periodic_trajectory


def test_positive_witness_is_reconstructed_with_negative_g() -> None:
    initial = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go().initial_values

    assert initial.kinetic_energy.as_fraction() == 12
    assert initial.enstrophy.as_fraction() == 18
    assert initial.palinstrophy.as_fraction() == 60
    assert initial.stretching.as_fraction() == 4
    assert initial.pressure_numerator.as_fraction() == Fraction(536, 3)
    assert initial.viscous_numerator.as_fraction() == -16
    assert initial.r.as_fraction() == Fraction(2, 9)
    assert initial.h.as_fraction() == Fraction(268, 27)
    assert initial.g.as_fraction() == Fraction(-4, 27)


def test_joint_scaling_records_every_load_bearing_power() -> None:
    scaling = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go().scaling

    assert scaling.physical_amplitude == "b_n=nu*eta*n"
    assert scaling.physical_solution == "u_n(t,x)=b_n*V^eta(nu*n^2*t,n*x)"
    assert scaling.rescaled_equation == "V_s=Delta(V)+eta*N(V)"
    assert scaling.frequency_domain == "n_is_a_positive_integer"
    assert scaling.kinetic_radius_powers == "nu^1*eta^1*n^1"
    assert scaling.r_powers == "nu^1*eta^1*n^2"
    assert scaling.qcal_powers == "nu^2*n^4"
    assert scaling.integrated_margin_powers == "nu^1*n^2"
    assert scaling.integrated_constant_powers == "nu^1*n^-2"
    assert scaling.exact_margin_split == (
        "Qcal_nu(u_n)-theta*r_+(u_n)^2=nu^2*n^4*{eta^2*[H(V)-theta*r(V)^2]+eta*G(V)}"
    )


def test_admissibility_threshold_and_initial_margin_are_exact() -> None:
    admissible = (
        dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go().admissibility
    )

    assert admissible.theta_domain == "theta<201"
    assert admissible.eta_domain == "eta>3/(201-theta)"
    assert admissible.initial_brace == "(4*eta/81)*[eta*(201-theta)-3]"
    assert admissible.threshold_equality_certified is False


@pytest.mark.parametrize(
    ("theta", "eta", "viscosity", "frequency", "c0", "lambda1"),
    (
        (Fraction(1), Fraction(1), Fraction(1, 100), 17, Fraction(7, 3), Fraction(2)),
        (Fraction(-5), Fraction(2, 3), Fraction(7, 11), 1, Fraction(), Fraction(3, 2)),
        (
            Fraction(200),
            Fraction(10),
            Fraction(13, 17),
            10**5,
            Fraction(10**3),
            Fraction(5),
        ),
    ),
)
def test_exact_positive_joint_values_match_direct_formulas(
    theta: Fraction,
    eta: Fraction,
    viscosity: Fraction,
    frequency: dangerous.PositiveInteger,
    c0: Fraction,
    lambda1: Fraction,
) -> None:
    parameters = dangerous.PositiveJointScalingParameters(
        theta=theta,
        eta=eta,
        viscosity=viscosity,
        frequency=frequency,
        c0=c0,
        lambda1=lambda1,
    )
    values = dangerous.exact_positive_joint_scaling_values(parameters)
    gap = eta * (201 - theta) - 3
    amplitude = viscosity * eta * frequency

    assert values.physical_amplitude.as_fraction() == amplitude
    assert values.admissibility_gap.as_fraction() == gap > 0
    assert values.physical_r.as_fraction() == Fraction(2, 9) * viscosity * eta * frequency**2
    assert values.physical_r_positive_part_squared.as_fraction() == (
        Fraction(4, 81) * viscosity**2 * eta**2 * frequency**4
    )
    assert values.physical_qcal.as_fraction() == (
        viscosity**2 * frequency**4 * (Fraction(268, 27) * eta**2 - Fraction(4, 27) * eta)
    )
    assert values.physical_candidate_margin.as_fraction() == (
        Fraction(4, 81) * viscosity**2 * eta * frequency**4 * gap
    )
    assert values.integrated_margin_per_rescaled_time.as_fraction() == (
        Fraction(4, 81) * viscosity * eta * frequency**2 * gap
    )
    assert values.integrated_constant_per_rescaled_time.as_fraction() == (
        c0 * viscosity * lambda1**2 / frequency**2
    )
    assert values.kinetic_energy_per_volume.as_fraction() == 12 * amplitude**2
    assert values.l2_radius_squared_per_volume.as_fraction() == 24 * amplitude**2


def test_frequency_growth_is_quadratic_in_margin_and_radius() -> None:
    low = dangerous.exact_positive_joint_scaling_values(
        dangerous.PositiveJointScalingParameters(
            theta=Fraction(1),
            eta=Fraction(1),
            viscosity=Fraction(1, 100),
            frequency=5,
            c0=Fraction(2),
            lambda1=Fraction(3),
        )
    )
    high = dangerous.exact_positive_joint_scaling_values(
        dangerous.PositiveJointScalingParameters(
            theta=Fraction(1),
            eta=Fraction(1),
            viscosity=Fraction(1, 100),
            frequency=500,
            c0=Fraction(2),
            lambda1=Fraction(3),
        )
    )

    assert high.integrated_margin_per_rescaled_time.as_fraction() == (
        10_000 * low.integrated_margin_per_rescaled_time.as_fraction()
    )
    assert high.l2_radius_squared_per_volume.as_fraction() == (
        10_000 * low.l2_radius_squared_per_volume.as_fraction()
    )
    assert high.integrated_constant_per_rescaled_time.as_fraction() == (
        low.integrated_constant_per_rescaled_time.as_fraction() / 10_000
    )


def test_local_fixed_eta_statement_and_storage_boundary_are_explicit() -> None:
    certificate = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go()

    assert certificate.local_continuity.parameter_regime == "one_fixed_admissible_(theta,eta)"
    assert certificate.local_continuity.heat_limit_used is False
    assert certificate.local_continuity.uniform_positive_r
    assert certificate.local_continuity.uniform_positive_margin
    assert certificate.local_continuity.horizon_kind == "existential_not_numerically_certified"
    assert certificate.storage_class.envelope == ("M_Z(R)=sup_(smooth_w:||w||_2<=R)|Z(w)|")
    assert certificate.storage_class.subquadratic_condition == "M_Z(R)/R^2->0_as_R->infinity"
    assert certificate.storage_class.quadratic_boundary_refuted is False


def test_theorem_scope_keeps_all_surviving_routes_false() -> None:
    certificate = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go()

    assert certificate.no_go.dangerous_region_entire_interval
    assert certificate.no_go.either_endpoint_orientation_refuted
    assert certificate.truth_boundary.dangerous_region_subquadratic_storage_refuted
    assert not certificate.truth_boundary.arbitrary_quadratic_storage_refuted
    assert not certificate.truth_boundary.derivative_sensitive_storage_refuted
    assert not certificate.truth_boundary.history_term_refuted
    assert not certificate.truth_boundary.theta_at_least_201_refuted
    assert not certificate.truth_boundary.fixed_positive_physical_horizon_refuted
    assert not certificate.truth_boundary.global_regularity_certified
    assert not certificate.truth_boundary.clay_problem_solved


@pytest.mark.parametrize(
    ("call", "message"),
    (
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(201),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(),
                    lambda1=Fraction(1),
                )
            ),
            "less than 201",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(200),
                    eta=Fraction(3),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(),
                    lambda1=Fraction(1),
                )
            ),
            "eta must lie strictly above the admissibility threshold",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(1),
                    eta=Fraction(),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(),
                    lambda1=Fraction(1),
                )
            ),
            "greater than 0",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(1),
                    eta=Fraction(1),
                    viscosity=Fraction(),
                    frequency=1,
                    c0=Fraction(),
                    lambda1=Fraction(1),
                )
            ),
            "greater than 0",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(1),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=True,
                    c0=Fraction(),
                    lambda1=Fraction(1),
                )
            ),
            "valid integer",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=Fraction(1),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(-1),
                    lambda1=Fraction(1),
                )
            ),
            "greater than or equal to 0",
        ),
        (
            lambda: dangerous.exact_positive_joint_scaling_values(
                dangerous.PositiveJointScalingParameters(
                    theta=cast(dangerous.ExactScalar, True),
                    eta=Fraction(1),
                    viscosity=Fraction(1),
                    frequency=1,
                    c0=Fraction(),
                    lambda1=Fraction(1),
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


def test_strict_models_reject_re_signed_invariant_and_broader_truth() -> None:
    certificate = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go()
    payload = certificate.model_dump()
    payload["initial_values"]["g"]["numerator"] = -5
    mathematics = {name: payload[name] for name in dangerous.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="positive joint-scaling values drifted"):
        dangerous.PressureRiccatiDangerousSubquadraticStorageNoGoCertificate.model_validate(payload)

    payload = certificate.model_dump()
    payload["truth_boundary"]["global_regularity_certified"] = True
    with pytest.raises(ValidationError):
        dangerous.PressureRiccatiDangerousSubquadraticStorageNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte() -> None:
    certificate = dangerous.build_pressure_riccati_dangerous_subquadratic_storage_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()


def test_summary_rebuilds_and_rejects_hash_mutation(tmp_path: Path) -> None:
    summary = dangerous.build_pressure_riccati_dangerous_subquadratic_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        dangerous.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert (
        dangerous.verify_pressure_riccati_dangerous_subquadratic_evidence_summary(ROOT, SUMMARY)
        == summary
    )

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = dangerous.PressureRiccatiDangerousSubquadraticEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        dangerous.verify_pressure_riccati_dangerous_subquadratic_evidence_summary(ROOT, forged_path)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        *(Path(path) for path in dangerous.SOURCE_DEPENDENCY_PATHS),
        PROOF.relative_to(ROOT),
        RESEARCH.relative_to(ROOT),
        EVIDENCE_README.relative_to(ROOT),
        Path("tests/test_pressure_riccati_dangerous_subquadratic_storage_no_go.py"),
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


def test_documents_preserve_scope_and_next_gate() -> None:
    raw_documents = tuple(
        path.read_text() for path in (PROOF, RESEARCH, BRIDGE, CHARTER, JOURNAL, EVIDENCE_README)
    )
    for document in raw_documents:
        assert "\t" not in document
    proof, research, bridge, charter, journal, evidence = (
        " ".join(document.split()) for document in raw_documents
    )

    assert "subquadratic on kinetic-energy balls" in proof
    assert "dangerous region" in proof
    assert "quadratic boundary is not refuted" in proof
    assert "no Clay conclusion" in proof
    assert "fixed-eta local trajectory" in research
    assert "not a global regularity theorem" in research
    assert "dangerous-region subquadratic storage no-go is sealed" in bridge
    assert "subquadratic" in charter
    assert "subquadratic" in journal
    assert "existential rather than numerically certified" in evidence
