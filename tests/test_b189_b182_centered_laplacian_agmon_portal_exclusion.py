from __future__ import annotations

import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import b182_centered_laplacian_agmon_portal_exclusion as b189
from ns_persistence.certification import b182_near_saturation_portal as b187

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/b189-b182-centered-laplacian-agmon-portal-exclusion.md"
RESEARCH = ROOT / "research/b189-b182-centered-laplacian-agmon-portal-exclusion.md"
EVIDENCE = ROOT / "research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion"
CERTIFICATE = EVIDENCE / "b189-certificate.json"
SUMMARY = EVIDENCE / "b189-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "f9756471f74dd6c24fc19838586a5f0f19b4d43395546a97206a13b53bfc8424"


def _certificate() -> b189.B189CenteredLaplacianAgmonCertificate:
    return b189.build_b189_b182_centered_laplacian_agmon_portal_exclusion(
        b189.B189DependencyPaths(root=ROOT)
    )


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(payload: JsonObject, key: str) -> JsonObject:
    value = payload[key]
    assert isinstance(value, dict)
    return value


def _write_json(path: Path, payload: JsonObject) -> None:
    path.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))


def _validate_certificate(payload: JsonObject) -> b189.B189CenteredLaplacianAgmonCertificate:
    return b189.B189CenteredLaplacianAgmonCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_builder_recursively_verifies_the_sealed_b187_portal() -> None:
    certificate = _certificate()
    b187_summary = b187.verify_b187_summary(
        b187.B187DependencyPaths(root=ROOT), ROOT / b189.B187_SUMMARY_PATH
    )

    assert b187_summary.mathematical_sha256 == b189.B187_MATHEMATICAL_SHA256
    assert certificate.source.sealed_b187_commit == b189.SEALED_B187_COMMIT
    assert certificate.source.sealed_b187_tag == b189.SEALED_B187_TAG
    assert certificate.source.b187_summary_verified
    assert certificate.source.b187_certificate_parsed
    assert certificate.portal_input.inherited_portal == "F=0_and_0<=sigma<1/3_and_theta>19/20"
    assert certificate.truth.smooth_b182_preimage_excluded


def test_exact_portal_centered_and_theta_comparisons() -> None:
    comparisons = _certificate().exact_comparisons

    assert comparisons.portal_rho_upper.as_fraction() == Fraction(67_201, 12_000) < 6
    assert comparisons.x_upper.as_fraction() == Fraction(64, 9)
    assert comparisons.lambda_squared_upper.as_fraction() == Fraction(55, 64)
    assert comparisons.lambda_fourth_upper.as_fraction() == Fraction(3025, 4096)
    assert comparisons.lambda_fourth_upper.as_fraction() < Fraction(19, 20)
    assert Fraction(16) * Fraction(6) ** 2 / Fraction(3) ** 4 == Fraction(64, 9)


def test_young_calculus_covers_positive_and_zero_lambda() -> None:
    positive_lambda = Fraction(5, 8)
    q = positive_lambda**4
    maximum = 4 * positive_lambda * positive_lambda**3 - 3 * q

    assert maximum == positive_lambda**4
    assert _certificate().young_calculus.zero_case == "Lambda=0_has_supremum_0_as_q_downarrow_0"
    assert _certificate().young_calculus.supremum == "sup_q>0(4*Lambda*q^(3/4)-3*q)=Lambda^4"


def test_direct_sign_barrier_is_an_independent_exact_portal_check() -> None:
    certificate = _certificate()
    portal_square = Fraction(67_201, 12_000) ** 2

    assert portal_square < Fraction(2187, 64)
    assert certificate.direct_sign_barrier.portal_rho_squared_upper.as_fraction() == portal_square
    assert certificate.direct_sign_barrier.rational_intermediate.as_fraction() == Fraction(2187, 64)
    assert certificate.direct_sign_barrier.minimum.as_fraction() == Fraction(27, 4)
    assert certificate.direct_sign_barrier.portal_upper == "p<=rho^2<(67201/12000)^2<2187/64"
    assert (
        certificate.direct_sign_barrier.positive_production_envelope
        == "E_prime>0_implies_p>(pi^4/16)*t^3/(t-1)^2"
    )
    assert (
        certificate.direct_sign_barrier.calculus == "t^3/(t-1)^2>=27/4_for_t>1_with_minimum_at_t=3"
    )
    assert certificate.direct_sign_barrier.pi_lower == "pi>3_implies_27*pi^4/64>2187/64"
    assert certificate.truth.direct_centered_sign_barrier_certified


def test_external_agmon_input_is_explicit_and_not_self_certified() -> None:
    lemma = _certificate().agmon_lemma

    assert not lemma.primary_source_vendored_locally
    assert lemma.primary_source_doi == "10.1512/iumj.2008.57.3716"
    assert lemma.published_source_scope == "scalar_periodic_Agmon_estimate_A7_A14"
    assert (
        lemma.input_status
        == "published_scalar_estimate_with_local_fixed_direction_vector_extension"
    )
    assert "no_sqrt_3_loss" in lemma.fixed_direction_extension
    assert lemma.nonlinear_convention == "A=-Delta_and_N=-P[(u_dot_grad)u]"
    assert lemma.centered_identity == "S=<Au,N>=<(A-E/H)u,N>"
    assert "Lambda^2<=" in lemma.normalized_conclusion
    assert lemma.centered_variance == "D-2*E^2/H>=0_implies_x>=E/H"
    assert not _certificate().truth.cited_vector_agmon_lemma_reproved_from_primary_source


