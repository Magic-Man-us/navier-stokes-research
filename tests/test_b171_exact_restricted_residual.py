from __future__ import annotations

import copy
import gzip
import hashlib
import json
import subprocess
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any, Literal

import pytest
from pydantic import BaseModel, ConfigDict, ValidationError

import ns_persistence.certification.stationary_restricted_residual as b171

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b171-exact-restricted-residual"
SOURCE = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho32_parameters.json"
CERTIFICATE = EVIDENCE / "b171-exact-restricted-residual-certificate.json"
DRIVER = EVIDENCE / "b171-direct-restricted-residual.cpp"
ENVIRONMENT = EVIDENCE / "b171-environment.json"
SUMMARY = EVIDENCE / "b171-summary.json"

EXPECTED_SUMMARY_SHA256 = "87a1c7068b7ae5a8b994e489cb8fc03d033831d18b57dc3e609e3698a85ad669"
EXPECTED_ARTIFACT_HASHES = {
    "proofs/b171-exact-restricted-residual.md": (
        "7ed2fa02cd41630474f49ef5daf806302c57f05bb27be04f813399856b2a607f"
    ),
    "research/runs/b171-exact-restricted-residual/README.md": (
        "fa7e53109d039c8caf0b669fc3c6771b9775ef122427e76bf3b14f212e234256"
    ),
    "research/runs/b171-exact-restricted-residual/b171-direct-restricted-residual.cpp": (
        "70f78febd324db7312cfcfaa814c444f03ab9059a00e131d2563e73065dcb1cc"
    ),
    "research/runs/b171-exact-restricted-residual/b171-environment.json": (
        "5bce2fdb96ce49e01094ce50132d33a97790cfd654d93d05120869b7badfc2d0"
    ),
    (
        "research/runs/b171-exact-restricted-residual/"
        "b171-exact-restricted-residual-certificate.json"
    ): "621827cbc393ffaf1e08d642a791236ce074e29560fd22457a5c6a8afd0f1391",
    "research/runs/b171-exact-restricted-residual/b171-p96-input.txt.gz": (
        "af326191ff0bea349e08607f65b252d9695da3a0a39412932abc00e84fef040c"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p96-derivatives.txt.gz": (
        "292a809cc4c0cef1d8eb49d0364d1925ac174a16da58ac0ce3ccf544b0092c9f"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p96-scan.json": (
        "bb25b947674d4c48cee41df50d1309f64801a9bf4c4dfdf7422a2d991bdd2e37"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p112-input.txt.gz": (
        "f7e5ff238b3e4eb9d6e01a46b6b3276e5f14ede425809bb5dbcaa24c4f36091d"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p112-derivatives.txt.gz": (
        "f424644cd60fa8bfd7a4ba16ee1adba49885fdf2c3674ed64bb451a20c5eb75d"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p112-scan.json": (
        "cc3f0b986df516b09c079710523b7771ac9fb89a429d4f76a11f74ec187fc7fa"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p128-input.txt.gz": (
        "975f6ff55abf93f028381bbdbe74eb0fcaab13ffbe32cdb4f5039fb6e5ec8d85"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p128-derivatives.txt.gz": (
        "3702ba4a2d9f57ffc09d9cb8655b9eded113a7231669fc1c4a3f2b9be97ef281"
    ),
    "research/runs/b171-exact-restricted-residual/b171-p128-scan.json": (
        "f0a9d02039aa9be0fba87d8c402996cbea9efc9e1b87606832eed46c70c60aa0"
    ),
    "src/ns_persistence/certification/stationary_restricted_residual.py": (
        "9141e44a228c8ac8aaae3b3195813fda4d3925d958ba8962aa57ce0d2ca552bb"
    ),
}

type JsonPayload = dict[str, Any]
type Gaussian = tuple[Fraction, Fraction]
type GaussianVector = tuple[Gaussian, Gaussian, Gaussian]
type IntegerVector = tuple[int, int, int]


class EnvironmentEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b171-environment-v1"]
    compiler: Literal["g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"]
    compiler_flags: str
    cpu: Literal["AMD Ryzen 9 9950X 16-Core Processor"]
    hardware_threads: Literal[32]
    kernel: Literal["Linux 7.0.0-28-generic x86_64 GNU/Linux"]
    libgomp_sha256: Literal["135f3c8f006d2fe5e68e51281c7974cb991a03de3bfb3593d68d174dfcf854d1"]
    libquadmath_sha256: Literal["353d31394be238ed265989ac09741a2892c14ddabfac0b30f3f26a237a8bd5d2"]
    numpy: Literal["2.4.3"]
    openmp_threads: Literal[32]
    pydantic: Literal["2.12.5"]
    python: Literal["CPython 3.14.3"]
    rounding_model: Literal["IEEE binary128 round-to-nearest, unit roundoff 2^-113, no fast-math"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _gzip_payload_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with gzip.open(path, "rb") as stream:
        while chunk := stream.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def _certificate() -> b171.B171ExactRestrictedResidualCertificate:
    return b171.B171ExactRestrictedResidualCertificate.model_validate_json(CERTIFICATE.read_text())


def _payload() -> JsonPayload:
    raw = json.loads(CERTIFICATE.read_text())
    if not isinstance(raw, dict):
        raise TypeError("the B171 certificate must be a JSON object")
    return raw


def _unpack(precision: int, kind: str, destination: Path) -> None:
    source = EVIDENCE / f"b171-p{precision}-{kind}.txt.gz"
    with gzip.open(source, "rb") as compressed:
        destination.write_bytes(compressed.read())


def test_b171_artifact_set_and_hashes_are_independently_locked() -> None:
    expected_evidence_names = {
        "README.md",
        "b171-direct-restricted-residual.cpp",
        "b171-environment.json",
        "b171-exact-restricted-residual-certificate.json",
        "b171-p96-input.txt.gz",
        "b171-p96-derivatives.txt.gz",
        "b171-p96-scan.json",
        "b171-p112-input.txt.gz",
        "b171-p112-derivatives.txt.gz",
        "b171-p112-scan.json",
        "b171-p128-input.txt.gz",
        "b171-p128-derivatives.txt.gz",
        "b171-p128-scan.json",
        "b171-summary.json",
    }
    assert {path.name for path in EVIDENCE.iterdir() if path.is_file()} == expected_evidence_names
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_sha256
    summary = json.loads(SUMMARY.read_text())
    assert summary["artifacts"] == EXPECTED_ARTIFACT_HASHES


def test_b171_environment_and_compressed_payloads_are_source_closed() -> None:
    EnvironmentEvidence.model_validate_json(ENVIRONMENT.read_text())
    certificate = _certificate()
    assert _sha256(SOURCE) == b171.EXPECTED_RHO32_SHA256
    for scan in certificate.scans:
        precision = scan.precision_bits
        assert (
            _gzip_payload_sha256(EVIDENCE / f"b171-p{precision}-input.txt.gz")
            == scan.input_table_sha256
        )
        assert (
            _gzip_payload_sha256(EVIDENCE / f"b171-p{precision}-derivatives.txt.gz")
            == scan.derivative_table_sha256
        )


def test_b171_exact_source_census_invariants_and_semantic_slice_reconstruct() -> None:
    certificate = _certificate()
    values = b171.load_binary64_dyadics(SOURCE)
    assert len(values) == 4 * b171.CONTAINER_REPRESENTATIVES
    assert b171._quadratic_invariants(values) == (
        certificate.invariants.q_squared.as_fraction(),
        certificate.invariants.enstrophy_raw.as_fraction(),
        certificate.invariants.dissipation_raw.as_fraction(),
    )
    container = b171.radial_support(b171.CONTAINER_RADIUS)
    reconstructed_indices = tuple(
        4 * container.index(mode) + component for mode, component in b171.FIXED_ROWS
    )
    assert reconstructed_indices == b171.FIXED_CONTAINER_INDICES
    closure = b171.pair_closure()
    assert len(closure) == b171.CLOSURE_REPRESENTATIVES
    assert 4 * len(closure) == b171.REAL_RESIDUAL_COORDINATES
    assert 4 * len(closure) - len(b171.FIXED_ROWS) == b171.RESTRICTED_RESIDUAL_COORDINATES
    assert 4 * (len(container) - len(closure)) == b171.CONTAINER_ZERO_COORDINATES_OUTSIDE_CLOSURE
    assert b171.CANDIDATE_ORDERED_PAIRS == b171.SOURCE_SIGNED_MODES**2
    assert b171.ACCEPTED_ORDERED_PAIRS == b171.CANDIDATE_ORDERED_PAIRS - b171.SOURCE_SIGNED_MODES


def test_b171_frozen_certificate_clears_target_and_nests_every_coordinate() -> None:
    certificate = _certificate()
    assert tuple(row.precision_bits for row in certificate.precision) == (96, 112, 128)
    assert all(
        row.restricted_x_star.upper.as_fraction() < b171.PREFERRED_DELTA
        for row in certificate.precision
    )
    assert certificate.nesting.all_real_coordinates_checked == 266_424
    assert certificate.nesting.p112_derivatives_nested_in_p96 is True
    assert certificate.nesting.p128_derivatives_nested_in_p112 is True
    assert certificate.nesting.p112_residual_nested_in_p96 is True
    assert certificate.nesting.p128_residual_nested_in_p112 is True
    assert certificate.truth.exact_finite_restricted_residual_certified is True
    assert certificate.truth.stationary_root_certified is False
    assert certificate.truth.nse_regularity_proved is False
    assert certificate.truth.clay_problem_solved is False


def test_b171_p128_exact_fraction_assembly_replays(tmp_path: Path) -> None:
    input_table = tmp_path / "p128-input.txt"
    derivatives = tmp_path / "p128-derivatives.txt"
    _unpack(128, "input", input_table)
    _unpack(128, "derivatives", derivatives)
    certificate = _certificate()
    scan = certificate.scans[2]
    values = b171.load_binary64_dyadics(SOURCE)
    replay, _ = b171._precision_ledger(values, scan, input_table, derivatives)
    assert replay.model_dump() == certificate.precision[2].model_dump()


def test_b171_p128_direct_driver_fresh_replay_matches_midpoint_bytes(tmp_path: Path) -> None:
    input_table = tmp_path / "p128-input.txt"
    expected_derivatives = tmp_path / "expected-derivatives.txt"
    replay_derivatives = tmp_path / "replay-derivatives.txt"
    raw_scan = tmp_path / "raw-scan.json"
    replay_scan = tmp_path / "scan.json"
    executable = tmp_path / "b171-direct"
    _unpack(128, "input", input_table)
    _unpack(128, "derivatives", expected_derivatives)
    subprocess.run(
        [
            "g++",
            "-std=gnu++20",
            "-O3",
            "-DNDEBUG",
            "-fopenmp",
            "-Wall",
            "-Wextra",
            "-Wconversion",
            "-Werror",
            str(DRIVER),
            "-lquadmath",
            "-o",
            str(executable),
        ],
        check=True,
    )
    with raw_scan.open("wb") as output:
        subprocess.run(
            [str(executable), str(input_table), str(replay_derivatives)],
            check=True,
            stdout=output,
        )
    assert replay_derivatives.read_bytes() == expected_derivatives.read_bytes()
    replay = b171.finalize_scan(raw_scan, input_table, replay_derivatives, replay_scan)
    frozen = _certificate().scans[2]
    assert replay.model_dump(exclude={"wall_seconds"}) == frozen.model_dump(
        exclude={"wall_seconds"}
    )


def _gadd(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gsub(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] - right[0], left[1] - right[1]


def _gmul(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gscale(value: Gaussian, factor: int) -> Gaussian:
    return value[0] * factor, value[1] * factor


def _g_i(value: Gaussian) -> Gaussian:
    return -value[1], value[0]


def _dot(left: GaussianVector, right: GaussianVector) -> Gaussian:
    result = Fraction(0), Fraction(0)
    for left_value, right_value in zip(left, right, strict=True):
        result = _gadd(result, _gmul(left_value, right_value))
    return result


def _dot_integer(left: GaussianVector, right: IntegerVector) -> Gaussian:
    result = Fraction(0), Fraction(0)
    for value, factor in zip(left, right, strict=True):
        result = _gadd(result, _gscale(value, factor))
    return result


def _cross(left: GaussianVector, right: GaussianVector) -> GaussianVector:
    return (
        _gsub(_gmul(left[1], right[2]), _gmul(left[2], right[1])),
        _gsub(_gmul(left[2], right[0]), _gmul(left[0], right[2])),
        _gsub(_gmul(left[0], right[1]), _gmul(left[1], right[0])),
    )


def _cross_integer(left: IntegerVector, right: GaussianVector) -> GaussianVector:
    gaussian_left = tuple((Fraction(value), Fraction(0)) for value in left)
    return _cross(gaussian_left, right)  # type: ignore[arg-type]


def _vadd(left: GaussianVector, right: GaussianVector) -> GaussianVector:
    return tuple(_gadd(x, y) for x, y in zip(left, right, strict=True))  # type: ignore[return-value]


def _vscale(vector: GaussianVector, factor: int) -> GaussianVector:
    return tuple(_gscale(value, factor) for value in vector)  # type: ignore[return-value]


def test_b171_reduced_pair_identity_matches_direct_adjoint_exactly() -> None:
    p = (1, 2, 0)
    ell = (0, 1, 2)
    mode: IntegerVector = p[0] + ell[0], p[1] + ell[1], p[2] + ell[2]
    c_p: GaussianVector = (
        (Fraction(2), Fraction(1)),
        (Fraction(-1), Fraction(-1, 2)),
        (Fraction(3), Fraction(-2)),
    )
    c_l: GaussianVector = (
        (Fraction(1), Fraction(1)),
        (Fraction(2), Fraction(-4)),
        (Fraction(-1), Fraction(2)),
    )
    assert _dot_integer(c_p, p) == (Fraction(0), Fraction(0))
    assert _dot_integer(c_l, ell) == (Fraction(0), Fraction(0))
    p2 = sum(value * value for value in p)
    l2 = sum(value * value for value in ell)
    m2 = sum(value * value for value in mode)
    cross_p = _cross_integer(p, c_p)
    cross_l = _cross_integer(ell, c_l)
    omega_p: GaussianVector = _g_i(cross_p[0]), _g_i(cross_p[1]), _g_i(cross_p[2])
    omega_l: GaussianVector = _g_i(cross_l[0]), _g_i(cross_l[1]), _g_i(cross_l[2])
    z_p = _vscale(c_p, p2)
    z_l = _vscale(c_l, l2)
    direct = _vadd(
        _vadd(_vscale(_cross(c_p, omega_l), m2), _cross(omega_p, z_l)),
        (
            _g_i(_cross_integer(mode, _cross(z_p, c_l))[0]),
            _g_i(_cross_integer(mode, _cross(z_p, c_l))[1]),
            _g_i(_cross_integer(mode, _cross(z_p, c_l))[2]),
        ),
    )
    a = _dot(c_p, c_l)
    b = _dot_integer(c_p, ell)
    d = _dot_integer(c_l, p)
    reduced_rows = []
    for component in range(3):
        first = _gscale(a, m2 * ell[component] - l2 * p[component])
        second = _gscale(_gmul(c_p[component], d), l2 + p2)
        third = _gscale(_gmul(c_l[component], b), m2 + p2)
        reduced_rows.append(_g_i(_gsub(_gadd(first, second), third)))
    assert direct == tuple(reduced_rows)


@pytest.mark.parametrize(
    "mutate",
    (
        lambda payload: payload["formula"].update(
            {"raw_gradient": "G_i=4*T_i/T-6*|m|^2*q_i/E-6*|m|^4*q_i/A"}
        ),
        lambda payload: payload["formula"].update({"fixed_container_indices": [0, 90, 1745, 1744]}),
        lambda payload: payload["formula"].update(
            {"direct_covector": "F_m with omega_cross_z sign reversed"}
        ),
        lambda payload: payload["scans"][2].update({"velocity_cross_vorticity_sign": False}),
        lambda payload: payload["scans"][2].update({"adjoint_omega_cross_z_sign": False}),
        lambda payload: payload["scans"][2].update({"adjoint_curl_z_cross_v_sign": False}),
        lambda payload: payload["scans"][2].update({"hermitian_coordinate_factor": 4}),
        lambda payload: payload["scans"][2].update({"extra_hermitian_factor_applied": True}),
        lambda payload: payload["source"].update(
            {"source_numbers_interpreted_as_binary64_dyadics": False}
        ),
        lambda payload: payload["source"].update({"strict_source_support": "|k|<=16"}),
        lambda payload: payload["source"].update({"no_fft_proof_input": False}),
        lambda payload: payload["precision"][2].update({"preferred_target_proved": False}),
        lambda payload: payload["truth"].update({"stationary_root_certified": True}),
        lambda payload: payload["truth"].update({"clay_problem_solved": True}),
    ),
)
def test_b171_hostile_mutations_are_rejected(
    mutate: Callable[[JsonPayload], object],
) -> None:
    payload = copy.deepcopy(_payload())
    mutate(payload)
    with pytest.raises(ValidationError):
        b171.B171ExactRestrictedResidualCertificate.model_validate(payload)


def test_b171_strict_schema_rejects_extra_fields_and_nested_model_copy() -> None:
    payload = _payload()
    payload["unexpected"] = True
    with pytest.raises(ValidationError, match="extra_forbidden"):
        b171.B171ExactRestrictedResidualCertificate.model_validate(payload)
    certificate = _certificate()
    bad_truth = certificate.truth.model_copy(update={"stationary_root_certified": True})
    bypassed = certificate.model_copy(update={"truth": bad_truth})
    with pytest.raises(ValidationError):
        b171.B171ExactRestrictedResidualCertificate.model_validate(bypassed)
