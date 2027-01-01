from __future__ import annotations

import argparse
import hashlib
import logging
import math
import struct
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b252_directed_fixed_response_endpoint as b252
from ns_persistence.certification import b253_frozen_streamwise_l2_inverse as b253
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type GaussianInteger = tuple[int, int]
type GaussianIntegerVector = tuple[GaussianInteger, ...]
type IntegerUpperTriangle = tuple[int, ...]
type RationalUpperTriangle = tuple[ExactScalar, ...]
type WeightedGram = tuple[RationalUpperTriangle, RationalUpperTriangle]
type GapAccumulators = dict[int, tuple[list[int], list[int]]]

NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b254-frozen-streamwise-h2-inverse-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b254-frozen-streamwise-h2-inverse.md"
B252_REPORT_PATH = ROOT / "research/runs/b252-directed-fixed-response-endpoint/b252-report.json"
B253_REPORT_PATH = ROOT / "research/runs/b253-frozen-streamwise-l2-inverse/b253-report.json"
REPORT_PATH = ROOT / "research/runs/b254-frozen-streamwise-h2-inverse/b254-report.json"

PLAN_SHA256: Sha256Digest = "39c739e029639dfb4cf4b9fc61930fa353542487f309fa579a5ddc4148c92bcb"
PROOF_SHA256: Sha256Digest = "900781739778af98566fce08ccd8c0c813e220d0b84b448eb35fea9b5e3889c8"
B252_SOURCE_SHA256: Sha256Digest = (
    "6aeac28d30970dcd31a50b7e20700fabf97eaa33b1b71ff5351ea3a6de7b19cd"
)
B252_REPORT_SHA256: Sha256Digest = (
    "2c44c842ac946e84ba97158bc3ee247ccab0edad04a3c3f39edf834d9a74a661"
)
B253_SOURCE_SHA256: Sha256Digest = (
    "bfa35f52ef5a3ec1e048f117a22c2b54a73c75277e051e99ccaeb0334fbc6b1f"
)
B253_REPORT_SHA256: Sha256Digest = (
    "7d8f007cea09b209ec06482f9fd56321e515e528a964a83a206d65ce5c9ff5a8"
)

LOW_DIMENSION: Literal[8] = 8
UPPER_TRIANGLE_ENTRIES: Literal[36] = 36
COEFFICIENT_EXPONENT: Literal[-141] = -141
GRAM_EXPONENT: Literal[-282] = -282
ACTION_SCALE: Literal[6] = 6
WEIGHTED_GRAM_DENOMINATOR: Literal[18] = 18
ROOT_BRACKET_EXPONENT: Literal[100] = 100
GERSHGORIN_DYADIC_EXPONENT: Literal[300] = 300
OUTPUT_HORIZONTAL_LOWER: Literal[-4] = -4
OUTPUT_HORIZONTAL_UPPER: Literal[4] = 4
SIGNED_VERTICAL_LOWER: Literal[-4096] = -4096
SIGNED_VERTICAL_UPPER: Literal[4095] = 4095
PROFILE_HEAD_CUTOFF: Literal[768] = 768
NEGATIVE_HORIZONTAL_REFLECTION_FACTOR: Literal[2] = 2
LOW_H2_MULTIPLIER: Literal[3] = 3
HIGH_H2_SHIFT = Fraction(7, 2)
GRADIENT_SQUARED_FACTOR = Fraction(8, 3)
GAP_INVERSE_SQUARED_FACTOR = Fraction(2, 3)
GRADIENT_GAP_PRODUCT = Fraction(4, 3)
EXACT_BETA = Fraction(1, 10**8)
PROFILE_BRIDGE_CAP = Fraction(1, 10**10)
WEIGHTED_COUPLING_CAP = Fraction(1, 4_000)
VECTOR_FIELD_INTERMEDIATE_CAP = Fraction(791, 20_000)
VECTOR_FIELD_CAP = Fraction(1, 25)
H2_INVERSE_CAP = Fraction(10**25)
WEIGHTED_GRAM_MAGIC = b"B254-exact-weighted-coupling-Gram-v1\0"
WEIGHTED_GRAM_SHA256: Sha256Digest = (
    "1e16927be360c84b4a5eabc38587331ee65aba8411f17f9d9ffade24c5348a96"
)
PAYLOAD_SHA256: Sha256Digest = "771048e00482886226ccc538d2157f568fb2a526fe8b623ed7f9378a48956a46"
LOGGER = logging.getLogger(__name__)


