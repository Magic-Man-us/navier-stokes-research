from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification.stationary_shape_contact_obstruction import (
    CENTER_DISSIPATION_UPPER,
    CENTER_STRETCHING_UPPER,
    CUBIC_CONSTANT,
    DISSIPATION_LOWER,
    ENSTROPHY_LOWER,
    PI_UPPER,
    PROMOTED_ARTIFACT_PATHS,
    ROOT_STRETCHING_COARSE_UPPER,
    ROOT_STRETCHING_LOWER,
    ROOT_STRETCHING_UPPER,
    STRETCHING_LOSS_COARSE_UPPER,
    THETA_COARSE_UPPER,
    TOTAL_RADIUS,
    B180DependencyPaths,
    B180EvidenceSummary,
    B180StateReferenceContactObstructionCertificate,
    build_b180_state_reference_contact_obstruction,
    build_b180_summary,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/runs/b180-state-reference-contact-obstruction"
CERTIFICATE = EVIDENCE / "b180-state-reference-contact-obstruction.json"
SUMMARY = EVIDENCE / "b180-summary.json"
PROOF = ROOT / "proofs/b180-state-reference-contact-obstruction.md"
README = EVIDENCE / "README.md"
SOURCE = ROOT / "src/ns_persistence/certification/stationary_shape_contact_obstruction.py"

TEST_EXPECTED_DEPENDENCIES: tuple[tuple[str, str, str], ...] = (
    (
        "b168_python_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "b168_proof",
        "research/b168-directed-tail-multiplier.md",
        "c8d926ca48d6a0e05a0772a0103103e725cd6d994b602e3c171855379d368868",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b170_python_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_proof",
        "proofs/b170-canonical-center-bridge.md",
        "47eeb8c548261a40c8492a4bd846f5b67edb37df43ee7b60e90382e6887e6880",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b175_python_source",
        "src/ns_persistence/certification/stationary_shape_root.py",
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30",
    ),
    (
        "b175_proof",
        "proofs/b175-exact-stationary-shape-root.md",
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953",
    ),
    (
        "b175_certificate",
        "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "b175_summary",
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
    (
        "b179_python_source",
        "src/ns_persistence/certification/stationary_shape_nse_curvature.py",
        "148adc9722c6076a0d30a2e9f545910895ab867b33daf8ff32b27cdc5bc9ba75",
    ),
    (
        "b179_proof",
        "proofs/b179-initial-nse-curvature.md",
        "7d7f22e492a491540dc1be3368e4fab6a8bd59d091a24e80ef6b5f46164fd163",
    ),
    (
        "b179_certificate",
        "research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json",
        "2c609c7f09276a85ca495ed4de17a62a3287c7d78d75c7b0837babfd8824cb5f",
    ),
    (
        "b179_summary",
        "research/runs/b179-initial-nse-curvature/b179-summary.json",
        "8db13596ac22c73d06bd2dd66d72742eca0175de4fd93f729416d4197c35e74f",
    ),
)

TEST_EXPECTED_EXECUTION_CLOSURE: tuple[tuple[str, str, str, str], ...] = (
    (
        "ns_persistence_package_init",
        "ns_persistence",
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "certification_package_init",
        "ns_persistence.certification",
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "genuinely_3d_module",
        "ns_persistence.certification.genuinely_3d",
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "intervals_module",
        "ns_persistence.certification.intervals",
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "local_persistence_module",
        "ns_persistence.certification.local_persistence",
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "diagnostics_module",
        "ns_persistence.diagnostics",
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "lattice_module",
        "ns_persistence.lattice",
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "mode_networks_module",
        "ns_persistence.mode_networks",
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "models_module",
        "ns_persistence.models",
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "optimizers_module",
        "ns_persistence.optimizers",
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "sparse_diagnostics_module",
        "ns_persistence.sparse_diagnostics",
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
    (
        "spectral_module",
        "ns_persistence.spectral",
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "triads_module",
        "ns_persistence.triads",
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "types_module",
        "ns_persistence.types",
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)
TEST_EXPECTED_B180_SOURCE_SHA256 = (
    "71199ce6c9dc37541db484fdbc781f769d55f27a6b28a96090061cffedba0787"
)

EXPECTED_CERTIFICATE_SHA256 = "d45fcb67441ee91ee50f9e9970ff80a44e475dc79469129ef699517914942d4d"
EXPECTED_SUMMARY_SHA256 = "e1462b994a25bc747d5edb824aebd889626a760535b5edc957706b9dbe547f0f"
EXPECTED_MATHEMATICAL_SHA256 = "f6f625856a8483f27bf15d69d0e9a07a5205eb77b3f706a05e44962757c4a1be"
EXPECTED_ARTIFACT_HASHES = (
    (
        "src/ns_persistence/certification/stationary_shape_contact_obstruction.py",
        "71199ce6c9dc37541db484fdbc781f769d55f27a6b28a96090061cffedba0787",
    ),
    (
        "proofs/b180-state-reference-contact-obstruction.md",
        "e61f683a5503bffd146a805ca01e2dc5465c4968b14b7a5c30a736a6a7066b26",
    ),
    (
        "research/runs/b180-state-reference-contact-obstruction/README.md",
        "7fa4812a1dd2176cf1c25ebf1800ec4e9090542e2605713e05e2710cfe0de964",
    ),
    (
        "research/runs/b180-state-reference-contact-obstruction/"
        "b180-state-reference-contact-obstruction.json",
        "d45fcb67441ee91ee50f9e9970ff80a44e475dc79469129ef699517914942d4d",
    ),
)

type JsonObject = dict[str, object]
JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
FRESH_EXECUTION_ADAPTER: TypeAdapter[list[tuple[str, str, str]]] = TypeAdapter(
    list[tuple[str, str, str]]
)
MATHEMATICAL_SECTIONS = (
    "source",
    "root_bound",
    "ray",
    "implicit_root",
    "contact",
    "canonical_boundary",
    "truth",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _validate_payload(payload: JsonObject) -> B180StateReferenceContactObstructionCertificate:
    return B180StateReferenceContactObstructionCertificate.model_validate_json(
        json.dumps(payload), strict=True
    )


def _validate_summary(payload: JsonObject) -> B180EvidenceSummary:
    return B180EvidenceSummary.model_validate_json(json.dumps(payload), strict=True)


def _object(value: object) -> JsonObject:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise TypeError("the mutated B180 section must be a JSON object")
    return value


def _list(value: object) -> list[object]:
    if not isinstance(value, list):
        raise TypeError("the mutated B180 section must be a JSON array")
    return value


def _section(payload: JsonObject, name: str) -> JsonObject:
    return _object(payload[name])


def _resign(payload: JsonObject) -> None:
    mathematical = {name: payload[name] for name in MATHEMATICAL_SECTIONS}
    encoded = json.dumps(mathematical, separators=(",", ":")).encode()
    payload["mathematical_sha256"] = hashlib.sha256(encoded).hexdigest()


def _assert_certificate_error(
    payload: JsonObject,
    location: tuple[str | int, ...],
    *,
    resign: bool = False,
) -> None:
    if resign:
        _resign(payload)
    with pytest.raises(ValidationError) as exc_info:
        _validate_payload(payload)
    locations = tuple(tuple(error["loc"]) for error in exc_info.value.errors())
    assert location in locations


def _assert_summary_error(payload: JsonObject, location: tuple[str | int, ...]) -> None:
    with pytest.raises(ValidationError) as exc_info:
        _validate_summary(payload)
    locations = tuple(tuple(error["loc"]) for error in exc_info.value.errors())
    assert location in locations


def _certificate() -> B180StateReferenceContactObstructionCertificate:
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    certificate = B180StateReferenceContactObstructionCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return certificate


def _dependency_summary_artifacts() -> set[str]:
    paths: set[str] = set()
    for role, relative_path, _ in TEST_EXPECTED_DEPENDENCIES:
        if not role.endswith("_summary"):
            continue
        summary = JSON_OBJECT_ADAPTER.validate_json((ROOT / relative_path).read_text())
        artifacts = _list(summary["artifacts"])
        for artifact in artifacts:
            paths.add(str(_object(artifact)["path"]))
    return paths


def _copy_dependency_closure(target: Path) -> None:
    paths = {relative_path for _, relative_path, _ in TEST_EXPECTED_DEPENDENCIES}
    paths.update(row[2] for row in TEST_EXPECTED_EXECUTION_CLOSURE)
    paths.update(_dependency_summary_artifacts())
    for relative_path in paths:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def test_b180_certificate_and_summary_rebuild_byte_identically() -> None:
    certificate = _certificate()
    replay = build_b180_state_reference_contact_obstruction(B180DependencyPaths(root=ROOT))
    assert replay == certificate
    assert replay.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    assert tuple((row.role, row.path, row.sha256) for row in replay.source.dependencies) == (
        TEST_EXPECTED_DEPENDENCIES
    )
    assert (
        tuple(
            (row.role, row.module, row.path, row.sha256) for row in replay.source.execution_closure
        )
        == TEST_EXPECTED_EXECUTION_CLOSURE
    )

    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = B180EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    rebuilt_summary = build_b180_summary(ROOT, PROOF, README, CERTIFICATE)
    assert rebuilt_summary == summary
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((row.path, row.sha256) for row in summary.artifacts) == EXPECTED_ARTIFACT_HASHES
    assert tuple(PROMOTED_ARTIFACT_PATHS) == tuple(row[0] for row in EXPECTED_ARTIFACT_HASHES)
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b180_unmodified_payloads_cross_real_strict_json_boundaries() -> None:
    assert _validate_payload(_payload()) == _certificate()
    summary = B180EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    assert _validate_summary(_summary_payload()) == summary


def test_b180_test_side_mathematical_resigning_matches_certificate() -> None:
    payload = _payload()
    expected = payload["mathematical_sha256"]
    _resign(payload)
    assert payload["mathematical_sha256"] == expected


def test_b180_dependency_closure_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_DEPENDENCIES[2][1]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        build_b180_state_reference_contact_obstruction(B180DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_DEPENDENCIES[-1][1]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        build_b180_state_reference_contact_obstruction(B180DependencyPaths(root=tmp_path))


def test_b180_execution_closure_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[0][2]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="execution-closure artifact is missing"):
        build_b180_state_reference_contact_obstruction(B180DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[-1][2]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="execution-closure artifact drifted"):
        build_b180_state_reference_contact_obstruction(B180DependencyPaths(root=tmp_path))


def test_b180_fresh_python_m_build_executes_exact_locked_project_module_set(
    tmp_path: Path,
) -> None:
    certificate_output = tmp_path / "fresh-certificate.json"
    closure_output = tmp_path / "fresh-execution-closure.json"
    observer_directory = tmp_path / "observer"
    observer_directory.mkdir()
    observer = observer_directory / "sitecustomize.py"
    observer.write_text(
        """
import atexit
import hashlib
import json
import os
from pathlib import Path
import sys

root = Path(os.environ["B180_IMPORT_ROOT"]).resolve()
output = Path(os.environ["B180_IMPORT_OUTPUT"]).resolve()
source_root = (root / "src/ns_persistence").resolve()
target_path = (
    source_root / "certification/stationary_shape_contact_obstruction.py"
).resolve()
target_name = "ns_persistence.certification.stationary_shape_contact_obstruction"


def record_execution_closure() -> None:
    rows = []
    for loaded_name, loaded_module in tuple(sys.modules.items()):
        loaded_file = getattr(loaded_module, "__file__", None)
        if loaded_file is None:
            continue
        loaded_path = Path(loaded_file).resolve()
        if not loaded_path.is_relative_to(source_root):
            continue
        normalized_name = target_name if loaded_path == target_path else loaded_name
        rows.append(
            (
                normalized_name,
                loaded_path.relative_to(root).as_posix(),
                hashlib.sha256(loaded_path.read_bytes()).hexdigest(),
            )
        )
    output.write_text(json.dumps(sorted(rows)))


atexit.register(record_execution_closure)
"""
    )
    environment = os.environ.copy()
    environment.update(
        {
            "PYTHONPATH": os.pathsep.join((str(observer_directory), str(ROOT / "src"))),
            "PYTHONDONTWRITEBYTECODE": "1",
            "B180_IMPORT_ROOT": str(ROOT),
            "B180_IMPORT_OUTPUT": str(closure_output),
        }
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.stationary_shape_contact_obstruction",
            "build",
            str(ROOT),
            str(certificate_output),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )
    assert completed.stdout == ""
    assert closure_output.is_file()
    observed = FRESH_EXECUTION_ADAPTER.validate_json(closure_output.read_text(), strict=True)
    expected = sorted(
        [
            (module, relative_path, expected_sha256)
            for _, module, relative_path, expected_sha256 in TEST_EXPECTED_EXECUTION_CLOSURE
        ]
        + [
            (
                "ns_persistence.certification.stationary_shape_contact_obstruction",
                "src/ns_persistence/certification/stationary_shape_contact_obstruction.py",
                TEST_EXPECTED_B180_SOURCE_SHA256,
            )
        ]
    )
    assert observed == expected
    assert certificate_output.read_bytes() == CERTIFICATE.read_bytes()


def test_b180_dependency_replay_does_not_import_unlocked_historical_modules() -> None:
    source = SOURCE.read_text()
    for forbidden_import in (
        "from ns_persistence.certification.stationary_center_bridge import",
        "from ns_persistence.certification.stationary_shape_root import",
        "from ns_persistence.certification.stationary_shape_nse_curvature import",
    ):
        assert forbidden_import not in source
    assert _certificate().source.dependency_replay_uses_local_models_only
    assert _certificate().source.every_executed_package_import_byte_locked
    assert _certificate().source.b180_module_locked_as_promoted_python_source


def test_b180_exact_root_bound_reconstruction() -> None:
    bound = _certificate().root_bound
    assert bound.pi_upper.as_fraction() == PI_UPPER == Fraction(355, 113)
    assert PI_UPPER < Fraction(22, 7)
    assert PI_UPPER**4 < 100
    assert bound.total_radius.as_fraction() == TOTAL_RADIUS
    assert bound.cubic_constant.as_fraction() == CUBIC_CONSTANT
    assert bound.enstrophy_lower.as_fraction() == ENSTROPHY_LOWER > 1
    assert bound.dissipation_lower.as_fraction() == DISSIPATION_LOWER > 1
    assert bound.center_dissipation_upper.as_fraction() == CENTER_DISSIPATION_UPPER < 4
    assert bound.center_stretching_upper.as_fraction() == CENTER_STRETCHING_UPPER
    assert bound.stretching_loss_upper.as_fraction() == STRETCHING_LOSS_COARSE_UPPER
    assert bound.root_stretching_lower.as_fraction() == ROOT_STRETCHING_LOWER > 0
    assert bound.root_stretching_upper.as_fraction() == ROOT_STRETCHING_UPPER
    assert ROOT_STRETCHING_UPPER < ROOT_STRETCHING_COARSE_UPPER == Fraction(1, 20)
    assert bound.theta_coarse_upper.as_fraction() == THETA_COARSE_UPPER == Fraction(1, 51_200)
    assert bound.stretching_minus_upper_not_used_as_root_upper


@pytest.mark.parametrize(
    ("field", "forged", "location"),
    (
        ("pi_upper", {"numerator": 22, "denominator": 7}, ("root_bound",)),
        ("enstrophy_lower", {"numerator": 1, "denominator": 1}, ("root_bound",)),
        (
            "center_stretching_upper",
            {"numerator": 1, "denominator": 20},
            ("root_bound",),
        ),
        (
            "root_stretching_upper",
            {"numerator": 1, "denominator": 10},
            ("root_bound",),
        ),
        (
            "theta_coarse_upper",
            {"numerator": 1, "denominator": 50_000},
            ("root_bound",),
        ),
        (
            "stretching_minus_upper_not_used_as_root_upper",
            False,
            ("root_bound", "stretching_minus_upper_not_used_as_root_upper"),
        ),
        (
            "theta_strictly_between_zero_and_one",
            False,
            ("root_bound", "theta_strictly_between_zero_and_one"),
        ),
    ),
)
def test_b180_root_bound_mutations_fail_at_intended_locations(
    field: str,
    forged: object,
    location: tuple[str | int, ...],
) -> None:
    payload = _payload()
    _section(payload, "root_bound")[field] = forged
    _assert_certificate_error(payload, location, resign=True)


def test_b180_ray_optimum_and_positive_production_are_exact() -> None:
    ray = _certificate().ray
    assert ray.ray_optimum == "c_theta=4*nu*D/(3*S)"
    assert ray.positive_production_domain == "x>3/4"
    assert ray.ray_factor == "psi(x)=(4*x-3)/x^4"
    assert ray.ray_derivative == "psi_prime(x)=12*(1-x)/x^5"
    assert ray.unique_positive_production_maximum == "x=1"
    assert ray.production_at_maximum == "R_star=16*nu^3*D^3/(27*S^2)"
    assert ray.production_at_maximum_positive


def test_b180_ray_formula_reconstructs_with_independent_fraction_arithmetic() -> None:
    enstrophy = Fraction(7, 5)
    stretching = Fraction(3, 7)
    dissipation = Fraction(5, 3)
    viscosity = Fraction(11, 13)
    gamma = Fraction(9, 17)
    side_length = Fraction(23, 5)

    amplitude = 4 * viscosity * dissipation / (3 * stretching)
    energy_star = enstrophy * amplitude**2
    production_star = stretching * amplitude**3 - viscosity * dissipation * amplitude**2
    closed_production = 16 * viscosity**3 * dissipation**3 / (27 * stretching**2)
    theta_star = viscosity**3 * production_star / (gamma * energy_star**3)
    closed_theta = 27 * stretching**4 / (256 * gamma * enstrophy**3 * dissipation**3)
    efficiency_star = side_length * viscosity * production_star / energy_star**2

    assert production_star == closed_production > 0
    assert stretching * amplitude**3 == 4 * production_star
    assert viscosity * dissipation * amplitude**2 == 3 * production_star
    assert theta_star == closed_theta > 0
    assert theta_star == viscosity**2 * efficiency_star / (gamma * side_length * energy_star)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("ray_energy", "E(c*w)=e*c"),
        ("ray_production", "R(c*w)=S*c^2-nu*D*c^3"),
        ("ray_optimum", "c_theta=3*nu*D/(4*S)"),
        ("positive_production_domain", "x>=3/4"),
        ("ray_factor", "psi(x)=(4*x-3)/x^3"),
        ("ray_derivative", "psi_prime(x)=12*(x-1)/x^5"),
        ("unique_positive_production_maximum", "x=3/4"),
        ("maximum_derivative", "psi_prime(1)=1"),
        ("production_at_maximum", "R_star=16*nu^3*D^3/(9*S^2)"),
        ("production_at_maximum_positive", False),
    ),
)
def test_b180_ray_mutations_fail_at_intended_fields(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "ray")[field] = forged
    _assert_certificate_error(payload, ("ray", field), resign=True)


def test_b180_implicit_root_uses_monotonicity_without_a_numerical_root() -> None:
    root = _certificate().implicit_root
    assert root.function == "q(z)=(1+z)*exp(-z)"
    assert root.derivative == "q_prime(z)=-z*exp(-z)<0_for_z>0"
    assert root.root_definition == "(1+z_star)*exp(-z_star)=Theta(w)"
    assert root.unique_positive_root
    assert not root.numerical_root_used
    assert root.reference_strictly_below_state == "0<E_ref<E_star"


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("function", "q(z)=(1-z)*exp(-z)"),
        ("endpoint", "q(0)=0"),
        ("derivative", "q_prime(z)=z*exp(-z)>0"),
        ("limit", "limit_z_to_infinity_q(z)=1"),
        ("root_definition", "z_star=1.2345"),
        ("unique_positive_root", False),
        ("numerical_root_used", True),
        ("reference_enstrophy", "E_ref=E_star*exp(z_star)"),
        ("reference_strictly_below_state", "E_ref=E_star"),
    ),
)
def test_b180_implicit_root_mutations_fail_at_intended_fields(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "implicit_root")[field] = forged
    _assert_certificate_error(payload, ("implicit_root", field), resign=True)


def test_b180_contact_and_adverse_defect_identities_are_exact() -> None:
    contact = _certificate().contact
    assert contact.periodic_side_length == "L=2*pi"
    assert contact.efficiency == "Acal=L*nu*R/E^2"
    assert contact.exact_contact == "F(0)=0"
    assert contact.full_saturation_stationarity == "Dlogtheta(u_star)=0_in_X*"
    assert contact.full_saturation_stationarity_transfer == (
        "Dlogtheta(c_theta*w)=(1/c_theta)*DlogTheta(w)=0_in_X*"
    )
    assert contact.full_saturation_derivative == "d_dt_log_theta(u(t))|0=0"
    assert contact.stationary_material_q == "Q_star=R_star^2"
    assert contact.gap_derivative.endswith("R_star/E_star>0")
    assert contact.defect_identity.endswith("-C0*R^2=-G")
    assert contact.defect_at_state == "G(u_star)=-C0*z_star*R_star^2"
    assert contact.adverse_sign == "G(u_star)<0"
    assert not contact.e_second_convolution_used


def test_b180_contact_sign_reconstructs_with_independent_fraction_arithmetic() -> None:
    energy = Fraction(7, 3)
    production = Fraction(5, 11)
    log_ratio = Fraction(2, 7)
    side_length_times_viscosity = Fraction(13, 5)
    efficiency = side_length_times_viscosity * production / energy**2
    coefficient = efficiency / (1 + log_ratio)
    energy_second = 3 * production**2 / energy
    material_q = energy * energy_second - 2 * production**2

    efficiency_prime = side_length_times_viscosity * material_q / energy**3
    gap_prime = efficiency_prime - coefficient * production / energy
    expected_gap_prime = efficiency * log_ratio / (1 + log_ratio) * production / energy
    adverse_defect = coefficient * production**2 - efficiency * material_q

    assert material_q == production**2
    assert efficiency_prime == efficiency * production / energy
    assert gap_prime == expected_gap_prime > 0
    assert (
        efficiency * energy**3 / side_length_times_viscosity * gap_prime
        == efficiency * material_q - coefficient * production**2
        == -adverse_defect
    )
    assert adverse_defect == -coefficient * log_ratio * production**2 < 0


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("efficiency", "Acal=L*nu*R/E^3"),
        ("scale_conversion", "theta=(nu/(gamma*L))*Acal/E"),
        ("barrier_coefficient", "C0=gamma*L*E_star/nu^2"),
        ("barrier_gap", "F=Acal+C0*(1+log(E/E_ref))"),
        ("exact_contact", "F(0)<0"),
        ("shape_stationarity", "DlogTheta(w)!=0"),
        ("full_saturation_stationarity", "Dlogtheta(u_star)!=0"),
        (
            "full_saturation_stationarity_transfer",
            "Dlogtheta(c_theta*w)=DlogTheta(w)",
        ),
        ("full_saturation_derivative", "d_dt_log_theta(u(t))|0<0"),
        ("efficiency_derivative", "Acal_prime(0)=0"),
        ("gap_derivative", "F_prime(0)<0"),
        ("material_q", "Q=E*E_second-R^2"),
        ("stationary_material_q", "Q_star=0"),
        ("adverse_defect", "G=Acal*Q-C0*R^2"),
        ("defect_identity", "(Acal*E^3/(L*nu))*F_prime=G"),
        ("defect_at_state", "G(u_star)=C0*z_star*R_star^2"),
        ("adverse_sign", "G(u_star)>0"),
        ("e_second_convolution_used", True),
    ),
)
def test_b180_contact_mutations_fail_at_intended_fields(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "contact")[field] = forged
    _assert_certificate_error(payload, ("contact", field), resign=True)


