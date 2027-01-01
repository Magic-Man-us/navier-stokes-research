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
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b252_directed_fixed_response_endpoint as b252
from ns_persistence.types import Sha256Digest

type GaussianInteger = tuple[int, int]
type GaussianIntegerVector = tuple[GaussianInteger, ...]
type ExactGram = tuple[tuple[int, ...], tuple[int, ...]]
type BinaryCoefficient = float

NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b253-frozen-streamwise-response-enclosure-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b253-frozen-streamwise-l2-inverse.md"
B239_REPORT_PATH = ROOT / "research/runs/b239-analytic-vertical-tail/b239-certificate.json"
B242_REPORT_PATH = (
    ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json"
)
B252_REPORT_PATH = ROOT / "research/runs/b252-directed-fixed-response-endpoint/b252-report.json"
REPORT_PATH = ROOT / "research/runs/b253-frozen-streamwise-l2-inverse/b253-report.json"

PLAN_SHA256: Sha256Digest = "d795b68839491fd94f6b7ee9f9db16749f334e133d2bc3d17c03519f4cd1599e"
PROOF_SHA256: Sha256Digest = "6d0d3fb81089bb21b0ec9b290f12e276b6ed16f589f72fb8a9b436945608e6cb"
B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B239_SOURCE_SHA256: Sha256Digest = (
    "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"
)
B239_REPORT_SHA256: Sha256Digest = (
    "8a266eb3e633f86d091aa427a0367ec4fdb937bcd70c5f6bffe68a82e724ce6d"
)
B242_SOURCE_SHA256: Sha256Digest = (
    "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"
)
B242_REPORT_SHA256: Sha256Digest = (
    "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
)
B252_SOURCE_SHA256: Sha256Digest = (
    "6aeac28d30970dcd31a50b7e20700fabf97eaa33b1b71ff5351ea3a6de7b19cd"
)
B252_REPORT_SHA256: Sha256Digest = (
    "2c44c842ac946e84ba97158bc3ee247ccab0edad04a3c3f39edf834d9a74a661"
)

LOW_DIMENSION: Literal[8] = 8
UPPER_TRIANGLE_ENTRIES: Literal[36] = 36
COEFFICIENT_EXPONENT: Literal[-141] = -141
GRAM_EXPONENT: Literal[-282] = -282
ACTION_SCALE: Literal[6] = 6
GRAM_DENOMINATOR: Literal[36] = 36
ROOT_BRACKET_EXPONENT: Literal[100] = 100
BRIDGE_CAP = Fraction(5, 10**12)
COUPLING_CAP = Fraction(1, 200)
L2_INVERSE_CAP = Fraction(10**21)
SIGNED_VERTICAL_LOWER: Literal[-4096] = -4096
SIGNED_VERTICAL_UPPER: Literal[4095] = 4095
PLANAR_SHIFTS: tuple[Literal[-3, -2, -1, 1, 2, 3], ...] = (-3, -2, -1, 1, 2, 3)
SERIALIZATION_MAGIC = b"B253-exact-low-to-high-coupling-Gram-v1\0"
SERIALIZED_INTEGER_BYTES: Literal[64] = 64
GRAM_SHA256: Sha256Digest = "4178631a8a6e50a5e60d09b1420feb617719fb6125cf0e6135d55bee8fdc6168"
PAYLOAD_SHA256: Sha256Digest = "a081f308f51657308cd8d56f78fa9be46c729dc92ea65ef83a884af0eb0ec099"
LOGGER = logging.getLogger(__name__)