class _B254Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B254Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b252_source_sha256: Sha256Digest
    b252_report_sha256: Sha256Digest
    b253_source_sha256: Sha256Digest
    b253_report_sha256: Sha256Digest
    binary_profile_shift_one_sha256: Sha256Digest
    binary_profile_shift_two_sha256: Sha256Digest
    binary_profile_shift_three_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (Path(b252.__file__), B252_SOURCE_SHA256, self.b252_source_sha256),
            (B252_REPORT_PATH, B252_REPORT_SHA256, self.b252_report_sha256),
            (Path(b253.__file__), B253_SOURCE_SHA256, self.b253_source_sha256),
            (B253_REPORT_PATH, B253_REPORT_SHA256, self.b253_report_sha256),
        )
        if any(
            recorded != frozen or _sha256(path) != frozen for path, frozen, recorded in expected
        ):
            raise ValueError("the B254 dependency ledger drifted")
        observed_profiles = (
            self.binary_profile_shift_one_sha256,
            self.binary_profile_shift_two_sha256,
            self.binary_profile_shift_three_sha256,
        )
        expected_profiles = tuple(b242.BINARY_PROFILE_SHA256[shift] for shift in (1, 2, 3))
        if observed_profiles != expected_profiles:
            raise ValueError("the B254 binary profile identities drifted")
        return self


class WeightedGramEvidence(_B254Model):
    low_modes: tuple[
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
        tuple[SignedInteger, SignedInteger],
    ]
    signed_vertical_lower: Literal[-4096]
    signed_vertical_upper: Literal[4095]
    mean_zero_and_low_outputs_removed: Literal[True]
    cyclic_vertical_wrap_used: Literal[True]
    output_mode_used_for_spectral_weight: Literal[True]
    coefficient_common_exponent: Literal[-141]
    action_scale: Literal[6]
    gram_common_exponent: Literal[-282]
    weighted_gram_denominator: Literal[18]
    upper_triangle_entries: Literal[36]
    distinct_doubled_gaps: PositiveInteger
    maximum_numerator_bits: PositiveInteger
    maximum_denominator_bits: PositiveInteger
    canonical_sha256: Sha256Digest
    gershgorin_dyadic_exponent: Literal[300]
    gershgorin_upper_numerator: PositiveInteger
    gershgorin_upper: b227.ExactRational
    square_root_bracket_exponent: Literal[100]
    square_root_upper_numerator: PositiveInteger
    binary_weighted_coupling_norm_upper: b227.ExactRational

    @model_validator(mode="after")
    def exact_weighted_bound_reconstructs(self: Self) -> Self:
        if self.canonical_sha256 != WEIGHTED_GRAM_SHA256:
            raise ValueError("the B254 exact weighted Gram identity drifted")
        gershgorin = Fraction(
            self.gershgorin_upper_numerator,
            1 << GERSHGORIN_DYADIC_EXPONENT,
        )
        if self.gershgorin_upper.as_fraction() != gershgorin:
            raise ValueError("the B254 weighted Gershgorin dyadic does not reconstruct")
        root = Fraction(self.square_root_upper_numerator, 1 << ROOT_BRACKET_EXPONENT)
        if self.binary_weighted_coupling_norm_upper.as_fraction() != root:
            raise ValueError("the B254 weighted coupling root does not reconstruct")
        if root * root < gershgorin:
            raise ValueError("the B254 weighted root is not an upper bound")
        predecessor = Fraction(self.square_root_upper_numerator - 1, 1 << ROOT_BRACKET_EXPONENT)
        if predecessor * predecessor >= gershgorin:
            raise ValueError("the B254 weighted root is not minimal")
        return self


class AnalyticCouplingEvidence(_B254Model):
    binary_weighted_coupling_norm_upper: b227.ExactRational
    retained_operator_bridge_upper: b227.ExactRational
    exterior_operator_bridge_upper: b227.ExactRational
    square_root_two_thirds_upper: b227.ExactRational
    weighted_analytic_coupling_norm_upper: b227.ExactRational
    weighted_coupling_cap: b227.ExactRational

    @model_validator(mode="after")
    def analytic_coupling_reconstructs(self: Self) -> Self:
        binary = self.binary_weighted_coupling_norm_upper.as_fraction()
        bridge = (
            self.retained_operator_bridge_upper.as_fraction()
            + self.exterior_operator_bridge_upper.as_fraction()
        )
        rho = self.square_root_two_thirds_upper.as_fraction()
        expected = binary + rho * bridge
        if rho * rho < GAP_INVERSE_SQUARED_FACTOR:
            raise ValueError("the B254 square-root-two-thirds bracket failed")
        if self.weighted_analytic_coupling_norm_upper.as_fraction() != expected:
            raise ValueError("the B254 analytic weighted coupling does not reconstruct")
        if self.weighted_coupling_cap.as_fraction() != WEIGHTED_COUPLING_CAP:
            raise ValueError("the B254 weighted coupling cap drifted")
        if expected >= WEIGHTED_COUPLING_CAP:
            raise ValueError("the B254 weighted coupling acceptance gate failed")
        return self


