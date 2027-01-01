from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b56_attenuated_two_scale_launch as b56
import test_b80_symmetric_mode_weighted_window as b80
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ExactField = exact.ExactField
type ExactVector = exact.ExactVector
type Mode = exact.Mode
type ModelPayload = dict[str, object]

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b92-decreasing-radius-first-slab.md"
SOURCE_B56_PROOF_PATH = REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md"
SOURCE_B56_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"
SOURCE_EXACT_TEST_PATH = REPOSITORY_ROOT / "tests/test_finite_support_clean_edge_obstruction.py"
SOURCE_B91_PROOF_PATH = REPOSITORY_ROOT / "proofs/b91-scalar-wiener-ladder-no-go.md"
SOURCE_B91_TEST_PATH = REPOSITORY_ROOT / "tests/test_b91_scalar_wiener_ladder_no_go.py"
SOURCE_B80_PROOF_PATH = REPOSITORY_ROOT / "proofs/b80-symmetric-mode-weighted-window.md"
SOURCE_B80_TEST_PATH = REPOSITORY_ROOT / "tests/test_b80_symmetric_mode_weighted_window.py"

SOURCE_B56_PROOF_DIGEST: Digest = "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097"
SOURCE_B56_TEST_DIGEST: Digest = "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
SOURCE_EXACT_TEST_DIGEST: Digest = (
    "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346"
)
SOURCE_B91_PROOF_DIGEST: Digest = "087958dc0ce03cf58bc53a61615f6f3341f648c887adc795e373c295120e3710"
SOURCE_B91_TEST_DIGEST: Digest = "2edd6b537059f7310fc0f795bf3b700ac6048156fb2b40504701b17e79e40867"
SOURCE_B80_PROOF_DIGEST: Digest = "20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835"
SOURCE_B80_TEST_DIGEST: Digest = "c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22"

SCHEMA_VERSION: Literal["b92-decreasing-radius-first-slab-v1"] = (
    "b92-decreasing-radius-first-slab-v1"
)
HORIZON = Fraction(1, 1_024_000_000_000)
ALPHA = 100_000_000
INITIAL_RADIUS = Fraction(1, 10_240)
TERMINAL_RADIUS = Fraction(0)

SQRT_DENOMINATOR = 10**12
EXPONENTIAL_DEGREE = 60
EXPONENTIAL_ARGUMENT_CAP = Fraction(5)
EXPECTED_MAXIMUM_ARGUMENT = Fraction(
    8_856_390_136_505_957,
    2_560_000_000_000_000,
)
WEIGHTED_LAUNCH_CAP = Fraction(5_000_000)
EXPECTED_WEIGHTED_LAUNCH_DIGEST: Digest = (
    "0d3d84d679466e90c52da121210f18ceae60e1df4952fb2014a10ea7a27d528a"
)
EXPECTED_LAUNCH_SUPPORT = 44
EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"

E_LOWER = Fraction(8, 3)
E_UPPER = Fraction(3)
ALPHA_SQUARED_HORIZON = Fraction(78_125, 8)
LOG_ARGUMENT_UPPER = Fraction(234_375, 16)
LOG_POWER_WITNESS = E_LOWER**10
LOG_COMPARISON_MARGIN = Fraction(3_340_259_809, 944_784)
SPLIT_BELOW_HORIZON_MARGIN = E_LOWER * ALPHA_SQUARED_HORIZON - 2
BETA_CAP = Fraction(9, 200_000_000)

EXPECTED_RATE_GROUPS = 630
EXPECTED_D1_MODES = 622
EXPECTED_CENTER_MODES = 658
EXPECTED_CENTER_NON_SHEAR_MODES = 654
EXPECTED_RATE_GROUP_DIGEST: Digest = (
    "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"
)
EXPECTED_PAIRED_CHECKS = EXPECTED_LAUNCH_SUPPORT**2
EXPECTED_ZERO_OUTPUT_CHECKS = EXPECTED_LAUNCH_SUPPORT
EXPECTED_LONGITUDINAL_FORGERY_FAILURES = 1_930
EXPECTED_OUTPUT_DERIVATIVE_FORGERY_FAILURES = 960
EXPECTED_SYMMETRIC_FACTOR_FORGERY_FAILURES = 1_280

