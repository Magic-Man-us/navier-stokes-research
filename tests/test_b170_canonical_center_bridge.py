from __future__ import annotations

import copy
import hashlib
import json
import subprocess
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_center_bridge import (
    EPSILON_TARGET,
    K3_TARGET,
    TRANSFER_TARGET,
    B170CanonicalCenterBridgeCertificate,
    build_b170_canonical_center_bridge,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b170-canonical-center"
RHO16 = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho16_parameters.json"
RHO32 = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho32_parameters.json"
COEFFICIENTS = (
    ROOT / "research" / "runs" / "b168-directed-tail" / "b168-rho12-fixed-coefficients.txt"
)
SCAN = EVIDENCE / "b170-directed-triad-scan.json"
CERTIFICATE = EVIDENCE / "b170-canonical-center-bridge.json"
CPP_SOURCE = EVIDENCE / "b170-direct-triad-scan.cpp"
SUMMARY = EVIDENCE / "b170-summary.json"
RHO16_RELATIVE = RHO16.relative_to(ROOT)
RHO32_RELATIVE = RHO32.relative_to(ROOT)
COEFFICIENTS_RELATIVE = COEFFICIENTS.relative_to(ROOT)
SCAN_RELATIVE = SCAN.relative_to(ROOT)

EXPECTED_SOURCE_HASHES = {
    "rho16": "0ed4e1f238e5964a2819127f50a154e89c9285d2b0a0331697714ef3f12c6554",
    "rho32": "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56",
    "coefficients": "8c6432c7f65742ea7688e19c1f098dc4b641e30566a79609280e076bb73f243c",
}
EXPECTED_STATIONARY_TAIL_MULTIPLIER_SHA256 = (
    "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815"
)
EXPECTED_SUMMARY_SHA256 = "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8"
EXPECTED_MATHEMATICAL_SHA256 = "1e685907917fa38bef38aa9fcfceee49bfecefe97a293facbfdf2f2b1b10ec6c"
EXPECTED_ARTIFACT_HASHES = (
    (
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "proofs/b170-canonical-center-bridge.md",
        "47eeb8c548261a40c8492a4bd846f5b67edb37df43ee7b60e90382e6887e6880",
    ),
    (
        "research/runs/b170-canonical-center/README.md",
        "195f929378783a0bd486bca562d4f9b2c5c39baf93111da28df3f528ada97925",
    ),
    (
        "research/runs/b170-canonical-center/b170-direct-triad-scan.cpp",
        "1b9e0d9c0fabc343c699c36474a2b16312f09793196e27b9ff8814c84ce9a46e",
    ),
    (
        "research/runs/b170-canonical-center/b170-directed-triad-scan.json",
        "c9991a5ad7e5bc70533e0491e98b427e895a38e71d1c1805ccb8c9c4bdba16cc",
    ),
    (
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "research/runs/b170-canonical-center/b170-environment.json",
        "a9d3a10f452e9c4e4f1f09530566742c8ca78f7cf87da4397f19c545f14b41ac",
    ),
    (
        "research/runs/b170-canonical-center/b170-resource-measurements.json",
        "36a1773f42eeb57dc8a42ec1d0df9a2d0f0f401496006ee4da5407f13578a6b3",
    ),
)

# Hostile mutation tests intentionally operate on unvalidated JSON trees.
type JsonPayload = dict[str, Any]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_certificate() -> B170CanonicalCenterBridgeCertificate:
    return B170CanonicalCenterBridgeCertificate.model_validate_json(CERTIFICATE.read_text())


def _payload() -> JsonPayload:
    raw = json.loads(CERTIFICATE.read_text())
    if not isinstance(raw, dict):
        raise TypeError("the B170 certificate must be a JSON object")
    return raw


def test_b170_exact_targets_and_source_hashes_are_independent() -> None:
    assert EPSILON_TARGET == Fraction(381, 200_000_000_000)
    assert K3_TARGET == 2_439_000
    assert TRANSFER_TARGET == Fraction(93, 20_000)
    assert _sha256(RHO16) == EXPECTED_SOURCE_HASHES["rho16"]
    assert _sha256(RHO32) == EXPECTED_SOURCE_HASHES["rho32"]
    assert _sha256(COEFFICIENTS) == EXPECTED_SOURCE_HASHES["coefficients"]
    assert (
        _sha256(ROOT / "src/ns_persistence/certification/stationary_tail_multiplier.py")
        == EXPECTED_STATIONARY_TAIL_MULTIPLIER_SHA256
    )


def test_b170_summary_independently_locks_every_promoted_artifact() -> None:
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = json.loads(SUMMARY.read_text())
    assert summary["mathematical_sha256"] == EXPECTED_MATHEMATICAL_SHA256
    summary_hashes = tuple(
        (artifact["path"], artifact["sha256"]) for artifact in summary["artifacts"]
    )
    assert summary_hashes == EXPECTED_ARTIFACT_HASHES
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256
    expected_truth = (
        ("canonical_center_bridge_certified", True),
        ("clay_problem_solved", False),
        ("exact_residual_certified", False),
        ("local_maximality_certified", False),
        ("low_block_coercivity_certified", False),
        ("low_collar_cross_bound_certified", False),
        ("nse_regularity_proved", False),
        ("stationary_root_certified", False),
        ("verdict", "EXACT_CENTER_BRIDGE_ONLY"),
    )
    assert tuple(sorted(summary["truth_boundary"].items())) == expected_truth


def test_b170_frozen_certificate_reconstructs_from_sources() -> None:
    frozen = _load_certificate()
    replay = build_b170_canonical_center_bridge(
        RHO16_RELATIVE,
        RHO32_RELATIVE,
        COEFFICIENTS_RELATIVE,
        SCAN_RELATIVE,
    )
    assert replay.model_dump() == frozen.model_dump()
    assert replay.source.rho16_sha256 == EXPECTED_SOURCE_HASHES["rho16"]
    assert replay.source.rho32_sha256 == EXPECTED_SOURCE_HASHES["rho32"]
    assert replay.source.coefficient_table_sha256 == EXPECTED_SOURCE_HASHES["coefficients"]


def test_b170_directed_values_clear_every_rational_gate() -> None:
    certificate = _load_certificate()
    assert certificate.distance.squared_distance.upper.as_fraction() < EPSILON_TARGET**2
    assert certificate.stretching.stretching.lower.as_fraction() >= Fraction(10_709, 250_000)
    assert certificate.stretching.stretching.upper.as_fraction() <= Fraction(42_837, 1_000_000)
    assert certificate.transfer.k3.upper.as_fraction() < K3_TARGET
    assert certificate.transfer.transfer.upper.as_fraction() < TRANSFER_TARGET
    assert all(pivot.as_fraction() > 0 for pivot in certificate.ward.shifted_ldl_pivots)
    assert certificate.truth.exact_residual_certified is False
    assert certificate.truth.stationary_root_certified is False
    assert certificate.truth.nse_regularity_proved is False
    assert certificate.truth.clay_problem_solved is False


def test_b170_release_and_ubsan_scans_match_frozen_bytes(tmp_path: Path) -> None:
    expected = SCAN.read_bytes()
    builds = (
        ("release", "-O3", "-DNDEBUG"),
        (
            "debug",
            "-O0",
            "-g",
            "-fsanitize=undefined",
            "-fno-sanitize-recover=all",
        ),
    )
    for build in builds:
        executable = tmp_path / f"b170-{build[0]}"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                *build[1:],
                "-Wall",
                "-Wextra",
                "-Wconversion",
                "-Werror",
                str(CPP_SOURCE),
                "-o",
                str(executable),
            ],
            check=True,
        )
        completed = subprocess.run(
            [str(executable), str(COEFFICIENTS)],
            check=True,
            capture_output=True,
        )
        assert completed.stdout == expected
        assert completed.stderr == b""


