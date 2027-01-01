from __future__ import annotations

import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import b182_first_contact_fuel_obstruction as b184
from ns_persistence.certification import b182_semigroup_range_frontier as b183

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/b184-b182-accumulated-kinetic-first-contact-exclusion.md"
RESEARCH = ROOT / "research/b184-b182-accumulated-kinetic-first-contact-exclusion.md"
EVIDENCE = ROOT / "research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion"
CERTIFICATE = EVIDENCE / "b184-b182-accumulated-kinetic-first-contact-exclusion.json"
SUMMARY = EVIDENCE / "b184-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
EXPECTED_EXTERNAL_EVIDENCE_HASHES: tuple[tuple[b184.EvidenceRole, str], ...] = (
    ("python_source", "0e9e8d09406d8f3e41aba2495be8b7c0919c9cf2d3815dd21247fa922877fde4"),
    ("proof", "10c2a9ff6374371d64fa2f0af7a8078078b2e937fb44eb423206ae0298898e14"),
    ("research_record", "0fa8a631f43b8bc2f7aaca3969ea37a671fbdcd290ace4afb4db2101e6c6b0d4"),
    ("evidence_readme", "23d501d643862829dfb472e0ea802630253ef8cf1426abd1d4d578714bdc5199"),
    ("certificate", "04c76f88db750dd97a9b7eac3cd936a41ad044007589b58a2ba74f40de74f376"),
)
EXPECTED_REFERENCE_UPPER = Fraction(
    6_141_946_279_742_773_657_600_000_000_000,
    1_531_093_146_204_250_943_738_539_293_717,
)


def _certificate() -> b184.B184B182FirstContactFuelObstructionCertificate:
    return b184.build_b184_b182_first_contact_fuel_obstruction(b184.B184DependencyPaths(root=ROOT))


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _write_json_object(path: Path, payload: JsonObject) -> None:
    path.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def test_b184_reconstructs_dependencies_and_mathematical_digest() -> None:
    certificate = _certificate()
    expected = tuple(
        b184.DependencyArtifact(role=role, path=path, sha256=digest)
        for role, path, digest in b184.EXPECTED_DEPENDENCIES
    )
    assert certificate.source.dependencies == expected
    payload = b184.MathematicalPayload.model_validate(
        certificate.model_dump(exclude={"schema_version", "mathematical_sha256"})
    )
    assert certificate.mathematical_sha256 == b184.mathematical_digest(payload)
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256


def test_frozen_external_evidence_hashes_are_independently_locked() -> None:
    summary = b184.B184EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    observed = tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:-1])
    assert observed == EXPECTED_EXTERNAL_EVIDENCE_HASHES


def test_b183_root_premise_is_parsed_and_drives_the_denominator() -> None:
    certificate = _certificate()
    assert certificate.source.b183_mathematical_sha256 == b184.B183_MATHEMATICAL_SHA256
    assert certificate.source.b183_root_interval == b184.B183_ROOT_INTERVAL
    assert certificate.b182_bound.b183_root_lower == b184.B183_ROOT_LOWER
    assert (
        certificate.b182_bound.one_plus_b183_root_lower
        == certificate.b182_bound.b183_root_lower + 1
        == 33
    )


def test_spent_kinetic_fuel_has_exact_gap_speed() -> None:
    ledger = _certificate().fuel_identity
    fuel_rate = ledger.sample_fuel_rate.as_fraction()
    height_rate = ledger.sample_height_rate.as_fraction()
    b = ledger.sample_b.as_fraction()
    assert fuel_rate > 0
    assert height_rate / fuel_rate == b == ledger.sample_height_per_fuel.as_fraction()
    assert ledger.handles_multiple_production_arcs
    assert not ledger.requires_monotone_enstrophy_history


def test_general_first_contact_fuel_bound_handles_negative_detours() -> None:
    fuel_increments = (Fraction(1, 5), Fraction(2, 7), Fraction(3, 11), Fraction(5, 13))
    speeds = (Fraction(3, 4), Fraction(-2, 5), Fraction(1), Fraction(7, 8))
    height = sum(
        (speed * increment for speed, increment in zip(speeds, fuel_increments, strict=True)),
        Fraction(),
    )
    spent_fuel = sum(fuel_increments, Fraction())
    assert all(speed <= 1 for speed in speeds)
    assert height <= spent_fuel
    assert any(speed < 0 for speed in speeds)


