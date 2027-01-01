from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from functools import cache
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_center_bridge import (
    B170CanonicalCenterBridgeCertificate,
)
from ns_persistence.certification.stationary_tail_multiplier import (
    COEFFICIENT_SCALE,
    FixedCoefficient,
    Mode,
    RationalInterval,
    _coefficient_rows,
    _transverse_basis,
    fixed_interval,
    load_binary64_dyadics,
    machin_pi_bounds,
    multiply,
    radial_support,
    rho12_raw_parameters,
    scale_interval,
    sqrt_interval,
)

type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
type FixedInterval = tuple[int, int]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]
ExactRationalPair = tuple[SignedInteger, PositiveInteger]

RADIUS = 12
HEAD_RADIUS = 6
FIXED_SCALE: Literal[4503599627370496] = 4_503_599_627_370_496
BOUND_SCALE: Literal[1152921504606846976] = 1_152_921_504_606_846_976
FIXED_COORDINATES: tuple[Literal[0], Literal[90], Literal[1745], Literal[1744]] = (
    0,
    90,
    1745,
    1744,
)
RHO12_REPRESENTATIVES: Literal[3561] = 3561
HEAD_REPRESENTATIVES: Literal[447] = 447
RHO12_COORDINATES: Literal[14244] = 14244
FREE_COORDINATES: Literal[14240] = 14240
TAIL_GATE = Fraction(1, 500)
TAIL_OPERATOR_BOUND = Fraction(6, 125)
CHOLESKY_SHIFT = Fraction(1, 4)
ERROR_BUDGET = Fraction(1, 20)
HEAD_COERCIVITY = Fraction(1, 5)
FINAL_COERCIVITY = Fraction(19, 125)
PROMOTED_ARTIFACT_PATHS: tuple[ArtifactPath, ...] = (
    "src/ns_persistence/certification/stationary_low_block.py",
    "proofs/b172-exact-low-block-coercivity.md",
    "research/runs/b172-exact-low-block/README.md",
    "research/runs/b172-exact-low-block/b172-direct-low-block.cpp",
    "research/runs/b172-exact-low-block/b172-directed-cholesky.json",
    "research/runs/b172-exact-low-block/b172-environment.json",
    "research/runs/b172-exact-low-block/b172-exact-input.json",
    "research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json",
    "research/runs/b172-exact-low-block/b172-fixed-center.txt",
    "research/runs/b172-exact-low-block/b172-fixed-directions.txt",
    "research/runs/b172-exact-low-block/b172-fixed-scalars.txt",
    "research/runs/b172-exact-low-block/b172-resource-measurements.json",
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_canonical(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class SourceLedger(StrictCertificateModel):
    rho16_path: ArtifactPath
    rho16_sha256: Sha256Digest
    rho16_dyadic_sha256: Sha256Digest
    b168_generator_path: ArtifactPath
    b168_generator_sha256: Sha256Digest
    b170_certificate_path: ArtifactPath
    b170_certificate_sha256: Sha256Digest
    cpp_verifier_path: ArtifactPath
    cpp_verifier_sha256: Sha256Digest
    center_table_path: ArtifactPath
    center_table_sha256: Sha256Digest
    direction_table_path: ArtifactPath
    direction_table_sha256: Sha256Digest
    scalar_table_path: ArtifactPath
    scalar_table_sha256: Sha256Digest
    scan_path: ArtifactPath
    scan_sha256: Sha256Digest
    fixed_scale: Literal[4503599627370496]
    bound_scale: Literal[1152921504606846976]
    exact_binary64_dyadics: Literal[True]
    exact_algebraic_transverse_enclosures: Literal[True]
    exact_volume_enclosure: Literal[True]


class TailLedger(StrictCertificateModel):
    split: Literal["head=|k|<6;tail=6<=|k|<12"]
    moment: Literal["A1(w)=sum_k |k| |w_hat(k)|"]
    tail_a1_upper: ExactRational
    stretching_lower: ExactRational
    a1_gate: ExactRational
    a1_strictly_below_s_over_500: Literal[True]
    hessian_tail_formula: Literal["||-4*D2S_tail/S||<=24*A1(tail)/S"]
    hessian_tail_upper: ExactRational

    @model_validator(mode="after")
    def exact_tail_gate_holds(self) -> Self:
        a1 = self.tail_a1_upper.as_fraction()
        stretching = self.stretching_lower.as_fraction()
        if self.a1_gate.as_fraction() != TAIL_GATE:
            raise ValueError("the A1 tail gate drifted")
        if not a1 < stretching * TAIL_GATE:
            raise ValueError("the exact A1 tail gate failed")
        if self.hessian_tail_upper.as_fraction() != TAIL_OPERATOR_BOUND:
            raise ValueError("the Hessian tail allowance drifted")
        return self


class DirectedCholeskyLedger(StrictCertificateModel):
    schema_version: Literal["b172-directed-cholesky-v1"]
    method: Literal["direct_interval_entries_then_source_owned_unblocked_cholesky"]
    no_fft: Literal[True]
    no_blas: Literal[True]
    long_double_mantissa_bits: Literal[64]
    binary64_radix: Literal[2]
    representatives: Literal[3561]
    head_representatives: Literal[447]
    ambient_coordinates: Literal[14244]
    fixed_coordinates: tuple[Literal[0], Literal[90], Literal[1745], Literal[1744]]
    free_coordinates: Literal[14240]
    threads: PositiveInteger
    coefficient_scale: Literal[4503599627370496]
    bound_scale: Literal[1152921504606846976]
    shift_numerator: Literal[1]
    shift_denominator: Literal[4]
    input_error_infinity_upper_units: NonnegativeInteger
    cholesky_backward_error_upper_units: NonnegativeInteger
    total_error_upper_units: NonnegativeInteger
    error_budget_numerator: Literal[1]
    error_budget_denominator: Literal[20]
    positive_pivots: Literal[True]
    minimum_diagonal_lower_units: PositiveInteger
    cholesky_theorem: Literal["|Delta|<=gamma_(n+1)*|L|*|L|^T;gamma_m=m*u/(1-m*u);u=2^-53"]
    full_low_rank_terms: Literal["+4*DS*DS/S^2-3*DE*DE/E^2-3*DD*DD/D^2"]
    head_hessian_formula: Literal[
        "A_head=-4*D2S_head/S+4*DS*DS/S^2-3*DE*DE/E^2-3*DD*DD/D^2+diag(6/D+3/(E|k|^2))"
    ]
    velocity_cross_vorticity_sign: Literal[True]
    hermitian_signed_modes_counted_once: Literal[True]
    input_error_interval_directed: Literal[True]
    backward_error_directed: Literal[True]
    quarter_shift_exact: Literal[True]
    head_coercivity_proved: Literal[True]

    @model_validator(mode="after")
    def directed_budget_closes(self) -> Self:
        if self.fixed_coordinates != FIXED_COORDINATES:
            raise ValueError("the fixed coordinate slice drifted")
        if self.total_error_upper_units != (
            self.input_error_infinity_upper_units + self.cholesky_backward_error_upper_units
        ):
            raise ValueError("the directed error sum does not reconstruct")
        if Fraction(self.total_error_upper_units, self.bound_scale) >= ERROR_BUDGET:
            raise ValueError("the shifted Cholesky error budget failed")
        return self


class CoercivityLedger(StrictCertificateModel):
    shifted_midpoint_lower: ExactRational
    error_budget: ExactRational
    head_coercivity_lower: ExactRational
    tail_operator_upper: ExactRational
    final_low_block_coercivity_lower: ExactRational
    requested_gate: ExactRational
    strict_gate_proved: Literal[True]

    @model_validator(mode="after")
    def exact_implication_holds(self) -> Self:
        if self.shifted_midpoint_lower.as_fraction() != CHOLESKY_SHIFT:
            raise ValueError("the Cholesky shift drifted")
        if self.error_budget.as_fraction() != ERROR_BUDGET:
            raise ValueError("the error budget drifted")
        if self.head_coercivity_lower.as_fraction() != HEAD_COERCIVITY:
            raise ValueError("the head coercivity lower bound drifted")
        if self.tail_operator_upper.as_fraction() != TAIL_OPERATOR_BOUND:
            raise ValueError("the tail operator bound drifted")
        if self.final_low_block_coercivity_lower.as_fraction() != FINAL_COERCIVITY:
            raise ValueError("the final low-block coercivity drifted")
        if self.requested_gate.as_fraction() != Fraction(3, 20):
            raise ValueError("the requested low-block gate drifted")
        if not FINAL_COERCIVITY > Fraction(3, 20):
            raise ValueError("the strict low-block gate failed")
        return self


class TruthBoundary(StrictCertificateModel):
    exact_low_block_coercivity_certified: Literal[True]
    exact_residual_certified: Literal[False]
    low_collar_cross_bound_certified: Literal[False]
    stationary_root_certified: Literal[False]
    local_maximality_certified: Literal[False]
    global_maximality_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_RHO12_FIXED_SLICE_LOW_BLOCK_ONLY"]


class B172ExactInput(StrictCertificateModel):
    b170_certificate_path: ArtifactPath
    b170_certificate_sha256: Sha256Digest
    bound_scale: Literal[1152921504606846976]
    center_table_sha256: Sha256Digest
    direction_table_sha256: Sha256Digest
    fixed_coordinates: tuple[Literal[0], Literal[90], Literal[1745], Literal[1744]]
    fixed_scale: Literal[4503599627370496]
    free_coordinates: Literal[14240]
    head_representatives: Literal[447]
    rho12_coordinates: Literal[14244]
    rho12_representatives: Literal[3561]
    rho16_dyadic_sha256: Sha256Digest
    rho16_path: ArtifactPath
    rho16_sha256: Sha256Digest
    scalar_table_sha256: Sha256Digest
    schema_version: Literal["b172-exact-input-v1"]
    stretching_lower: ExactRationalPair
    tail_a1_upper: ExactRationalPair
    tail_gate: tuple[Literal[1], Literal[500]]
    tail_operator_bound: tuple[Literal[6], Literal[125]]

    @model_validator(mode="after")
    def exact_tail_gate_holds(self) -> Self:
        tail_a1 = Fraction(*self.tail_a1_upper)
        stretching = Fraction(*self.stretching_lower)
        if not tail_a1 < stretching * TAIL_GATE:
            raise ValueError("the exact input A1 tail gate failed")
        return self


class B172HostEvidence(StrictCertificateModel):
    kernel: Literal["Linux 7.0.0-28-generic x86_64"]
    cpu: Literal["AMD Ryzen 9 9950X 16-Core Processor"]
    logical_cpus: Literal[32]
    memory_gibibytes: Literal[123]


class B172ToolchainEvidence(StrictCertificateModel):
    compiler: Literal["g++ (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"]
    python: Literal["3.14.3"]
    numpy: Literal["2.4.3"]
    pydantic: Literal["2.12.5"]
    glibc: Literal["2.39"]


class B172ArithmeticContract(StrictCertificateModel):
    double_bytes: Literal[8]
    binary64_radix: Literal[2]
    binary64_mantissa_bits: Literal[53]
    long_double_mantissa_bits: Literal[64]
    compiler_contraction_disabled: Literal[True]
    fast_math_disabled: Literal[True]
    verifier_checks_host_contract_at_startup: Literal[True]
    quarter_shift_asserted_exact: Literal[True]


class B172EnvironmentEvidence(StrictCertificateModel):
    schema_version: Literal["b172-environment-v1"]
    host: B172HostEvidence
    toolchain: B172ToolchainEvidence
    arithmetic_contract: B172ArithmeticContract
    release_compile: ArtifactPath
    ubsan_compile: ArtifactPath
    environment_is_provenance_not_a_mathematical_premise: Literal[True]


class B172ResourceMeasurements(StrictCertificateModel):
    schema_version: Literal["b172-resource-measurements-v1"]
    command: ArtifactPath
    wall_seconds: PositiveScalar
    user_seconds: PositiveScalar
    system_seconds: PositiveScalar
    cpu_percent: PositiveInteger
    maximum_resident_kibibytes: PositiveInteger
    ubsan_wall_seconds: PositiveScalar
    ubsan_user_seconds: PositiveScalar
    ubsan_system_seconds: PositiveScalar
    ubsan_cpu_percent: PositiveInteger
    ubsan_maximum_resident_kibibytes: PositiveInteger
    release_and_ubsan_stdout_byte_identical: Literal[True]
    quarter_shift_assertion_passed: Literal[True]
    threads: Literal[32]
    measurement_is_not_a_mathematical_premise: Literal[True]


class B172ArtifactRecord(StrictCertificateModel):
    path: ArtifactPath
    sha256: Sha256Digest


class B172EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b172-exact-low-block-summary-v1"]
    scope: Literal["exact_rho12_fixed_slice_low_block_only"]
    mathematical_sha256: Sha256Digest
    artifacts: Annotated[
        tuple[B172ArtifactRecord, ...],
        Field(min_length=len(PROMOTED_ARTIFACT_PATHS), max_length=len(PROMOTED_ARTIFACT_PATHS)),
    ]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B172 artifact set drifted")
        return self


class B172ExactLowBlockCertificate(StrictCertificateModel):
    schema_version: Literal["b172-exact-low-block-coercivity-v1"]
    source: SourceLedger
    tail: TailLedger
    cholesky: DirectedCholeskyLedger
    coercivity: CoercivityLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self) -> Self:
        expected = _mathematical_digest(
            self.source,
            self.tail,
            self.cholesky,
            self.coercivity,
            self.truth,
        )
        if self.mathematical_sha256 != expected:
            raise ValueError("the B172 mathematical digest does not reconstruct")
        return self


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rational_digest(values: tuple[Fraction, ...]) -> str:
    payload = [[value.numerator, value.denominator] for value in values]
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def _floor_rescale(value: int, old_scale: int, new_scale: int) -> int:
    return value * new_scale // old_scale


def _ceil_rescale(value: int, old_scale: int, new_scale: int) -> int:
    return -((-value * new_scale) // old_scale)


def _rescale_interval(value: FixedInterval, old_scale: int) -> FixedInterval:
    return (
        _floor_rescale(value[0], old_scale, FIXED_SCALE),
        _ceil_rescale(value[1], old_scale, FIXED_SCALE),
    )


def _write_center_table(path: Path, rows: tuple[tuple[Mode, FixedCoefficient], ...]) -> None:
    lines = [f"{FIXED_SCALE} {len(rows)}"]
    for mode, coefficient in rows:
        intervals = tuple(_rescale_interval(value, COEFFICIENT_SCALE) for value in coefficient)
        values = (*mode, *(endpoint for value in intervals for endpoint in value))
        lines.append(" ".join(str(value) for value in values))
    path.write_text("\n".join(lines) + "\n")


@cache
def _direction_common(squared_length: int) -> RationalInterval:
    pi = machin_pi_bounds()
    volume = ((2 * pi[0]) ** 3, (2 * pi[1]) ** 3)
    denominator = multiply(
        sqrt_interval((Fraction(2), Fraction(2))),
        sqrt_interval(volume),
    )
    return scale_interval(
        (1 / denominator[1], 1 / denominator[0]),
        Fraction(1, squared_length),
    )


def _direction_coefficient(mode: Mode, component: int) -> tuple[RationalInterval, ...]:
    first, second = _transverse_basis(mode)
    basis = (first, second)[component // 2]
    squared_length = sum(value * value for value in mode)
    common = _direction_common(squared_length)
    zero = (Fraction(0), Fraction(0))
    real = tuple(multiply(value, common) for value in basis) if component % 2 == 0 else (zero,) * 3
    imaginary = (
        (zero,) * 3 if component % 2 == 0 else tuple(multiply(value, common) for value in basis)
    )
    return tuple(value for pair in zip(real, imaginary, strict=True) for value in pair)


def _write_direction_table(path: Path, modes: tuple[Mode, ...]) -> None:
    lines = [f"{FIXED_SCALE} {4 * len(modes)}"]
    for mode_index, mode in enumerate(modes):
        for component in range(4):
            coefficient = _direction_coefficient(mode, component)
            fixed = tuple(fixed_interval(value, FIXED_SCALE) for value in coefficient)
            values = (4 * mode_index + component, *mode, *(x for value in fixed for x in value))
            lines.append(" ".join(str(value) for value in values))
    path.write_text("\n".join(lines) + "\n")


def _tail_a1_upper(rows: tuple[tuple[Mode, FixedCoefficient], ...]) -> Fraction:
    total = Fraction(0)
    for mode, coefficient in rows:
        squared_length = sum(value * value for value in mode)
        if squared_length < HEAD_RADIUS * HEAD_RADIUS:
            continue
        magnitude_squared = sum(max(abs(value[0]), abs(value[1])) ** 2 for value in coefficient)
        magnitude = sqrt_interval((Fraction(magnitude_squared, COEFFICIENT_SCALE**2),) * 2)[1]
        wave_number = sqrt_interval((Fraction(squared_length), Fraction(squared_length)))[1]
        total += 2 * wave_number * magnitude
    return total


def _fixed_enclosure(value: RationalInterval) -> FixedInterval:
    return fixed_interval(value, FIXED_SCALE)


def _write_scalar_table(
    path: Path,
    center: B170CanonicalCenterBridgeCertificate,
) -> None:
    pi = machin_pi_bounds()
    volume = ((2 * pi[0]) ** 3, (2 * pi[1]) ** 3)
    enstrophy = center.quadratic.enstrophy.as_fraction()
    dissipation = center.quadratic.dissipation.as_fraction()
    stretching = center.stretching.stretching.as_interval()
    rows = (
        ("volume", _fixed_enclosure(volume)),
        ("enstrophy", _fixed_enclosure((enstrophy, enstrophy))),
        ("dissipation", _fixed_enclosure((dissipation, dissipation))),
        ("stretching", _fixed_enclosure(stretching)),
    )
    lines = [f"{FIXED_SCALE} {len(rows)}"]
    lines.extend(f"{name} {value[0]} {value[1]}" for name, value in rows)
    path.write_text("\n".join(lines) + "\n")


def prepare_inputs(
    rho16_path: Path,
    b170_certificate_path: Path,
    output_directory: Path,
) -> None:
    output_directory.mkdir(parents=True, exist_ok=True)
    source = load_binary64_dyadics(rho16_path)
    raw_parameters = rho12_raw_parameters(source)
    modes = radial_support(RADIUS)
    rows = _coefficient_rows(raw_parameters)
    center = B170CanonicalCenterBridgeCertificate.model_validate_json(
        b170_certificate_path.read_text()
    )
    if center.source.rho16_sha256 != sha256(rho16_path):
        raise ValueError("the B170 center is not bound to the supplied rho16 source")
    center_path = output_directory / "b172-fixed-center.txt"
    direction_path = output_directory / "b172-fixed-directions.txt"
    scalar_path = output_directory / "b172-fixed-scalars.txt"
    _write_center_table(center_path, rows)
    _write_direction_table(direction_path, modes)
    _write_scalar_table(scalar_path, center)
    tail_a1 = _tail_a1_upper(rows)
    stretching_lower = center.stretching.stretching.lower.as_fraction()
    head_representatives = sum(
        sum(value * value for value in mode) < HEAD_RADIUS * HEAD_RADIUS for mode in modes
    )
    if len(modes) != RHO12_REPRESENTATIVES or head_representatives != HEAD_REPRESENTATIVES:
        raise ValueError("the rho12/head support census drifted")
    if not tail_a1 < stretching_lower * TAIL_GATE:
        raise ValueError("the exact rho12 half-radius A1 gate failed")
    payload = B172ExactInput(
        schema_version="b172-exact-input-v1",
        rho16_path=_relative(rho16_path, Path.cwd()),
        rho16_sha256=sha256(rho16_path),
        rho16_dyadic_sha256=_rational_digest(source),
        b170_certificate_path=_relative(b170_certificate_path, Path.cwd()),
        b170_certificate_sha256=sha256(b170_certificate_path),
        rho12_representatives=RHO12_REPRESENTATIVES,
        head_representatives=HEAD_REPRESENTATIVES,
        rho12_coordinates=RHO12_COORDINATES,
        free_coordinates=FREE_COORDINATES,
        fixed_coordinates=FIXED_COORDINATES,
        fixed_scale=FIXED_SCALE,
        bound_scale=BOUND_SCALE,
        center_table_sha256=sha256(center_path),
        direction_table_sha256=sha256(direction_path),
        scalar_table_sha256=sha256(scalar_path),
        tail_a1_upper=(tail_a1.numerator, tail_a1.denominator),
        stretching_lower=(stretching_lower.numerator, stretching_lower.denominator),
        tail_gate=(1, 500),
        tail_operator_bound=(6, 125),
    )
    (output_directory / "b172-exact-input.json").write_text(
        payload.model_dump_json(indent=2) + "\n"
    )


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def _fraction_from_pair(value: ExactRationalPair) -> Fraction:
    return Fraction(*value)


def _mathematical_digest(
    source: SourceLedger,
    tail: TailLedger,
    cholesky: DirectedCholeskyLedger,
    coercivity: CoercivityLedger,
    truth: TruthBoundary,
) -> str:
    payload = {
        "source": source.model_dump(mode="json"),
        "tail": tail.model_dump(mode="json"),
        "cholesky": cholesky.model_dump(mode="json"),
        "coercivity": coercivity.model_dump(mode="json"),
        "truth": truth.model_dump(mode="json"),
    }
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def build_b172_exact_low_block_certificate(
    root: Path,
    rho16_path: Path,
    b168_generator_path: Path,
    b170_certificate_path: Path,
    cpp_verifier_path: Path,
    input_path: Path,
    center_table_path: Path,
    direction_table_path: Path,
    scalar_table_path: Path,
    scan_path: Path,
) -> B172ExactLowBlockCertificate:
    exact_input = B172ExactInput.model_validate_json(input_path.read_text())
    if exact_input.center_table_sha256 != sha256(center_table_path):
        raise ValueError("the B172 center table hash drifted")
    if exact_input.direction_table_sha256 != sha256(direction_table_path):
        raise ValueError("the B172 direction table hash drifted")
    if exact_input.scalar_table_sha256 != sha256(scalar_table_path):
        raise ValueError("the B172 scalar table hash drifted")
    cholesky = DirectedCholeskyLedger.model_validate_json(scan_path.read_text())
    source = SourceLedger(
        rho16_path=_relative(rho16_path, root),
        rho16_sha256=sha256(rho16_path),
        rho16_dyadic_sha256=exact_input.rho16_dyadic_sha256,
        b168_generator_path=_relative(b168_generator_path, root),
        b168_generator_sha256=sha256(b168_generator_path),
        b170_certificate_path=_relative(b170_certificate_path, root),
        b170_certificate_sha256=sha256(b170_certificate_path),
        cpp_verifier_path=_relative(cpp_verifier_path, root),
        cpp_verifier_sha256=sha256(cpp_verifier_path),
        center_table_path=_relative(center_table_path, root),
        center_table_sha256=sha256(center_table_path),
        direction_table_path=_relative(direction_table_path, root),
        direction_table_sha256=sha256(direction_table_path),
        scalar_table_path=_relative(scalar_table_path, root),
        scalar_table_sha256=sha256(scalar_table_path),
        scan_path=_relative(scan_path, root),
        scan_sha256=sha256(scan_path),
        fixed_scale=FIXED_SCALE,
        bound_scale=BOUND_SCALE,
        exact_binary64_dyadics=True,
        exact_algebraic_transverse_enclosures=True,
        exact_volume_enclosure=True,
    )
    tail = TailLedger(
        split="head=|k|<6;tail=6<=|k|<12",
        moment="A1(w)=sum_k |k| |w_hat(k)|",
        tail_a1_upper=ExactRational.from_fraction(_fraction_from_pair(exact_input.tail_a1_upper)),
        stretching_lower=ExactRational.from_fraction(
            _fraction_from_pair(exact_input.stretching_lower)
        ),
        a1_gate=ExactRational.from_fraction(TAIL_GATE),
        a1_strictly_below_s_over_500=True,
        hessian_tail_formula="||-4*D2S_tail/S||<=24*A1(tail)/S",
        hessian_tail_upper=ExactRational.from_fraction(TAIL_OPERATOR_BOUND),
    )
    coercivity = CoercivityLedger(
        shifted_midpoint_lower=ExactRational.from_fraction(CHOLESKY_SHIFT),
        error_budget=ExactRational.from_fraction(ERROR_BUDGET),
        head_coercivity_lower=ExactRational.from_fraction(HEAD_COERCIVITY),
        tail_operator_upper=ExactRational.from_fraction(TAIL_OPERATOR_BOUND),
        final_low_block_coercivity_lower=ExactRational.from_fraction(FINAL_COERCIVITY),
        requested_gate=ExactRational.from_fraction(Fraction(3, 20)),
        strict_gate_proved=True,
    )
    truth = TruthBoundary(
        exact_low_block_coercivity_certified=True,
        exact_residual_certified=False,
        low_collar_cross_bound_certified=False,
        stationary_root_certified=False,
        local_maximality_certified=False,
        global_maximality_certified=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_RHO12_FIXED_SLICE_LOW_BLOCK_ONLY",
    )
    digest = _mathematical_digest(source, tail, cholesky, coercivity, truth)
    return B172ExactLowBlockCertificate(
        schema_version="b172-exact-low-block-coercivity-v1",
        source=source,
        tail=tail,
        cholesky=cholesky,
        coercivity=coercivity,
        truth=truth,
        mathematical_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("rho16", type=Path)
    prepare_parser.add_argument("b170_certificate", type=Path)
    prepare_parser.add_argument("output_directory", type=Path)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("rho16", type=Path)
    build_parser.add_argument("b168_generator", type=Path)
    build_parser.add_argument("b170_certificate", type=Path)
    build_parser.add_argument("cpp_verifier", type=Path)
    build_parser.add_argument("input", type=Path)
    build_parser.add_argument("center_table", type=Path)
    build_parser.add_argument("direction_table", type=Path)
    build_parser.add_argument("scalar_table", type=Path)
    build_parser.add_argument("scan", type=Path)
    build_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "prepare":
        prepare_inputs(arguments.rho16, arguments.b170_certificate, arguments.output_directory)
        return
    certificate = build_b172_exact_low_block_certificate(
        arguments.root,
        arguments.rho16,
        arguments.b168_generator,
        arguments.b170_certificate,
        arguments.cpp_verifier,
        arguments.input,
        arguments.center_table,
        arguments.direction_table,
        arguments.scalar_table,
        arguments.scan,
    )
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
