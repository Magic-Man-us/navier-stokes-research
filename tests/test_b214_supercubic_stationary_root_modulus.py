from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from importlib.util import find_spec
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import supercubic_stationary_root_modulus as b214

type JsonObject = dict[str, object]
type ProcessEnvironment = dict[str, str]
type SummaryArtifactTuple = tuple[str, str, str]
type CliCommand = str
type MutationName = str
type ExpectedMessage = str

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
TEST = Path(__file__).resolve()
SOURCE = ROOT / "src/ns_persistence/certification/supercubic_stationary_root_modulus.py"
PROOF = ROOT / "proofs/b214-supercubic-stationary-root-modulus.md"
RESEARCH = ROOT / "research/b214-supercubic-stationary-root-modulus.md"
EVIDENCE = ROOT / "research/runs/b214-supercubic-stationary-root-modulus"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b214-certificate.json"
SUMMARY = EVIDENCE / "b214-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "85b9717dffe18c9c607245769eeb25d9f8ef1a7d2fe6383ecbbb8f5647e5c059"
EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS: tuple[SummaryArtifactTuple, ...] = (
    (
        "dependency_b208",
        "proofs/b208-shear-kernel-rigidity.md",
        "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439",
    ),
    (
        "dependency_b211",
        "proofs/b211-horizontal-gate-escape-no-go.md",
        "e3d2f49c75d8c3b6e3cb727d1e357d82b45eba046c9a9246f3531bf29b245a1a",
    ),
    (
        "dependency_b213",
        "proofs/b213-compensated-shear-stress.md",
        "60935e3d3341892ceb33794fba58d3411dfb07b41e565a352bff6c8690255571",
    ),
    (
        "python_source",
        "src/ns_persistence/certification/supercubic_stationary_root_modulus.py",
        "a285529960cb5708658967b016ee3389d3a3cbadb7229f2c1b36a0bb5c7bf623",
    ),
    (
        "proof",
        "proofs/b214-supercubic-stationary-root-modulus.md",
        "6c6c1f94de92b5531c4419a9ea4f3a41150b808955a94bb5e923a54b175f4962",
    ),
    (
        "research_record",
        "research/b214-supercubic-stationary-root-modulus.md",
        "fe0d3b09d616d9fc1f34fd5ff63775b25d46b3b57148da05f474a62b2ba51665",
    ),
    (
        "evidence_readme",
        "research/runs/b214-supercubic-stationary-root-modulus/README.md",
        "80f14a4e795ed3344ffa8d983371e39565668959bf9d871157dbadc66d56470a",
    ),
    (
        "certificate",
        "research/runs/b214-supercubic-stationary-root-modulus/b214-certificate.json",
        "ec296554b398ca2e9ff210ff68bae1e5b043abfbff62e2eed470a87daa2086a9",
    ),
)


def _certificate() -> b214.B214SupercubicStationaryRootModulusCertificate:
    return b214.build_b214_supercubic_stationary_root_modulus(ROOT)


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


def _isolated_environment(root: Path) -> ProcessEnvironment:
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(root / "src")
    environment["PYTHONNOUSERSITE"] = "1"
    return environment


def _run_isolated_cli(
    root: Path,
    command: CliCommand,
    output: Path,
    *,
    check: bool,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        (
            sys.executable,
            "-P",
            "-B",
            "-m",
            "ns_persistence.certification.supercubic_stationary_root_modulus",
            command,
            ".",
            str(output),
        ),
        cwd=root,
        check=check,
        capture_output=True,
        env=_isolated_environment(root),
        text=True,
    )


def _copy_packet(root: Path) -> None:
    relative_paths = {
        *(path for _, path in b214.EXPECTED_EVIDENCE_ARTIFACTS),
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


def _assert_copied_import_paths(root: Path) -> None:
    script = "\n".join(
        (
            "from pathlib import Path",
            "import ns_persistence",
            "import ns_persistence.certification as certification",
            (
                "from ns_persistence.certification import "
                "supercubic_stationary_root_modulus as target"
            ),
            "root = Path.cwd().resolve()",
            (
                "assert Path(ns_persistence.__file__).resolve() == "
                "root / 'src/ns_persistence/__init__.py'"
            ),
            (
                "assert Path(certification.__file__).resolve() == "
                "root / 'src/ns_persistence/certification/__init__.py'"
            ),
            (
                "assert Path(target.__file__).resolve() == root / "
                "'src/ns_persistence/certification/supercubic_stationary_root_modulus.py'"
            ),
        )
    )
    subprocess.run(
        (sys.executable, "-P", "-B", "-c", script),
        cwd=root,
        check=True,
        capture_output=True,
        env=_isolated_environment(root),
        text=True,
    )


def _resign_artifact(payload: JsonObject, role: str, path: Path) -> None:
    for artifact in _sequence(payload, "artifacts"):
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
            "tests/test_b214_supercubic_stationary_root_modulus.py",
            hashlib.sha256(TEST.read_bytes()).hexdigest(),
        ),
    )
    assert tuple(observed) == expected