Z_CAP = Fraction(9, 40)
BALL_RATIO = Fraction(2, 5)
ERROR_RADIUS_CAP = WEIGHTED_LAUNCH_CAP * BALL_RATIO
D1_CAP = BETA_CAP * WEIGHTED_LAUNCH_CAP**2
CENTER_CAP = WEIGHTED_LAUNCH_CAP + D1_CAP
DEFECT_RATIO = Z_CAP**2 * (2 + Z_CAP)
SELF_MAP_RATIO = DEFECT_RATIO + Z_CAP * (2 * (1 + Z_CAP) * BALL_RATIO + BALL_RATIO**2)
SELF_MAP_MARGIN = BALL_RATIO - SELF_MAP_RATIO
CONTRACTION_RATIO = 2 * Z_CAP * (1 + Z_CAP + BALL_RATIO)
CONTRACTION_MARGIN = 1 - CONTRACTION_RATIO
ABSOLUTE_DEFECT_CAP = WEIGHTED_LAUNCH_CAP * DEFECT_RATIO
ABSOLUTE_SELF_MAP_CAP = WEIGHTED_LAUNCH_CAP * SELF_MAP_RATIO
ABSOLUTE_SELF_MAP_MARGIN = WEIGHTED_LAUNCH_CAP * SELF_MAP_MARGIN

B80_DILATION = 4_394
B80_NORMALIZED_HORIZON = Fraction(12_877_599_369_500_853, 10**21)
B80_PHYSICAL_HORIZON = Fraction(
    990_584_566_884_681,
    1_485_172_000_000_000_000_000_000_000,
)
B80_EXTENSION = Fraction(
    459_778_714_365_319,
    1_485_172_000_000_000_000_000_000_000,
)
B80_RATIO = Fraction(1_450_363_281_250_000, 990_584_566_884_681)

NONCLAIMS = (
    "no second slab is proved",
    "no B87 basin entry is proved",
    "no global continuation for the datum is proved",
    "no arbitrary-data regularity is proved",
    "no Clay Millennium problem solution is claimed",
)