def test_b182_ray_identity_cancels_to_the_reference_formula() -> None:
    ray_enstrophy_coefficient = Fraction(16, 9)
    theta_coefficient = Fraction(1, 32)
    assert ray_enstrophy_coefficient * theta_coefficient == Fraction(1, 18)
    ledger = _certificate().b182_bound
    assert ledger.reference_identity == "E_ref/nu^2=pi^4*S(V)^2/(18*E(V)^2*D(V)*(1+z_star))"


def test_exact_b182_reference_bound_closes_below_five() -> None:
    ledger = _certificate().b182_bound
    expected = (
        Fraction(128 * b184.CONCENTRATION, 81 * (b184.B183_ROOT_LOWER + 1))
        * (b184.RELATIVE_UPPER**2 / b184.RELATIVE_LOWER**3)
        * b184.EUCLIDEAN_STRETCHING_RATIO**2
        / (b184.EUCLIDEAN_ENSTROPHY_RATIO**2 * b184.EUCLIDEAN_DISSIPATION_RATIO)
    )
    assert expected == EXPECTED_REFERENCE_UPPER
    assert ledger.reference_enstrophy_over_nu_squared_upper.as_fraction() == expected < 5


def test_b182_fuel_cap_is_strictly_below_required_height() -> None:
    reference_upper = (
        _certificate().b182_bound.reference_enstrophy_over_nu_squared_upper.as_fraction()
    )
    fuel_upper = Fraction(1, 48) * reference_upper**2
    assert fuel_upper < Fraction(25, 48) < 1 < 3
    assert Fraction(1331, 64) < 33
    assert _certificate().truth.b182_as_first_upward_contact_excluded
    assert _certificate().truth.b182_preimage_implies_strictly_earlier_contact
    assert not _certificate().truth.b182_forward_preimage_excluded


