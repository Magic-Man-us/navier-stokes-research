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

from ns_persistence.certification import shear_eigenstate_bifurcation_obstruction as b207

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py"
PROOF = ROOT / "proofs/b207-shear-eigenstate-bifurcation-obstruction.md"
RESEARCH = ROOT / "research/b207-shear-eigenstate-bifurcation-obstruction.md"
EVIDENCE = ROOT / "research/runs/b207-shear-eigenstate-bifurcation-obstruction"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b207-certificate.json"
SUMMARY = EVIDENCE / "b207-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "936b3d9f6ebb8ab14cc08d7f46cc1b3c5471c93089d1e6a55ddd0607e01e7643"
ISOLATED_MODULE_NAME = "isolated_b207_packet"
ISOLATED_ACTION_VERIFY = "verify"
ISOLATED_ACTION_SUMMARY = "summary"
ISOLATED_LOADER_SCRIPT = """
import importlib.util
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
summary_path = root / sys.argv[2]
source_path = root / sys.argv[3]
action = sys.argv[4]
spec = importlib.util.spec_from_file_location("isolated_b207_packet", source_path)
if spec is None or spec.loader is None:
    raise RuntimeError("could not load copied B207 source")
module = importlib.util.module_from_spec(spec)
sys.modules["isolated_b207_packet"] = module
spec.loader.exec_module(module)
module_path = Path(module.__file__).resolve()
if not module_path.is_relative_to(root):
    raise RuntimeError(f"B207 module escaped copied root: {module_path}")
print(module_path)
if action == "verify":
    module.verify_b207_summary(root, summary_path)
elif action == "summary":
    module.build_b207_summary(root)
else:
    raise RuntimeError(f"unexpected isolated action: {action}")
"""


def _certificate() -> b207.B207ShearEigenstateBifurcationCertificate:
    return b207.build_b207_shear_eigenstate_bifurcation_obstruction()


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


def _validate_certificate(payload: JsonObject) -> b207.B207ShearEigenstateBifurcationCertificate:
    return b207.B207ShearEigenstateBifurcationCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _copy_b207_artifact_root(destination: Path) -> Path:
    for _, relative_path in b207.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        target = destination / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    summary = destination / SUMMARY.relative_to(ROOT)
    summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, summary)
    return summary


def _run_isolated_b207(
    root: Path, summary: Path, action: str, *, check: bool
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (
            sys.executable,
            "-I",
            "-B",
            "-c",
            ISOLATED_LOADER_SCRIPT,
            str(root),
            str(summary.relative_to(root)),
            str(SOURCE.relative_to(ROOT)),
            action,
        ),
        cwd=root,
        check=check,
        capture_output=True,
        text=True,
    )


def test_two_shell_shear_has_exact_rayleigh_quotient_and_defect() -> None:
    assert b207.exact_base_witness_values() == (
        Fraction(1),
        Fraction(5, 2),
        Fraction(5, 2),
    )
    defect = b207.exact_defect_field()
    assert defect == (
        ((0, 0, -2), (((Fraction(3, 4)), Fraction()), b207.ZERO_COMPLEX, b207.ZERO_COMPLEX)),
        ((0, 0, -1), (((Fraction(-3, 4)), Fraction()), b207.ZERO_COMPLEX, b207.ZERO_COMPLEX)),
        ((0, 0, 1), (((Fraction(-3, 4)), Fraction()), b207.ZERO_COMPLEX, b207.ZERO_COMPLEX)),
        ((0, 0, 2), (((Fraction(3, 4)), Fraction()), b207.ZERO_COMPLEX, b207.ZERO_COMPLEX)),
    )
    witness = _certificate().mathematics.witness

    assert witness.lambda0.as_fraction() == Fraction(5, 2)
    assert witness.first_physical_defect_amplitude.as_fraction() == Fraction(-3, 2)
    assert witness.second_physical_defect_amplitude.as_fraction() == Fraction(3, 2)
    assert witness.base_divergence_free
    assert witness.hermitian


def test_quadratic_opposite_horizontal_pairs_reconstruct_the_defect_exactly() -> None:
    forcing = b207.exact_quadratic_horizontal_zero_field()

    assert forcing == b207.exact_defect_field()
    assert _certificate().mathematics.witness.forcing_matches_defect
    assert _certificate().mathematics.fourier_gate.exact_ordered_formula == (
        "(Pi0*N(h))_(K_n)=-i*n*sum_(p+q=K_n)_(h_p)_3*(h_q)_horizontal"
    )
    assert _certificate().mathematics.fourier_gate.parseval_or_volume_factor == (
        "none_in_the_Fourier_coefficient_identity"
    )


