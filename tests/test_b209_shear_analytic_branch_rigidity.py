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

from ns_persistence.certification import shear_analytic_branch_rigidity as b209

type JsonObject = dict[str, object]
type ProcessEnvironment = dict[str, str]
type SummaryArtifactTuple = tuple[str, str, str]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
TEST = Path(__file__).resolve()
SOURCE = ROOT / "src/ns_persistence/certification/shear_analytic_branch_rigidity.py"
PROOF = ROOT / "proofs/b209-shear-analytic-branch-rigidity.md"
RESEARCH = ROOT / "research/b209-shear-analytic-branch-rigidity.md"
EVIDENCE = ROOT / "research/runs/b209-shear-analytic-branch-rigidity"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b209-certificate.json"
SUMMARY = EVIDENCE / "b209-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "5377fe7f055b0858548eed46e8b1f9aa4aac0e3aedb886649ef21d06a2ede9f2"
EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS: tuple[SummaryArtifactTuple, ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_analytic_branch_rigidity.py",
        "7bc9a96076de2a0cd479e80cc3500b30e4a9df6fabc25bad95c035061acb5892",
    ),
    (
        "proof",
        "proofs/b209-shear-analytic-branch-rigidity.md",
        "5778891fc1b5ad0ed6cd8e51c5e5cfeb5d54d935d7c8e0fece178ae42fe77f21",
    ),
    (
        "research_record",
        "research/b209-shear-analytic-branch-rigidity.md",
        "6f4b84c7330841153d7d746b25b9f5774922fe1342845a5d3fedfcd6ea0d6c45",
    ),
    (
        "evidence_readme",
        "research/runs/b209-shear-analytic-branch-rigidity/README.md",
        "bab0ea103f80dd1d7e0e6fe0011e22bc94c0c8cfb8215e2df1917959dc67f456",
    ),
    (
        "certificate",
        "research/runs/b209-shear-analytic-branch-rigidity/b209-certificate.json",
        "101735eb47fc89f3cac996bdb8fcae0b990a42378bfb0bd06dc132c25b1326cf",
    ),
)


def _certificate() -> b209.B209ShearAnalyticBranchRigidityCertificate:
    return b209.build_b209_shear_analytic_branch_rigidity()


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _mapping(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _resign_mathematics(payload: JsonObject) -> None:
    mathematics = _mapping(payload, "mathematics")
    payload["mathematical_sha256"] = hashlib.sha256(
        JSON_OBJECT_ADAPTER.dump_json(mathematics)
    ).hexdigest()


def _validate_certificate(payload: JsonObject) -> b209.B209ShearAnalyticBranchRigidityCertificate:
    return b209.B209ShearAnalyticBranchRigidityCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _isolated_environment(root: Path) -> ProcessEnvironment:
    return dict(os.environ, PYTHONPATH=str(root / "src"), PYTHONNOUSERSITE="1")


def _assert_direct_module_import(root: Path, environment: ProcessEnvironment) -> None:
    probe = subprocess.run(
        (
            sys.executable,
            "-B",
            "-c",
            (
                "from pathlib import Path; "
                "import ns_persistence.certification.shear_analytic_branch_rigidity as module; "
                "print(Path(module.__file__).resolve())"
            ),
        ),
        cwd=root,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )
    module_path = Path(probe.stdout.strip())
    assert module_path.is_relative_to(root.resolve())


def _copy_b209_artifacts(root: Path) -> None:
    for _, relative_path in b209.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    summary = root / SUMMARY.relative_to(ROOT)
    summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, summary)
    for package in (root / "src/ns_persistence", root / "src/ns_persistence/certification"):
        package.mkdir(parents=True, exist_ok=True)
        (package / "__init__.py").write_text("")


