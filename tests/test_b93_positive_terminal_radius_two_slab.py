from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b56_attenuated_two_scale_launch as b56
import test_b92_decreasing_radius_first_slab as b92
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ModelPayload = dict[str, object]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b93-positive-terminal-radius-two-slab.md"
SOURCE_B92_PROOF_PATH = REPOSITORY_ROOT / "proofs/b92-decreasing-radius-first-slab.md"
SOURCE_B92_TEST_PATH = REPOSITORY_ROOT / "tests/test_b92_decreasing_radius_first_slab.py"
SOURCE_B56_PROOF_PATH = REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md"
SOURCE_B56_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"
SOURCE_EXACT_TEST_PATH = REPOSITORY_ROOT / "tests/test_finite_support_clean_edge_obstruction.py"

PROOF_DIGEST: Digest = "c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c"
SOURCE_B92_PROOF_DIGEST: Digest = "910b8052c73128061fdba11d895b20b4ac672bfc4d5012a62db38c6d2bb7160e"
SOURCE_B92_TEST_DIGEST: Digest = "47cfb2d152d07e232baaef34a72c3602e1f34de8818e18048ab9fa7678400195"
SOURCE_B56_PROOF_DIGEST: Digest = "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097"
SOURCE_B56_TEST_DIGEST: Digest = "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
SOURCE_EXACT_TEST_DIGEST: Digest = (
    "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346"
)

SCHEMA_VERSION: Literal["b93-positive-terminal-radius-two-slab-v1"] = (
    "b93-positive-terminal-radius-two-slab-v1"
)
EXPECTED_LAUNCH_SUPPORT = 44
EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"

E_LOWER = Fraction(8, 3)
E_UPPER = Fraction(3)
RECIPROCAL_E_UPPER = Fraction(3, 8)

FIRST_HORIZON = Fraction(1, 1_024_000_000_000)
FIRST_ALPHA = 100_000_000
FIRST_TERMINAL_RADIUS = Fraction(1, 100_000)
FIRST_RADIUS_DROP = Fraction(1, 10_240)
FIRST_INITIAL_RADIUS = Fraction(689, 6_400_000)
FIRST_ALPHA_SQUARED_HORIZON = Fraction(78_125, 8)
FIRST_SPLIT_MARGIN = Fraction(78_119, 3)
FIRST_LOG_EXPONENT = 10
FIRST_LOG_ARGUMENT_UPPER = Fraction(234_375, 16)
FIRST_LOG_POWER_WITNESS = E_LOWER**FIRST_LOG_EXPONENT
FIRST_LOG_COMPARISON_MARGIN = Fraction(3_340_259_809, 944_784)
FIRST_BETA_CAP = Fraction(9, 200_000_000)

SQRT_DENOMINATOR = 10**12
EXPONENTIAL_DEGREE = 60
EXPONENTIAL_ARGUMENT_CAP = Fraction(5)
EXPECTED_MAXIMUM_ARGUMENT = Fraction(
    6_102_052_804_052_604_373,
    1_600_000_000_000_000_000,
)
EXPECTED_MAXIMUM_ARGUMENT_DIGEST: Digest = (
    "b813ef86f0414f0e988ac211a6157e34f72aeb7fd4f690b8004140db0728496f"
)
EXPECTED_WEIGHTED_LAUNCH_DIGEST: Digest = (
    "04b0c9843f91196255c23bd94b753f505455b2e9582ea1769eb6c06cb06155a4"
)
EXPECTED_LAUNCH_CAP_MARGIN_DIGEST: Digest = (
    "9348e62018295c58cc3160618c7903661ab241d87c5c032256615eb9496c319d"
)
LAUNCH_INTEGER_LOWER = Fraction(5_330_978)
LAUNCH_INTEGER_UPPER = Fraction(5_330_979)
FIRST_LAUNCH_CAP = Fraction(16_000_000, 3)
INTEGER_CAP_MARGIN = Fraction(7_063, 3)

FIRST_Z_CAP = Fraction(6, 25)
FIRST_BALL_RATIO = Fraction(1, 2)
FIRST_DEFECT_RATIO = Fraction(2_016, 15_625)
FIRST_SELF_MAP_RATIO = Fraction(15_207, 31_250)
FIRST_SELF_MAP_MARGIN = Fraction(209, 15_625)
FIRST_CONTRACTION_RATIO = Fraction(522, 625)
FIRST_CONTRACTION_MARGIN = Fraction(103, 625)
FIRST_D1_CAP = Fraction(1_280_000)
FIRST_CENTER_CAP = Fraction(19_840_000, 3)
FIRST_ERROR_CAP = Fraction(8_000_000, 3)
FIRST_ABSOLUTE_DEFECT_CAP = Fraction(688_128)
FIRST_ABSOLUTE_SELF_MAP_CAP = Fraction(2_595_328)
FIRST_ABSOLUTE_SELF_MAP_MARGIN = Fraction(214_016, 3)

ENDPOINT_WEIGHTED_NORM_CAP = Fraction(9_280_000)

SECOND_HORIZON = Fraction(1, 15_000_000_000_000)
SECOND_ALPHA = 150_000_000
SECOND_INITIAL_RADIUS = FIRST_TERMINAL_RADIUS
SECOND_TERMINAL_RADIUS = Fraction(0)
SECOND_RADIUS_DROP = Fraction(1, 100_000)
SECOND_ALPHA_SQUARED_HORIZON = Fraction(1_500)
SECOND_SPLIT_MARGIN = Fraction(3_998)
SECOND_LOG_EXPONENT = 8
SECOND_LOG_ARGUMENT_UPPER = Fraction(2_250)
SECOND_LOG_POWER_WITNESS = E_LOWER**SECOND_LOG_EXPONENT
SECOND_LOG_COMPARISON_MARGIN = Fraction(2_014_966, 6_561)
SECOND_BETA_CAP = Fraction(1, 40_000_000)