def test_exact_forcing_witness_is_not_a_linearized_kernel_tangent() -> None:
    assert b207.exact_nonkernel_output() == (
        (1, 0, 2),
        (
            (Fraction(), Fraction(-3, 5)),
            b207.ZERO_COMPLEX,
            (Fraction(), Fraction(3, 10)),
        ),
    )
    witness = _certificate().mathematics.witness
    truth = _certificate().mathematics.truth

    assert not witness.perturbation_is_linearized_kernel_tangent
    assert not truth.forcing_witness_is_branch_tangent
    assert not truth.nonzero_beta_branch_excluded


def test_linear_range_and_c1_branch_obstruction_are_stated_without_surjectivity() -> None:
    linearization = _certificate().mathematics.linearization
    derivative = _certificate().mathematics.derivative_range

    assert linearization.derivative == "DN(v0)h=-P*(f*partial_x(h)+h_3*f_prime*e1)"
    assert linearization.exact_projection == ("Pi0*DN(v0)h=0_for_every_mean_zero_divergence_free_h")
    assert derivative.missing_parameter_direction == "g0_is_not_in_Range(DN(v0))"
    assert "beta_prime(0)=0" in derivative.branch_tangent
    assert "span(g0)" in derivative.horizontal_zero_range
    assert "psi(z)*e2" in derivative.infinite_cokernel
    assert not derivative.derivative_surjective
    assert not derivative.standard_implicit_function_transversality_certified


def test_local_quadratic_bound_has_precise_sobolev_and_local_denominator_scope() -> None:
    local = _certificate().mathematics.local_quadratic

    assert "s>3/2" in local.regularity
    assert "H^(s+2)" in local.regularity
    assert "abs(ell((L-lambda(v))*v))>=1/2" in local.local_denominator
    assert "Pi0*N(w_perp)" in local.exact_projection
    assert "abs(beta)<=2*C_s_v0" in local.conclusion
    assert local.no_uniform_constant_claimed


def test_second_order_and_rayleigh_gates_stop_before_a_branch() -> None:
    second = _certificate().mathematics.second_order
    rayleigh = _certificate().mathematics.rayleigh_kernel

    assert second.first_order_gate == "DN(v0)h=0"
    assert second.full_second_order_gate == "DN(v0)k+N(h)=b*g0"
    assert second.projected_gate == "Pi0*N(h)=b*g0"
    assert second.necessary_not_sufficient
    assert "f*(W_second-kappa^2*W)-f_second*W=0" in rayleigh.necessary_equation
    assert "xi=0_block_is_separate" in rayleigh.zero_streamwise_boundary
    assert "nonhorizontal_h_in_kernel" in rayleigh.next_gate


def test_scaling_viscosity_b205_boundary_and_single_shell_exception_are_exact() -> None:
    scaling = _certificate().mathematics.scaling
    exception = _certificate().mathematics.single_shell_exception

    assert "F(c*v,c*beta)=c^2*F(v,beta)" in scaling.amplitude
    assert scaling.equality_interval == "B204_equality_interval_requires_beta=2nu"
    assert "nu=(b/2)*epsilon^2" in scaling.branch_viscosity
    assert "not_evidence_for_a_branch" in scaling.b205_boundary
    assert "perfect_squares" in scaling.b205_slice_difference
    assert "F(v0,beta)=0_for_every_beta" in exception.statement
    assert exception.multishell_hypothesis_essential


