from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import finite_mode_nonzero_beta_isolation as b210

type JsonObject = dict[str, object]
type ProcessEnvironment = dict[str, str]
type SummaryArtifactTuple = tuple[str, str, str]
type IntegerWaveVector = tuple[int, int, int]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
TEST = Path(__file__).resolve()
SOURCE = ROOT / "src/ns_persistence/certification/finite_mode_nonzero_beta_isolation.py"
PROOF = ROOT / "proofs/b210-finite-mode-nonzero-beta-isolation.md"
RESEARCH = ROOT / "research/b210-finite-mode-nonzero-beta-isolation.md"
EVIDENCE = ROOT / "research/runs/b210-finite-mode-nonzero-beta-isolation"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b210-certificate.json"
SUMMARY = EVIDENCE / "b210-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "0df2093a41e7797ece5a1b56218a508165a394665d147b5d236f2de2d6497a93"
EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS: tuple[SummaryArtifactTuple, ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/finite_mode_nonzero_beta_isolation.py",
        "bd58fdf82e45dd014e4cbb866b834c07b5b542863c350aea09f34d41e76fc470",
    ),
    (
        "proof",
        "proofs/b210-finite-mode-nonzero-beta-isolation.md",
        "6c725f9879e265ff66d4b3f0a511acd90fa5bf618921a7f53dddb671fa7a40cc",
    ),
    (
        "research_record",
        "research/b210-finite-mode-nonzero-beta-isolation.md",
        "ff4aba468598e9856b5400e49d4066d8da33da82c03f12fe343d2dc8d9db0ab2",
    ),
    (
        "evidence_readme",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/README.md",
        "124d766ef7cabd1807c6f0fe33a12f2d248f7eb6b5b561ba191f77c68e13cb1a",
    ),
    (
        "certificate",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/b210-certificate.json",
        "c95609499a1f8409a2c2e7e0e6fd522c736b5097e7f05787131d56294fc7ab8b",
    ),
)


def _certificate() -> b210.B210FiniteModeNonzeroBetaIsolationCertificate:
    return b210.build_b210_finite_mode_nonzero_beta_isolation(ROOT)


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_bytes())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_bytes())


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
) -> b210.B210FiniteModeNonzeroBetaIsolationCertificate:
    return b210.B210FiniteModeNonzeroBetaIsolationCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _isolated_environment() -> ProcessEnvironment:
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment["PYTHONNOUSERSITE"] = "1"
    return environment


def _run_isolated_cli(
    root: Path,
    command: str,
    output: Path,
    *,
    check: bool,
) -> subprocess.CompletedProcess[str]:
    bootstrap = (
        "import sys; from pathlib import Path; "
        "sys.path.insert(0, str(Path('src').resolve())); "
        "from ns_persistence.certification.finite_mode_nonzero_beta_isolation "
        "import main; "
        f"sys.argv=['b210','{command}','.',r'{output}']; main()"
    )
    return subprocess.run(
        (sys.executable, "-I", "-B", "-c", bootstrap),
        cwd=root,
        check=check,
        capture_output=True,
        env=_isolated_environment(),
        text=True,
    )


def _assert_direct_module_import(root: Path) -> None:
    probe = subprocess.run(
        (
            sys.executable,
            "-I",
            "-B",
            "-c",
            (
                "import sys; from pathlib import Path; "
                "sys.path.insert(0, str(Path('src').resolve())); "
                "import ns_persistence; import ns_persistence.certification; "
                "import ns_persistence.certification.shear_analytic_branch_rigidity as b209; "
                "import ns_persistence.certification.finite_mode_nonzero_beta_isolation as b210; "
                "print(Path(ns_persistence.__file__).resolve()); "
                "print(Path(ns_persistence.certification.__file__).resolve()); "
                "print(Path(b209.__file__).resolve()); print(Path(b210.__file__).resolve())"
            ),
        ),
        cwd=root,
        check=True,
        capture_output=True,
        env=_isolated_environment(),
        text=True,
    )
    paths = tuple(Path(line).resolve() for line in probe.stdout.splitlines())
    assert len(paths) == 4
    assert all(path.is_relative_to(root.resolve()) for path in paths)


