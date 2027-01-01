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

from ns_persistence.certification.stationary_shape_kinetic_contact_exclusion import (
    PROMOTED_ARTIFACT_PATHS,
    B181DependencyPaths,
    B181EvidenceSummary,
    B181KineticContactExclusionCertificate,
    build_b181_kinetic_contact_exclusion,
    build_b181_summary,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/runs/b181-kinetic-contact-exclusion"
CERTIFICATE = EVIDENCE / "b181-kinetic-contact-exclusion.json"
SUMMARY = EVIDENCE / "b181-summary.json"
PROOF = ROOT / "proofs/b181-kinetic-contact-exclusion.md"
README = EVIDENCE / "README.md"
SOURCE = ROOT / "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py"

TEST_EXPECTED_DEPENDENCIES: tuple[tuple[str, str, str], ...] = (
    (
        "b180_python_source",
        "src/ns_persistence/certification/stationary_shape_contact_obstruction.py",
        "71199ce6c9dc37541db484fdbc781f769d55f27a6b28a96090061cffedba0787",
    ),
    (
        "b180_proof",
        "proofs/b180-state-reference-contact-obstruction.md",
        "e61f683a5503bffd146a805ca01e2dc5465c4968b14b7a5c30a736a6a7066b26",
    ),
    (
        "b180_certificate",
        (
            "research/runs/b180-state-reference-contact-obstruction/"
            "b180-state-reference-contact-obstruction.json"
        ),
        "d45fcb67441ee91ee50f9e9970ff80a44e475dc79469129ef699517914942d4d",
    ),
    (
        "b180_summary",
        "research/runs/b180-state-reference-contact-obstruction/b180-summary.json",
        "e1462b994a25bc747d5edb824aebd889626a760535b5edc957706b9dbe547f0f",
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

# Frozen after the source, proof, evidence record, and certificate are final.
EXPECTED_B181_SOURCE_SHA256 = "ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef"
EXPECTED_CERTIFICATE_SHA256 = "c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d"
EXPECTED_SUMMARY_SHA256 = "33f6a8245d16db2a3378e6e7a389259d1e38c4bee410b046160d6d7960a32c08"
EXPECTED_MATHEMATICAL_SHA256 = "efad7229a5ff1c3a76b265ce11a14fad6027ce59d28619fc2e52a91a39cfb3a7"
EXPECTED_ARTIFACT_HASHES: tuple[tuple[str, str], ...] = (
    (
        "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
        "ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef",
    ),
    (
        "proofs/b181-kinetic-contact-exclusion.md",
        "23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7",
    ),
    (
        "research/runs/b181-kinetic-contact-exclusion/README.md",
        "b8786e919cdfa62285628a0bff0fda3f424c1bd63b2c8c80b8e311b6d3cf7d02",
    ),
    (
        "research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json",
        "c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d",
    ),
)

TEST_CENTER_DISSIPATION_UPPER = Fraction(1_666_467, 500_000)
TEST_TOTAL_RADIUS = Fraction(1917, 1_000_000_000_000)
TEST_RADIUS_COARSE_UPPER = Fraction(1, 100_000_000)
TEST_ENSTROPHY_LOWER = Fraction(597, 500)
TEST_THETA_COARSE_UPPER = Fraction(1, 51_200)
TEST_ROOT_DISSIPATION_CAP = (Fraction(2) + TEST_RADIUS_COARSE_UPPER) ** 2
TEST_ROOT_DISSIPATION_COARSE_UPPER = Fraction(5)
TEST_ROOT_DISSIPATION_RATIO_COARSE_UPPER = TEST_ROOT_DISSIPATION_COARSE_UPPER / 2
TEST_CONTACT_CHAIN_COARSE_UPPER = TEST_THETA_COARSE_UPPER * TEST_ROOT_DISSIPATION_RATIO_COARSE_UPPER

JSON_OBJECT_ADAPTER = TypeAdapter(dict[str, object])
FRESH_EXECUTION_ADAPTER = TypeAdapter(list[tuple[str, str, str]])


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> dict[str, object]:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> dict[str, object]:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(value: object, name: str) -> dict[str, object]:
    assert isinstance(value, dict)
    section = value[name]
    assert isinstance(section, dict)
    return section


def _list(value: object) -> list[object]:
    assert isinstance(value, list)
    return value


def _object(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return value


def _validate_payload(payload: dict[str, object]) -> B181KineticContactExclusionCertificate:
    return B181KineticContactExclusionCertificate.model_validate_json(
        json.dumps(payload), strict=True
    )


def _validate_summary(payload: dict[str, object]) -> B181EvidenceSummary:
    return B181EvidenceSummary.model_validate_json(json.dumps(payload), strict=True)


def _resign(payload: dict[str, object]) -> None:
    mathematical = {
        key: value
        for key, value in payload.items()
        if key not in {"schema_version", "mathematical_sha256"}
    }
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematical, separators=(",", ":")).encode()
    ).hexdigest()


def _assert_certificate_error(
    payload: dict[str, object],
    location: tuple[str | int, ...],
    *,
    resign: bool = False,
) -> None:
    if resign:
        _resign(payload)
    with pytest.raises(ValidationError) as caught:
        _validate_payload(payload)
    assert location in tuple(tuple(row["loc"]) for row in caught.value.errors())


def _assert_summary_error(payload: dict[str, object], location: tuple[str | int, ...]) -> None:
    with pytest.raises(ValidationError) as caught:
        _validate_summary(payload)
    assert location in tuple(tuple(row["loc"]) for row in caught.value.errors())


def _certificate() -> B181KineticContactExclusionCertificate:
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    certificate = B181KineticContactExclusionCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return certificate


def _b180_summary_artifact_paths() -> set[str]:
    summary_path = ROOT / TEST_EXPECTED_DEPENDENCIES[-1][1]
    summary = JSON_OBJECT_ADAPTER.validate_json(summary_path.read_text())
    paths: set[str] = set()
    for row in _list(summary["artifacts"]):
        paths.add(str(_object(row)["path"]))
    return paths


def _copy_dependency_closure(target: Path) -> None:
    paths = {row[1] for row in TEST_EXPECTED_DEPENDENCIES}
    paths.update(row[2] for row in TEST_EXPECTED_EXECUTION_CLOSURE)
    paths.update(_b180_summary_artifact_paths())
    for relative_path in paths:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def test_b181_certificate_and_summary_rebuild_byte_identically() -> None:
    certificate = _certificate()
    replay = build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=ROOT))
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
    summary = B181EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    rebuilt_summary = build_b181_summary(ROOT, PROOF, README, CERTIFICATE)
    assert rebuilt_summary == summary
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((row.path, row.sha256) for row in summary.artifacts) == EXPECTED_ARTIFACT_HASHES
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b181_test_side_raw_json_resigning_matches_unmodified_certificate() -> None:
    payload = _payload()
    expected = payload["mathematical_sha256"]
    _resign(payload)
    assert payload["mathematical_sha256"] == expected
    assert _validate_payload(payload) == _certificate()


