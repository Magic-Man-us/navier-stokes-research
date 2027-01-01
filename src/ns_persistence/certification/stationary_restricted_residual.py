from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type Mode = tuple[int, int, int]
type RationalInterval = tuple[Fraction, Fraction]
type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]

SOURCE_RADIUS = 16
CONTAINER_RADIUS = 32
SOURCE_REPRESENTATIVES: Literal[8535] = 8_535
SOURCE_SIGNED_MODES: Literal[17070] = 17_070
CONTAINER_REPRESENTATIVES: Literal[68529] = 68_529
CLOSURE_REPRESENTATIVES: Literal[66606] = 66_606
CLOSURE_SIGNED_MODES: Literal[133212] = 133_212
REAL_RESIDUAL_COORDINATES: Literal[266424] = 266_424
RESTRICTED_RESIDUAL_COORDINATES: Literal[266420] = 266_420
CONTAINER_ZERO_COORDINATES_OUTSIDE_CLOSURE: Literal[7692] = 7_692
CANDIDATE_ORDERED_PAIRS: Literal[291384900] = 291_384_900
ACCEPTED_ORDERED_PAIRS: Literal[291367830] = 291_367_830
QUAD_UNIT_ROUNDOFF = Fraction(1, 1 << 113)
# Each reduced covector pair uses at most 108 binary128 operations and each
# direct-T pair at most 100. Thus gamma_128 < 2^-105; 2^-104 leaves more than
# a factor-two
# allowance. A transverse projection uses at most 20 operations, so 2^-108 is
# also strictly above its gamma bound.
PAIR_ROUND_ALLOWANCE = Fraction(1, 1 << 104)
PROJECTION_ROUND_ALLOWANCE = Fraction(1, 1 << 108)
DIRECT_ROUND_ALLOWANCE = Fraction(1, 1 << 104)
PRECISIONS: tuple[Literal[96], Literal[112], Literal[128]] = (96, 112, 128)
PREFERRED_DELTA = Fraction(1, 1_000_000_000_000)
FALLBACK_DELTA = Fraction(1, 500_000_000_000)
EXPECTED_RHO32_SHA256: Literal[
    "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"
] = "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"
FIXED_CONTAINER_INDICES: tuple[Literal[0], Literal[250], Literal[12817], Literal[12816]] = (
    0,
    250,
    12_817,
    12_816,
)
FIXED_ROWS: tuple[tuple[Mode, int], ...] = (
    ((0, 0, 1), 0),
    ((0, 1, 0), 2),
    ((1, 0, 0), 1),
    ((1, 0, 0), 0),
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
    def is_reduced(self) -> Self:
        if math.gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class RationalIntervalEvidence(StrictCertificateModel):
    lower: ExactRational
    upper: ExactRational

    @model_validator(mode="after")
    def is_ordered(self) -> Self:
        if self.lower.as_fraction() > self.upper.as_fraction():
            raise ValueError("the rational interval is reversed")
        return self

    @classmethod
    def from_interval(cls, value: RationalInterval) -> RationalIntervalEvidence:
        return cls(
            lower=ExactRational.from_fraction(value[0]),
            upper=ExactRational.from_fraction(value[1]),
        )

    def as_interval(self) -> RationalInterval:
        return self.lower.as_fraction(), self.upper.as_fraction()


class SourceLedger(StrictCertificateModel):
    rho32_path: ArtifactPath
    rho32_sha256: Literal["78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"]
    rho32_dyadic_sha256: Sha256Digest
    source_support_sha256: Sha256Digest
    closure_support_sha256: Sha256Digest
    source_representatives: Literal[8535]
    source_signed_modes: Literal[17070]
    container_representatives: Literal[68529]
    closure_representatives: Literal[66606]
    closure_signed_modes: Literal[133212]
    rho32_is_exact_rho16_embedding: Literal[True]
    rho32_outer_coordinates_are_zero: Literal[True]
    source_numbers_interpreted_as_binary64_dyadics: Literal[True]
    strict_source_support: Literal["|k|<16"]
    raw_scale_invariant_cancellation_used: Literal[True]
    no_fft_proof_input: Literal[True]


class ScanLedger(StrictCertificateModel):
    schema_version: Literal["b171-direct-convolution-scan-v1"]
    method: Literal["direct_ordered_signed_binary128_midpoint_rational_error_budget"]
    precision_bits: Literal[96, 112, 128]
    threads: Literal[32]
    input_table_sha256: Sha256Digest
    derivative_table_sha256: Sha256Digest
    source_representatives: Literal[8535]
    source_signed_modes: Literal[17070]
    closure_representatives: Literal[66606]
    closure_signed_modes: Literal[133212]
    candidate_ordered_pairs: Literal[291384900]
    accepted_ordered_pairs: Literal[291367830]
    direct_active_triples: PositiveInteger
    maximum_pair_multiplicity: PositiveInteger
    maximum_thread_direct_triples: PositiveInteger
    every_declared_closure_mode_hit: Literal[True]
    every_accepted_pair_mapped: Literal[True]
    table_endpoints_binary128_exact: Literal[True]
    velocity_cross_vorticity_sign: Literal[True]
    adjoint_omega_cross_z_sign: Literal[True]
    adjoint_curl_z_cross_v_sign: Literal[True]
    outer_leray_removed_only_after_transverse_pairing: Literal[True]
    hermitian_coordinate_factor: Literal[2]
    extra_hermitian_factor_applied: Literal[False]
    t_direct_midpoint_hex: Annotated[
        str,
        Field(pattern=r"^-?0x[0-9a-f]+(?:\.[0-9a-f]+)?p[+-][0-9]+$"),
    ]
    wall_seconds: Annotated[float, Strict(), Field(gt=0)]


class InvariantLedger(StrictCertificateModel):
    q_squared: ExactRational
    enstrophy_raw: ExactRational
    dissipation_raw: ExactRational
    q_formula: Literal["Q=sum_representatives,sum_j(q_(k,j)^2)"]
    enstrophy_formula: Literal["E=sum_representatives(|k|^2*sum_j(q_(k,j)^2))"]
    dissipation_formula: Literal["A=2*sum_representatives(|k|^4*sum_j(q_(k,j)^2))"]
    all_denominators_strictly_positive: Literal[True]

    @model_validator(mode="after")
    def denominators_are_positive(self) -> Self:
        if (
            min(
                self.q_squared.as_fraction(),
                self.enstrophy_raw.as_fraction(),
                self.dissipation_raw.as_fraction(),
            )
            <= 0
        ):
            raise ValueError("a raw scale-invariant denominator is not positive")
        return self


class PrecisionLedger(StrictCertificateModel):
    precision_bits: Literal[96, 112, 128]
    coefficient_midpoint_bound: ExactRational
    coefficient_radius_bound: ExactRational
    basis_midpoint_bound: ExactRational
    basis_radius_bound: ExactRational
    f_component_radius: ExactRational
    derivative_coordinate_radius: ExactRational
    direct_t_radius: ExactRational
    direct_t: RationalIntervalEvidence
    euler_defect: RationalIntervalEvidence
    translation_defects: tuple[
        RationalIntervalEvidence,
        RationalIntervalEvidence,
        RationalIntervalEvidence,
    ]
    amplitude_ward_contains_zero: Literal[True]
    translation_wards_contain_zero: Literal[True]
    restricted_x_star_squared: RationalIntervalEvidence
    restricted_x_star: RationalIntervalEvidence
    preferred_target_proved: bool
    fallback_target_proved: bool
    derivative_table_sha256: Sha256Digest

    @model_validator(mode="after")
    def targets_are_truthful(self) -> Self:
        upper_squared = self.restricted_x_star_squared.upper.as_fraction()
        if self.preferred_target_proved != (upper_squared < PREFERRED_DELTA**2):
            raise ValueError("the preferred residual target flag drifted")
        if self.fallback_target_proved != (upper_squared < FALLBACK_DELTA**2):
            raise ValueError("the fallback residual target flag drifted")
        if not self.euler_defect.lower.as_fraction() <= 0 <= self.euler_defect.upper.as_fraction():
            raise ValueError("the Euler audit interval misses zero")
        if not all(
            defect.lower.as_fraction() <= 0 <= defect.upper.as_fraction()
            for defect in self.translation_defects
        ):
            raise ValueError("a translation Ward audit interval misses zero")
        if self.restricted_x_star.as_interval() != _sqrt_bounds(
            self.restricted_x_star_squared.as_interval()
        ):
            raise ValueError("the residual interval is not the directed square root")
        return self


class NestingLedger(StrictCertificateModel):
    p112_derivatives_nested_in_p96: Literal[True]
    p128_derivatives_nested_in_p112: Literal[True]
    p112_residual_nested_in_p96: Literal[True]
    p128_residual_nested_in_p112: Literal[True]
    all_real_coordinates_checked: Literal[266424]


class FormulaLedger(StrictCertificateModel):
    raw_log_theta: Literal["4*log(abs(T))-3*log(E)-3*log(A)+constant"]
    direct_covector: Literal[
        "F_m=sum_{p+l=m}(|m|^2*c_p_cross_omega_l+omega_p_cross_z_l+i*m_cross(z_p_cross_c_l))"
    ]
    reduced_pair_identity: Literal[
        "F_pair=i*(a*(|m|^2*l-|l|^2*p)+(|l|^2+|p|^2)*c_p*d-(|m|^2+|p|^2)*c_l*b)"
    ]
    reduced_pair_scalars: Literal["a=c_p_dot_c_l;b=c_p_dot_l;d=p_dot_c_l"]
    coordinate_derivatives: Literal[
        "T_m=(2*Re(b1_dot_F),2*Im(b1_dot_F),2*Re(b2_dot_F),2*Im(b2_dot_F))"
    ]
    raw_gradient: Literal["G_i=4*T_i/T-6*|m|^2*q_i/E-12*|m|^4*q_i/A"]
    cancellation_safe_numerator: Literal["U_i=4*E*A*T_i-q_i*T*(6*|m|^2*A+12*|m|^4*E)"]
    restricted_norm: Literal["delta_K^2=Q/(2*T^2*E^2*A^2)*sum_{i_not_fixed}U_i^2/|m_i|^4"]
    x_coordinates: Literal["x_(m,i)=sqrt(2)*|m|^2*q_(m,i)/sqrt(Q)"]
    fixed_container_indices: tuple[Literal[0], Literal[250], Literal[12817], Literal[12816]]
    fixed_semantic_rows: tuple[
        tuple[tuple[Literal[0], Literal[0], Literal[1]], Literal[0]],
        tuple[tuple[Literal[0], Literal[1], Literal[0]], Literal[2]],
        tuple[tuple[Literal[1], Literal[0], Literal[0]], Literal[1]],
        tuple[tuple[Literal[1], Literal[0], Literal[0]], Literal[0]],
    ]
    wrong_rho12_indices_on_rho32_forbidden: Literal[True]
    dissipation_coordinate_factor_is_twelve: Literal[True]


class TruthBoundary(StrictCertificateModel):
    exact_finite_restricted_residual_certified: Literal[True]
    full_unrestricted_residual_certified: Literal[False]
    hessian_coercivity_certified: Literal[False]
    stationary_root_certified: Literal[False]
    local_maximality_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    navier_stokes_trajectory_claim: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_RESTRICTED_RESIDUAL_ONLY"]


class B171ExactRestrictedResidualCertificate(StrictCertificateModel):
    schema_version: Literal["b171-exact-restricted-residual-v1"]
    source: SourceLedger
    formula: FormulaLedger
    invariants: InvariantLedger
    scans: tuple[ScanLedger, ScanLedger, ScanLedger]
    precision: tuple[PrecisionLedger, PrecisionLedger, PrecisionLedger]
    nesting: NestingLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def cross_ledger_invariants_hold(self) -> Self:
        if tuple(scan.precision_bits for scan in self.scans) != PRECISIONS:
            raise ValueError("the precision scan ladder drifted")
        if tuple(row.precision_bits for row in self.precision) != PRECISIONS:
            raise ValueError("the precision evidence ladder drifted")
        if tuple(scan.derivative_table_sha256 for scan in self.scans) != tuple(
            row.derivative_table_sha256 for row in self.precision
        ):
            raise ValueError("a scan is detached from its derivative table")
        for scan, row in zip(self.scans, self.precision, strict=True):
            expected_budget = _error_budget(
                scan,
                row.coefficient_midpoint_bound.as_fraction(),
                row.coefficient_radius_bound.as_fraction(),
                row.basis_midpoint_bound.as_fraction(),
                row.basis_radius_bound.as_fraction(),
            )
            stored_budget = (
                row.f_component_radius.as_fraction(),
                row.derivative_coordinate_radius.as_fraction(),
                row.direct_t_radius.as_fraction(),
            )
            if stored_budget != expected_budget:
                raise ValueError("a binary128 rational error budget drifted")
        if not self.precision[-1].preferred_target_proved:
            raise ValueError("the final exact residual misses the preferred target")
        expected = _mathematical_digest(
            self.source,
            self.formula,
            self.invariants,
            self.scans,
            self.precision,
            self.nesting,
            self.truth,
        )
        if self.mathematical_sha256 != expected:
            raise ValueError("the B171 mathematical digest drifted")
        return self


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(mode: Mode) -> bool:
    return next(component for component in mode if component != 0) > 0


def radial_support(radius: int) -> tuple[Mode, ...]:
    modes: list[Mode] = []
    for first, second, third in itertools.product(range(-radius + 1, radius), repeat=3):
        mode = first, second, third
        if (
            mode != (0, 0, 0)
            and sum(component * component for component in mode) < radius * radius
            and canonical(mode)
        ):
            modes.append(mode)
    return tuple(modes)


def signed_support(radius: int) -> tuple[Mode, ...]:
    representatives = radial_support(radius)
    negatives = tuple(_negate(mode) for mode in representatives)
    return tuple(sorted((*representatives, *negatives)))


def pair_closure() -> tuple[Mode, ...]:
    source = np.asarray(signed_support(SOURCE_RADIUS), dtype=np.int16)
    side = 4 * SOURCE_RADIUS - 3
    offset = 2 * SOURCE_RADIUS - 2
    hit = np.zeros(side**3, dtype=np.bool_)
    for left in source:
        sums = (source + left).astype(np.int32)
        keep = np.any(sums != 0, axis=1)
        retained = sums[keep]
        indices = (
            (retained[:, 0] + offset) * side * side
            + (retained[:, 1] + offset) * side
            + retained[:, 2]
            + offset
        )
        hit[indices] = True
    modes: list[Mode] = []
    for index in np.flatnonzero(hit):
        first, remainder = divmod(int(index), side * side)
        second, third = divmod(remainder, side)
        mode = first - offset, second - offset, third - offset
        if canonical(mode):
            modes.append(mode)
    result = tuple(modes)
    if len(result) != CLOSURE_REPRESENTATIVES:
        raise ValueError("the direct pair-closure census drifted")
    return result


def _negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _dyadic_token(token: str) -> Fraction:
    return Fraction.from_float(float(token))


def load_binary64_dyadics(path: Path) -> tuple[Fraction, ...]:
    raw: object = json.loads(path.read_text(), parse_float=_dyadic_token, parse_int=Fraction)
    if not isinstance(raw, list) or not all(isinstance(value, Fraction) for value in raw):
        raise ValueError("the rho32 source must be a JSON array of binary64 numbers")
    return tuple(raw)


def _digest_json(value: JsonValue) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _rational_digest(values: tuple[Fraction, ...]) -> str:
    payload: list[JsonValue] = [[value.numerator, value.denominator] for value in values]
    return _digest_json(payload)


def _support_digest(modes: tuple[Mode, ...]) -> str:
    payload: list[JsonValue] = [list(mode) for mode in modes]
    return _digest_json(payload)


def _sqrt_interval(value: Fraction, steps: int = 280) -> RationalInterval:
    if value <= 0:
        raise ValueError("square roots require positive input")
    lower = Fraction(0)
    upper = max(Fraction(1), value)
    for _ in range(steps):
        midpoint = (lower + upper) / 2
        if midpoint * midpoint <= value:
            lower = midpoint
        else:
            upper = midpoint
    return lower, upper


@cache
def _inverse_sqrt_integer(value: int) -> RationalInterval:
    lower, upper = _sqrt_interval(Fraction(value))
    return 1 / upper, 1 / lower


def _scale_interval(value: RationalInterval, factor: Fraction) -> RationalInterval:
    if factor >= 0:
        return value[0] * factor, value[1] * factor
    return value[1] * factor, value[0] * factor


def _add_interval(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] + right[0], left[1] + right[1]


def _transverse_basis(mode: Mode) -> tuple[tuple[RationalInterval, ...], ...]:
    reference = min(range(3), key=lambda index: abs(mode[index]))
    squared_length = sum(component * component for component in mode)
    transverse_squared = squared_length - mode[reference] ** 2
    first_numerator = (
        (0, -mode[2], mode[1]),
        (mode[2], 0, -mode[0]),
        (-mode[1], mode[0], 0),
    )[reference]
    first_inverse = _inverse_sqrt_integer(transverse_squared)
    first = tuple(
        _scale_interval(first_inverse, Fraction(component)) for component in first_numerator
    )
    second_numerator = tuple(
        (squared_length if index == reference else 0) - mode[index] * mode[reference]
        for index in range(3)
    )
    second_inverse = _inverse_sqrt_integer(squared_length * transverse_squared)
    second = tuple(
        _scale_interval(second_inverse, Fraction(component)) for component in second_numerator
    )
    return first, second


def _floor_scaled(value: Fraction, scale: int) -> int:
    return value.numerator * scale // value.denominator


def _ceil_scaled(value: Fraction, scale: int) -> int:
    return -((-value.numerator * scale) // value.denominator)


def _limit_binary_significand(value: int, *, lower: bool, bits: int = 113) -> int:
    magnitude_bits = abs(value).bit_length()
    shift = max(0, magnitude_bits - bits)
    if shift == 0:
        return value
    divisor = 1 << shift
    if lower:
        return value // divisor * divisor
    return -((-value) // divisor) * divisor


def _fixed_interval(value: RationalInterval, precision: int) -> tuple[int, int]:
    scale = 1 << precision
    lower = _floor_scaled(value[0], scale)
    upper = _ceil_scaled(value[1], scale)
    return (
        _limit_binary_significand(lower, lower=True),
        _limit_binary_significand(upper, lower=False),
    )


def _source_rows(
    values: tuple[Fraction, ...], precision: int
) -> tuple[tuple[Mode, tuple[tuple[int, int], ...], tuple[Fraction, ...]], ...]:
    container = radial_support(CONTAINER_RADIUS)
    source = radial_support(SOURCE_RADIUS)
    if len(values) != 4 * len(container):
        raise ValueError("the rho32 parameter census drifted")
    by_mode = {mode: values[4 * index : 4 * index + 4] for index, mode in enumerate(container)}
    if any(
        value for mode, row in by_mode.items() if sum(x * x for x in mode) >= 256 for value in row
    ):
        raise ValueError("rho32 contains a nonzero coordinate outside rho16")
    rows = []
    for mode in source:
        basis = _transverse_basis(mode)
        parameters = by_mode[mode]
        components: list[tuple[int, int]] = []
        for component in range(3):
            real = _add_interval(
                _scale_interval(basis[0][component], parameters[0]),
                _scale_interval(basis[1][component], parameters[2]),
            )
            imaginary = _add_interval(
                _scale_interval(basis[0][component], parameters[1]),
                _scale_interval(basis[1][component], parameters[3]),
            )
            components.extend(
                (_fixed_interval(real, precision), _fixed_interval(imaginary, precision))
            )
        rows.append((mode, tuple(components), parameters))
    return tuple(rows)


def _basis_rows(
    precision: int,
) -> tuple[tuple[Mode, tuple[tuple[int, int], ...]], ...]:
    rows = []
    for mode in pair_closure():
        basis = _transverse_basis(mode)
        components = tuple(
            _fixed_interval(basis_vector[component], precision)
            for basis_vector in basis
            for component in range(3)
        )
        rows.append((mode, components))
    return tuple(rows)


def _midpoint_radius_bounds(
    intervals: tuple[tuple[int, int], ...], precision: int
) -> tuple[Fraction, Fraction]:
    scale = 1 << precision
    midpoint = max((Fraction(abs(lower + upper), 2 * scale) for lower, upper in intervals))
    radius = max((Fraction(upper - lower, 2 * scale) for lower, upper in intervals))
    midpoint_rounding = max(Fraction(1), midpoint + radius) / (1 << 110)
    return midpoint + midpoint_rounding, radius + midpoint_rounding


def prepare_interval_table(source_path: Path, output_path: Path, precision: int) -> None:
    if precision not in PRECISIONS:
        raise ValueError("the precision must be one of 96, 112, or 128")
    if sha256(source_path) != EXPECTED_RHO32_SHA256:
        raise ValueError("the rho32 source hash drifted")
    values = load_binary64_dyadics(source_path)
    source_rows = _source_rows(values, precision)
    basis_rows = _basis_rows(precision)
    source_intervals = tuple(
        interval for _, components, _ in source_rows for interval in components
    )
    basis_intervals = tuple(interval for _, components in basis_rows for interval in components)
    coefficient_midpoint, coefficient_radius = _midpoint_radius_bounds(source_intervals, precision)
    basis_midpoint, basis_radius = _midpoint_radius_bounds(basis_intervals, precision)
    lines = [
        " ".join(
            (
                "B171",
                str(precision),
                str(len(source_rows)),
                str(len(basis_rows)),
                str(coefficient_midpoint.numerator),
                str(coefficient_midpoint.denominator),
                str(coefficient_radius.numerator),
                str(coefficient_radius.denominator),
                str(basis_midpoint.numerator),
                str(basis_midpoint.denominator),
                str(basis_radius.numerator),
                str(basis_radius.denominator),
            )
        )
    ]
    for mode, components, parameters in source_rows:
        fields = ["S", *(str(component) for component in mode)]
        fields.extend(str(endpoint) for interval in components for endpoint in interval)
        fields.extend(
            value.hex() if isinstance(value, float) else f"{value.numerator}/{value.denominator}"
            for value in parameters
        )
        lines.append(" ".join(fields))
    for mode, components in basis_rows:
        fields = ["B", *(str(component) for component in mode)]
        fields.extend(str(endpoint) for interval in components for endpoint in interval)
        lines.append(" ".join(fields))
    output_path.write_text("\n".join(lines) + "\n")


def _parse_fraction(token: str) -> Fraction:
    numerator, denominator = token.split("/", 1)
    return Fraction(int(numerator), int(denominator))


def _parse_hex_quad(token: str) -> Fraction:
    sign = -1 if token.startswith("-") else 1
    unsigned = token.removeprefix("-")
    significand, exponent_token = unsigned.split("p", 1)
    integer, _, fractional = significand.removeprefix("0x").partition(".")
    mantissa = int(integer + fractional, 16)
    exponent = int(exponent_token) - 4 * len(fractional)
    value = Fraction(sign * mantissa)
    return value * (1 << exponent) if exponent >= 0 else value / (1 << -exponent)


def _load_table_header(path: Path) -> tuple[int, Fraction, Fraction, Fraction, Fraction]:
    fields = path.read_text().splitlines()[0].split()
    if fields[:1] != ["B171"] or len(fields) != 12:
        raise ValueError("the interval table header is malformed")
    precision = int(fields[1])
    if int(fields[2]) != SOURCE_REPRESENTATIVES or int(fields[3]) != CLOSURE_REPRESENTATIVES:
        raise ValueError("the interval table census drifted")
    return (
        precision,
        Fraction(int(fields[4]), int(fields[5])),
        Fraction(int(fields[6]), int(fields[7])),
        Fraction(int(fields[8]), int(fields[9])),
        Fraction(int(fields[10]), int(fields[11])),
    )


def _load_derivatives(path: Path) -> tuple[tuple[Mode, tuple[Fraction, ...]], ...]:
    lines = path.read_text().splitlines()
    header = lines[0].split()
    if header != ["B171-DERIVATIVES", str(CLOSURE_REPRESENTATIVES)]:
        raise ValueError("the derivative table header is malformed")
    rows = []
    for line in lines[1:]:
        fields = line.split()
        if len(fields) != 7:
            raise ValueError("a derivative row is malformed")
        mode = int(fields[0]), int(fields[1]), int(fields[2])
        rows.append((mode, tuple(_parse_hex_quad(token) for token in fields[3:])))
    if tuple(mode for mode, _ in rows) != pair_closure():
        raise ValueError("the derivative table support ordering drifted")
    return tuple(rows)


def _gamma(operation_count: int) -> Fraction:
    product = operation_count * QUAD_UNIT_ROUNDOFF
    if product >= 1:
        raise ValueError("the binary128 summation error model left its valid range")
    return product / (1 - product)


def _error_budget(
    scan: ScanLedger,
    coefficient_midpoint: Fraction,
    coefficient_radius: Fraction,
    basis_midpoint: Fraction,
    basis_radius: Fraction,
) -> tuple[Fraction, Fraction, Fraction]:
    exact_coefficient = coefficient_midpoint + coefficient_radius
    pair_absolute = 182_250 * exact_coefficient**2
    pair_input = (
        364_500 * coefficient_midpoint * coefficient_radius + 182_250 * coefficient_radius**2
    )
    pair_round = PAIR_ROUND_ALLOWANCE * pair_absolute
    multiplicity = scan.maximum_pair_multiplicity
    f_radius = multiplicity * (pair_input + pair_round)
    f_radius += _gamma(multiplicity + 31) * multiplicity * pair_absolute
    f_absolute = multiplicity * pair_absolute
    derivative_radius = 6 * (
        basis_midpoint * f_radius + f_absolute * basis_radius + basis_radius * f_radius
    )
    derivative_radius += (
        PROJECTION_ROUND_ALLOWANCE * 6 * (basis_midpoint + basis_radius) * (f_absolute + f_radius)
    )
    direct_pair_absolute = 648_000 * exact_coefficient**3
    direct_pair_input = 648_000 * (exact_coefficient**3 - coefficient_midpoint**3)
    direct_pair_round = DIRECT_ROUND_ALLOWANCE * direct_pair_absolute
    direct_radius = scan.direct_active_triples * (direct_pair_input + direct_pair_round)
    direct_radius += (
        _gamma(scan.maximum_thread_direct_triples + 31)
        * scan.direct_active_triples
        * direct_pair_absolute
    )
    return f_radius, derivative_radius, direct_radius


def _source_values_by_mode(values: tuple[Fraction, ...]) -> dict[Mode, tuple[Fraction, ...]]:
    support = radial_support(CONTAINER_RADIUS)
    return {mode: values[4 * index : 4 * index + 4] for index, mode in enumerate(support)}


def _quadratic_invariants(values: tuple[Fraction, ...]) -> tuple[Fraction, Fraction, Fraction]:
    by_mode = _source_values_by_mode(values)
    q = Fraction(0)
    enstrophy = Fraction(0)
    dissipation = Fraction(0)
    for mode in radial_support(SOURCE_RADIUS):
        squared_length = sum(component * component for component in mode)
        row_squared = sum((value * value for value in by_mode[mode]), start=Fraction(0))
        q += row_squared
        enstrophy += squared_length * row_squared
        dissipation += 2 * squared_length**2 * row_squared
    return q, enstrophy, dissipation


def _interval_add(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] + right[0], left[1] + right[1]


def _interval_scale(value: RationalInterval, factor: Fraction) -> RationalInterval:
    return _scale_interval(value, factor)


def _interval_square(value: RationalInterval) -> RationalInterval:
    if value[0] >= 0:
        return value[0] ** 2, value[1] ** 2
    if value[1] <= 0:
        return value[1] ** 2, value[0] ** 2
    return Fraction(0), max(value[0] ** 2, value[1] ** 2)


def _sqrt_bounds(value: RationalInterval) -> RationalInterval:
    lower = Fraction(0) if value[0] == 0 else _sqrt_interval(value[0])[0]
    upper = _sqrt_interval(value[1])[1]
    return lower, upper


def _precision_ledger(
    values: tuple[Fraction, ...],
    scan: ScanLedger,
    table_path: Path,
    derivative_path: Path,
) -> tuple[PrecisionLedger, tuple[tuple[Mode, tuple[RationalInterval, ...]], ...]]:
    precision, coefficient_midpoint, coefficient_radius, basis_midpoint, basis_radius = (
        _load_table_header(table_path)
    )
    if precision != scan.precision_bits or sha256(table_path) != scan.input_table_sha256:
        raise ValueError("the scan input table binding drifted")
    if sha256(derivative_path) != scan.derivative_table_sha256:
        raise ValueError("the scan derivative table binding drifted")
    f_radius, derivative_radius, direct_radius = _error_budget(
        scan,
        coefficient_midpoint,
        coefficient_radius,
        basis_midpoint,
        basis_radius,
    )
    derivatives = _load_derivatives(derivative_path)
    derivative_intervals = tuple(
        (
            mode,
            tuple((value - derivative_radius, value + derivative_radius) for value in row),
        )
        for mode, row in derivatives
    )
    t_midpoint = _parse_hex_quad(scan.t_direct_midpoint_hex)
    t_interval = t_midpoint - direct_radius, t_midpoint + direct_radius
    if t_interval[0] <= 0:
        raise ValueError("the direct stretching interval is not positive")
    q, enstrophy, dissipation = _quadratic_invariants(values)
    by_mode = _source_values_by_mode(values)
    fixed = set(FIXED_ROWS)
    weighted_sum = (Fraction(0), Fraction(0))
    euler = (Fraction(0), Fraction(0))
    translations = [(Fraction(0), Fraction(0)) for _ in range(3)]
    for mode, row in derivative_intervals:
        squared_length = sum(component * component for component in mode)
        parameters = by_mode.get(mode, (Fraction(0),) * 4)
        for component, derivative in enumerate(row):
            euler = _interval_add(euler, _interval_scale(derivative, parameters[component]))
            if (mode, component) not in fixed:
                coefficient = 6 * squared_length * dissipation + 12 * squared_length**2 * enstrophy
                first = _interval_scale(derivative, 4 * enstrophy * dissipation)
                second = _interval_scale(t_interval, -parameters[component] * coefficient)
                u_interval = _interval_add(first, second)
                contribution = _interval_scale(
                    _interval_square(u_interval), Fraction(1, squared_length**2)
                )
                weighted_sum = _interval_add(weighted_sum, contribution)
            for axis in range(3):
                if component % 2 == 0:
                    tangent = -mode[axis] * parameters[component + 1]
                else:
                    tangent = mode[axis] * parameters[component - 1]
                translations[axis] = _interval_add(
                    translations[axis], _interval_scale(derivative, Fraction(tangent))
                )
    euler = _interval_add(euler, _interval_scale(t_interval, Fraction(-3)))
    denominator = (
        2 * t_interval[1] ** 2 * enstrophy**2 * dissipation**2,
        2 * t_interval[0] ** 2 * enstrophy**2 * dissipation**2,
    )
    squared = (
        q * weighted_sum[0] / denominator[0],
        q * weighted_sum[1] / denominator[1],
    )
    squared = max(Fraction(0), squared[0]), squared[1]
    residual = _sqrt_bounds(squared)
    amplitude_contains_zero = euler[0] <= 0 <= euler[1]
    translations_contain_zero = all(value[0] <= 0 <= value[1] for value in translations)
    if not amplitude_contains_zero or not translations_contain_zero:
        raise ValueError(
            f"a Ward audit interval misses zero: euler={euler}; translations={translations}"
        )
    ledger = PrecisionLedger(
        precision_bits=scan.precision_bits,
        coefficient_midpoint_bound=ExactRational.from_fraction(coefficient_midpoint),
        coefficient_radius_bound=ExactRational.from_fraction(coefficient_radius),
        basis_midpoint_bound=ExactRational.from_fraction(basis_midpoint),
        basis_radius_bound=ExactRational.from_fraction(basis_radius),
        f_component_radius=ExactRational.from_fraction(f_radius),
        derivative_coordinate_radius=ExactRational.from_fraction(derivative_radius),
        direct_t_radius=ExactRational.from_fraction(direct_radius),
        direct_t=RationalIntervalEvidence.from_interval(t_interval),
        euler_defect=RationalIntervalEvidence.from_interval(euler),
        translation_defects=tuple(
            RationalIntervalEvidence.from_interval(value) for value in translations
        ),  # type: ignore[arg-type]
        amplitude_ward_contains_zero=True,
        translation_wards_contain_zero=True,
        restricted_x_star_squared=RationalIntervalEvidence.from_interval(squared),
        restricted_x_star=RationalIntervalEvidence.from_interval(residual),
        preferred_target_proved=squared[1] < PREFERRED_DELTA**2,
        fallback_target_proved=squared[1] < FALLBACK_DELTA**2,
        derivative_table_sha256=scan.derivative_table_sha256,
    )
    return ledger, derivative_intervals


def _nested(
    inner: tuple[tuple[Mode, tuple[RationalInterval, ...]], ...],
    outer: tuple[tuple[Mode, tuple[RationalInterval, ...]], ...],
) -> bool:
    if tuple(mode for mode, _ in inner) != tuple(mode for mode, _ in outer):
        return False
    return all(
        outer_interval[0] <= inner_interval[0] <= inner_interval[1] <= outer_interval[1]
        for (_, inner_row), (_, outer_row) in zip(inner, outer, strict=True)
        for inner_interval, outer_interval in zip(inner_row, outer_row, strict=True)
    )


def _source_ledger(source_path: Path, values: tuple[Fraction, ...]) -> SourceLedger:
    source = radial_support(SOURCE_RADIUS)
    closure = pair_closure()
    return SourceLedger(
        rho32_path=source_path.as_posix(),
        rho32_sha256=EXPECTED_RHO32_SHA256,
        rho32_dyadic_sha256=_rational_digest(values),
        source_support_sha256=_support_digest(source),
        closure_support_sha256=_support_digest(closure),
        source_representatives=SOURCE_REPRESENTATIVES,
        source_signed_modes=SOURCE_SIGNED_MODES,
        container_representatives=CONTAINER_REPRESENTATIVES,
        closure_representatives=CLOSURE_REPRESENTATIVES,
        closure_signed_modes=CLOSURE_SIGNED_MODES,
        rho32_is_exact_rho16_embedding=True,
        rho32_outer_coordinates_are_zero=True,
        source_numbers_interpreted_as_binary64_dyadics=True,
        strict_source_support="|k|<16",
        raw_scale_invariant_cancellation_used=True,
        no_fft_proof_input=True,
    )


def _formula_ledger() -> FormulaLedger:
    return FormulaLedger(
        raw_log_theta="4*log(abs(T))-3*log(E)-3*log(A)+constant",
        direct_covector=(
            "F_m=sum_{p+l=m}(|m|^2*c_p_cross_omega_l+omega_p_cross_z_l+i*m_cross(z_p_cross_c_l))"
        ),
        reduced_pair_identity=(
            "F_pair=i*(a*(|m|^2*l-|l|^2*p)+(|l|^2+|p|^2)*c_p*d-(|m|^2+|p|^2)*c_l*b)"
        ),
        reduced_pair_scalars="a=c_p_dot_c_l;b=c_p_dot_l;d=p_dot_c_l",
        coordinate_derivatives=(
            "T_m=(2*Re(b1_dot_F),2*Im(b1_dot_F),2*Re(b2_dot_F),2*Im(b2_dot_F))"
        ),
        raw_gradient="G_i=4*T_i/T-6*|m|^2*q_i/E-12*|m|^4*q_i/A",
        cancellation_safe_numerator=("U_i=4*E*A*T_i-q_i*T*(6*|m|^2*A+12*|m|^4*E)"),
        restricted_norm=("delta_K^2=Q/(2*T^2*E^2*A^2)*sum_{i_not_fixed}U_i^2/|m_i|^4"),
        x_coordinates="x_(m,i)=sqrt(2)*|m|^2*q_(m,i)/sqrt(Q)",
        fixed_container_indices=FIXED_CONTAINER_INDICES,
        fixed_semantic_rows=(
            ((0, 0, 1), 0),
            ((0, 1, 0), 2),
            ((1, 0, 0), 1),
            ((1, 0, 0), 0),
        ),
        wrong_rho12_indices_on_rho32_forbidden=True,
        dissipation_coordinate_factor_is_twelve=True,
    )


def _invariant_ledger(values: tuple[Fraction, ...]) -> InvariantLedger:
    q_squared, enstrophy, dissipation = _quadratic_invariants(values)
    return InvariantLedger(
        q_squared=ExactRational.from_fraction(q_squared),
        enstrophy_raw=ExactRational.from_fraction(enstrophy),
        dissipation_raw=ExactRational.from_fraction(dissipation),
        q_formula="Q=sum_representatives,sum_j(q_(k,j)^2)",
        enstrophy_formula="E=sum_representatives(|k|^2*sum_j(q_(k,j)^2))",
        dissipation_formula="A=2*sum_representatives(|k|^4*sum_j(q_(k,j)^2))",
        all_denominators_strictly_positive=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_finite_restricted_residual_certified=True,
        full_unrestricted_residual_certified=False,
        hessian_coercivity_certified=False,
        stationary_root_certified=False,
        local_maximality_certified=False,
        sharp_constant_certified=False,
        navier_stokes_trajectory_claim=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_RESTRICTED_RESIDUAL_ONLY",
    )


def _mathematical_digest(
    source: SourceLedger,
    formula: FormulaLedger,
    invariants: InvariantLedger,
    scans: tuple[ScanLedger, ScanLedger, ScanLedger],
    precision: tuple[PrecisionLedger, PrecisionLedger, PrecisionLedger],
    nesting: NestingLedger,
    truth: TruthBoundary,
) -> str:
    payload = {
        "source": source.model_dump(mode="json"),
        "formula": formula.model_dump(mode="json"),
        "invariants": invariants.model_dump(mode="json"),
        "scans": [scan.model_dump(mode="json", exclude={"wall_seconds"}) for scan in scans],
        "precision": [row.model_dump(mode="json") for row in precision],
        "nesting": nesting.model_dump(mode="json"),
        "truth": truth.model_dump(mode="json"),
    }
    return _digest_json(payload)  # type: ignore[arg-type]


def build_certificate(
    source_path: Path,
    table_paths: tuple[Path, Path, Path],
    scan_paths: tuple[Path, Path, Path],
    derivative_paths: tuple[Path, Path, Path],
) -> B171ExactRestrictedResidualCertificate:
    if sha256(source_path) != EXPECTED_RHO32_SHA256:
        raise ValueError("the rho32 source hash drifted")
    values = load_binary64_dyadics(source_path)
    scans = (
        ScanLedger.model_validate_json(scan_paths[0].read_text()),
        ScanLedger.model_validate_json(scan_paths[1].read_text()),
        ScanLedger.model_validate_json(scan_paths[2].read_text()),
    )
    precision_rows = []
    derivative_rows = []
    for scan, table, derivative in zip(scans, table_paths, derivative_paths, strict=True):
        row, intervals = _precision_ledger(values, scan, table, derivative)
        precision_rows.append(row)
        derivative_rows.append(intervals)
    precision = tuple(precision_rows)
    if len(precision) != 3:
        raise ValueError("the precision ladder must contain three rows")
    typed_precision = precision  # mypy narrows the fixed-length tuple below through construction.
    residual_96 = typed_precision[0].restricted_x_star.as_interval()
    residual_112 = typed_precision[1].restricted_x_star.as_interval()
    residual_128 = typed_precision[2].restricted_x_star.as_interval()
    derivative_112_nested = _nested(derivative_rows[1], derivative_rows[0])
    derivative_128_nested = _nested(derivative_rows[2], derivative_rows[1])
    residual_112_nested = residual_96[0] <= residual_112[0] <= residual_112[1] <= residual_96[1]
    residual_128_nested = residual_112[0] <= residual_128[0] <= residual_128[1] <= residual_112[1]
    if not all(
        (derivative_112_nested, derivative_128_nested, residual_112_nested, residual_128_nested)
    ):
        raise ValueError("the directed precision ladder is not nested")
    nesting = NestingLedger(
        p112_derivatives_nested_in_p96=True,
        p128_derivatives_nested_in_p112=True,
        p112_residual_nested_in_p96=True,
        p128_residual_nested_in_p112=True,
        all_real_coordinates_checked=REAL_RESIDUAL_COORDINATES,
    )
    source = _source_ledger(source_path, values)
    formula = _formula_ledger()
    invariants = _invariant_ledger(values)
    truth = _truth_boundary()
    mathematical_sha256 = _mathematical_digest(
        source,
        formula,
        invariants,
        scans,
        (typed_precision[0], typed_precision[1], typed_precision[2]),
        nesting,
        truth,
    )
    return B171ExactRestrictedResidualCertificate(
        schema_version="b171-exact-restricted-residual-v1",
        source=source,
        formula=formula,
        invariants=invariants,
        scans=scans,
        precision=(typed_precision[0], typed_precision[1], typed_precision[2]),
        nesting=nesting,
        truth=truth,
        mathematical_sha256=mathematical_sha256,
    )


def finalize_scan(
    raw_scan_path: Path,
    input_table_path: Path,
    derivative_table_path: Path,
    output_path: Path,
) -> ScanLedger:
    raw: object = json.loads(raw_scan_path.read_text())
    if not isinstance(raw, dict) or not all(isinstance(key, str) for key in raw):
        raise ValueError("the raw direct scan must be a JSON object")
    payload = cast(dict[str, JsonValue], raw)
    payload["input_table_sha256"] = sha256(input_table_path)
    payload["derivative_table_sha256"] = sha256(derivative_table_path)
    scan = ScanLedger.model_validate(payload)
    output_path.write_text(scan.model_dump_json(indent=2) + "\n")
    return scan


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    prepare = subparsers.add_parser("prepare")
    prepare.add_argument("source", type=Path)
    prepare.add_argument("output", type=Path)
    prepare.add_argument("--precision", type=int, required=True)
    build = subparsers.add_parser("build")
    build.add_argument("source", type=Path)
    build.add_argument("output", type=Path)
    build.add_argument("--tables", nargs=3, type=Path, required=True)
    build.add_argument("--scans", nargs=3, type=Path, required=True)
    build.add_argument("--derivatives", nargs=3, type=Path, required=True)
    finalize = subparsers.add_parser("finalize-scan")
    finalize.add_argument("raw_scan", type=Path)
    finalize.add_argument("input_table", type=Path)
    finalize.add_argument("derivative_table", type=Path)
    finalize.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "prepare":
        prepare_interval_table(arguments.source, arguments.output, arguments.precision)
        return
    if arguments.command == "finalize-scan":
        finalize_scan(
            arguments.raw_scan,
            arguments.input_table,
            arguments.derivative_table,
            arguments.output,
        )
        return
    certificate = build_certificate(
        arguments.source,
        tuple(arguments.tables),
        tuple(arguments.scans),
        tuple(arguments.derivatives),
    )
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