def test_b180_canonical_reference_distinction_is_explicit() -> None:
    boundary = _certificate().canonical_boundary
    assert boundary.constructed_reference == "E_ref=E_star*exp(-z_star)<E_star"
    assert boundary.actual_launch_initial_enstrophy == ("u(0)=u_star_and_E0=E(u_star)=E_star")
    assert boundary.launch_efficiency == "Acal(u_star)=Theta(w)*C0_launch<C0_launch"
    assert boundary.canonical_launch_position == "u_star_starts_strictly_below_canonical_barrier"
    assert not boundary.canonical_first_contact_certified
    assert not boundary.reachability_from_reference_enstrophy_certified
    assert boundary.all_state_all_reference_obstruction_only


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("constructed_reference", "E_ref=E_star"),
        ("actual_launch_initial_enstrophy", "E0=E_ref"),
        ("canonical_launch_coefficient", "C0_launch=gamma*L*E_ref/nu^2"),
        ("launch_efficiency", "Acal(u_star)=C0_launch"),
        ("canonical_launch_position", "u_star_is_a_canonical_first_contact"),
        ("canonical_first_contact_certified", True),
        ("reachability_from_reference_enstrophy_certified", True),
        ("all_state_all_reference_obstruction_only", False),
    ),
)
def test_b180_canonical_boundary_mutations_fail_at_intended_fields(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "canonical_boundary")[field] = forged
    _assert_certificate_error(payload, ("canonical_boundary", field), resign=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("exact_theta_root_bound_certified", False),
        ("exact_ray_optimum_certified", False),
        ("unique_implicit_positive_z_certified", False),
        ("numerical_z_used", True),
        ("exact_state_reference_contact_certified", False),
        ("exact_adverse_contact_sign_certified", False),
        ("all_state_all_reference_instantaneous_inequality_refuted", False),
        ("realized_canonical_first_contact_certified", True),
        ("history_reachability_restricted_condition_refuted", True),
        ("e_second_convolution_used", True),
        ("blowup_certified", True),
        ("global_continuation_certified", True),
        ("nse_regularity_certified", True),
        ("clay_problem_solved", True),
        ("verdict", "NAVIER_STOKES_SOLVED"),
    ),
)
def test_b180_truth_promotions_fail_at_intended_fields(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "truth")[field] = forged
    _assert_certificate_error(payload, ("truth", field), resign=True)


