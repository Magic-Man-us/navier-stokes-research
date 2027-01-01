from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import centered_incompressibility_depletion as b191

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/centered_incompressibility_depletion.py"
PROOF = ROOT / "proofs/b191-centered-incompressibility-depletion.md"
RESEARCH = ROOT / "research/b191-centered-incompressibility-depletion.md"
EVIDENCE = ROOT / "research/runs/b191-centered-incompressibility-depletion"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b191-certificate.json"
SUMMARY = EVIDENCE / "b191-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "27b4e2d05d7b0e39b485094eef08343bfb09e8e342cbe89d9c344dd0dfc97a4b"
EXPECTED_EXTERNAL_EVIDENCE_HASHES: tuple[tuple[b191.EvidenceRole, str], ...] = (
    ("python_source", "e9a917bca37c6455584228f895b1ac45c3947e65766801bd4b319ab6a05c95f4"),
    ("proof", "c0b1cafe6d4b3324e9b847af224ac45b699e30cfa600a6afe1fdda043d6f4511"),
    (
        "research_record",
        "1e82e18ea56375b90733eade60de1985cb65897c1581ac5b1fc7cd49da18ac46",
    ),
    (
        "evidence_readme",
        "7eccaf91b1fc51f16cd1845f1faff3ce8978e342c837292552f33819966bc9bb",
    ),
    ("certificate", "91326229ad490b1388e137e78adc396d17d25b2a832c2107cd605278dec74980"),
)
MATHEMATICAL_SECTION_NAMES = ("source", "defect", "envelope", "continuation", "truth")


def _certificate() -> b191.B191CenteredIncompressibilityDepletionCertificate:
    return b191.build_b191_centered_incompressibility_depletion(b191.B191DependencyPaths(root=ROOT))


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
) -> b191.B191CenteredIncompressibilityDepletionCertificate:
    return b191.B191CenteredIncompressibilityDepletionCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_builder_verifies_b190_standalone_dependency_and_exact_hashes() -> None:
    certificate = _certificate()

    assert certificate.source.b190_mathematical_sha256 == b191.B190_MATHEMATICAL_SHA256
    assert certificate.source.b190_summary_verified
    assert certificate.source.b190_certificate_parsed
    assert (
        tuple(
            (dependency.role, dependency.path, dependency.sha256)
            for dependency in certificate.source.dependencies
        )
        == b191.EXPECTED_DEPENDENCIES
    )


def test_exact_defect_certificate_is_strict() -> None:
    certificate = _certificate()
    defect = certificate.defect

    assert defect.kappa.as_fraction() == Fraction(49, 50)
    assert defect.kappa_fourth.as_fraction() == Fraction(5_764_801, 6_250_000)
    assert defect.defect_d.as_fraction() == Fraction(485_199, 6_250_000)
    assert defect.square_comparison_left.as_fraction() == Fraction(5_822_388, 6_250_000)
    assert defect.square_comparison_right.as_fraction() == Fraction(2_401, 2_500)
    assert (
        defect.square_comparison_left.as_fraction() < defect.square_comparison_right.as_fraction()
    )


def test_generalized_optimizer_and_thresholds_are_exact() -> None:
    y = Fraction(2, 3)

    assert b191.generalized_delta_from_y(y) == Fraction(5_903_156_224, 13_668_750_000)
    assert b191.generalized_envelope_from_y(y) == 0
    assert b191.generalized_product_coefficient_from_y(y) == Fraction(10_546_875, 23_059_204)
    assert b191.coupling_from_y(y) == 0
    certificate = _certificate()
    assert certificate.envelope.monotone_product_coefficient.as_fraction() == Fraction(
        6_250_000, 5_764_801
    )
    assert certificate.envelope.monotone_envelope.as_fraction() == Fraction(92_236_816, 168_750_000)
    assert certificate.continuation.high_product_limit.as_fraction() == Fraction(
        5_764_801, 6_250_000
    )


@pytest.mark.parametrize("value", (Fraction(), Fraction(1), Fraction(-1, 2), Fraction(3, 2)))
def test_generalized_helpers_reject_values_outside_the_open_domain(value: Fraction) -> None:
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b191.generalized_delta_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b191.generalized_envelope_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b191.generalized_product_coefficient_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b191.coupling_from_y(value)


def test_endpoint_and_truth_boundary_are_explicit() -> None:
    certificate = _certificate()

    assert certificate.truth.closed_small_data_endpoint_continuation_certified
    assert certificate.truth.sharp_kappa_certified is False
    assert certificate.truth.all_data_continuation_certified is False
    assert certificate.truth.clay_problem_solved is False
    assert "dp_dtau(0)<0" in certificate.continuation.equality_endpoint
    assert "does_not_close_all_data" in certificate.continuation.high_product_no_go


def test_one_shell_shear_uses_nonstrict_centered_bound_and_strict_envelope() -> None:
    certificate = _certificate()
    zero = Fraction()
    endpoint_theta = -3 * certificate.envelope.critical_delta.as_fraction()

    assert zero <= zero
    assert not zero < zero
    assert "realizes_0<=0_not_0<0" in certificate.envelope.one_shell_shear_regression
    assert certificate.envelope.statewise_bound.startswith("theta<=")
    assert endpoint_theta == -3 * b191.generalized_delta_from_y(b191.CRITICAL_Y)
    assert endpoint_theta < b191.generalized_envelope_from_y(b191.CRITICAL_Y)
    assert "interior_maximum_when_q=delta" in certificate.envelope.strict_envelope


def test_resigned_forgery_of_exact_defect_or_truth_is_rejected() -> None:
    payload = _certificate_payload()
    defect = _section(payload, "defect")
    kappa = _section(defect, "kappa")
    kappa["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="defect ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    truth = _section(payload, "truth")
    truth["all_data_continuation_certified"] = True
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
    summary = b191.build_b191_summary(
        ROOT,
        (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, Path(__file__)),
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b191.verify_b191_summary(b191.B191DependencyPaths(root=ROOT), SUMMARY) == summary
    assert tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:-1]) == (
        EXPECTED_EXTERNAL_EVIDENCE_HASHES
    )


def test_fresh_module_builds_are_byte_identical(tmp_path: Path) -> None:
    certificate = tmp_path / "certificate.json"
    summary = tmp_path / "summary.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.centered_incompressibility_depletion",
            "build",
            ".",
            str(certificate),
        ),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.centered_incompressibility_depletion",
            "summary",
            ".",
            str(PROOF),
            str(RESEARCH),
            str(EVIDENCE_README),
            str(CERTIFICATE),
            str(summary),
        ),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()


def test_summary_rejects_hash_path_and_transitive_b190_forgery(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b191.verify_b191_summary(b191.B191DependencyPaths(root=ROOT), forged)

    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    b190_source = standalone / "src/ns_persistence/certification/centered_product_envelope.py"
    b190_source.write_bytes(b190_source.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="B190 summary artifact digest mismatch: python_source"):
        b191.verify_b191_summary(
            b191.B191DependencyPaths(root=standalone),
            standalone / SUMMARY.relative_to(ROOT),
        )


def test_proof_and_research_preserve_scope_and_endpoint_logic() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "globally strict display would falsely assert `0<0`" in proof
    assert "theta=Phi_kappa(delta)=-3delta<M_kappa(p)" in proof
    assert "p(0)=p1" in proof
    assert "does not solve the three-dimensional Navier--Stokes Clay problem" in proof
    assert "The certified `49/50` is not asserted to be sharp" in research
    assert "not an all-data continuation result" in research
    assert "Clay conclusion" in research
