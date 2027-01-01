from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Iterable
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_tail_multiplier import (
    add,
    load_binary64_dyadics,
    machin_pi_bounds,
    multiply,
    radial_support,
    scale_interval,
    sqrt_interval,
)

type Mode = tuple[int, int, int]
type RationalInterval = tuple[Fraction, Fraction]
type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]

RHO12_RADIUS = 12
RHO16_RADIUS = 16
RHO32_RADIUS = 32
RHO12_REPRESENTATIVES: Literal[3561] = 3561
RHO16_REPRESENTATIVES: Literal[8535] = 8535
RHO32_REPRESENTATIVES: Literal[68529] = 68529
RHO12_REAL_COORDINATES: Literal[14244] = 14244
SIGNED_RHO12_MODES = 7122
CANDIDATE_ORDERED_PAIRS = 50_722_884
EPSILON_TARGET = Fraction(381, 200_000_000_000)
K3_TARGET: Literal[2439000] = 2_439_000
TRANSFER_TARGET = Fraction(93, 20_000)
CUBIC_CONSTANT = Fraction(143, 500)
ENSTROPHY_GATE = (Fraction(1_194_789, 1_000_000), Fraction(1_194_791, 1_000_000))
DISSIPATION_GATE = (Fraction(3_332_931, 1_000_000), Fraction(3_332_934, 1_000_000))
STRETCHING_GATE = (Fraction(10_709, 250_000), Fraction(42_837, 1_000_000))
WARD_SIGMA_SQUARED_TARGET = Fraction(1, 4)
RATIONAL_LEDGER_DIGEST: Literal[
    "9cfcf4c40ecc80bec7dcc8933724a7caaadb3009ac68057875c9dda7986c28c7"
] = "9cfcf4c40ecc80bec7dcc8933724a7caaadb3009ac68057875c9dda7986c28c7"
WARD_LEDGER_DIGEST: Literal["f05bfd5ea3fb2647a8d6c480889ffca0540cfb9144b9eba7ac03ea2b01d64247"] = (
    "f05bfd5ea3fb2647a8d6c480889ffca0540cfb9144b9eba7ac03ea2b01d64247"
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
    rho16_path: ArtifactPath
    rho16_sha256: Sha256Digest
    rho16_dyadic_sha256: Sha256Digest
    rho32_path: ArtifactPath
    rho32_sha256: Sha256Digest
    rho32_dyadic_sha256: Sha256Digest
    coefficient_table_path: ArtifactPath
    coefficient_table_sha256: Sha256Digest
    rho12_support_sha256: Sha256Digest
    rho16_support_sha256: Sha256Digest
    rho32_support_sha256: Sha256Digest
    rho12_raw_dyadic_sha256: Sha256Digest
    rho12_representatives: Literal[3561]
    rho16_representatives: Literal[8535]
    rho32_representatives: Literal[68529]
    rho12_real_coordinates: Literal[14244]
    rho32_is_exact_rho16_embedding: Literal[True]
    rho32_outer_coordinates_are_zero: Literal[True]
    exact_algebraic_normalization_for_both_centers: Literal[True]


class QuadraticLedger(StrictCertificateModel):
    q12_squared: ExactRational
    q32_squared: ExactRational
    enstrophy_raw: ExactRational
    inside_x_squared_raw: ExactRational
    outside_x_squared_raw: ExactRational
    rational_ledger_sha256: Literal[
        "9cfcf4c40ecc80bec7dcc8933724a7caaadb3009ac68057875c9dda7986c28c7"
    ]
    enstrophy: ExactRational
    dissipation: ExactRational
    enstrophy_gate: RationalIntervalEvidence
    dissipation_gate: RationalIntervalEvidence
    enstrophy_gate_proved: Literal[True]
    dissipation_gate_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_quadratic_invariants(self) -> Self:
        q12 = self.q12_squared.as_fraction()
        q32 = self.q32_squared.as_fraction()
        enstrophy_raw = self.enstrophy_raw.as_fraction()
        inside = self.inside_x_squared_raw.as_fraction()
        outside = self.outside_x_squared_raw.as_fraction()
        payload: JsonValue = {
            "Q12": [q12.numerator, q12.denominator],
            "Q32": [q32.numerator, q32.denominator],
            "E12_numerator": [enstrophy_raw.numerator, enstrophy_raw.denominator],
            "D12_numerator": [inside.numerator, inside.denominator],
            "X2_outside": [outside.numerator, outside.denominator],
        }
        if _digest_json(payload) != self.rational_ledger_sha256:
            raise ValueError("the exact quadratic ledger digest does not reconstruct")
        enstrophy = enstrophy_raw / q12
        dissipation = inside / q12
        if self.enstrophy.as_fraction() != enstrophy:
            raise ValueError("the enstrophy normalization drifted")
        if self.dissipation.as_fraction() != dissipation:
            raise ValueError("the dissipation normalization drifted")
        if not _contains(self.enstrophy_gate.as_interval(), enstrophy):
            raise ValueError("the enstrophy gate does not contain the exact invariant")
        if not _contains(self.dissipation_gate.as_interval(), dissipation):
            raise ValueError("the dissipation gate does not contain the exact invariant")
        return self


class DistanceLedger(StrictCertificateModel):
    stable_identity: Literal["B/Q32+A*(Q32-Q12)^2/(Q12*Q32*(sqrt(Q12)+sqrt(Q32))^2)"]
    squared_distance: RationalIntervalEvidence
    target: ExactRational
    target_squared: ExactRational
    strict_target_proved: Literal[True]

    @model_validator(mode="after")
    def target_is_strict(self) -> Self:
        target = self.target.as_fraction()
        if self.target_squared.as_fraction() != target * target:
            raise ValueError("the squared epsilon target drifted")
        if self.squared_distance.upper.as_fraction() >= target * target:
            raise ValueError("the exact center distance misses its strict target")
        return self


class DirectedTriadScan(StrictCertificateModel):
    schema_version: Literal["b170-directed-triad-scan-v1"]
    method: Literal["direct_ordered_signed_checked_int128_interval_convolution"]
    no_fft: Literal[True]
    representatives: Literal[3561]
    signed_modes: Literal[7122]
    candidate_ordered_pairs: Literal[50722884]
    accepted_ordered_pairs: PositiveInteger
    coefficient_scale: Literal[36893488147419103232]
    coefficient_table_sha256: Literal[
        "8c6432c7f65742ea7688e19c1f098dc4b641e30566a79609280e076bb73f243c"
    ]
    raw_stretching_lower_units: SignedInteger
    raw_stretching_upper_units: SignedInteger
    ordered_pairs_include_hermitian_multiplicity: Literal[True]
    extra_hermitian_factor_applied: Literal[False]
    outer_leray_removed_by_exact_transversality: Literal[True]
    velocity_cross_vorticity_sign: Literal[True]

    @model_validator(mode="after")
    def raw_interval_is_positive(self) -> Self:
        if self.raw_stretching_lower_units > self.raw_stretching_upper_units:
            raise ValueError("the directed raw stretching interval is reversed")
        if self.raw_stretching_lower_units <= 0:
            raise ValueError("the directed raw stretching lower bound is not positive")
        return self


class StretchingLedger(StrictCertificateModel):
    formula: Literal["S=V*Re sum_{p+l=k}|k|^2 conj(a_k).(a_p cross (i*l cross a_l))"]
    scan: DirectedTriadScan
    volume: RationalIntervalEvidence
    stretching: RationalIntervalEvidence
    target: RationalIntervalEvidence
    target_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_stretching_interval(self) -> Self:
        scale = Fraction(self.scan.coefficient_scale)
        raw = (
            Fraction(self.scan.raw_stretching_lower_units, self.scan.coefficient_scale),
            Fraction(self.scan.raw_stretching_upper_units, self.scan.coefficient_scale),
        )
        reconstructed = multiply(raw, self.volume.as_interval())
        if reconstructed != self.stretching.as_interval():
            raise ValueError("the volume-scaled stretching interval drifted")
        target = self.target.as_interval()
        if not (target[0] <= reconstructed[0] <= reconstructed[1] <= target[1]):
            raise ValueError("the directed stretching interval misses its target")
        if scale <= 0:
            raise ValueError("the triad coefficient scale is not positive")
        return self


class TransferLedger(StrictCertificateModel):
    cubic_constant: ExactRational
    radius: RationalIntervalEvidence
    e_minus: RationalIntervalEvidence
    d_minus: RationalIntervalEvidence
    s_minus: RationalIntervalEvidence
    e_minus_floor: ExactRational
    d_minus_floor: ExactRational
    s_minus_floor: ExactRational
    denominator_floors_proved: Literal[True]
    stable_stretching_loss: Literal["Ccub*(3*D*r+3*sqrt(D)*r^2+r^3)"]
    k3: RationalIntervalEvidence
    k3_target: Literal[2439000]
    k3_target_proved: Literal[True]
    transfer: RationalIntervalEvidence
    transfer_target: ExactRational
    transfer_target_proved: Literal[True]

    @model_validator(mode="after")
    def strict_bounds_hold(self) -> Self:
        if self.cubic_constant.as_fraction() != CUBIC_CONSTANT:
            raise ValueError("the cubic constant drifted")
        if self.e_minus.lower.as_fraction() <= self.e_minus_floor.as_fraction():
            raise ValueError("the enstrophy denominator floor failed")
        if self.d_minus.lower.as_fraction() <= self.d_minus_floor.as_fraction():
            raise ValueError("the dissipation denominator floor failed")
        if self.s_minus.lower.as_fraction() <= self.s_minus_floor.as_fraction():
            raise ValueError("the stretching denominator floor failed")
        if self.k3.upper.as_fraction() >= self.k3_target:
            raise ValueError("the K3 target failed")
        if self.transfer.upper.as_fraction() >= self.transfer_target.as_fraction():
            raise ValueError("the transfer target failed")
        return self


class WardLedger(StrictCertificateModel):
    coordinate_indices: tuple[Literal[0], Literal[90], Literal[1745], Literal[1744]]
    coordinate_modes: tuple[Mode, Mode, Mode, Mode]
    coordinate_components: tuple[Literal[0], Literal[2], Literal[1], Literal[0]]
    column_order: tuple[Literal["amplitude"], Literal["x"], Literal["y"], Literal["z"]]
    matrix_formula: Literal[
        "sqrt(2/Q12)*[[q0,0,0,-q1],[q90,0,-q91,0],[q1745,q1744,0,0],[q1744,-q1745,0,0]]"
    ]
    gram: tuple[
        tuple[ExactRational, ExactRational, ExactRational, ExactRational],
        tuple[ExactRational, ExactRational, ExactRational, ExactRational],
        tuple[ExactRational, ExactRational, ExactRational, ExactRational],
        tuple[ExactRational, ExactRational, ExactRational, ExactRational],
    ]
    shifted_ldl_pivots: tuple[ExactRational, ExactRational, ExactRational, ExactRational]
    sigma_squared_target: ExactRational
    gram_ldl_sha256: Literal["f05bfd5ea3fb2647a8d6c480889ffca0540cfb9144b9eba7ac03ea2b01d64247"]
    sigma_min_strictly_above_one_half: Literal[True]

    @model_validator(mode="after")
    def exact_ldl_is_positive(self) -> Self:
        if self.sigma_squared_target.as_fraction() != WARD_SIGMA_SQUARED_TARGET:
            raise ValueError("the Ward singular-value target drifted")
        gram = tuple(tuple(value.as_fraction() for value in row) for row in self.gram)
        pivots = _ldl_pivots(_shift_diagonal(gram, -WARD_SIGMA_SQUARED_TARGET))
        if tuple(value.as_fraction() for value in self.shifted_ldl_pivots) != pivots:
            raise ValueError("the Ward LDL reconstruction drifted")
        if not all(pivot > 0 for pivot in pivots):
            raise ValueError("the Ward Gram matrix does not clear one quarter")
        payload: JsonValue = {
            "gram": [[[value.numerator, value.denominator] for value in row] for row in gram],
            "ldl_half_gap": [[value.numerator, value.denominator] for value in pivots],
        }
        if _digest_json(payload) != self.gram_ldl_sha256:
            raise ValueError("the exact Ward Gram/LDL digest does not reconstruct")
        return self


class TruthBoundary(StrictCertificateModel):
    canonical_center_bridge_certified: Literal[True]
    exact_residual_certified: Literal[False]
    low_block_coercivity_certified: Literal[False]
    low_collar_cross_bound_certified: Literal[False]
    stationary_root_certified: Literal[False]
    local_maximality_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_CENTER_BRIDGE_ONLY"]


class B170CanonicalCenterBridgeCertificate(StrictCertificateModel):
    schema_version: Literal["b170-canonical-center-bridge-v1"]
    source: SourceLedger
    quadratic: QuadraticLedger
    distance: DistanceLedger
    stretching: StretchingLedger
    transfer: TransferLedger
    ward: WardLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_cross_ledger_implications(self) -> Self:
        q12 = self.quadratic.q12_squared.as_fraction()
        q32 = self.quadratic.q32_squared.as_fraction()
        inside = self.quadratic.inside_x_squared_raw.as_fraction()
        outside = self.quadratic.outside_x_squared_raw.as_fraction()
        expected_distance = _squared_distance_interval(q12, q32, inside, outside)
        if expected_distance != self.distance.squared_distance.as_interval():
            raise ValueError("the stable exact distance reconstruction drifted")
        expected_transfer = _transfer_ledger()
        if self.transfer.model_dump() != expected_transfer.model_dump():
            raise ValueError("the directed K3 transfer reconstruction drifted")
        expected_digest = _mathematical_digest(
            self.source,
            self.quadratic,
            self.distance,
            self.stretching,
            self.transfer,
            self.ward,
            self.truth,
        )
        if self.mathematical_sha256 != expected_digest:
            raise ValueError("the B170 mathematical digest drifted")
        return self


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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


def _contains(interval: RationalInterval, value: Fraction) -> bool:
    return interval[0] <= value <= interval[1]


def _sum_fractions(values: Iterable[Fraction]) -> Fraction:
    result = Fraction(0)
    for value in values:
        result += value
    return result


def _subtract(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return left[0] - right[1], left[1] - right[0]


def _divide(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    if right[0] <= 0:
        raise ValueError("interval division requires a positive denominator")
    return multiply(left, (1 / right[1], 1 / right[0]))


def _square(value: RationalInterval) -> RationalInterval:
    if value[0] >= 0:
        return value[0] * value[0], value[1] * value[1]
    if value[1] <= 0:
        return value[1] * value[1], value[0] * value[0]
    return Fraction(0), max(value[0] * value[0], value[1] * value[1])


def _cube(value: RationalInterval) -> RationalInterval:
    return value[0] ** 3, value[1] ** 3


def _squared_distance_interval(
    q12: Fraction,
    q32: Fraction,
    inside: Fraction,
    outside: Fraction,
) -> RationalInterval:
    square_roots = add(sqrt_interval((q12, q12)), sqrt_interval((q32, q32)))
    difference_squared = _divide(
        ((q32 - q12) ** 2, (q32 - q12) ** 2),
        multiply(
            (q12, q12),
            multiply((q32, q32), _square(square_roots)),
        ),
    )
    return add(
        _divide((outside, outside), (q32, q32)),
        scale_interval(difference_squared, inside),
    )


def _transfer_ledger() -> TransferLedger:
    e = ENSTROPHY_GATE
    dissipation = DISSIPATION_GATE
    stretching = STRETCHING_GATE
    radius = (Fraction(0), EPSILON_TARGET)
    x_zero = sqrt_interval(dissipation)
    e_zero = sqrt_interval(scale_interval(e, Fraction(2)))
    x_plus = add(x_zero, radius)
    e_plus = add(e_zero, radius)
    e_minus = add(
        add(e, scale_interval(multiply(e_zero, radius), Fraction(-1))),
        scale_interval(_square(radius), Fraction(1, 2)),
    )
    d_minus = add(
        add(
            dissipation,
            scale_interval(multiply(x_zero, radius), Fraction(-2)),
        ),
        _square(radius),
    )
    stable_loss = add(
        add(
            scale_interval(multiply(dissipation, radius), Fraction(3)),
            scale_interval(multiply(x_zero, _square(radius)), Fraction(3)),
        ),
        _cube(radius),
    )
    s_minus = _subtract(stretching, scale_interval(stable_loss, CUBIC_CONSTANT))
    s_one = scale_interval(_square(x_plus), 3 * CUBIC_CONSTANT)
    s_two = scale_interval(x_plus, 6 * CUBIC_CONSTANT)
    s_three = (6 * CUBIC_CONSTANT, 6 * CUBIC_CONSTANT)
    k_stretching = add(
        add(
            _divide(s_three, s_minus),
            scale_interval(_divide(multiply(s_two, s_one), _square(s_minus)), Fraction(3)),
        ),
        scale_interval(_divide(_cube(s_one), _cube(s_minus)), Fraction(2)),
    )
    k_enstrophy = add(
        scale_interval(_divide(e_plus, _square(e_minus)), Fraction(3)),
        scale_interval(_divide(_cube(e_plus), _cube(e_minus)), Fraction(2)),
    )
    k_dissipation = add(
        scale_interval(_divide(x_plus, _square(d_minus)), Fraction(12)),
        scale_interval(_divide(_cube(x_plus), _cube(d_minus)), Fraction(16)),
    )
    k_three = add(
        add(
            scale_interval(k_stretching, Fraction(4)),
            scale_interval(k_enstrophy, Fraction(3)),
        ),
        scale_interval(k_dissipation, Fraction(3)),
    )
    transfer = multiply(k_three, radius)
    return TransferLedger(
        cubic_constant=ExactRational.from_fraction(CUBIC_CONSTANT),
        radius=RationalIntervalEvidence.from_interval(radius),
        e_minus=RationalIntervalEvidence.from_interval(e_minus),
        d_minus=RationalIntervalEvidence.from_interval(d_minus),
        s_minus=RationalIntervalEvidence.from_interval(s_minus),
        e_minus_floor=ExactRational.from_fraction(Fraction(597, 500)),
        d_minus_floor=ExactRational.from_fraction(Fraction(833, 250)),
        s_minus_floor=ExactRational.from_fraction(Fraction(8567, 200_000)),
        denominator_floors_proved=True,
        stable_stretching_loss="Ccub*(3*D*r+3*sqrt(D)*r^2+r^3)",
        k3=RationalIntervalEvidence.from_interval(k_three),
        k3_target=K3_TARGET,
        k3_target_proved=True,
        transfer=RationalIntervalEvidence.from_interval(transfer),
        transfer_target=ExactRational.from_fraction(TRANSFER_TARGET),
        transfer_target_proved=True,
    )


def _shift_diagonal(
    matrix: tuple[tuple[Fraction, ...], ...], shift: Fraction
) -> tuple[tuple[Fraction, ...], ...]:
    return tuple(
        tuple(value + (shift if row == column else 0) for column, value in enumerate(values))
        for row, values in enumerate(matrix)
    )


def _ldl_pivots(matrix: tuple[tuple[Fraction, ...], ...]) -> tuple[Fraction, ...]:
    size = len(matrix)
    lower = [[Fraction(int(row == column)) for column in range(size)] for row in range(size)]
    pivots: list[Fraction] = []
    for row in range(size):
        pivot = matrix[row][row] - sum(
            lower[row][index] * lower[row][index] * pivots[index] for index in range(row)
        )
        if pivot == 0:
            raise ValueError("the exact LDL factorization encountered a zero pivot")
        pivots.append(pivot)
        for next_row in range(row + 1, size):
            lower[next_row][row] = (
                matrix[next_row][row]
                - sum(
                    lower[next_row][index] * lower[row][index] * pivots[index]
                    for index in range(row)
                )
            ) / pivot
    return tuple(pivots)


def _ward_ledger(raw_rho12: tuple[Fraction, ...], q12: Fraction) -> WardLedger:
    raw_matrix = (
        (raw_rho12[0], Fraction(0), Fraction(0), -raw_rho12[1]),
        (raw_rho12[90], Fraction(0), -raw_rho12[91], Fraction(0)),
        (raw_rho12[1745], raw_rho12[1744], Fraction(0), Fraction(0)),
        (raw_rho12[1744], -raw_rho12[1745], Fraction(0), Fraction(0)),
    )
    gram = tuple(
        tuple(
            Fraction(2, 1)
            / q12
            * sum(raw_matrix[row][left] * raw_matrix[row][right] for row in range(4))
            for right in range(4)
        )
        for left in range(4)
    )
    shifted_pivots = _ldl_pivots(_shift_diagonal(gram, -WARD_SIGMA_SQUARED_TARGET))
    payload: JsonValue = {
        "gram": [[[value.numerator, value.denominator] for value in row] for row in gram],
        "ldl_half_gap": [[value.numerator, value.denominator] for value in shifted_pivots],
    }
    digest = _digest_json(payload)
    if digest != WARD_LEDGER_DIGEST:
        raise ValueError("the exact Ward ledger digest drifted")
    support = radial_support(RHO12_RADIUS)
    return WardLedger(
        coordinate_indices=(0, 90, 1745, 1744),
        coordinate_modes=(support[0], support[22], support[436], support[436]),
        coordinate_components=(0, 2, 1, 0),
        column_order=("amplitude", "x", "y", "z"),
        matrix_formula=(
            "sqrt(2/Q12)*[[q0,0,0,-q1],[q90,0,-q91,0],[q1745,q1744,0,0],[q1744,-q1745,0,0]]"
        ),
        gram=tuple(tuple(ExactRational.from_fraction(value) for value in row) for row in gram),  # type: ignore[arg-type]
        shifted_ldl_pivots=tuple(ExactRational.from_fraction(value) for value in shifted_pivots),  # type: ignore[arg-type]
        sigma_squared_target=ExactRational.from_fraction(WARD_SIGMA_SQUARED_TARGET),
        gram_ldl_sha256=WARD_LEDGER_DIGEST,
        sigma_min_strictly_above_one_half=True,
    )


def _mathematical_digest(
    source: SourceLedger,
    quadratic: QuadraticLedger,
    distance: DistanceLedger,
    stretching: StretchingLedger,
    transfer: TransferLedger,
    ward: WardLedger,
    truth: TruthBoundary,
) -> str:
    payload: JsonValue = {
        "source": source.model_dump(mode="json"),
        "quadratic": quadratic.model_dump(mode="json"),
        "distance": distance.model_dump(mode="json"),
        "stretching": stretching.model_dump(mode="json"),
        "transfer": transfer.model_dump(mode="json"),
        "ward": ward.model_dump(mode="json"),
        "truth": truth.model_dump(mode="json"),
    }
    return _digest_json(payload)


def build_b170_canonical_center_bridge(
    rho16_path: Path,
    rho32_path: Path,
    coefficient_table_path: Path,
    triad_scan_path: Path,
) -> B170CanonicalCenterBridgeCertificate:
    rho16 = load_binary64_dyadics(rho16_path)
    rho32 = load_binary64_dyadics(rho32_path)
    support12 = radial_support(RHO12_RADIUS)
    support16 = radial_support(RHO16_RADIUS)
    support32 = radial_support(RHO32_RADIUS)
    if len(rho16) != 4 * len(support16) or len(rho32) != 4 * len(support32):
        raise ValueError("the B166 canonical parameter census drifted")
    rows16 = {mode: rho16[4 * index : 4 * index + 4] for index, mode in enumerate(support16)}
    rows32 = {mode: rho32[4 * index : 4 * index + 4] for index, mode in enumerate(support32)}
    if any(rows16[mode] != rows32[mode] for mode in support16):
        raise ValueError("rho32 is not the exact rho16 embedding")
    support16_set = set(support16)
    if any(value != 0 for mode in support32 if mode not in support16_set for value in rows32[mode]):
        raise ValueError("rho32 has a nonzero coordinate outside rho16")
    raw12 = tuple(value for mode in support12 for value in rows16[mode])
    q12 = _sum_fractions(value * value for value in raw12)
    q32 = _sum_fractions(value * value for value in rho32)
    support12_set = set(support12)
    enstrophy_raw = _sum_fractions(
        Fraction(sum(component * component for component in mode))
        * _sum_fractions(value * value for value in rows16[mode])
        for mode in support12
    )
    inside_x_squared_raw = _sum_fractions(
        Fraction(2 * sum(component * component for component in mode) ** 2)
        * _sum_fractions(value * value for value in rows16[mode])
        for mode in support12
    )
    outside_x_squared_raw = _sum_fractions(
        Fraction(2 * sum(component * component for component in mode) ** 2)
        * _sum_fractions(value * value for value in rows16[mode])
        for mode in support16
        if mode not in support12_set
    )
    rational_payload: JsonValue = {
        "Q12": [q12.numerator, q12.denominator],
        "Q32": [q32.numerator, q32.denominator],
        "E12_numerator": [enstrophy_raw.numerator, enstrophy_raw.denominator],
        "D12_numerator": [
            inside_x_squared_raw.numerator,
            inside_x_squared_raw.denominator,
        ],
        "X2_outside": [
            outside_x_squared_raw.numerator,
            outside_x_squared_raw.denominator,
        ],
    }
    rational_digest = _digest_json(rational_payload)
    if rational_digest != RATIONAL_LEDGER_DIGEST:
        raise ValueError("the exact quadratic ledger digest drifted")
    source = SourceLedger(
        rho16_path=rho16_path.as_posix(),
        rho16_sha256=sha256(rho16_path),
        rho16_dyadic_sha256=_rational_digest(rho16),
        rho32_path=rho32_path.as_posix(),
        rho32_sha256=sha256(rho32_path),
        rho32_dyadic_sha256=_rational_digest(rho32),
        coefficient_table_path=coefficient_table_path.as_posix(),
        coefficient_table_sha256=sha256(coefficient_table_path),
        rho12_support_sha256=_support_digest(support12),
        rho16_support_sha256=_support_digest(support16),
        rho32_support_sha256=_support_digest(support32),
        rho12_raw_dyadic_sha256=_rational_digest(raw12),
        rho12_representatives=RHO12_REPRESENTATIVES,
        rho16_representatives=RHO16_REPRESENTATIVES,
        rho32_representatives=RHO32_REPRESENTATIVES,
        rho12_real_coordinates=RHO12_REAL_COORDINATES,
        rho32_is_exact_rho16_embedding=True,
        rho32_outer_coordinates_are_zero=True,
        exact_algebraic_normalization_for_both_centers=True,
    )
    enstrophy = enstrophy_raw / q12
    dissipation = inside_x_squared_raw / q12
    quadratic = QuadraticLedger(
        q12_squared=ExactRational.from_fraction(q12),
        q32_squared=ExactRational.from_fraction(q32),
        enstrophy_raw=ExactRational.from_fraction(enstrophy_raw),
        inside_x_squared_raw=ExactRational.from_fraction(inside_x_squared_raw),
        outside_x_squared_raw=ExactRational.from_fraction(outside_x_squared_raw),
        rational_ledger_sha256=RATIONAL_LEDGER_DIGEST,
        enstrophy=ExactRational.from_fraction(enstrophy),
        dissipation=ExactRational.from_fraction(dissipation),
        enstrophy_gate=RationalIntervalEvidence.from_interval(ENSTROPHY_GATE),
        dissipation_gate=RationalIntervalEvidence.from_interval(DISSIPATION_GATE),
        enstrophy_gate_proved=True,
        dissipation_gate_proved=True,
    )
    squared_distance = _squared_distance_interval(
        q12, q32, inside_x_squared_raw, outside_x_squared_raw
    )
    distance = DistanceLedger(
        stable_identity=("B/Q32+A*(Q32-Q12)^2/(Q12*Q32*(sqrt(Q12)+sqrt(Q32))^2)"),
        squared_distance=RationalIntervalEvidence.from_interval(squared_distance),
        target=ExactRational.from_fraction(EPSILON_TARGET),
        target_squared=ExactRational.from_fraction(EPSILON_TARGET * EPSILON_TARGET),
        strict_target_proved=True,
    )
    scan = DirectedTriadScan.model_validate_json(triad_scan_path.read_text())
    if scan.coefficient_table_sha256 != source.coefficient_table_sha256:
        raise ValueError("the direct triad scan coefficient source drifted")
    pi = machin_pi_bounds()
    volume = ((2 * pi[0]) ** 3, (2 * pi[1]) ** 3)
    raw_stretching = (
        Fraction(scan.raw_stretching_lower_units, scan.coefficient_scale),
        Fraction(scan.raw_stretching_upper_units, scan.coefficient_scale),
    )
    stretching_interval = multiply(raw_stretching, volume)
    stretching = StretchingLedger(
        formula="S=V*Re sum_{p+l=k}|k|^2 conj(a_k).(a_p cross (i*l cross a_l))",
        scan=scan,
        volume=RationalIntervalEvidence.from_interval(volume),
        stretching=RationalIntervalEvidence.from_interval(stretching_interval),
        target=RationalIntervalEvidence.from_interval(STRETCHING_GATE),
        target_proved=True,
    )
    transfer = _transfer_ledger()
    ward = _ward_ledger(raw12, q12)
    truth = TruthBoundary(
        canonical_center_bridge_certified=True,
        exact_residual_certified=False,
        low_block_coercivity_certified=False,
        low_collar_cross_bound_certified=False,
        stationary_root_certified=False,
        local_maximality_certified=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_CENTER_BRIDGE_ONLY",
    )
    mathematical_digest = _mathematical_digest(
        source, quadratic, distance, stretching, transfer, ward, truth
    )
    certificate = B170CanonicalCenterBridgeCertificate(
        schema_version="b170-canonical-center-bridge-v1",
        source=source,
        quadratic=quadratic,
        distance=distance,
        stretching=stretching,
        transfer=transfer,
        ward=ward,
        truth=truth,
        mathematical_sha256=mathematical_digest,
    )
    return B170CanonicalCenterBridgeCertificate.model_validate(certificate.model_dump())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("rho16", type=Path)
    parser.add_argument("rho32", type=Path)
    parser.add_argument("coefficient_table", type=Path)
    parser.add_argument("triad_scan", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    certificate = build_b170_canonical_center_bridge(
        arguments.rho16,
        arguments.rho32,
        arguments.coefficient_table,
        arguments.triad_scan,
    )
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