def test_certificate_rejects_dependency_comparison_truth_and_digest_forgery() -> None:
    payload = _certificate_payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first_dependency = dependencies[0]
    assert isinstance(first_dependency, dict)
    first_dependency["sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    comparisons = _section(payload, "exact_comparisons")
    x_upper = _section(comparisons, "x_upper")
    x_upper["numerator"] = 65
    with pytest.raises(ValidationError, match="x upper drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    sign_barrier = _section(payload, "direct_sign_barrier")
    portal_square = _section(sign_barrier, "portal_rho_squared_upper")
    portal_square["numerator"] = 1
    with pytest.raises(ValidationError, match="direct sign-barrier portal square drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    sign_barrier = _section(payload, "direct_sign_barrier")
    minimum = _section(sign_barrier, "minimum")
    minimum["numerator"] = 1
    with pytest.raises(ValidationError, match="direct sign-barrier calculus minimum drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    truth = _section(payload, "truth")
    truth["arbitrary_smooth_nse_trajectory_excluded"] = True
    with pytest.raises(ValidationError):
        _validate_certificate(payload)

    payload = _certificate_payload()
    truth = _section(payload, "truth")
    truth["direct_centered_sign_barrier_certified"] = False
    with pytest.raises(ValidationError):
        _validate_certificate(payload)

    payload = _certificate_payload()
    payload["mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="mathematical payload digest mismatch"):
        _validate_certificate(payload)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "b189-certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")
    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256

    summary = b189.build_b189_summary(
        ROOT,
        (
            ROOT
            / "src/ns_persistence/certification/b182_centered_laplacian_agmon_portal_exclusion.py",
            PROOF,
            RESEARCH,
            EVIDENCE / "README.md",
            CERTIFICATE,
            ROOT / "tests/test_b189_b182_centered_laplacian_agmon_portal_exclusion.py",
        ),
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b189.verify_b189_summary(b189.B189DependencyPaths(root=ROOT), SUMMARY) == summary


def test_fresh_module_build_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh-certificate.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.b182_centered_laplacian_agmon_portal_exclusion",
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


def test_summary_rejects_path_hash_scope_and_truth_forgery(tmp_path: Path) -> None:
    payload = _summary_payload()
    payload["scope"] = "arbitrary_global_regularity_theorem"
    with pytest.raises(ValidationError):
        b189.B189EvidenceSummary.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )

    payload = _summary_payload()
    truth = _section(payload, "truth_boundary")
    truth["clay_problem_solved"] = True
    with pytest.raises(ValidationError):
        b189.B189EvidenceSummary.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first_artifact = artifacts[0]
    assert isinstance(first_artifact, dict)
    first_artifact["sha256"] = "0" * 64
    forged = tmp_path / "forged-hash.json"
    _write_json(forged, payload)
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b189.verify_b189_summary(b189.B189DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    first_artifact = artifacts[0]
    assert isinstance(first_artifact, dict)
    first_artifact["path"] = "README.md"
    forged = tmp_path / "forged-path.json"
    _write_json(forged, payload)
    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        b189.verify_b189_summary(b189.B189DependencyPaths(root=ROOT), forged)


def test_verifier_detects_b187_direct_dependency_mutation_before_inheritance(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "standalone"
    summary = b189.B189EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    paths_to_copy = {
        *(artifact.path for artifact in summary.artifacts),
        *(path for _, path, _ in b189.EXPECTED_DEPENDENCIES),
    }
    for relative_path in paths_to_copy:
        destination = standalone / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    standalone_summary = standalone / SUMMARY.relative_to(ROOT)
    standalone_summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, standalone_summary)

    dependency_path = standalone / b189.EXPECTED_DEPENDENCIES[0][1]
    dependency_path.write_bytes(dependency_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency digest mismatch: b187_source"):
        b189.verify_b189_summary(b189.B189DependencyPaths(root=standalone), standalone_summary)


def test_proof_preserves_specific_scope_and_external_lemma_boundary() -> None:
    proof = PROOF.read_text()
    required = (
        "conditional on the explicit vector Agmon lemma",
        "67201/12000 < 6",
        "3025/4096 < 19/20",
        "primary-source bytes are not vendored",
        "N(u)=-P[(u dot grad)u]",
        "scalar periodic Agmon estimate",
        "no `sqrt(3)` loss",
        "Independent direct centered sign barrier",
        "(67201/12000)^2<2187/64",
        "no assumed smooth B182 preimage exists",
        "does not prove global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required)
    assert "N(u)=P(u dot grad u)" not in proof
    assert "B189 proves arbitrary global regularity" not in proof