def _copy_packet(root: Path) -> None:
    relative_paths = {
        *(path for _, path in b210.EXPECTED_EVIDENCE_ARTIFACTS),
        *(path for _, path, _ in b210.EXPECTED_B209_ARTIFACTS),
        str(SUMMARY.relative_to(ROOT)),
    }
    for relative_path in relative_paths:
        source = ROOT / relative_path
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    for package in (root / "src/ns_persistence", root / "src/ns_persistence/certification"):
        package.mkdir(parents=True, exist_ok=True)
        (package / "__init__.py").write_text("")


def _resign_artifact(payload: JsonObject, role: str, path: Path) -> None:
    artifacts = _sequence(payload, "artifacts")
    for artifact in artifacts:
        assert isinstance(artifact, dict)
        if artifact["role"] == role:
            artifact["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            return
    raise AssertionError(f"missing artifact role: {role}")


def _assert_independent_summary_anchors(payload: JsonObject) -> None:
    observed: list[SummaryArtifactTuple] = []
    for artifact in _sequence(payload, "artifacts"):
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
            "tests/test_b210_finite_mode_nonzero_beta_isolation.py",
            hashlib.sha256(TEST.read_bytes()).hexdigest(),
        ),
    )
    assert tuple(observed) == expected, "B210 independent summary anchors drifted"


def test_exact_K_J_and_absent_output_witness_is_independently_reconstructed() -> None:
    base: tuple[IntegerWaveVector, ...] = (
        (0, 0, -2),
        (0, 0, -1),
        (0, 0, 1),
        (0, 0, 2),
    )
    sums = {
        (first[0] + second[0], first[1] + second[1], first[2] + second[2])
        for first in base
        for second in base
    }
    outputs = tuple(sorted(set(base) | sums))
    absent = tuple(mode for mode in outputs if mode != (0, 0, 0) and mode not in base)
    zero_pairs = sum(
        (
            first[0] + second[0],
            first[1] + second[1],
            first[2] + second[2],
        )
        == (0, 0, 0)
        for first in base
        for second in base
    )

    assert outputs == tuple((0, 0, third) for third in range(-4, 5))
    assert absent == ((0, 0, -4), (0, 0, -3), (0, 0, 3), (0, 0, 4))
    assert zero_pairs == 4
    assert b210.exact_output_modes() == (base, outputs, absent)
    assert b210.exact_witness_counts() == (4, 9, 4, 4, 2, 12, 13, 4, 24, 28)


def test_full_equation_uses_absent_outputs_and_zero_output_is_automatic() -> None:
    system = _certificate().mathematics.polynomial_system

    assert system.output_set == "J=K_union_(K+K)_with_ordered_Minkowski_sum"
    assert "for_k_in_K_H*N_k" in system.supported_output_equation
    assert "(K+K)_without_K" in system.absent_output_equation
    assert system.outside_output_set == "for_k_outside_J_both_N_k_and_v_k_are_zero"
    assert "periodic_divergence" in system.zero_output
    assert "full_untruncated" in system.equivalence
    assert system.no_galerkin_truncation


def test_real_coordinate_degree_ledger_is_exact() -> None:
    coordinates = _certificate().mathematics.real_coordinates
    witness = _certificate().mathematics.witness

    assert "v_minus_k=conjugate(v_k)" in coordinates.Hermitian_coordinates
    assert "linear_polynomials" in coordinates.divergence_constraints
    assert "clears_denominators" in coordinates.leray_coefficients
    assert coordinates.degree_one.endswith("degree_1")
    assert coordinates.degree_two.endswith("degree_2")
    assert coordinates.degree_four.endswith("degree_at_most_4")
    assert witness.real_velocity_coordinate_count == 12
    assert witness.total_polynomial_equation_count == 28


def test_curve_selection_hypotheses_and_analytic_extension_are_all_recorded() -> None:
    curve = _certificate().mathematics.curve_selection

    assert "section_3_Lemma_3.1" in curve.source
    assert "strict_polynomial_inequalities" in curve.lemma
    assert "one_fixed_beta_sign" in curve.accumulation
    assert curve.open_set == "U_is_H(v0+w)>0_together_with_sign*beta>0"
    assert "two_strict_polynomial_inequalities" in curve.hypothesis_mapping
    assert "identity_theorem" in curve.one_sided_extension
    assert "Banach_norm_real_analytic" in curve.topology_transfer
    assert "B209_forces_beta_identically_zero" in curve.contradiction


