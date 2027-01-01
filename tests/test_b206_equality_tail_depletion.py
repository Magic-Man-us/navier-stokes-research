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

from ns_persistence.certification import equality_tail_depletion as b206

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/equality_tail_depletion.py"
PROOF = ROOT / "proofs/b206-equality-tail-depletion.md"
RESEARCH = ROOT / "research/b206-equality-tail-depletion.md"
EVIDENCE = ROOT / "research/runs/b206-equality-tail-depletion"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b206-certificate.json"
SUMMARY = EVIDENCE / "b206-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "e67b01c89f832717e3145b47615a3f648594e1f073137609648f3b89da2a671e"


def _certificate() -> b206.B206EqualityTailDepletionCertificate:
    return b206.build_b206_equality_tail_depletion()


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


def _validate_certificate(payload: JsonObject) -> b206.B206EqualityTailDepletionCertificate:
    return b206.B206EqualityTailDepletionCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_low_pair_geometry_and_full_selected_rate_are_exact() -> None:
    assert b206.exact_low_pair_vectors()[:4] == (
        (Fraction(1), Fraction(), Fraction()),
        (Fraction(1), Fraction(2), Fraction()),
        (Fraction(), Fraction(-2), Fraction()),
        (Fraction(1), Fraction(4), Fraction()),
    )
    assert b206.exact_low_pair_values() == (
        Fraction(1),
        Fraction(4),
        Fraction(5),
        Fraction(4),
        Fraction(9),
        Fraction(17),
        Fraction(1),
        Fraction(17),
        Fraction(-4),
        Fraction(20),
        Fraction(16),
        Fraction(5),
        Fraction(40),
    )
    mathematics = _certificate().mathematics

    assert "standard_2pi_periodic_cubic_torus" in mathematics.setting.hypothesis
    assert "kappa_k=k_in_Z3" in mathematics.setting.reverse_heat_data
    assert mathematics.low_output_rate.selected_rate == "sigma=m+2r"
    assert mathematics.low_output_rate.exact_equation.endswith("=-(2nu/A0)*(r-m)*a_r*v_k0")
    assert "forces_a_r=0" in mathematics.low_output_rate.empty_rate_dispatch
    assert mathematics.pair_geometry.product_bound == "mu_p*mu_q>=r^2"
    assert "r>=2m" in mathematics.pair_geometry.band_bound


def test_ordered_symmetrization_has_exact_factor_and_projection() -> None:
    vectors = b206.exact_low_pair_vectors()
    assert vectors[4:] == (
        (Fraction(2), Fraction(-1), Fraction()),
        (Fraction(1), Fraction(), Fraction(1)),
        (Fraction(), Fraction(-4), Fraction(-2)),
        (Fraction(), Fraction(5), Fraction()),
        (Fraction(), Fraction(1), Fraction(-2)),
        (Fraction(), Fraction(1), Fraction(-2)),
    )
    witness = _certificate().mathematics.pair_witness

    assert witness.symmetrized_norm_squared.as_fraction() == Fraction(5)
    assert witness.symmetrized_bound_squared.as_fraction() == Fraction(40)
    assert (
        witness.symmetrized_norm_squared.as_fraction()
        <= witness.symmetrized_bound_squared.as_fraction()
    )
    assert "(1/2)*sum_ordered" in (
        _certificate().mathematics.ordered_symmetrization.ordered_sum_conversion
    )
    assert "actual_B_values_are_i_times" in (
        _certificate().mathematics.ordered_symmetrization.witness_storage
    )


def test_lattice_counts_and_three_square_slicing_are_exact() -> None:
    assert b206.exact_lattice_count_witness() == (48, 16, 24, 8, 4, 8, 4, 4, 48)
    lattice = _certificate().mathematics.lattice_witness

    assert lattice.parity_selected_at_17 < lattice.r3_at_17
    assert lattice.sliced_r3_at_17 == lattice.r3_at_17
    assert lattice.r3_at_20 == 24
    assert _certificate().mathematics.lattice_count.two_square_formula == (
        "r_2(n)<=4*d(n)_for_n>=1_and_r_2(0)=1"
    )