SECOND_Z_CAP = Fraction(29, 125)
SECOND_BALL_RATIO = Fraction(1, 2)
SECOND_DEFECT_RATIO = Fraction(234_639, 1_953_125)
SECOND_SELF_MAP_RATIO = Fraction(3_624_681, 7_812_500)
SECOND_SELF_MAP_MARGIN = Fraction(281_569, 7_812_500)
SECOND_CONTRACTION_RATIO = Fraction(12_557, 15_625)
SECOND_CONTRACTION_MARGIN = Fraction(3_068, 15_625)
SECOND_ERROR_CAP = Fraction(4_640_000)

COMBINED_HORIZON = Fraction(2_003, 1_920_000_000_000_000)

RETAINED_HORIZON = Fraction(1, 30_000_000_000_000)
RETAINED_ALPHA = SECOND_ALPHA
RETAINED_INITIAL_RADIUS = FIRST_TERMINAL_RADIUS
RETAINED_TERMINAL_RADIUS = Fraction(1, 200_000)
RETAINED_RADIUS_DROP = Fraction(1, 200_000)
RETAINED_ALPHA_SQUARED_HORIZON = Fraction(750)
RETAINED_SPLIT_MARGIN = Fraction(1_998)
RETAINED_LOG_ARGUMENT_UPPER = Fraction(1_125)
RETAINED_LOG_COMPARISON_MARGIN = Fraction(9_396_091, 6_561)
RETAINED_COMBINED_HORIZON = Fraction(1_939, 1_920_000_000_000_000)

NONCLAIMS = (
    "no third slab is proved",
    "no optimality or maximality is claimed",
    "no endpoint Fourier field is computed",
    "no B87 small-data or shear-basin entry is proved",
    "no global continuation is proved",
    "no arbitrary-data regularity is proved",
    "no blowup or singularity result is proved",
    "no Clay Millennium problem solution is claimed",
)


