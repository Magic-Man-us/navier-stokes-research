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

from ns_persistence.certification import sharpened_incompressibility_depletion as b193

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/sharpened_incompressibility_depletion.py"
PROOF = ROOT / "proofs/b193-sharpened-incompressibility-depletion.md"
RESEARCH = ROOT / "research/b193-sharpened-incompressibility-depletion.md"
EVIDENCE = ROOT / "research/runs/b193-sharpened-incompressibility-depletion"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b193-certificate.json"
SUMMARY = EVIDENCE / "b193-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "7d41e1627926475d0600975661442cba3ca977697bc541914d4a2c9c94223c02"
MATHEMATICAL_SECTION_NAMES = ("source", "defect", "envelope", "continuation", "truth")


def _certificate() -> b193.B193SharpenedIncompressibilityDepletionCertificate:
    return b193.build_b193_sharpened_incompressibility_depletion(
        b193.B193DependencyPaths(root=ROOT)
    )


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
) -> b193.B193SharpenedIncompressibilityDepletionCertificate:
    return b193.B193SharpenedIncompressibilityDepletionCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_builder_verifies_sealed_b191_transitive_dependency() -> None:
    certificate = _certificate()

    assert certificate.source.sealed_b191_commit == b193.SEALED_B191_COMMIT
    assert certificate.source.b191_mathematical_sha256 == b193.B191_MATHEMATICAL_SHA256
    assert certificate.source.b191_summary_verified
    assert certificate.source.b191_certificate_parsed
    assert certificate.source.b191_transitive_closure_verified
    assert tuple(
        (item.role, item.path, item.sha256) for item in certificate.source.dependencies
    ) == (b193.EXPECTED_DEPENDENCIES)


def test_exact_hand_proof_rationals_and_identity_are_reconstructed() -> None:
    certificate = _certificate()
    defect = certificate.defect
    r = Fraction(1, 10)
    d = defect.defect_d.as_fraction()
    e = defect.defect_e.as_fraction()

    assert defect.kappa.as_fraction() == Fraction(97, 100)
    assert defect.kappa_fourth.as_fraction() == Fraction(88_529_281, 100_000_000)
    assert defect.defect_e_squared.as_fraction() == Fraction(349_281, 100_000_000)
    assert e**2 - r * (d - r) / (1 - r) == (r - e) ** 2 / (1 - r)
    assert defect.sqrt_d_upper.as_fraction() ** 2 > d
    assert defect.sqrt_e_upper.as_fraction() ** 2 > e
    assert defect.sqrt_one_plus_kappa_squared_upper.as_fraction() ** 2 > 1 + Fraction(97, 100) ** 2
    assert defect.branch_rational_upper.as_fraction() == Fraction(94_626_669, 97_656_250)
    assert defect.branch_substitution_upper.as_fraction() == Fraction(9_462_394, 9_765_625)
    assert (
        defect.branch_substitution_upper.as_fraction() < defect.branch_rational_upper.as_fraction()
    )
    assert defect.branch_rational_upper.as_fraction() < defect.kappa.as_fraction()


def test_generalized_optimizer_and_closed_endpoint_are_exact() -> None:
    certificate = _certificate()

    assert b193.generalized_delta_from_y(Fraction(2, 3)) == Fraction(354_117_124, 854_296_875)
    assert b193.generalized_envelope_from_y(Fraction(2, 3)) == 0
    assert b193.generalized_product_coefficient_from_y(Fraction(2, 3)) == Fraction(
        42_187_500, 88_529_281
    )
    assert certificate.envelope.monotone_product_coefficient.as_fraction() == Fraction(
        100_000_000, 88_529_281
    )
    assert certificate.continuation.high_product_limit.as_fraction() == Fraction(
        88_529_281, 100_000_000
    )
    assert certificate.truth.closed_small_data_endpoint_continuation_certified
    assert "dp_dtau(0)<0" in certificate.continuation.equality_endpoint


@pytest.mark.parametrize("value", (Fraction(), Fraction(1), Fraction(-1, 2), Fraction(3, 2)))
def test_generalized_helpers_reject_values_outside_the_open_domain(value: Fraction) -> None:
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b193.generalized_delta_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b193.generalized_envelope_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b193.generalized_product_coefficient_from_y(value)


def test_global_nonstrict_centered_bound_and_strict_endpoint_envelope_are_distinct() -> None:
    certificate = _certificate()
    zero = Fraction()
    endpoint_theta = -3 * certificate.envelope.critical_delta.as_fraction()

    assert zero <= zero
    assert not zero < zero
    assert certificate.envelope.statewise_bound.startswith("theta<=")
    assert endpoint_theta < b193.generalized_envelope_from_y(b193.CRITICAL_Y)
    assert "interior_maximum_when_q=delta" in certificate.envelope.strict_envelope


def test_resigned_defect_and_truth_forgeries_are_rejected() -> None:
    payload = _certificate_payload()
    defect = _section(payload, "defect")
    _section(defect, "kappa")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="sharp defect ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    defect = _section(payload, "defect")
    _section(defect, "branch_substitution_upper")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="sharp defect ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first_dependency = dependencies[0]
    assert isinstance(first_dependency, dict)
    first_dependency["sha256"] = "0" * 64
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    _section(payload, "truth")["all_data_continuation_certified"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("truth", "all_data_continuation_certified")


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b193.build_b193_summary(
        ROOT, (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, Path(__file__))
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b193.verify_b193_summary(b193.B193DependencyPaths(root=ROOT), SUMMARY) == summary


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
            "ns_persistence.certification.sharpened_incompressibility_depletion",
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
            "ns_persistence.certification.sharpened_incompressibility_depletion",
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


def test_summary_rejects_hash_path_missing_and_transitive_b191_forgery(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b193.verify_b193_summary(b193.B193DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b193.verify_b193_summary(b193.B193DependencyPaths(root=ROOT), forged)

    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    b191_source = (
        standalone / "src/ns_persistence/certification/centered_incompressibility_depletion.py"
    )
    b191_source.write_bytes(b191_source.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="B191 summary artifact digest mismatch: python_source"):
        b193.verify_b193_summary(
            b193.B193DependencyPaths(root=standalone), standalone / SUMMARY.relative_to(ROOT)
        )


def test_proof_and_research_preserve_scope_and_endpoint_logic() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "wrongly assert `0<0`" in proof
    assert "theta<M_k(p)" in proof
    assert "not an all-data theorem" in proof
    assert "not a Clay-problem claim" in proof
    assert "exact rational contradiction" in research
    assert "makes no Clay conclusion" in research