def test_isolation_quantifiers_and_frequency_escape_are_not_uniformized() -> None:
    mathematics = _certificate().mathematics
    isolation = mathematics.isolation
    escape = mathematics.frequency_escape
    truth = mathematics.truth

    assert "for_each_fixed_s>3/2" in isolation.quantifiers
    assert "delta_(s,K)>0" in isolation.quantifiers
    assert isolation.conclusion.endswith("then_beta=0")
    assert "no_uniform_radius" in isolation.radius_dependence
    assert "mu_max(v_n)_tends_to_infinity" in escape.conclusion
    assert "no_lower_bound" in escape.amplitude_limit
    assert truth.fixed_K_nonzero_beta_isolation_certified
    assert truth.finite_support_frequency_escape_certified
    assert not truth.K_independent_radius_certified
    assert not truth.escaping_frequency_mass_lower_bound_certified


def test_active_max_shell_is_exact_and_rejects_empty_support() -> None:
    assert b210.active_max_shell(((1, 2, 2), (-3, 0, 0))) == 9
    with pytest.raises(ValueError, match="must be nonempty"):
        b210.active_max_shell(())


def test_sealed_b209_dependency_is_exact_and_canonically_verified() -> None:
    dependency = _certificate().mathematics.dependency
    summary = b210.verify_b209_dependency(ROOT)

    assert dependency.sealed_commit == "0df178a"
    assert dependency.sealed_tag == "breakthrough-209-analytic-shear-branch-rigidity"
    assert dependency.verdict == "EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"
    assert dependency.mathematical_sha256 == b210.B209_MATHEMATICAL_SHA256
    assert len(dependency.artifacts) == 7
    assert summary.mathematical_sha256 == b210.B209_MATHEMATICAL_SHA256