def test_b181_fraction_arithmetic_reconstructs_the_full_contact_chain() -> None:
    certificate = _certificate()
    assert certificate.normalization.equation == "u_t+P(u_dot_grad_u)=nu*Delta*u_unforced"
    bound = certificate.root_shape_bound
    assert bound.b180_center_dissipation_upper.as_fraction() == TEST_CENTER_DISSIPATION_UPPER < 4
    assert bound.b180_total_radius.as_fraction() == TEST_TOTAL_RADIUS < (TEST_RADIUS_COARSE_UPPER)
    assert TEST_ROOT_DISSIPATION_CAP == Fraction(40_000_000_400_000_001, 10_000_000_000_000_000)
    assert TEST_ROOT_DISSIPATION_CAP < TEST_ROOT_DISSIPATION_COARSE_UPPER == 5
    assert bound.b180_enstrophy_lower.as_fraction() == TEST_ENSTROPHY_LOWER > 1
    assert TEST_ROOT_DISSIPATION_RATIO_COARSE_UPPER == Fraction(5, 2)
    assert TEST_CONTACT_CHAIN_COARSE_UPPER == Fraction(1, 20_480) < 1
    assert bound.root_dissipation_cap.as_fraction() == TEST_ROOT_DISSIPATION_CAP
    assert certificate.ray_orbit_exclusion.theta_upper.as_fraction() == (TEST_THETA_COARSE_UPPER)
    assert certificate.ray_orbit_exclusion.contact_chain_upper.as_fraction() == (
        TEST_CONTACT_CHAIN_COARSE_UPPER
    )