class _B253Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B253Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b233_source_sha256: Sha256Digest
    b239_source_sha256: Sha256Digest
    b239_report_sha256: Sha256Digest
    b242_source_sha256: Sha256Digest
    b242_report_sha256: Sha256Digest
    b252_source_sha256: Sha256Digest
    b252_report_sha256: Sha256Digest
    binary_profile_shift_one_sha256: Sha256Digest
    binary_profile_shift_two_sha256: Sha256Digest
    binary_profile_shift_three_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (Path(b233.__file__), B233_SOURCE_SHA256, self.b233_source_sha256),
            (Path(b239.__file__), B239_SOURCE_SHA256, self.b239_source_sha256),
            (B239_REPORT_PATH, B239_REPORT_SHA256, self.b239_report_sha256),
            (Path(b242.__file__), B242_SOURCE_SHA256, self.b242_source_sha256),
            (B242_REPORT_PATH, B242_REPORT_SHA256, self.b242_report_sha256),
            (Path(b252.__file__), B252_SOURCE_SHA256, self.b252_source_sha256),
            (B252_REPORT_PATH, B252_REPORT_SHA256, self.b252_report_sha256),
        )
        if any(
            recorded != frozen or _sha256(path) != frozen for path, frozen, recorded in expected
        ):
            raise ValueError("the B253 dependency ledger drifted")
        observed_profiles = (
            self.binary_profile_shift_one_sha256,
            self.binary_profile_shift_two_sha256,
            self.binary_profile_shift_three_sha256,
        )
        expected_profiles = tuple(b242.BINARY_PROFILE_SHA256[shift] for shift in (1, 2, 3))
        if observed_profiles != expected_profiles:
            raise ValueError("the B253 binary profile identities drifted")
        return self


class ExactGramEvidence(_B253Model):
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
    planar_shifts: tuple[Literal[-3, -2, -1, 1, 2, 3], ...]
    signed_vertical_lower: Literal[-4096]
    signed_vertical_upper: Literal[4095]
    mean_zero_and_low_outputs_removed: Literal[True]
    coefficient_common_exponent: Literal[-141]
    action_scale: Literal[6]
    gram_common_exponent: Literal[-282]
    gram_denominator: Literal[36]
    upper_triangle_entries: Literal[36]
    maximum_numerator_bits: PositiveInteger
    canonical_sha256: Sha256Digest
    gershgorin_upper_numerator: PositiveInteger
    gershgorin_upper: b227.ExactRational
    square_root_bracket_exponent: Literal[100]
    square_root_upper_numerator: PositiveInteger
    binary_coupling_norm_upper: b227.ExactRational

    @model_validator(mode="after")
    def exact_bounds_reconstruct(self: Self) -> Self:
        if self.canonical_sha256 != GRAM_SHA256:
            raise ValueError("the B253 exact coupling Gram identity drifted")
        expected_gershgorin = Fraction(
            self.gershgorin_upper_numerator,
            GRAM_DENOMINATOR * (1 << -GRAM_EXPONENT),
        )
        if self.gershgorin_upper.as_fraction() != expected_gershgorin:
            raise ValueError("the B253 Gershgorin bound does not reconstruct")
        root_upper = Fraction(self.square_root_upper_numerator, 1 << ROOT_BRACKET_EXPONENT)
        if self.binary_coupling_norm_upper.as_fraction() != root_upper:
            raise ValueError("the B253 binary coupling bound does not reconstruct")
        if root_upper * root_upper < expected_gershgorin:
            raise ValueError("the B253 rational square-root bracket is not an upper bound")
        predecessor = Fraction(self.square_root_upper_numerator - 1, 1 << ROOT_BRACKET_EXPONENT)
        if predecessor * predecessor >= expected_gershgorin:
            raise ValueError("the B253 rational square-root bracket is not minimal")
        return self


class CouplingBound(_B253Model):
    binary_coupling_norm_upper: b227.ExactRational
    b242_retained_operator_bridge_upper: b227.ExactRational
    b239_exterior_operator_bridge_upper: b227.ExactRational
    analytic_coupling_norm_upper: b227.ExactRational
    spectral_gap: Literal["3/2"]
    square_root_two_thirds_upper: b227.ExactRational
    weighted_coupling_norm_upper: b227.ExactRational

    @model_validator(mode="after")
    def coupling_bounds_reconstruct(self: Self) -> Self:
        bridge = (
            self.b242_retained_operator_bridge_upper.as_fraction()
            + self.b239_exterior_operator_bridge_upper.as_fraction()
        )
        expected_k = self.binary_coupling_norm_upper.as_fraction() + bridge
        if self.analytic_coupling_norm_upper.as_fraction() != expected_k:
            raise ValueError("the B253 analytic coupling bound does not reconstruct")
        rho = self.square_root_two_thirds_upper.as_fraction()
        if rho * rho < Fraction(2, 3):
            raise ValueError("the B253 spectral-gap square-root bracket failed")
        if self.weighted_coupling_norm_upper.as_fraction() != rho * expected_k:
            raise ValueError("the B253 weighted coupling bound does not reconstruct")
        if bridge >= BRIDGE_CAP or expected_k >= COUPLING_CAP:
            raise ValueError("the B253 coupling acceptance gate failed")
        return self