def _digest(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _model_payload(model: BaseModel) -> ModelPayload:
    return {name: getattr(model, name) for name in type(model).model_fields}


def _upward_sqrt(value: NonnegativeRational) -> NonnegativeRational:
    scaled = (value.numerator * SQRT_DENOMINATOR**2 + value.denominator - 1) // value.denominator
    numerator = math.isqrt(scaled)
    if numerator * numerator < scaled:
        numerator += 1
    result = Fraction(numerator, SQRT_DENOMINATOR)
    if result * result < value:
        raise ValueError("the rational square-root enclosure rounded downward")
    return result


def _upward_exponential(value: NonnegativeRational) -> PositiveRational:
    if not Fraction(0) <= value <= EXPONENTIAL_ARGUMENT_CAP:
        raise ValueError("the exponential argument exceeded the frozen Taylor cap")
    term = Fraction(1)
    partial = term
    for degree in range(1, EXPONENTIAL_DEGREE + 2):
        term *= value / degree
        if degree <= EXPONENTIAL_DEGREE:
            partial += term
    ratio = EXPONENTIAL_ARGUMENT_CAP / (EXPONENTIAL_DEGREE + 2)
    return partial + term / (1 - ratio)


class _LaunchEnclosureValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    field_digest: Digest
    maximum_argument: PositiveRational
    weighted_upper: PositiveRational
    weighted_digest: Digest
    hermitian: Literal[True]
    mean_zero: Literal[True]
    transverse: Literal[True]


@cache
def _launch_enclosure_values() -> _LaunchEnclosureValues:
    launch = b56._composite(b56.AMPLITUDE)
    weighted_upper = Fraction(0)
    maximum_argument = Fraction(0)
    for mode, value in launch.items():
        mode_radius = _upward_sqrt(Fraction(exact._mode_squared(mode)))
        coefficient_square = sum(
            (component[0] ** 2 + component[1] ** 2 for component in value),
            Fraction(0),
        )
        coefficient_magnitude = _upward_sqrt(coefficient_square)
        argument = INITIAL_RADIUS * mode_radius
        maximum_argument = max(maximum_argument, argument)
        weighted_upper += _upward_exponential(argument) * coefficient_magnitude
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
    return _LaunchEnclosureValues(
        support_count=len(launch),
        field_digest=_field_digest(launch),
        maximum_argument=maximum_argument,
        weighted_upper=weighted_upper,
        weighted_digest=_fraction_digest(weighted_upper),
        hermitian=True,
        mean_zero=True,
        transverse=True,
    )


def _active_rate_groups(
    launch: ExactField,
) -> dict[tuple[Mode, int], ExactVector]:
    curl = exact._field_curl(launch)
    groups: defaultdict[tuple[Mode, int], ExactVector] = defaultdict(lambda: exact.ZERO_VECTOR)
    for left_mode, left_value in launch.items():
        for right_mode, right_curl in curl.items():
            output_mode = exact._add_modes(left_mode, right_mode)
            projected = exact._project_mode(
                output_mode,
                exact._vector_cross(left_value, right_curl),
            )
            if projected == exact.ZERO_VECTOR:
                continue
            input_rate = exact._mode_squared(left_mode) + exact._mode_squared(right_mode)
            key = output_mode, input_rate
            groups[key] = exact._vector_add(groups[key], projected)
    return {key: value for key, value in groups.items() if value != exact.ZERO_VECTOR}


def _rate_group_digest(
    groups: dict[tuple[Mode, int], ExactVector],
) -> Digest:
    rows: list[object] = []
    for (mode, rate), value in sorted(groups.items()):
        components = [
            [
                [component[0].numerator, component[0].denominator],
                [component[1].numerator, component[1].denominator],
            ]
            for component in value
        ]
        rows.append([list(mode), rate, components])
    payload = json.dumps(rows, separators=(",", ":"), sort_keys=False).encode()
    return hashlib.sha256(payload).hexdigest()


def _paired_rotational(
    left_mode: Mode,
    left_value: ExactVector,
    right_mode: Mode,
    right_value: ExactVector,
) -> ExactVector:
    output_mode = exact._add_modes(left_mode, right_mode)
    left_curl = exact._vector_scale(
        exact._vector_cross(exact._mode_vector(left_mode), left_value),
        exact.IMAGINARY_UNIT,
    )
    right_curl = exact._vector_scale(
        exact._vector_cross(exact._mode_vector(right_mode), right_value),
        exact.IMAGINARY_UNIT,
    )
    return exact._project_mode(
        output_mode,
        exact._vector_add(
            exact._vector_cross(left_value, right_curl),
            exact._vector_cross(right_value, left_curl),
        ),
    )


def _output_divergence(
    left_mode: Mode,
    left_value: ExactVector,
    right_mode: Mode,
    right_value: ExactVector,
) -> ExactVector:
    output_mode = exact._add_modes(left_mode, right_mode)
    output_vector = exact._mode_vector(output_mode)
    tensor_divergence = exact._vector_add(
        exact._vector_scale(
            left_value,
            exact._vector_dot(output_vector, right_value),
        ),
        exact._vector_scale(
            right_value,
            exact._vector_dot(output_vector, left_value),
        ),
    )
    return exact._project_mode(
        output_mode,
        exact._vector_scale(tensor_divergence, (Fraction(0), Fraction(-1))),
    )


def _parent_derivative_forgery(
    left_mode: Mode,
    left_value: ExactVector,
    right_mode: Mode,
    right_value: ExactVector,
) -> ExactVector:
    output_mode = exact._add_modes(left_mode, right_mode)
    parent_vector = exact._mode_vector(right_mode)
    forged = exact._vector_add(
        exact._vector_scale(
            left_value,
            exact._vector_dot(parent_vector, right_value),
        ),
        exact._vector_scale(
            right_value,
            exact._vector_dot(parent_vector, left_value),
        ),
    )
    return exact._project_mode(
        output_mode,
        exact._vector_scale(forged, (Fraction(0), Fraction(-1))),
    )


class _StructuralValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    rate_groups: PositiveInteger
    d1_modes: PositiveInteger
    center_modes: PositiveInteger
    center_non_shear_modes: PositiveInteger
    rate_group_digest: Digest
    paired_checks: PositiveInteger
    zero_output_checks: PositiveInteger
    longitudinal_forgery_failures: PositiveInteger
    output_derivative_forgery_failures: PositiveInteger
    symmetric_factor_forgery_failures: PositiveInteger


@cache
def _structural_values() -> _StructuralValues:
    launch = b56._composite(b56.AMPLITUDE)
    groups = _active_rate_groups(launch)
    d1_modes = {mode for mode, _ in groups}
    center_modes = d1_modes | set(launch)
    paired_checks = 0
    zero_output_checks = 0
    longitudinal_failures = 0
    derivative_failures = 0
    factor_failures = 0
    for left_mode, left_value in launch.items():
        for right_mode, right_value in launch.items():
            rotational = _paired_rotational(
                left_mode,
                left_value,
                right_mode,
                right_value,
            )
            divergence = _output_divergence(
                left_mode,
                left_value,
                right_mode,
                right_value,
            )
            if rotational != divergence:
                raise ValueError("the paired rotational/output-divergence identity failed")
            paired_checks += 1
            if exact._add_modes(left_mode, right_mode) == exact.ZERO_MODE:
                zero_output_checks += 1
                if rotational != exact.ZERO_VECTOR:
                    raise ValueError("the paired output derivative created a mean mode")
            forged_left = exact._vector_add(left_value, exact._mode_vector(left_mode))
            if _paired_rotational(
                left_mode,
                forged_left,
                right_mode,
                right_value,
            ) != _output_divergence(
                left_mode,
                forged_left,
                right_mode,
                right_value,
            ):
                longitudinal_failures += 1
            if rotational != _parent_derivative_forgery(
                left_mode,
                left_value,
                right_mode,
                right_value,
            ):
                derivative_failures += 1
            doubled = exact._vector_scale(divergence, (Fraction(2), Fraction(0)))
            if rotational != doubled:
                factor_failures += 1
    return _StructuralValues(
        rate_groups=len(groups),
        d1_modes=len(d1_modes),
        center_modes=len(center_modes),
        center_non_shear_modes=sum(mode[:2] != (0, 0) for mode in center_modes),
        rate_group_digest=_rate_group_digest(groups),
        paired_checks=paired_checks,
        zero_output_checks=zero_output_checks,
        longitudinal_forgery_failures=longitudinal_failures,
        output_derivative_forgery_failures=derivative_failures,
        symmetric_factor_forgery_failures=factor_failures,
    )


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    b56_proof_digest: Digest
    b56_test_digest: Digest
    exact_test_digest: Digest
    b91_proof_digest: Digest
    b91_test_digest: Digest
    b80_proof_digest: Digest
    b80_test_digest: Digest

    @model_validator(mode="after")
    def locks_every_upstream_source(self) -> Self:
        observed = (
            self.b56_proof_digest,
            self.b56_test_digest,
            self.exact_test_digest,
            self.b91_proof_digest,
            self.b91_test_digest,
            self.b80_proof_digest,
            self.b80_test_digest,
        )
        expected = (
            SOURCE_B56_PROOF_DIGEST,
            SOURCE_B56_TEST_DIGEST,
            SOURCE_EXACT_TEST_DIGEST,
            SOURCE_B91_PROOF_DIGEST,
            SOURCE_B91_TEST_DIGEST,
            SOURCE_B80_PROOF_DIGEST,
            SOURCE_B80_TEST_DIGEST,
        )
        actual = (
            _digest(SOURCE_B56_PROOF_PATH),
            _digest(SOURCE_B56_TEST_PATH),
            _digest(SOURCE_EXACT_TEST_PATH),
            _digest(SOURCE_B91_PROOF_PATH),
            _digest(SOURCE_B91_TEST_PATH),
            _digest(SOURCE_B80_PROOF_PATH),
            _digest(SOURCE_B80_TEST_PATH),
        )
        if observed != expected or actual != expected:
            raise ValueError("the sealed B92 source packet changed")
        return self


class LaunchLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    field_digest: Digest
    hermitian: Literal[True]
    mean_zero: Literal[True]
    transverse: Literal[True]

    @model_validator(mode="after")
    def reconstructs_literal_launch(self) -> Self:
        values = _launch_enclosure_values()
        if (
            self.support_count,
            self.field_digest,
            self.hermitian,
            self.mean_zero,
            self.transverse,
        ) != (
            EXPECTED_LAUNCH_SUPPORT,
            EXPECTED_LAUNCH_DIGEST,
            values.hermitian,
            values.mean_zero,
            values.transverse,
        ) or (values.support_count, values.field_digest) != (
            EXPECTED_LAUNCH_SUPPORT,
            EXPECTED_LAUNCH_DIGEST,
        ):
            raise ValueError("the canonical 44-row B56 launch changed")
        return self


class DecreasingWeightLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizon: PositiveRational
    alpha: PositiveInteger
    initial_radius: PositiveRational
    terminal_radius: NonnegativeRational
    strictly_decreasing: Literal[True]
    sqrt_denominator: PositiveInteger
    exponential_degree: PositiveInteger
    exponential_argument_cap: PositiveRational
    maximum_argument: PositiveRational
    weighted_launch_upper: PositiveRational
    weighted_launch_digest: Digest
    weighted_launch_cap: PositiveRational
    weighted_launch_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_weight_and_upward_enclosure(self) -> Self:
        values = _launch_enclosure_values()
        expected = (
            HORIZON,
            ALPHA,
            INITIAL_RADIUS,
            TERMINAL_RADIUS,
            SQRT_DENOMINATOR,
            EXPONENTIAL_DEGREE,
            EXPONENTIAL_ARGUMENT_CAP,
            EXPECTED_MAXIMUM_ARGUMENT,
            values.weighted_upper,
            EXPECTED_WEIGHTED_LAUNCH_DIGEST,
            WEIGHTED_LAUNCH_CAP,
            WEIGHTED_LAUNCH_CAP - values.weighted_upper,
        )
        observed = (
            self.horizon,
            self.alpha,
            self.initial_radius,
            self.terminal_radius,
            self.sqrt_denominator,
            self.exponential_degree,
            self.exponential_argument_cap,
            self.maximum_argument,
            self.weighted_launch_upper,
            self.weighted_launch_digest,
            self.weighted_launch_cap,
            self.weighted_launch_margin,
        )
        if observed != expected:
            raise ValueError("the decreasing radius or upward launch enclosure changed")
        if not (
            self.initial_radius == self.alpha * self.horizon
            and self.initial_radius > self.terminal_radius == 0
            and values.maximum_argument == EXPECTED_MAXIMUM_ARGUMENT
            and values.maximum_argument < self.exponential_argument_cap
            and values.weighted_digest == EXPECTED_WEIGHTED_LAUNCH_DIGEST
            and self.weighted_launch_margin > 0
        ):
            raise ValueError("the decreasing-radius launch gate is not strict")
        return self


class BilinearGainLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    alpha_squared_horizon: PositiveRational
    e_lower: PositiveRational
    e_upper: PositiveRational
    log_argument_upper: PositiveRational
    log_power_witness: PositiveRational
    log_comparison_margin: PositiveRational
    split_below_horizon_margin: PositiveRational
    beta_cap: PositiveRational
    output_derivative_constant: Literal[1]

    @model_validator(mode="after")
    def reconstructs_rational_beta_bound(self) -> Self:
        expected = (
            ALPHA_SQUARED_HORIZON,
            E_LOWER,
            E_UPPER,
            LOG_ARGUMENT_UPPER,
            LOG_POWER_WITNESS,
            LOG_COMPARISON_MARGIN,
            SPLIT_BELOW_HORIZON_MARGIN,
            BETA_CAP,
            1,
        )
        observed = (
            self.alpha_squared_horizon,
            self.e_lower,
            self.e_upper,
            self.log_argument_upper,
            self.log_power_witness,
            self.log_comparison_margin,
            self.split_below_horizon_margin,
            self.beta_cap,
            self.output_derivative_constant,
        )
        if observed != expected:
            raise ValueError("the rational decreasing-radius beta witness changed")
        if not (
            self.alpha_squared_horizon == ALPHA**2 * HORIZON
            and self.log_power_witness - self.log_argument_upper == self.log_comparison_margin
            and self.log_comparison_margin > 0
            and self.e_lower > 2
            and self.split_below_horizon_margin
            == self.e_lower * self.alpha_squared_horizon - 2
            == Fraction(78_119, 3)
            and self.split_below_horizon_margin > 0
            and self.beta_cap == 12 * Fraction(3, 8) / ALPHA
        ):
            raise ValueError("the rational beta cap is not reconstructed")
        return self


class StructuralLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    rate_groups: PositiveInteger
    d1_modes: PositiveInteger
    center_modes: PositiveInteger
    center_non_shear_modes: PositiveInteger
    rate_group_digest: Digest
    paired_checks: PositiveInteger
    zero_output_checks: PositiveInteger
    longitudinal_forgery_failures: PositiveInteger
    output_derivative_forgery_failures: PositiveInteger
    symmetric_factor_forgery_failures: PositiveInteger
    all_paired_identities_exact: Literal[True]

    @model_validator(mode="after")
    def reconstructs_counts_identity_and_mutations(self) -> Self:
        values = _structural_values()
        observed = (
            self.rate_groups,
            self.d1_modes,
            self.center_modes,
            self.center_non_shear_modes,
            self.rate_group_digest,
            self.paired_checks,
            self.zero_output_checks,
            self.longitudinal_forgery_failures,
            self.output_derivative_forgery_failures,
            self.symmetric_factor_forgery_failures,
        )
        expected = (
            EXPECTED_RATE_GROUPS,
            EXPECTED_D1_MODES,
            EXPECTED_CENTER_MODES,
            EXPECTED_CENTER_NON_SHEAR_MODES,
            EXPECTED_RATE_GROUP_DIGEST,
            EXPECTED_PAIRED_CHECKS,
            EXPECTED_ZERO_OUTPUT_CHECKS,
            EXPECTED_LONGITUDINAL_FORGERY_FAILURES,
            EXPECTED_OUTPUT_DERIVATIVE_FORGERY_FAILURES,
            EXPECTED_SYMMETRIC_FACTOR_FORGERY_FAILURES,
        )
        if observed != expected or values.model_dump() != self.model_dump(
            exclude={"all_paired_identities_exact"}
        ):
            raise ValueError("the exact B92 structural or paired ledger changed")
        if not (
            self.longitudinal_forgery_failures > 0
            and self.output_derivative_forgery_failures > 0
            and self.symmetric_factor_forgery_failures > 0
        ):
            raise ValueError("a material paired-kernel mutation escaped detection")
        return self


class FixedPointLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    weighted_launch_cap: PositiveRational
    beta_cap: PositiveRational
    z_cap: PositiveRational
    ball_ratio: PositiveRational
    error_radius_cap: PositiveRational
    d1_cap: PositiveRational
    center_cap: PositiveRational
    defect_ratio: PositiveRational
    self_map_ratio: PositiveRational
    self_map_margin: PositiveRational
    contraction_ratio: PositiveRational
    contraction_margin: PositiveRational
    absolute_defect_cap: PositiveRational
    absolute_self_map_cap: PositiveRational
    absolute_self_map_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_strict_ball(self) -> Self:
        observed = (
            self.weighted_launch_cap,
            self.beta_cap,
            self.z_cap,
            self.ball_ratio,
            self.error_radius_cap,
            self.d1_cap,
            self.center_cap,
            self.defect_ratio,
            self.self_map_ratio,
            self.self_map_margin,
            self.contraction_ratio,
            self.contraction_margin,
            self.absolute_defect_cap,
            self.absolute_self_map_cap,
            self.absolute_self_map_margin,
        )
        expected = (
            WEIGHTED_LAUNCH_CAP,
            BETA_CAP,
            Z_CAP,
            BALL_RATIO,
            ERROR_RADIUS_CAP,
            D1_CAP,
            CENTER_CAP,
            DEFECT_RATIO,
            SELF_MAP_RATIO,
            SELF_MAP_MARGIN,
            CONTRACTION_RATIO,
            CONTRACTION_MARGIN,
            ABSOLUTE_DEFECT_CAP,
            ABSOLUTE_SELF_MAP_CAP,
            ABSOLUTE_SELF_MAP_MARGIN,
        )
        if observed != expected:
            raise ValueError("the B92 first-Picard fixed-point ledger changed")
        if not (
            self.z_cap == self.beta_cap * self.weighted_launch_cap
            and self.self_map_ratio < self.ball_ratio
            and self.self_map_margin == self.ball_ratio - self.self_map_ratio > 0
            and self.contraction_ratio < 1
            and self.contraction_margin == 1 - self.contraction_ratio > 0
        ):
            raise ValueError("the B92 self-map or contraction is not strict")
        return self


class B80ComparisonLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    normalized_horizon: PositiveRational
    dilation: PositiveInteger
    physical_horizon: PositiveRational
    b92_horizon: PositiveRational
    extension: PositiveRational
    horizon_ratio: PositiveRational
    independent_not_concatenated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_physical_extension(self) -> Self:
        physical_horizon = b80.TARGET_HORIZON / b56.COMMON_DILATION**2
        expected = (
            B80_NORMALIZED_HORIZON,
            B80_DILATION,
            B80_PHYSICAL_HORIZON,
            HORIZON,
            B80_EXTENSION,
            B80_RATIO,
        )
        observed = (
            self.normalized_horizon,
            self.dilation,
            self.physical_horizon,
            self.b92_horizon,
            self.extension,
            self.horizon_ratio,
        )
        if observed != expected or (
            b80.TARGET_HORIZON,
            b56.COMMON_DILATION,
            physical_horizon,
            HORIZON - physical_horizon,
            HORIZON / physical_horizon,
        ) != (
            B80_NORMALIZED_HORIZON,
            B80_DILATION,
            B80_PHYSICAL_HORIZON,
            B80_EXTENSION,
            B80_RATIO,
        ):
            raise ValueError("the exact B80-to-B92 physical-time comparison changed")
        if not self.extension > 0 or not self.horizon_ratio > 1:
            raise ValueError("B92 does not strictly extend the B80 physical endpoint")
        return self


class ScopeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    full_infinite_dimensional_ball: Literal[True]
    unique_fixed_point_in_certified_ball: Literal[True]
    all_xh_uniqueness_uses_short_subinterval_argument: Literal[True]
    terminal_analytic_radius_zero: Literal[True]
    b80_terminal_ball_used_or_concatenated: Literal[False]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def freezes_scope(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B92 theorem boundary changed")
        return self


class DecreasingRadiusFirstSlabCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b92-decreasing-radius-first-slab-v1"]
    sources: SourceLocks
    launch: LaunchLedger
    weight: DecreasingWeightLedger
    bilinear_gain: BilinearGainLedger
    structure: StructuralLedger
    fixed_point: FixedPointLedger
    b80_comparison: B80ComparisonLedger
    scope: ScopeLedger


@cache
def _certificate() -> DecreasingRadiusFirstSlabCertificate:
    launch_values = _launch_enclosure_values()
    structural_values = _structural_values()
    return DecreasingRadiusFirstSlabCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            b56_proof_digest=_digest(SOURCE_B56_PROOF_PATH),
            b56_test_digest=_digest(SOURCE_B56_TEST_PATH),
            exact_test_digest=_digest(SOURCE_EXACT_TEST_PATH),
            b91_proof_digest=_digest(SOURCE_B91_PROOF_PATH),
            b91_test_digest=_digest(SOURCE_B91_TEST_PATH),
            b80_proof_digest=_digest(SOURCE_B80_PROOF_PATH),
            b80_test_digest=_digest(SOURCE_B80_TEST_PATH),
        ),
        launch=LaunchLedger(
            support_count=launch_values.support_count,
            field_digest=launch_values.field_digest,
            hermitian=True,
            mean_zero=True,
            transverse=True,
        ),
        weight=DecreasingWeightLedger(
            horizon=HORIZON,
            alpha=ALPHA,
            initial_radius=INITIAL_RADIUS,
            terminal_radius=TERMINAL_RADIUS,
            strictly_decreasing=True,
            sqrt_denominator=SQRT_DENOMINATOR,
            exponential_degree=EXPONENTIAL_DEGREE,
            exponential_argument_cap=EXPONENTIAL_ARGUMENT_CAP,
            maximum_argument=launch_values.maximum_argument,
            weighted_launch_upper=launch_values.weighted_upper,
            weighted_launch_digest=launch_values.weighted_digest,
            weighted_launch_cap=WEIGHTED_LAUNCH_CAP,
            weighted_launch_margin=WEIGHTED_LAUNCH_CAP - launch_values.weighted_upper,
        ),
        bilinear_gain=BilinearGainLedger(
            alpha_squared_horizon=ALPHA_SQUARED_HORIZON,
            e_lower=E_LOWER,
            e_upper=E_UPPER,
            log_argument_upper=LOG_ARGUMENT_UPPER,
            log_power_witness=LOG_POWER_WITNESS,
            log_comparison_margin=LOG_COMPARISON_MARGIN,
            split_below_horizon_margin=SPLIT_BELOW_HORIZON_MARGIN,
            beta_cap=BETA_CAP,
            output_derivative_constant=1,
        ),
        structure=StructuralLedger(
            rate_groups=structural_values.rate_groups,
            d1_modes=structural_values.d1_modes,
            center_modes=structural_values.center_modes,
            center_non_shear_modes=structural_values.center_non_shear_modes,
            rate_group_digest=structural_values.rate_group_digest,
            paired_checks=structural_values.paired_checks,
            zero_output_checks=structural_values.zero_output_checks,
            longitudinal_forgery_failures=structural_values.longitudinal_forgery_failures,
            output_derivative_forgery_failures=(
                structural_values.output_derivative_forgery_failures
            ),
            symmetric_factor_forgery_failures=(structural_values.symmetric_factor_forgery_failures),
            all_paired_identities_exact=True,
        ),
        fixed_point=FixedPointLedger(
            weighted_launch_cap=WEIGHTED_LAUNCH_CAP,
            beta_cap=BETA_CAP,
            z_cap=Z_CAP,
            ball_ratio=BALL_RATIO,
            error_radius_cap=ERROR_RADIUS_CAP,
            d1_cap=D1_CAP,
            center_cap=CENTER_CAP,
            defect_ratio=DEFECT_RATIO,
            self_map_ratio=SELF_MAP_RATIO,
            self_map_margin=SELF_MAP_MARGIN,
            contraction_ratio=CONTRACTION_RATIO,
            contraction_margin=CONTRACTION_MARGIN,
            absolute_defect_cap=ABSOLUTE_DEFECT_CAP,
            absolute_self_map_cap=ABSOLUTE_SELF_MAP_CAP,
            absolute_self_map_margin=ABSOLUTE_SELF_MAP_MARGIN,
        ),
        b80_comparison=B80ComparisonLedger(
            normalized_horizon=B80_NORMALIZED_HORIZON,
            dilation=B80_DILATION,
            physical_horizon=B80_PHYSICAL_HORIZON,
            b92_horizon=HORIZON,
            extension=B80_EXTENSION,
            horizon_ratio=B80_RATIO,
            independent_not_concatenated=True,
        ),
        scope=ScopeLedger(
            full_infinite_dimensional_ball=True,
            unique_fixed_point_in_certified_ball=True,
            all_xh_uniqueness_uses_short_subinterval_argument=True,
            terminal_analytic_radius_zero=True,
            b80_terminal_ball_used_or_concatenated=False,
            nonclaims=NONCLAIMS,
        ),
    )


