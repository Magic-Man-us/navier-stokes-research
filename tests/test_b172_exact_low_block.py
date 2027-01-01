from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from ns_persistence.certification.stationary_low_block import (
    ERROR_BUDGET,
    FINAL_COERCIVITY,
    FIXED_COORDINATES,
    HEAD_COERCIVITY,
    TAIL_OPERATOR_BOUND,
    B172EnvironmentEvidence,
    B172EvidenceSummary,
    B172ExactInput,
    B172ExactLowBlockCertificate,
    B172ResourceMeasurements,
    build_b172_exact_low_block_certificate,
    prepare_inputs,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b172-exact-low-block"
RHO16 = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho16_parameters.json"
B168_GENERATOR = ROOT / "src" / "ns_persistence" / "certification" / "stationary_tail_multiplier.py"
B170_CERTIFICATE = (
    ROOT / "research" / "runs" / "b170-canonical-center" / "b170-canonical-center-bridge.json"
)
CPP_VERIFIER = EVIDENCE / "b172-direct-low-block.cpp"
INPUT = EVIDENCE / "b172-exact-input.json"
CENTER = EVIDENCE / "b172-fixed-center.txt"
DIRECTIONS = EVIDENCE / "b172-fixed-directions.txt"
SCALARS = EVIDENCE / "b172-fixed-scalars.txt"
SCAN = EVIDENCE / "b172-directed-cholesky.json"
CERTIFICATE = EVIDENCE / "b172-exact-low-block-coercivity.json"
SUMMARY = EVIDENCE / "b172-summary.json"
ENVIRONMENT = EVIDENCE / "b172-environment.json"
RESOURCES = EVIDENCE / "b172-resource-measurements.json"

EXPECTED_SUMMARY_SHA256 = "4456a7d9cad37a2d2bd3a14bcec06c0fea17ace9d4220fe5c728505d926c89ed"
EXPECTED_ARTIFACT_HASHES = {
    "src/ns_persistence/certification/stationary_low_block.py": (
        "ef668240294471e326d0c90b863b07459f18eee60f249c8545609ce40eb2cae4"
    ),
    "proofs/b172-exact-low-block-coercivity.md": (
        "00b024fce9095710472d0bcd55edf403a2d908436395d9af28db78203c038462"
    ),
    "research/runs/b172-exact-low-block/README.md": (
        "8479a1c42685e9e581de80eeacc6ea93eee7fbbe75bacd7b765a570d969e0567"
    ),
    "research/runs/b172-exact-low-block/b172-direct-low-block.cpp": (
        "b29f775fb77157674782cadc3c7206b2956f8399b98c02dd1940fe2df6bb550a"
    ),
    "research/runs/b172-exact-low-block/b172-directed-cholesky.json": (
        "d546e50708c5ed05f11db1a9b33f9e0e2a10e8eb6eb414c2efe4122b67c1a952"
    ),
    "research/runs/b172-exact-low-block/b172-environment.json": (
        "b5200c5cd6cfa0508ee2c77192b8aa59667053ce8642bbb74bc98506c8b4913a"
    ),
    "research/runs/b172-exact-low-block/b172-exact-input.json": (
        "166c6c98a1ac1a5ba2dfd6cb614a8aff9c1ac5a30d484690ff1b4ffc01c7f1f8"
    ),
    "research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json": (
        "ffdd4a71f83ce854ab0ce4b321bcd7d690ff6c7c6a110e7743a19d55c2a99251"
    ),
    "research/runs/b172-exact-low-block/b172-fixed-center.txt": (
        "407e68edc98dc936d45a02de690592b8d4d3c60d11fe1ca49e0029e09655bb24"
    ),
    "research/runs/b172-exact-low-block/b172-fixed-directions.txt": (
        "e35be72a06b73cf08885bd4ad457f4d7f24033534a4ec3e2c9bd157dafc67a3e"
    ),
    "research/runs/b172-exact-low-block/b172-fixed-scalars.txt": (
        "d57598b11da06c7c2eca74edce154ebb8199d22ced9d51814647b0b259814790"
    ),
    "research/runs/b172-exact-low-block/b172-resource-measurements.json": (
        "9ad4eca12cf67b431daf497249ed3d9b1f224b93798063df7be57f773892f82b"
    ),
}
EXPECTED_EVIDENCE_NAMES = {
    "README.md",
    "b172-direct-low-block.cpp",
    "b172-directed-cholesky.json",
    "b172-environment.json",
    "b172-exact-input.json",
    "b172-exact-low-block-coercivity.json",
    "b172-fixed-center.txt",
    "b172-fixed-directions.txt",
    "b172-fixed-scalars.txt",
    "b172-resource-measurements.json",
    "b172-summary.json",
}

type JsonPayload = dict[str, Any]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B172ExactLowBlockCertificate:
    return B172ExactLowBlockCertificate.model_validate_json(CERTIFICATE.read_text())


def _payload() -> JsonPayload:
    raw = json.loads(CERTIFICATE.read_text())
    if not isinstance(raw, dict):
        raise TypeError("the B172 certificate must be a JSON object")
    return raw


def _validated_summary(payload: JsonPayload | None = None) -> B172EvidenceSummary:
    text = SUMMARY.read_text() if payload is None else json.dumps(payload)
    summary = B172EvidenceSummary.model_validate_json(text)
    observed = {row.path: row.sha256 for row in summary.artifacts}
    if observed != EXPECTED_ARTIFACT_HASHES:
        raise ValueError("the independently locked B172 artifact map drifted")
    return summary


def test_b172_summary_hash_locks_every_promoted_artifact() -> None:
    summary = _validated_summary()
    assert {path.name for path in EVIDENCE.iterdir() if path.is_file()} == EXPECTED_EVIDENCE_NAMES
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    assert summary.mathematical_sha256 == _certificate().mathematical_sha256
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_sha256
    assert summary.truth_boundary == _certificate().truth


def test_b172_auxiliary_json_boundaries_are_strictly_validated() -> None:
    exact_input = B172ExactInput.model_validate_json(INPUT.read_text())
    environment = B172EnvironmentEvidence.model_validate_json(ENVIRONMENT.read_text())
    resources = B172ResourceMeasurements.model_validate_json(RESOURCES.read_text())
    assert exact_input.fixed_coordinates == FIXED_COORDINATES
    assert environment.arithmetic_contract.quarter_shift_asserted_exact
    assert resources.release_and_ubsan_stdout_byte_identical
    assert resources.quarter_shift_assertion_passed


@pytest.mark.parametrize(
    ("path", "model"),
    (
        (INPUT, B172ExactInput),
        (ENVIRONMENT, B172EnvironmentEvidence),
        (RESOURCES, B172ResourceMeasurements),
    ),
)
def test_b172_auxiliary_json_boundaries_reject_unknown_fields(
    path: Path,
    model: type[B172ExactInput] | type[B172EnvironmentEvidence] | type[B172ResourceMeasurements],
) -> None:
    payload = json.loads(path.read_text())
    payload["unexpected"] = True
    with pytest.raises(ValidationError, match="extra_forbidden"):
        model.model_validate_json(json.dumps(payload))


def test_b172_summary_rejects_missing_artifact_and_changed_digest() -> None:
    missing = json.loads(SUMMARY.read_text())
    missing["artifacts"].pop()
    with pytest.raises(ValidationError, match="artifact"):
        _validated_summary(missing)

    changed = json.loads(SUMMARY.read_text())
    changed["artifacts"][0]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="independently locked"):
        _validated_summary(changed)