class InverseBound(_B253Model):
    feshbach_accretivity_lower: b227.ExactRational
    feshbach_inverse_norm_upper: b227.ExactRational
    high_inverse_norm_upper: b227.ExactRational
    analytic_coupling_norm_upper: b227.ExactRational
    first_block_row_sum_upper: b227.ExactRational
    second_block_row_sum_upper: b227.ExactRational
    frozen_streamwise_l2_inverse_norm_upper: b227.ExactRational

    @model_validator(mode="after")
    def inverse_bound_reconstructs(self: Self) -> Self:
        mu = self.feshbach_accretivity_lower.as_fraction()
        a = self.feshbach_inverse_norm_upper.as_fraction()
        b = self.high_inverse_norm_upper.as_fraction()
        k = self.analytic_coupling_norm_upper.as_fraction()
        if a != 1 / mu or b != Fraction(200_000_000, 3):
            raise ValueError("the B253 block inverse inputs drifted")
        first = a + a * b * k
        second = a * b * k + b + a * b * b * k * k
        if self.first_block_row_sum_upper.as_fraction() != first:
            raise ValueError("the B253 first block row sum does not reconstruct")
        if self.second_block_row_sum_upper.as_fraction() != second:
            raise ValueError("the B253 second block row sum does not reconstruct")
        frozen_inverse = self.frozen_streamwise_l2_inverse_norm_upper.as_fraction()
        if frozen_inverse != max(first, second):
            raise ValueError("the B253 L2 inverse bound does not reconstruct")
        if frozen_inverse >= L2_INVERSE_CAP:
            raise ValueError("the B253 L2 inverse acceptance gate failed")
        return self


class TruthBoundary(_B253Model):
    exact_binary_low_to_high_gram_certified: Literal[True]
    analytic_low_to_high_coupling_norm_certified: Literal[True]
    frozen_streamwise_l2_inverse_norm_certified: Literal[True]
    weighted_gram_refinement_used: Literal[False]
    h2_inverse_norm_certified: Literal[False]
    selected_external_source_frozen: Literal[False]
    selected_source_response_enclosed: Literal[False]
    other_stationary_equations_solved: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B253Payload(_B253Model):
    dependencies: DependencyLedger
    gram: ExactGramEvidence
    coupling: CouplingBound
    inverse: InverseBound
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B253 frozen payload identity drifted")
        return self


class B253FrozenStreamwiseL2InverseReport(_B253Model):
    schema_version: Literal["b253-frozen-streamwise-l2-inverse-v1"]
    verdict: Literal["FROZEN_STREAMWISE_L2_INVERSE_BOUND_CERTIFIED"]
    payload: B253Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B253 payload digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _coefficient_integer(value: BinaryCoefficient) -> int:
    if value == 0.0:
        return 0
    numerator, denominator = value.as_integer_ratio()
    denominator_exponent = denominator.bit_length() - 1
    if denominator != 1 << denominator_exponent or denominator_exponent > -COEFFICIENT_EXPONENT:
        raise ArithmeticError("a B253 binary coefficient escaped the common dyadic scale")
    return numerator << (-COEFFICIENT_EXPONENT - denominator_exponent)


@cache
def _integer_profiles() -> tuple[
    GaussianIntegerVector, GaussianIntegerVector, GaussianIntegerVector
]:
    profile = b242._binary_profile()
    output: list[GaussianIntegerVector] = []
    for shift in (1, 2, 3):
        coefficients = profile.coefficients[shift]
        output.append(
            tuple(
                (
                    _coefficient_integer(float(coefficient.real)),
                    _coefficient_integer(float(coefficient.imag)),
                )
                for coefficient in coefficients
            )
        )
    return output[0], output[1], output[2]


def _scaled_action_value(
    coefficient: GaussianInteger,
    multiplier_times_six: SignedInteger,
) -> GaussianInteger:
    return -multiplier_times_six * coefficient[1], multiplier_times_six * coefficient[0]