def test_b181_entire_positive_amplitude_orbit_and_first_crossing_free_split() -> None:
    certificate = _certificate()
    chain = certificate.kinetic_chain
    assert chain.candidate_time == "t>=0"
    assert chain.launch_enstrophy == "E0=E(0)>0"
    assert chain.barrier_coefficient_positive == "C0>0"
    assert chain.positive_production_deduction == (
        "z>=0_and_F>=0_imply_Acal>=C0>0_hence_E_prime>0_and_theta>0"
    )
    assert chain.nonnegative_gap_chain.startswith("z>=0_and_F>=0_imply")
    assert not chain.first_crossing_assumption_used
    assert chain.any_nonnegative_gap_excluded
    assert certificate.ray_orbit_exclusion.nonpositive_production_exclusion == (
        "theta<=0_and_r>0_and_z>=0_imply_F/C0=theta*r-(1+z)<0"
    )
    assert certificate.ray_orbit_exclusion.direct_threshold_contradiction == (
        "theta>2/5_but_theta<1/51200"
    )


def test_b181_b180_pair_requires_impossible_enstrophy_ratio() -> None:
    pair = _certificate().b180_pair_exclusion
    assert pair.required_ratio_lower == "r>1/Theta(w)>51200"
    assert pair.kinetic_ratio_upper == "r<D(w)/(2*e(w))<5/2"
    assert pair.forward_preimage_excluded_for_b180_pair
    assert _certificate().truth.no_additional_cubic_estimate_used_in_b181_contact_chain


def test_b181_dependency_closure_rejects_missing_changed_and_summary_artifact_bytes(
    tmp_path: Path,
) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_DEPENDENCIES[2][1]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_DEPENDENCIES[0][1]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    summary_artifact = tmp_path / "research/runs/b180-state-reference-contact-obstruction/README.md"
    summary_artifact.write_bytes(summary_artifact.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="summary artifact drifted"):
        build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=tmp_path))


def test_b181_execution_closure_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[0][2]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="execution-closure artifact is missing"):
        build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[-1][2]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="execution-closure artifact drifted"):
        build_b181_kinetic_contact_exclusion(B181DependencyPaths(root=tmp_path))


def test_b181_fresh_python_m_build_executes_exact_locked_project_module_set(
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

root = Path(os.environ["B181_IMPORT_ROOT"]).resolve()
output = Path(os.environ["B181_IMPORT_OUTPUT"]).resolve()
source_root = (root / "src/ns_persistence").resolve()
target_path = (
    source_root / "certification/stationary_shape_kinetic_contact_exclusion.py"
).resolve()
target_name = "ns_persistence.certification.stationary_shape_kinetic_contact_exclusion"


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
            "B181_IMPORT_ROOT": str(ROOT),
            "B181_IMPORT_OUTPUT": str(closure_output),
        }
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.stationary_shape_kinetic_contact_exclusion",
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
    observed = FRESH_EXECUTION_ADAPTER.validate_json(closure_output.read_text(), strict=True)
    expected = sorted(
        [
            (module, relative_path, expected_sha256)
            for _, module, relative_path, expected_sha256 in TEST_EXPECTED_EXECUTION_CLOSURE
        ]
        + [
            (
                "ns_persistence.certification.stationary_shape_kinetic_contact_exclusion",
                "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
                EXPECTED_B181_SOURCE_SHA256,
            )
        ]
    )
    assert observed == expected
    assert certificate_output.read_bytes() == CERTIFICATE.read_bytes()


def test_b181_source_has_no_b180_runtime_import_and_promotes_itself_separately() -> None:
    source = SOURCE.read_text()
    forbidden_import = (
        "from ns_persistence.certification.stationary_shape_contact_obstruction import"
    )
    assert forbidden_import not in source
    ledger = _certificate().source
    assert ledger.no_b180_runtime_import
    assert ledger.b181_module_promoted_separately_from_execution_closure
    assert all(row.path != PROMOTED_ARTIFACT_PATHS[0] for row in ledger.execution_closure)
    summary = B181EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    assert summary.artifacts[0].path == PROMOTED_ARTIFACT_PATHS[0]