@pytest.mark.parametrize(
    ("mutate", "match"),
    (
        (
            lambda payload: payload["distance"]["squared_distance"]["upper"].update(
                {"numerator": EPSILON_TARGET.numerator**2}
            ),
            "rational interval is reversed|distance misses|rational is not reduced",
        ),
        (
            lambda payload: payload["stretching"]["scan"].update(
                {"extra_hermitian_factor_applied": True}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["quadratic"]["enstrophy"].update(
                {"numerator": 2 * payload["quadratic"]["enstrophy"]["numerator"]}
            ),
            "enstrophy normalization",
        ),
        (
            lambda payload: payload["quadratic"]["inside_x_squared_raw"].update(
                {"numerator": 2 * payload["quadratic"]["inside_x_squared_raw"]["numerator"]}
            ),
            "quadratic ledger digest|rational is not reduced",
        ),
        (
            lambda payload: payload["stretching"]["scan"].update(
                {"raw_stretching_lower_units": -1}
            ),
            "raw stretching lower bound",
        ),
        (
            lambda payload: payload["stretching"].update(
                {"formula": ("S=2*V*Re sum_{p+l=k}|k|^2 conj(a_k).(a_p cross (i*l cross a_l))")}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["distance"].update(
                {"stable_identity": "unstable inverse-square-root subtraction"}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["transfer"]["k3"]["upper"].update(
                {"numerator": K3_TARGET, "denominator": 1}
            ),
            "K3 target",
        ),
        (
            lambda payload: payload["transfer"].update(
                {"stable_stretching_loss": "Ccub*((sqrt(D)+r)^3-D^(3/2))"}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["ward"]["shifted_ldl_pivots"][0].update(
                {"numerator": -1, "denominator": 1}
            ),
            "Ward LDL reconstruction",
        ),
        (
            lambda payload: payload["ward"].update(
                {"matrix_formula": "raw Ward matrix with one translation sign reversed"}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["truth"].update({"stationary_root_certified": True}),
            "literal_error",
        ),
    ),
)
def test_b170_hostile_json_mutations_fail_validation(
    mutate: Callable[[JsonPayload], object],
    match: str,
) -> None:
    payload = copy.deepcopy(_payload())
    mutate(payload)
    with pytest.raises(ValidationError, match=match):
        B170CanonicalCenterBridgeCertificate.model_validate_json(json.dumps(payload))


def test_b170_revalidates_nested_instances_after_model_copy() -> None:
    certificate = _load_certificate()
    bad_source = certificate.source.model_copy(update={"rho16_sha256": "0" * 64})
    bypassed = certificate.model_copy(update={"source": bad_source})
    with pytest.raises(ValidationError, match="mathematical digest"):
        B170CanonicalCenterBridgeCertificate.model_validate(bypassed)


def test_b170_builder_rejects_a_coordinated_rho32_source_mutation(tmp_path: Path) -> None:
    values = json.loads(RHO32.read_text())
    values[0] += 1.0e-12
    mutated = tmp_path / "rho32.json"
    mutated.write_text(json.dumps(values) + "\n")
    with pytest.raises(ValueError, match="exact rho16 embedding"):
        build_b170_canonical_center_bridge(RHO16, mutated, COEFFICIENTS, SCAN)


def test_b170_builder_binds_the_scan_to_the_coefficient_table(tmp_path: Path) -> None:
    mutated = tmp_path / "coefficients.txt"
    content = COEFFICIENTS.read_text()
    mutated.write_text(content.replace(" 1\n", " 2\n", 1))
    with pytest.raises(ValueError, match="coefficient source drifted"):
        build_b170_canonical_center_bridge(RHO16, RHO32, mutated, SCAN)


def test_b170_strict_schema_rejects_extra_fields_and_float_counts() -> None:
    extra = _payload()
    extra["unexpected"] = True
    with pytest.raises(ValidationError, match="extra_forbidden"):
        B170CanonicalCenterBridgeCertificate.model_validate_json(json.dumps(extra))
    floating = _payload()
    stretching = floating["stretching"]
    if not isinstance(stretching, dict):
        raise TypeError("the stretching payload must be a JSON object")
    scan = stretching["scan"]
    if not isinstance(scan, dict):
        raise TypeError("the scan payload must be a JSON object")
    scan["accepted_ordered_pairs"] = 23_768_838.0
    with pytest.raises(ValidationError, match="int_type"):
        B170CanonicalCenterBridgeCertificate.model_validate_json(json.dumps(floating))