def test_b214_certificate_module_is_available() -> None:
    assert find_spec("ns_persistence.certification.supercubic_stationary_root_modulus") is not None


def test_exact_normalization_and_scaling_are_recomputed() -> None:
    assert b214.exact_arithmetic_checks()

    arithmetic = _certificate().mathematics.arithmetic
    assert arithmetic.g0_norm_squared.as_fraction() == Fraction(9, 4)
    assert arithmetic.quadratic_coefficient.as_fraction() == Fraction(4, 9)
    assert arithmetic.polarized_coefficient.as_fraction() == Fraction(2, 9)
    assert arithmetic.ratio_at_zero.as_fraction() == Fraction(9, 10)
    assert arithmetic.ratio_at_pi.as_fraction() == Fraction(5, 2)
    assert arithmetic.other_f_prime_root_cosine.as_fraction() == Fraction(-1, 4)
    assert arithmetic.f_at_other_f_prime_root.as_fraction() == Fraction(-9, 8)
    assert arithmetic.quasimode_residual_exponent == 4
    assert arithmetic.quasimode_distance_exponent == 1
    assert arithmetic.compactness_lower_exponent.as_fraction() == Fraction(1, 4)


def test_certificate_records_the_complete_k_free_proof_chain() -> None:
    mathematics = _certificate().mathematics

    assert mathematics.dependencies.b213 == "diagonal_compensated_estimate_only"
    assert "density" in mathematics.dependencies.b213_density_extension
    assert not mathematics.dependencies.globally_bounded_graph_factor_assumed
    assert not mathematics.dependencies.graph_factor_polarization_assumed
    assert "Rellich" in mathematics.kernel_compactness.compactness
    assert mathematics.kernel_compactness.conclusion.startswith("omega_s(t)_tends_to_zero")
    assert not mathematics.kernel_compactness.quantitative_power_rate_certified
    assert mathematics.cancellation.streamwise_extraction.startswith("Q2(h,p)=Q2(h,P_x*p)")
    assert "Hardy" in mathematics.cancellation.hardy_trace
    assert "Q(p)" in mathematics.exact_root.direct_decomposition
    assert "B213_applied_only_to_Q(p)" in mathematics.exact_root.diagonal_remainder


def test_exact_root_conclusion_is_uniform_supercubic_but_not_quartic() -> None:
    root = _certificate().mathematics.exact_root

    assert root.cubic_input.endswith("delta^3")
    assert "omega_s(C_s*delta)" in root.compactness_bound
    assert root.theorem.endswith("=o(delta^3)")
    assert root.uniform_over_all_nearby_exact_roots

    obstruction = _certificate().mathematics.quasimode
    assert obstruction.modulus_lower_bound.endswith("along_a_sequence")
    assert not obstruction.linear_compactness_modulus
    assert obstruction.nonlinear_null == "N(q_epsilon)=0_and_Q(q_epsilon)=0"
    assert not obstruction.stress_aware_quartic_route_disproved