class VectorFieldCoefficientEvidence(_B254Model):
    head_cutoff: Literal[768]
    binary_head_l1_upper: b227.ExactRational
    sample_zero_moment_upper: b227.ExactRational
    sample_first_over_shift_moment_upper: b227.ExactRational
    heat_zero_moment_upper: b227.ExactRational
    heat_first_over_shift_moment_upper: b227.ExactRational
    alias_zero_moment_upper: b227.ExactRational
    alias_first_over_shift_moment_upper: b227.ExactRational
    tail_zero_moment_upper: b227.ExactRational
    tail_first_over_shift_moment_upper: b227.ExactRational
    analytic_bridge_upper: b227.ExactRational
    negative_horizontal_reflection_factor: Literal[2]
    vector_field_fourier_upper: b227.ExactRational
    intermediate_cap: b227.ExactRational
    acceptance_cap: b227.ExactRational
    no_floating_modulus_premise: Literal[True]

    @model_validator(mode="after")
    def coefficient_bound_reconstructs(self: Self) -> Self:
        components = (
            self.sample_zero_moment_upper.as_fraction(),
            self.sample_first_over_shift_moment_upper.as_fraction(),
            self.heat_zero_moment_upper.as_fraction(),
            self.heat_first_over_shift_moment_upper.as_fraction(),
            self.alias_zero_moment_upper.as_fraction(),
            self.alias_first_over_shift_moment_upper.as_fraction(),
            self.tail_zero_moment_upper.as_fraction(),
            self.tail_first_over_shift_moment_upper.as_fraction(),
        )
        bridge = sum(components, start=Fraction())
        if self.analytic_bridge_upper.as_fraction() != bridge:
            raise ValueError("the B254 coefficient bridge does not reconstruct")
        expected = NEGATIVE_HORIZONTAL_REFLECTION_FACTOR * (
            self.binary_head_l1_upper.as_fraction() + bridge
        )
        if self.vector_field_fourier_upper.as_fraction() != expected:
            raise ValueError("the B254 vector-field Fourier bound does not reconstruct")
        if self.intermediate_cap.as_fraction() != VECTOR_FIELD_INTERMEDIATE_CAP:
            raise ValueError("the B254 vector-field intermediate cap drifted")
        if self.acceptance_cap.as_fraction() != VECTOR_FIELD_CAP:
            raise ValueError("the B254 vector-field acceptance cap drifted")
        if bridge >= PROFILE_BRIDGE_CAP:
            raise ValueError("the B254 coefficient-level analytic bridge gate failed")
        if expected >= VECTOR_FIELD_INTERMEDIATE_CAP or expected >= VECTOR_FIELD_CAP:
            raise ValueError("the B254 vector-field coefficient gate failed")
        return self


class H2InverseEvidence(_B254Model):
    h2_norm: Literal["norm((I-Delta)u)_L2"]
    forward_block_equations: Literal[
        "y=(Bstar)^-1(sQ-Kx)_and_Fstar*x=sP+Kstar*(Bstar)^-1*sQ"
    ]
    beta: b227.ExactRational
    feshbach_inverse_norm_upper: b227.ExactRational
    high_inverse_norm_upper: b227.ExactRational
    unweighted_coupling_norm_upper: b227.ExactRational
    weighted_coupling_norm_upper: b227.ExactRational
    vector_field_fourier_upper: b227.ExactRational
    square_root_two_thirds_upper: b227.ExactRational
    square_root_eight_thirds_upper: b227.ExactRational
    high_to_low_response_upper: b227.ExactRational
    high_source_h2_upper: b227.ExactRational
    low_source_h2_upper: b227.ExactRational
    p_input_h2_upper: b227.ExactRational
    q_input_h2_upper: b227.ExactRational
    frozen_streamwise_h2_inverse_norm_upper: b227.ExactRational
    h2_inverse_cap: b227.ExactRational

    @model_validator(mode="after")
    def h2_inverse_reconstructs(self: Self) -> Self:
        beta = self.beta.as_fraction()
        a = self.feshbach_inverse_norm_upper.as_fraction()
        b = self.high_inverse_norm_upper.as_fraction()
        k = self.unweighted_coupling_norm_upper.as_fraction()
        c = self.weighted_coupling_norm_upper.as_fraction()
        q = self.vector_field_fourier_upper.as_fraction()
        rho = self.square_root_two_thirds_upper.as_fraction()
        sigma = self.square_root_eight_thirds_upper.as_fraction()
        if beta != EXACT_BETA or b != Fraction(2, 3 * beta):
            raise ValueError("the B254 elliptic inverse inputs drifted")
        if rho * rho < GAP_INVERSE_SQUARED_FACTOR:
            raise ValueError("the B254 rho bracket failed")
        if sigma * sigma < GRADIENT_SQUARED_FACTOR:
            raise ValueError("the B254 sigma bracket failed")
        d = rho * c / beta
        if self.high_to_low_response_upper.as_fraction() != d:
            raise ValueError("the B254 high-to-low response bound drifted")
        c_q = 1 / beta + GRADIENT_GAP_PRODUCT * q / beta**2 + HIGH_H2_SHIFT * b
        c_k = (
            k / beta
            + sigma * q * c / beta**2
            + HIGH_H2_SHIFT * rho * c / beta
        )
        if self.high_source_h2_upper.as_fraction() != c_q:
            raise ValueError("the B254 high-source H2 constant drifted")
        if self.low_source_h2_upper.as_fraction() != c_k:
            raise ValueError("the B254 low-source H2 constant drifted")
        a_p = (LOW_H2_MULTIPLIER + c_k) * a
        a_q = c_q + (LOW_H2_MULTIPLIER + c_k) * a * d
        if self.p_input_h2_upper.as_fraction() != a_p:
            raise ValueError("the B254 P-input H2 constant drifted")
        if self.q_input_h2_upper.as_fraction() != a_q:
            raise ValueError("the B254 Q-input H2 constant drifted")
        c_2 = a_p + a_q
        if self.frozen_streamwise_h2_inverse_norm_upper.as_fraction() != c_2:
            raise ValueError("the B254 H2 inverse bound does not reconstruct")
        if self.h2_inverse_cap.as_fraction() != H2_INVERSE_CAP or c_2 >= H2_INVERSE_CAP:
            raise ValueError("the B254 H2 inverse acceptance gate failed")
        return self