def test_certificate_reconstructs_full_first_slab() -> None:
    certificate = _certificate()
    replay = DecreasingRadiusFirstSlabCertificate.model_validate_json(certificate.model_dump_json())
    assert replay == certificate
    assert certificate.weight.weighted_launch_margin > 0
    assert certificate.fixed_point.self_map_margin == Fraction(79, 2_560)
    assert certificate.fixed_point.contraction_margin == Fraction(43, 160)
    assert certificate.b80_comparison.extension > 0
    assert certificate.scope.terminal_analytic_radius_zero


def test_source_and_literal_launch_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_sources = certificate.sources.model_copy(update={"b56_test_digest": "0" * 64})
    with pytest.raises(ValidationError, match="sealed B92 source packet"):
        SourceLocks.model_validate(_model_payload(forged_sources))

    forged_launch = certificate.launch.model_copy(
        update={"support_count": 45, "field_digest": "0" * 64}
    )
    with pytest.raises(ValidationError, match="canonical 44-row B56 launch"):
        LaunchLedger.model_validate(_model_payload(forged_launch))


def test_weight_and_upward_enclosure_forgeries_are_rejected() -> None:
    weight = _certificate().weight
    forged_direction = weight.model_copy(
        update={"initial_radius": Fraction(1, 20_480), "terminal_radius": Fraction(1, 20_480)}
    )
    with pytest.raises(
        ValidationError,
        match="decreasing radius or upward launch enclosure",
    ):
        DecreasingWeightLedger.model_validate(_model_payload(forged_direction))

    forged_enclosure = weight.model_copy(
        update={
            "weighted_launch_upper": weight.weighted_launch_upper - 1,
            "weighted_launch_digest": _fraction_digest(weight.weighted_launch_upper - 1),
            "weighted_launch_margin": weight.weighted_launch_margin + 1,
        }
    )
    with pytest.raises(
        ValidationError,
        match="decreasing radius or upward launch enclosure",
    ):
        DecreasingWeightLedger.model_validate(_model_payload(forged_enclosure))