def _digest(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _model_payload(model: BaseModel) -> ModelPayload:
    return {name: getattr(model, name) for name in type(model).model_fields}


class _LaunchEnclosureValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    field_digest: Digest
    maximum_argument: PositiveRational
    maximum_argument_digest: Digest
    weighted_upper: PositiveRational
    weighted_digest: Digest
    cap_margin: PositiveRational
    cap_margin_digest: Digest
    hermitian: Literal[True]
    mean_zero: Literal[True]
    transverse: Literal[True]


@cache
def _launch_enclosure_values(initial_radius: PositiveRational) -> _LaunchEnclosureValues:
    launch = b56._composite(b56.AMPLITUDE)
    weighted_upper = Fraction(0)
    maximum_argument = Fraction(0)
    for mode, value in launch.items():
        mode_radius = b92._upward_sqrt(Fraction(exact._mode_squared(mode)))
        coefficient_square = sum(
            (component[0] ** 2 + component[1] ** 2 for component in value),
            Fraction(0),
        )
        coefficient_magnitude = b92._upward_sqrt(coefficient_square)
        argument = initial_radius * mode_radius
        maximum_argument = max(maximum_argument, argument)
        weighted_upper += b92._upward_exponential(argument) * coefficient_magnitude
    if not all(
        launch.get(exact._negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in launch.items()
    ):
        raise ValueError("the B56 launch lost Hermitian symmetry")
    if exact.ZERO_MODE in launch:
        raise ValueError("the B56 launch acquired a mean mode")
    if not all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in launch.items()
    ):
        raise ValueError("the B56 launch lost transversality")
    cap_margin = FIRST_LAUNCH_CAP - weighted_upper
    return _LaunchEnclosureValues(
        support_count=len(launch),
        field_digest=b92._field_digest(launch),
        maximum_argument=maximum_argument,
        maximum_argument_digest=_fraction_digest(maximum_argument),
        weighted_upper=weighted_upper,
        weighted_digest=_fraction_digest(weighted_upper),
        cap_margin=cap_margin,
        cap_margin_digest=_fraction_digest(cap_margin),
        hermitian=True,
        mean_zero=True,
        transverse=True,
    )


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    proof_digest: Digest
    b92_proof_digest: Digest
    b92_test_digest: Digest
    b56_proof_digest: Digest
    b56_test_digest: Digest
    exact_test_digest: Digest
    b92_transitive_certificate_reconstructed: Literal[True]

    @model_validator(mode="after")
    def locks_current_proof_and_transitive_sources(self) -> Self:
        expected = (
            PROOF_DIGEST,
            SOURCE_B92_PROOF_DIGEST,
            SOURCE_B92_TEST_DIGEST,
            SOURCE_B56_PROOF_DIGEST,
            SOURCE_B56_TEST_DIGEST,
            SOURCE_EXACT_TEST_DIGEST,
        )
        observed = (
            self.proof_digest,
            self.b92_proof_digest,
            self.b92_test_digest,
            self.b56_proof_digest,
            self.b56_test_digest,
            self.exact_test_digest,
        )
        actual = (
            _digest(PROOF_PATH),
            _digest(SOURCE_B92_PROOF_PATH),
            _digest(SOURCE_B92_TEST_PATH),
            _digest(SOURCE_B56_PROOF_PATH),
            _digest(SOURCE_B56_TEST_PATH),
            _digest(SOURCE_EXACT_TEST_PATH),
        )
        b92_certificate = b92._certificate()
        if (
            observed != expected
            or actual != expected
            or b92_certificate.schema_version != "b92-decreasing-radius-first-slab-v1"
        ):
            raise ValueError("the B93 proof or transitive B92 source packet changed")
        return self


class PositiveOffsetWeightLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizon: PositiveRational
    alpha: PositiveInteger
    terminal_radius: PositiveRational
    initial_radius: PositiveRational
    radius_drop: PositiveRational
    positive_floor_triangle_defect_nonpositive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_positive_offset_weight(self) -> Self:
        observed = (
            self.horizon,
            self.alpha,
            self.terminal_radius,
            self.initial_radius,
            self.radius_drop,
        )
        expected = (
            FIRST_HORIZON,
            FIRST_ALPHA,
            FIRST_TERMINAL_RADIUS,
            FIRST_INITIAL_RADIUS,
            FIRST_RADIUS_DROP,
        )
        if observed != expected or not (
            self.initial_radius - self.terminal_radius == self.radius_drop
            and self.radius_drop == self.alpha * self.horizon
            and self.initial_radius > self.terminal_radius > 0
        ):
            raise ValueError("the B93 positive-offset first-slab weight changed")
        return self


class PositiveRadiusLaunchLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    field_digest: Digest
    initial_radius: PositiveRational
    sqrt_denominator: PositiveInteger
    exponential_degree: PositiveInteger
    exponential_argument_cap: PositiveRational
    maximum_argument: PositiveRational
    maximum_argument_digest: Digest
    weighted_upper: PositiveRational
    weighted_digest: Digest
    weighted_cap: PositiveRational
    cap_margin: PositiveRational
    cap_margin_digest: Digest
    integer_lower: PositiveRational
    integer_upper: PositiveRational
    integer_cap_margin: PositiveRational
    hermitian: Literal[True]
    mean_zero: Literal[True]
    transverse: Literal[True]

    @model_validator(mode="after")
    def reconstructs_new_exact_launch_enclosure(self) -> Self:
        values = _launch_enclosure_values(FIRST_INITIAL_RADIUS)
        observed = (
            self.support_count,
            self.field_digest,
            self.initial_radius,
            self.sqrt_denominator,
            self.exponential_degree,
            self.exponential_argument_cap,
            self.maximum_argument,
            self.maximum_argument_digest,
            self.weighted_upper,
            self.weighted_digest,
            self.weighted_cap,
            self.cap_margin,
            self.cap_margin_digest,
            self.integer_lower,
            self.integer_upper,
            self.integer_cap_margin,
            self.hermitian,
            self.mean_zero,
            self.transverse,
        )
        expected = (
            EXPECTED_LAUNCH_SUPPORT,
            EXPECTED_LAUNCH_DIGEST,
            FIRST_INITIAL_RADIUS,
            SQRT_DENOMINATOR,
            EXPONENTIAL_DEGREE,
            EXPONENTIAL_ARGUMENT_CAP,
            EXPECTED_MAXIMUM_ARGUMENT,
            EXPECTED_MAXIMUM_ARGUMENT_DIGEST,
            values.weighted_upper,
            EXPECTED_WEIGHTED_LAUNCH_DIGEST,
            FIRST_LAUNCH_CAP,
            values.cap_margin,
            EXPECTED_LAUNCH_CAP_MARGIN_DIGEST,
            LAUNCH_INTEGER_LOWER,
            LAUNCH_INTEGER_UPPER,
            INTEGER_CAP_MARGIN,
            True,
            True,
            True,
        )
        if observed != expected or not (
            values.support_count == EXPECTED_LAUNCH_SUPPORT
            and values.field_digest == EXPECTED_LAUNCH_DIGEST
            and values.maximum_argument == EXPECTED_MAXIMUM_ARGUMENT
            and values.maximum_argument_digest == EXPECTED_MAXIMUM_ARGUMENT_DIGEST
            and values.weighted_digest == EXPECTED_WEIGHTED_LAUNCH_DIGEST
            and values.cap_margin_digest == EXPECTED_LAUNCH_CAP_MARGIN_DIGEST
            and self.maximum_argument < self.exponential_argument_cap
            and self.integer_lower < self.weighted_upper < self.integer_upper
            and self.integer_upper < self.weighted_cap
            and self.integer_cap_margin == self.weighted_cap - self.integer_upper > 0
            and self.cap_margin == self.weighted_cap - self.weighted_upper > 0
        ):
            raise ValueError("the exact B93 positive-radius launch enclosure changed")
        return self


class FirstBilinearGainLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    alpha_squared_horizon: PositiveRational
    e_lower: PositiveRational
    e_upper: PositiveRational
    reciprocal_e_upper: PositiveRational
    split_below_horizon_margin: PositiveRational
    log_exponent: PositiveInteger
    log_argument_upper: PositiveRational
    log_power_witness: PositiveRational
    log_comparison_margin: PositiveRational
    beta_cap: PositiveRational
    output_derivative_constant: Literal[1]

    @model_validator(mode="after")
    def reconstructs_first_gain(self) -> Self:
        observed = (
            self.alpha_squared_horizon,
            self.e_lower,
            self.e_upper,
            self.reciprocal_e_upper,
            self.split_below_horizon_margin,
            self.log_exponent,
            self.log_argument_upper,
            self.log_power_witness,
            self.log_comparison_margin,
            self.beta_cap,
            self.output_derivative_constant,
        )
        expected = (
            FIRST_ALPHA_SQUARED_HORIZON,
            E_LOWER,
            E_UPPER,
            RECIPROCAL_E_UPPER,
            FIRST_SPLIT_MARGIN,
            FIRST_LOG_EXPONENT,
            FIRST_LOG_ARGUMENT_UPPER,
            FIRST_LOG_POWER_WITNESS,
            FIRST_LOG_COMPARISON_MARGIN,
            FIRST_BETA_CAP,
            1,
        )
        if observed != expected or not (
            self.alpha_squared_horizon == FIRST_ALPHA**2 * FIRST_HORIZON
            and self.e_lower > 2
            and self.split_below_horizon_margin == self.e_lower * self.alpha_squared_horizon - 2
            and self.log_argument_upper == self.e_upper * self.alpha_squared_horizon / 2
            and self.log_power_witness == self.e_lower**self.log_exponent
            and self.log_comparison_margin == self.log_power_witness - self.log_argument_upper > 0
            and self.beta_cap == (2 + self.log_exponent) * self.reciprocal_e_upper / FIRST_ALPHA
        ):
            raise ValueError("the exact B93 first-slab bilinear gain changed")
        return self


class FirstFixedPointLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    launch_cap: PositiveRational
    beta_cap: PositiveRational
    z_cap: PositiveRational
    ball_ratio: PositiveRational
    defect_ratio: PositiveRational
    self_map_ratio: PositiveRational
    self_map_margin: PositiveRational
    contraction_ratio: PositiveRational
    contraction_margin: PositiveRational
    d1_cap: PositiveRational
    center_cap: PositiveRational
    error_cap: PositiveRational
    absolute_defect_cap: PositiveRational
    absolute_self_map_cap: PositiveRational
    absolute_self_map_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_first_fixed_point(self) -> Self:
        z = self.beta_cap * self.launch_cap
        defect = z**2 * (2 + z)
        self_map = defect + z * (2 * (1 + z) * self.ball_ratio + self.ball_ratio**2)
        contraction = 2 * z * (1 + z + self.ball_ratio)
        expected = (
            FIRST_LAUNCH_CAP,
            FIRST_BETA_CAP,
            FIRST_Z_CAP,
            FIRST_BALL_RATIO,
            FIRST_DEFECT_RATIO,
            FIRST_SELF_MAP_RATIO,
            FIRST_SELF_MAP_MARGIN,
            FIRST_CONTRACTION_RATIO,
            FIRST_CONTRACTION_MARGIN,
            FIRST_D1_CAP,
            FIRST_CENTER_CAP,
            FIRST_ERROR_CAP,
            FIRST_ABSOLUTE_DEFECT_CAP,
            FIRST_ABSOLUTE_SELF_MAP_CAP,
            FIRST_ABSOLUTE_SELF_MAP_MARGIN,
        )
        observed = (
            self.launch_cap,
            self.beta_cap,
            self.z_cap,
            self.ball_ratio,
            self.defect_ratio,
            self.self_map_ratio,
            self.self_map_margin,
            self.contraction_ratio,
            self.contraction_margin,
            self.d1_cap,
            self.center_cap,
            self.error_cap,
            self.absolute_defect_cap,
            self.absolute_self_map_cap,
            self.absolute_self_map_margin,
        )
        if observed != expected or not (
            self.z_cap == z
            and self.defect_ratio == defect
            and self.self_map_ratio == self_map
            and self.self_map_margin == self.ball_ratio - self.self_map_ratio > 0
            and self.contraction_ratio == contraction
            and self.contraction_margin == 1 - self.contraction_ratio > 0
            and self.d1_cap == self.launch_cap * self.z_cap
            and self.center_cap == self.launch_cap * (1 + self.z_cap)
            and self.error_cap == self.launch_cap * self.ball_ratio
            and self.absolute_defect_cap == self.launch_cap * self.defect_ratio
            and self.absolute_self_map_cap == self.launch_cap * self.self_map_ratio
            and self.absolute_self_map_margin == self.launch_cap * self.self_map_margin
        ):
            raise ValueError("the exact B93 first-slab fixed-point ledger changed")
        return self


class EndpointLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    analytic_radius: PositiveRational
    weighted_norm_cap: PositiveRational
    launch_cap: PositiveRational
    z_cap: PositiveRational
    ball_ratio: PositiveRational
    actual_infinite_endpoint: Literal[True]
    finite_endpoint_coefficients_computed: Literal[False]
    hermitian_mean_zero_transverse_inherited: Literal[True]

    @model_validator(mode="after")
    def reconstructs_actual_endpoint_norm(self) -> Self:
        expected = (
            FIRST_TERMINAL_RADIUS,
            ENDPOINT_WEIGHTED_NORM_CAP,
            FIRST_LAUNCH_CAP,
            FIRST_Z_CAP,
            FIRST_BALL_RATIO,
        )
        observed = (
            self.analytic_radius,
            self.weighted_norm_cap,
            self.launch_cap,
            self.z_cap,
            self.ball_ratio,
        )
        if observed != expected or not (
            self.weighted_norm_cap == self.launch_cap * (1 + self.z_cap + self.ball_ratio)
            and self.analytic_radius > 0
        ):
            raise ValueError("the B93 analytic endpoint contract changed")
        return self


class SecondWeightLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizon: PositiveRational
    alpha: PositiveInteger
    initial_radius: PositiveRational
    terminal_radius: NonnegativeRational
    radius_drop: PositiveRational

    @model_validator(mode="after")
    def reconstructs_second_weight(self) -> Self:
        observed = (
            self.horizon,
            self.alpha,
            self.initial_radius,
            self.terminal_radius,
            self.radius_drop,
        )
        expected = (
            SECOND_HORIZON,
            SECOND_ALPHA,
            SECOND_INITIAL_RADIUS,
            SECOND_TERMINAL_RADIUS,
            SECOND_RADIUS_DROP,
        )
        if observed != expected or not (
            self.initial_radius - self.terminal_radius == self.radius_drop
            and self.radius_drop == self.alpha * self.horizon
            and self.initial_radius > self.terminal_radius == 0
        ):
            raise ValueError("the B93 second-slab radius budget changed")
        return self


class SecondBilinearGainLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    alpha_squared_horizon: PositiveRational
    e_lower: PositiveRational
    e_upper: PositiveRational
    reciprocal_e_upper: PositiveRational
    split_below_horizon_margin: PositiveRational
    log_exponent: PositiveInteger
    log_argument_upper: PositiveRational
    log_power_witness: PositiveRational
    log_comparison_margin: PositiveRational
    beta_cap: PositiveRational

    @model_validator(mode="after")
    def reconstructs_second_gain(self) -> Self:
        observed = (
            self.alpha_squared_horizon,
            self.e_lower,
            self.e_upper,
            self.reciprocal_e_upper,
            self.split_below_horizon_margin,
            self.log_exponent,
            self.log_argument_upper,
            self.log_power_witness,
            self.log_comparison_margin,
            self.beta_cap,
        )
        expected = (
            SECOND_ALPHA_SQUARED_HORIZON,
            E_LOWER,
            E_UPPER,
            RECIPROCAL_E_UPPER,
            SECOND_SPLIT_MARGIN,
            SECOND_LOG_EXPONENT,
            SECOND_LOG_ARGUMENT_UPPER,
            SECOND_LOG_POWER_WITNESS,
            SECOND_LOG_COMPARISON_MARGIN,
            SECOND_BETA_CAP,
        )
        if observed != expected or not (
            self.alpha_squared_horizon == SECOND_ALPHA**2 * SECOND_HORIZON
            and self.e_lower > 2
            and self.split_below_horizon_margin == self.e_lower * self.alpha_squared_horizon - 2
            and self.log_argument_upper == self.e_upper * self.alpha_squared_horizon / 2
            and self.log_power_witness == self.e_lower**self.log_exponent
            and self.log_comparison_margin == self.log_power_witness - self.log_argument_upper > 0
            and self.beta_cap == (2 + self.log_exponent) * self.reciprocal_e_upper / SECOND_ALPHA
        ):
            raise ValueError("the exact B93 second-slab bilinear gain changed")
        return self


class SecondFixedPointLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    endpoint_norm_cap: PositiveRational
    beta_cap: PositiveRational
    z_cap: PositiveRational
    ball_ratio: PositiveRational
    defect_ratio: PositiveRational
    self_map_ratio: PositiveRational
    self_map_margin: PositiveRational
    contraction_ratio: PositiveRational
    contraction_margin: PositiveRational
    error_cap: PositiveRational
    norm_only_actual_endpoint_input: Literal[True]

    @model_validator(mode="after")
    def reconstructs_second_fixed_point(self) -> Self:
        z = self.beta_cap * self.endpoint_norm_cap
        defect = z**2 * (2 + z)
        self_map = defect + z * (2 * (1 + z) * self.ball_ratio + self.ball_ratio**2)
        contraction = 2 * z * (1 + z + self.ball_ratio)
        observed = (
            self.endpoint_norm_cap,
            self.beta_cap,
            self.z_cap,
            self.ball_ratio,
            self.defect_ratio,
            self.self_map_ratio,
            self.self_map_margin,
            self.contraction_ratio,
            self.contraction_margin,
            self.error_cap,
        )
        expected = (
            ENDPOINT_WEIGHTED_NORM_CAP,
            SECOND_BETA_CAP,
            SECOND_Z_CAP,
            SECOND_BALL_RATIO,
            SECOND_DEFECT_RATIO,
            SECOND_SELF_MAP_RATIO,
            SECOND_SELF_MAP_MARGIN,
            SECOND_CONTRACTION_RATIO,
            SECOND_CONTRACTION_MARGIN,
            SECOND_ERROR_CAP,
        )
        if observed != expected or not (
            self.z_cap == z
            and self.defect_ratio == defect
            and self.self_map_ratio == self_map
            and self.self_map_margin == self.ball_ratio - self.self_map_ratio > 0
            and self.contraction_ratio == contraction
            and self.contraction_margin == 1 - self.contraction_ratio > 0
            and self.error_cap == self.endpoint_norm_cap * self.ball_ratio
        ):
            raise ValueError("the exact B93 second-slab fixed-point ledger changed")
        return self


class GluingLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    first_horizon: PositiveRational
    second_horizon: PositiveRational
    combined_horizon: PositiveRational
    first_terminal_radius: PositiveRational
    second_initial_radius: PositiveRational
    second_terminal_radius: NonnegativeRational
    actual_endpoint_reused: Literal[True]
    heat_semigroup_and_duhamel_integrals_glued: Literal[True]
    piecewise_space_uniqueness: Literal[True]

    @model_validator(mode="after")
    def reconstructs_time_radius_and_gluing(self) -> Self:
        observed = (
            self.first_horizon,
            self.second_horizon,
            self.combined_horizon,
            self.first_terminal_radius,
            self.second_initial_radius,
            self.second_terminal_radius,
        )
        expected = (
            FIRST_HORIZON,
            SECOND_HORIZON,
            COMBINED_HORIZON,
            FIRST_TERMINAL_RADIUS,
            SECOND_INITIAL_RADIUS,
            SECOND_TERMINAL_RADIUS,
        )
        if observed != expected or not (
            self.combined_horizon == self.first_horizon + self.second_horizon
            and self.first_terminal_radius == self.second_initial_radius
            and self.second_terminal_radius == 0
        ):
            raise ValueError("the B93 two-slab time, radius, or gluing contract changed")
        return self


class RetainedRadiusCorollaryLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizon: PositiveRational
    alpha: PositiveInteger
    initial_radius: PositiveRational
    terminal_radius: PositiveRational
    radius_drop: PositiveRational
    alpha_squared_horizon: PositiveRational
    split_below_horizon_margin: PositiveRational
    log_argument_upper: PositiveRational
    log_power_witness: PositiveRational
    log_comparison_margin: PositiveRational
    inherited_beta_cap: PositiveRational
    inherited_z_cap: PositiveRational
    inherited_ball_ratio: PositiveRational
    combined_horizon: PositiveRational
    alternative_to_main_second_slab: Literal[True]
    composed_after_main_second_slab: Literal[False]

    @model_validator(mode="after")
    def reconstructs_retained_radius_alternative(self) -> Self:
        observed = (
            self.horizon,
            self.alpha,
            self.initial_radius,
            self.terminal_radius,
            self.radius_drop,
            self.alpha_squared_horizon,
            self.split_below_horizon_margin,
            self.log_argument_upper,
            self.log_power_witness,
            self.log_comparison_margin,
            self.inherited_beta_cap,
            self.inherited_z_cap,
            self.inherited_ball_ratio,
            self.combined_horizon,
        )
        expected = (
            RETAINED_HORIZON,
            RETAINED_ALPHA,
            RETAINED_INITIAL_RADIUS,
            RETAINED_TERMINAL_RADIUS,
            RETAINED_RADIUS_DROP,
            RETAINED_ALPHA_SQUARED_HORIZON,
            RETAINED_SPLIT_MARGIN,
            RETAINED_LOG_ARGUMENT_UPPER,
            SECOND_LOG_POWER_WITNESS,
            RETAINED_LOG_COMPARISON_MARGIN,
            SECOND_BETA_CAP,
            SECOND_Z_CAP,
            SECOND_BALL_RATIO,
            RETAINED_COMBINED_HORIZON,
        )
        if observed != expected or not (
            self.initial_radius - self.terminal_radius == self.radius_drop
            and self.radius_drop == self.alpha * self.horizon
            and self.alpha_squared_horizon == self.alpha**2 * self.horizon
            and self.split_below_horizon_margin == E_LOWER * self.alpha_squared_horizon - 2
            and self.log_argument_upper == E_UPPER * self.alpha_squared_horizon / 2
            and self.log_power_witness == E_LOWER**SECOND_LOG_EXPONENT
            and self.log_comparison_margin == self.log_power_witness - self.log_argument_upper > 0
            and self.combined_horizon == FIRST_HORIZON + self.horizon
            and self.terminal_radius > 0
        ):
            raise ValueError("the B93 retained-radius alternative changed")
        return self


class ScopeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    local_frozen_datum_only: Literal[True]
    full_infinite_dimensional_error_spaces: Literal[True]
    scratch_scout_is_not_a_theorem_dependency: Literal[True]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def rejects_scope_expansion(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B93 nonclaim boundary changed")
        return self


class PositiveTerminalRadiusTwoSlabCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b93-positive-terminal-radius-two-slab-v1"]
    sources: SourceLocks
    first_weight: PositiveOffsetWeightLedger
    launch: PositiveRadiusLaunchLedger
    first_gain: FirstBilinearGainLedger
    first_fixed_point: FirstFixedPointLedger
    endpoint: EndpointLedger
    second_weight: SecondWeightLedger
    second_gain: SecondBilinearGainLedger
    second_fixed_point: SecondFixedPointLedger
    gluing: GluingLedger
    retained_radius: RetainedRadiusCorollaryLedger
    scope: ScopeLedger

    @model_validator(mode="after")
    def reconstructs_cross_ledger_chain(self) -> Self:
        if not (
            self.first_weight.initial_radius == self.launch.initial_radius
            and self.first_weight.terminal_radius == self.endpoint.analytic_radius
            and self.first_gain.beta_cap == self.first_fixed_point.beta_cap
            and self.launch.weighted_cap == self.first_fixed_point.launch_cap
            and self.endpoint.weighted_norm_cap == self.second_fixed_point.endpoint_norm_cap
            and self.endpoint.analytic_radius == self.second_weight.initial_radius
            and self.second_weight.alpha == SECOND_ALPHA
            and self.second_gain.beta_cap == self.second_fixed_point.beta_cap
            and self.gluing.combined_horizon == COMBINED_HORIZON
            and self.retained_radius.initial_radius == self.endpoint.analytic_radius
        ):
            raise ValueError("the B93 cross-ledger theorem chain changed")
        return self


@cache
def _certificate() -> PositiveTerminalRadiusTwoSlabCertificate:
    launch_values = _launch_enclosure_values(FIRST_INITIAL_RADIUS)
    return PositiveTerminalRadiusTwoSlabCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            proof_digest=PROOF_DIGEST,
            b92_proof_digest=SOURCE_B92_PROOF_DIGEST,
            b92_test_digest=SOURCE_B92_TEST_DIGEST,
            b56_proof_digest=SOURCE_B56_PROOF_DIGEST,
            b56_test_digest=SOURCE_B56_TEST_DIGEST,
            exact_test_digest=SOURCE_EXACT_TEST_DIGEST,
            b92_transitive_certificate_reconstructed=True,
        ),
        first_weight=PositiveOffsetWeightLedger(
            horizon=FIRST_HORIZON,
            alpha=FIRST_ALPHA,
            terminal_radius=FIRST_TERMINAL_RADIUS,
            initial_radius=FIRST_INITIAL_RADIUS,
            radius_drop=FIRST_RADIUS_DROP,
            positive_floor_triangle_defect_nonpositive=True,
        ),
        launch=PositiveRadiusLaunchLedger(
            support_count=launch_values.support_count,
            field_digest=launch_values.field_digest,
            initial_radius=FIRST_INITIAL_RADIUS,
            sqrt_denominator=SQRT_DENOMINATOR,
            exponential_degree=EXPONENTIAL_DEGREE,
            exponential_argument_cap=EXPONENTIAL_ARGUMENT_CAP,
            maximum_argument=launch_values.maximum_argument,
            maximum_argument_digest=launch_values.maximum_argument_digest,
            weighted_upper=launch_values.weighted_upper,
            weighted_digest=launch_values.weighted_digest,
            weighted_cap=FIRST_LAUNCH_CAP,
            cap_margin=launch_values.cap_margin,
            cap_margin_digest=launch_values.cap_margin_digest,
            integer_lower=LAUNCH_INTEGER_LOWER,
            integer_upper=LAUNCH_INTEGER_UPPER,
            integer_cap_margin=INTEGER_CAP_MARGIN,
            hermitian=launch_values.hermitian,
            mean_zero=launch_values.mean_zero,
            transverse=launch_values.transverse,
        ),
        first_gain=FirstBilinearGainLedger(
            alpha_squared_horizon=FIRST_ALPHA_SQUARED_HORIZON,
            e_lower=E_LOWER,
            e_upper=E_UPPER,
            reciprocal_e_upper=RECIPROCAL_E_UPPER,
            split_below_horizon_margin=FIRST_SPLIT_MARGIN,
            log_exponent=FIRST_LOG_EXPONENT,
            log_argument_upper=FIRST_LOG_ARGUMENT_UPPER,
            log_power_witness=FIRST_LOG_POWER_WITNESS,
            log_comparison_margin=FIRST_LOG_COMPARISON_MARGIN,
            beta_cap=FIRST_BETA_CAP,
            output_derivative_constant=1,
        ),
        first_fixed_point=FirstFixedPointLedger(
            launch_cap=FIRST_LAUNCH_CAP,
            beta_cap=FIRST_BETA_CAP,
            z_cap=FIRST_Z_CAP,
            ball_ratio=FIRST_BALL_RATIO,
            defect_ratio=FIRST_DEFECT_RATIO,
            self_map_ratio=FIRST_SELF_MAP_RATIO,
            self_map_margin=FIRST_SELF_MAP_MARGIN,
            contraction_ratio=FIRST_CONTRACTION_RATIO,
            contraction_margin=FIRST_CONTRACTION_MARGIN,
            d1_cap=FIRST_D1_CAP,
            center_cap=FIRST_CENTER_CAP,
            error_cap=FIRST_ERROR_CAP,
            absolute_defect_cap=FIRST_ABSOLUTE_DEFECT_CAP,
            absolute_self_map_cap=FIRST_ABSOLUTE_SELF_MAP_CAP,
            absolute_self_map_margin=FIRST_ABSOLUTE_SELF_MAP_MARGIN,
        ),
        endpoint=EndpointLedger(
            analytic_radius=FIRST_TERMINAL_RADIUS,
            weighted_norm_cap=ENDPOINT_WEIGHTED_NORM_CAP,
            launch_cap=FIRST_LAUNCH_CAP,
            z_cap=FIRST_Z_CAP,
            ball_ratio=FIRST_BALL_RATIO,
            actual_infinite_endpoint=True,
            finite_endpoint_coefficients_computed=False,
            hermitian_mean_zero_transverse_inherited=True,
        ),
        second_weight=SecondWeightLedger(
            horizon=SECOND_HORIZON,
            alpha=SECOND_ALPHA,
            initial_radius=SECOND_INITIAL_RADIUS,
            terminal_radius=SECOND_TERMINAL_RADIUS,
            radius_drop=SECOND_RADIUS_DROP,
        ),
        second_gain=SecondBilinearGainLedger(
            alpha_squared_horizon=SECOND_ALPHA_SQUARED_HORIZON,
            e_lower=E_LOWER,
            e_upper=E_UPPER,
            reciprocal_e_upper=RECIPROCAL_E_UPPER,
            split_below_horizon_margin=SECOND_SPLIT_MARGIN,
            log_exponent=SECOND_LOG_EXPONENT,
            log_argument_upper=SECOND_LOG_ARGUMENT_UPPER,
            log_power_witness=SECOND_LOG_POWER_WITNESS,
            log_comparison_margin=SECOND_LOG_COMPARISON_MARGIN,
            beta_cap=SECOND_BETA_CAP,
        ),
        second_fixed_point=SecondFixedPointLedger(
            endpoint_norm_cap=ENDPOINT_WEIGHTED_NORM_CAP,
            beta_cap=SECOND_BETA_CAP,
            z_cap=SECOND_Z_CAP,
            ball_ratio=SECOND_BALL_RATIO,
            defect_ratio=SECOND_DEFECT_RATIO,
            self_map_ratio=SECOND_SELF_MAP_RATIO,
            self_map_margin=SECOND_SELF_MAP_MARGIN,
            contraction_ratio=SECOND_CONTRACTION_RATIO,
            contraction_margin=SECOND_CONTRACTION_MARGIN,
            error_cap=SECOND_ERROR_CAP,
            norm_only_actual_endpoint_input=True,
        ),
        gluing=GluingLedger(
            first_horizon=FIRST_HORIZON,
            second_horizon=SECOND_HORIZON,
            combined_horizon=COMBINED_HORIZON,
            first_terminal_radius=FIRST_TERMINAL_RADIUS,
            second_initial_radius=SECOND_INITIAL_RADIUS,
            second_terminal_radius=SECOND_TERMINAL_RADIUS,
            actual_endpoint_reused=True,
            heat_semigroup_and_duhamel_integrals_glued=True,
            piecewise_space_uniqueness=True,
        ),
        retained_radius=RetainedRadiusCorollaryLedger(
            horizon=RETAINED_HORIZON,
            alpha=RETAINED_ALPHA,
            initial_radius=RETAINED_INITIAL_RADIUS,
            terminal_radius=RETAINED_TERMINAL_RADIUS,
            radius_drop=RETAINED_RADIUS_DROP,
            alpha_squared_horizon=RETAINED_ALPHA_SQUARED_HORIZON,
            split_below_horizon_margin=RETAINED_SPLIT_MARGIN,
            log_argument_upper=RETAINED_LOG_ARGUMENT_UPPER,
            log_power_witness=SECOND_LOG_POWER_WITNESS,
            log_comparison_margin=RETAINED_LOG_COMPARISON_MARGIN,
            inherited_beta_cap=SECOND_BETA_CAP,
            inherited_z_cap=SECOND_Z_CAP,
            inherited_ball_ratio=SECOND_BALL_RATIO,
            combined_horizon=RETAINED_COMBINED_HORIZON,
            alternative_to_main_second_slab=True,
            composed_after_main_second_slab=False,
        ),
        scope=ScopeLedger(
            local_frozen_datum_only=True,
            full_infinite_dimensional_error_spaces=True,
            scratch_scout_is_not_a_theorem_dependency=True,
            nonclaims=NONCLAIMS,
        ),
    )