def test_truth_boundary_rejects_gap_history_and_clay_overclaims() -> None:
    truth = _certificate().mathematics.truth

    assert truth.exact_full_pde_linearization_certified
    assert truth.exact_horizontal_projection_obstruction_certified
    assert truth.beta_prime_zero_for_c1_branches_certified
    assert truth.local_quadratic_beta_bound_certified
    assert truth.exact_second_order_gate_certified
    assert truth.exact_quadratic_forcing_witness_certified
    assert not truth.derivative_surjectivity_certified
    assert not truth.uniform_residual_gap_certified
    assert not truth.b205_boundary_is_branch_evidence
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("base", "base shear witness drifted"),
        ("perturbation", "perturbation witness drifted"),
        ("forcing", "quadratic forcing witness drifted"),
        ("nonkernel", "nonkernel output witness drifted"),
        ("lambda", "scalar witness drifted"),
        ("derivative", "Input should be"),
        ("surjective", "Input should be False"),
        ("tangent", "Input should be False"),
        ("b205", "Input should be False"),
        ("branch", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    witness = _mapping(mathematics, "witness")
    if mutation == "base":
        coefficient = _sequence(witness, "base_field")[0]
        assert isinstance(coefficient, dict)
        value = _mapping(coefficient, "value")
        first = _mapping(value, "first")
        _mapping(first, "real")["numerator"] = 3
    elif mutation == "perturbation":
        coefficient = _sequence(witness, "perturbation_field")[1]
        assert isinstance(coefficient, dict)
        value = _mapping(coefficient, "value")
        first = _mapping(value, "first")
        _mapping(first, "imaginary")["numerator"] = 1
    elif mutation == "forcing":
        coefficient = _sequence(witness, "quadratic_horizontal_zero_field")[0]
        assert isinstance(coefficient, dict)
        value = _mapping(coefficient, "value")
        first = _mapping(value, "first")
        _mapping(first, "real")["numerator"] = 1
    elif mutation == "nonkernel":
        coefficient = _mapping(witness, "nonkernel_output")
        value = _mapping(coefficient, "value")
        first = _mapping(value, "first")
        _mapping(first, "imaginary")["numerator"] = -2
    elif mutation == "lambda":
        _mapping(witness, "lambda0")["numerator"] = 7
    elif mutation == "derivative":
        _mapping(mathematics, "linearization")["derivative"] = "DN(v0)h=0"
    elif mutation == "surjective":
        _mapping(mathematics, "derivative_range")["derivative_surjective"] = True
    elif mutation == "tangent":
        witness["perturbation_is_linearized_kernel_tangent"] = True
    elif mutation == "b205":
        _mapping(mathematics, "truth")["b205_boundary_is_branch_evidence"] = True
    else:
        assert mutation == "branch"
        _mapping(mathematics, "truth")["nonzero_beta_branch_excluded"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_is_strict_frozen_and_rejects_unreduced_rationals() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b207.B207ShearEigenstateBifurcationCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        b207.ExactRational.model_validate({"numerator": 2, "denominator": 4}, strict=True)


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.target_source_sha256 == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b207.build_b207_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b207.verify_b207_summary(ROOT, SUMMARY) == summary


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
            "ns_persistence.certification.shear_eigenstate_bifurcation_obstruction",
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
            "ns_persistence.certification.shear_eigenstate_bifurcation_obstruction",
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


def test_summary_verifies_in_root_containing_only_b207_artifacts(tmp_path: Path) -> None:
    standalone = tmp_path / "b207-only"
    summary = _copy_b207_artifact_root(standalone)

    assert not (standalone / "src/ns_persistence/certification/equality_tail_depletion.py").exists()
    result = _run_isolated_b207(standalone, summary, ISOLATED_ACTION_VERIFY, check=True)
    assert result.stdout.strip() == str((standalone / SOURCE.relative_to(ROOT)).resolve())


def test_isolated_verifier_rejects_each_dependency_mutation_and_missing_proof(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "b207-mutations"
    summary = _copy_b207_artifact_root(standalone)

    for role, relative_path in b207.EXPECTED_EVIDENCE_ARTIFACTS:
        path = standalone / relative_path
        original = path.read_bytes()
        path.write_bytes(original + b"\n")
        result = _run_isolated_b207(standalone, summary, ISOLATED_ACTION_VERIFY, check=False)
        assert result.returncode != 0
        assert f"artifact digest mismatch: {role}" in result.stderr
        path.write_bytes(original)

    proof = standalone / PROOF.relative_to(ROOT)
    proof.unlink()
    result = _run_isolated_b207(standalone, summary, ISOLATED_ACTION_VERIFY, check=False)
    assert result.returncode != 0
    assert "artifact missing: proof" in result.stderr


def test_isolated_summary_build_rejects_indent_drift_with_stale_certificate(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "b207-indent-drift"
    summary = _copy_b207_artifact_root(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_text(
        source.read_text().replace("JSON_INDENT: Final[int] = 2", "JSON_INDENT: Final[int] = 4", 1)
    )

    result = _run_isolated_b207(standalone, summary, ISOLATED_ACTION_SUMMARY, check=False)
    assert result.returncode != 0
    assert "B207 certificate does not match the canonical source build" in result.stderr


def test_copied_production_cli_rejects_coordinated_source_and_summary_resign(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "b207-source-resign"
    summary = _copy_b207_artifact_root(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    artifacts = _sequence(payload, "artifacts")
    source_artifact = next(
        artifact
        for artifact in artifacts
        if isinstance(artifact, dict) and artifact.get("role") == "python_source"
    )
    assert isinstance(source_artifact, dict)
    source_artifact["sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    result = subprocess.run(
        (
            sys.executable,
            "-I",
            "-B",
            str(source),
            "verify",
            str(standalone),
            str(summary.relative_to(standalone)),
        ),
        cwd=standalone,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode != 0
    assert "B207 certificate does not match the canonical source build" in result.stderr


def test_summary_rejects_artifact_path_and_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b207.verify_b207_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b207.verify_b207_summary(ROOT, forged)


def test_proof_and_research_preserve_the_exact_stop_gate() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "\\Pi_0DN(v_0)h=0" in proof
    assert "\\beta'(0)=0" in proof
    assert "not surjective" in proof
    assert "\\Pi_0N(h)=bg_0" in proof
    assert "not a branch tangent" in proof
    assert "B205" in research
    assert "compatible" in research
    assert "not evidence" in research
    assert "no uniform residual gap" in research
    assert "no continuation" in research
    assert "no Clay result" in research
    assert "no literature-novelty claim" in research


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, SUMMARY)

    assert all(path.is_file() for path in expected)