def _is_high_output(mode: tuple[SignedInteger, SignedInteger]) -> bool:
    high = mode != (0, 0) and mode not in b233.LOW_MODES
    if high and 2 * mode[0] ** 2 + 2 * mode[1] ** 2 - 5 < 3:
        raise ArithmeticError("a B253 retained high row lost the 3/2 spectral gap")
    return high


def _wrapped_vertical_shift(
    output_frequency: SignedInteger,
    input_frequency: SignedInteger,
) -> SignedInteger:
    return b242.signed_representative(output_frequency - input_frequency)


@cache
def exact_binary_coupling_gram() -> ExactGram:
    profiles = _integer_profiles()
    real_upper: list[int] = []
    imaginary_upper: list[int] = []
    for left, (left_n, left_m) in enumerate(b233.LOW_MODES):
        for right in range(left, LOW_DIMENSION):
            right_n, right_m = b233.LOW_MODES[right]
            real_sum = 0
            imaginary_sum = 0
            for left_shift in PLANAR_SHIFTS:
                output_n = left_n + left_shift
                right_shift = output_n - right_n
                if right_shift not in PLANAR_SHIFTS:
                    continue
                left_profile = profiles[abs(left_shift) - 1]
                right_profile = profiles[abs(right_shift) - 1]
                for output_m in range(SIGNED_VERTICAL_LOWER, SIGNED_VERTICAL_UPPER + 1):
                    output = (output_n, output_m)
                    if not _is_high_output(output):
                        continue
                    left_vertical_shift = _wrapped_vertical_shift(output_m, left_m)
                    right_vertical_shift = _wrapped_vertical_shift(output_m, right_m)
                    left_numerator = ACTION_SCALE * left_n * left_vertical_shift
                    right_numerator = ACTION_SCALE * right_n * right_vertical_shift
                    if left_numerator % left_shift or right_numerator % right_shift:
                        raise ArithmeticError("the B253 action denominator did not clear")
                    left_multiplier = ACTION_SCALE * left_m - left_numerator // left_shift
                    right_multiplier = ACTION_SCALE * right_m - right_numerator // right_shift
                    left_value = _scaled_action_value(
                        left_profile[left_vertical_shift % b242.VERTICAL_GRID],
                        left_multiplier,
                    )
                    right_value = _scaled_action_value(
                        right_profile[right_vertical_shift % b242.VERTICAL_GRID],
                        right_multiplier,
                    )
                    real_sum += left_value[0] * right_value[0] + left_value[1] * right_value[1]
                    imaginary_sum += left_value[0] * right_value[1] - left_value[1] * right_value[0]
            if left == right and imaginary_sum != 0:
                raise ArithmeticError("the B253 exact Gram diagonal is not real")
            real_upper.append(real_sum)
            imaginary_upper.append(imaginary_sum)
    if len(real_upper) != UPPER_TRIANGLE_ENTRIES:
        raise ArithmeticError("the B253 exact Gram census drifted")
    return tuple(real_upper), tuple(imaginary_upper)


def _canonical_gram_blob(gram: ExactGram) -> bytes:
    real, imaginary = gram
    encoded = bytearray(SERIALIZATION_MAGIC)
    encoded.extend(
        struct.pack(">hhHH", COEFFICIENT_EXPONENT, GRAM_EXPONENT, LOW_DIMENSION, GRAM_DENOMINATOR)
    )
    for real_value, imaginary_value in zip(real, imaginary, strict=True):
        if (
            real_value.bit_length() >= 8 * SERIALIZED_INTEGER_BYTES - 1
            or imaginary_value.bit_length() >= 8 * SERIALIZED_INTEGER_BYTES - 1
        ):
            raise ArithmeticError("the B253 Gram serialization is too narrow")
        encoded.extend(real_value.to_bytes(SERIALIZED_INTEGER_BYTES, "big", signed=True))
        encoded.extend(imaginary_value.to_bytes(SERIALIZED_INTEGER_BYTES, "big", signed=True))
    return bytes(encoded)