def test_truth_boundary_cannot_promote_stationary_modulus_to_a_clay_claim() -> None:
    truth = _certificate().mathematics.truth

    assert truth.uniform_supercubic_stationary_root_modulus_certified
    assert not truth.explicit_power_above_three_certified
    assert not truth.quartic_stationary_root_bound_certified
    assert not truth.smooth_flat_roots_excluded
    assert not truth.smooth_flat_branches_excluded
    assert not truth.local_isolation_radius_certified
    assert not truth.nonzero_stationary_root_produced
    assert not truth.navier_stokes_trajectory_controlled
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("arithmetic", "normalization or scaling arithmetic drifted"),
        ("dependency", "Input should be"),
        ("graph", "Input should be False"),
        ("rate", "Input should be False"),
        ("extraction", "Input should be"),
        ("theorem", "Input should be"),
        ("uniform", "Input should be True"),
        ("stress_quartic", "Input should be False"),
        ("quartic", "Input should be False"),
        ("isolation", "Input should be False"),
        ("trajectory", "Input should be False"),
        ("clay", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(
    mutation: MutationName,
    message: ExpectedMessage,
) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "arithmetic":
        norm = _mapping(_mapping(mathematics, "arithmetic"), "g0_norm_squared")
        norm["numerator"] = 11
    elif mutation == "dependency":
        _mapping(mathematics, "dependencies")["b213"] = "global_inverse"
    elif mutation == "graph":
        _mapping(mathematics, "dependencies")["globally_bounded_graph_factor_assumed"] = True
    elif mutation == "rate":
        _mapping(mathematics, "kernel_compactness")["quantitative_power_rate_certified"] = True
    elif mutation == "extraction":
        _mapping(mathematics, "cancellation")["streamwise_extraction"] = "skipped"
    elif mutation == "theorem":
        _mapping(mathematics, "exact_root")["theorem"] = "quartic"
    elif mutation == "uniform":
        _mapping(mathematics, "exact_root")["uniform_over_all_nearby_exact_roots"] = False
    elif mutation == "stress_quartic":
        _mapping(mathematics, "quasimode")["stress_aware_quartic_route_disproved"] = True
    elif mutation == "quartic":
        _mapping(mathematics, "truth")["quartic_stationary_root_bound_certified"] = True
    elif mutation == "isolation":
        _mapping(mathematics, "truth")["local_isolation_radius_certified"] = True
    elif mutation == "trajectory":
        _mapping(mathematics, "truth")["navier_stokes_trajectory_controlled"] = True
    else:
        assert mutation == "clay"
        _mapping(mathematics, "truth")["clay_problem_solved"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        b214.B214SupercubicStationaryRootModulusCertificate.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_certificate_is_strict_frozen_and_schema_forbids_extras() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b214.B214SupercubicStationaryRootModulusCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    assert certificate.__class__.model_json_schema()["additionalProperties"] is False


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt = tmp_path / "certificate.json"
    rebuilt.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.target_source_sha256 == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b214.build_b214_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b214.verify_b214_summary(ROOT, SUMMARY) == summary


def test_summary_has_exact_order_and_independent_literal_anchors() -> None:
    _assert_independent_summary_anchors(_summary_payload())


def test_fresh_standalone_builds_are_byte_identical_and_provenance_bound(
    tmp_path: Path,
) -> None:
    standalone = tmp_path / "b214-only"
    _copy_packet(standalone)
    _assert_copied_import_paths(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)

    _run_isolated_cli(standalone, "build", certificate.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "summary", summary.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=True)

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()
    assert not (standalone / "proofs/drafts/b215-cubic-sharpness-countermodel.md").exists()


@pytest.mark.parametrize(
    ("role", "relative_path", "message"),
    (
        ("proof", "proofs/b214-supercubic-stationary-root-modulus.md", "proof"),
        ("dependency_b213", "proofs/b213-compensated-shear-stress.md", "dependency_b213"),
    ),
)
def test_verifier_rejects_coordinated_independent_artifact_and_summary_resign(
    tmp_path: Path,
    role: str,
    relative_path: str,
    message: str,
) -> None:
    standalone = tmp_path / f"{role}-resign"
    _copy_packet(standalone)
    target = standalone / relative_path
    target.write_bytes(target.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, role, target)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match=f"independent artifact digest mismatch: {message}"):
        b214.verify_b214_summary(standalone, summary)


def test_copied_cli_rejects_coordinated_source_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "source-resign"
    _copy_packet(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "python_source", source)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    result = _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=False)
    assert result.returncode != 0
    assert "B214 canonical certificate bytes drifted" in result.stderr


def test_proof_equation_tags_are_unique_and_contiguous() -> None:
    tags = [int(value) for value in re.findall(r"\\tag\{(\d+)\}", PROOF.read_text())]

    assert tags == list(range(1, 45))


def test_proof_research_and_readme_preserve_the_theorem_and_stop_line() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    readme = " ".join(EVIDENCE_README.read_text().split())

    assert "smooth mean-zero solenoidal fields in `Q_hX` are dense" in proof
    assert "\\mathcal Q_2(h,p)=\\mathcal Q_2(h,P_xp)" in proof
    assert "does **not** by itself furnish a globally defined bounded graph factor" in proof
    assert "uniform little-`o`, not merely" in proof
    assert "does **not** prove an `O(delta^4)` bound" in proof
    assert "uniform supercubic stationary-root modulus is the only new theorem" in research
    assert "No bounded linear graph factor" in research
    assert "no quantitative power rate" in readme
    assert "does not prove a quartic bound" in readme
    assert "claim a Clay solution" in readme


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (*(ROOT / path for _, path in b214.EXPECTED_EVIDENCE_ARTIFACTS), SUMMARY)
    assert all(path.is_file() for path in expected)