def test_b172_exact_inputs_replay_byte_for_byte(tmp_path: Path) -> None:
    prepare_inputs(RHO16, B170_CERTIFICATE, tmp_path)
    for name in (
        "b172-exact-input.json",
        "b172-fixed-center.txt",
        "b172-fixed-directions.txt",
        "b172-fixed-scalars.txt",
    ):
        assert (tmp_path / name).read_bytes() == (EVIDENCE / name).read_bytes()


def test_b172_certificate_reconstructs_from_hash_locked_sources() -> None:
    frozen = _certificate()
    replay = build_b172_exact_low_block_certificate(
        ROOT,
        RHO16,
        B168_GENERATOR,
        B170_CERTIFICATE,
        CPP_VERIFIER,
        INPUT,
        CENTER,
        DIRECTIONS,
        SCALARS,
        SCAN,
    )
    assert replay.model_dump() == frozen.model_dump()


def test_b172_exact_tail_head_and_final_gates_close() -> None:
    certificate = _certificate()
    assert certificate.tail.tail_a1_upper.as_fraction() < (
        certificate.tail.stretching_lower.as_fraction() / 500
    )
    assert certificate.tail.hessian_tail_upper.as_fraction() == TAIL_OPERATOR_BOUND
    assert certificate.cholesky.fixed_coordinates == FIXED_COORDINATES
    total_error = Fraction(
        certificate.cholesky.total_error_upper_units,
        certificate.cholesky.bound_scale,
    )
    assert total_error < ERROR_BUDGET
    assert certificate.coercivity.head_coercivity_lower.as_fraction() == HEAD_COERCIVITY
    assert certificate.coercivity.final_low_block_coercivity_lower.as_fraction() == FINAL_COERCIVITY
    assert FINAL_COERCIVITY == Fraction(19, 125) > Fraction(3, 20)