def test_beta_and_paired_kernel_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_beta = certificate.bilinear_gain.model_copy(
        update={
            "log_comparison_margin": certificate.bilinear_gain.log_comparison_margin + 1,
            "beta_cap": certificate.bilinear_gain.beta_cap - Fraction(1, 10**12),
        }
    )
    with pytest.raises(ValidationError, match="rational decreasing-radius beta"):
        BilinearGainLedger.model_validate(_model_payload(forged_beta))

    forged_split_witness = certificate.bilinear_gain.model_copy(
        update={
            "split_below_horizon_margin": (certificate.bilinear_gain.split_below_horizon_margin + 1)
        }
    )
    with pytest.raises(ValidationError, match="rational decreasing-radius beta"):
        BilinearGainLedger.model_validate(_model_payload(forged_split_witness))

    forged_structure = certificate.structure.model_copy(
        update={
            "paired_checks": certificate.structure.paired_checks - 1,
            "rate_group_digest": "0" * 64,
        }
    )
    with pytest.raises(ValidationError, match="structural or paired ledger"):
        StructuralLedger.model_validate(_model_payload(forged_structure))

    for field_name in (
        "longitudinal_forgery_failures",
        "output_derivative_forgery_failures",
        "symmetric_factor_forgery_failures",
    ):
        forged_mutation_count = certificate.structure.model_copy(
            update={field_name: getattr(certificate.structure, field_name) - 1}
        )
        with pytest.raises(ValidationError, match="structural or paired ledger"):
            StructuralLedger.model_validate(_model_payload(forged_mutation_count))


