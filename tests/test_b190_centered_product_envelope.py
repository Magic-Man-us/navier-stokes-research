from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import b182_first_contact_fuel_obstruction as b184
from ns_persistence.certification import b182_near_saturation_portal as b187
from ns_persistence.certification import centered_product_envelope as b190

type JsonObject = dict[str, object]
type QuadraticPair = tuple[Fraction, Fraction]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/centered_product_envelope.py"
PROOF = ROOT / "proofs/b190-centered-product-envelope-small-data.md"
RESEARCH = ROOT / "research/b190-centered-product-envelope-small-data.md"
EVIDENCE = ROOT / "research/runs/b190-centered-product-envelope"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b190-certificate.json"
SUMMARY = EVIDENCE / "b190-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "1bccfb3138791535a39a3bb5df1777bb475bffd470ed35019e0de77f63317615"
EXPECTED_EXTERNAL_EVIDENCE_HASHES: tuple[tuple[b190.EvidenceRole, str], ...] = (
    ("python_source", "ae9f43bd3961d6f87167338575c56b79e12db0194b3af13f624c6766372b3368"),
    ("proof", "89f2164dca233cc163c2429d028740c7c260307c5f942d04848e14a3ad7267c8"),
    (
        "research_record",
        "991bbab46d79475c9469f61891fc1e2d1b49841daeb688bafcece765b90d5d2b",
    ),
    (
        "evidence_readme",
        "f11e11ae4e9ab85b11adc2afc65c878e6d128b2dbb0987f8427efda338e078ab",
    ),
    ("certificate", "bcf065dbbf27b392db1c0597791f368ee68fa742b4b67a458ee7df050d203d5c"),
)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "normalization",
    "centered_agmon",
    "envelope",
    "thresholds",
    "b187_corollary",
    "high_product_boundary",
    "truth",
)


def _certificate() -> b190.B190CenteredProductEnvelopeCertificate:
    return b190.build_b190_centered_product_envelope(b190.B190DependencyPaths(root=ROOT))


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _write_json(path: Path, payload: JsonObject) -> None:
    path.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))


