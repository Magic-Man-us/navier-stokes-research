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

from ns_persistence.certification import shear_kernel_rigidity as b208

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/shear_kernel_rigidity.py"
PROOF = ROOT / "proofs/b208-shear-kernel-rigidity.md"
RESEARCH = ROOT / "research/b208-shear-kernel-rigidity.md"
EVIDENCE = ROOT / "research/runs/b208-shear-kernel-rigidity"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b208-certificate.json"
SUMMARY = EVIDENCE / "b208-summary.json"
EXPECTED_LOAD_BEARING_ARTIFACT_DIGESTS = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_kernel_rigidity.py",
        "e80b0af066b9c39e7180a49e9a8da0c17b4eb34ba1885ba180edc0e78754caca",
    ),
    (
        "proof",
        "proofs/b208-shear-kernel-rigidity.md",
        "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439",
    ),
    (
        "research_record",
        "research/b208-shear-kernel-rigidity.md",
        "73643aecd1948ff773003765e42d3013463df53fb1ed6e04b582f9c362a74311",
    ),
    (
        "evidence_readme",
        "research/runs/b208-shear-kernel-rigidity/README.md",
        "957e22660938edb9da17d8b0faa2966c14565095979848d74256d7c58a4b3b65",
    ),
    (
        "certificate",
        "research/runs/b208-shear-kernel-rigidity/b208-certificate.json",
        "a67c7a93ede319ccf498d47bf561afe8ba8f8aec75ab0a03d1f17368d5cc56bb",
    ),
)
EXPECTED_PACKAGE_EXECUTION_CLOSURE = (
    (
        "ns_persistence",
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "ns_persistence.certification",
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "ns_persistence.certification.genuinely_3d",
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "ns_persistence.certification.intervals",
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "ns_persistence.certification.local_persistence",
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "ns_persistence.diagnostics",
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "ns_persistence.lattice",
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "ns_persistence.mode_networks",
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "ns_persistence.models",
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "ns_persistence.optimizers",
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "ns_persistence.sparse_diagnostics",
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
    (
        "ns_persistence.spectral",
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "ns_persistence.triads",
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "ns_persistence.types",
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)


def _certificate() -> b208.B208ShearKernelRigidityCertificate:
    return b208.build_b208_shear_kernel_rigidity_certificate()


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _mapping(payload: JsonObject, key: str) -> JsonObject:
    value = payload[key]
    assert isinstance(value, dict)
    return value


def _sequence(payload: JsonObject, key: str) -> list[object]:
    value = payload[key]
    assert isinstance(value, list)
    return value


def _resign_mathematics(payload: JsonObject) -> None:
    mathematics = _mapping(payload, "mathematics")
    payload["mathematical_sha256"] = hashlib.sha256(
        JSON_OBJECT_ADAPTER.dump_json(mathematics)
    ).hexdigest()


def _validate_certificate(payload: JsonObject) -> b208.B208ShearKernelRigidityCertificate:
    return b208.B208ShearKernelRigidityCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _copy_b208_only_root(destination: Path) -> Path:
    for _, relative_path, _ in EXPECTED_PACKAGE_EXECUTION_CLOSURE:
        source = ROOT / relative_path
        target = destination / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for _, relative_path in b208.EXPECTED_EVIDENCE_ARTIFACTS:
        source = ROOT / relative_path
        target = destination / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    summary = destination / SUMMARY.relative_to(ROOT)
    shutil.copy2(SUMMARY, summary)
    return summary


def _assert_copied_import_paths(destination: Path, environment: dict[str, str]) -> None:
    script = "\n".join(
        (
            "from pathlib import Path",
            "import ns_persistence",
            "import ns_persistence.certification as certification",
            "from ns_persistence.certification import shear_kernel_rigidity as target",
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
                "root / 'src/ns_persistence/certification/shear_kernel_rigidity.py'"
            ),
        )
    )
    subprocess.run(
        (sys.executable, "-P", "-B", "-c", script),
        cwd=destination,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )


def test_exact_base_values_and_range_compatible_fourier_witness() -> None:
    assert b208.exact_base_values() == (
        Fraction(5, 2),
        Fraction(-3, 2),
        Fraction(3, 2),
        Fraction(-3, 2),
    )
    assert b208.horizontal_average_of_witness_product() == (Fraction(), Fraction())

    base = _certificate().mathematics.exact_base
    witness = _certificate().mathematics.witness
    assert base.lambda0.as_fraction() == Fraction(5, 2)
    assert base.g0_cos_z_coefficient.as_fraction() == Fraction(-3, 2)
    assert base.g0_cos_2z_coefficient.as_fraction() == Fraction(3, 2)
    assert base.simple_zero_f_second.as_fraction() == Fraction(3, 2)
    assert base.double_zero_leading_coefficient.as_fraction() == Fraction(-3, 2)
    assert witness.exact_fourier_average_zero


def test_kernel_classification_taylor_factors_and_quartic_stop_gate() -> None:
    mathematics = _certificate().mathematics

    assert "full_average_over_x_and_y" in mathematics.setting.horizontal_projection
    assert "not_the_mean_zero_Leray" in mathematics.setting.horizontal_projection
    assert mathematics.kernel.rayleigh_equation == "f*(w_second-kappa_squared*w)-f_second*w=0"
    assert "Frobenius_exponent_is_2" in mathematics.kernel.double_zero_rule
    assert mathematics.kernel.nonzero_streamwise_kernel == (
        "ker_DN_on_every_xi_nonzero_block_is_zero"
    )
    assert mathematics.kernel.zero_streamwise_kernel == "ker_DN_on_xi_zero_is_h=(H(y,z),G(z),0)"
    assert "P_is_identity" in mathematics.kernel.eta_nonzero_leray_rule
    assert "mean_zero_give_h3=0" in mathematics.kernel.zero_block_vertical_rule
    assert mathematics.taylor.second_derivative == ("DN(v0)v_second(0)+2*N(h)-beta_second(0)*g0=0")
    assert mathematics.taylor.second_projection == "2*Pi0_N(h)=beta_second(0)*g0"
    assert mathematics.cubic.vertical_range_identity == "f_prime*k3=-G*partial_y(H)"
    assert "without_division" not in mathematics.cubic.cancellation_without_division
    assert "then_continuity" in mathematics.cubic.cancellation_without_division
    assert mathematics.cubic.cubic_result == ("Pi0_B(h,k)=0_and_beta_third(0)=0_for_C3_branches")
    assert mathematics.quartic.projected_gate == "Pi0_(N(k)+B(h,ell))=d*g0"
    assert mathematics.quartic.necessary_not_sufficient


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("lambda", "B208 Rayleigh quotient drifted"),
        ("defect", "B208 first defect coefficient drifted"),
        ("simple_zero", "B208 simple-zero curvature drifted"),
        ("double_zero", "B208 double-zero leading coefficient drifted"),
        ("projection", "Input should be"),
        ("truth", "Input should be False"),
        ("witness", "Input should be True"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    exact_base = _mapping(mathematics, "exact_base")
    if mutation == "lambda":
        _mapping(exact_base, "lambda0")["numerator"] = 7
    elif mutation == "defect":
        _mapping(exact_base, "g0_cos_z_coefficient")["numerator"] = -1
    elif mutation == "simple_zero":
        _mapping(exact_base, "simple_zero_f_second")["numerator"] = 1
    elif mutation == "double_zero":
        _mapping(exact_base, "double_zero_leading_coefficient")["numerator"] = -1
    elif mutation == "projection":
        _mapping(mathematics, "setting")["horizontal_projection"] = "Pi0_is_a_Leray_projection"
    elif mutation == "truth":
        _mapping(mathematics, "truth")["nonzero_branch_excluded"] = True
    else:
        assert mutation == "witness"
        _mapping(mathematics, "witness")["exact_fourier_average_zero"] = False
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        _validate_certificate(payload)


def test_certificate_digest_and_schema_are_strict() -> None:
    certificate = _certificate()
    payload = certificate.model_dump()
    payload["mathematical_sha256"] = "0" * 64

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="B208 mathematical digest drifted"):
        b208.B208ShearKernelRigidityCertificate.model_validate(payload, strict=True)
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b208.B208ShearKernelRigidityCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    with pytest.raises(ValidationError, match="exact rational must be reduced"):
        b208.ExactRational.model_validate({"numerator": 2, "denominator": 4}, strict=True)


def test_runtime_target_binding_is_independently_reconstructed() -> None:
    certificate = _certificate()
    certificate_digest = EXPECTED_LOAD_BEARING_ARTIFACT_DIGESTS[4][2]
    source = SOURCE.read_bytes()
    certificate_digest_bytes = certificate_digest.encode()

    assert source.count(certificate_digest_bytes) == 1
    normalized = source.replace(certificate_digest_bytes, b"0" * 64, 1)
    assert certificate.runtime_target.canonical_sha256 == hashlib.sha256(normalized).hexdigest()
    assert certificate.runtime_target.path == SOURCE.relative_to(ROOT).as_posix()


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    summary = b208.build_b208_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b208.verify_b208_summary(ROOT, SUMMARY) == summary


def test_summary_matches_independent_load_bearing_digest_anchors() -> None:
    summary = b208.B208EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    observed = tuple(
        (artifact.role, artifact.path, artifact.sha256) for artifact in summary.artifacts[:5]
    )
    production_anchors = tuple(
        (role, digest) for role, _, digest in EXPECTED_LOAD_BEARING_ARTIFACT_DIGESTS[1:]
    )

    assert observed == EXPECTED_LOAD_BEARING_ARTIFACT_DIGESTS
    assert production_anchors == b208.EXPECTED_ANCHORED_ARTIFACT_DIGESTS
    for _, relative_path, expected_digest in EXPECTED_LOAD_BEARING_ARTIFACT_DIGESTS:
        assert hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest() == expected_digest
    assert summary.artifacts[5].role == "test"


def test_exact_eager_package_execution_closure_is_current() -> None:
    for _, relative_path, expected_digest in EXPECTED_PACKAGE_EXECUTION_CLOSURE:
        assert hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest() == expected_digest


def test_fresh_module_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "standalone"
    _copy_b208_only_root(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    _assert_copied_import_paths(standalone, environment)

    subprocess.run(
        (
            sys.executable,
            "-P",
            "-B",
            "-m",
            "ns_persistence.certification.shear_kernel_rigidity",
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
            "-P",
            "-B",
            "-m",
            "ns_persistence.certification.shear_kernel_rigidity",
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


def test_copied_root_verifies_without_b207_or_other_dependencies(tmp_path: Path) -> None:
    standalone = tmp_path / "b208-only"
    summary = _copy_b208_only_root(standalone)
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    _assert_copied_import_paths(standalone, environment)

    absent_b207_source = (
        standalone / "src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py"
    )
    assert not absent_b207_source.exists()
    subprocess.run(
        (
            sys.executable,
            "-P",
            "-B",
            "-m",
            "ns_persistence.certification.shear_kernel_rigidity",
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


def test_verifier_rejects_every_artifact_digest_mutation(tmp_path: Path) -> None:
    standalone = tmp_path / "mutations"
    summary = _copy_b208_only_root(standalone)

    for role, relative_path in b208.EXPECTED_EVIDENCE_ARTIFACTS:
        target = standalone / relative_path
        original = target.read_bytes()
        target.write_bytes(original + b"\n")
        with pytest.raises(ValueError, match=f"artifact digest mismatch: {role}"):
            b208.verify_b208_summary(standalone, summary)
        target.write_bytes(original)


def test_verifier_rejects_coordinated_artifact_and_summary_resigning(tmp_path: Path) -> None:
    standalone = tmp_path / "coordinated-resign"
    summary = _copy_b208_only_root(standalone)
    proof_path = standalone / PROOF.relative_to(ROOT)
    proof_path.write_bytes(proof_path.read_bytes() + b"\n")

    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_text())
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    test_artifact = artifacts[5]
    assert isinstance(proof, dict)
    assert isinstance(test_artifact, dict)
    proof["sha256"] = hashlib.sha256(proof_path.read_bytes()).hexdigest()
    test_path = standalone / "tests/test_b208_shear_kernel_rigidity.py"
    test_artifact["sha256"] = hashlib.sha256(test_path.read_bytes()).hexdigest()
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))

    with pytest.raises(ValidationError, match="anchored artifact digest drifted"):
        b208.verify_b208_summary(standalone, summary)


def test_copied_root_cli_rejects_resigned_target_source_mutation(tmp_path: Path) -> None:
    standalone = tmp_path / "target-source-resign"
    summary = _copy_b208_only_root(standalone)
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    _assert_copied_import_paths(standalone, environment)

    source_path = standalone / SOURCE.relative_to(ROOT)
    source_path.write_bytes(source_path.read_bytes() + b"\n# harmless provenance mutation\n")
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_text())
    artifacts = _sequence(payload, "artifacts")
    source_artifact = artifacts[0]
    test_artifact = artifacts[5]
    assert isinstance(source_artifact, dict)
    assert isinstance(test_artifact, dict)
    source_artifact["sha256"] = hashlib.sha256(source_path.read_bytes()).hexdigest()
    test_path = standalone / "tests/test_b208_shear_kernel_rigidity.py"
    test_artifact["sha256"] = hashlib.sha256(test_path.read_bytes()).hexdigest()
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))

    with pytest.raises(subprocess.CalledProcessError) as error:
        subprocess.run(
            (
                sys.executable,
                "-P",
                "-B",
                "-m",
                "ns_persistence.certification.shear_kernel_rigidity",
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
    assert "B208 certificate does not match the canonical payload" in error.value.stderr


def test_summary_rejects_path_and_mathematical_digest_forgery(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = _sequence(payload, "artifacts")
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/not-b208.md"
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b208.verify_b208_summary(ROOT, forged)

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="B208 summary mathematical digest drifted"):
        b208.verify_b208_summary(ROOT, forged)


def test_proof_research_and_readme_keep_projection_and_scope_distinctions() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    readme = " ".join(EVIDENCE_README.read_text().split())

    assert "It is not the mean-zero Leray projector." in proof
    assert "\\beta''(0)=0" in proof
    assert "\\beta'''(0)=0" in proof
    assert "No division by" in proof
    assert "\\Pi_0(N(k)+B(h,\\ell))=dg_0" in proof
    assert "not the mean-zero Leray projection" in research
    assert "does not establish a branch" in research
    assert "does not prove or exclude a branch" in readme


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, SUMMARY)

    assert all(path.is_file() for path in expected)