def test_fixed_point_b80_and_scope_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_fixed_point = certificate.fixed_point.model_copy(
        update={
            "self_map_ratio": certificate.fixed_point.ball_ratio,
            "self_map_margin": Fraction(1, 10),
        }
    )
    with pytest.raises(ValidationError, match="first-Picard fixed-point ledger"):
        FixedPointLedger.model_validate(_model_payload(forged_fixed_point))

    forged_comparison = certificate.b80_comparison.model_copy(
        update={
            "extension": certificate.b80_comparison.extension + 1,
            "horizon_ratio": certificate.b80_comparison.horizon_ratio + 1,
        }
    )
    with pytest.raises(ValidationError, match="B80-to-B92 physical-time comparison"):
        B80ComparisonLedger.model_validate(_model_payload(forged_comparison))

    forged_scope = certificate.scope.model_copy(
        update={"nonclaims": certificate.scope.nonclaims[:-1]}
    )
    with pytest.raises(ValidationError, match="B92 theorem boundary"):
        ScopeLedger.model_validate(_model_payload(forged_scope))


def test_proof_records_complete_space_uniqueness_comparison_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    for statement in (
        "C([0,h],ell^1(Z^3;C^3))",
        "short-subinterval Volterra argument",
        "0d3d84d679466e90c52da121210f18ceae60e1df4952fb2014a10ea7a27d528a",
        "459778714365319/1485172000000000000000000000",
        "declared analytic radius is exhausted",
        "654 non-shear center modes",
        "no Clay Millennium problem solution",
    ):
        assert statement in proof