class TruthBoundary(_B254Model):
    exact_weighted_low_to_high_gram_certified: Literal[True]
    vector_field_coefficient_bound_certified: Literal[True]
    frozen_streamwise_l2_to_h2_inverse_certified: Literal[True]
    selected_external_source_frozen: Literal[False]
    selected_source_response_enclosed: Literal[False]
    other_stationary_equations_solved: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B254Payload(_B254Model):
    dependencies: DependencyLedger
    weighted_gram: WeightedGramEvidence
    analytic_coupling: AnalyticCouplingEvidence
    coefficients: VectorFieldCoefficientEvidence
    inverse: H2InverseEvidence
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B254 frozen payload identity drifted")
        return self


class B254FrozenStreamwiseH2InverseReport(_B254Model):
    schema_version: Literal["b254-frozen-streamwise-h2-inverse-v1"]
    verdict: Literal["FROZEN_STREAMWISE_L2_TO_H2_INVERSE_BOUND_CERTIFIED"]
    payload: B254Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B254 payload digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _row_action_values(
    output_n: SignedInteger,
    output_m: SignedInteger,
    profiles: tuple[GaussianIntegerVector, GaussianIntegerVector, GaussianIntegerVector],
) -> tuple[GaussianInteger, ...]:
    row: list[GaussianInteger] = []
    for input_n, input_m in b233.LOW_MODES:
        horizontal_shift = output_n - input_n
        if horizontal_shift not in b253.PLANAR_SHIFTS:
            row.append((0, 0))
            continue
        vertical_shift = b253._wrapped_vertical_shift(output_m, input_m)
        numerator = ACTION_SCALE * input_n * vertical_shift
        if numerator % horizontal_shift:
            raise ArithmeticError("the B254 action denominator did not clear")
        multiplier = ACTION_SCALE * input_m - numerator // horizontal_shift
        row.append(
            b253._scaled_action_value(
                profiles[abs(horizontal_shift) - 1][vertical_shift % b242.VERTICAL_GRID],
                multiplier,
            )
        )
    return tuple(row)