def _resign_raw_mathematics(payload: JsonObject) -> None:
    mathematical_payload = {name: payload[name] for name in MATHEMATICAL_SECTION_NAMES}
    compact = json.dumps(
        mathematical_payload,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode()
    payload["mathematical_sha256"] = hashlib.sha256(compact).hexdigest()


def _validate_certificate(
    payload: JsonObject,
) -> b190.B190CenteredProductEnvelopeCertificate:
    return b190.B190CenteredProductEnvelopeCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _validate_summary(payload: JsonObject) -> b190.B190EvidenceSummary:
    return b190.B190EvidenceSummary.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _quadratic_add(left: QuadraticPair, right: QuadraticPair) -> QuadraticPair:
    return left[0] + right[0], left[1] + right[1]


def _quadratic_multiply(left: QuadraticPair, right: QuadraticPair) -> QuadraticPair:
    return left[0] * right[0] + 2 * left[1] * right[1], left[0] * right[1] + left[1] * right[0]


def _quadratic_power(value: QuadraticPair, exponent: int) -> QuadraticPair:
    result: QuadraticPair = (Fraction(1), Fraction())
    for _ in range(exponent):
        result = _quadratic_multiply(result, value)
    return result


def test_builder_verifies_only_the_sealed_b187_dependency() -> None:
    certificate = _certificate()
    resolved = subprocess.run(
        ("git", "rev-list", "-n", "1", b190.SEALED_B187_TAG),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()

    assert resolved == b190.SEALED_B187_COMMIT
    assert certificate.source.b187_mathematical_sha256 == b190.B187_MATHEMATICAL_SHA256
    assert certificate.source.b187_summary_verified
    assert certificate.source.b187_certificate_parsed
    assert certificate.source.primary_source.b189_dependency_used is False
    assert certificate.source.primary_source.primary_source_bytes_packaged is False
    assert (
        tuple(
            (dependency.role, dependency.path, dependency.sha256)
            for dependency in certificate.source.dependencies
        )
        == b190.EXPECTED_DEPENDENCIES
    )


def test_no_growth_special_point_is_independently_exact() -> None:
    y = Fraction(2, 3)
    delta = (y + 2) ** 4 * (1 - y) / (81 * y**2)
    product_coefficient = 16 * y**2 / ((y + 2) ** 4 * (1 - y))
    envelope = (y + 2) ** 3 * (3 * y - 2) / (27 * y**2)

    assert delta == Fraction(1024, 2187)
    assert product_coefficient == Fraction(27, 64)
    assert envelope == 0
    assert b190.delta_from_y(y) == delta
    assert b190.product_coefficient_from_y(y) == product_coefficient
    assert b190.envelope_from_y(y) == envelope


@pytest.mark.parametrize("value", (Fraction(), Fraction(1), Fraction(-1, 2), Fraction(3, 2)))
def test_envelope_helpers_reject_values_outside_the_open_domain(value: Fraction) -> None:
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b190.delta_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b190.envelope_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b190.product_coefficient_from_y(value)
    with pytest.raises(ValueError, match="requires 0<y<1"):
        b190.coupling_from_y(value)


def test_stationary_map_is_monotone_and_coupling_has_the_claimed_sign() -> None:
    samples = tuple(Fraction(index, 10) for index in range(1, 10))
    deltas = tuple(b190.delta_from_y(value) for value in samples)

    assert all(left > right for left, right in pairwise(deltas))
    for value in samples:
        derivative_numerator = 3 * value**2 - 4 * value + 4
        coupling_polynomial = value**2 + 4 * value - 4
        comparison = b190.coupling_from_y(value) - 2
        assert derivative_numerator > 0
        assert (comparison > 0) == (coupling_polynomial > 0)
        assert (comparison == 0) == (coupling_polynomial == 0)


@pytest.mark.parametrize("y", (Fraction(1, 4), Fraction(4, 9)))
def test_stationary_envelope_is_reconstructed_without_production_helpers(
    y: Fraction,
) -> None:
    square_root_y = Fraction(1, 2) if y == Fraction(1, 4) else Fraction(2, 3)
    q_fourth_root = (y + 2) / (3 * square_root_y)
    q_star = q_fourth_root**4
    delta = q_star * (1 - y)
    square_root_q_minus_delta = q_fourth_root**2 * square_root_y
    direct_phi = 4 * q_fourth_root * square_root_q_minus_delta - 3 * q_star
    exact_envelope = (y + 2) ** 3 * (3 * y - 2) / (27 * y**2)
    derivative = square_root_y / q_fourth_root + 2 / (q_fourth_root * square_root_y) - 3

    assert derivative == 0
    assert direct_phi == exact_envelope
    assert b190.delta_from_y(y) == delta
    assert b190.envelope_from_y(y) == exact_envelope


def test_radical_monotone_threshold_cancels_exactly() -> None:
    y_zero: QuadraticPair = (Fraction(-2), Fraction(2))
    one_minus_y = _quadratic_add((Fraction(1), Fraction()), (-y_zero[0], -y_zero[1]))
    y_squared = _quadratic_power(y_zero, 2)
    y_plus_two = _quadratic_add(y_zero, (Fraction(2), Fraction()))
    stationary_numerator = _quadratic_add(
        y_squared,
        _quadratic_add(
            (4 * y_zero[0], 4 * y_zero[1]),
            (Fraction(-4), Fraction()),
        ),
    )

    assert stationary_numerator == (Fraction(), Fraction())
    assert y_squared == (4 * one_minus_y[0], 4 * one_minus_y[1])
    assert _quadratic_power(y_plus_two, 4) == (Fraction(64), Fraction())
    assert (16 * y_squared[0], 16 * y_squared[1]) == _quadratic_multiply(
        _quadratic_power(y_plus_two, 4), one_minus_y
    )
    three_y_minus_two = _quadratic_add((3 * y_zero[0], 3 * y_zero[1]), (Fraction(-2), Fraction()))
    assert _quadratic_multiply(_quadratic_power(y_plus_two, 3), three_y_minus_two) == (
        16 * y_squared[0],
        16 * y_squared[1],
    )


def test_kinetic_clock_sign_and_thresholds_are_exact() -> None:
    certificate = _certificate()
    thresholds = certificate.thresholds

    assert thresholds.no_growth_product_coefficient.as_fraction() == Fraction(27, 64)
    assert thresholds.monotone_product_coefficient.as_fraction() == 1
    assert thresholds.monotone_envelope.as_fraction() == Fraction(16, 27)
    assert Fraction(27, 8) * Fraction(16, 27) == 2
    assert thresholds.equality_endpoint_covered is False
    assert "p*(gamma*p*theta-2)" in thresholds.product_dynamics
    assert "identically_zero" in thresholds.zero_solution_dispatch
    assert "forward_invariant" in thresholds.forward_invariance
    assert "finite_tau_entry" in thresholds.continuation


def test_b187_portal_margin_is_independently_exact() -> None:
    corollary = _certificate().b187_corollary
    rho = Fraction(1003, 250) * Fraction(67, 48)
    portal_square = rho**2
    no_growth_lower = Fraction(27, 64) * Fraction(157, 50) ** 4
    margin = no_growth_lower - portal_square

    assert rho == Fraction(67_201, 12_000)
    assert portal_square == Fraction(4_515_974_401, 144_000_000)
    assert no_growth_lower == Fraction(16_404_476_427, 400_000_000)
    assert margin == Fraction(17_370_463_909, 1_800_000_000) > 0
    assert corollary.portal_rho_upper.as_fraction() == rho
    assert corollary.strict_margin.as_fraction() == margin


def test_high_product_limit_is_a_method_no_go_not_an_attainability_claim() -> None:
    near_one = (Fraction(9, 10), Fraction(99, 100), Fraction(999, 1000))
    envelope_values = tuple(b190.envelope_from_y(value) for value in near_one)
    product_values = tuple(b190.product_coefficient_from_y(value) for value in near_one)

    assert all(left < right for left, right in pairwise(envelope_values))
    assert all(value < 1 for value in envelope_values)
    assert all(left < right for left, right in pairwise(product_values))
    boundary = _certificate().high_product_boundary
    assert boundary.saturating_nse_fields_constructed is False
    assert boundary.nse_blowup_constructed is False


def test_raw_resign_control_and_certificate_forgery_rejection() -> None:
    payload = _certificate_payload()
    _resign_raw_mathematics(payload)
    assert _validate_certificate(payload) == _certificate()

    payload = _certificate_payload()
    thresholds = _section(payload, "thresholds")
    coefficient = _section(thresholds, "no_growth_product_coefficient")
    coefficient["numerator"] = 29
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("thresholds",)

    payload = _certificate_payload()
    thresholds = _section(payload, "thresholds")
    thresholds["equality_endpoint_covered"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("thresholds", "equality_endpoint_covered")

    payload = _certificate_payload()
    corollary = _section(payload, "b187_corollary")
    margin = _section(corollary, "strict_margin")
    margin["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("b187_corollary",)


def test_dependency_primary_source_truth_and_digest_forgery_rejection() -> None:
    payload = _certificate_payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first = dependencies[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    primary = _section(_section(payload, "source"), "primary_source")
    primary["primary_source_bytes_packaged"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "source",
        "primary_source",
        "primary_source_bytes_packaged",
    )

    payload = _certificate_payload()
    truth = _section(payload, "truth")
    truth["all_data_continuation_certified"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("truth", "all_data_continuation_certified")

    payload = _certificate_payload()
    payload["mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="mathematical payload digest mismatch"):
        _validate_certificate(payload)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt = tmp_path / "certificate.json"
    rebuilt.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256

    summary = b190.build_b190_summary(
        ROOT,
        (
            SOURCE,
            PROOF,
            RESEARCH,
            EVIDENCE_README,
            CERTIFICATE,
            ROOT / "tests/test_b190_centered_product_envelope.py",
        ),
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b190.verify_b190_summary(b190.B190DependencyPaths(root=ROOT), SUMMARY) == summary
    assert (
        tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:-1])
        == EXPECTED_EXTERNAL_EVIDENCE_HASHES
    )


def test_literal_fresh_module_build_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh-certificate.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.centered_product_envelope",
            "build",
            ".",
            str(output),
        ),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert output.read_bytes() == CERTIFICATE.read_bytes()


def test_literal_fresh_module_summary_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh-summary.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.centered_product_envelope",
            "summary",
            ".",
            str(PROOF),
            str(RESEARCH),
            str(EVIDENCE_README),
            str(CERTIFICATE),
            str(output),
        ),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert output.read_bytes() == SUMMARY.read_bytes()


def test_summary_rejects_scope_truth_hash_and_path_forgery(tmp_path: Path) -> None:
    payload = _summary_payload()
    payload["scope"] = "all_data_global_regularity"
    with pytest.raises(ValidationError) as error:
        _validate_summary(payload)
    assert error.value.errors()[0]["loc"] == ("scope",)

    payload = _summary_payload()
    truth = _section(payload, "truth_boundary")
    truth["clay_problem_solved"] = True
    with pytest.raises(ValidationError) as error:
        _validate_summary(payload)
    assert error.value.errors()[0]["loc"] == ("truth_boundary", "clay_problem_solved")

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged = tmp_path / "forged-mathematics.json"
    _write_json(forged, payload)
    with pytest.raises(ValueError, match="summary mathematical digest mismatch"):
        b190.verify_b190_summary(b190.B190DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    forged = tmp_path / "forged-hash.json"
    _write_json(forged, payload)
    assert _validate_summary(payload).artifacts[0].sha256 == "0" * 64
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b190.verify_b190_summary(b190.B190DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["path"] = "README.md"
    forged = tmp_path / "forged-path.json"
    _write_json(forged, payload)
    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        b190.verify_b190_summary(b190.B190DependencyPaths(root=ROOT), forged)


def test_standalone_verifier_rejects_transitive_b187_dependency_mutation(
    tmp_path: Path,
) -> None:
    summary = b190.B190EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    b187_summary = b187.B187EvidenceSummary.model_validate_json(
        (ROOT / b190.B187_SUMMARY_PATH).read_text(), strict=True
    )
    b187_certificate = b187.B187NearSaturationPortalCertificate.model_validate_json(
        (ROOT / b190.B187_CERTIFICATE_PATH).read_text(), strict=True
    )
    b184_summary = b184.B184EvidenceSummary.model_validate_json(
        (ROOT / b187.B184_SUMMARY_PATH).read_text(), strict=True
    )
    b184_certificate = b184.B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        (ROOT / b187.B184_CERTIFICATE_PATH).read_text(), strict=True
    )
    paths_to_copy = {
        *(artifact.path for artifact in summary.artifacts),
        *(dependency.path for dependency in _certificate().source.dependencies),
        *(artifact.path for artifact in b187_summary.artifacts),
        *(dependency.path for dependency in b187_certificate.source.dependencies),
        *(artifact.path for artifact in b184_summary.artifacts),
        *(dependency.path for dependency in b184_certificate.source.dependencies),
    }
    standalone = tmp_path / "standalone"
    for relative_path in paths_to_copy:
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    standalone_summary = standalone / SUMMARY.relative_to(ROOT)
    standalone_summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, standalone_summary)

    dependency_path = standalone / b184_certificate.source.dependencies[0].path
    dependency_path.write_bytes(dependency_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="B184 dependency digest mismatch"):
        b190.verify_b190_summary(b190.B190DependencyPaths(root=standalone), standalone_summary)


def test_proof_and_research_preserve_strict_scope_and_external_input_boundary() -> None:
    proof = PROOF.read_text()
    research = RESEARCH.read_text()
    proof_flat = " ".join(proof.split())
    research_flat = " ".join(research.split())
    required_proof = (
        "E(0)H(0)<pi^4 nu^4",
        "identically zero solution",
        "`p<=pi^4` is forward invariant",
        "finite maximal smooth interval ends earlier",
        "It does not cover `p(0)=pi^4`",
        "primary-source bytes are not vendored",
        "no hidden component factor",
        "no uniform all-data deficit",
        "not a construction of saturating NSE fields",
        "does not solve the three-dimensional Navier--Stokes Clay problem",
    )
    required_research = (
        "does not depend on the unsealed B189 work",
        "primary-source bytes are not packaged or hashed",
        "Equality is left open",
        "No high-product NSE saturator",
        "Clay result is claimed",
    )

    assert all(phrase in proof_flat for phrase in required_proof)
    assert all(phrase in research_flat for phrase in required_research)
    assert "B190 proves arbitrary global regularity" not in proof