def test_selected_pair_recurrence_keeps_exact_two_nu_factor() -> None:
    assert b206.exact_recurrence_witness() == (
        Fraction(1, 2),
        Fraction(2),
        Fraction(10),
        Fraction(1),
        Fraction(4),
        Fraction(1),
        Fraction(5),
        Fraction(48),
        Fraction(1, 16),
        Fraction(1, 32),
    )
    mathematics = _certificate().mathematics
    recurrence = mathematics.selected_pair_recurrence
    witness = mathematics.recurrence_witness

    assert "(2nu*c_T*abs(v_k0)" in recurrence.ordered_count_bound
    assert "(2nu*c_T*abs(v_k0)" in recurrence.r3_count_bound
    assert witness.two_nu_r3_lower_bound.as_fraction() == (
        2 * witness.nu_r3_lower_bound.as_fraction()
    )
    assert witness.coarse_r3_count.as_fraction() == Fraction(48)
    assert not recurrence.uniform_constant_claimed


def test_exponent_iteration_witness_gains_every_inverse_power() -> None:
    assert b206.exact_iteration_witness() == (
        Fraction(1, 4),
        Fraction(3),
        Fraction(12),
        Fraction(3),
    )
    bootstrap = _certificate().mathematics.weighted_tail_bootstrap

    assert "beta+1/2-epsilon" in bootstrap.one_step
    assert bootstrap.finite_iteration == (
        "fix_epsilon=1/4_then_4N_iterations_from_beta=0_give_beta=N"
    )
    assert bootstrap.same_eta_retained
    assert "C_N_and_R_N" in bootstrap.conclusion


def test_scalar_sequence_is_terminal_only_and_violates_recurrence() -> None:
    scalar = _certificate().mathematics.scalar_boundary
    truth = _certificate().mathematics.truth

    assert scalar.sequence == (
        "a_r=exp(-2eta*r-sqrt(r))_on_admissible_Stokes_shells_and_zero_off_spectrum_h_r=0"
    )
    assert "sum_(r>=1)_exp(-sqrt(r))_is_finite" in scalar.terminal_moment
    assert "r^N*exp(-sqrt(r))_is_bounded" in scalar.terminal_decay
    assert "<=exp(-eta*m)" in scalar.selected_ratio_bound
    assert scalar.violates_recurrence
    assert not scalar.compatible_with_full_rate_identity
    assert truth.scalar_sequence_satisfies_terminal_conditions_only
    assert not truth.scalar_sequence_satisfies_selected_recurrence
    assert not truth.full_coupled_recurrence_forces_finite_support


def test_high_output_geometry_exhibits_the_counting_loss() -> None:
    assert b206.exact_high_output_vectors() == (
        (Fraction(), Fraction(4), Fraction()),
        (Fraction(1), Fraction(), Fraction()),
        (Fraction(-1), Fraction(4), Fraction()),
        (Fraction(2), Fraction(-4), Fraction()),
    )
    assert b206.exact_high_output_values() == (
        Fraction(16),
        Fraction(1),
        Fraction(1),
        Fraction(17),
        Fraction(18),
        Fraction(-1),
        Fraction(20),
        Fraction(24),
        Fraction(64),
        Fraction(5, 32),
    )
    high = _certificate().mathematics.high_output

    assert high.exact_equation.endswith("=(2nu/A0)*(rho-m)*a_m*v_k")
    assert "2sqrt(rho)" in high.symmetrization
    assert "cancels_the_rho-m_gain" in high.asymptotic_loss
    assert "no_additional_inverse_power" in high.conclusion