def test_b93_certificate_reconstructs_two_slab_theorem() -> None:
    certificate = _certificate()
    replay = PositiveTerminalRadiusTwoSlabCertificate.model_validate_json(
        certificate.model_dump_json()
    )
    assert replay == certificate
    assert certificate.schema_version == SCHEMA_VERSION
    assert certificate.launch.weighted_digest == EXPECTED_WEIGHTED_LAUNCH_DIGEST
    assert certificate.launch.cap_margin_digest == EXPECTED_LAUNCH_CAP_MARGIN_DIGEST
    assert certificate.first_fixed_point.self_map_margin == FIRST_SELF_MAP_MARGIN
    assert certificate.first_fixed_point.contraction_margin == FIRST_CONTRACTION_MARGIN
    assert certificate.endpoint.weighted_norm_cap == ENDPOINT_WEIGHTED_NORM_CAP
    assert certificate.second_fixed_point.self_map_margin == SECOND_SELF_MAP_MARGIN
    assert certificate.second_fixed_point.contraction_margin == SECOND_CONTRACTION_MARGIN
    assert certificate.gluing.combined_horizon == COMBINED_HORIZON
    assert certificate.retained_radius.combined_horizon == RETAINED_COMBINED_HORIZON


def test_b93_proof_record_matches_executable_scope() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        SOURCE_B92_PROOF_DIGEST,
        SOURCE_B92_TEST_DIGEST,
        EXPECTED_WEIGHTED_LAUNCH_DIGEST,
        "positive terminal radius only adds a nonpositive triangle-defect term",
        "(8/3)alpha2^2 h2-2=3998>0",
        "generic norm-only",
        "actual endpoint",
        "same coefficient field",
        "alternative to the main second slab, not a third slab",
        "No third slab is proved here",
        "Clay Millennium problem",
    )
    for phrase in required_phrases:
        assert phrase in proof


