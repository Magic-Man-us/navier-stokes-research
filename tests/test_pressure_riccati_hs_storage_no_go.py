from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import cast

import pytest
from pydantic import ValidationError

from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous
from ns_persistence.certification import pressure_riccati_hs_storage_no_go as hs

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/pressure-riccati-hs-storage-no-go.md"
RESEARCH = ROOT / "research/pressure-riccati-hs-storage-no-go.md"
DESIGN = ROOT / "research/pressure-riccati-hs-storage-no-go-python-design.md"
FINDINGS = ROOT / "research/pressure-riccati-hs-storage-no-go-python-findings.md"
EVIDENCE = ROOT / "research/runs/pressure-riccati-hs-storage-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "pressure-riccati-hs-storage-no-go.json"
SUMMARY = EVIDENCE / "pressure-riccati-hs-storage-no-go-summary.json"
MODULE_NAME = "ns_persistence.certification.pressure_riccati_hs_storage_no_go"


def _parameters(
    *,
    sobolev_order: Fraction = Fraction(2),
    alpha: Fraction = Fraction(7, 4),
    theta: Fraction = Fraction(3),
    frequency_base: hs.FrequencyBase = 2,
) -> hs.ScalingExponentParameters:
    return hs.ScalingExponentParameters(
        sobolev_order=sobolev_order,
        alpha=alpha,
        theta=theta,
        viscosity=Fraction(2, 3),
        frequency_base=frequency_base,
    )


def test_localized_and_fourier_sources_are_authenticated_transitively() -> None:
    certificate = hs.build_pressure_riccati_hs_storage_no_go()

    assert certificate.source.localized_source_mathematical_sha256 == hs.LOCALIZED_SOURCE_SHA256
    assert certificate.source.fourier_source_mathematical_sha256 == hs.FOURIER_SOURCE_SHA256
    assert certificate.source.localized_source_summary_required
    assert certificate.source.fourier_source_summary_required
    assert certificate.source.localized_source_transitive_closure_required
    assert certificate.source.fourier_source_transitive_closure_required
    paths = set(hs.SOURCE_DEPENDENCY_PATHS)
    assert hs.LOCALIZED_SOURCE_SUMMARY_PATH in paths
    assert hs.FOURIER_SOURCE_SUMMARY_PATH in paths
    assert (
        "src/ns_persistence/certification/pressure_riccati_localized_dangerous_storage_no_go.py"
        in paths
    )
    assert "src/ns_persistence/certification/pressure_riccati_depletion_no_go.py" in paths


def test_two_scale_witness_reconstructs_every_exact_invariant() -> None:
    witness = hs.build_pressure_riccati_hs_storage_no_go().witness
    assert witness.dimensional_observable_normalization == "per_torus_volume"
    expected = (
        (witness.kinetic_energy, Fraction(37, 3)),
        (witness.enstrophy, Fraction(45, 2)),
        (witness.palinstrophy, Fraction(195)),
        (witness.stretching, Fraction(7, 2)),
        (witness.pressure_numerator, Fraction(150_377, 546)),
        (witness.viscous_numerator, Fraction(2)),
        (witness.r, Fraction(7, 45)),
        (witness.h, Fraction(150_377, 12_285)),
        (witness.g, Fraction(194, 135)),
    )

    assert witness.scale_multiplier.as_fraction() == Fraction(-1, 6)
    assert witness.scale_factor == 3
    assert witness.signed_mode_count == 20
    assert witness.pressure_source_zero_mode
    assert witness.contains_authenticated_connected_rank_three_subfield
    for observed, value in expected:
        assert observed.as_fraction() == value


def test_two_scale_field_is_structurally_valid_and_pressure_source_has_zero_mode() -> None:
    field = hs._two_scale_field()

    assert len(field) == 20
    hs._validate_two_scale_field(field)
    assert instantaneous._pressure_source(field).get((0, 0, 0), instantaneous.ZERO) == (
        instantaneous.ZERO
    )
    damaged = dict(field)
    damaged.pop(next(iter(damaged)))
    with pytest.raises(ValueError, match="support drifted"):
        hs._validate_two_scale_field(damaged)