def test_truth_boundary_rejects_infinite_support_trajectory_and_clay_overclaims() -> None:
    truth = _certificate().mathematics.truth

    assert truth.full_finite_support_equation_not_galerkin_certified
    assert not truth.infinite_support_branch_excluded
    assert not truth.smooth_flat_branch_excluded
    assert not truth.beta_zero_deformations_excluded
    assert not truth.trajectory_or_history_statement_certified
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("output", "Input should be"),
        ("zero", "Input should be"),
        ("galerkin", "Input should be True"),
        ("degree", "Input should be"),
        ("milnor", "Input should be"),
        ("extension", "Input should be"),
        ("quantifier", "Input should be"),
        ("count", "coordinate/equation count witness drifted"),
        ("dependency", "B209 dependency artifact closure drifted"),
        ("uniform", "Input should be False"),
        ("mass", "Input should be False"),
        ("clay", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "output":
        _mapping(mathematics, "polynomial_system")["absent_output_equation"] = "N_k=ignored"
    elif mutation == "zero":
        _mapping(mathematics, "polynomial_system")["zero_output"] = "assumed_zero"
    elif mutation == "galerkin":
        _mapping(mathematics, "polynomial_system")["no_galerkin_truncation"] = False
    elif mutation == "degree":
        _mapping(mathematics, "real_coordinates")["degree_four"] = "degree_3"
    elif mutation == "milnor":
        _mapping(mathematics, "curve_selection")["lemma"] = "curve_exists"
    elif mutation == "extension":
        _mapping(mathematics, "curve_selection")["one_sided_extension"] = "assumed"
    elif mutation == "quantifier":
        _mapping(mathematics, "isolation")["quantifiers"] = "uniform_in_K"
    elif mutation == "count":
        _mapping(mathematics, "witness")["total_polynomial_equation_count"] = 27
    elif mutation == "dependency":
        dependency = _mapping(mathematics, "dependency")
        artifacts = _sequence(dependency, "artifacts")
        source = artifacts[0]
        assert isinstance(source, dict)
        source["sha256"] = "0" * 64
    elif mutation == "uniform":
        _mapping(mathematics, "truth")["K_independent_radius_certified"] = True
    elif mutation == "mass":
        _mapping(mathematics, "truth")["escaping_frequency_mass_lower_bound_certified"] = True
    else:
        assert mutation == "clay"
        _mapping(mathematics, "truth")["clay_problem_solved"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_is_strict_frozen_and_schema_forbids_extras() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b210.B210FiniteModeNonzeroBetaIsolationCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    schema = certificate.__class__.model_json_schema()
    assert schema["additionalProperties"] is False
    truth_schema = schema["$defs"]["TruthBoundary"]
    assert isinstance(truth_schema, dict)
    assert truth_schema["additionalProperties"] is False


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.target_source_sha256 == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b210.build_b210_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b210.verify_b210_summary(ROOT, SUMMARY) == summary


def test_summary_has_exact_order_and_independent_literal_anchors() -> None:
    _assert_independent_summary_anchors(_summary_payload())


def test_fresh_isolated_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "b210-only"
    _copy_packet(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)
    _assert_direct_module_import(standalone)

    _run_isolated_cli(standalone, "build", certificate.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "summary", summary.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=True)

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()


def test_verifier_rejects_deleted_B209_dependency(tmp_path: Path) -> None:
    standalone = tmp_path / "deleted-dependency"
    _copy_packet(standalone)
    dependency = standalone / b210.EXPECTED_B209_ARTIFACTS[1][1]
    dependency.unlink()

    with pytest.raises(FileNotFoundError):
        b210.verify_b210_summary(standalone, standalone / SUMMARY.relative_to(ROOT))


def test_verifier_rejects_coordinated_proof_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "proof-resign"
    _copy_packet(standalone)
    proof = standalone / PROOF.relative_to(ROOT)
    proof.write_bytes(proof.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "proof", proof)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match="independent artifact digest mismatch: proof"):
        b210.verify_b210_summary(standalone, summary)


def test_copied_cli_rejects_coordinated_source_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "source-resign"
    _copy_packet(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "python_source", source)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    _assert_direct_module_import(standalone)
    result = _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=False)
    assert result.returncode != 0
    assert "B210 canonical certificate bytes drifted" in result.stderr
    with pytest.raises(AssertionError, match="independent summary anchors drifted"):
        _assert_independent_summary_anchors(payload)


def test_copied_cli_rejects_joint_source_proof_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "source-proof-resign"
    _copy_packet(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    proof = standalone / PROOF.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    proof.write_bytes(proof.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "python_source", source)
    _resign_artifact(payload, "proof", proof)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    _assert_direct_module_import(standalone)
    result = _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=False)
    assert result.returncode != 0
    assert "B210 canonical certificate bytes drifted" in result.stderr
    with pytest.raises(AssertionError, match="independent summary anchors drifted"):
        _assert_independent_summary_anchors(payload)


def test_verifier_rejects_coordinated_certificate_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "certificate-resign"
    _copy_packet(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    certificate.write_bytes(certificate.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "certificate", certificate)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match="canonical certificate bytes drifted"):
        b210.verify_b210_summary(standalone, summary)


def test_summary_rejects_path_digest_and_noncanonical_byte_mutations(tmp_path: Path) -> None:
    forged = tmp_path / "forged.json"
    payload = _summary_payload()
    source = _sequence(payload, "artifacts")[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b210.verify_b210_summary(ROOT, forged)

    payload = _summary_payload()
    proof = _sequence(payload, "artifacts")[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b210.verify_b210_summary(ROOT, forged)

    forged.write_bytes(SUMMARY.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="canonical summary bytes drifted"):
        b210.verify_b210_summary(ROOT, forged)


def test_proof_research_and_readme_preserve_the_stop_line() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    readme = " ".join(EVIDENCE_README.read_text().split())

    assert "J=K\\cup(K+K)" in proof
    assert "by a Galerkin projection" in proof
    assert "Milnor" in proof
    assert "identity theorem" in proof
    assert "\\mu_{\\max}(v_n)" in proof
    assert "no lower bound" in proof
    assert "radius is allowed to depend on `K`" in research
    assert "no `K`-uniform radius" in research
    assert "no Clay result" in research
    assert "no trajectory" in readme


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, TEST, SUMMARY)
    assert all(path.is_file() for path in expected)