def test_b180_dependency_schema_digest_and_extra_mutations_are_rejected() -> None:
    payload = _payload()
    payload["schema_version"] = "b180-state-reference-contact-obstruction-v2"
    _assert_certificate_error(payload, ("schema_version",))

    payload = _payload()
    _section(payload, "source")["sealed_b179_commit"] = "6120f2d"
    _assert_certificate_error(payload, ("source", "sealed_b179_commit"), resign=True)

    payload = _payload()
    dependencies = _list(_section(payload, "source")["dependencies"])
    _object(dependencies[0])["role"] = "b179_summary"
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    dependencies = _list(_section(payload, "source")["dependencies"])
    _object(dependencies[0])["path"] = "proofs/forged.md"
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    dependencies = _list(_section(payload, "source")["dependencies"])
    dependencies.reverse()
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    execution_closure = _list(_section(payload, "source")["execution_closure"])
    _object(execution_closure[0])["sha256"] = "0" * 64
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    execution_closure = _list(_section(payload, "source")["execution_closure"])
    _object(execution_closure[0])["path"] = "src/ns_persistence/forged.py"
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    execution_closure = _list(_section(payload, "source")["execution_closure"])
    execution_closure.reverse()
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    _section(payload, "source")["every_executed_package_import_byte_locked"] = False
    _assert_certificate_error(
        payload,
        ("source", "every_executed_package_import_byte_locked"),
        resign=True,
    )

    payload = _payload()
    _section(payload, "source")["b180_module_locked_as_promoted_python_source"] = False
    _assert_certificate_error(
        payload,
        ("source", "b180_module_locked_as_promoted_python_source"),
        resign=True,
    )

    payload = _payload()
    _section(payload, "source")["unexpected"] = True
    _assert_certificate_error(payload, ("source", "unexpected"), resign=True)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    _assert_certificate_error(payload, ())

    payload = _payload()
    payload["unexpected"] = True
    _assert_certificate_error(payload, ("unexpected",))