def _gershgorin_upper_numerator(gram: ExactGram) -> PositiveInteger:
    real_upper, imaginary_upper = gram
    real = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    imaginary = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    entry = 0
    for left in range(LOW_DIMENSION):
        for right in range(left, LOW_DIMENSION):
            real[left][right] = real_upper[entry]
            real[right][left] = real_upper[entry]
            imaginary[left][right] = imaginary_upper[entry]
            imaginary[right][left] = -imaginary_upper[entry]
            entry += 1
    rows = []
    for row in range(LOW_DIMENSION):
        radius = sum(
            abs(real[row][column]) + abs(imaginary[row][column])
            for column in range(LOW_DIMENSION)
            if column != row
        )
        rows.append(real[row][row] + radius)
    upper = max(rows)
    if upper <= 0:
        raise ArithmeticError("the B253 coupling Gram upper bound is not positive")
    return upper


def _ceil_sqrt_fraction(value: Fraction, exponent: NonnegativeInteger) -> PositiveInteger:
    scaled_numerator = value.numerator << (2 * exponent)
    quotient, remainder = divmod(scaled_numerator, value.denominator)
    integer_ceiling = quotient + bool(remainder)
    root = math.isqrt(integer_ceiling)
    if root * root < integer_ceiling:
        root += 1
    if root <= 0:
        raise ArithmeticError("the B253 rational square-root upper bound is not positive")
    return root