def _resign_artifact(payload: JsonObject, role: str, path: Path) -> None:
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    for artifact in artifacts:
        assert isinstance(artifact, dict)
        if artifact["role"] == role:
            artifact["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            return
    raise AssertionError(f"missing artifact role: {role}")


def _assert_independent_summary_anchors(payload: JsonObject) -> None:
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    observed: list[SummaryArtifactTuple] = []
    for artifact in artifacts:
        assert isinstance(artifact, dict)
        role = artifact["role"]
        path = artifact["path"]
        sha256 = artifact["sha256"]
        assert isinstance(role, str)
        assert isinstance(path, str)
        assert isinstance(sha256, str)
        observed.append((role, path, sha256))
    expected = (
        *EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS,
        (
            "test",
            "tests/test_b209_shear_analytic_branch_rigidity.py",
            hashlib.sha256(TEST.read_bytes()).hexdigest(),
        ),
    )
    assert tuple(observed) == expected, "B209 independent summary anchors drifted"


def test_two_shell_base_has_exact_spectral_gap_center() -> None:
    assert b209.exact_base_values() == (Fraction(1), Fraction(5, 2), Fraction(5, 2))
    witness = _certificate().mathematics.witness

    assert witness.lambda0.as_fraction() == Fraction(5, 2)
    assert witness.lower_gap_endpoint.as_fraction() == Fraction(2)
    assert witness.upper_gap_endpoint.as_fraction() == Fraction(4)


def test_rayleigh_root_data_and_internal_kernel_ledger_are_exact() -> None:
    assert b209.exact_root_values() == (
        Fraction(1, 2),
        Fraction(3, 2),
        Fraction(-1),
        Fraction(-3),
    )
    kernel = _certificate().mathematics.streamwise_kernel

    assert kernel.rayleigh_equation == "f*(W_second-kappa^2*W)-f_second*W=0"
    assert "derivative(f^2*phi_prime)" in kernel.divergence_identity
    assert "f*W_prime-f_prime*W" in kernel.boundary_flux
    assert "kappa^2*f^2*abs(phi)^2" in kernel.positive_integral
    assert kernel.conclusion.endswith("=zero")
    assert kernel.proved_inside_b209_without_b208_artifact_dependency


def test_energy_pairing_alone_is_insufficient_but_both_pairings_close_variance() -> None:
    assert b209.exact_variance_values() == (
        Fraction(1),
        Fraction(5, 2),
        Fraction(17, 2),
        Fraction(),
        Fraction(9, 4),
    )
    pairings = _certificate().mathematics.planar_pairings

    assert pairings.energy_cancellation == "inner(N2(q),q)=0"
    assert "q_dot_grad(omega)" in pairings.enstrophy_cancellation
    assert "norm((L-lambda)*q)^2" in pairings.variance_identity


def test_streamwise_multishell_distinction_is_exact_and_not_an_eigenstate_claim() -> None:
    assert b209.exact_distinction_values() == (
        Fraction(3, 2),
        Fraction(3),
        Fraction(2),
        Fraction(1),
        Fraction(2),
        Fraction(2),
    )
    witness = _certificate().mathematics.witness
    classification = _certificate().mathematics.classification

    assert witness.distinction_u_is_multishell
    assert witness.distinction_is_pairing_only_not_exact_eigenstate
    assert "does_not_force_LU=lambda*U" in classification.streamwise_distinction


def test_planar_spectrum_is_discrete_and_has_no_shell_three() -> None:
    assert b209.is_planar_stokes_eigenvalue(0)
    assert b209.is_planar_stokes_eigenvalue(1)
    assert b209.is_planar_stokes_eigenvalue(2)
    assert not b209.is_planar_stokes_eigenvalue(3)
    assert b209.is_planar_stokes_eigenvalue(4)
    assert b209.is_planar_stokes_eigenvalue(5)
    assert not b209.is_planar_stokes_eigenvalue(-1)
    classification = _certificate().mathematics.classification
    assert "shell_3_is_absent" in classification.local_gap
    assert "2<lambda(v)<4" in classification.local_gap
    assert "maximal_strict_open_spectral_gap" in classification.endpoints


def test_exact_2d3c_split_separates_q_nonzero_and_q_zero_cases() -> None:
    split = _certificate().mathematics.leray_split
    classification = _certificate().mathematics.classification

    assert split.exact_nonlinearity == "N(v)=(-q_dot_grad(U),-P2(q_dot_grad(q)))"
    assert "identity_on_the_streamwise_component" in split.projection
    assert "Lq=lambda(v)*q" in classification.q_nonzero_case
    assert "does_not_force_LU" in classification.streamwise_distinction
    assert "(L-lambda(v))*U=0" in classification.q_zero_case


def test_banach_analytic_coefficient_induction_reaches_beta_identically_zero() -> None:
    analytic = _certificate().mathematics.analytic_induction

    assert "Banach_norm" in analytic.branch
    assert analytic.beta_zero_order.endswith("beta(0)=0")
    assert "DN(v0)*(I-Pix)*v_n=0" in analytic.coefficient_step
    assert "(I-Pix)*v_n=0_for_every_n" in analytic.kernel_use
    assert "Banach_norm_convergence" in analytic.convergence
    assert "2<lambda(v(t))<4" in analytic.lambda_neighborhood
    assert "beta(t)=0_for_every_small_abs(t)" in analytic.conclusion
    assert analytic.formal_or_modewise_analyticity_is_insufficient


def test_smooth_branch_has_flat_streamwise_and_beta_jets_but_not_pointwise_rigidity() -> None:
    smooth = _certificate().mathematics.smooth_jets
    truth = _certificate().mathematics.truth

    assert "every_derivative_at_0_of_(I-Pix)*v" in smooth.streamwise_flatness
    assert "Pix*N(r)_flat" in smooth.projected_equation
    assert "L*q_d=(5/2)*q_d" in smooth.nonzero_q_jet_case
    assert "coefficient_times_g0=0" in smooth.zero_q_jet_case
    assert "beta^(n)(0)=0" in smooth.conclusion
    assert not smooth.flat_branch_excluded
    assert truth.smooth_beta_jets_zero_certified
    assert not truth.flat_smooth_branch_excluded


def test_truth_boundary_rejects_full_state_gap_and_clay_overclaims() -> None:
    truth = _certificate().mathematics.truth

    assert truth.streamwise_kernel_proved_self_contained
    assert truth.exact_2d3c_leray_split_certified
    assert truth.planar_energy_enstrophy_pairings_certified
    assert truth.q_nonzero_forces_q_single_shell_not_full_v
    assert truth.q_zero_forces_u_single_shell
    assert truth.local_x_independent_gap_certified
    assert truth.local_real_analytic_beta_zero_certified
    assert not truth.full_state_single_shell_in_q_nonzero_case_certified
    assert not truth.beta_zero_deformations_excluded
    assert not truth.nonlocal_beta_nonzero_states_excluded
    assert not truth.uniform_residual_gap_certified
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("root", "Rayleigh root witness drifted"),
        ("variance", "pairing variance witness drifted"),
        ("distinction", "streamwise distinction witness drifted"),
        ("kernel", "Input should be"),
        ("dependency", "Input should be True"),
        ("split", "Input should be"),
        ("pairing", "Input should be"),
        ("classification", "Input should be"),
        ("analytic", "Input should be True"),
        ("smooth", "Input should be False"),
        ("full_state", "Input should be False"),
        ("flat", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    witness = _mapping(mathematics, "witness")
    if mutation == "root":
        _mapping(witness, "simple_root_cosine")["numerator"] = 3
    elif mutation == "variance":
        _mapping(witness, "variance_example_enstrophy_defect")["numerator"] = 11
    elif mutation == "distinction":
        _mapping(witness, "distinction_u_mass")["numerator"] = 5
    elif mutation == "kernel":
        _mapping(mathematics, "streamwise_kernel")["rayleigh_equation"] = "W=0"
    elif mutation == "dependency":
        _mapping(mathematics, "streamwise_kernel")[
            "proved_inside_b209_without_b208_artifact_dependency"
        ] = False
    elif mutation == "split":
        _mapping(mathematics, "leray_split")["exact_nonlinearity"] = "N(v)=0"
    elif mutation == "pairing":
        _mapping(mathematics, "planar_pairings")["enstrophy_cancellation"] = "unknown"
    elif mutation == "classification":
        _mapping(mathematics, "classification")["streamwise_distinction"] = (
            "full_state_is_single_shell"
        )
    elif mutation == "analytic":
        _mapping(mathematics, "analytic_induction")[
            "formal_or_modewise_analyticity_is_insufficient"
        ] = False
    elif mutation == "smooth":
        _mapping(mathematics, "smooth_jets")["flat_branch_excluded"] = True
    elif mutation == "full_state":
        _mapping(mathematics, "truth")["full_state_single_shell_in_q_nonzero_case_certified"] = True
    else:
        assert mutation == "flat"
        _mapping(mathematics, "truth")["flat_smooth_branch_excluded"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_is_strict_frozen_and_rejects_unreduced_rationals() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b209.B209ShearAnalyticBranchRigidityCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        b209.ExactRational.model_validate({"numerator": 2, "denominator": 4}, strict=True)


def test_schema_forbids_extras_and_preserves_required_truth_boundary() -> None:
    schema = b209.B209ShearAnalyticBranchRigidityCertificate.model_json_schema()

    assert schema["additionalProperties"] is False
    truth_schema = schema["$defs"]["TruthBoundary"]
    assert isinstance(truth_schema, dict)
    assert truth_schema["additionalProperties"] is False
    required = truth_schema["required"]
    assert isinstance(required, list)
    assert "flat_smooth_branch_excluded" in required
    assert "clay_problem_solved" in required


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b209.build_b209_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b209.verify_b209_summary(ROOT, SUMMARY) == summary


def test_summary_has_exact_order_and_independent_literal_anchors() -> None:
    _assert_independent_summary_anchors(_summary_payload())


def test_fresh_module_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)
    environment = _isolated_environment(standalone)
    _assert_direct_module_import(standalone, environment)
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.shear_analytic_branch_rigidity",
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
            "ns_persistence.certification.shear_analytic_branch_rigidity",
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


def test_summary_verifies_in_root_containing_only_b209_artifacts(tmp_path: Path) -> None:
    standalone = tmp_path / "b209-only"
    _copy_b209_artifacts(standalone)
    summary = standalone / SUMMARY.relative_to(ROOT)

    assert not (
        standalone / "src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py"
    ).exists()
    environment = _isolated_environment(standalone)
    _assert_direct_module_import(standalone, environment)
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.shear_analytic_branch_rigidity",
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


def test_verifier_rejects_deleted_artifact(tmp_path: Path) -> None:
    standalone = tmp_path / "deleted"
    _copy_b209_artifacts(standalone)
    research = standalone / RESEARCH.relative_to(ROOT)
    research.unlink()

    with pytest.raises(FileNotFoundError):
        b209.verify_b209_summary(standalone, standalone / SUMMARY.relative_to(ROOT))


def test_verifier_rejects_coordinated_certificate_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "certificate-resign"
    _copy_b209_artifacts(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    certificate.write_bytes(certificate.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "certificate", certificate)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match="canonical certificate bytes drifted"):
        b209.verify_b209_summary(standalone, summary)


def test_verifier_rejects_coordinated_proof_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "proof-resign"
    _copy_b209_artifacts(standalone)
    proof = standalone / PROOF.relative_to(ROOT)
    proof.write_bytes(proof.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "proof", proof)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match="independent artifact digest mismatch: proof"):
        b209.verify_b209_summary(standalone, summary)


def test_copied_cli_rejects_coordinated_source_and_summary_resign(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "source-resign"
    _copy_b209_artifacts(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "python_source", source)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    environment = _isolated_environment(standalone)
    _assert_direct_module_import(standalone, environment)
    result = subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.shear_analytic_branch_rigidity",
            "verify",
            ".",
            str(summary.relative_to(standalone)),
        ),
        cwd=standalone,
        check=False,
        capture_output=True,
        env=environment,
        text=True,
    )
    assert result.returncode != 0
    assert "B209 canonical certificate bytes drifted" in result.stderr
    with pytest.raises(AssertionError, match="independent summary anchors drifted"):
        _assert_independent_summary_anchors(payload)


def test_verifier_rejects_noncanonical_summary_bytes(tmp_path: Path) -> None:
    standalone = tmp_path / "summary-format"
    _copy_b209_artifacts(standalone)
    summary = standalone / SUMMARY.relative_to(ROOT)
    summary.write_bytes(summary.read_bytes() + b"\n")

    with pytest.raises(ValueError, match="canonical summary bytes drifted"):
        b209.verify_b209_summary(standalone, summary)


def test_summary_rejects_artifact_path_and_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b209.verify_b209_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b209.verify_b209_summary(ROOT, forged)


def test_proof_and_research_preserve_the_exact_stop_gate() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "Lq=\\lambda(v)q" in proof
    assert "does not imply" in proof
    assert "\\beta(t)=0" in proof
    assert "every derivative" in proof
    assert "flat" in proof
    assert "not exclude" in proof
    assert "Banach-norm" in research
    assert "no uniform residual gap" in research
    assert "no continuation" in research
    assert "no Clay result" in research
    assert "no literature-novelty claim" in research


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, TEST, SUMMARY)

    assert all(path.is_file() for path in expected)