@cache
def exact_coupling_accumulators() -> tuple[
    tuple[IntegerUpperTriangle, IntegerUpperTriangle], GapAccumulators
]:
    if min(mode[0] for mode in b233.LOW_MODES) + min(b253.PLANAR_SHIFTS) != (
        OUTPUT_HORIZONTAL_LOWER
    ):
        raise ArithmeticError("the B254 lower horizontal output edge drifted")
    if max(mode[0] for mode in b233.LOW_MODES) + max(b253.PLANAR_SHIFTS) != (
        OUTPUT_HORIZONTAL_UPPER
    ):
        raise ArithmeticError("the B254 upper horizontal output edge drifted")
    profiles = b253._integer_profiles()
    unweighted_real = [0] * UPPER_TRIANGLE_ENTRIES
    unweighted_imaginary = [0] * UPPER_TRIANGLE_ENTRIES
    by_gap: GapAccumulators = {}
    for output_n in range(OUTPUT_HORIZONTAL_LOWER, OUTPUT_HORIZONTAL_UPPER + 1):
        for output_m in range(SIGNED_VERTICAL_LOWER, SIGNED_VERTICAL_UPPER + 1):
            output = (output_n, output_m)
            if not b253._is_high_output(output):
                continue
            row = _row_action_values(output_n, output_m, profiles)
            if not any(real or imaginary for real, imaginary in row):
                continue
            doubled_gap = 2 * output_n * output_n + 2 * output_m * output_m - 5
            if doubled_gap < 3:
                raise ArithmeticError("the B254 high-output spectral gap failed")
            gap_real, gap_imaginary = by_gap.setdefault(
                doubled_gap,
                ([0] * UPPER_TRIANGLE_ENTRIES, [0] * UPPER_TRIANGLE_ENTRIES),
            )
            entry = 0
            for left in range(LOW_DIMENSION):
                left_real, left_imaginary = row[left]
                for right in range(left, LOW_DIMENSION):
                    right_real, right_imaginary = row[right]
                    real = left_real * right_real + left_imaginary * right_imaginary
                    imaginary = left_real * right_imaginary - left_imaginary * right_real
                    unweighted_real[entry] += real
                    unweighted_imaginary[entry] += imaginary
                    gap_real[entry] += real
                    gap_imaginary[entry] += imaginary
                    entry += 1
    unweighted = (tuple(unweighted_real), tuple(unweighted_imaginary))
    if unweighted != b253.exact_binary_coupling_gram():
        raise ArithmeticError("the B254 row census does not reconstruct the B253 Gram")
    return unweighted, by_gap


@cache
def exact_weighted_binary_coupling_gram() -> WeightedGram:
    _, by_gap = exact_coupling_accumulators()
    scale = Fraction(1, WEIGHTED_GRAM_DENOMINATOR * (1 << -GRAM_EXPONENT))
    real_upper: list[ExactScalar] = []
    imaginary_upper: list[ExactScalar] = []
    for entry in range(UPPER_TRIANGLE_ENTRIES):
        real = sum(
            (Fraction(values[0][entry], gap) for gap, values in by_gap.items()),
            start=Fraction(),
        )
        imaginary = sum(
            (Fraction(values[1][entry], gap) for gap, values in by_gap.items()),
            start=Fraction(),
        )
        real_upper.append(scale * real)
        imaginary_upper.append(scale * imaginary)
    entry = 0
    for left in range(LOW_DIMENSION):
        for right in range(left, LOW_DIMENSION):
            if left == right and imaginary_upper[entry] != 0:
                raise ArithmeticError("the B254 exact weighted Gram diagonal is not real")
            entry += 1
    return tuple(real_upper), tuple(imaginary_upper)