def _load_upstream_bounds() -> tuple[Fraction, Fraction, Fraction]:
    b242_report = b242.B242RetainedGridOperatorEnclosureReport.model_validate_json(
        B242_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    b239_report = b239.B239AnalyticVerticalTailCertificate.model_validate_json(
        B239_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    b252_report = b252.B252DirectedFixedResponseReport.model_validate_json(
        B252_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    b252._require_external_artifacts(b252_report, b252.HULL_PATH)
    return (
        b242_report.payload.errors.total_retained_operator_upper.as_fraction(),
        b239_report.mathematics.tail.theorem_upper.as_fraction(),
        b252_report.payload.certificate.certified_lower_bound.as_fraction(),
    )


def build_b253_frozen_streamwise_l2_inverse() -> B253FrozenStreamwiseL2InverseReport:
    if len(b233.LOW_MODES) != LOW_DIMENSION:
        raise ArithmeticError("the B253 low-mode dimension drifted")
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
    gram = exact_binary_coupling_gram()
    gram_blob = _canonical_gram_blob(gram)
    gershgorin_numerator = _gershgorin_upper_numerator(gram)
    gershgorin = Fraction(
        gershgorin_numerator,
        GRAM_DENOMINATOR * (1 << -GRAM_EXPONENT),
    )
    binary_root_numerator = _ceil_sqrt_fraction(gershgorin, ROOT_BRACKET_EXPONENT)
    binary_k = Fraction(binary_root_numerator, 1 << ROOT_BRACKET_EXPONENT)
    retained_bridge, exterior_bridge, mu = _load_upstream_bounds()
    analytic_k = binary_k + retained_bridge + exterior_bridge
    rho_numerator = _ceil_sqrt_fraction(Fraction(2, 3), ROOT_BRACKET_EXPONENT)
    rho = Fraction(rho_numerator, 1 << ROOT_BRACKET_EXPONENT)
    weighted_k = rho * analytic_k
    a = 1 / mu
    b = Fraction(200_000_000, 3)
    first_row = a + a * b * analytic_k
    second_row = a * b * analytic_k + b + a * b * b * analytic_k * analytic_k
    gram_evidence = ExactGramEvidence(
        low_modes=low_modes,
        planar_shifts=PLANAR_SHIFTS,
        signed_vertical_lower=SIGNED_VERTICAL_LOWER,
        signed_vertical_upper=SIGNED_VERTICAL_UPPER,
        mean_zero_and_low_outputs_removed=True,
        coefficient_common_exponent=COEFFICIENT_EXPONENT,
        action_scale=ACTION_SCALE,
        gram_common_exponent=GRAM_EXPONENT,
        gram_denominator=GRAM_DENOMINATOR,
        upper_triangle_entries=UPPER_TRIANGLE_ENTRIES,
        maximum_numerator_bits=max(abs(value).bit_length() for values in gram for value in values),
        canonical_sha256=hashlib.sha256(gram_blob).hexdigest(),
        gershgorin_upper_numerator=gershgorin_numerator,
        gershgorin_upper=b227.ExactRational.from_fraction(gershgorin),
        square_root_bracket_exponent=ROOT_BRACKET_EXPONENT,
        square_root_upper_numerator=binary_root_numerator,
        binary_coupling_norm_upper=b227.ExactRational.from_fraction(binary_k),
    )
    coupling = CouplingBound(
        binary_coupling_norm_upper=b227.ExactRational.from_fraction(binary_k),
        b242_retained_operator_bridge_upper=b227.ExactRational.from_fraction(retained_bridge),
        b239_exterior_operator_bridge_upper=b227.ExactRational.from_fraction(exterior_bridge),
        analytic_coupling_norm_upper=b227.ExactRational.from_fraction(analytic_k),
        spectral_gap="3/2",
        square_root_two_thirds_upper=b227.ExactRational.from_fraction(rho),
        weighted_coupling_norm_upper=b227.ExactRational.from_fraction(weighted_k),
    )
    inverse = InverseBound(
        feshbach_accretivity_lower=b227.ExactRational.from_fraction(mu),
        feshbach_inverse_norm_upper=b227.ExactRational.from_fraction(a),
        high_inverse_norm_upper=b227.ExactRational.from_fraction(b),
        analytic_coupling_norm_upper=b227.ExactRational.from_fraction(analytic_k),
        first_block_row_sum_upper=b227.ExactRational.from_fraction(first_row),
        second_block_row_sum_upper=b227.ExactRational.from_fraction(second_row),
        frozen_streamwise_l2_inverse_norm_upper=b227.ExactRational.from_fraction(
            max(first_row, second_row)
        ),
    )
    payload = B253Payload(
        dependencies=DependencyLedger(
            plan_sha256=PLAN_SHA256,
            proof_sha256=PROOF_SHA256,
            b233_source_sha256=B233_SOURCE_SHA256,
            b239_source_sha256=B239_SOURCE_SHA256,
            b239_report_sha256=B239_REPORT_SHA256,
            b242_source_sha256=B242_SOURCE_SHA256,
            b242_report_sha256=B242_REPORT_SHA256,
            b252_source_sha256=B252_SOURCE_SHA256,
            b252_report_sha256=B252_REPORT_SHA256,
            binary_profile_shift_one_sha256=b242.BINARY_PROFILE_SHA256[1],
            binary_profile_shift_two_sha256=b242.BINARY_PROFILE_SHA256[2],
            binary_profile_shift_three_sha256=b242.BINARY_PROFILE_SHA256[3],
        ),
        gram=gram_evidence,
        coupling=coupling,
        inverse=inverse,
        truth=TruthBoundary(
            exact_binary_low_to_high_gram_certified=True,
            analytic_low_to_high_coupling_norm_certified=True,
            frozen_streamwise_l2_inverse_norm_certified=True,
            weighted_gram_refinement_used=False,
            h2_inverse_norm_certified=False,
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
    return B253FrozenStreamwiseL2InverseReport(
        schema_version="b253-frozen-streamwise-l2-inverse-v1",
        verdict="FROZEN_STREAMWISE_L2_INVERSE_BOUND_CERTIFIED",
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def write_report(path: Path = REPORT_PATH) -> B253FrozenStreamwiseL2InverseReport:
    report = build_b253_frozen_streamwise_l2_inverse()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def verify_report(path: Path = REPORT_PATH) -> B253FrozenStreamwiseL2InverseReport:
    persisted = B253FrozenStreamwiseL2InverseReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = build_b253_frozen_streamwise_l2_inverse()
    if persisted != rebuilt:
        raise ValueError("the persisted B253 report does not equal a fresh reconstruction")
    if path.read_text(encoding="utf-8") != rebuilt.model_dump_json(indent=2) + "\n":
        raise ValueError("the persisted B253 report bytes are not canonical")
    return persisted


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B253 frozen streamwise L2 inverse report"
    )
    parser.add_argument("output", nargs="?", type=Path, default=REPORT_PATH)
    arguments = parser.parse_args()
    report = write_report(arguments.output)
    LOGGER.info(
        "wrote %s with bound %s",
        arguments.output,
        report.payload.inverse.frozen_streamwise_l2_inverse_norm_upper,
    )


if __name__ == "__main__":
    main()
