from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.types import Sha256Digest

type FixedInterval = tuple[int, int]
type FixedComplexInterval = tuple[FixedInterval, FixedInterval]
type RootTable = tuple[FixedComplexInterval, ...]
type ProfileSamples = tuple[FixedInterval, ...]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]

VERTICAL_GRID: Literal[8192] = 8192
FFT_STAGES: Literal[13] = 13
FIXED_SCALE_EXPONENT: Literal[30] = 30
FIXED_SCALE: int = 10**FIXED_SCALE_EXPONENT
SINE_TERMS: Literal[96] = 96
FIXED_MAXIMUM_Y_FREQUENCY: Literal[17] = 17
FIXED_MAXIMUM_Z_FREQUENCY: Literal[224] = 224
SIGNED_FREQUENCY_LOWER: Literal[-4096] = -4096
SIGNED_FREQUENCY_UPPER: Literal[4095] = 4095
SHIFT_DIFFERENCE_LOWER: Literal[-4320] = -4320
SHIFT_DIFFERENCE_UPPER: Literal[4319] = 4319
SHIFT_DIFFERENCE_COUNT: Literal[8640] = 8640
SHIFT_DIFFERENCE_ABSOLUTE_SUM: Literal[18_662_400] = 18_662_400
CYCLIC_REPRESENTATIVE_REUSE_COUNT: Literal[448] = 448
FIRST_OMITTED_HEAT_FREQUENCY: Literal[97] = 97

EXACT_DIFFUSION_PARAMETER = Fraction(1, 10**8)
EXACT_SPECTRAL_VALUE = Fraction(5, 2)
SAMPLED_COEFFICIENT_OPERATOR_CAP = Fraction(1, 10**8)
HEAT_TRUNCATION_OPERATOR_DISPLAY_BOUND = Fraction(3, 10**41)
HEAT_TRUNCATION_OPERATOR_CAP = Fraction(1, 10**40)
CYCLIC_ALIAS_OPERATOR_DISPLAY_BOUND = Fraction(3, 10**148)
CYCLIC_ALIAS_OPERATOR_CAP = Fraction(1, 10**147)
DIFFUSION_PARAMETER_OPERATOR_DISPLAY_BOUND = Fraction(2, 10**20)
DIFFUSION_PARAMETER_OPERATOR_CAP = Fraction(1, 10**19)
TOTAL_RETAINED_OPERATOR_CAP = Fraction(1, 10**8)

B227_SOURCE_SHA256: Sha256Digest = (
    "752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B239_SOURCE_SHA256: Sha256Digest = (
    "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"
)
B241_COMMIT: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"] = (
    "0154275944c9d624c0e1ebad902baf20d2a91019"
)
B241_REPORT_SHA256: Sha256Digest = (
    "0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f"
)
BINARY_PROFILE_SHA256: dict[int, Sha256Digest] = {
    1: "b71cfad1ac78754d8911b49defdc5295cb43c711b103167d8f02f0c75fe831f7",
    2: "a89ad64790939bb0cdfdb2a4bf74ec3531395f74d5557ed64ecf098d7c97da15",
    3: "f4ea19b248fc39ef469080cde73ec9cae1837b2f99064b43389b44ee173b39bb",
}

VERDICT: Literal["RETAINED_GRID_OPERATOR_DEFECT_BELOW_1E_MINUS_8_CERTIFIED"] = (
    "RETAINED_GRID_OPERATOR_DEFECT_BELOW_1E_MINUS_8_CERTIFIED"
)
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]


class _B242Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ProfileCoefficientError(_B242Model):
    horizontal_shift: Literal[1, 2, 3]
    binary_coefficient_sha256: Sha256Digest
    directed_fft_interval_sha256: Sha256Digest
    maximum_sample_interval_width: b227.ExactRational
    maximum_coefficient_error: b227.ExactRational
    coefficient_error_zero_moment: b227.ExactRational
    coefficient_error_first_moment: b227.ExactRational
    induced_operator_upper: b227.ExactRational

    @model_validator(mode="after")
    def induced_bound_reconstructs(self: Self) -> Self:
        expected_digest = BINARY_PROFILE_SHA256[self.horizontal_shift]
        if self.binary_coefficient_sha256 != expected_digest:
            raise ValueError("the B242 binary profile coefficient digest drifted")
        expected = 2 * (
            FIXED_MAXIMUM_Z_FREQUENCY * self.coefficient_error_zero_moment.as_fraction()
            + Fraction(FIXED_MAXIMUM_Y_FREQUENCY, self.horizontal_shift)
            * self.coefficient_error_first_moment.as_fraction()
        )
        if self.induced_operator_upper.as_fraction() != expected:
            raise ValueError("the B242 per-profile induced operator bound drifted")
        return self


class ArithmeticLedger(_B242Model):
    endpoint_type: Literal["signed_integer_fixed_point_intervals"]
    fixed_scale_exponent: Literal[30]
    vertical_grid: Literal[8192]
    fft_stages: Literal[13]
    fft_normalization: Literal["divide_each_radix2_butterfly_by_2"]
    pi_method: Literal["B227_exact_rational_Machin_enclosure"]
    exponential_method: Literal["B227_exact_rational_Taylor_geometric_tail_and_reciprocal"]
    trigonometric_method: Literal["B227_exact_rational_alternating_Taylor_after_quadrant_reduction"]
    root_method: Literal["directed_recurrence_from_exp_2pi_i_over_8192"]
    binary_floating_point_used_for_interval_endpoints: Literal[False]
    binary_coefficients_treated_as_exact_dyadic_inputs: Literal[True]