def test_b180_summary_hostile_mutations_cross_json_and_fail_at_intended_locations() -> None:
    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    artifacts.pop()
    _assert_summary_error(payload, ("artifacts", 3))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    first = artifacts[0]
    artifacts[0] = artifacts[1]
    artifacts[1] = first
    _assert_summary_error(payload, ())

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["path"] = "proofs/forged.md"
    _assert_summary_error(payload, ())

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "not-a-sha256"
    _assert_summary_error(payload, ("artifacts", 0, "sha256"))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "0" * 64
    forged_summary = _validate_summary(payload)
    assert tuple((row.path, row.sha256) for row in forged_summary.artifacts) != (
        EXPECTED_ARTIFACT_HASHES
    )

    payload = _summary_payload()
    _section(payload, "truth_boundary")["realized_canonical_first_contact_certified"] = True
    _assert_summary_error(
        payload,
        ("truth_boundary", "realized_canonical_first_contact_certified"),
    )

    payload = _summary_payload()
    payload["unexpected"] = True
    _assert_summary_error(payload, ("unexpected",))


def test_b180_proof_and_evidence_keep_the_state_reference_boundary_explicit() -> None:
    proof = PROOF.read_text()
    evidence = README.read_text()
    assert "Theta(w)<1/51200<1" in proof
    assert "stretching_minus" in proof
    assert "unique `z_*>0`" in proof
    assert "D log theta(u_*)=(1/c_theta)D log Theta(w)=0 in X*" in proof
    assert "G(u_*)" in proof
    assert "E_ref=E_*e^(-z_*)<E_*" in proof
    assert "not a canonical realized first contact" in proof
    assert "EXACT_STATE_REFERENCE_CONTACT_OBSTRUCTION_ONLY" in proof
    for forbidden in (
        "proves blowup",
        "proves global continuation",
        "proves unrestricted regularity",
        "solves the Clay problem",
        "z_*=1.",
    ):
        assert forbidden not in proof
        assert forbidden not in evidence