def test_models_are_strict_frozen_and_reject_unexpected_fields() -> None:
    certificate = _certificate()
    ledger_types = (
        SourceLocks,
        PositiveOffsetWeightLedger,
        PositiveRadiusLaunchLedger,
        FirstBilinearGainLedger,
        FirstFixedPointLedger,
        EndpointLedger,
        SecondWeightLedger,
        SecondBilinearGainLedger,
        SecondFixedPointLedger,
        GluingLedger,
        RetainedRadiusCorollaryLedger,
        ScopeLedger,
        PositiveTerminalRadiusTwoSlabCertificate,
    )
    assert all(ledger_type.model_config.get("strict") is True for ledger_type in ledger_types)
    assert all(ledger_type.model_config.get("frozen") is True for ledger_type in ledger_types)
    assert all(ledger_type.model_config.get("extra") == "forbid" for ledger_type in ledger_types)
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        PositiveTerminalRadiusTwoSlabCertificate.model_validate(
            {**_model_payload(certificate), "unexpected": True}
        )


def test_source_and_launch_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_sources = certificate.sources.model_copy(update={"proof_digest": "0" * 64})
    with pytest.raises(ValidationError, match="proof or transitive B92 source packet"):
        SourceLocks.model_validate(_model_payload(forged_sources))

    forged_launch = certificate.launch.model_copy(
        update={
            "initial_radius": FIRST_INITIAL_RADIUS - Fraction(1, 10**12),
            "maximum_argument_digest": "0" * 64,
            "weighted_digest": "1" * 64,
        }
    )
    with pytest.raises(ValidationError, match="positive-radius launch enclosure"):
        PositiveRadiusLaunchLedger.model_validate(_model_payload(forged_launch))

    forged_cap = certificate.launch.model_copy(
        update={
            "weighted_cap": LAUNCH_INTEGER_UPPER,
            "cap_margin": Fraction(1),
            "integer_cap_margin": Fraction(1),
        }
    )
    with pytest.raises(ValidationError, match="positive-radius launch enclosure"):
        PositiveRadiusLaunchLedger.model_validate(_model_payload(forged_cap))