def test_certificate_rejects_bound_dependency_and_truth_mutations() -> None:
    payload = _payload()
    bound = _section(payload, "b182_bound")
    reference = _section(bound, "reference_enstrophy_over_nu_squared_upper")
    reference["numerator"] = 1
    with pytest.raises(ValidationError, match="reference enstrophy upper bound drifted"):
        b184.B184B182FirstContactFuelObstructionCertificate.model_validate(payload)

    payload = _payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first = dependencies[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        b184.B184B182FirstContactFuelObstructionCertificate.model_validate(payload)

    payload = _payload()
    truth = _section(payload, "truth")
    truth["b182_forward_preimage_excluded"] = True
    with pytest.raises(ValidationError):
        b184.B184B182FirstContactFuelObstructionCertificate.model_validate(payload)


def test_serialized_certificate_rebuilds_byte_for_byte(tmp_path: Path) -> None:
    rebuilt = tmp_path / "certificate.json"
    rebuilt.write_text(_certificate().model_dump_json(indent=2) + "\n")
    assert rebuilt.read_bytes() == CERTIFICATE.read_bytes()

    rebuilt_summary = b184.build_b184_summary(
        ROOT,
        (
            ROOT / "src/ns_persistence/certification/b182_first_contact_fuel_obstruction.py",
            PROOF,
            RESEARCH,
            EVIDENCE / "README.md",
            CERTIFICATE,
            ROOT / "tests/test_b184_b182_first_contact_fuel_obstruction.py",
        ),
    )
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b184.verify_b184_summary(b184.B184DependencyPaths(root=ROOT), SUMMARY) == rebuilt_summary


def test_literal_fresh_module_build_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.b182_first_contact_fuel_obstruction",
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


def test_summary_rejects_truth_and_artifact_shape_mutations() -> None:
    payload = _summary_payload()
    truth = _section(payload, "truth_boundary")
    truth["b182_forward_preimage_excluded"] = True
    with pytest.raises(ValidationError):
        b184.B184EvidenceSummary.model_validate(payload)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    artifacts.pop()
    with pytest.raises(ValidationError):
        b184.B184EvidenceSummary.model_validate(payload)


def test_standalone_summary_verifier_rejects_forged_hashes_and_paths(tmp_path: Path) -> None:
    for index in range(6):
        payload = _summary_payload()
        artifacts = payload["artifacts"]
        assert isinstance(artifacts, list)
        artifact = artifacts[index]
        assert isinstance(artifact, dict)
        role = artifact["role"]
        assert isinstance(role, str)
        artifact["sha256"] = "0" * 64
        forged = tmp_path / f"artifact-{index}.json"
        _write_json_object(forged, payload)
        with pytest.raises(ValueError, match=f"artifact digest mismatch: {role}"):
            b184.verify_b184_summary(b184.B184DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged = tmp_path / "mathematical-digest.json"
    _write_json_object(forged, payload)
    with pytest.raises(ValueError, match="summary mathematical digest mismatch"):
        b184.verify_b184_summary(b184.B184DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    source = artifacts[0]
    assert isinstance(source, dict)
    source["path"] = "README.md"
    forged = tmp_path / "artifact-path.json"
    _write_json_object(forged, payload)
    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        b184.verify_b184_summary(b184.B184DependencyPaths(root=ROOT), forged)


def test_standalone_summary_verifier_rehashes_transitive_dependencies(tmp_path: Path) -> None:
    summary = b184.B184EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    certificate = _certificate()
    b183_summary_path = ROOT / next(
        dependency.path
        for dependency in certificate.source.dependencies
        if dependency.role == "b183_summary"
    )
    b183_summary = b183.B183EvidenceSummary.model_validate_json(
        b183_summary_path.read_text(), strict=True
    )
    b183_certificate_path = ROOT / next(
        artifact.path for artifact in b183_summary.artifacts if artifact.role == "certificate"
    )
    b183_certificate = b183.B183SemigroupRangeFrontierCertificate.model_validate_json(
        b183_certificate_path.read_text(), strict=True
    )
    standalone_root = tmp_path / "standalone"
    relative_paths = {
        *(artifact.path for artifact in summary.artifacts),
        *(dependency.path for dependency in certificate.source.dependencies),
        *(artifact.path for artifact in b183_summary.artifacts),
        *(dependency.path for dependency in b183_certificate.source.dependencies),
    }
    for relative_path in relative_paths:
        destination = standalone_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    standalone_summary = standalone_root / SUMMARY.relative_to(ROOT)
    standalone_summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, standalone_summary)
    paths = b184.B184DependencyPaths(root=standalone_root)
    assert b184.verify_b184_summary(paths, standalone_summary) == summary

    dependency = certificate.source.dependencies[0]
    copied_dependency = standalone_root / dependency.path
    copied_dependency.unlink()
    with pytest.raises(ValueError, match=f"dependency missing: {dependency.role}"):
        b184.verify_b184_summary(paths, standalone_summary)

    shutil.copy2(ROOT / dependency.path, copied_dependency)
    copied_dependency.write_bytes(copied_dependency.read_bytes() + b"\n")
    with pytest.raises(ValueError, match=f"dependency digest mismatch: {dependency.role}"):
        b184.verify_b184_summary(paths, standalone_summary)

    shutil.copy2(ROOT / dependency.path, copied_dependency)
    b183_only_dependency = next(
        row
        for row in b183_certificate.source.dependencies
        if row.path not in {item.path for item in certificate.source.dependencies}
    )
    copied_b183_dependency = standalone_root / b183_only_dependency.path
    copied_b183_dependency.unlink()
    with pytest.raises(ValueError, match=f"dependency missing: {b183_only_dependency.role}"):
        b184.verify_b184_summary(paths, standalone_summary)

    shutil.copy2(ROOT / b183_only_dependency.path, copied_b183_dependency)
    copied_b183_dependency.write_bytes(copied_b183_dependency.read_bytes() + b"\n")
    with pytest.raises(
        ValueError, match=f"dependency digest mismatch: {b183_only_dependency.role}"
    ):
        b184.verify_b184_summary(paths, standalone_summary)


def test_proof_preserves_the_exact_quantifiers_and_truth_boundary() -> None:
    proof = PROOF.read_text()
    required = (
        "dY/dkappa=b",
        "cannot be realized as the first nonnegative-gap contact",
        "does **not** exclude every forward preimage",
        "any such preimage must already contain a strictly",
        "exp(1)<11/4",
        "The 3D Navier--Stokes Clay problem remains unsolved",
    )
    assert all(phrase in proof for phrase in required)
    assert "B184 excludes every forward preimage" not in proof
    assert "B184 proves global regularity" not in proof