def test_truth_boundary_stops_before_infinite_support_rigidity() -> None:
    truth = _certificate().mathematics.truth

    assert truth.exact_low_output_rate_equation_certified
    assert truth.exact_pair_geometry_certified
    assert truth.exact_ordered_symmetrization_certified
    assert truth.exact_lattice_count_bound_certified
    assert truth.exact_selected_pair_recurrence_certified
    assert truth.all_inverse_power_tail_depletion_certified
    assert not truth.infinite_support_rigidity_certified
    assert not truth.uniform_constants_certified
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("pair", "exact pair vectors drifted"),
        ("lattice", "lattice-count witness drifted"),
        ("recurrence", "recurrence witness drifted"),
        ("iteration", "iteration witness drifted"),
        ("high", "high-output values drifted"),
        ("coefficient_product", "Input should be"),
        ("pair_factor", "Input should be"),
        ("scalar", "Input should be False"),
        ("truth", "Input should be False"),
    ],
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "pair":
        witness = _mapping(mathematics, "pair_witness")
        output = _mapping(witness, "output")
        _mapping(output, "first")["numerator"] = 2
    elif mutation == "lattice":
        witness = _mapping(mathematics, "lattice_witness")
        witness["r3_at_17"] = 47
    elif mutation == "recurrence":
        witness = _mapping(mathematics, "recurrence_witness")
        _mapping(witness, "two_nu_r3_lower_bound")["denominator"] = 15
    elif mutation == "iteration":
        witness = _mapping(mathematics, "iteration_witness")
        _mapping(witness, "steps")["numerator"] = 11
    elif mutation == "high":
        witness = _mapping(mathematics, "high_output_witness")
        _mapping(witness, "r3_count")["numerator"] = 25
    elif mutation == "coefficient_product":
        recurrence = _mapping(mathematics, "selected_pair_recurrence")
        recurrence["shell_coefficient_bound"] = "abs(v_p)<=sqrt(a_mu_p*a_mu_q)/c_T"
    elif mutation == "pair_factor":
        ordered = _mapping(mathematics, "ordered_symmetrization")
        ordered["pair_bound"] = "norm(B_k0(v_p,v_q)+B_k0(v_q,v_p))<=sqrt(m)*abs(v_p)*abs(v_q)"
    elif mutation == "scalar":
        scalar = _mapping(mathematics, "scalar_boundary")
        scalar["compatible_with_full_rate_identity"] = True
    else:
        assert mutation == "truth"
        truth = _mapping(mathematics, "truth")
        truth["infinite_support_rigidity_certified"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_is_strict_and_rejects_unreduced_rationals() -> None:
    certificate = _certificate()
    assert certificate.__class__.model_config["frozen"] is True
    assert certificate.__class__.model_config["strict"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b206.B206EqualityTailDepletionCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        b206.ExactRational.model_validate({"numerator": 2, "denominator": 4}, strict=True)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b206.build_b206_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b206.verify_b206_summary(ROOT, SUMMARY) == summary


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
            "ns_persistence.certification.equality_tail_depletion",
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
            "ns_persistence.certification.equality_tail_depletion",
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


def test_summary_verifies_in_root_containing_only_b206_artifacts(tmp_path: Path) -> None:
    standalone = tmp_path / "b206-only"
    for _, relative_path in b206.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    summary = standalone / SUMMARY.relative_to(ROOT)
    shutil.copy2(SUMMARY, summary)

    assert not (
        standalone / "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py"
    ).exists()
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.equality_tail_depletion",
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
        b206.verify_b206_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b206.verify_b206_summary(ROOT, forged)


def test_proof_and_research_preserve_corrected_scope() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "\\frac{2\\nu c_{\\mathbb T}|v_{k_0}|}{A_0\\sqrt m}" in proof
    assert "r_3(m+4r)" in proof
    assert "4N" in proof
    assert "does not satisfy the selected-pair recurrence" in proof
    assert "terminal scalar conditions alone" in research
    assert "full coupled recurrence may still force finite support" in research
    assert "No uniform constants" in research
    assert "no infinite-support rigidity" in research
    assert "no continuation" in research
    assert "no Clay result" in research
    assert "no literature-novelty claim" in research


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, SUMMARY)

    assert all(path.is_file() for path in expected)
