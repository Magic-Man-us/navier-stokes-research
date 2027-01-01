from __future__ import annotations

import hashlib
import json
import os
import subprocess
from collections.abc import Callable
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_low_collar import (
    BOUND_SCALE,
    HEAD_CROSS_CAP,
    INPUT_OPERATOR_ALLOWANCE,
    MIDPOINT_NORM_CAP,
    RANK_ONE_CAP,
    SCHUR_ERROR_GATE,
    TAIL_CROSS_CAP,
    TOTAL_CROSS_CAP,
    B173EnvironmentEvidence,
    B173EvidenceSummary,
    B173ExactLowCollarCertificate,
    B173ResourceMeasurements,
    DirectedCrossScan,
    PreparedInput,
    build_certificate,
    build_summary,
    prepare_inputs,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b173-exact-low-collar"
PYTHON_SOURCE = ROOT / "src/ns_persistence/certification/stationary_low_collar.py"
PROOF = ROOT / "proofs/b173-exact-low-collar-cross.md"
README = EVIDENCE / "README.md"
CPP_VERIFIER = EVIDENCE / "b173-direct-low-collar.cpp"
INPUT = EVIDENCE / "b173-exact-input.json"
COLLAR_DIRECTIONS = EVIDENCE / "b173-fixed-collar-directions.txt"
SCAN = EVIDENCE / "b173-directed-low-collar.json"
CERTIFICATE = EVIDENCE / "b173-exact-low-collar-cross.json"
SUMMARY = EVIDENCE / "b173-summary.json"
ENVIRONMENT = EVIDENCE / "b173-environment.json"
RESOURCES = EVIDENCE / "b173-resource-measurements.json"
CENTER = ROOT / "research/runs/b172-exact-low-block/b172-fixed-center.txt"
LOW_DIRECTIONS = ROOT / "research/runs/b172-exact-low-block/b172-fixed-directions.txt"
SCALARS = ROOT / "research/runs/b172-exact-low-block/b172-fixed-scalars.txt"

EXPECTED_SUMMARY_SHA256 = "25fb61f334cda40363a5b04b3213024b6b0ae8c02d47be69f21cb1259b2ac8f8"
EXPECTED_MATHEMATICAL_SHA256 = "0d1b473f69cc232c399221b9f7adde4bd4aa3f9579fb763ae9348949767d2ab7"
EXPECTED_ARTIFACT_HASHES = {
    "src/ns_persistence/certification/stationary_low_collar.py": (
        "c4a04c6dc76fbe4617873bc1347bd8fe6cea8b058518c8bf58c4052aeafc97f6"
    ),
    "proofs/b173-exact-low-collar-cross.md": (
        "09c03e001109db4c266b62ebc46e76fd3730900d8f44ea3dcd932d6b2965e5ff"
    ),
    "research/runs/b173-exact-low-collar/README.md": (
        "580da778cb30c5b903be30562bc2dc281eb3aafbcd0c94ac795a0ec3ed731333"
    ),
    "research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp": (
        "f19cb05e08a1cb13ba320de32631da2680296c79cd1f68a2eb05ccbaaab732a1"
    ),
    "research/runs/b173-exact-low-collar/b173-directed-low-collar.json": (
        "c2a42690c8ae054486695b18677cab73c3c7bca8d69ec2c6e3c774a154ec01c3"
    ),
    "research/runs/b173-exact-low-collar/b173-environment.json": (
        "2cd94a3bb545acef5583cdea734c66f3a091b533e8496ca12dc91dd18215f944"
    ),
    "research/runs/b173-exact-low-collar/b173-exact-input.json": (
        "a3447e6e43d25a8866178d7cd2ba53007166c87d104762711526260fa0a16db4"
    ),
    "research/runs/b173-exact-low-collar/b173-exact-low-collar-cross.json": (
        "959d52554707877f38be3c29e6345bb7322fa0f7d98e5af36cef1f54530fd04d"
    ),
    "research/runs/b173-exact-low-collar/b173-fixed-collar-directions.txt": (
        "7266dea6bab2b15d18a87e90e244d5c14666688ac93de1a686b5f0cda6545f5c"
    ),
    "research/runs/b173-exact-low-collar/b173-resource-measurements.json": (
        "7b5da52f52369e7e818ff91e8c2618e3a422700846fd26adb346c8946ba32a6c"
    ),
}
EXPECTED_EVIDENCE_NAMES = {
    "README.md",
    "b173-direct-low-collar.cpp",
    "b173-directed-low-collar.json",
    "b173-environment.json",
    "b173-exact-input.json",
    "b173-exact-low-collar-cross.json",
    "b173-fixed-collar-directions.txt",
    "b173-resource-measurements.json",
    "b173-summary.json",
}

type JsonPayload = dict[str, Any]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B173ExactLowCollarCertificate:
    return B173ExactLowCollarCertificate.model_validate_json(CERTIFICATE.read_text(), strict=True)


def _payload() -> JsonPayload:
    payload = json.loads(CERTIFICATE.read_text())
    if not isinstance(payload, dict):
        raise TypeError("the B173 certificate must be a JSON object")
    return payload


def _validated_summary(payload: JsonPayload | None = None) -> B173EvidenceSummary:
    text = SUMMARY.read_text() if payload is None else json.dumps(payload)
    summary = B173EvidenceSummary.model_validate_json(text, strict=True)
    if {row.path: row.sha256 for row in summary.artifacts} != EXPECTED_ARTIFACT_HASHES:
        raise ValueError("the independently locked B173 artifact map drifted")
    return summary


def test_b173_summary_hash_locks_every_promoted_artifact() -> None:
    summary = _validated_summary()
    assert {path.name for path in EVIDENCE.iterdir() if path.is_file()} == EXPECTED_EVIDENCE_NAMES
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    assert summary.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert summary.mathematical_sha256 == _certificate().mathematical_sha256
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_sha256
    assert summary.truth_boundary == _certificate().truth


def test_b173_auxiliary_json_boundaries_are_strictly_validated() -> None:
    prepared = PreparedInput.model_validate_json(INPUT.read_text(), strict=True)
    scan = DirectedCrossScan.model_validate_json(SCAN.read_text(), strict=True)
    environment = B173EnvironmentEvidence.model_validate_json(ENVIRONMENT.read_text(), strict=True)
    resources = B173ResourceMeasurements.model_validate_json(RESOURCES.read_text(), strict=True)
    assert prepared.semantic_fixed_coordinates[1].mode == (0, 1, 0)
    assert prepared.semantic_fixed_coordinates[1].component == 2
    assert scan.positive_pivots
    assert environment.arithmetic_contract.compiler_contraction_disabled
    assert environment.arithmetic_contract.gram_roundoff_uses_product_and_sum_count
    assert resources.release_and_ubsan_stdout_byte_identical


@pytest.mark.parametrize(
    ("path", "model"),
    (
        (INPUT, PreparedInput),
        (SCAN, DirectedCrossScan),
        (ENVIRONMENT, B173EnvironmentEvidence),
        (RESOURCES, B173ResourceMeasurements),
    ),
)
def test_b173_auxiliary_json_boundaries_reject_unknown_fields(
    path: Path,
    model: type[
        PreparedInput | DirectedCrossScan | B173EnvironmentEvidence | B173ResourceMeasurements
    ],
) -> None:
    payload = json.loads(path.read_text())
    payload["unexpected"] = True
    with pytest.raises(ValidationError, match="extra_forbidden"):
        model.model_validate_json(json.dumps(payload), strict=True)


def test_b173_exact_inputs_replay_byte_for_byte(tmp_path: Path) -> None:
    prepare_inputs(ROOT, tmp_path)
    for name in ("b173-exact-input.json", "b173-fixed-collar-directions.txt"):
        assert (tmp_path / name).read_bytes() == (EVIDENCE / name).read_bytes()


def test_b173_certificate_reconstructs_from_hash_locked_sources() -> None:
    frozen = _certificate()
    replay = build_certificate(ROOT, INPUT, COLLAR_DIRECTIONS, CPP_VERIFIER, SCAN)
    assert replay.model_dump() == frozen.model_dump()


def test_b173_summary_reconstructs_from_hash_locked_artifacts() -> None:
    frozen = _validated_summary()
    replay = build_summary(ROOT, CERTIFICATE)
    assert replay.model_dump() == frozen.model_dump()


def test_b173_exact_head_tail_rank_and_total_gates_close() -> None:
    certificate = _certificate()
    scan = certificate.scan
    interval_error = Fraction(scan.interval_operator_error_upper_units, BOUND_SCALE)
    schur_error = Fraction(scan.total_schur_error_upper_units, BOUND_SCALE)
    rank_upper = Fraction(scan.rank_one_operator_upper_units, BOUND_SCALE)

    assert interval_error < INPUT_OPERATOR_ALLOWANCE
    assert schur_error < SCHUR_ERROR_GATE
    assert certificate.head.positive_pivots_certify == "computed_rounded_schur_witness_only"
    assert certificate.head.exact_schur_error_transfer == (
        "K0>=-delta*I_after_assembly_plus_cholesky_errors"
    )
    assert certificate.head.exact_schur_lower_error_upper.as_fraction() == schur_error
    assert certificate.head.exact_augmented_positivity_certified is False
    assert Fraction(1, 100) + SCHUR_ERROR_GATE / 10 == MIDPOINT_NORM_CAP**2
    assert Fraction(1, 100) + schur_error / 10 < MIDPOINT_NORM_CAP**2
    assert MIDPOINT_NORM_CAP + INPUT_OPERATOR_ALLOWANCE == HEAD_CROSS_CAP
    assert certificate.tail.b172_tail_a1_upper.as_fraction() < (
        certificate.tail.b172_stretching_lower.as_fraction() / 500
    )
    assert (
        2
        * certificate.tail.b172_tail_a1_upper.as_fraction()
        / (certificate.tail.b172_stretching_lower.as_fraction())
        < TAIL_CROSS_CAP
    )
    assert rank_upper < RANK_ONE_CAP
    assert HEAD_CROSS_CAP + TAIL_CROSS_CAP + RANK_ONE_CAP == TOTAL_CROSS_CAP


def test_b173_cpp_source_locks_factors_support_and_roundoff_theorems() -> None:
    source = CPP_VERIFIER.read_text()
    assert "scale(" in source and "-4.0L" in source
    assert "scale(multiply(inverse_stretching, inverse_stretching), 4.0L)" in source
    assert "2 * kB173CollarCoordinates + 6" in source
    assert "gamma_(2*collar_coordinates+6)" in source
    assert "kB173FixedCoordinates = {0, 90, 1745, 1744}" in source
    assert "verify_semantic_fixed_coordinates" in source
    assert "squared_length(row.mode) < 36" in source
    assert "sparse_cross_dense_low_schur_of_augmented_shifted_cholesky" in source
    assert "cblas" not in source.lower()
    assert "lapack" not in source.lower()


@pytest.mark.parametrize(
    ("mutate", "match"),
    (
        (
            lambda payload: payload["head"].update({"cross_formula": "C_head=+4*D2S/S"}),
            "literal_error",
        ),
        (
            lambda payload: payload["head"]["head_cross_upper"].update(
                {"numerator": 3, "denominator": 20}
            ),
            "head-cross cap",
        ),
        (
            lambda payload: payload["head"].update(
                {"positive_pivots_certify": "exact_K0_and_H0_positivity"}
            ),
            "literal_error",
        ),
        (
            lambda payload: payload["head"].update({"exact_augmented_positivity_certified": True}),
            "literal_error",
        ),
        (
            lambda payload: payload["head"]["exact_schur_lower_error_upper"].update(
                {"numerator": payload["scan"]["total_schur_error_upper_units"] + 2}
            ),
            "exact Schur error transfer",
        ),
        (
            lambda payload: payload["tail"].update({"collar_weight": "||t||_E<=||t||_X/6"}),
            "literal_error",
        ),
        (
            lambda payload: payload["tail"]["b172_tail_a1_upper"].update(
                payload["tail"]["b172_stretching_lower"]
            ),
            "A1 inequality",
        ),
        (
            lambda payload: payload["rank_one"].update({"retained_term": "omitted"}),
            "literal_error",
        ),
        (
            lambda payload: payload["rank_one"]["directed_operator_upper"].update(
                {"numerator": 1, "denominator": 1000}
            ),
            "rank-one scan",
        ),
        (
            lambda payload: payload["total"]["tail_cross_upper"].update(
                {"numerator": 1, "denominator": 200}
            ),
            "total cross ledger",
        ),
        (
            lambda payload: payload["truth"].update({"stationary_root_certified": True}),
            "literal_error",
        ),
        (
            lambda payload: payload["truth"].update({"clay_problem_solved": True}),
            "literal_error",
        ),
        (
            lambda payload: payload["source"]["dependencies"][4].update({"sha256": "0" * 64}),
            "dependency closure",
        ),
    ),
)
def test_b173_certificate_rejects_hostile_mutations(
    mutate: Callable[[JsonPayload], None], match: str
) -> None:
    payload = _payload()
    mutate(payload)
    with pytest.raises(ValidationError, match=match):
        B173ExactLowCollarCertificate.model_validate_json(json.dumps(payload), strict=True)


@pytest.mark.parametrize(
    ("mutate", "match"),
    (
        (
            lambda payload: payload.update(
                {
                    "interval_operator_error_upper_units": isqrt(
                        payload["interval_row_radius_upper_units"]
                        * payload["interval_column_radius_upper_units"]
                    )
                    - 1
                }
            ),
            "directed Schur bound",
        ),
        (
            lambda payload: payload.update(
                {"total_schur_error_upper_units": payload["total_schur_error_upper_units"] + 1}
            ),
            "error sum",
        ),
        (
            lambda payload: payload.update(
                {
                    "schur_assembly_error_upper_units": (
                        BOUND_SCALE * SCHUR_ERROR_GATE.numerator // SCHUR_ERROR_GATE.denominator
                    ),
                    "total_schur_error_upper_units": (
                        BOUND_SCALE * SCHUR_ERROR_GATE.numerator // SCHUR_ERROR_GATE.denominator
                        + payload["cholesky_backward_error_upper_units"]
                    ),
                }
            ),
            "Cholesky gate",
        ),
        (
            lambda payload: payload.update({"positive_pivots": False}),
            "literal_error",
        ),
        (
            lambda payload: payload.update(
                {"rank_one_operator_upper_units": (BOUND_SCALE + 999) // 1000}
            ),
            "rank-one gate",
        ),
        (
            lambda payload: payload.update(
                {"gram_roundoff_theorem": "gamma_(collar_coordinates+6)"}
            ),
            "literal_error",
        ),
    ),
)
def test_b173_scan_rejects_hostile_mutations(
    mutate: Callable[[JsonPayload], None], match: str
) -> None:
    payload = json.loads(SCAN.read_text())
    mutate(payload)
    with pytest.raises(ValidationError, match=match):
        DirectedCrossScan.model_validate_json(json.dumps(payload), strict=True)


def test_b173_prepared_input_rejects_integer_only_and_dependency_drift() -> None:
    semantic = json.loads(INPUT.read_text())
    semantic["semantic_fixed_coordinates"][1].update(
        {"mode": [0, 0, 1], "component": 2, "rho12_coordinate": 90}
    )
    with pytest.raises(ValidationError, match="semantic fixed-coordinate map"):
        PreparedInput.model_validate_json(json.dumps(semantic), strict=True)

    dependency = json.loads(INPUT.read_text())
    dependency["dependencies"][0]["sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency closure"):
        PreparedInput.model_validate_json(json.dumps(dependency), strict=True)

    support = json.loads(INPUT.read_text())
    support["low_support_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="exact v12 low/collar support closure"):
        PreparedInput.model_validate_json(json.dumps(support), strict=True)


def test_b173_nested_model_copy_requires_boundary_revalidation() -> None:
    certificate = _certificate()
    forged_truth = certificate.truth.model_copy(update={"clay_problem_solved": True})
    forged = certificate.model_copy(update={"truth": forged_truth})
    with pytest.raises(ValidationError, match="literal_error"):
        B173ExactLowCollarCertificate.model_validate(forged.model_dump(), strict=True)


def test_b173_summary_rejects_missing_artifact_and_changed_digest() -> None:
    missing = json.loads(SUMMARY.read_text())
    missing["artifacts"].pop()
    with pytest.raises(ValidationError, match="artifacts"):
        _validated_summary(missing)

    changed = json.loads(SUMMARY.read_text())
    changed["artifacts"][0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="independently locked"):
        _validated_summary(changed)


@pytest.mark.skipif(
    os.environ.get("B173_FULL_REPLAY") != "1",
    reason="set B173_FULL_REPLAY=1 for the multi-minute exact C++ replay",
)
def test_b173_release_verifier_replays_frozen_scan_when_explicitly_requested(
    tmp_path: Path,
) -> None:
    executable = tmp_path / "b173-direct-low-collar"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-DNDEBUG",
            "-fopenmp",
            "-fno-fast-math",
            "-ffp-contract=off",
            "-Wall",
            "-Wextra",
            "-Wconversion",
            "-Werror",
            str(CPP_VERIFIER),
            "-o",
            str(executable),
        ],
        cwd=ROOT,
        check=True,
        timeout=60,
    )
    environment = os.environ.copy()
    environment.update({"OMP_PROC_BIND": "spread", "OMP_PLACES": "cores"})
    replay = subprocess.run(
        [
            str(executable),
            str(CENTER),
            str(LOW_DIRECTIONS),
            str(COLLAR_DIRECTIONS),
            str(SCALARS),
            "32",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        timeout=600,
        env=environment,
    )
    assert replay.stderr == b""
    assert replay.stdout == SCAN.read_bytes()
