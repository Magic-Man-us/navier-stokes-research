from __future__ import annotations

import math
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import b182_first_contact_fuel_obstruction as b184
from ns_persistence.certification import b182_near_saturation_portal as b187

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/b187-b182-near-saturation-final-arc-portal.md"
RESEARCH = ROOT / "research/b187-b182-near-saturation-portal.md"
EVIDENCE = ROOT / "research/runs/b187-b182-near-saturation-portal"
CERTIFICATE = EVIDENCE / "b187-certificate.json"
SUMMARY = EVIDENCE / "b187-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "c139e419d8bd5d610582958378ad23f9c6ca5c8bdc9dec27955b1f43dac061ed"
EXPECTED_EXTERNAL_EVIDENCE_HASHES: tuple[tuple[b187.EvidenceRole, str], ...] = (
    ("python_source", "2d20cfcf8268293bf9880ff026e00fb0a3ce7602cdac709dab7f015fbdbbb651"),
    ("proof", "2acbf30521fcac08bd4afa0ffb26cc7e0cb600ca2d910957e46648bb6826a8a5"),
    (
        "research_record",
        "6c1378de5207eef64764f1aeaf14936a10be32d9c7eacc7df1a51e00e4bf98e5",
    ),
    (
        "evidence_readme",
        "f74f614e2a91debbd2dd97ee3fdb62a0f2cd6b38df88f8eb271056651134a457",
    ),
    ("certificate", "5944000439d14318b2c7b5b400d1526a891fdf58d70e09e4771cef4d5cad1fa2"),
)


def _certificate() -> b187.B187NearSaturationPortalCertificate:
    return b187.build_b187_b182_near_saturation_portal(b187.B187DependencyPaths(root=ROOT))


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _write_json(path: Path, payload: JsonObject) -> None:
    path.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))


def _validate_certificate_payload(
    payload: JsonObject,
) -> b187.B187NearSaturationPortalCertificate:
    return b187.B187NearSaturationPortalCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _validate_summary_payload(payload: JsonObject) -> b187.B187EvidenceSummary:
    return b187.B187EvidenceSummary.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _arctangent_bounds(reciprocal: int, term_count: int) -> tuple[Fraction, Fraction]:
    partial = sum(
        (
            Fraction((-1) ** term_index, (2 * term_index + 1) * reciprocal ** (2 * term_index + 1))
            for term_index in range(term_count)
        ),
        Fraction(),
    )
    next_term = Fraction(
        (-1) ** term_count,
        (2 * term_count + 1) * reciprocal ** (2 * term_count + 1),
    )
    return min(partial, partial + next_term), max(partial, partial + next_term)


def _independent_machin_bounds() -> tuple[Fraction, Fraction]:
    fifth = _arctangent_bounds(5, 48)
    two_hundred_thirty_ninth = _arctangent_bounds(239, 14)
    return (
        16 * fifth[0] - 4 * two_hundred_thirty_ninth[1],
        16 * fifth[1] - 4 * two_hundred_thirty_ninth[0],
    )


def test_builder_verifies_b184_and_inherits_its_exact_reference_upper() -> None:
    certificate = _certificate()
    b184_summary = b184.verify_b184_summary(
        b184.B184DependencyPaths(root=ROOT), ROOT / b187.B184_SUMMARY_PATH
    )
    b184_certificate = b184.B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        (ROOT / b187.B184_CERTIFICATE_PATH).read_text(), strict=True
    )
    inherited = b184_certificate.b182_bound.reference_enstrophy_over_nu_squared_upper.as_fraction()

    assert b184_summary.mathematical_sha256 == b184_certificate.mathematical_sha256
    assert inherited == b187.B184_REFERENCE_UPPER
    assert certificate.exact_bounds.b184_reference_upper.as_fraction() == inherited
    assert certificate.source.b184_summary_verified
    assert certificate.source.b184_certificate_parsed
    assert (
        tuple(
            (dependency.role, dependency.path, dependency.sha256)
            for dependency in certificate.source.dependencies
        )
        == b187.EXPECTED_DEPENDENCIES
    )


def test_machin_lower_and_fuel_cap_are_independently_exact() -> None:
    bounds = _certificate().exact_bounds
    pi_lower, pi_upper = _independent_machin_bounds()
    q = Fraction(1003, 250)
    p = Fraction(157, 50)
    exact_a_upper = Fraction(27) * q**2 / (16 * p**4)

    assert bounds.machin_pi_lower.as_fraction() == pi_lower > p
    assert bounds.machin_pi_upper.as_fraction() == pi_upper
    assert b187.B184_REFERENCE_UPPER < q
    assert exact_a_upper == Fraction(679_056_075, 2_430_292_804) < Fraction(9, 32)
    assert bounds.gamma_rho_squared_half_upper.as_fraction() == exact_a_upper


def test_factorial_tail_proves_both_rational_exponential_bounds() -> None:
    assert all(math.factorial(index) >= 2 * 3 ** (index - 2) for index in range(2, 32))
    assert b187.exp_upper_geometric(Fraction(9, 32)) == Fraction(2459, 1856) < Fraction(4, 3)
    assert b187.exp_upper_geometric(Fraction(1, 3)) == Fraction(67, 48) < Fraction(80, 57)
    assert Fraction(64, 67) > Fraction(19, 20)
    with pytest.raises(ValueError, match="requires 0<=x<3"):
        b187.exp_upper_geometric(Fraction(3))