class RetainedGridGeometry(_B242Model):
    maximum_y_frequency: Literal[17]
    maximum_z_frequency: Literal[224]
    signed_grid_lower: Literal[-4096]
    signed_grid_upper: Literal[4095]
    shift_difference_lower: Literal[-4320]
    shift_difference_upper: Literal[4319]
    shift_difference_count: Literal[8640]
    shift_difference_absolute_sum: Literal[18_662_400]
    cyclic_representative_reuse_count: Literal[448]
    nyquist_wrap: Literal["+4096_maps_to_-4096"]
    mean_zero_output_projection_preserved: Literal[True]

    @model_validator(mode="after")
    def convolution_geometry_reconstructs(self: Self) -> Self:
        lower = self.signed_grid_lower - self.maximum_z_frequency
        upper = self.signed_grid_upper + self.maximum_z_frequency
        if (lower, upper) != (self.shift_difference_lower, self.shift_difference_upper):
            raise ValueError("the B242 convolution-difference range drifted")
        differences = range(self.shift_difference_lower, self.shift_difference_upper + 1)
        if len(differences) != self.shift_difference_count:
            raise ValueError("the B242 convolution-difference count drifted")
        if sum(abs(frequency) for frequency in differences) != (self.shift_difference_absolute_sum):
            raise ValueError("the B242 convolution-difference first moment drifted")
        signed_representatives = {signed_representative(frequency) for frequency in differences}
        if len(differences) - len(signed_representatives) != (
            self.cyclic_representative_reuse_count
        ):
            raise ValueError("the B242 cyclic-representative multiplicity drifted")
        if signed_representative(4096) != self.signed_grid_lower:
            raise ValueError("the B242 Nyquist representative drifted")
        return self


class OperatorContract(_B242Model):
    domain: Literal["ell2_vectors_supported_in_abs_n_le_17_abs_m_le_224"]
    codomain: Literal["mean_zero_outputs_with_abs_n_le_20_and_vertical_frequency_in_G"]
    analytic_operator: Literal["exact_infinite_B234_profile_beta_1e-8_lambda_5_over_2"]
    comparison_operator: Literal[
        "exact_algebraic_cyclic_operator_from_binary64_profile_and_beta_dyadics"
    ]
    cyclic_transport_multiplier: Literal["exact_m_minus_n_times_wrap_s_minus_m_over_ell"]
    matrix_assembly_or_fft_action_included: Literal[False]


class ErrorDecomposition(_B242Model):
    sampled_coefficient_operator_upper: b227.ExactRational
    sampled_coefficient_operator_cap: b227.ExactRational
    heat_truncation_operator_upper: b227.ExactRational
    heat_truncation_exact_bound_sha256: Sha256Digest
    heat_truncation_operator_cap: b227.ExactRational
    cyclic_alias_operator_upper: b227.ExactRational
    cyclic_alias_exact_bound_sha256: Sha256Digest
    cyclic_alias_operator_cap: b227.ExactRational
    diffusion_parameter_operator_upper: b227.ExactRational
    diffusion_parameter_exact_bound_sha256: Sha256Digest
    diffusion_parameter_operator_cap: b227.ExactRational
    total_retained_operator_upper: b227.ExactRational
    total_retained_operator_cap: b227.ExactRational

    @model_validator(mode="after")
    def strict_caps_and_sum_reconstruct(self: Self) -> Self:
        observed_caps = (
            self.sampled_coefficient_operator_cap.as_fraction(),
            self.heat_truncation_operator_cap.as_fraction(),
            self.cyclic_alias_operator_cap.as_fraction(),
            self.diffusion_parameter_operator_cap.as_fraction(),
            self.total_retained_operator_cap.as_fraction(),
        )
        expected_caps = (
            SAMPLED_COEFFICIENT_OPERATOR_CAP,
            HEAT_TRUNCATION_OPERATOR_CAP,
            CYCLIC_ALIAS_OPERATOR_CAP,
            DIFFUSION_PARAMETER_OPERATOR_CAP,
            TOTAL_RETAINED_OPERATOR_CAP,
        )
        if observed_caps != expected_caps:
            raise ValueError("the B242 operator caps drifted")
        if self.heat_truncation_operator_upper.as_fraction() != (
            HEAT_TRUNCATION_OPERATOR_DISPLAY_BOUND
        ):
            raise ValueError("the B242 heat-truncation display bound drifted")
        if self.cyclic_alias_operator_upper.as_fraction() != (CYCLIC_ALIAS_OPERATOR_DISPLAY_BOUND):
            raise ValueError("the B242 cyclic-alias display bound drifted")
        if self.diffusion_parameter_operator_upper.as_fraction() != (
            DIFFUSION_PARAMETER_OPERATOR_DISPLAY_BOUND
        ):
            raise ValueError("the B242 diffusion-parameter display bound drifted")
        components = (
            self.sampled_coefficient_operator_upper.as_fraction(),
            self.heat_truncation_operator_upper.as_fraction(),
            self.cyclic_alias_operator_upper.as_fraction(),
            self.diffusion_parameter_operator_upper.as_fraction(),
        )
        if self.total_retained_operator_upper.as_fraction() != sum(
            components,
            start=Fraction(),
        ):
            raise ValueError("the B242 retained-operator decomposition does not sum")
        if any(
            observed >= cap for observed, cap in zip(components, expected_caps[:4], strict=True)
        ):
            raise ValueError("a B242 component operator cap did not close")
        if self.total_retained_operator_upper.as_fraction() >= TOTAL_RETAINED_OPERATOR_CAP:
            raise ValueError("the B242 total retained-operator cap did not close")
        return self