def test_first_slab_weight_gain_and_fixed_point_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_weight = certificate.first_weight.model_copy(
        update={
            "terminal_radius": Fraction(1, 200_000),
            "initial_radius": FIRST_INITIAL_RADIUS - Fraction(1, 200_000),
        }
    )
    with pytest.raises(ValidationError, match="positive-offset first-slab weight"):
        PositiveOffsetWeightLedger.model_validate(_model_payload(forged_weight))

    for field_name in ("split_below_horizon_margin", "log_comparison_margin", "beta_cap"):
        forged_gain = certificate.first_gain.model_copy(
            update={field_name: getattr(certificate.first_gain, field_name) + 1}
        )
        with pytest.raises(ValidationError, match="first-slab bilinear gain"):
            FirstBilinearGainLedger.model_validate(_model_payload(forged_gain))

    for field_name in ("self_map_margin", "contraction_margin"):
        forged_fixed_point = certificate.first_fixed_point.model_copy(
            update={field_name: getattr(certificate.first_fixed_point, field_name) + 1}
        )
        with pytest.raises(ValidationError, match="first-slab fixed-point ledger"):
            FirstFixedPointLedger.model_validate(_model_payload(forged_fixed_point))


def test_endpoint_second_slab_and_gluing_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_endpoint = certificate.endpoint.model_copy(
        update={
            "analytic_radius": Fraction(1, 200_000),
            "weighted_norm_cap": ENDPOINT_WEIGHTED_NORM_CAP - 1,
        }
    )
    with pytest.raises(ValidationError, match="analytic endpoint contract"):
        EndpointLedger.model_validate(_model_payload(forged_endpoint))

    forged_weight = certificate.second_weight.model_copy(
        update={
            "alpha": SECOND_ALPHA - 1,
            "radius_drop": SECOND_RADIUS_DROP - Fraction(1, SECOND_ALPHA),
        }
    )
    with pytest.raises(ValidationError, match="second-slab radius budget"):
        SecondWeightLedger.model_validate(_model_payload(forged_weight))

    for field_name in ("split_below_horizon_margin", "log_comparison_margin", "beta_cap"):
        forged_gain = certificate.second_gain.model_copy(
            update={field_name: getattr(certificate.second_gain, field_name) + 1}
        )
        with pytest.raises(ValidationError, match="second-slab bilinear gain"):
            SecondBilinearGainLedger.model_validate(_model_payload(forged_gain))

    for field_name in ("self_map_margin", "contraction_margin"):
        forged_fixed_point = certificate.second_fixed_point.model_copy(
            update={field_name: getattr(certificate.second_fixed_point, field_name) + 1}
        )
        with pytest.raises(ValidationError, match="second-slab fixed-point ledger"):
            SecondFixedPointLedger.model_validate(_model_payload(forged_fixed_point))

    forged_gluing = certificate.gluing.model_copy(
        update={
            "combined_horizon": COMBINED_HORIZON + SECOND_HORIZON,
            "second_initial_radius": Fraction(1, 200_000),
        }
    )
    with pytest.raises(ValidationError, match="time, radius, or gluing contract"):
        GluingLedger.model_validate(_model_payload(forged_gluing))


def test_retained_radius_and_scope_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_retained = certificate.retained_radius.model_copy(
        update={
            "terminal_radius": Fraction(1, 300_000),
            "log_comparison_margin": RETAINED_LOG_COMPARISON_MARGIN + 1,
            "combined_horizon": COMBINED_HORIZON,
        }
    )
    with pytest.raises(ValidationError, match="retained-radius alternative"):
        RetainedRadiusCorollaryLedger.model_validate(_model_payload(forged_retained))

    forged_scope = certificate.scope.model_copy(update={"nonclaims": NONCLAIMS[:-1]})
    with pytest.raises(ValidationError, match="nonclaim boundary"):
        ScopeLedger.model_validate(_model_payload(forged_scope))
