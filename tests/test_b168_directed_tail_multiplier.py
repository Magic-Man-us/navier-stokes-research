from __future__ import annotations

import hashlib
import json
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, Strict, ValidationError, model_validator

from ns_persistence.certification.stationary_tail_multiplier import (
    COEFFICIENT_RADIUS_GATE,
    COEFFICIENT_SCALE,
    ROOT_SCALE,
    coefficient_statistics,
    load_binary64_dyadics,
    radial_support,
    rho12_raw_parameters,
    root24_table,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b168-directed-tail"
CANONICAL = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho16_parameters.json"

type ArtifactPath = str

StrictInt = Annotated[int, Strict()]
PositiveInt = Annotated[int, Strict(), Field(gt=0)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]

EXPECTED_SUMMARY_SHA256 = "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e"
EXPECTED_ARTIFACT_SHA256: dict[ArtifactPath, Sha256Digest] = {
    "src/ns_persistence/certification/stationary_tail_multiplier.py": (
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815"
    ),
    "research/b168-directed-tail-multiplier.md": (
        "c8d926ca48d6a0e05a0772a0103103e725cd6d994b602e3c171855379d368868"
    ),
    "research/runs/b168-directed-tail/README.md": (
        "fcf55d67e80aeb37da440270eba0fe8bd79ba9717f846779a09d7fa85814392e"
    ),
    "research/runs/b168-directed-tail/b168-direct-scan.cpp": (
        "01fd71f28cbae633e5d389e1289957c30f8c76a5df859e71f035c38119306353"
    ),
    "research/runs/b168-directed-tail/b168-directed-input.json": (
        "a28dbb06cc237e3c0486f6a01626a6259c1cd473e65b04851992ce029e6e0c28"
    ),
    "research/runs/b168-directed-tail/b168-rho12-fixed-coefficients.txt": (
        "8c6432c7f65742ea7688e19c1f098dc4b641e30566a79609280e076bb73f243c"
    ),
    "research/runs/b168-directed-tail/b168-root24-table.txt": (
        "cfe1c7baaaa36814b107a9ebe5e2c37341cf3288c28d06b04f53d6b8d83611a5"
    ),
    "research/runs/b168-directed-tail/b168-directed-grid-scan.json": (
        "72c9d1d6698d467c03578c30310685e4a1a384c0fcad72e5433c294ef7fae280"
    ),
    "research/runs/b168-directed-tail/b168-resource-measurements.json": (
        "61bf0eb246a10991680b4fe5c23fc25efb042bbf627ca847bb555322530d393a"
    ),
    "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json": (
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7"
    ),
    "research/runs/b168-directed-tail/b168-environment.json": (
        "a40c9365782e977cb3e1e9a38e93aff6ea9a3242f0b9baeefa68cbe3165f6764"
    ),
}


class StrictEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class RationalIntervalEvidence(StrictEvidence):
    lower_numerator: StrictInt
    lower_denominator: PositiveInt
    upper_numerator: StrictInt
    upper_denominator: PositiveInt

    @model_validator(mode="after")
    def encloses_a_nonempty_interval(self: Self) -> Self:
        if Fraction(self.lower_numerator, self.lower_denominator) > Fraction(
            self.upper_numerator, self.upper_denominator
        ):
            raise ValueError("the rational interval is reversed")
        return self


class DirectedInput(StrictEvidence):
    schema_version: Literal["b168-directed-input-v1"]
    source_path: Literal["research/runs/b166-radial-newton/b166_rho16_parameters.json"]
    source_sha256: Sha256Digest
    source_binary64_dyadic_sha256: Sha256Digest
    rho12_raw_dyadic_sha256: Sha256Digest
    support_sha256: Sha256Digest
    rho16_representatives: Literal[8535]
    rho12_representatives: Literal[3561]
    rho12_real_coordinates: Literal[14244]
    normalization_interval: RationalIntervalEvidence
    pi_interval: RationalIntervalEvidence
    volume_inverse_sqrt_interval: RationalIntervalEvidence
    transverse_basis_formula: Literal[
        "b1=cross(e_r,k)/sqrt(|k|^2-k_r^2);b2=(e_r|k|^2-k*k_r)/sqrt(|k|^2(|k|^2-k_r^2))"
    ]
    coefficient_scale: Literal[4722366482869645213696]
    root_scale: Literal[72057594037927936]
    root_order: Literal[24]
    maximum_root_width_units: PositiveInt
    coefficient_table_sha256: Sha256Digest
    root_table_sha256: Sha256Digest
    maximum_fixed_radius_units: Literal[1]
    maximum_fixed_radius_numerator: Literal[1]
    maximum_fixed_radius_denominator: Literal[4722366482869645213696]
    maximum_fixed_endpoint_units: PositiveInt
    a2_upper_numerator: PositiveInt
    a2_upper_denominator: Literal[4722366482869645213696]


class GridScan(StrictEvidence):
    schema_version: Literal["b168-directed-grid-scan-v1"]
    method: Literal["direct_24_cubed_checked_integer_interval_accumulation"]
    grid_size: Literal[24]
    grid_points: Literal[13824]
    representatives: Literal[3561]
    coefficient_scale: Literal[4722366482869645213696]
    root_scale: Literal[72057594037927936]
    norm_output_scale: Literal[18014398509481984]
    gradient_squared_upper_numerator: PositiveInt
    gradient_squared_upper_denominator: Literal[324518553658426726783156020576256]
    gradient_witness: tuple[StrictInt, StrictInt, StrictInt]
    gradient_gate_39_over_250: Literal[True]
    omega_squared_upper_numerator: PositiveInt
    omega_squared_upper_denominator: Literal[324518553658426726783156020576256]
    omega_witness: tuple[StrictInt, StrictInt, StrictInt]
    omega_gate_189_over_1000: Literal[True]
    interval_product_count: Literal[295363584]

    @model_validator(mode="after")
    def directed_caps_hold(self: Self) -> Self:
        gradient = Fraction(
            self.gradient_squared_upper_numerator,
            self.gradient_squared_upper_denominator,
        )
        omega = Fraction(
            self.omega_squared_upper_numerator,
            self.omega_squared_upper_denominator,
        )
        if gradient > Fraction(39, 250) ** 2:
            raise ValueError("the directed gradient cap failed")
        if omega > Fraction(189, 1000) ** 2:
            raise ValueError("the directed omega cap failed")
        return self


class Dimensions(StrictEvidence):
    rho16_representatives: Literal[8535]
    rho12_representatives: Literal[3561]
    rho12_real_coordinates: Literal[14244]
    grid_size: Literal[24]
    grid_points: Literal[13824]


class CoefficientEnclosure(StrictEvidence):
    binary64_values_parsed_as_exact_dyadics: Literal[True]
    rho12_support_and_order_exact: Literal[True]
    transverse_bases_rationally_enclosed: Literal[True]
    volume_inverse_sqrt_rationally_enclosed: Literal[True]
    fixed_scale: Literal[4722366482869645213696]
    maximum_radius_numerator: Literal[1]
    maximum_radius_denominator: Literal[4722366482869645213696]
    radius_gate_numerator: Literal[1]
    radius_gate_denominator: Literal[576460752303423488]
    radius_gate_proved: Literal[True]

    @model_validator(mode="after")
    def radius_is_inside_gate(self: Self) -> Self:
        radius = Fraction(self.maximum_radius_numerator, self.maximum_radius_denominator)
        gate = Fraction(self.radius_gate_numerator, self.radius_gate_denominator)
        if radius > gate:
            raise ValueError("the coefficient radius gate failed")
        return self


class RootTable(StrictEvidence):
    order: Literal[24]
    fixed_scale: Literal[72057594037927936]
    maximum_width_units: Literal[1361]
    terminal_recurrence_contains_one_zero: Literal[True]
    sha256: Sha256Digest


class DirectGridScan(StrictEvidence):
    direct_scan_no_fft: Literal[True]
    checked_integer_rational_accumulation: Literal[True]
    interval_product_count: Literal[295363584]
    gradient_squared_upper_numerator: PositiveInt
    gradient_squared_upper_denominator: PositiveInt
    gradient_witness: tuple[StrictInt, StrictInt, StrictInt]
    gradient_cap_numerator: Literal[39]
    gradient_cap_denominator: Literal[250]
    gradient_cap_proved: Literal[True]
    omega_squared_upper_numerator: PositiveInt
    omega_squared_upper_denominator: PositiveInt
    omega_witness: tuple[StrictInt, StrictInt, StrictInt]
    omega_cap_numerator: Literal[189]
    omega_cap_denominator: Literal[1000]
    omega_cap_proved: Literal[True]

    @model_validator(mode="after")
    def caps_reconstruct(self: Self) -> Self:
        gradient_squared = Fraction(
            self.gradient_squared_upper_numerator,
            self.gradient_squared_upper_denominator,
        )
        omega_squared = Fraction(
            self.omega_squared_upper_numerator,
            self.omega_squared_upper_denominator,
        )
        if (
            gradient_squared
            > Fraction(self.gradient_cap_numerator, self.gradient_cap_denominator) ** 2
        ):
            raise ValueError("the certificate gradient cap failed")
        if omega_squared > Fraction(self.omega_cap_numerator, self.omega_cap_denominator) ** 2:
            raise ValueError("the certificate omega cap failed")
        return self


class SecondDerivativeMajorant(StrictEvidence):
    upper_numerator: PositiveInt
    upper_denominator: PositiveInt
    cap_numerator: Literal[191]
    cap_denominator: Literal[250]
    cap_proved: Literal[True]

    @model_validator(mode="after")
    def cap_reconstructs(self: Self) -> Self:
        if Fraction(self.upper_numerator, self.upper_denominator) > Fraction(
            self.cap_numerator, self.cap_denominator
        ):
            raise ValueError("the a2 cap failed")
        return self


class Interpolation(StrictEvidence):
    nearest_grid_distance_formula: Literal["sqrt(3)*pi/24"]
    gradient_lipschitz_factor: Literal[3]
    sqrt_three_upper_numerator: Literal[1733]
    sqrt_three_upper_denominator: Literal[1000]
    pi_upper_numerator: Literal[355]
    pi_upper_denominator: Literal[113]
    sqrt_three_pi_upper_numerator: Literal[123043]
    sqrt_three_pi_upper_denominator: Literal[22600]
    allowance_numerator: Literal[23501213]
    allowance_denominator: Literal[45200000]
    exact_interpolation_bound_proved: Literal[True]

    @model_validator(mode="after")
    def exact_products_reconstruct(self: Self) -> Self:
        sqrt_three_pi = Fraction(
            self.sqrt_three_upper_numerator, self.sqrt_three_upper_denominator
        ) * Fraction(self.pi_upper_numerator, self.pi_upper_denominator)
        recorded = Fraction(
            self.sqrt_three_pi_upper_numerator,
            self.sqrt_three_pi_upper_denominator,
        )
        allowance = Fraction(3 * 191, 250 * 24) * recorded
        if sqrt_three_pi != recorded:
            raise ValueError("the sqrt(3)*pi product drifted")
        if allowance != Fraction(self.allowance_numerator, self.allowance_denominator):
            raise ValueError("the interpolation allowance drifted")
        if Fraction(3) >= Fraction(1733, 1000) ** 2:
            raise ValueError("the sqrt(3) bound is not outward")
        return self


class Multiplier(StrictEvidence):
    definition: Literal["M_F=sup_x(||grad(v12)(x)||_F+2||curl(v12)(x)||_2)"]
    upper_numerator: Literal[47638013]
    upper_denominator: Literal[45200000]
    target_numerator: Literal[53803]
    target_denominator: Literal[50000]
    strict_target_margin_numerator: Literal[999899]
    strict_target_margin_denominator: Literal[45200000]
    partial_exact_multiplier_theorem_proved: Literal[True]

    @model_validator(mode="after")
    def exact_sum_and_margin_reconstruct(self: Self) -> Self:
        upper = Fraction(self.upper_numerator, self.upper_denominator)
        expected = Fraction(39, 250) + 2 * Fraction(189, 1000) + Fraction(23501213, 45200000)
        target = Fraction(self.target_numerator, self.target_denominator)
        if upper != expected:
            raise ValueError("the multiplier upper drifted")
        if target - upper != Fraction(
            self.strict_target_margin_numerator,
            self.strict_target_margin_denominator,
        ):
            raise ValueError("the strict multiplier margin drifted")
        if not upper < target:
            raise ValueError("the multiplier target is not strict")
        return self


class TruthBoundary(StrictEvidence):
    d_s_e_tail_coercivity_certified: Literal[False]
    low_block_coercivity_certified: Literal[False]
    low_collar_cross_bound_certified: Literal[False]
    stationary_existence_certified: Literal[False]
    ward_multiplier_elimination_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["PARTIAL_EXACT_MULTIPLIER_ONLY"]


class MultiplierCertificate(StrictEvidence):
    schema_version: Literal["b168-directed-tail-multiplier-v1"]
    scope: Literal["exact_fixed_rho12_n24_multiplier_certificate_only"]
    dimensions: Dimensions
    coefficient_enclosure: CoefficientEnclosure
    root_table: RootTable
    direct_grid_scan: DirectGridScan
    second_derivative_majorant: SecondDerivativeMajorant
    interpolation: Interpolation
    multiplier: Multiplier
    truth_boundary: TruthBoundary


class ResourceMeasurements(StrictEvidence):
    schema_version: Literal["b168-directed-resource-measurements-v1"]
    host_observation_not_mathematical_premise: Literal[True]
    compiler: Literal["g++ 13.3.0"]
    release_flags: str
    release_wall_seconds: PositiveFloat
    release_maximum_rss_kib: PositiveInt
    debug_flags: str
    debug_wall_seconds: PositiveFloat
    debug_maximum_rss_kib: PositiveInt
    release_debug_output_identical: Literal[True]
    release_debug_output_sha256: Sha256Digest


class ArtifactRecord(StrictEvidence):
    path: ArtifactPath
    sha256: Sha256Digest


class EnvironmentEvidence(StrictEvidence):
    schema_version: Literal["b168-directed-environment-v1"]
    python: Literal["3.12.3"]
    platform: Literal["Linux-7.0.0-28-generic-x86_64-with-glibc2.39"]
    compiler: Literal["g++ 13.3.0"]
    packages: dict[str, str]
    supplied_pilots: tuple[ArtifactRecord, ArtifactRecord]
    source_files: tuple[ArtifactRecord, ArtifactRecord]
    canonical_source: ArtifactRecord


class SummaryEvidence(StrictEvidence):
    schema_version: Literal["b168-directed-tail-summary-v1"]
    scope: Literal["partial_exact_multiplier_component_only"]
    artifacts: tuple[ArtifactRecord, ...]
    multiplier_upper: Literal["47638013/45200000"]
    strict_target: Literal["53803/50000"]
    proof_boundary: TruthBoundary


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(name: str) -> str:
    return (EVIDENCE / name).read_text()


def _compact_rational_digest(values: tuple[Fraction, ...]) -> str:
    payload = [[value.numerator, value.denominator] for value in values]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def _support_digest() -> str:
    return hashlib.sha256(
        json.dumps(radial_support(12), separators=(",", ":")).encode()
    ).hexdigest()


def _parse_coefficient_table() -> tuple[
    int,
    tuple[tuple[tuple[int, int, int], tuple[tuple[int, int], ...]], ...],
]:
    lines = (EVIDENCE / "b168-rho12-fixed-coefficients.txt").read_text().splitlines()
    scale, count = map(int, lines[0].split())
    rows = []
    for line in lines[1:]:
        values = tuple(map(int, line.split()))
        mode = (values[0], values[1], values[2])
        intervals = tuple((values[index], values[index + 1]) for index in range(3, 15, 2))
        rows.append((mode, intervals))
    assert len(rows) == count
    return scale, tuple(rows)


def test_b168_all_evidence_is_strict_and_independently_hash_locked() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b168-summary.json"), strict=True)
    assert _sha256(EVIDENCE / "b168-summary.json") == EXPECTED_SUMMARY_SHA256
    assert {row.path: row.sha256 for row in summary.artifacts} == EXPECTED_ARTIFACT_SHA256
    for path, digest in EXPECTED_ARTIFACT_SHA256.items():
        assert _sha256(ROOT / path) == digest

    DirectedInput.model_validate_json(_read("b168-directed-input.json"), strict=True)
    GridScan.model_validate_json(_read("b168-directed-grid-scan.json"), strict=True)
    MultiplierCertificate.model_validate_json(
        _read("b168-directed-tail-multiplier.json"), strict=True
    )
    ResourceMeasurements.model_validate_json(_read("b168-resource-measurements.json"), strict=True)
    environment = EnvironmentEvidence.model_validate_json(
        _read("b168-environment.json"), strict=True
    )
    assert environment.packages == {
        "numpy": "2.4.3",
        "pydantic": "2.12.5",
        "pydantic-core": "2.41.5",
    }


def test_b168_source_dyadics_support_coefficients_roots_and_a2_reconstruct_exactly() -> None:
    evidence = DirectedInput.model_validate_json(_read("b168-directed-input.json"), strict=True)
    source = load_binary64_dyadics(CANONICAL)
    raw_rho12 = rho12_raw_parameters(source)
    assert _sha256(CANONICAL) == evidence.source_sha256
    assert _compact_rational_digest(source) == evidence.source_binary64_dyadic_sha256
    assert _compact_rational_digest(raw_rho12) == evidence.rho12_raw_dyadic_sha256
    assert _support_digest() == evidence.support_sha256
    assert len(radial_support(12)) == 3561
    assert len(raw_rho12) == 14244

    coefficient_scale, coefficient_rows = _parse_coefficient_table()
    assert coefficient_scale == COEFFICIENT_SCALE
    typed_rows = tuple(
        (
            mode,
            (
                intervals[0],
                intervals[1],
                intervals[2],
                intervals[3],
                intervals[4],
                intervals[5],
            ),
        )
        for mode, intervals in coefficient_rows
    )
    statistics = coefficient_statistics(typed_rows)
    assert statistics["maximum_fixed_radius_units"] == 1
    assert Fraction(1, COEFFICIENT_SCALE) <= COEFFICIENT_RADIUS_GATE
    assert statistics["a2_upper_numerator"] == evidence.a2_upper_numerator
    assert Fraction(evidence.a2_upper_numerator, evidence.a2_upper_denominator) <= Fraction(
        191, 250
    )

    expected_roots = root24_table()
    root_lines = (EVIDENCE / "b168-root24-table.txt").read_text().splitlines()
    assert root_lines[0] == f"{ROOT_SCALE} 24"
    assert tuple(tuple(map(int, line.split())) for line in root_lines[1:]) == tuple(
        (*cosine, *sine) for cosine, sine in expected_roots
    )
    assert _sha256(EVIDENCE / "b168-root24-table.txt") == evidence.root_table_sha256


def test_b168_scan_and_exact_interpolation_close_the_multiplier_gate() -> None:
    scan = GridScan.model_validate_json(_read("b168-directed-grid-scan.json"), strict=True)
    certificate = MultiplierCertificate.model_validate_json(
        _read("b168-directed-tail-multiplier.json"), strict=True
    )
    assert scan.gradient_squared_upper_numerator == (
        certificate.direct_grid_scan.gradient_squared_upper_numerator
    )
    assert scan.omega_squared_upper_numerator == (
        certificate.direct_grid_scan.omega_squared_upper_numerator
    )
    assert certificate.root_table.sha256 == _sha256(EVIDENCE / "b168-root24-table.txt")
    assert Fraction(355, 113) ** 2 * 3 < Fraction(123043, 22600) ** 2
    assert Fraction(47638013, 45200000) < Fraction(53803, 50000)
    source_text = (EVIDENCE / "b168-direct-scan.cpp").read_text().lower()
    assert "fft" not in source_text
    assert "__builtin_mul_overflow" in source_text
    assert "__builtin_add_overflow" in source_text


def test_b168_release_replay_matches_the_frozen_direct_scan(tmp_path: Path) -> None:
    executable = tmp_path / "b168-direct-scan"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-DNDEBUG",
            "-Wall",
            "-Wextra",
            "-Wconversion",
            "-Werror",
            str(EVIDENCE / "b168-direct-scan.cpp"),
            "-o",
            str(executable),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    replay = subprocess.run(
        [
            str(executable),
            str(EVIDENCE / "b168-rho12-fixed-coefficients.txt"),
            str(EVIDENCE / "b168-root24-table.txt"),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert replay.stdout == _read("b168-directed-grid-scan.json")
    assert hashlib.sha256(replay.stdout.encode()).hexdigest() == (
        "72c9d1d6698d467c03578c30310685e4a1a384c0fcad72e5433c294ef7fae280"
    )


@pytest.mark.parametrize(
    ("path", "value", "message"),
    (
        (("coefficient_enclosure", "radius_gate_proved"), False, "literal_error"),
        (("direct_grid_scan", "gradient_cap_proved"), False, "literal_error"),
        (
            ("direct_grid_scan", "gradient_squared_upper_numerator"),
            10**40,
            "certificate gradient cap failed",
        ),
        (("second_derivative_majorant", "upper_numerator"), 10**30, "a2 cap failed"),
        (("interpolation", "allowance_numerator"), 23501212, "literal_error"),
        (("multiplier", "strict_target_margin_numerator"), 999898, "literal_error"),
        (("truth_boundary", "stationary_existence_certified"), True, "literal_error"),
        (("truth_boundary", "nse_regularity_proved"), True, "literal_error"),
        (("truth_boundary", "clay_problem_solved"), True, "literal_error"),
    ),
)
def test_b168_certificate_mutations_are_rejected(
    path: tuple[str, str], value: object, message: str
) -> None:
    payload: dict[str, object] = json.loads(_read("b168-directed-tail-multiplier.json"))
    section = payload[path[0]]
    assert isinstance(section, dict)
    section[path[1]] = value
    with pytest.raises(ValidationError, match=message):
        MultiplierCertificate.model_validate_json(json.dumps(payload), strict=True)


def test_b168_unknown_fields_and_forged_scan_gates_are_rejected() -> None:
    certificate: dict[str, object] = json.loads(_read("b168-directed-tail-multiplier.json"))
    certificate["stationary_theorem"] = True
    with pytest.raises(ValidationError, match="extra_forbidden"):
        MultiplierCertificate.model_validate_json(json.dumps(certificate), strict=True)

    scan: dict[str, object] = json.loads(_read("b168-directed-grid-scan.json"))
    scan["gradient_squared_upper_numerator"] = 10**40
    with pytest.raises(ValidationError, match="directed gradient cap failed"):
        GridScan.model_validate_json(json.dumps(scan), strict=True)