class DependencyLedger(_B242Model):
    b227_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b239_source_sha256: Sha256Digest
    b241_commit: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"]
    b241_report_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b227_source_sha256,
            self.b234_source_sha256,
            self.b239_source_sha256,
            self.b241_commit,
            self.b241_report_sha256,
        )
        expected = (
            B227_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B239_SOURCE_SHA256,
            B241_COMMIT,
            B241_REPORT_SHA256,
        )
        if observed != expected:
            raise ValueError("the B242 sealed dependencies drifted")
        runtime_sources = (
            _sha256(ROOT / "src/ns_persistence/certification/b227_point_layer_resonance.py"),
            _sha256(ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py"),
            _sha256(ROOT / "src/ns_persistence/certification/b239_analytic_vertical_tail.py"),
            _sha256(ROOT / "research/runs/b241-vertical-extension-falsifier/b241-report.json"),
        )
        if runtime_sources != (
            self.b227_source_sha256,
            self.b234_source_sha256,
            self.b239_source_sha256,
            self.b241_report_sha256,
        ):
            raise ValueError("the B242 runtime dependency bytes drifted")
        return self


class TruthBoundary(_B242Model):
    infinite_heat_profile_to_96_term_profile_enclosed: Literal[True]
    exact_96_term_samples_to_binary_dft_coefficients_enclosed: Literal[True]
    cyclic_alias_on_retained_grid_enclosed: Literal[True]
    exact_96_term_strip_majorants_reused: Literal[True]
    diffusion_parameter_rounding_enclosed: Literal[True]
    spectral_value_is_exact_binary_dyadic: Literal[True]
    retained_grid_operator_difference_certified: Literal[True]
    exact_outside_grid_tail_from_b239_available: Literal[True]
    numpy_transcendental_accuracy_assumed: Literal[False]
    numpy_fft_accuracy_assumed: Literal[False]
    binary_coefficients_are_certificate_inputs: Literal[True]
    binary_matrix_assembly_roundoff_certified: Literal[False]
    binary_fft_action_roundoff_certified: Literal[False]
    binary_candidate_action_roundoff_certified: Literal[False]
    full_analytic_candidate_residual_certified: Literal[False]
    normalized_cofinal_sequence_constructed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B242Payload(_B242Model):
    dependencies: DependencyLedger
    arithmetic: ArithmeticLedger
    geometry: RetainedGridGeometry
    operator: OperatorContract
    profiles: tuple[ProfileCoefficientError, ProfileCoefficientError, ProfileCoefficientError]
    errors: ErrorDecomposition
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        if tuple(row.horizontal_shift for row in self.profiles) != (1, 2, 3):
            raise ValueError("the B242 profile rows are missing or reordered")
        if self.profiles != directed_profile_evidence():
            raise ValueError("the B242 directed profile evidence does not replay")
        sampled = sum(
            (row.induced_operator_upper.as_fraction() for row in self.profiles),
            start=Fraction(),
        )
        if self.errors.sampled_coefficient_operator_upper.as_fraction() != sampled:
            raise ValueError("the B242 sampled coefficient total does not reconstruct")
        expected_heat = heat_truncation_operator_upper()
        if expected_heat >= self.errors.heat_truncation_operator_upper.as_fraction():
            raise ValueError("the B242 heat-truncation display bound did not close")
        if self.errors.heat_truncation_exact_bound_sha256 != _fraction_digest(expected_heat):
            raise ValueError("the B242 exact heat-truncation digest drifted")
        expected_alias = cyclic_alias_operator_upper()
        if expected_alias >= self.errors.cyclic_alias_operator_upper.as_fraction():
            raise ValueError("the B242 cyclic-alias display bound did not close")
        if self.errors.cyclic_alias_exact_bound_sha256 != _fraction_digest(expected_alias):
            raise ValueError("the B242 exact cyclic-alias digest drifted")
        expected_diffusion = diffusion_parameter_operator_upper()
        if expected_diffusion >= self.errors.diffusion_parameter_operator_upper.as_fraction():
            raise ValueError("the B242 diffusion-parameter display bound did not close")
        if self.errors.diffusion_parameter_exact_bound_sha256 != _fraction_digest(
            expected_diffusion
        ):
            raise ValueError("the B242 exact diffusion-parameter digest drifted")
        return self


class B242RetainedGridOperatorEnclosureReport(_B242Model):
    schema_version: Literal["b242-retained-grid-operator-enclosure-v1"]
    verdict: Literal["RETAINED_GRID_OPERATOR_DEFECT_BELOW_1E_MINUS_8_CERTIFIED"]
    payload: B242Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B242 certificate digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Fraction) -> Sha256Digest:
    digest = hashlib.sha256(b"b242-fraction-binary-v1\0")
    for integer in (value.numerator, value.denominator):
        magnitude = abs(integer)
        encoded = magnitude.to_bytes(max(1, (magnitude.bit_length() + 7) // 8), "big")
        digest.update(b"-" if integer < 0 else b"+")
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()


def _floor_fraction(value: Fraction) -> int:
    scaled = value * FIXED_SCALE
    return scaled.numerator // scaled.denominator


def _ceil_fraction(value: Fraction) -> int:
    scaled = value * FIXED_SCALE
    return -((-scaled.numerator) // scaled.denominator)


def _from_fraction_interval(value: tuple[Fraction, Fraction]) -> FixedInterval:
    return _floor_fraction(value[0]), _ceil_fraction(value[1])


def _point_fraction(value: Fraction) -> FixedInterval:
    return _floor_fraction(value), _ceil_fraction(value)


def _add(left: FixedInterval, right: FixedInterval) -> FixedInterval:
    return left[0] + right[0], left[1] + right[1]


def _subtract(left: FixedInterval, right: FixedInterval) -> FixedInterval:
    return left[0] - right[1], left[1] - right[0]


def _negate(value: FixedInterval) -> FixedInterval:
    return -value[1], -value[0]


def _multiply(left: FixedInterval, right: FixedInterval) -> FixedInterval:
    products = (
        left[0] * right[0],
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    )
    return min(products) // FIXED_SCALE, -((-max(products)) // FIXED_SCALE)


def _divide_positive(
    numerator: FixedInterval,
    denominator: FixedInterval,
) -> FixedInterval:
    if denominator[0] <= 0:
        raise ArithmeticError("the fixed-point denominator must be positive")
    reciprocal = (
        FIXED_SCALE * FIXED_SCALE // denominator[1],
        -((-(FIXED_SCALE * FIXED_SCALE)) // denominator[0]),
    )
    return _multiply(numerator, reciprocal)


def _divide_integer(value: FixedInterval, denominator: int) -> FixedInterval:
    if denominator == 0:
        raise ZeroDivisionError
    if denominator < 0:
        return _negate(_divide_integer(value, -denominator))
    return value[0] // denominator, -((-value[1]) // denominator)


def _multiply_integer(value: FixedInterval, scalar: int) -> FixedInterval:
    if scalar >= 0:
        return value[0] * scalar, value[1] * scalar
    return value[1] * scalar, value[0] * scalar


def _sin_scalar(value: Fraction) -> tuple[Fraction, Fraction]:
    if value >= 0:
        return b227._sin_point(value)
    positive = b227._sin_point(-value)
    return -positive[1], -positive[0]


def _cos_scalar(value: Fraction) -> tuple[Fraction, Fraction]:
    return b227._cos_point(abs(value))


def _sine_interval(value: FixedInterval, pi: FixedInterval) -> FixedInterval:
    midpoint = Fraction(value[0] + value[1], 2 * FIXED_SCALE)
    pi_midpoint = Fraction(pi[0] + pi[1], 2 * FIXED_SCALE)
    turn = round(midpoint / (pi_midpoint / 2))
    reduced = _subtract(value, _multiply_integer(_divide_integer(pi, 2), turn))
    reduced_lower = Fraction(reduced[0], FIXED_SCALE)
    reduced_upper = Fraction(reduced[1], FIXED_SCALE)
    if reduced_lower <= -1 or reduced_upper >= 1:
        raise ArithmeticError("the B242 quadrant reduction left the Taylor interval")
    residue = turn % 4
    if residue == 0:
        bounds = _sin_scalar(reduced_lower)[0], _sin_scalar(reduced_upper)[1]
    elif residue == 2:
        bounds = -_sin_scalar(reduced_upper)[1], -_sin_scalar(reduced_lower)[0]
    else:
        maximum_absolute = max(abs(reduced_lower), abs(reduced_upper))
        minimum_absolute = (
            Fraction()
            if reduced_lower <= 0 <= reduced_upper
            else min(abs(reduced_lower), abs(reduced_upper))
        )
        cosine = _cos_scalar(maximum_absolute)[0], _cos_scalar(minimum_absolute)[1]
        bounds = cosine if residue == 1 else (-cosine[1], -cosine[0])
    return _from_fraction_interval(bounds)


def _root_table(pi: FixedInterval) -> RootTable:
    angle = _divide_integer(_multiply_integer(pi, 2), VERTICAL_GRID)
    angle_fraction = Fraction(angle[0], FIXED_SCALE), Fraction(angle[1], FIXED_SCALE)
    sine = _from_fraction_interval(
        (
            b227._sin_point(angle_fraction[0])[0],
            b227._sin_point(angle_fraction[1])[1],
        )
    )
    cosine = _from_fraction_interval(
        (
            b227._cos_point(angle_fraction[1])[0],
            b227._cos_point(angle_fraction[0])[1],
        )
    )
    rows: list[FixedComplexInterval] = [((FIXED_SCALE, FIXED_SCALE), (0, 0))]
    for _ in range(1, VERTICAL_GRID):
        previous_cosine, previous_sine = rows[-1]
        rows.append(
            (
                _subtract(
                    _multiply(previous_cosine, cosine),
                    _multiply(previous_sine, sine),
                ),
                _add(
                    _multiply(previous_sine, cosine),
                    _multiply(previous_cosine, sine),
                ),
            )
        )
    return tuple(rows)


def _exponential_weight(frequency: int) -> FixedInterval:
    positive = b227._exp_positive((Fraction(frequency * frequency, 100),) * 2)
    negative = b227._reciprocal(positive)
    coefficient = Fraction(
        2 * frequency,
        (frequency * frequency + 4) * (2 * frequency * frequency + 3),
    )
    return _multiply(_from_fraction_interval(negative), _point_fraction(coefficient))


def _integrated_cosine(
    root_table: RootTable,
    grid_index: int,
    shifted_frequency: int,
    x: FixedInterval,
) -> FixedInterval:
    if shifted_frequency == 0:
        return x
    sine = root_table[(grid_index * shifted_frequency) % VERTICAL_GRID][1]
    return _divide_integer(sine, shifted_frequency)


@cache
def _exact_profile_samples() -> tuple[
    tuple[ProfileSamples, ProfileSamples, ProfileSamples], RootTable
]:
    pi = _from_fraction_interval(b227.pi_interval())
    roots = _root_table(pi)
    weights = tuple(_exponential_weight(frequency) for frequency in range(1, SINE_TERMS + 1))
    exp_four = b227._reciprocal(b227._exp_positive((Fraction(1, 25),) * 2))
    exp_one = b227._reciprocal(b227._exp_positive((Fraction(1, 100),) * 2))
    mass = _subtract(
        _divide_integer(_from_fraction_interval(exp_four), 22),
        _divide_integer(_from_fraction_interval(exp_one), 25),
    )
    delta_squared = _point_fraction(Fraction(1, 10_000))
    delta_cubed = _point_fraction(Fraction(1, 1_000_000))
    two_delta_squared = _point_fraction(Fraction(1, 5_000))
    phase_center = _divide_integer(pi, 4)
    profile_rows: tuple[list[FixedInterval], list[FixedInterval], list[FixedInterval]] = (
        [],
        [],
        [],
    )
    for grid_index in range(VERTICAL_GRID):
        q = (0, 0)
        phase_numerator = (0, 0)
        x = _divide_integer(_multiply_integer(pi, grid_index), VERTICAL_GRID // 2)
        for frequency, weight in enumerate(weights, start=1):
            q = _add(q, _multiply(weight, roots[(grid_index * frequency) % VERTICAL_GRID][1]))
            first = _subtract(
                _integrated_cosine(roots, grid_index, frequency - 1, x),
                _integrated_cosine(roots, grid_index, frequency + 1, x),
            )
            second = _subtract(
                _integrated_cosine(roots, grid_index, frequency - 2, x),
                _integrated_cosine(roots, grid_index, frequency + 2, x),
            )
            integrated = _subtract(_divide_integer(first, 2), second)
            phase_numerator = _add(phase_numerator, _multiply(weight, integrated))
        phase = _divide_positive(phase_numerator, mass)
        sine = _sine_interval(_add(phase_center, phase), pi)
        profile_rows[0].append(_multiply(delta_squared, sine))
        profile_rows[1].append(_multiply(delta_cubed, q))
        correction = _subtract(
            (FIXED_SCALE, FIXED_SCALE),
            _multiply(two_delta_squared, _multiply(q, q)),
        )
        profile_rows[2].append(_negate(_multiply(_multiply(delta_squared, sine), correction)))
    return (
        tuple(profile_rows[0]),
        tuple(profile_rows[1]),
        tuple(profile_rows[2]),
    ), roots


def _complex_multiply(
    left: FixedComplexInterval,
    right: FixedComplexInterval,
) -> FixedComplexInterval:
    return (
        _subtract(_multiply(left[0], right[0]), _multiply(left[1], right[1])),
        _add(_multiply(left[0], right[1]), _multiply(left[1], right[0])),
    )


def _bit_reverse(value: int, bits: int) -> int:
    result = 0
    for _ in range(bits):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result


def signed_representative(frequency: int) -> int:
    return (frequency - SIGNED_FREQUENCY_LOWER) % VERTICAL_GRID + SIGNED_FREQUENCY_LOWER


def _directed_normalized_fft(
    samples: ProfileSamples,
    roots: RootTable,
) -> tuple[FixedComplexInterval, ...]:
    values: list[FixedComplexInterval] = [((0, 0), (0, 0)) for _ in range(VERTICAL_GRID)]
    for index, sample in enumerate(samples):
        values[_bit_reverse(index, FFT_STAGES)] = sample, (0, 0)
    length = 2
    while length <= VERTICAL_GRID:
        half = length // 2
        root_step = VERTICAL_GRID // length
        for start in range(0, VERTICAL_GRID, length):
            for offset in range(half):
                cosine, sine = roots[offset * root_step]
                odd = _complex_multiply(
                    (cosine, _negate(sine)),
                    values[start + offset + half],
                )
                even = values[start + offset]
                values[start + offset] = (
                    _divide_integer(_add(even[0], odd[0]), 2),
                    _divide_integer(_add(even[1], odd[1]), 2),
                )
                values[start + offset + half] = (
                    _divide_integer(_subtract(even[0], odd[0]), 2),
                    _divide_integer(_subtract(even[1], odd[1]), 2),
                )
        length *= 2
    return tuple(values)


@cache
def _binary_profile() -> b234._ProfileSamples:
    profile = b234._profile_samples(b234.deep_configuration(), VERTICAL_GRID)
    for shift in (1, 2, 3):
        observed = hashlib.sha256(
            np.ascontiguousarray(profile.coefficients[shift], dtype=np.complex128).tobytes()
        ).hexdigest()
        if observed != BINARY_PROFILE_SHA256[shift]:
            raise ArithmeticError("the B242 binary profile coefficient bytes drifted")
    return profile


def _interval_digest(values: tuple[FixedComplexInterval, ...]) -> Sha256Digest:
    digest = hashlib.sha256()
    for real, imaginary in values:
        digest.update(f"{real[0]},{real[1]},{imaginary[0]},{imaginary[1]}\n".encode())
    return digest.hexdigest()


def _cyclic_coefficient_error_moments(
    coefficient_errors: tuple[Fraction, ...],
) -> tuple[Fraction, Fraction]:
    if len(coefficient_errors) != VERTICAL_GRID:
        raise ValueError("the B242 coefficient-error census must cover the signed grid")
    zero_moment = Fraction()
    first_moment = Fraction()
    for frequency in range(SHIFT_DIFFERENCE_LOWER, SHIFT_DIFFERENCE_UPPER + 1):
        signed_frequency = signed_representative(frequency)
        upper = coefficient_errors[signed_frequency % VERTICAL_GRID]
        zero_moment += upper
        first_moment += abs(signed_frequency) * upper
    return zero_moment, first_moment


def _coefficient_error_evidence(
    shift: Literal[1, 2, 3],
    samples: ProfileSamples,
    transformed: tuple[FixedComplexInterval, ...],
    binary: np.ndarray,
) -> ProfileCoefficientError:
    maximum_width = max(upper - lower for lower, upper in samples)
    maximum_error = Fraction()
    coefficient_errors: list[Fraction] = []
    for interval, coefficient in zip(transformed, binary, strict=True):
        binary_interval = (
            _point_fraction(Fraction.from_float(float(coefficient.real))),
            _point_fraction(Fraction.from_float(float(coefficient.imag))),
        )
        difference = (
            _subtract(interval[0], binary_interval[0]),
            _subtract(interval[1], binary_interval[1]),
        )
        upper = Fraction(
            max(abs(difference[0][0]), abs(difference[0][1]))
            + max(abs(difference[1][0]), abs(difference[1][1])),
            FIXED_SCALE,
        )
        maximum_error = max(maximum_error, upper)
        coefficient_errors.append(upper)

    zero_moment, first_moment = _cyclic_coefficient_error_moments(tuple(coefficient_errors))
    induced = 2 * (
        FIXED_MAXIMUM_Z_FREQUENCY * zero_moment
        + Fraction(FIXED_MAXIMUM_Y_FREQUENCY, shift) * first_moment
    )
    return ProfileCoefficientError(
        horizontal_shift=shift,
        binary_coefficient_sha256=BINARY_PROFILE_SHA256[shift],
        directed_fft_interval_sha256=_interval_digest(transformed),
        maximum_sample_interval_width=b227.ExactRational.from_fraction(
            Fraction(maximum_width, FIXED_SCALE)
        ),
        maximum_coefficient_error=b227.ExactRational.from_fraction(maximum_error),
        coefficient_error_zero_moment=b227.ExactRational.from_fraction(zero_moment),
        coefficient_error_first_moment=b227.ExactRational.from_fraction(first_moment),
        induced_operator_upper=b227.ExactRational.from_fraction(induced),
    )


@cache
def directed_profile_evidence() -> tuple[
    ProfileCoefficientError,
    ProfileCoefficientError,
    ProfileCoefficientError,
]:
    samples, roots = _exact_profile_samples()
    binary = _binary_profile()
    transformed = tuple(
        _directed_normalized_fft(profile_samples, roots) for profile_samples in samples
    )
    return (
        _coefficient_error_evidence(1, samples[0], transformed[0], binary.coefficients[1]),
        _coefficient_error_evidence(2, samples[1], transformed[1], binary.coefficients[2]),
        _coefficient_error_evidence(3, samples[2], transformed[2], binary.coefficients[3]),
    )


def heat_truncation_operator_upper() -> Fraction:
    first_exponential = b227._reciprocal(b227._exp_positive((Fraction(97 * 97, 100),) * 2))[1]
    heat_profile_tail = 2 * first_exponential / FIRST_OMITTED_HEAT_FREQUENCY**3
    phase_tail = 2_000 * first_exponential / FIRST_OMITTED_HEAT_FREQUENCY**4
    delta_squared = Fraction(1, 10_000)
    delta_cubed = Fraction(1, 1_000_000)
    heat_profile_cap = Fraction(3, 16)
    profile_errors = (
        delta_squared * phase_tail,
        delta_cubed * heat_profile_tail,
        delta_squared
        * (
            (1 + 2 * delta_squared * heat_profile_cap**2) * phase_tail
            + 4 * delta_squared * heat_profile_cap * heat_profile_tail
        ),
    )
    return 2 * sum(
        (
            (
                FIXED_MAXIMUM_Z_FREQUENCY * SHIFT_DIFFERENCE_COUNT
                + Fraction(FIXED_MAXIMUM_Y_FREQUENCY, shift) * SHIFT_DIFFERENCE_ABSOLUTE_SUM
            )
            * profile_error
            for shift, profile_error in enumerate(profile_errors, 1)
        ),
        start=Fraction(),
    )


def _finite_geometric_sum(lower: int, upper: int) -> Fraction:
    if lower > upper:
        return Fraction()
    ratio = b239.GEOMETRIC_RATIO_UPPER
    return ratio**lower * (1 - ratio ** (upper - lower + 1)) / (1 - ratio)


def _finite_geometric_first_moment(lower: int, upper: int) -> Fraction:
    if lower > upper:
        return Fraction()
    ratio = b239.GEOMETRIC_RATIO_UPPER
    lower_term = ratio**lower * (lower - (lower - 1) * ratio)
    upper_term = ratio ** (upper + 1) * (upper + 1 - upper * ratio)
    return (lower_term - upper_term) / (1 - ratio) ** 2


def _alias_zero_moment(lower: int, upper: int) -> Fraction:
    count = upper - lower + 1
    ratio = b239.GEOMETRIC_RATIO_UPPER
    geometric_factor = (1 - ratio**count) / (1 - ratio)
    numerator = (
        ratio ** (VERTICAL_GRID + lower) + ratio ** (VERTICAL_GRID - upper)
    ) * geometric_factor
    return numerator / (1 - ratio**VERTICAL_GRID)


def _cyclic_alias_moments() -> tuple[Fraction, Fraction, Fraction]:
    ratio = b239.GEOMETRIC_RATIO_UPPER
    denominator = 1 - ratio**VERTICAL_GRID
    left_lower = VERTICAL_GRID + SHIFT_DIFFERENCE_LOWER
    right_upper = VERTICAL_GRID + SHIFT_DIFFERENCE_UPPER

    first_positive = (
        VERTICAL_GRID * _finite_geometric_sum(left_lower, VERTICAL_GRID - 1)
        - _finite_geometric_first_moment(left_lower, VERTICAL_GRID - 1)
        + _finite_geometric_first_moment(VERTICAL_GRID, right_upper)
        - VERTICAL_GRID * _finite_geometric_sum(VERTICAL_GRID, right_upper)
    )
    reflected_lower = VERTICAL_GRID - SHIFT_DIFFERENCE_UPPER
    reflected_upper = VERTICAL_GRID - SHIFT_DIFFERENCE_LOWER
    first_reflected = (
        VERTICAL_GRID * _finite_geometric_sum(reflected_lower, VERTICAL_GRID)
        - _finite_geometric_first_moment(reflected_lower, VERTICAL_GRID)
        + _finite_geometric_first_moment(VERTICAL_GRID + 1, reflected_upper)
        - VERTICAL_GRID * _finite_geometric_sum(VERTICAL_GRID + 1, reflected_upper)
    )
    zero_moment = _alias_zero_moment(
        SHIFT_DIFFERENCE_LOWER,
        SHIFT_DIFFERENCE_UPPER,
    )
    first_moment = (first_positive + first_reflected) / denominator
    wrapped_profile = _finite_geometric_sum(4097, 4320) + _finite_geometric_sum(
        4096,
        4319,
    )
    wrapped_alias = _alias_zero_moment(SHIFT_DIFFERENCE_LOWER, -4097) + (
        _alias_zero_moment(4096, SHIFT_DIFFERENCE_UPPER)
    )
    return zero_moment, first_moment, wrapped_profile + wrapped_alias


def cyclic_alias_operator_upper() -> Fraction:
    zero_moment, first_moment, wrapped_correction = _cyclic_alias_moments()
    coefficient_caps = (
        b239.PROFILE_SHIFT_ONE_UPPER,
        b239.PROFILE_SHIFT_TWO_UPPER,
        b239.PROFILE_SHIFT_THREE_UPPER,
    )
    return 2 * sum(
        (
            cap
            * (
                FIXED_MAXIMUM_Z_FREQUENCY * zero_moment
                + Fraction(FIXED_MAXIMUM_Y_FREQUENCY, shift)
                * (first_moment + VERTICAL_GRID * wrapped_correction)
            )
            for shift, cap in enumerate(coefficient_caps, 1)
        ),
        start=Fraction(),
    )


def diffusion_parameter_operator_upper() -> Fraction:
    binary_diffusion_parameter = Fraction.from_float(b234.BETA)
    maximum_diagonal = (
        FIXED_MAXIMUM_Y_FREQUENCY**2 + FIXED_MAXIMUM_Z_FREQUENCY**2 - EXACT_SPECTRAL_VALUE
    )
    return abs(binary_diffusion_parameter - EXACT_DIFFUSION_PARAMETER) * maximum_diagonal


def build_b242_retained_grid_operator_enclosure() -> B242RetainedGridOperatorEnclosureReport:
    profiles = directed_profile_evidence()
    sampled = sum(
        (row.induced_operator_upper.as_fraction() for row in profiles),
        start=Fraction(),
    )
    heat = heat_truncation_operator_upper()
    alias = cyclic_alias_operator_upper()
    diffusion = diffusion_parameter_operator_upper()
    total = (
        sampled
        + HEAT_TRUNCATION_OPERATOR_DISPLAY_BOUND
        + CYCLIC_ALIAS_OPERATOR_DISPLAY_BOUND
        + DIFFUSION_PARAMETER_OPERATOR_DISPLAY_BOUND
    )
    payload = B242Payload(
        dependencies=DependencyLedger(
            b227_source_sha256=B227_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b239_source_sha256=B239_SOURCE_SHA256,
            b241_commit=B241_COMMIT,
            b241_report_sha256=B241_REPORT_SHA256,
        ),
        arithmetic=ArithmeticLedger(
            endpoint_type="signed_integer_fixed_point_intervals",
            fixed_scale_exponent=FIXED_SCALE_EXPONENT,
            vertical_grid=VERTICAL_GRID,
            fft_stages=FFT_STAGES,
            fft_normalization="divide_each_radix2_butterfly_by_2",
            pi_method="B227_exact_rational_Machin_enclosure",
            exponential_method="B227_exact_rational_Taylor_geometric_tail_and_reciprocal",
            trigonometric_method=(
                "B227_exact_rational_alternating_Taylor_after_quadrant_reduction"
            ),
            root_method="directed_recurrence_from_exp_2pi_i_over_8192",
            binary_floating_point_used_for_interval_endpoints=False,
            binary_coefficients_treated_as_exact_dyadic_inputs=True,
        ),
        geometry=RetainedGridGeometry(
            maximum_y_frequency=FIXED_MAXIMUM_Y_FREQUENCY,
            maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
            signed_grid_lower=SIGNED_FREQUENCY_LOWER,
            signed_grid_upper=SIGNED_FREQUENCY_UPPER,
            shift_difference_lower=SHIFT_DIFFERENCE_LOWER,
            shift_difference_upper=SHIFT_DIFFERENCE_UPPER,
            shift_difference_count=SHIFT_DIFFERENCE_COUNT,
            shift_difference_absolute_sum=SHIFT_DIFFERENCE_ABSOLUTE_SUM,
            cyclic_representative_reuse_count=CYCLIC_REPRESENTATIVE_REUSE_COUNT,
            nyquist_wrap="+4096_maps_to_-4096",
            mean_zero_output_projection_preserved=True,
        ),
        operator=OperatorContract(
            domain="ell2_vectors_supported_in_abs_n_le_17_abs_m_le_224",
            codomain="mean_zero_outputs_with_abs_n_le_20_and_vertical_frequency_in_G",
            analytic_operator="exact_infinite_B234_profile_beta_1e-8_lambda_5_over_2",
            comparison_operator=(
                "exact_algebraic_cyclic_operator_from_binary64_profile_and_beta_dyadics"
            ),
            cyclic_transport_multiplier="exact_m_minus_n_times_wrap_s_minus_m_over_ell",
            matrix_assembly_or_fft_action_included=False,
        ),
        profiles=profiles,
        errors=ErrorDecomposition(
            sampled_coefficient_operator_upper=b227.ExactRational.from_fraction(sampled),
            sampled_coefficient_operator_cap=b227.ExactRational.from_fraction(
                SAMPLED_COEFFICIENT_OPERATOR_CAP
            ),
            heat_truncation_operator_upper=b227.ExactRational.from_fraction(
                HEAT_TRUNCATION_OPERATOR_DISPLAY_BOUND
            ),
            heat_truncation_exact_bound_sha256=_fraction_digest(heat),
            heat_truncation_operator_cap=b227.ExactRational.from_fraction(
                HEAT_TRUNCATION_OPERATOR_CAP
            ),
            cyclic_alias_operator_upper=b227.ExactRational.from_fraction(
                CYCLIC_ALIAS_OPERATOR_DISPLAY_BOUND
            ),
            cyclic_alias_exact_bound_sha256=_fraction_digest(alias),
            cyclic_alias_operator_cap=b227.ExactRational.from_fraction(CYCLIC_ALIAS_OPERATOR_CAP),
            diffusion_parameter_operator_upper=b227.ExactRational.from_fraction(
                DIFFUSION_PARAMETER_OPERATOR_DISPLAY_BOUND
            ),
            diffusion_parameter_exact_bound_sha256=_fraction_digest(diffusion),
            diffusion_parameter_operator_cap=b227.ExactRational.from_fraction(
                DIFFUSION_PARAMETER_OPERATOR_CAP
            ),
            total_retained_operator_upper=b227.ExactRational.from_fraction(total),
            total_retained_operator_cap=b227.ExactRational.from_fraction(
                TOTAL_RETAINED_OPERATOR_CAP
            ),
        ),
        truth=TruthBoundary(
            infinite_heat_profile_to_96_term_profile_enclosed=True,
            exact_96_term_samples_to_binary_dft_coefficients_enclosed=True,
            cyclic_alias_on_retained_grid_enclosed=True,
            exact_96_term_strip_majorants_reused=True,
            diffusion_parameter_rounding_enclosed=True,
            spectral_value_is_exact_binary_dyadic=True,
            retained_grid_operator_difference_certified=True,
            exact_outside_grid_tail_from_b239_available=True,
            numpy_transcendental_accuracy_assumed=False,
            numpy_fft_accuracy_assumed=False,
            binary_coefficients_are_certificate_inputs=True,
            binary_matrix_assembly_roundoff_certified=False,
            binary_fft_action_roundoff_certified=False,
            binary_candidate_action_roundoff_certified=False,
            full_analytic_candidate_residual_certified=False,
            normalized_cofinal_sequence_constructed=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B242RetainedGridOperatorEnclosureReport(
        schema_version="b242-retained-grid-operator-enclosure-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the exact B242 retained-grid enclosure.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b242_retained_grid_operator_enclosure()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B242 certificate=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