def test_b172_cpp_source_excludes_the_false_proof_routes() -> None:
    source = CPP_VERIFIER.read_text().lower()
    assert source.count("fft") == 1
    assert "cblas" not in source
    assert "lapack" not in source
    assert "input_error =" in source
    assert "cholesky_backward_bound" in source
    assert "stretching_second" in source
    assert "-4.0l" in source
    assert "4.0l" in source
    assert "-3.0l" in source


@pytest.mark.parametrize(
    ("mutate", "match"),
    (
        (
            lambda payload: payload["tail"]["tail_a1_upper"].update(
                payload["tail"]["stretching_lower"]
            ),
            "A1 tail gate",
        ),
        (
            lambda payload: payload["cholesky"].update({"velocity_cross_vorticity_sign": False}),
            "literal_error",
        ),
        (
            lambda payload: payload["cholesky"].update({"fixed_coordinates": [90, 0, 1745, 1744]}),
            "literal_error",
        ),
        (
            lambda payload: payload["cholesky"].update(
                {"total_error_upper_units": (payload["cholesky"]["bound_scale"] // 20)}
            ),
            "directed error sum|error budget",
        ),
        (
            lambda payload: payload["cholesky"].update({"quarter_shift_exact": False}),
            "literal_error",
        ),
        (
            lambda payload: payload["coercivity"]["final_low_block_coercivity_lower"].update(
                {"numerator": 3, "denominator": 20}
            ),
            "final low-block coercivity",
        ),
        (
            lambda payload: payload["truth"].update({"stationary_root_certified": True}),
            "literal_error",
        ),
        (
            lambda payload: payload["truth"].update({"clay_problem_solved": True}),
            "literal_error",
        ),
    ),
)
def test_b172_hostile_certificate_mutations_fail_validation(
    mutate: Callable[[JsonPayload], object],
    match: str,
) -> None:
    payload = copy.deepcopy(_payload())
    mutate(payload)
    with pytest.raises(ValidationError, match=match):
        B172ExactLowBlockCertificate.model_validate_json(json.dumps(payload))


def test_b172_nested_model_copy_cannot_bypass_revalidation() -> None:
    certificate = _certificate()
    bad_scan = certificate.cholesky.model_copy(update={"total_error_upper_units": 0})
    bypassed = certificate.model_copy(update={"cholesky": bad_scan})
    with pytest.raises(ValidationError, match="directed error sum"):
        B172ExactLowBlockCertificate.model_validate(bypassed)


def test_b172_release_verifier_replays_frozen_scan_when_explicitly_requested(
    tmp_path: Path,
) -> None:
    if os.environ.get("B172_FULL_REPLAY") != "1":
        pytest.skip("set B172_FULL_REPLAY=1 for the multi-minute full directed replay")
    executable = tmp_path / "b172-direct-low-block"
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
        check=True,
    )
    replay = subprocess.run(
        [str(executable), str(CENTER), str(DIRECTIONS), str(SCALARS), "32"],
        check=True,
        capture_output=True,
    )
    assert replay.stdout == SCAN.read_bytes()
    assert replay.stderr == b""
