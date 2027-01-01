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

from ns_persistence.certification import euler_invariant_residual_gap as b203

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/euler_invariant_residual_gap.py"
PROOF = ROOT / "proofs/b203-euler-invariant-residual-gap.md"
RESEARCH = ROOT / "research/b203-euler-invariant-residual-gap.md"
EVIDENCE = ROOT / "research/runs/b203-euler-invariant-residual-gap"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b203-certificate.json"
SUMMARY = EVIDENCE / "b203-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "ad73d1b2ef5581b5ac5b08d70832f5a738f5a695fc1605da7a5a87381e4c4eb2"


def _certificate() -> b203.B203EulerInvariantResidualGapCertificate:
    return b203.build_b203_euler_invariant_residual_gap()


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
) -> b203.B203EulerInvariantResidualGapCertificate:
    return b203.B203EulerInvariantResidualGapCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_exact_finite_witness_reconstructs_every_factor_and_sign() -> None:
    assert b203.exact_finite_witness_vectors() == (
        (Fraction(1), Fraction(1), Fraction(1)),
        (Fraction(1), Fraction(4), Fraction(9)),
        (Fraction(1), Fraction(-2), Fraction(3)),
        (Fraction(-5), Fraction(2), Fraction(3)),
        (Fraction(-50, 7), Fraction(-1, 7), Fraction(6, 7)),
        (Fraction(-6), Fraction(-3), Fraction(2)),
        (Fraction(-80, 21), Fraction(32, 21), Fraction(-16, 63)),
        (Fraction(-11, 3), Fraction(-2, 3), Fraction(13, 3)),
        (Fraction(1, 3), Fraction(-8, 3), Fraction(7, 3)),
    )
    assert b203.exact_finite_witness_scalars() == (
        Fraction(3, 2),
        Fraction(7),
        Fraction(98),
        Fraction(794),
        Fraction(30),
        Fraction(270),
        Fraction(7),
        Fraction(54, 49),
        Fraction(60, 49),
        Fraction(202, 2401),
        Fraction(175, 303),
        Fraction(14, 3),
        Fraction(5, 9),
        Fraction(98, 3),
        Fraction(2),
        Fraction(20),
        Fraction(32, 3),
        Fraction(512, 21),
        Fraction(320, 27),
        Fraction(-160, 27),
        Fraction(1267, 81),
        Fraction(28, 81),
        Fraction(202, 81),
        Fraction(350, 9),
        Fraction(512, 21),
        Fraction(102400, 11403),
        Fraction(12800, 909),
    )


def test_full_gram_and_one_constraint_bounds_are_exact() -> None:
    witness = _certificate().mathematics.finite_witness
    residual = witness.residual_norm_squared.as_fraction()
    rho = witness.rho.as_fraction()
    denominator = (
        witness.dissipation.as_fraction()
        * witness.enstrophy.as_fraction()
        * witness.centered_action.as_fraction()
    )

    assert residual == denominator * (1 - rho)
    assert witness.gram_quadratic.as_fraction() == residual
    assert witness.first_constraint_bound.as_fraction() < residual
    assert witness.second_constraint_bound.as_fraction() < residual
    assert witness.v1.as_fraction() == (
        witness.stretching.as_fraction()
        - witness.b.as_fraction() * witness.spectral_variance_a.as_fraction()
    )
    assert witness.v2.as_fraction() == -witness.b.as_fraction() * witness.gamma.as_fraction()


def test_singular_gram_uses_pseudoinverse_and_range_dispatch() -> None:
    assert b203.exact_singular_gram_vectors() == (
        (Fraction(1), Fraction(1), Fraction()),
        (Fraction(1), Fraction(1), Fraction()),
        (Fraction(2), Fraction(1), Fraction()),
    )
    assert b203.exact_singular_gram_values() == (
        Fraction(2),
        Fraction(2),
        Fraction(2),
        Fraction(),
        Fraction(3),
        Fraction(3),
        Fraction(5),
        Fraction(9, 2),
    )
    singular = _certificate().mathematics.singular_gram

    assert singular.gram.determinant.as_fraction() == 0
    assert singular.vector_is_in_range
    assert singular.inconsistent_vector_is_rejected_by_range_condition
    assert singular.pseudoinverse_quadratic.as_fraction() < (
        singular.trial_h_norm_squared.as_fraction()
    )