def _canonical_weighted_gram_blob(gram: WeightedGram) -> bytes:
    encoded = bytearray(WEIGHTED_GRAM_MAGIC)
    encoded.extend(
        (
            f"{COEFFICIENT_EXPONENT},{GRAM_EXPONENT},{ACTION_SCALE},"
            f"{WEIGHTED_GRAM_DENOMINATOR},{LOW_DIMENSION}\n"
        ).encode()
    )
    for real, imaginary in zip(gram[0], gram[1], strict=True):
        for value in (
            real.numerator,
            real.denominator,
            imaginary.numerator,
            imaginary.denominator,
        ):
            magnitude = abs(value)
            width = max(1, (magnitude.bit_length() + 7) // 8)
            encoded.extend(b"-" if value < 0 else b"+")
            encoded.extend(struct.pack(">I", width))
            encoded.extend(magnitude.to_bytes(width, "big"))
    return bytes(encoded)


def _gershgorin_upper(gram: WeightedGram) -> ExactScalar:
    real = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    imaginary = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    entry = 0
    for left in range(LOW_DIMENSION):
        for right in range(left, LOW_DIMENSION):
            real[left][right] = gram[0][entry]
            real[right][left] = gram[0][entry]
            imaginary[left][right] = gram[1][entry]
            imaginary[right][left] = -gram[1][entry]
            entry += 1
    rows = []
    for row in range(LOW_DIMENSION):
        radius = sum(
            (
                abs(real[row][column]) + abs(imaginary[row][column])
                for column in range(LOW_DIMENSION)
                if column != row
            ),
            start=Fraction(),
        )
        rows.append(real[row][row] + radius)
    upper = max(rows)
    if upper <= 0:
        raise ArithmeticError("the B254 weighted Gershgorin bound is not positive")
    return upper


def _ceil_sqrt_fraction(value: ExactScalar, exponent: NonnegativeInteger) -> PositiveInteger:
    scaled_numerator = value.numerator << (2 * exponent)
    quotient, remainder = divmod(scaled_numerator, value.denominator)
    integer_ceiling = quotient + bool(remainder)
    root = math.isqrt(integer_ceiling)
    if root * root < integer_ceiling:
        root += 1
    if root <= 0:
        raise ArithmeticError("the B254 rational square-root upper bound is not positive")
    return root


def _ceil_dyadic_fraction(value: ExactScalar, exponent: NonnegativeInteger) -> PositiveInteger:
    quotient, remainder = divmod(value.numerator << exponent, value.denominator)
    upper = quotient + bool(remainder)
    if upper <= 0:
        raise ArithmeticError("the B254 dyadic upper bound is not positive")
    return upper


@cache
def exact_binary_profile_l1_head() -> ExactScalar:
    total = Fraction()
    for shift, profile in enumerate(b253._integer_profiles(), start=1):
        for frequency in range(-PROFILE_HEAD_CUTOFF, PROFILE_HEAD_CUTOFF + 1):
            real, imaginary = profile[frequency % b242.VERTICAL_GRID]
            total += (1 + Fraction(abs(frequency), shift)) * (
                abs(real) + abs(imaginary)
            )
    return total / (1 << -COEFFICIENT_EXPONENT)


@cache
def _load_upstream_reports() -> tuple[
    b252.B252DirectedFixedResponseReport,
    b253.B253FrozenStreamwiseL2InverseReport,
]:
    b252_report = b252.B252DirectedFixedResponseReport.model_validate_json(
        B252_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    b252._require_external_artifacts(b252_report, b252.HULL_PATH)
    b253_report = b253.B253FrozenStreamwiseL2InverseReport.model_validate_json(
        B253_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    return b252_report, b253_report


def _coefficient_bridge_components(
    report: b252.B252DirectedFixedResponseReport,
) -> tuple[ExactScalar, ...]:
    bridge = report.payload.analytic_bridge
    if bridge.action_cutoff != PROFILE_HEAD_CUTOFF:
        raise ArithmeticError("the B254 coefficient cutoff drifted")
    if not bridge.sample_tail_heat_alias_all_included or bridge.b249_erroneous_divisor_30_used:
        raise ArithmeticError("the B254 upstream coefficient bridge is incomplete")
    return (
        bridge.action_sample_zero_moment.as_fraction(),
        bridge.action_sample_first_over_shift_moment.as_fraction(),
        bridge.action_heat_zero_moment.as_fraction(),
        bridge.action_heat_first_over_shift_moment.as_fraction(),
        bridge.action_alias_zero_moment.as_fraction(),
        bridge.action_alias_first_over_shift_moment.as_fraction(),
        bridge.action_tail_zero_moment.as_fraction(),
        bridge.action_tail_first_over_shift_moment.as_fraction(),
    )


def build_b254_frozen_streamwise_h2_inverse() -> B254FrozenStreamwiseH2InverseReport:
    low_modes = (
        b233.LOW_MODES[0],
        b233.LOW_MODES[1],
        b233.LOW_MODES[2],
        b233.LOW_MODES[3],
        b233.LOW_MODES[4],
        b233.LOW_MODES[5],
        b233.LOW_MODES[6],
        b233.LOW_MODES[7],
    )
    gram = exact_weighted_binary_coupling_gram()
    gram_digest = hashlib.sha256(_canonical_weighted_gram_blob(gram)).hexdigest()
    exact_gershgorin = _gershgorin_upper(gram)
    gershgorin_numerator = _ceil_dyadic_fraction(
        exact_gershgorin,
        GERSHGORIN_DYADIC_EXPONENT,
    )
    gershgorin = Fraction(gershgorin_numerator, 1 << GERSHGORIN_DYADIC_EXPONENT)
    weighted_root_numerator = _ceil_sqrt_fraction(gershgorin, ROOT_BRACKET_EXPONENT)
    binary_c = Fraction(weighted_root_numerator, 1 << ROOT_BRACKET_EXPONENT)
    _, gap_accumulators = exact_coupling_accumulators()
    b252_report, b253_report = _load_upstream_reports()
    retained_bridge = (
        b253_report.payload.coupling.b242_retained_operator_bridge_upper.as_fraction()
    )
    exterior_bridge = (
        b253_report.payload.coupling.b239_exterior_operator_bridge_upper.as_fraction()
    )
    rho = Fraction(
        _ceil_sqrt_fraction(GAP_INVERSE_SQUARED_FACTOR, ROOT_BRACKET_EXPONENT),
        1 << ROOT_BRACKET_EXPONENT,
    )
    sigma = Fraction(
        _ceil_sqrt_fraction(GRADIENT_SQUARED_FACTOR, ROOT_BRACKET_EXPONENT),
        1 << ROOT_BRACKET_EXPONENT,
    )
    analytic_c = binary_c + rho * (retained_bridge + exterior_bridge)
    coefficient_components = _coefficient_bridge_components(b252_report)
    coefficient_bridge = sum(coefficient_components, start=Fraction())
    binary_head = exact_binary_profile_l1_head()
    vector_field_q = NEGATIVE_HORIZONTAL_REFLECTION_FACTOR * (
        binary_head + coefficient_bridge
    )
    a = b253_report.payload.inverse.feshbach_inverse_norm_upper.as_fraction()
    b = b253_report.payload.inverse.high_inverse_norm_upper.as_fraction()
    k = b253_report.payload.coupling.analytic_coupling_norm_upper.as_fraction()
    d = rho * analytic_c / EXACT_BETA
    c_q = (
        1 / EXACT_BETA
        + GRADIENT_GAP_PRODUCT * vector_field_q / EXACT_BETA**2
        + HIGH_H2_SHIFT * b
    )
    c_k = (
        k / EXACT_BETA
        + sigma * vector_field_q * analytic_c / EXACT_BETA**2
        + HIGH_H2_SHIFT * rho * analytic_c / EXACT_BETA
    )
    a_p = (LOW_H2_MULTIPLIER + c_k) * a
    a_q = c_q + (LOW_H2_MULTIPLIER + c_k) * a * d
    c_2 = a_p + a_q
    weighted_gram_evidence = WeightedGramEvidence(
        low_modes=low_modes,
        signed_vertical_lower=SIGNED_VERTICAL_LOWER,
        signed_vertical_upper=SIGNED_VERTICAL_UPPER,
        mean_zero_and_low_outputs_removed=True,
        cyclic_vertical_wrap_used=True,
        output_mode_used_for_spectral_weight=True,
        coefficient_common_exponent=COEFFICIENT_EXPONENT,
        action_scale=ACTION_SCALE,
        gram_common_exponent=GRAM_EXPONENT,
        weighted_gram_denominator=WEIGHTED_GRAM_DENOMINATOR,
        upper_triangle_entries=UPPER_TRIANGLE_ENTRIES,
        distinct_doubled_gaps=len(gap_accumulators),
        maximum_numerator_bits=max(
            value.numerator.bit_length() for values in gram for value in values
        ),
        maximum_denominator_bits=max(
            value.denominator.bit_length() for values in gram for value in values
        ),
        canonical_sha256=gram_digest,
        gershgorin_dyadic_exponent=GERSHGORIN_DYADIC_EXPONENT,
        gershgorin_upper_numerator=gershgorin_numerator,
        gershgorin_upper=b227.ExactRational.from_fraction(gershgorin),
        square_root_bracket_exponent=ROOT_BRACKET_EXPONENT,
        square_root_upper_numerator=weighted_root_numerator,
        binary_weighted_coupling_norm_upper=b227.ExactRational.from_fraction(binary_c),
    )
    analytic_coupling = AnalyticCouplingEvidence(
        binary_weighted_coupling_norm_upper=b227.ExactRational.from_fraction(binary_c),
        retained_operator_bridge_upper=b227.ExactRational.from_fraction(retained_bridge),
        exterior_operator_bridge_upper=b227.ExactRational.from_fraction(exterior_bridge),
        square_root_two_thirds_upper=b227.ExactRational.from_fraction(rho),
        weighted_analytic_coupling_norm_upper=b227.ExactRational.from_fraction(analytic_c),
        weighted_coupling_cap=b227.ExactRational.from_fraction(WEIGHTED_COUPLING_CAP),
    )
    coefficients = VectorFieldCoefficientEvidence(
        head_cutoff=PROFILE_HEAD_CUTOFF,
        binary_head_l1_upper=b227.ExactRational.from_fraction(binary_head),
        sample_zero_moment_upper=b227.ExactRational.from_fraction(coefficient_components[0]),
        sample_first_over_shift_moment_upper=b227.ExactRational.from_fraction(
            coefficient_components[1]
        ),
        heat_zero_moment_upper=b227.ExactRational.from_fraction(coefficient_components[2]),
        heat_first_over_shift_moment_upper=b227.ExactRational.from_fraction(
            coefficient_components[3]
        ),
        alias_zero_moment_upper=b227.ExactRational.from_fraction(coefficient_components[4]),
        alias_first_over_shift_moment_upper=b227.ExactRational.from_fraction(
            coefficient_components[5]
        ),
        tail_zero_moment_upper=b227.ExactRational.from_fraction(coefficient_components[6]),
        tail_first_over_shift_moment_upper=b227.ExactRational.from_fraction(
            coefficient_components[7]
        ),
        analytic_bridge_upper=b227.ExactRational.from_fraction(coefficient_bridge),
        negative_horizontal_reflection_factor=NEGATIVE_HORIZONTAL_REFLECTION_FACTOR,
        vector_field_fourier_upper=b227.ExactRational.from_fraction(vector_field_q),
        intermediate_cap=b227.ExactRational.from_fraction(VECTOR_FIELD_INTERMEDIATE_CAP),
        acceptance_cap=b227.ExactRational.from_fraction(VECTOR_FIELD_CAP),
        no_floating_modulus_premise=True,
    )
    inverse = H2InverseEvidence(
        h2_norm="norm((I-Delta)u)_L2",
        forward_block_equations=(
            "y=(Bstar)^-1(sQ-Kx)_and_Fstar*x=sP+Kstar*(Bstar)^-1*sQ"
        ),
        beta=b227.ExactRational.from_fraction(EXACT_BETA),
        feshbach_inverse_norm_upper=b227.ExactRational.from_fraction(a),
        high_inverse_norm_upper=b227.ExactRational.from_fraction(b),
        unweighted_coupling_norm_upper=b227.ExactRational.from_fraction(k),
        weighted_coupling_norm_upper=b227.ExactRational.from_fraction(analytic_c),
        vector_field_fourier_upper=b227.ExactRational.from_fraction(vector_field_q),
        square_root_two_thirds_upper=b227.ExactRational.from_fraction(rho),
        square_root_eight_thirds_upper=b227.ExactRational.from_fraction(sigma),
        high_to_low_response_upper=b227.ExactRational.from_fraction(d),
        high_source_h2_upper=b227.ExactRational.from_fraction(c_q),
        low_source_h2_upper=b227.ExactRational.from_fraction(c_k),
        p_input_h2_upper=b227.ExactRational.from_fraction(a_p),
        q_input_h2_upper=b227.ExactRational.from_fraction(a_q),
        frozen_streamwise_h2_inverse_norm_upper=b227.ExactRational.from_fraction(c_2),
        h2_inverse_cap=b227.ExactRational.from_fraction(H2_INVERSE_CAP),
    )
    payload = B254Payload(
        dependencies=DependencyLedger(
            plan_sha256=PLAN_SHA256,
            proof_sha256=PROOF_SHA256,
            b252_source_sha256=B252_SOURCE_SHA256,
            b252_report_sha256=B252_REPORT_SHA256,
            b253_source_sha256=B253_SOURCE_SHA256,
            b253_report_sha256=B253_REPORT_SHA256,
            binary_profile_shift_one_sha256=b242.BINARY_PROFILE_SHA256[1],
            binary_profile_shift_two_sha256=b242.BINARY_PROFILE_SHA256[2],
            binary_profile_shift_three_sha256=b242.BINARY_PROFILE_SHA256[3],
        ),
        weighted_gram=weighted_gram_evidence,
        analytic_coupling=analytic_coupling,
        coefficients=coefficients,
        inverse=inverse,
        truth=TruthBoundary(
            exact_weighted_low_to_high_gram_certified=True,
            vector_field_coefficient_bound_certified=True,
            frozen_streamwise_l2_to_h2_inverse_certified=True,
            selected_external_source_frozen=False,
            selected_source_response_enclosed=False,
            other_stationary_equations_solved=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B254FrozenStreamwiseH2InverseReport(
        schema_version="b254-frozen-streamwise-h2-inverse-v1",
        verdict="FROZEN_STREAMWISE_L2_TO_H2_INVERSE_BOUND_CERTIFIED",
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def write_report(path: Path = REPORT_PATH) -> B254FrozenStreamwiseH2InverseReport:
    report = build_b254_frozen_streamwise_h2_inverse()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def verify_report(path: Path = REPORT_PATH) -> B254FrozenStreamwiseH2InverseReport:
    persisted = B254FrozenStreamwiseH2InverseReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = build_b254_frozen_streamwise_h2_inverse()
    if persisted != rebuilt:
        raise ValueError("the persisted B254 report does not equal a fresh reconstruction")
    if path.read_text(encoding="utf-8") != rebuilt.model_dump_json(indent=2) + "\n":
        raise ValueError("the persisted B254 report bytes are not canonical")
    return persisted


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B254 frozen streamwise L2-to-H2 inverse report"
    )
    parser.add_argument("output", nargs="?", type=Path, default=REPORT_PATH)
    arguments = parser.parse_args()
    report = write_report(arguments.output)
    LOGGER.info(
        "wrote %s with H2 inverse bound %s",
        arguments.output,
        report.payload.inverse.frozen_streamwise_h2_inverse_norm_upper,
    )


if __name__ == "__main__":
    main()
