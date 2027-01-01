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

from ns_persistence.certification import compensated_shear_stress as b213

type JsonObject = dict[str, object]
type ProcessEnvironment = dict[str, str]
type SummaryArtifactTuple = tuple[str, str, str]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
TEST = Path(__file__).resolve()
SOURCE = ROOT / "src/ns_persistence/certification/compensated_shear_stress.py"
PROOF = ROOT / "proofs/b213-compensated-shear-stress.md"
RESEARCH = ROOT / "research/b213-compensated-shear-stress.md"
EVIDENCE = ROOT / "research/runs/b213-compensated-shear-stress"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b213-certificate.json"
SUMMARY = EVIDENCE / "b213-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "c576b1e80f7d86f2d1ea1617b552cf97d8d729969f597658f0691f78b98da934"
EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS: tuple[SummaryArtifactTuple, ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/compensated_shear_stress.py",
        "abd43c67cc627c64148a6381fbd0250a7f16ceca5d274681f185681ba299a3fe",
    ),
    (
        "proof",
        "proofs/b213-compensated-shear-stress.md",
        "60935e3d3341892ceb33794fba58d3411dfb07b41e565a352bff6c8690255571",
    ),
    (
        "research_record",
        "research/b213-compensated-shear-stress.md",
        "f7eeef8682f7e2755d735126b67ea3394bd60beac64dec11396909a99b909c8e",
    ),
    (
        "evidence_readme",
        "research/runs/b213-compensated-shear-stress/README.md",
        "7a9a479bca6660785bb6ce795a775c489df2288cc1e3c86c67ce8b14bedd1069",
    ),
    (
        "certificate",
        "research/runs/b213-compensated-shear-stress/b213-certificate.json",
        "65858cac7ac86c3962b5d9f5be9cae7145c33566c7d31915e21ddf1af343c9cd",
    ),
)


def _certificate() -> b213.B213CompensatedShearStressCertificate:
    return b213.build_b213_compensated_shear_stress(ROOT)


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
    command: str,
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
            "ns_persistence.certification.compensated_shear_stress",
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
        *(path for _, path in b213.EXPECTED_EVIDENCE_ARTIFACTS),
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
            "from ns_persistence.certification import compensated_shear_stress as target",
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
                "assert Path(target.__file__).resolve() == "
                "root / 'src/ns_persistence/certification/compensated_shear_stress.py'"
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
            "tests/test_b213_compensated_shear_stress.py",
            hashlib.sha256(TEST.read_bytes()).hexdigest(),
        ),
    )
    assert tuple(observed) == expected


def test_exact_polynomial_factorization_is_recomputed() -> None:
    assert b213.exact_polynomial_checks()

    arithmetic = _certificate().mathematics.pole_arithmetic
    assert arithmetic.simple_root_cosine.as_fraction() == Fraction(1, 2)
    assert arithmetic.simple_root_f_second_derivative.as_fraction() == Fraction(3, 2)
    assert arithmetic.simple_root_g0_prime_over_f_prime.as_fraction() == Fraction(1, 2)
    assert arithmetic.residue_squared.as_fraction() == 3
    assert arithmetic.positive_root_residue_sign == 1
    assert arithmetic.negative_root_residue_sign == -1
    assert arithmetic.double_root_multiplier_value.as_fraction() == Fraction(5, 2)
    assert arithmetic.zero_root_g0_prime_over_f_prime.as_fraction() == Fraction(9, 10)
    assert arithmetic.f_at_other_f_prime_root.as_fraction() == Fraction(-9, 8)


@pytest.mark.parametrize(("xi", "eta"), ((1, 0), (1, 1), (2, 5), (7, -3), (19, 41)))
def test_frequency_cancellation_and_transverse_ratios_are_exact(xi: int, eta: int) -> None:
    kappa_squared, eta_ratio, transverse_ratio, cancellation = b213.frequency_values(xi, eta)

    assert kappa_squared == xi * xi + eta * eta
    assert eta_ratio == Fraction(eta * eta, kappa_squared) <= 1
    assert transverse_ratio == Fraction(eta * eta, kappa_squared * xi * xi) <= 1
    assert cancellation == 1


def test_half_lattice_counts_each_conjugate_pair_once() -> None:
    assert b213.canonical_half_lattice(1, -50)
    assert b213.canonical_half_lattice(0, 1)
    assert not b213.canonical_half_lattice(-1, 50)
    assert not b213.canonical_half_lattice(0, -1)
    assert not b213.canonical_half_lattice(0, 0)
    with pytest.raises(ValueError, match="xi nonzero"):
        b213.frequency_values(0, 1)