def test_homochiral_covariance_is_strict_off_one_shell() -> None:
    radii = (Fraction(1), Fraction(2), Fraction(4))
    weights = (Fraction(2), Fraction(3), Fraction(1))
    total = sum(weights)
    mean_r = sum(weight * radius for weight, radius in zip(weights, radii, strict=True)) / total
    mean_r2 = sum(weight * radius**2 for weight, radius in zip(weights, radii, strict=True)) / total
    mean_r3 = sum(weight * radius**3 for weight, radius in zip(weights, radii, strict=True)) / total

    assert mean_r3 - mean_r * mean_r2 == Fraction(5) > 0
    homochiral = _certificate().mathematics.homochiral
    assert homochiral.mixed_chirality_required_for_nondegenerate_equality


def test_truth_boundary_stays_state_dependent() -> None:
    mathematics = _certificate().mathematics

    assert mathematics.consequences.state_dependent_only
    assert not mathematics.consequences.uniform_kappa_below_one
    assert mathematics.truth.exact_gram_pseudoinverse_bound_certified
    assert mathematics.truth.exact_homochiral_state_dependent_gap_certified
    assert not mathematics.truth.rational_witness_is_nse_state
    assert not mathematics.truth.uniform_rho_gap_certified
    assert not mathematics.truth.centered_action_upper_budget_certified
    assert not mathematics.truth.trajectory_history_bound_certified
    assert not mathematics.truth.continuation_certified
    assert not mathematics.truth.global_regularity_certified
    assert not mathematics.truth.clay_problem_solved
    assert not mathematics.truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("witness", "exact witness vectors drifted"),
        ("gram", "Gram determinant drifted"),
        ("singular", "singular Gram dispatch drifted"),
        ("homochiral", "Input should be True"),
        ("truth", "Input should be False"),
    ],
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "witness":
        witness = _mapping(mathematics, "finite_witness")
        u = _mapping(witness, "u")
        first = _mapping(u, "first")
        first["numerator"] = 2
    elif mutation == "gram":
        witness = _mapping(mathematics, "finite_witness")
        gram = _mapping(witness, "gram")
        g12 = _mapping(gram, "g12")
        g12["numerator"] = 29
    elif mutation == "singular":
        singular = _mapping(mathematics, "singular_gram")
        v2 = _mapping(singular, "v2")
        v2["numerator"] = 2
    elif mutation == "homochiral":
        homochiral = _mapping(mathematics, "homochiral")
        homochiral["mixed_chirality_required_for_nondegenerate_equality"] = False
    else:
        assert mutation == "truth"
        truth = _mapping(mathematics, "truth")
        truth["uniform_rho_gap_certified"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b203.build_b203_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b203.verify_b203_summary(ROOT, SUMMARY) == summary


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
            "ns_persistence.certification.euler_invariant_residual_gap",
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
            "ns_persistence.certification.euler_invariant_residual_gap",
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


def test_summary_rejects_artifact_path_and_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b203.verify_b203_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b203.verify_b203_summary(ROOT, forged)


def test_schema_and_prose_preserve_scope_and_singular_case() -> None:
    schema = b203.B203EulerInvariantResidualGapCertificate.model_json_schema()
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert schema["additionalProperties"] is False
    assert "v^T G^+v" in proof
    assert "This argument includes singular `G`" in proof
    assert "not a claim that the chosen `N` is generated by an NSE Fourier convolution" in proof
    assert "The right side is state-dependent" in research
    assert "no uniform `kappa<1`" in research
    assert "no literature-novelty claim" in research


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, SUMMARY)

    assert all(path.is_file() for path in expected)