@pytest.mark.parametrize(
    ("section", "field", "forged"),
    (
        ("normalization", "dissipation", "D=sum_k_abs(k)^2*abs(u_k)^2"),
        ("kinetic_chain", "energy_budget", "H(t)<=E0"),
        ("kinetic_chain", "first_crossing_assumption_used", True),
        ("ray_orbit_exclusion", "positive_production_domain", "x>=3/4"),
        ("b180_pair_exclusion", "forward_preimage_excluded_for_b180_pair", False),
        ("truth", "all_shapes_or_all_states_excluded", True),
        ("truth", "global_continuation_certified", True),
        ("truth", "no_additional_cubic_estimate_used_in_b181_contact_chain", False),
        ("truth", "clay_problem_solved", True),
    ),
)
def test_b181_literal_mutations_fail_at_intended_json_locations(
    section: str, field: str, forged: object
) -> None:
    payload = _payload()
    _section(payload, section)[field] = forged
    _assert_certificate_error(payload, (section, field), resign=True)


def test_b181_dependency_digest_numeric_and_extra_mutations_are_rejected() -> None:
    payload = _payload()
    payload["schema_version"] = "b181-kinetic-contact-exclusion-v2"
    _assert_certificate_error(payload, ("schema_version",))

    payload = _payload()
    _section(payload, "source")["sealed_b180_commit"] = "9112e09"
    _assert_certificate_error(payload, ("source", "sealed_b180_commit"), resign=True)

    payload = _payload()
    dependencies = _list(_section(payload, "source")["dependencies"])
    _object(dependencies[0])["sha256"] = "0" * 64
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    execution = _list(_section(payload, "source")["execution_closure"])
    execution.reverse()
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    cap = _section(_section(payload, "root_shape_bound"), "root_dissipation_cap")
    cap["numerator"] = 5
    cap["denominator"] = 1
    _assert_certificate_error(payload, ("root_shape_bound",), resign=True)

    payload = _payload()
    theta = _section(_section(payload, "ray_orbit_exclusion"), "theta_upper")
    theta["denominator"] = 51_199
    _assert_certificate_error(payload, ("ray_orbit_exclusion",), resign=True)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    _assert_certificate_error(payload, ())

    payload = _payload()
    payload["unexpected"] = True
    _assert_certificate_error(payload, ("unexpected",))


def test_b181_summary_hostile_mutations_fail_at_intended_json_locations() -> None:
    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    artifacts.pop()
    _assert_summary_error(payload, ("artifacts", 3))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "not-a-sha256"
    _assert_summary_error(payload, ("artifacts", 0, "sha256"))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "0" * 64
    forged_artifact_summary = _validate_summary(payload)
    assert tuple((row.path, row.sha256) for row in forged_artifact_summary.artifacts) != (
        EXPECTED_ARTIFACT_HASHES
    )

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged_digest_summary = _validate_summary(payload)
    assert forged_digest_summary.mathematical_sha256 != EXPECTED_MATHEMATICAL_SHA256
    assert tuple((row.path, row.sha256) for row in forged_digest_summary.artifacts) == (
        EXPECTED_ARTIFACT_HASHES
    )

    payload = _summary_payload()
    truth = _section(payload, "truth_boundary")
    truth["reachability_elsewhere_certified_or_refuted"] = True
    _assert_summary_error(
        payload,
        ("truth_boundary", "reachability_elsewhere_certified_or_refuted"),
    )

    payload = _summary_payload()
    payload["unexpected"] = True
    _assert_summary_error(payload, ("unexpected",))


def test_b181_proof_and_evidence_keep_the_orbit_only_boundary_explicit() -> None:
    proof = PROOF.read_text()
    evidence = README.read_text()
    for required in (
        "(2E)^2 <= (2H)D",
        "r := E/E0 <= E/H <= D/(2E)",
        "F/C0 = theta*r-(1+z)",
        "Acal>=C0(1+z)>=C0>0",
        "40000000400000001/10000000000000000 < 5",
        "1/20480 < 1",
        ">1/Theta(w)>51200",
        "not an all-state barrier proof",
        (
            "EXACT_KINETIC_BUDGET_EXCLUSION_OF_CANONICAL_CONTACTS_ON_THE_"
            "B175_POSITIVE_AMPLITUDE_TRANSLATION_ORBIT_ONLY"
        ),
    ):
        assert required in proof
    for forbidden in (
        "proves global continuation",
        "proves blowup",
        "proves Navier--Stokes regularity",
        "solves the Clay problem",
    ):
        assert forbidden not in proof
        assert forbidden not in evidence