def test_certificate_records_the_complete_multiplier_proof_chain() -> None:
    mathematics = _certificate().mathematics

    assert mathematics.block_reduction.energy_norm.startswith("norm(w)_E_kappa^2=")
    assert "R_kappa" in mathematics.block_reduction.curl_identity
    assert "H(root)=0" in mathematics.pole_lemma.root_trace
    assert "sigma>1/2" in mathematics.pole_lemma.pole_lemma
    assert "s>3/2" in mathematics.pole_lemma.exponent_choice
    assert "H^sigma_times_H^1" in mathematics.pole_lemma.product
    assert "never_commute" in mathematics.pole_lemma.no_cutoff_commutator
    assert "value_5/2" in mathematics.pole_lemma.double_root
    assert "=1_uniformly" in mathematics.summation.nonzero_streamwise_cancellation
    assert "Hardy" in mathematics.summation.streamwise_zero
    assert "counts_each_real_conjugate_pair_once" in mathematics.summation.half_lattice
    assert mathematics.summation.theorem.startswith("for_every_s>3/2")


def test_root_corollary_is_cubic_and_derivative_safe() -> None:
    root = _certificate().mathematics.root_corollary

    assert root.cross_term_definition == "B(a,r)=DN(a)r"
    assert root.horizontal_identity == "Pi_h*N(v)=Pi_h*N(r)"
    assert "DN(v0)r=beta" in root.nonzero_horizontal_equation
    assert "norm(a)_X*norm(r)_X" in root.derivative_safe_bound
    assert "norm(r)_L2*norm(DN(v0)r)_H^s" in root.scalar_bound
    assert root.conclusion.endswith("<=C_s*norm(v-v0)_X^3")


def test_truth_boundary_cannot_promote_stationary_tangency_to_regularity() -> None:
    truth = _certificate().mathematics.truth

    assert truth.compensated_stress_estimate_certified
    assert truth.local_cubic_stationary_root_tangency_certified
    assert not truth.smooth_flat_roots_excluded
    assert not truth.smooth_flat_branches_excluded
    assert not truth.uniform_isolation_radius_certified
    assert not truth.navier_stokes_trajectory_controlled
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("energy", "Input should be"),
        ("pole", "Input should be"),
        ("residue", "trigonometric arithmetic drifted"),
        ("half_lattice", "Input should be"),
        ("corollary", "Input should be"),
        ("flat", "Input should be False"),
        ("trajectory", "Input should be False"),
        ("clay", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "energy":
        _mapping(mathematics, "block_reduction")["energy_norm"] = "undefined"
    elif mutation == "pole":
        _mapping(mathematics, "pole_lemma")["pole_lemma"] = "assumed"
    elif mutation == "residue":
        residue = _mapping(_mapping(mathematics, "pole_arithmetic"), "residue_squared")
        residue["numerator"] = 4
    elif mutation == "half_lattice":
        _mapping(mathematics, "summation")["half_lattice"] = "all_blocks_twice"
    elif mutation == "corollary":
        _mapping(mathematics, "root_corollary")["conclusion"] = "global_regularity"
    elif mutation == "flat":
        _mapping(mathematics, "truth")["smooth_flat_branches_excluded"] = True
    elif mutation == "trajectory":
        _mapping(mathematics, "truth")["navier_stokes_trajectory_controlled"] = True
    else:
        assert mutation == "clay"
        _mapping(mathematics, "truth")["clay_problem_solved"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        b213.B213CompensatedShearStressCertificate.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_certificate_is_strict_frozen_and_schema_forbids_extras() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b213.B213CompensatedShearStressCertificate.model_validate(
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
    summary = b213.build_b213_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b213.verify_b213_summary(ROOT, SUMMARY) == summary


def test_summary_has_exact_order_and_independent_literal_anchors() -> None:
    _assert_independent_summary_anchors(_summary_payload())


def test_fresh_standalone_builds_are_byte_identical_and_provenance_bound(tmp_path: Path) -> None:
    standalone = tmp_path / "b213-only"
    _copy_packet(standalone)
    _assert_copied_import_paths(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)

    _run_isolated_cli(standalone, "build", certificate.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "summary", summary.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=True)

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()
    assert not (standalone / "research/b211-horizontal-gate-escape-no-go.md").exists()
    assert not (standalone / "research/b212-compensated-stress-inequality-scout.md").exists()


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
        b213.verify_b213_summary(standalone, summary)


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
    assert "B213 canonical certificate bytes drifted" in result.stderr


def test_proof_research_and_readme_preserve_the_theorem_and_stop_line() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    readme = " ".join(EVIDENCE_README.read_text().split())

    assert "p(z)=\\frac{g_0(z)-3}{f(z)}" in proof
    assert "\\|w\\|_{E_\\kappa}^2" in proof
    assert "\\Lambda_+" in proof
    assert "B(a,r):=DN(a)r" in proof
    assert "does not exclude a flat branch" in proof
    assert "local cubic tangency" in research
    assert "B212 numerics are not load-bearing" in readme
    assert "does not exclude smooth flat roots or branches" in readme
    assert "claim literature novelty" in readme


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, TEST, SUMMARY)
    assert all(path.is_file() for path in expected)