def test_machine_and_analytic_truth_are_separated() -> None:
    certificate = hs.build_pressure_riccati_hs_storage_no_go()

    assert certificate.compactification.evidence_kind == "analytic_proof_not_finite_enclosure"
    assert certificate.uniform_interval.common_rescaled_interval_analytic
    assert certificate.uniform_interval.uniform_h3_observable_continuity
    assert certificate.uniform_interval.local_constants_existential
    assert not certificate.uniform_interval.numerical_common_interval_certified
    assert not certificate.truth_boundary.finite_compact_witness_constructed
    assert not certificate.truth_boundary.numerical_localization_scale_certified
    assert not certificate.truth_boundary.numerical_uniform_continuity_modulus_certified


def test_exact_rational_exponents_and_perfect_power_sample() -> None:
    values = hs.exact_hs_scaling_values(_parameters())

    assert values.frequency_power == 4
    assert values.frequency == 16
    assert values.eta.as_fraction() == Fraction(1, 128)
    assert values.hs_squared_exponent.as_fraction() == Fraction(-1, 2)
    assert values.integrated_margin_exponent.as_fraction() == Fraction(1, 4)
    assert values.hs_squared_factor.as_fraction() == Fraction(1, 4)
    assert values.integrated_growth_factor.as_fraction() == Fraction(2)
    assert values.endpoint_hs_norms_shrink
    assert values.adverse_integral_diverges


def test_exact_source_margin_uses_arbitrary_fixed_theta() -> None:
    parameters = _parameters(theta=Fraction(10**6), frequency_base=100)
    values = hs.exact_hs_scaling_values(parameters)
    n = values.frequency
    eta = values.eta.as_fraction()
    nu = parameters.viscosity
    r = Fraction(7, 45)
    h = Fraction(150_377, 12_285)
    g = Fraction(194, 135)
    bracket = g + eta * (h - parameters.theta * r**2)

    assert values.source_bracket.as_fraction() == bracket
    assert values.source_bracket_positive
    assert values.physical_amplitude.as_fraction() == nu * eta * n
    assert values.physical_r.as_fraction() == nu * eta * n**2 * r
    assert values.physical_candidate_margin.as_fraction() == nu**2 * eta * n**4 * bracket
    assert values.integrated_margin_per_rescaled_time.as_fraction() == nu * eta * n**2 * bracket


@pytest.mark.parametrize(
    ("updates", "message"),
    (
        ({"sobolev_order": Fraction(5, 2)}, "less than 5/2"),
        ({"sobolev_order": Fraction(2), "alpha": Fraction(3, 2)}, "strictly above"),
        ({"alpha": Fraction(2)}, "less than 2"),
        ({"alpha": Fraction(0)}, "greater than 0"),
        ({"frequency_base": 1}, "greater than 1"),
        ({"sobolev_order": cast(Fraction, True)}, "instance of Fraction"),
        ({"theta": cast(Fraction, "3")}, "instance of Fraction"),
    ),
)
def test_parameter_boundary_fails_closed(updates: dict[str, object], message: str) -> None:
    payload: dict[str, object] = {
        "sobolev_order": Fraction(2),
        "alpha": Fraction(7, 4),
        "theta": Fraction(3),
        "viscosity": Fraction(2, 3),
        "frequency_base": 2,
    }
    payload.update(updates)
    with pytest.raises(ValidationError, match=message):
        hs.ScalingExponentParameters.model_validate(payload)


def test_parameter_and_rational_models_reject_extra_or_noncanonical_input() -> None:
    payload = _parameters().model_dump()
    payload["unexpected"] = 1
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        hs.ScalingExponentParameters.model_validate(payload)
    with pytest.raises(ValidationError, match="must be reduced"):
        hs.ExactRational(numerator=2, denominator=4)