def test_final_arc_lemma_and_portal_are_strictly_local_and_conditional() -> None:
    certificate = _certificate()

    assert certificate.normalization.gamma == "gamma=27/(8*pi^4)"
    assert certificate.normalization.gap_identity == "F/C0=theta*exp(sigma)-(1+sigma)"
    assert not certificate.final_arc_lemma.requires_global_first_contact
    assert certificate.final_arc_lemma.permits_negative_enstrophy_production
    assert certificate.portal.target_is_not_used_as_a_global_first_contact
    assert "tau<T" in certificate.portal.terminal_zero_excluded
    assert "0<=sigma(tau)<1/3" in certificate.portal.unified_portal
    assert "theta(tau)>19/20" in certificate.portal.unified_portal
    assert certificate.truth.necessary_near_saturation_portal_certified
    assert not certificate.truth.b182_preimage_exists
    assert not certificate.truth.b182_preimage_excluded
    assert not certificate.truth.portal_trajectory_constructed
    assert not certificate.truth.clay_problem_solved


def test_certificate_rejects_dependency_constant_scope_and_digest_forgery() -> None:
    payload = _payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first = dependencies[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        _validate_certificate_payload(payload)

    payload = _payload()
    bounds = _section(payload, "exact_bounds")
    fuel_cap = _section(bounds, "fuel_cap")
    fuel_cap["numerator"] = 1
    with pytest.raises(ValidationError, match="fuel cap failed"):
        _validate_certificate_payload(payload)

    payload = _payload()
    truth = _section(payload, "truth")
    truth["b182_preimage_exists"] = True
    with pytest.raises(ValidationError):
        _validate_certificate_payload(payload)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="mathematical payload digest mismatch"):
        _validate_certificate_payload(payload)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt = tmp_path / "certificate.json"
    rebuilt.write_text(certificate.model_dump_json(indent=2) + "\n")
    assert rebuilt.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256

    summary = b187.build_b187_summary(
        ROOT,
        (
            ROOT / "src/ns_persistence/certification/b182_near_saturation_portal.py",
            PROOF,
            RESEARCH,
            EVIDENCE / "README.md",
            CERTIFICATE,
            ROOT / "tests/test_b187_b182_near_saturation_portal.py",
        ),
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b187.verify_b187_summary(b187.B187DependencyPaths(root=ROOT), SUMMARY) == summary
    assert (
        tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:-1])
        == EXPECTED_EXTERNAL_EVIDENCE_HASHES
    )


def test_literal_fresh_module_build_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.b182_near_saturation_portal",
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


def test_summary_rejects_forged_scope_truth_hash_and_path(tmp_path: Path) -> None:
    payload = _summary_payload()
    payload["scope"] = "global_regular_preimage_theorem"
    with pytest.raises(ValidationError) as error:
        _validate_summary_payload(payload)
    assert error.value.errors()[0]["loc"] == ("scope",)

    payload = _summary_payload()
    truth = _section(payload, "truth_boundary")
    truth["b182_preimage_excluded"] = True
    with pytest.raises(ValidationError) as error:
        _validate_summary_payload(payload)
    assert error.value.errors()[0]["loc"] == (
        "truth_boundary",
        "b182_preimage_excluded",
    )

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    forged = tmp_path / "forged-hash.json"
    _write_json(forged, payload)
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b187.verify_b187_summary(b187.B187DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first = artifacts[0]
    assert isinstance(first, dict)
    first["path"] = "README.md"
    forged = tmp_path / "forged-path.json"
    _write_json(forged, payload)
    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        b187.verify_b187_summary(b187.B187DependencyPaths(root=ROOT), forged)


def test_standalone_verifier_rejects_a_tampered_direct_dependency(tmp_path: Path) -> None:
    summary = b187.B187EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    standalone = tmp_path / "standalone"
    paths_to_copy = {
        *(artifact.path for artifact in summary.artifacts),
        *(path for _, path, _ in b187.EXPECTED_DEPENDENCIES),
    }
    b184_summary = b184.B184EvidenceSummary.model_validate_json(
        (ROOT / b187.B184_SUMMARY_PATH).read_text(), strict=True
    )
    paths_to_copy.update(artifact.path for artifact in b184_summary.artifacts)
    b184_certificate = b184.B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        (ROOT / b187.B184_CERTIFICATE_PATH).read_text(), strict=True
    )
    paths_to_copy.update(dependency.path for dependency in b184_certificate.source.dependencies)
    for relative_path in paths_to_copy:
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    standalone_summary = standalone / SUMMARY.relative_to(ROOT)
    standalone_summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, standalone_summary)

    dependency = b187.EXPECTED_DEPENDENCIES[-1]
    dependency_path = standalone / dependency[1]
    dependency_path.write_bytes(dependency_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency digest mismatch: machin_pi_source"):
        b187.verify_b187_summary(b187.B187DependencyPaths(root=standalone), standalone_summary)


def test_proof_preserves_quantifiers_final_arc_scope_and_truth_boundary() -> None:
    proof = PROOF.read_text()
    required = (
        "**Final-arc lemma.**",
        "makes no global first-contact",
        "tau<T",
        "0<=sigma(tau)<1/3",
        "theta(tau)>19/20",
        "does not prove that a",
        "preimage or portal trajectory exists",
        "The 3D Navier--Stokes Clay problem remains unsolved",
    )
    assert all(phrase in proof for phrase in required)
    assert "B187 proves a B182 preimage exists" not in proof
    assert "B187 excludes every B182 preimage" not in proof
