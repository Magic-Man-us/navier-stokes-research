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
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import euclidean_centered_transfer_no_go as b194

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/euclidean_centered_transfer_no_go.py"
PROOF = ROOT / "proofs/b194-euclidean-centered-transfer-no-go.md"
RESEARCH = ROOT / "research/b194-euclidean-centered-transfer-no-go.md"
EVIDENCE = ROOT / "research/runs/b194-euclidean-centered-transfer-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b194-certificate.json"
SUMMARY = EVIDENCE / "b194-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "8991f7d6ee567d1f710bf0340220e093c61a32e494b3f38af770fcd01150429d"
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "field",
    "invariants",
    "centered_transfer",
    "scaling",
    "absorption_no_go",
    "truth",
)


def _certificate() -> b194.B194EuclideanCenteredTransferNoGoCertificate:
    return b194.build_b194_euclidean_centered_transfer_no_go(b194.B194DependencyPaths(root=ROOT))


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _resign_raw_mathematics(payload: JsonObject) -> None:
    mathematical_payload = {name: payload[name] for name in MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematical_payload, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def _validate_certificate(
    payload: JsonObject,
) -> b194.B194EuclideanCenteredTransferNoGoCertificate:
    return b194.B194EuclideanCenteredTransferNoGoCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_independent_gaussian_calculus_reconstructs_all_six_invariants() -> None:
    certificate = _certificate()
    invariants = certificate.invariants

    assert invariants.kinetic_ratio.as_fraction() == Fraction(8_013, 65_536)
    assert invariants.enstrophy_ratio.as_fraction() == Fraction(87_129, 65_536)
    assert invariants.dissipation_ratio.as_fraction() == Fraction(1_316_919, 32_768)
    assert invariants.third_stokes_ratio.as_fraction() == Fraction(24_430_743, 32_768)
    assert invariants.stretching_ratio.as_fraction() == Fraction(185, 7_776)
    assert invariants.nonlinear_palinstrophy_ratio.as_fraction() == Fraction(238, 243)
    assert certificate.source.b182_source_rehashed
    assert certificate.source.independent_polynomial_reconstruction
    assert certificate.source.no_b182_runtime_import


def test_exact_centered_transfer_and_ray_margin_are_reconstructed() -> None:
    centered = _certificate().centered_transfer

    assert centered.x.as_fraction() == Fraction(438_973, 29_043)
    assert centered.beta.as_fraction() == Fraction(8_143_581, 438_973)
    assert centered.variance.as_fraction() == Fraction(43_816_728_254, 12_749_092_839)
    assert centered.centered_t_ratio.as_fraction() == Fraction(139_981_483, 225_838_368)
    assert centered.ray_c.as_fraction() == Fraction(1_119_851_864, 16_118_865)
    assert centered.ray_r_flux.as_fraction() == Fraction(245_792_366_147_836, 12_159_142_090_485)
    assert centered.ray_r_flux_minus_twenty.as_fraction() > 0
    assert centered.ray_r_flux.as_fraction() > 20


def test_critical_scaling_and_rational_absorption_threshold_are_exact() -> None:
    certificate = _certificate()
    scaling = certificate.scaling
    c1 = Fraction(7, 3)
    epsilon = Fraction(1, 5)
    threshold = b194.rational_sufficient_scale(c1, epsilon)

    assert scaling.energy_over_variance_rational.as_fraction() == Fraction(
        1_110_815_709_969_231, 2_871_573_102_854_144
    )
    assert scaling.ray_energy_remainder_rational.as_fraction() == (
        b194.RAY_AMPLITUDE_SQUARED * b194.ENERGY_OVER_VARIANCE_RATIONAL
    )
    assert threshold > 0
    assert (
        3 * c1 * b194.RAY_ENERGY_REMAINDER_RATIONAL / threshold
        == b194.RAY_R_FLUX_MINUS_TWO + epsilon
    )
    assert certificate.absorption_no_go.does_not_refute_plus_epsilon_or_young


@pytest.mark.parametrize(
    ("c1", "epsilon", "message"),
    (
        (Fraction(-1), Fraction(1), "C1 must be nonnegative"),
        (Fraction(), Fraction(), "epsilon must satisfy"),
        (Fraction(), Fraction(2), "epsilon must satisfy"),
        (Fraction(), Fraction(3), "epsilon must satisfy"),
    ),
)
def test_absorption_threshold_rejects_out_of_scope_parameters(
    c1: Fraction, epsilon: Fraction, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        b194.rational_sufficient_scale(c1, epsilon)


def test_resigned_mathematical_and_truth_forgeries_are_rejected() -> None:
    payload = _certificate_payload()
    invariants = _section(payload, "invariants")
    _section(invariants, "third_stokes_ratio")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="invariant reconstruction drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    centered = _section(payload, "centered_transfer")
    _section(centered, "ray_r_flux")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="centered-transfer ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    _section(payload, "truth")["finite_lambda_periodic_centered_transfer_certified"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "truth",
        "finite_lambda_periodic_centered_transfer_certified",
    )

    payload = _certificate_payload()
    _section(payload, "source")["b182_source_sha256"] = "0" * 64
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("source", "b182_source_sha256")


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b194.build_b194_summary(
        ROOT, (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, Path(__file__))
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b194.verify_b194_summary(b194.B194DependencyPaths(root=ROOT), SUMMARY) == summary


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
            "ns_persistence.certification.euclidean_centered_transfer_no_go",
            "build",
            ".",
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
            "ns_persistence.certification.euclidean_centered_transfer_no_go",
            "summary",
            ".",
            str(PROOF.relative_to(ROOT)),
            str(RESEARCH.relative_to(ROOT)),
            str(EVIDENCE_README.relative_to(ROOT)),
            str(certificate.relative_to(standalone)),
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


def test_summary_rejects_own_and_b182_dependency_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b194.verify_b194_summary(b194.B194DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b194.verify_b194_summary(b194.B194DependencyPaths(root=ROOT), forged)

    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    b182_source = standalone / b194.B182_SOURCE_PATH
    b182_source.write_bytes(b182_source.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="B182 source dependency drifted"):
        b194.verify_b194_summary(
            b194.B194DependencyPaths(root=standalone), standalone / SUMMARY.relative_to(ROOT)
        )


def test_proof_and_research_preserve_scope_and_coefficient_boundary() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "`2-epsilon` coefficient" in proof
    assert "does not refute estimates with an arbitrarily enlarged" in proof
    assert "does not certify periodized `Q3` or `T` image tails" in proof
    assert "No trajectory or history has been constructed or excluded" in research
    assert "Nothing here proves all-data continuation" in research