def test_storage_and_truth_boundaries_are_exact() -> None:
    certificate = hs.build_pressure_riccati_hs_storage_no_go()
    truth = certificate.truth_boundary

    assert certificate.no_go.either_endpoint_orientation_refuted
    assert certificate.storage.uniformly_bounded_on_one_whole_local_hs_ball
    assert truth.hs_below_five_halves_locally_bounded_endpoint_storage_refuted
    assert not truth.s_equals_five_halves_refuted
    assert not truth.storage_unbounded_on_every_hs_ball_below_five_halves_refuted
    assert not truth.n_dependent_storage_refuted
    assert not truth.history_term_refuted
    assert not truth.fixed_positive_physical_horizon_refuted
    assert not truth.tao_filter_passed
    assert not truth.continuation_norm_controlled
    assert not truth.clay_problem_solved


def test_semantic_mutation_fails_even_with_recomputed_digest() -> None:
    certificate = hs.build_pressure_riccati_hs_storage_no_go()
    payload = certificate.model_dump()
    payload["scaling"]["jacobian"] = "dx=n^-2*dy"
    mathematics = {name: payload[name] for name in hs.MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, separators=(",", ":")).encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        hs.PressureRiccatiHsStorageNoGoCertificate.model_validate(payload)

    payload = certificate.model_dump()
    payload["truth_boundary"]["tao_filter_passed"] = True
    with pytest.raises(ValidationError):
        hs.PressureRiccatiHsStorageNoGoCertificate.model_validate(payload)


def test_certificate_rebuilds_byte_for_byte() -> None:
    certificate = hs.build_pressure_riccati_hs_storage_no_go()

    assert certificate.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()


def test_summary_rebuilds_and_rejects_hash_and_order_mutation(tmp_path: Path) -> None:
    summary = hs.build_pressure_riccati_hs_evidence_summary(ROOT)

    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((artifact.role, artifact.path) for artifact in summary.artifacts) == (
        hs.EXPECTED_EVIDENCE_ARTIFACTS
    )
    assert hs.verify_pressure_riccati_hs_evidence_summary(ROOT, SUMMARY) == summary

    payload = summary.model_dump()
    payload["artifacts"][0]["sha256"] = "0" * 64
    forged = hs.PressureRiccatiHsEvidenceSummary.model_validate(payload)
    forged_path = tmp_path / "forged-summary.json"
    forged_path.write_text(forged.model_dump_json(indent=2) + "\n")
    with pytest.raises(ValueError, match="does not match repository bytes"):
        hs.verify_pressure_riccati_hs_evidence_summary(ROOT, forged_path)

    payload = summary.model_dump()
    payload["artifacts"] = tuple(reversed(payload["artifacts"]))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        hs.PressureRiccatiHsEvidenceSummary.model_validate(payload)


def test_clean_copied_tree_replays_certificate_and_summary(tmp_path: Path) -> None:
    copied_root = tmp_path / "packet"
    shutil.copytree(ROOT / "src/ns_persistence", copied_root / "src/ns_persistence")
    relative_paths = (
        *(Path(path) for path in hs.SOURCE_DEPENDENCY_PATHS),
        PROOF.relative_to(ROOT),
        RESEARCH.relative_to(ROOT),
        DESIGN.relative_to(ROOT),
        FINDINGS.relative_to(ROOT),
        EVIDENCE_README.relative_to(ROOT),
        Path("tests/test_pressure_riccati_hs_storage_no_go.py"),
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


def test_documents_preserve_scope_and_evidence_boundaries() -> None:
    documents = tuple(
        path.read_text() for path in (PROOF, RESEARCH, DESIGN, FINDINGS, EVIDENCE_README)
    )
    for document in documents:
        assert "\t" not in document
    proof, research, design, findings, evidence = (
        " ".join(document.split()) for document in documents
    )

    assert "0<=s<5/2" in proof
    assert "G(w)=194/135" in proof
    assert "analytic-only" in proof
    assert "does not pass the Tao filter" in proof
    assert "n-independent" in research
    assert "history terms remain outside" in research
    assert "least common multiple" in design
    assert "No equivalent exact composite" in findings
    assert "analytic theorem" in evidence
