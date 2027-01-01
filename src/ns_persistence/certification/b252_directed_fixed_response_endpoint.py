from __future__ import annotations

import argparse
import hashlib
import logging
import math
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b249_exact_dyadic_trial as b249
from ns_persistence.certification import b250_exact_trial_injectivity as b250
from ns_persistence.certification import b251_fixed_response_completion as b251
from ns_persistence.experiments import b245_block_schur_continuation as b245
from ns_persistence.types import Sha256Digest

type LongDoubleArray = npt.NDArray[np.longdouble]
type IntegerMatrix = npt.NDArray[np.int64]
type ComplexIntervalArray = tuple[
    LongDoubleArray,
    LongDoubleArray,
    LongDoubleArray,
    LongDoubleArray,
]
type RealIntervalArray = tuple[LongDoubleArray, LongDoubleArray]
type GaussianFraction = tuple[Fraction, Fraction]
type GaussianFractionMatrix = tuple[tuple[GaussianFraction, ...], ...]
type IntegerIntervalMatrix = tuple[
    list[list[int]],
    list[list[int]],
    list[list[int]],
    list[list[int]],
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]

ROOT = Path(__file__).resolve().parents[3]
PROOF_PATH = ROOT / "proofs/drafts/b252-directed-fixed-response-endpoint.md"
PRECONDITIONER_PATH = (
    ROOT / "research/runs/b252-directed-fixed-response-endpoint/b252-preconditioner.npy"
)
REPORT_PATH = ROOT / "research/runs/b252-directed-fixed-response-endpoint/b252-report.json"
HULL_PATH = ROOT / "research/runs/b252-directed-fixed-response-endpoint/b252-final-hull.bin"
PRECONDITIONER_SHA256: Sha256Digest = (
    "1078e5c486721df949fac86dd48115615af96d5525fab34934c06140b90c0652"
)
PRECONDITIONER_RAW_SHA256: Sha256Digest = (
    "0bef86708e8dfdb8c05380645f2e142688080869ea89f044c98a46f70bea10fa"
)
PROOF_SHA256: Sha256Digest = "3d2403c44c05c7926e4d44553fc7bb3abd0540e42b92b99f01dba6818bec78b1"
PAYLOAD_SHA256: Sha256Digest = "ccd4e5c0b76cc547b8609c48eb2fb84e5e15db2dd537705557af7772b0e8fd3a"
FFT_SIZE: Literal[4096] = 4096
RESPONSE_BLOCK_ROWS: Literal[4096] = 4096
GRAM_BLOCK_ROWS: Literal[4096] = 4096
LOW_DIMENSION: Literal[8] = 8
OUTPUT_ROWS: Literal[694022] = 694_022
ROOT_WIDTH_CAP = Fraction(5, 10**19)
ROBUSTNESS_FLOOR = Fraction(1, 10**10)
RHO_UPPER = Fraction(816_497, 1_000_000)
EXACT_BETA = Fraction(1, 100_000_000)
FINAL_DYADIC_EXPONENT: Literal[-100] = -100
SQUARE_ROOT_BITS: Literal[100] = 100
FINITE_ACTION_CAP = Fraction(1, 10**12)
ANALYTIC_BRIDGE_CAP = Fraction(5, 10**13)
HEAT_MOMENT_CAP = Fraction(1, 10**30)
ALIAS_MOMENT_CAP = Fraction(1, 10**290)
LOGGER = logging.getLogger(__name__)
LD = np.longdouble
NEGATIVE_INFINITY = LD("-inf")
POSITIVE_INFINITY = LD("inf")


class _B252Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactRational(_B252Model):
    numerator: int
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self: Self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("the B252 exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class LongDoubleEvidence(_B252Model):
    dtype: Literal["<f16"]
    storage_bytes: Literal[16]
    mantissa_bits: Literal[63]
    maximum_exponent: Literal[16384]
    operation_endpoints_widened_twice: Literal[True]
    rational_containment_checked_exactly: Literal[True]
    numpy_fft_used: Literal[False]
    matrix_multiplication_used_in_interval_path: Literal[False]


class DependencyLedger(_B252Model):
    b227_source_sha256: Sha256Digest
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b239_source_sha256: Sha256Digest
    b239_report_sha256: Sha256Digest
    b242_source_sha256: Sha256Digest
    b242_report_sha256: Sha256Digest
    b245_source_sha256: Sha256Digest
    b245_report_sha256: Sha256Digest
    b249_source_sha256: Sha256Digest
    b249_report_sha256: Sha256Digest
    b249_archive_sha256: Sha256Digest
    b250_source_sha256: Sha256Digest
    b250_report_sha256: Sha256Digest
    b251_source_sha256: Sha256Digest
    b251_report_sha256: Sha256Digest
    b251_response_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        expected: tuple[Sha256Digest, ...] = (
            "752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0",
            "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e",
            "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0",
            "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5",
            "8a266eb3e633f86d091aa427a0367ec4fdb937bcd70c5f6bffe68a82e724ce6d",
            "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4",
            "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7",
            "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85",
            "4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a",
            "028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f",
            "c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043",
            b249.TRIAL_SHA256,
            "3ee1d64a9cd3aaf1c9b5c3d6a9a1921a1c0707f08f7556d1d4c1309012095b93",
            "4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef",
            "2a8342fc1dc7ba4cdf98c3655d6562544c9b4a5bc2aa8b70f47aaa74b601d9b1",
            "3472e1fb96c11cd29d38da61df35cedefd66d9e408d209e9eddf7bba78c98150",
            b251.RESPONSE_SHA256,
            PROOF_SHA256,
        )
        observed = (
            self.b227_source_sha256,
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b239_source_sha256,
            self.b239_report_sha256,
            self.b242_source_sha256,
            self.b242_report_sha256,
            self.b245_source_sha256,
            self.b245_report_sha256,
            self.b249_source_sha256,
            self.b249_report_sha256,
            self.b249_archive_sha256,
            self.b250_source_sha256,
            self.b250_report_sha256,
            self.b251_source_sha256,
            self.b251_report_sha256,
            self.b251_response_sha256,
            self.proof_sha256,
        )
        runtime_paths = (
            ROOT / "src/ns_persistence/certification/b227_point_layer_resonance.py",
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/certification/b239_analytic_vertical_tail.py",
            ROOT / "research/runs/b239-analytic-vertical-tail/b239-certificate.json",
            ROOT / "src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py",
            ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json",
            ROOT / "src/ns_persistence/experiments/b245_block_schur_continuation.py",
            ROOT / "research/runs/b245-block-schur-continuation/b245-report.json",
            ROOT / "src/ns_persistence/certification/b249_exact_dyadic_trial.py",
            ROOT / "research/runs/b249-directed-compact-trial/b249-report.json",
            b249.TRIAL_PATH,
            ROOT / "src/ns_persistence/certification/b250_exact_trial_injectivity.py",
            ROOT / "research/runs/b250-exact-trial-injectivity/b250-report.json",
            ROOT / "src/ns_persistence/certification/b251_fixed_response_completion.py",
            ROOT / "research/runs/b251-fixed-response-completion/b251-report.json",
            b251.RESPONSE_PATH,
            PROOF_PATH,
        )
        runtime = tuple(hashlib.sha256(path.read_bytes()).hexdigest() for path in runtime_paths)
        if observed != expected or runtime != expected:
            raise ValueError("the B252 dependency ledger drifted")
        return self


class RootConversionEvidence(_B252Model):
    arithmetic: Literal["exact_rational_containment_to_x87_longdouble_with_two_nextafter_widenings"]
    longdouble_mantissa_bits: Literal[63]
    root_count: Literal[8192]
    source_root_stride: Literal[2]
    exact_source_maximum_width: ExactRational
    converted_maximum_width: ExactRational
    converted_width_below_five_e_minus_19: Literal[True]
    every_exact_endpoint_contained: Literal[True]
    forward_fft_root: Literal["cos_minus_i_sin"]


class DirectedGramEvidence(_B252Model):
    response_rows: Literal[271616]
    response_columns: Literal[8]
    response_maximum_width: ExactRational
    output_rows: Literal[694022]
    action_maximum_width: ExactRational
    action_gram_maximum_width: ExactRational
    action_final_scale_width_upper: ExactRational
    exact_diffusion_common_exponent: Literal[-275]
    exact_diffusion_sha256: Sha256Digest
    endpoint_diffusion_contains_exact: Literal[True]
    no_numpy_fft: Literal[True]
    no_blas_or_matmul: Literal[True]
    square_root_free_action_weight: Literal["2/(36*(2*n^2+2*m^2-5))"]


class AnalyticBridgeEvidence(_B252Model):
    action_cutoff: Literal[768]
    source_cutoff: Literal[513]
    rational_rho_upper: Literal["816497/1000000"]
    action_sample_zero_moment: ExactRational
    action_sample_first_over_shift_moment: ExactRational
    source_sample_zero_moment: ExactRational
    source_sample_first_over_shift_moment: ExactRational
    action_heat_zero_moment: ExactRational
    action_heat_first_over_shift_moment: ExactRational
    source_heat_zero_moment: ExactRational
    source_heat_first_over_shift_moment: ExactRational
    action_alias_zero_moment: ExactRational
    action_alias_first_over_shift_moment: ExactRational
    source_alias_zero_moment: ExactRational
    source_alias_first_over_shift_moment: ExactRational
    action_tail_zero_moment: ExactRational
    action_tail_first_over_shift_moment: ExactRational
    response_m_norm_upper: ExactRational
    response_n_norm_upper: ExactRational
    response_y_norm_upper: ExactRational
    binary_action_norm_upper: ExactRational
    action_profile_error_upper: ExactRational
    source_profile_error_upper: ExactRational
    source_linear_error_upper: ExactRational
    action_gram_error_upper: ExactRational
    final_analytic_error_upper: ExactRational
    sample_tail_heat_alias_all_included: Literal[True]
    b249_erroneous_divisor_30_used: Literal[False]

    @model_validator(mode="after")
    def exact_bridge_reconstructs(self: Self) -> Self:
        action_zero = sum(
            (
                self.action_sample_zero_moment.as_fraction(),
                self.action_heat_zero_moment.as_fraction(),
                self.action_alias_zero_moment.as_fraction(),
                self.action_tail_zero_moment.as_fraction(),
            ),
            start=Fraction(),
        )
        action_first = sum(
            (
                self.action_sample_first_over_shift_moment.as_fraction(),
                self.action_heat_first_over_shift_moment.as_fraction(),
                self.action_alias_first_over_shift_moment.as_fraction(),
                self.action_tail_first_over_shift_moment.as_fraction(),
            ),
            start=Fraction(),
        )
        source_zero = sum(
            (
                self.source_sample_zero_moment.as_fraction(),
                self.source_heat_zero_moment.as_fraction(),
                self.source_alias_zero_moment.as_fraction(),
            ),
            start=Fraction(),
        )
        source_first = sum(
            (
                self.source_sample_first_over_shift_moment.as_fraction(),
                self.source_heat_first_over_shift_moment.as_fraction(),
                self.source_alias_first_over_shift_moment.as_fraction(),
            ),
            start=Fraction(),
        )
        xi = 2 * (
            action_zero * self.response_m_norm_upper.as_fraction()
            + action_first * self.response_n_norm_upper.as_fraction()
        )
        eta = RHO_UPPER * xi
        kappa = 2 * (source_zero + source_first)
        source_error = 2 * self.response_y_norm_upper.as_fraction() * kappa
        action_error = 2 * self.binary_action_norm_upper.as_fraction() * eta + eta * eta
        final_error = EXACT_BETA * (source_error + action_error)
        observed = (
            self.action_profile_error_upper.as_fraction(),
            self.source_profile_error_upper.as_fraction(),
            self.source_linear_error_upper.as_fraction(),
            self.action_gram_error_upper.as_fraction(),
            self.final_analytic_error_upper.as_fraction(),
        )
        expected = eta, kappa, source_error, action_error, final_error
        if observed != expected:
            raise ValueError("the B252 analytic bridge does not reconstruct")
        return self


class FinalCertificateEvidence(_B252Model):
    preconditioner_path: Literal[
        "research/runs/b252-directed-fixed-response-endpoint/b252-preconditioner.npy"
    ]
    preconditioner_sha256: Sha256Digest
    preconditioner_raw_sha256: Sha256Digest
    preconditioner_shape: tuple[Literal[8], Literal[8], Literal[2]]
    preconditioner_dtype: Literal["<i8"]
    preconditioner_gram_gershgorin_upper: PositiveInteger
    preconditioner_exponent: Literal[-30]
    final_hull_exponent: Literal[-100]
    congruence_exponent: Literal[-160]
    preconditioner_gram_exponent: Literal[-60]
    final_hull_path: Literal[
        "research/runs/b252-directed-fixed-response-endpoint/b252-final-hull.bin"
    ]
    final_hull_sha256: Sha256Digest
    congruence_gershgorin_lower_numerator: PositiveInteger
    exact_threshold_margin_integer: PositiveInteger
    certified_lower_bound: ExactRational
    robustness_floor: Literal["1/10000000000"]
    robustness_margin: ExactRational
    robustness_gate_passed: Literal[True]
    current_profile_adjoint_invertible: Literal[True]

    @model_validator(mode="after")
    def exact_gate_reconstructs(self: Self) -> Self:
        if (
            self.preconditioner_sha256 != PRECONDITIONER_SHA256
            or self.preconditioner_raw_sha256 != PRECONDITIONER_RAW_SHA256
        ):
            raise ValueError("the B252 preconditioner evidence drifted")
        expected = Fraction(
            self.congruence_gershgorin_lower_numerator,
            self.preconditioner_gram_gershgorin_upper * (1 << 100),
        )
        if self.certified_lower_bound.as_fraction() != expected:
            raise ValueError("the B252 certified lower bound does not reconstruct")
        if self.robustness_margin.as_fraction() != expected - ROBUSTNESS_FLOOR:
            raise ValueError("the B252 robustness margin does not reconstruct")
        expected_integer_margin = (
            10** 10 * self.congruence_gershgorin_lower_numerator
            - self.preconditioner_gram_gershgorin_upper * (1 << 100)
        )
        if self.exact_threshold_margin_integer != expected_integer_margin:
            raise ValueError("the B252 exact threshold comparison does not reconstruct")
        return self


class BudgetEvidence(_B252Model):
    finite_action_width_upper: ExactRational
    finite_action_cap: Literal["1/1000000000000"]
    diffusion_width: Literal["0"]
    diffusion_cap: Literal["1/1000000000000000"]
    analytic_error_upper: ExactRational
    analytic_cap: Literal["1/2000000000000"]
    source_width: Literal["0"]
    final_dyadic_unit: Literal["1/1267650600228229401496703205376"]
    all_fail_early_caps_passed: Literal[True]

    @model_validator(mode="after")
    def caps_hold(self: Self) -> Self:
        if self.finite_action_width_upper.as_fraction() >= FINITE_ACTION_CAP:
            raise ValueError("the B252 finite-action budget failed")
        if self.analytic_error_upper.as_fraction() >= ANALYTIC_BRIDGE_CAP:
            raise ValueError("the B252 analytic budget failed")
        return self


class TruthBoundary(_B252Model):
    directed_fixed_response_lower_matrix_positive: Literal[True]
    current_profile_adjoint_invertible: Literal[True]
    all_mean_zero_l2_sources_compatible_for_frozen_streamwise_p_beta: Literal[True]
    specific_external_source_response_constructed: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B252Payload(_B252Model):
    dependencies: DependencyLedger
    arithmetic: LongDoubleEvidence
    roots: RootConversionEvidence
    grams: DirectedGramEvidence
    analytic_bridge: AnalyticBridgeEvidence
    budgets: BudgetEvidence
    certificate: FinalCertificateEvidence
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B252 frozen payload identity drifted")
        return self


class B252DirectedFixedResponseReport(_B252Model):
    schema_version: Literal["b252-directed-fixed-response-v1"]
    verdict: Literal["DIRECTED_FIXED_RESPONSE_LOWER_BOUND_ABOVE_1E_MINUS_10"]
    payload: B252Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B252 payload digest does not reconstruct")
        return self


def _down(values: LongDoubleArray) -> LongDoubleArray:
    first = np.nextafter(values, NEGATIVE_INFINITY)
    return np.nextafter(first, NEGATIVE_INFINITY)


def _up(values: LongDoubleArray) -> LongDoubleArray:
    first = np.nextafter(values, POSITIVE_INFINITY)
    return np.nextafter(first, POSITIVE_INFINITY)


def _scalar_fraction(value: np.longdouble) -> Fraction:
    numerator, denominator = value.as_integer_ratio()
    return Fraction(numerator, denominator)


def _fraction_lower(value: Fraction) -> np.longdouble:
    candidate = LD(value.numerator) / LD(value.denominator)
    while _scalar_fraction(candidate) > value:
        candidate = np.nextafter(candidate, NEGATIVE_INFINITY)
    return LD(np.nextafter(np.nextafter(candidate, NEGATIVE_INFINITY), NEGATIVE_INFINITY))


def _fraction_upper(value: Fraction) -> np.longdouble:
    candidate = LD(value.numerator) / LD(value.denominator)
    while _scalar_fraction(candidate) < value:
        candidate = np.nextafter(candidate, POSITIVE_INFINITY)
    return LD(np.nextafter(np.nextafter(candidate, POSITIVE_INFINITY), POSITIVE_INFINITY))


def _fraction_interval(value: Fraction) -> RealIntervalArray:
    return (
        np.asarray(_fraction_lower(value), dtype=LD),
        np.asarray(_fraction_upper(value), dtype=LD),
    )


def _real_add(left: RealIntervalArray, right: RealIntervalArray) -> RealIntervalArray:
    return _down(left[0] + right[0]), _up(left[1] + right[1])


def _real_subtract(left: RealIntervalArray, right: RealIntervalArray) -> RealIntervalArray:
    return _down(left[0] - right[1]), _up(left[1] - right[0])


def _real_multiply(left: RealIntervalArray, right: RealIntervalArray) -> RealIntervalArray:
    first = left[0] * right[0]
    lower = _down(first)
    upper = _up(first)
    for candidate in (
        left[0] * right[1],
        left[1] * right[0],
        left[1] * right[1],
    ):
        lower = np.minimum(lower, _down(candidate))
        upper = np.maximum(upper, _up(candidate))
    return _down(lower), _up(upper)


def _real_integer_scale(values: RealIntervalArray, factor: npt.ArrayLike) -> RealIntervalArray:
    factor_array = np.asarray(factor, dtype=LD)
    first = values[0] * factor_array
    second = values[1] * factor_array
    return _down(np.minimum(first, second)), _up(np.maximum(first, second))


def _complex_add(
    left: ComplexIntervalArray,
    right: ComplexIntervalArray,
) -> ComplexIntervalArray:
    real = _real_add((left[0], left[1]), (right[0], right[1]))
    imaginary = _real_add((left[2], left[3]), (right[2], right[3]))
    return real[0], real[1], imaginary[0], imaginary[1]


def _complex_subtract(
    left: ComplexIntervalArray,
    right: ComplexIntervalArray,
) -> ComplexIntervalArray:
    real = _real_subtract((left[0], left[1]), (right[0], right[1]))
    imaginary = _real_subtract((left[2], left[3]), (right[2], right[3]))
    return real[0], real[1], imaginary[0], imaginary[1]


def _complex_multiply(
    left: ComplexIntervalArray,
    right: ComplexIntervalArray,
) -> ComplexIntervalArray:
    real = _real_subtract(
        _real_multiply((left[0], left[1]), (right[0], right[1])),
        _real_multiply((left[2], left[3]), (right[2], right[3])),
    )
    imaginary = _real_add(
        _real_multiply((left[0], left[1]), (right[2], right[3])),
        _real_multiply((left[2], left[3]), (right[0], right[1])),
    )
    return real[0], real[1], imaginary[0], imaginary[1]


def _complex_integer_scale(
    values: ComplexIntervalArray,
    factor: npt.ArrayLike,
) -> ComplexIntervalArray:
    real = _real_integer_scale((values[0], values[1]), factor)
    imaginary = _real_integer_scale((values[2], values[3]), factor)
    return real[0], real[1], imaginary[0], imaginary[1]


def _complex_conjugate(values: ComplexIntervalArray) -> ComplexIntervalArray:
    return values[0], values[1], -values[3], -values[2]


def _complex_times_i(values: ComplexIntervalArray) -> ComplexIntervalArray:
    return -values[3], -values[2], values[0], values[1]


def _pairwise_sum(values: RealIntervalArray, axis: int) -> RealIntervalArray:
    lower = np.moveaxis(values[0], axis, 0)
    upper = np.moveaxis(values[1], axis, 0)
    while lower.shape[0] > 1:
        pairs = lower.shape[0] // 2
        paired_lower = _down(lower[: 2 * pairs : 2] + lower[1 : 2 * pairs : 2])
        paired_upper = _up(upper[: 2 * pairs : 2] + upper[1 : 2 * pairs : 2])
        if lower.shape[0] % 2:
            paired_lower = np.concatenate((paired_lower, lower[-1:]), axis=0)
            paired_upper = np.concatenate((paired_upper, upper[-1:]), axis=0)
        lower, upper = paired_lower, paired_upper
    return lower[0], upper[0]


def _point_complex_product(
    left_real: LongDoubleArray,
    left_imaginary: LongDoubleArray,
    right_real: LongDoubleArray,
    right_imaginary: LongDoubleArray,
) -> ComplexIntervalArray:
    rr = (_down(left_real * right_real), _up(left_real * right_real))
    ii = (_down(left_imaginary * right_imaginary), _up(left_imaginary * right_imaginary))
    ri = (_down(left_real * right_imaginary), _up(left_real * right_imaginary))
    ir = (_down(left_imaginary * right_real), _up(left_imaginary * right_real))
    real = _real_subtract(rr, ii)
    imaginary = _real_add(ri, ir)
    return real[0], real[1], imaginary[0], imaginary[1]


def _validate_complex_interval(values: ComplexIntervalArray) -> None:
    for component in values:
        if np.any(~np.isfinite(component)):
            raise ArithmeticError("the B252 interval path produced a non-finite endpoint")
    if np.any(values[0] > values[1]) or np.any(values[2] > values[3]):
        raise ArithmeticError("the B252 interval path produced reversed endpoints")


@cache
def longdouble_evidence() -> LongDoubleEvidence:
    dtype = np.dtype(LD)
    information = np.finfo(LD)
    one = np.asarray(1, dtype=LD)
    successor = np.nextafter(one, POSITIVE_INFINITY)
    predecessor = np.nextafter(one, NEGATIVE_INFINITY)
    smallest_subnormal = np.nextafter(np.asarray(0, dtype=LD), np.asarray(1, dtype=LD))
    if (
        dtype.str != "<f16"
        or dtype.itemsize != 16
        or information.nmant != 63
        or information.maxexp != 16_384
        or information.minexp != -16_382
        or successor.dtype != dtype
        or predecessor.dtype != dtype
        or not predecessor < one < successor
        or not 0 < smallest_subnormal < information.tiny
        or (one + np.asarray(information.eps / 2, dtype=LD)) != one
        or (one + np.asarray(information.eps, dtype=LD)) != successor
    ):
        raise RuntimeError("B252 requires verified x87 round-to-nearest long-double arithmetic")
    return LongDoubleEvidence(
        dtype="<f16",
        storage_bytes=16,
        mantissa_bits=63,
        maximum_exponent=16_384,
        operation_endpoints_widened_twice=True,
        rational_containment_checked_exactly=True,
        numpy_fft_used=False,
        matrix_multiplication_used_in_interval_path=False,
    )


@cache
def directed_trial_response() -> tuple[ComplexIntervalArray, IntegerMatrix]:
    if hashlib.sha256(b249.TRIAL_PATH.read_bytes()).hexdigest() != b249.TRIAL_SHA256:
        raise ValueError("the B252 B249 archive file identity drifted")
    if hashlib.sha256(b251.RESPONSE_PATH.read_bytes()).hexdigest() != b251.RESPONSE_SHA256:
        raise ValueError("the B252 B251 response file identity drifted")
    response = b251._response()
    if b251._array_sha256(response) != b251.RESPONSE_RAW_SHA256:
        raise ValueError("the B252 B251 response raw identity drifted")
    response_real = np.asarray(response.real, dtype=LD)
    response_imaginary = np.asarray(response.imag, dtype=LD)
    with np.load(b249.TRIAL_PATH, allow_pickle=False) as archive:
        if tuple(archive.files) != (
            "quantized",
            "scale_exponents",
            "modes",
            "block_rows",
            "significand_bits",
        ):
            raise ValueError("the B252 B249 archive member order drifted")
        quantized = np.asarray(archive["quantized"])
        exponents = np.asarray(archive["scale_exponents"])
        modes = np.asarray(archive["modes"])
        block_rows = int(np.asarray(archive["block_rows"]).item())
        significand_bits = int(np.asarray(archive["significand_bits"]).item())
    if (
        quantized.shape != (b249.TRIAL_ROWS, b249.TRIAL_COLUMNS, 2)
        or quantized.dtype.str != "<i2"
        or exponents.shape != (b249.BLOCK_COUNT, b249.TRIAL_COLUMNS)
        or exponents.dtype.str != "<i2"
        or modes.shape != (b249.TRIAL_ROWS, 2)
        or modes.dtype.str != "<i8"
        or block_rows != b249.BLOCK_ROWS
        or significand_bits != b249.SIGNIFICAND_BITS
        or not b249._ambient_census_is_complete(modes)
        or b249._array_sha256(quantized) != b249.QUANTIZED_SHA256
        or b249._array_sha256(exponents) != b249.EXPONENTS_SHA256
        or b249._array_sha256(modes) != b249.MODES_SHA256
    ):
        raise ValueError("the B252 B249 archive schema or array identity drifted")
    output = tuple(np.empty((b249.TRIAL_ROWS, LOW_DIMENSION), dtype=LD) for _ in range(4))
    for block_index, row_start in enumerate(range(0, b249.TRIAL_ROWS, RESPONSE_BLOCK_ROWS)):
        row_stop = min(row_start + RESPONSE_BLOCK_ROWS, b249.TRIAL_ROWS)
        trial_real = np.ldexp(
            quantized[row_start:row_stop, :, 0].astype(LD),
            exponents[block_index, :].astype(np.int64)[None, :],
        )
        trial_imaginary = np.ldexp(
            quantized[row_start:row_stop, :, 1].astype(LD),
            exponents[block_index, :].astype(np.int64)[None, :],
        )
        products = _point_complex_product(
            trial_real[:, :, None],
            trial_imaginary[:, :, None],
            response_real[None, :, :],
            response_imaginary[None, :, :],
        )
        real = _pairwise_sum((products[0], products[1]), axis=1)
        imaginary = _pairwise_sum((products[2], products[3]), axis=1)
        output[0][row_start:row_stop] = real[0]
        output[1][row_start:row_stop] = real[1]
        output[2][row_start:row_stop] = imaginary[0]
        output[3][row_start:row_stop] = imaginary[1]
    result = output[0], output[1], output[2], output[3]
    _validate_complex_interval(result)
    return result, modes


@cache
def directed_roots() -> tuple[ComplexIntervalArray, RootConversionEvidence]:
    longdouble_evidence()
    _, source_roots = b242._exact_profile_samples()
    real_lower = np.empty(b242.VERTICAL_GRID, dtype=LD)
    real_upper = np.empty(b242.VERTICAL_GRID, dtype=LD)
    imaginary_lower = np.empty(b242.VERTICAL_GRID, dtype=LD)
    imaginary_upper = np.empty(b242.VERTICAL_GRID, dtype=LD)
    exact_maximum_width = Fraction()
    for index, (real, imaginary) in enumerate(source_roots):
        exact_real = Fraction(real[0], b242.FIXED_SCALE), Fraction(real[1], b242.FIXED_SCALE)
        exact_imaginary = (
            Fraction(imaginary[0], b242.FIXED_SCALE),
            Fraction(imaginary[1], b242.FIXED_SCALE),
        )
        real_lower[index] = _fraction_lower(exact_real[0])
        real_upper[index] = _fraction_upper(exact_real[1])
        imaginary_lower[index] = _fraction_lower(exact_imaginary[0])
        imaginary_upper[index] = _fraction_upper(exact_imaginary[1])
        if not (
            _scalar_fraction(real_lower[index]) <= exact_real[0]
            and _scalar_fraction(real_upper[index]) >= exact_real[1]
            and _scalar_fraction(imaginary_lower[index]) <= exact_imaginary[0]
            and _scalar_fraction(imaginary_upper[index]) >= exact_imaginary[1]
        ):
            raise ArithmeticError("a B252 long-double root endpoint lost containment")
        exact_maximum_width = max(
            exact_maximum_width,
            exact_real[1] - exact_real[0],
            exact_imaginary[1] - exact_imaginary[0],
        )
    converted_maximum_width = max(
        (
            _scalar_fraction(real_upper[index]) - _scalar_fraction(real_lower[index])
            for index in range(b242.VERTICAL_GRID)
        ),
        default=Fraction(),
    )
    converted_maximum_width = max(
        converted_maximum_width,
        max(
            (
                _scalar_fraction(imaginary_upper[index]) - _scalar_fraction(imaginary_lower[index])
                for index in range(b242.VERTICAL_GRID)
            ),
            default=Fraction(),
        ),
    )
    if exact_maximum_width != Fraction(2_694_646, 10**30):
        raise ArithmeticError("the B252 exact B242 root width drifted")
    if converted_maximum_width >= ROOT_WIDTH_CAP:
        raise ArithmeticError("the B252 converted root width exceeded its cap")
    evidence = RootConversionEvidence(
        arithmetic=("exact_rational_containment_to_x87_longdouble_with_two_nextafter_widenings"),
        longdouble_mantissa_bits=63,
        root_count=b242.VERTICAL_GRID,
        source_root_stride=2,
        exact_source_maximum_width=ExactRational.from_fraction(exact_maximum_width),
        converted_maximum_width=ExactRational.from_fraction(converted_maximum_width),
        converted_width_below_five_e_minus_19=True,
        every_exact_endpoint_contained=True,
        forward_fft_root="cos_minus_i_sin",
    )
    roots = (
        real_lower[::2],
        real_upper[::2],
        imaginary_lower[::2],
        imaginary_upper[::2],
    )
    return roots, evidence


def _bit_reversal() -> npt.NDArray[np.int64]:
    bits = FFT_SIZE.bit_length() - 1
    return np.asarray(
        [b242._bit_reverse(index, bits) for index in range(FFT_SIZE)],
        dtype=np.int64,
    )


def _fft_interval(
    values: ComplexIntervalArray,
    roots: ComplexIntervalArray,
    *,
    inverse: bool,
) -> ComplexIntervalArray:
    bit_reversal = _bit_reversal()
    current: ComplexIntervalArray = (
        np.asarray(values[0][:, bit_reversal, :], dtype=LD),
        np.asarray(values[1][:, bit_reversal, :], dtype=LD),
        np.asarray(values[2][:, bit_reversal, :], dtype=LD),
        np.asarray(values[3][:, bit_reversal, :], dtype=LD),
    )
    length = 2
    while length <= FFT_SIZE:
        half = length // 2
        groups = FFT_SIZE // length
        shaped: ComplexIntervalArray = (
            current[0].reshape(current[0].shape[0], groups, length, current[0].shape[2]),
            current[1].reshape(current[1].shape[0], groups, length, current[1].shape[2]),
            current[2].reshape(current[2].shape[0], groups, length, current[2].shape[2]),
            current[3].reshape(current[3].shape[0], groups, length, current[3].shape[2]),
        )
        even: ComplexIntervalArray = (
            shaped[0][:, :, :half, :],
            shaped[1][:, :, :half, :],
            shaped[2][:, :, :half, :],
            shaped[3][:, :, :half, :],
        )
        odd: ComplexIntervalArray = (
            shaped[0][:, :, half:, :],
            shaped[1][:, :, half:, :],
            shaped[2][:, :, half:, :],
            shaped[3][:, :, half:, :],
        )
        indices = np.arange(half) * (FFT_SIZE // length)
        root: ComplexIntervalArray = (
            roots[0][indices][None, None, :, None],
            roots[1][indices][None, None, :, None],
            roots[2][indices][None, None, :, None],
            roots[3][indices][None, None, :, None],
        )
        if not inverse:
            root = _complex_conjugate(root)
        term = _complex_multiply(odd, root)
        plus = _complex_add(even, term)
        minus = _complex_subtract(even, term)
        output: ComplexIntervalArray = (
            np.empty_like(current[0]),
            np.empty_like(current[1]),
            np.empty_like(current[2]),
            np.empty_like(current[3]),
        )
        output_shaped: ComplexIntervalArray = (
            output[0].reshape(output[0].shape[0], groups, length, output[0].shape[2]),
            output[1].reshape(output[1].shape[0], groups, length, output[1].shape[2]),
            output[2].reshape(output[2].shape[0], groups, length, output[2].shape[2]),
            output[3].reshape(output[3].shape[0], groups, length, output[3].shape[2]),
        )
        for component_index in range(4):
            output_shaped[component_index][:, :, :half, :] = plus[component_index]
            output_shaped[component_index][:, :, half:, :] = minus[component_index]
        current = (
            output_shaped[0].reshape(values[0].shape),
            output_shaped[1].reshape(values[0].shape),
            output_shaped[2].reshape(values[0].shape),
            output_shaped[3].reshape(values[0].shape),
        )
        if inverse:
            current = (
                _down(current[0] / LD(2)),
                _up(current[1] / LD(2)),
                _down(current[2] / LD(2)),
                _up(current[3] / LD(2)),
            )
        _validate_complex_interval(current)
        length *= 2
    return current[0], current[1], current[2], current[3]


@cache
def _profile_transforms() -> tuple[tuple[ComplexIntervalArray, ComplexIntervalArray], ...]:
    roots, _ = directed_roots()
    profile = b242._binary_profile()
    frequencies = np.arange(-b249.PROFILE_CUTOFF, b249.PROFILE_CUTOFF + 1)
    rows: list[tuple[ComplexIntervalArray, ComplexIntervalArray]] = []
    for shift in (1, 2, 3):
        head = profile.coefficients[shift][frequencies % b245.VERTICAL_GRID]
        coefficient: ComplexIntervalArray = (
            np.zeros((1, FFT_SIZE, 1), dtype=LD),
            np.zeros((1, FFT_SIZE, 1), dtype=LD),
            np.zeros((1, FFT_SIZE, 1), dtype=LD),
            np.zeros((1, FFT_SIZE, 1), dtype=LD),
        )
        coefficient[0][0, : frequencies.size, 0] = head.real.astype(LD)
        coefficient[1][0, : frequencies.size, 0] = head.real.astype(LD)
        coefficient[2][0, : frequencies.size, 0] = head.imag.astype(LD)
        coefficient[3][0, : frequencies.size, 0] = head.imag.astype(LD)
        derivative = _complex_integer_scale(
            coefficient,
            np.pad(frequencies, (0, FFT_SIZE - frequencies.size))[None, :, None],
        )
        rows.append(
            (
                _fft_interval(coefficient, roots, inverse=False),
                _fft_interval(derivative, roots, inverse=False),
            )
        )
    return tuple(rows)


def _dense_response(
    response: ComplexIntervalArray,
    modes: IntegerMatrix,
) -> tuple[ComplexIntervalArray, ComplexIntervalArray]:
    shape = (2 * b249.INPUT_Y_CUTOFF + 1, FFT_SIZE, LOW_DIMENSION)
    dense: ComplexIntervalArray = (
        np.zeros(shape, dtype=LD),
        np.zeros(shape, dtype=LD),
        np.zeros(shape, dtype=LD),
        np.zeros(shape, dtype=LD),
    )
    y_indices = modes[:, 0] + b249.INPUT_Y_CUTOFF
    z_indices = modes[:, 1] + b249.INPUT_Z_CUTOFF
    for component_index in range(4):
        dense[component_index][y_indices, z_indices, :] = response[component_index]
    vertical = np.arange(-b249.INPUT_Z_CUTOFF, b249.INPUT_Z_CUTOFF + 1)
    factors = np.pad(vertical, (0, FFT_SIZE - vertical.size))[None, :, None]
    derivative = _complex_integer_scale(dense, factors)
    return dense, derivative


@cache
def directed_binary_action() -> tuple[ComplexIntervalArray, IntegerMatrix]:
    response, modes = directed_trial_response()
    roots, _ = directed_roots()
    dense, derivative = _dense_response(response, modes)
    transformed = _fft_interval(dense, roots, inverse=False)
    transformed_derivative = _fft_interval(derivative, roots, inverse=False)
    output_shape = (2 * b249.OUTPUT_Y_CUTOFF + 1, FFT_SIZE, LOW_DIMENSION)
    output: ComplexIntervalArray = (
        np.zeros(output_shape, dtype=LD),
        np.zeros(output_shape, dtype=LD),
        np.zeros(output_shape, dtype=LD),
        np.zeros(output_shape, dtype=LD),
    )
    input_y = np.arange(-b249.INPUT_Y_CUTOFF, b249.INPUT_Y_CUTOFF + 1)
    profiles = _profile_transforms()
    for planar_shift in b245.PLANAR_SHIFTS:
        profile, profile_derivative = profiles[abs(planar_shift) - 1]
        first = _complex_integer_scale(
            _complex_multiply(transformed_derivative, profile),
            b251.SOURCE_DENOMINATOR,
        )
        if np.any((b251.SOURCE_DENOMINATOR * input_y) % planar_shift != 0):
            raise ArithmeticError("the B252 denominator-six action factor did not divide")
        factors = (b251.SOURCE_DENOMINATOR * input_y // planar_shift)[:, None, None]
        second = _complex_integer_scale(
            _complex_multiply(transformed, profile_derivative),
            factors,
        )
        term = _complex_times_i(_complex_subtract(first, second))
        output_indices = input_y + planar_shift + b249.OUTPUT_Y_CUTOFF
        current: ComplexIntervalArray = (
            output[0][output_indices, :, :],
            output[1][output_indices, :, :],
            output[2][output_indices, :, :],
            output[3][output_indices, :, :],
        )
        updated = _complex_add(current, term)
        for component_index in range(4):
            output[component_index][output_indices, :, :] = updated[component_index]
    inverse = _fft_interval(output, roots, inverse=True)
    output_y = np.arange(-b249.OUTPUT_Y_CUTOFF, b249.OUTPUT_Y_CUTOFF + 1)
    output_z = np.arange(-b249.OUTPUT_Z_CUTOFF, b249.OUTPUT_Z_CUTOFF + 1)
    doubled_gaps = 2 * output_y[:, None] ** 2 + 2 * output_z[None, :] ** 2 - 5
    high = doubled_gaps > 0
    if int(np.count_nonzero(high)) != OUTPUT_ROWS:
        raise ArithmeticError("the B252 output census drifted")
    active: ComplexIntervalArray = (
        inverse[0][:, : output_z.size, :][high, :],
        inverse[1][:, : output_z.size, :][high, :],
        inverse[2][:, : output_z.size, :][high, :],
        inverse[3][:, : output_z.size, :][high, :],
    )
    _validate_complex_interval(active)
    return (active[0], active[1], active[2], active[3]), doubled_gaps[high]


def _positive_reciprocal_integer(values: IntegerMatrix) -> RealIntervalArray:
    if np.any(values <= 0):
        raise ValueError("B252 reciprocal denominators must be positive")
    centers = LD(1) / values.astype(LD)
    lower = _down(centers)
    upper = _up(centers)
    for value in np.unique(values):
        exact = Fraction(1, int(value))
        index = int(np.flatnonzero(values == value)[0])
        if not (
            _scalar_fraction(lower.flat[index]) <= exact
            and _scalar_fraction(upper.flat[index]) >= exact
        ):
            raise ArithmeticError("a B252 reciprocal interval lost containment")
    return lower, upper


def _weighted_gram(
    values: ComplexIntervalArray,
    weights: RealIntervalArray,
) -> ComplexIntervalArray:
    total: ComplexIntervalArray = (
        np.zeros((LOW_DIMENSION, LOW_DIMENSION), dtype=LD),
        np.zeros((LOW_DIMENSION, LOW_DIMENSION), dtype=LD),
        np.zeros((LOW_DIMENSION, LOW_DIMENSION), dtype=LD),
        np.zeros((LOW_DIMENSION, LOW_DIMENSION), dtype=LD),
    )
    for row_start in range(0, values[0].shape[0], GRAM_BLOCK_ROWS):
        row_stop = min(row_start + GRAM_BLOCK_ROWS, values[0].shape[0])
        block: ComplexIntervalArray = (
            values[0][row_start:row_stop],
            values[1][row_start:row_stop],
            values[2][row_start:row_stop],
            values[3][row_start:row_stop],
        )
        weight: RealIntervalArray = (
            weights[0][row_start:row_stop, None],
            weights[1][row_start:row_stop, None],
        )
        weighted_real = _real_multiply((block[0], block[1]), weight)
        weighted_imaginary = _real_multiply((block[2], block[3]), weight)
        weighted = (
            weighted_real[0],
            weighted_real[1],
            weighted_imaginary[0],
            weighted_imaginary[1],
        )
        conjugate = _complex_conjugate(block)
        left: ComplexIntervalArray = (
            conjugate[0][:, :, None],
            conjugate[1][:, :, None],
            conjugate[2][:, :, None],
            conjugate[3][:, :, None],
        )
        right: ComplexIntervalArray = (
            weighted[0][:, None, :],
            weighted[1][:, None, :],
            weighted[2][:, None, :],
            weighted[3][:, None, :],
        )
        products = _complex_multiply(left, right)
        block_real = _pairwise_sum((products[0], products[1]), axis=0)
        block_imaginary = _pairwise_sum((products[2], products[3]), axis=0)
        total = _complex_add(
            total,
            (block_real[0], block_real[1], block_imaginary[0], block_imaginary[1]),
        )
        _validate_complex_interval(total)
    return total[0], total[1], total[2], total[3]


def _hermitian_intersection(values: ComplexIntervalArray) -> ComplexIntervalArray:
    real_lower = np.maximum(values[0], values[0].T)
    real_upper = np.minimum(values[1], values[1].T)
    imaginary_lower = np.maximum(values[2], -values[3].T)
    imaginary_upper = np.minimum(values[3], -values[2].T)
    if np.any(real_lower > real_upper) or np.any(imaginary_lower > imaginary_upper):
        raise ArithmeticError("the B252 Gram and its adjoint have empty intersection")
    diagonal = np.diag_indices(LOW_DIMENSION)
    if np.any(imaginary_lower[diagonal] > 0) or np.any(imaginary_upper[diagonal] < 0):
        raise ArithmeticError("the B252 Gram diagonal does not contain zero imaginary part")
    imaginary_lower[diagonal] = 0
    imaginary_upper[diagonal] = 0
    return real_lower, real_upper, imaginary_lower, imaginary_upper


@cache
def directed_response_grams() -> tuple[
    ComplexIntervalArray,
    ComplexIntervalArray,
    ComplexIntervalArray,
]:
    response, modes = directed_trial_response()
    unit = np.ones(modes.shape[0], dtype=LD)
    horizontal = modes[:, 0].astype(LD) ** 2
    vertical = modes[:, 1].astype(LD) ** 2
    point_weights = (
        (unit, unit),
        (horizontal, horizontal),
        (vertical, vertical),
    )
    return (
        _hermitian_intersection(_weighted_gram(response, point_weights[0])),
        _hermitian_intersection(_weighted_gram(response, point_weights[1])),
        _hermitian_intersection(_weighted_gram(response, point_weights[2])),
    )


@cache
def directed_diffusion_gram() -> ComplexIntervalArray:
    response, modes = directed_trial_response()
    doubled_input_gaps = 2 * modes[:, 0] ** 2 + 2 * modes[:, 1] ** 2 - 5
    diffusion_weights = (
        doubled_input_gaps.astype(LD) / LD(2),
        doubled_input_gaps.astype(LD) / LD(2),
    )
    return _hermitian_intersection(_weighted_gram(response, diffusion_weights))


@cache
def directed_grams() -> tuple[ComplexIntervalArray, ComplexIntervalArray]:
    diffusion = directed_diffusion_gram()
    action, doubled_output_gaps = directed_binary_action()
    action_weights = _positive_reciprocal_integer(18 * doubled_output_gaps)
    action_gram = _hermitian_intersection(_weighted_gram(action, action_weights))
    return action_gram, diffusion


def _maximum_width(values: ComplexIntervalArray) -> Fraction:
    maximum = max(
        np.max(_up(values[1] - values[0])),
        np.max(_up(values[3] - values[2])),
    )
    return _scalar_fraction(LD(maximum))


def _maximum_component_width(values: ComplexIntervalArray) -> ExactRational:
    return ExactRational.from_fraction(_maximum_width(values))


def _ceil_fraction(value: Fraction) -> int:
    return -(-value.numerator // value.denominator)


def _floor_fraction(value: Fraction) -> int:
    return value.numerator // value.denominator


def _square_root_upper(value: Fraction) -> Fraction:
    if value < 0:
        raise ValueError("the B252 square-root input must be nonnegative")
    scaled = _ceil_fraction(value * (1 << (2 * SQUARE_ROOT_BITS)))
    root = math.isqrt(scaled)
    if root * root < scaled:
        root += 1
    result = Fraction(root, 1 << SQUARE_ROOT_BITS)
    if result * result < value:
        raise ArithmeticError("the B252 rational square-root enclosure failed")
    return result


def _interval_operator_norm_upper(values: ComplexIntervalArray) -> Fraction:
    rows: list[Fraction] = []
    for row in range(LOW_DIMENSION):
        upper = _scalar_fraction(values[1][row, row])
        for column in range(LOW_DIMENSION):
            if row == column:
                continue
            real = max(
                abs(_scalar_fraction(values[0][row, column])),
                abs(_scalar_fraction(values[1][row, column])),
            )
            imaginary = max(
                abs(_scalar_fraction(values[2][row, column])),
                abs(_scalar_fraction(values[3][row, column])),
            )
            upper += _square_root_upper(real * real + imaginary * imaginary)
        rows.append(upper)
    return _square_root_upper(max(rows))


def _final_scale_interval_width_upper(values: ComplexIntervalArray) -> Fraction:
    rows: list[Fraction] = []
    for row in range(LOW_DIMENSION):
        width = Fraction()
        for column in range(LOW_DIMENSION):
            width += _scalar_fraction(values[1][row, column]) - _scalar_fraction(
                values[0][row, column]
            )
            width += _scalar_fraction(values[3][row, column]) - _scalar_fraction(
                values[2][row, column]
            )
        rows.append(width)
    result = EXACT_BETA * max(rows)
    if result >= FINITE_ACTION_CAP:
        raise ArithmeticError("the B252 finite-action enclosure exceeded its cap")
    return result


def _integer_gaussian_matmul(
    left_real: list[list[int]],
    left_imaginary: list[list[int]],
    right_real: list[list[int]],
    right_imaginary: list[list[int]],
) -> tuple[list[list[int]], list[list[int]]]:
    row_count = len(left_real)
    inner_count = len(right_real)
    column_count = len(right_real[0])
    if (
        len(left_imaginary) != row_count
        or len(right_imaginary) != inner_count
        or any(len(row) != inner_count for row in (*left_real, *left_imaginary))
        or any(len(row) != column_count for row in (*right_real, *right_imaginary))
    ):
        raise ValueError("the B252 Gaussian integer matrix dimensions do not conform")
    output_real = [[0] * column_count for _ in range(row_count)]
    output_imaginary = [[0] * column_count for _ in range(row_count)]
    for row in range(row_count):
        for column in range(column_count):
            real = 0
            imaginary = 0
            for inner in range(inner_count):
                left_r = left_real[row][inner]
                left_i = left_imaginary[row][inner]
                right_r = right_real[inner][column]
                right_i = right_imaginary[inner][column]
                real += left_r * right_r - left_i * right_i
                imaginary += left_r * right_i + left_i * right_r
            output_real[row][column] = real
            output_imaginary[row][column] = imaginary
    return output_real, output_imaginary


@cache
def exact_diffusion_completion() -> GaussianFractionMatrix:
    _, exact_diffusion = b250._exact_grams()
    gram_real_array, gram_imaginary_array = b250._full_object_gram(exact_diffusion)
    gram_real = [
        [int(gram_real_array[row, column]) for column in range(b250.MINOR_ORDER)]
        for row in range(b250.MINOR_ORDER)
    ]
    gram_imaginary = [
        [int(gram_imaginary_array[row, column]) for column in range(b250.MINOR_ORDER)]
        for row in range(b250.MINOR_ORDER)
    ]
    response = b251._response()
    component_exponents = [
        b251._binary_exponent(float(component))
        for value in response.flat
        for component in (value.real, value.imag)
        if component != 0.0
    ]
    response_exponent = min(component_exponents)
    if response_exponent != -75:
        raise ArithmeticError("the B252 response common dyadic exponent drifted")
    response_real = [
        [
            b251._at_exponent(float(response[row, column].real), response_exponent)
            for column in range(LOW_DIMENSION)
        ]
        for row in range(b250.MINOR_ORDER)
    ]
    response_imaginary = [
        [
            b251._at_exponent(float(response[row, column].imag), response_exponent)
            for column in range(LOW_DIMENSION)
        ]
        for row in range(b250.MINOR_ORDER)
    ]
    response_scale = b251._power_of_two(response_exponent)
    for row in range(b250.MINOR_ORDER):
        for column in range(LOW_DIMENSION):
            if Fraction(response_real[row][column]) * response_scale != Fraction.from_float(
                float(response[row, column].real)
            ) or Fraction(response_imaginary[row][column]) * response_scale != Fraction.from_float(
                float(response[row, column].imag)
            ):
                raise ArithmeticError("the B252 response dyadic reconstruction failed")
    intermediate_real, intermediate_imaginary = _integer_gaussian_matmul(
        gram_real,
        gram_imaginary,
        response_real,
        response_imaginary,
    )
    adjoint_real = [
        [response_real[column][row] for column in range(b250.MINOR_ORDER)]
        for row in range(LOW_DIMENSION)
    ]
    adjoint_imaginary = [
        [-response_imaginary[column][row] for column in range(b250.MINOR_ORDER)]
        for row in range(LOW_DIMENSION)
    ]
    result_real, result_imaginary = _integer_gaussian_matmul(
        adjoint_real,
        adjoint_imaginary,
        intermediate_real,
        intermediate_imaginary,
    )
    common_exponent = b250.COMMON_GRAM_EXPONENT + 2 * response_exponent
    scale = b251._power_of_two(common_exponent)
    result = tuple(
        tuple(
            (
                Fraction(result_real[row][column]) * scale,
                Fraction(result_imaginary[row][column]) * scale,
            )
            for column in range(LOW_DIMENSION)
        )
        for row in range(LOW_DIMENSION)
    )
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            if result[row][column] != (
                result[column][row][0],
                -result[column][row][1],
            ):
                raise ArithmeticError("the B252 exact diffusion contraction is not Hermitian")
    return result


@cache
def _sample_error_rows(
    cutoff: int,
) -> tuple[
    tuple[Fraction, Fraction],
    tuple[Fraction, Fraction],
    tuple[Fraction, Fraction],
]:
    samples, roots = b242._exact_profile_samples()
    binary = b242._binary_profile()
    rows: list[tuple[Fraction, Fraction]] = []
    for shift in (1, 2, 3):
        transformed = b242._directed_normalized_fft(samples[shift - 1], roots)
        shift_zero = Fraction()
        shift_first = Fraction()
        for frequency in range(-cutoff, cutoff + 1):
            real_interval, imaginary_interval = transformed[frequency % b242.VERTICAL_GRID]
            coefficient = binary.coefficients[shift][frequency % b242.VERTICAL_GRID]
            exact_real = Fraction.from_float(float(coefficient.real))
            exact_imaginary = Fraction.from_float(float(coefficient.imag))
            real_error = max(
                abs(Fraction(real_interval[0], b242.FIXED_SCALE) - exact_real),
                abs(Fraction(real_interval[1], b242.FIXED_SCALE) - exact_real),
            )
            imaginary_error = max(
                abs(Fraction(imaginary_interval[0], b242.FIXED_SCALE) - exact_imaginary),
                abs(Fraction(imaginary_interval[1], b242.FIXED_SCALE) - exact_imaginary),
            )
            error = real_error + imaginary_error
            shift_zero += error
            shift_first += abs(frequency) * error
        rows.append((shift_zero, shift_first))
    return rows[0], rows[1], rows[2]


def _sample_error_moments(cutoff: int) -> tuple[Fraction, Fraction]:
    rows = _sample_error_rows(cutoff)
    zero_moment = sum((row[0] for row in rows), start=Fraction())
    first_over_shift_moment = sum(
        (row[1] / shift for shift, row in enumerate(rows, start=1)),
        start=Fraction(),
    )
    return zero_moment, first_over_shift_moment


@cache
def _heat_coefficient_errors() -> tuple[Fraction, Fraction, Fraction]:
    first_exponential = b227._reciprocal(b227._exp_positive((Fraction(97 * 97, 100),) * 2))[1]
    heat_profile_tail = 2 * first_exponential / b242.FIRST_OMITTED_HEAT_FREQUENCY**3
    phase_tail = 2_000 * first_exponential / b242.FIRST_OMITTED_HEAT_FREQUENCY**4
    delta_squared = Fraction(1, 10_000)
    delta_cubed = Fraction(1, 1_000_000)
    heat_profile_cap = Fraction(3, 16)
    return (
        delta_squared * phase_tail,
        delta_cubed * heat_profile_tail,
        delta_squared
        * (
            (1 + 2 * delta_squared * heat_profile_cap**2) * phase_tail
            + 4 * delta_squared * heat_profile_cap * heat_profile_tail
        ),
    )


def _heat_error_moments(cutoff: int) -> tuple[Fraction, Fraction]:
    zero_moment = Fraction()
    first_over_shift_moment = Fraction()
    frequency_count = 2 * cutoff + 1
    absolute_sum = cutoff * (cutoff + 1)
    for shift, error in enumerate(_heat_coefficient_errors(), start=1):
        zero_moment += frequency_count * error
        first_over_shift_moment += Fraction(absolute_sum, shift) * error
    if zero_moment >= HEAT_MOMENT_CAP or first_over_shift_moment >= HEAT_MOMENT_CAP:
        raise ArithmeticError("the B252 heat moment exceeded its rational cap")
    return HEAT_MOMENT_CAP, HEAT_MOMENT_CAP


def _alias_error_moments(cutoff: int) -> tuple[Fraction, Fraction]:
    ratio = b239.GEOMETRIC_RATIO_UPPER
    denominator = 1 - ratio**b242.VERTICAL_GRID
    caps = (
        b239.PROFILE_SHIFT_ONE_UPPER,
        b239.PROFILE_SHIFT_TWO_UPPER,
        b239.PROFILE_SHIFT_THREE_UPPER,
    )
    zero_moment = Fraction()
    first_over_shift_moment = Fraction()
    for shift, cap in enumerate(caps, start=1):
        for frequency in range(-cutoff, cutoff + 1):
            error = (
                cap
                * (
                    ratio ** (b242.VERTICAL_GRID + frequency)
                    + ratio ** (b242.VERTICAL_GRID - frequency)
                )
                / denominator
            )
            zero_moment += error
            first_over_shift_moment += Fraction(abs(frequency), shift) * error
    if zero_moment >= ALIAS_MOMENT_CAP or first_over_shift_moment >= ALIAS_MOMENT_CAP:
        raise ArithmeticError("the B252 alias moment exceeded its rational cap")
    return ALIAS_MOMENT_CAP, ALIAS_MOMENT_CAP


def _tail_error_moments(first_index: int) -> tuple[Fraction, Fraction]:
    ratio = b239.GEOMETRIC_RATIO_UPPER
    caps = (
        b239.PROFILE_SHIFT_ONE_UPPER,
        b239.PROFILE_SHIFT_TWO_UPPER,
        b239.PROFILE_SHIFT_THREE_UPPER,
    )
    zero_moment = Fraction()
    first_over_shift_moment = Fraction()
    for shift, cap in enumerate(caps, start=1):
        zero_moment += 2 * cap * ratio**first_index / (1 - ratio)
        first_over_shift_moment += (
            2
            * cap
            * ratio**first_index
            * (first_index - (first_index - 1) * ratio)
            / (shift * (1 - ratio) ** 2)
        )
    return zero_moment, first_over_shift_moment


@cache
def analytic_bridge_values() -> tuple[Fraction, ...]:
    action_sample = _sample_error_moments(b249.PROFILE_CUTOFF)
    source_sample = _sample_error_moments(b249.INPUT_Z_CUTOFF + 1)
    action_heat = _heat_error_moments(b249.PROFILE_CUTOFF)
    source_heat = _heat_error_moments(b249.INPUT_Z_CUTOFF + 1)
    action_alias = _alias_error_moments(b249.PROFILE_CUTOFF)
    source_alias = _alias_error_moments(b249.INPUT_Z_CUTOFF + 1)
    action_tail = _tail_error_moments(b249.PROFILE_CUTOFF + 1)
    action_zero = action_sample[0] + action_heat[0] + action_alias[0] + action_tail[0]
    action_first = action_sample[1] + action_heat[1] + action_alias[1] + action_tail[1]
    source_zero = source_sample[0] + source_heat[0] + source_alias[0]
    source_first = source_sample[1] + source_heat[1] + source_alias[1]
    gram_zero, gram_horizontal, gram_vertical = directed_response_grams()
    response_norm = _interval_operator_norm_upper(gram_zero)
    response_n_norm = _interval_operator_norm_upper(gram_horizontal)
    response_m_norm = _interval_operator_norm_upper(gram_vertical)
    action_gram, _ = directed_grams()
    binary_action_norm = _interval_operator_norm_upper(action_gram)
    xi = 2 * (action_zero * response_m_norm + action_first * response_n_norm)
    if 3 * RHO_UPPER**2 < 2:
        raise ArithmeticError("the B252 rational rho does not bound sqrt(2/3)")
    eta = RHO_UPPER * xi
    kappa = 2 * (source_zero + source_first)
    source_error = 2 * response_norm * kappa
    action_error = 2 * binary_action_norm * eta + eta * eta
    final_error = EXACT_BETA * (source_error + action_error)
    if final_error >= ANALYTIC_BRIDGE_CAP:
        raise ArithmeticError("the B252 analytic bridge exceeded its fail-early cap")
    return (
        action_sample[0],
        action_sample[1],
        source_sample[0],
        source_sample[1],
        action_heat[0],
        action_heat[1],
        source_heat[0],
        source_heat[1],
        action_alias[0],
        action_alias[1],
        source_alias[0],
        source_alias[1],
        action_tail[0],
        action_tail[1],
        response_norm,
        response_m_norm,
        response_n_norm,
        binary_action_norm,
        eta,
        kappa,
        source_error,
        action_error,
        final_error,
    )


@cache
def exact_source_completion() -> GaussianFractionMatrix:
    real, imaginary, exponents = b251.exact_source_cross()
    completion = b251._linear_completion(real, imaginary, exponents, b251._response())
    if len(completion) != LOW_DIMENSION or any(len(row) != LOW_DIMENSION for row in completion):
        raise ArithmeticError("the B252 exact source completion dimension drifted")
    return completion


def _fraction_matrix_interval(
    action: ComplexIntervalArray,
    analytic_error: Fraction,
) -> tuple[
    list[list[Fraction]],
    list[list[Fraction]],
    list[list[Fraction]],
    list[list[Fraction]],
]:
    response_diffusion = exact_diffusion_completion()
    source = exact_source_completion()
    real_lower = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    real_upper = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    imaginary_lower = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    imaginary_upper = [[Fraction() for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)]
    for row in range(LOW_DIMENSION):
        low_mode = b233.LOW_MODES[row]
        diffusion_low = Fraction(low_mode[0] ** 2 + low_mode[1] ** 2) - b233.SPECTRAL_VALUE
        for column in range(LOW_DIMENSION):
            exact_real = source[row][column][0] + source[column][row][0]
            exact_imaginary = source[row][column][1] - source[column][row][1]
            exact_real -= EXACT_BETA**2 * response_diffusion[row][column][0]
            exact_imaginary -= EXACT_BETA**2 * response_diffusion[row][column][1]
            if row == column:
                exact_real += diffusion_low
            action_real_lower = _scalar_fraction(action[0][row, column])
            action_real_upper = _scalar_fraction(action[1][row, column])
            action_imaginary_lower = _scalar_fraction(action[2][row, column])
            action_imaginary_upper = _scalar_fraction(action[3][row, column])
            real_lower[row][column] = EXACT_BETA * (exact_real - action_real_upper)
            real_upper[row][column] = EXACT_BETA * (exact_real - action_real_lower)
            imaginary_lower[row][column] = EXACT_BETA * (exact_imaginary - action_imaginary_upper)
            imaginary_upper[row][column] = EXACT_BETA * (exact_imaginary - action_imaginary_lower)
            if row == column:
                real_lower[row][column] -= analytic_error
                real_upper[row][column] -= analytic_error
    return real_lower, real_upper, imaginary_lower, imaginary_upper


def _dyadic_hull(
    values: tuple[
        list[list[Fraction]],
        list[list[Fraction]],
        list[list[Fraction]],
        list[list[Fraction]],
    ],
) -> IntegerIntervalMatrix:
    scale = 1 << -FINAL_DYADIC_EXPONENT
    real_lower = [[_floor_fraction(value * scale) for value in row] for row in values[0]]
    real_upper = [[_ceil_fraction(value * scale) for value in row] for row in values[1]]
    imaginary_lower = [[_floor_fraction(value * scale) for value in row] for row in values[2]]
    imaginary_upper = [[_ceil_fraction(value * scale) for value in row] for row in values[3]]
    return _integer_hermitian_intersection(
        (real_lower, real_upper, imaginary_lower, imaginary_upper)
    )


def _integer_hermitian_intersection(values: IntegerIntervalMatrix) -> IntegerIntervalMatrix:
    real_lower = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    real_upper = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    imaginary_lower = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    imaginary_upper = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            real_lower[row][column] = max(values[0][row][column], values[0][column][row])
            real_upper[row][column] = min(values[1][row][column], values[1][column][row])
            imaginary_lower[row][column] = max(values[2][row][column], -values[3][column][row])
            imaginary_upper[row][column] = min(values[3][row][column], -values[2][column][row])
            if (
                real_lower[row][column] > real_upper[row][column]
                or imaginary_lower[row][column] > imaginary_upper[row][column]
            ):
                raise ArithmeticError("the B252 integer Hermitian intersection is empty")
    for diagonal in range(LOW_DIMENSION):
        if imaginary_lower[diagonal][diagonal] > 0 or imaginary_upper[diagonal][diagonal] < 0:
            raise ArithmeticError("the B252 integer diagonal does not contain real values")
        imaginary_lower[diagonal][diagonal] = 0
        imaginary_upper[diagonal][diagonal] = 0
    return real_lower, real_upper, imaginary_lower, imaginary_upper


def _integer_interval_add(
    left: tuple[int, int],
    right: tuple[int, int],
) -> tuple[int, int]:
    return left[0] + right[0], left[1] + right[1]


def _integer_interval_scale(values: tuple[int, int], factor: int) -> tuple[int, int]:
    first = values[0] * factor
    second = values[1] * factor
    return min(first, second), max(first, second)


def _integer_complex_point_multiply(
    values: tuple[tuple[int, int], tuple[int, int]],
    point: tuple[int, int],
) -> tuple[tuple[int, int], tuple[int, int]]:
    real = _integer_interval_add(
        _integer_interval_scale(values[0], point[0]),
        _integer_interval_scale(values[1], -point[1]),
    )
    imaginary = _integer_interval_add(
        _integer_interval_scale(values[0], point[1]),
        _integer_interval_scale(values[1], point[0]),
    )
    return real, imaginary


def _integer_interval_congruence(
    values: IntegerIntervalMatrix,
    preconditioner: npt.NDArray[np.int64],
) -> IntegerIntervalMatrix:
    intermediate: list[list[tuple[tuple[int, int], tuple[int, int]]]] = [
        [((0, 0), (0, 0)) for _ in range(LOW_DIMENSION)] for _ in range(LOW_DIMENSION)
    ]
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            total = ((0, 0), (0, 0))
            for inner in range(LOW_DIMENSION):
                entry = (
                    (values[0][row][inner], values[1][row][inner]),
                    (values[2][row][inner], values[3][row][inner]),
                )
                product = _integer_complex_point_multiply(
                    entry,
                    (
                        int(preconditioner[inner, column, 0]),
                        int(preconditioner[inner, column, 1]),
                    ),
                )
                total = (
                    _integer_interval_add(total[0], product[0]),
                    _integer_interval_add(total[1], product[1]),
                )
            intermediate[row][column] = total
    output: IntegerIntervalMatrix = (
        [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)],
        [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)],
        [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)],
        [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)],
    )
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            total = ((0, 0), (0, 0))
            for inner in range(LOW_DIMENSION):
                product = _integer_complex_point_multiply(
                    intermediate[inner][column],
                    (
                        int(preconditioner[inner, row, 0]),
                        -int(preconditioner[inner, row, 1]),
                    ),
                )
                total = (
                    _integer_interval_add(total[0], product[0]),
                    _integer_interval_add(total[1], product[1]),
                )
            output[0][row][column] = total[0][0]
            output[1][row][column] = total[0][1]
            output[2][row][column] = total[1][0]
            output[3][row][column] = total[1][1]
    return _integer_hermitian_intersection(output)


def _preconditioner_gram(
    preconditioner: npt.NDArray[np.int64],
) -> tuple[list[list[int]], list[list[int]]]:
    real = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    imaginary = [[0] * LOW_DIMENSION for _ in range(LOW_DIMENSION)]
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            for inner in range(LOW_DIMENSION):
                left_real = int(preconditioner[inner, row, 0])
                left_imaginary = -int(preconditioner[inner, row, 1])
                right_real = int(preconditioner[inner, column, 0])
                right_imaginary = int(preconditioner[inner, column, 1])
                real[row][column] += left_real * right_real - left_imaginary * right_imaginary
                imaginary[row][column] += left_real * right_imaginary + left_imaginary * right_real
            if real[row][column] != real[column][row] and column < row:
                raise ArithmeticError("the B252 preconditioner Gram lost real symmetry")
            if imaginary[row][column] != -imaginary[column][row] and column < row:
                raise ArithmeticError("the B252 preconditioner Gram lost imaginary skew symmetry")
    return real, imaginary


def _gershgorin_reduction(
    congruence: IntegerIntervalMatrix,
    preconditioner_gram: tuple[list[list[int]], list[list[int]]],
) -> tuple[int, int, int, Fraction, Fraction]:
    lower_rows: list[int] = []
    upper_rows: list[int] = []
    for row in range(LOW_DIMENSION):
        congruence_radius = 0
        preconditioner_radius = 0
        for column in range(LOW_DIMENSION):
            if row == column:
                continue
            congruence_radius += max(
                abs(congruence[0][row][column]),
                abs(congruence[1][row][column]),
            ) + max(
                abs(congruence[2][row][column]),
                abs(congruence[3][row][column]),
            )
            preconditioner_radius += abs(preconditioner_gram[0][row][column]) + abs(
                preconditioner_gram[1][row][column]
            )
        lower_rows.append(congruence[0][row][row] - congruence_radius)
        upper_rows.append(preconditioner_gram[0][row][row] + preconditioner_radius)
    lower = min(lower_rows)
    upper = max(upper_rows)
    integer_margin = 10**10 * lower - upper * (1 << -FINAL_DYADIC_EXPONENT)
    if lower <= 0 or upper <= 0 or integer_margin < 0:
        raise ArithmeticError("the B252 exact 1e-10 Gershgorin gate did not close")
    certified = Fraction(lower, upper * (1 << -FINAL_DYADIC_EXPONENT))
    margin = certified - ROBUSTNESS_FLOOR
    return lower, upper, integer_margin, certified, margin


def _canonical_integer_interval_blob(values: IntegerIntervalMatrix) -> bytes:
    encoded = bytearray(b"B252-final-dyadic-Hermitian-interval-v1\0")
    encoded.extend(FINAL_DYADIC_EXPONENT.to_bytes(2, "big", signed=True))
    encoded.extend(LOW_DIMENSION.to_bytes(2, "big"))
    for component in values:
        for row in component:
            for value in row:
                if value.bit_length() >= 255:
                    raise ArithmeticError("the B252 final interval encoding is too narrow")
                encoded.extend(value.to_bytes(32, "big", signed=True))
    return bytes(encoded)


def _canonical_integer_interval_digest(values: IntegerIntervalMatrix) -> Sha256Digest:
    return hashlib.sha256(_canonical_integer_interval_blob(values)).hexdigest()


@cache
def final_certificate_values() -> tuple[
    IntegerIntervalMatrix,
    Sha256Digest,
    int,
    int,
    int,
    Fraction,
    Fraction,
]:
    exact_diffusion_completion()
    action_gram, _ = directed_grams()
    _final_scale_interval_width_upper(action_gram)
    analytic_error = analytic_bridge_values()[-1]
    exact_interval = _fraction_matrix_interval(action_gram, analytic_error)
    hull = _dyadic_hull(exact_interval)
    preconditioner = np.load(PRECONDITIONER_PATH, allow_pickle=False)
    if (
        preconditioner.shape != (LOW_DIMENSION, LOW_DIMENSION, 2)
        or preconditioner.dtype.str != "<i8"
        or hashlib.sha256(PRECONDITIONER_PATH.read_bytes()).hexdigest() != PRECONDITIONER_SHA256
        or hashlib.sha256(np.ascontiguousarray(preconditioner).tobytes()).hexdigest()
        != PRECONDITIONER_RAW_SHA256
    ):
        raise ArithmeticError("the B252 preconditioner identity drifted")
    congruence = _integer_interval_congruence(hull, preconditioner)
    preconditioner_gram = _preconditioner_gram(preconditioner)
    lower, upper, integer_margin, certified, margin = _gershgorin_reduction(
        congruence,
        preconditioner_gram,
    )
    return (
        hull,
        _canonical_integer_interval_digest(hull),
        lower,
        upper,
        integer_margin,
        certified,
        margin,
    )


def _gaussian_fraction_digest(
    magic: bytes,
    values: GaussianFractionMatrix,
) -> Sha256Digest:
    digest = hashlib.sha256(magic)
    for row in values:
        for real, imaginary in row:
            for component in (real, imaginary):
                digest.update(component.numerator.to_bytes(64, "big", signed=True))
                digest.update(component.denominator.to_bytes(64, "big"))
    return digest.hexdigest()


def _require_exact_matrix_containment(
    exact: GaussianFractionMatrix,
    interval: ComplexIntervalArray,
) -> None:
    for row in range(LOW_DIMENSION):
        for column in range(LOW_DIMENSION):
            real, imaginary = exact[row][column]
            if not (
                _scalar_fraction(interval[0][row, column])
                <= real
                <= _scalar_fraction(interval[1][row, column])
                and _scalar_fraction(interval[2][row, column])
                <= imaginary
                <= _scalar_fraction(interval[3][row, column])
            ):
                raise ArithmeticError("the B252 exact diffusion escaped its endpoint replay")


def build_b252_directed_fixed_response_endpoint() -> B252DirectedFixedResponseReport:
    response, _ = directed_trial_response()
    _, root_evidence = directed_roots()
    action, _ = directed_binary_action()
    action_gram, endpoint_diffusion = directed_grams()
    finite_action_width = _final_scale_interval_width_upper(action_gram)
    diffusion = exact_diffusion_completion()
    _require_exact_matrix_containment(diffusion, endpoint_diffusion)
    bridge = analytic_bridge_values()
    hull, hull_sha256, lower, upper, integer_margin, certified, margin = final_certificate_values()
    if hull_sha256 != _canonical_integer_interval_digest(hull):
        raise ArithmeticError("the B252 final interval digest did not replay")
    grams = DirectedGramEvidence(
        response_rows=b249.TRIAL_ROWS,
        response_columns=LOW_DIMENSION,
        response_maximum_width=_maximum_component_width(response),
        output_rows=OUTPUT_ROWS,
        action_maximum_width=_maximum_component_width(action),
        action_gram_maximum_width=_maximum_component_width(action_gram),
        action_final_scale_width_upper=ExactRational.from_fraction(finite_action_width),
        exact_diffusion_common_exponent=-275,
        exact_diffusion_sha256=_gaussian_fraction_digest(
            b"B252-exact-response-diffusion-v1\0",
            diffusion,
        ),
        endpoint_diffusion_contains_exact=True,
        no_numpy_fft=True,
        no_blas_or_matmul=True,
        square_root_free_action_weight="2/(36*(2*n^2+2*m^2-5))",
    )
    analytic_bridge = AnalyticBridgeEvidence(
        action_cutoff=b249.PROFILE_CUTOFF,
        source_cutoff=513,
        rational_rho_upper="816497/1000000",
        action_sample_zero_moment=ExactRational.from_fraction(bridge[0]),
        action_sample_first_over_shift_moment=ExactRational.from_fraction(bridge[1]),
        source_sample_zero_moment=ExactRational.from_fraction(bridge[2]),
        source_sample_first_over_shift_moment=ExactRational.from_fraction(bridge[3]),
        action_heat_zero_moment=ExactRational.from_fraction(bridge[4]),
        action_heat_first_over_shift_moment=ExactRational.from_fraction(bridge[5]),
        source_heat_zero_moment=ExactRational.from_fraction(bridge[6]),
        source_heat_first_over_shift_moment=ExactRational.from_fraction(bridge[7]),
        action_alias_zero_moment=ExactRational.from_fraction(bridge[8]),
        action_alias_first_over_shift_moment=ExactRational.from_fraction(bridge[9]),
        source_alias_zero_moment=ExactRational.from_fraction(bridge[10]),
        source_alias_first_over_shift_moment=ExactRational.from_fraction(bridge[11]),
        action_tail_zero_moment=ExactRational.from_fraction(bridge[12]),
        action_tail_first_over_shift_moment=ExactRational.from_fraction(bridge[13]),
        response_y_norm_upper=ExactRational.from_fraction(bridge[14]),
        response_m_norm_upper=ExactRational.from_fraction(bridge[15]),
        response_n_norm_upper=ExactRational.from_fraction(bridge[16]),
        binary_action_norm_upper=ExactRational.from_fraction(bridge[17]),
        action_profile_error_upper=ExactRational.from_fraction(bridge[18]),
        source_profile_error_upper=ExactRational.from_fraction(bridge[19]),
        source_linear_error_upper=ExactRational.from_fraction(bridge[20]),
        action_gram_error_upper=ExactRational.from_fraction(bridge[21]),
        final_analytic_error_upper=ExactRational.from_fraction(bridge[22]),
        sample_tail_heat_alias_all_included=True,
        b249_erroneous_divisor_30_used=False,
    )
    certificate = FinalCertificateEvidence(
        preconditioner_path=(
            "research/runs/b252-directed-fixed-response-endpoint/b252-preconditioner.npy"
        ),
        preconditioner_sha256=PRECONDITIONER_SHA256,
        preconditioner_raw_sha256=PRECONDITIONER_RAW_SHA256,
        preconditioner_shape=(LOW_DIMENSION, LOW_DIMENSION, 2),
        preconditioner_dtype="<i8",
        preconditioner_gram_gershgorin_upper=upper,
        preconditioner_exponent=-30,
        final_hull_exponent=FINAL_DYADIC_EXPONENT,
        congruence_exponent=-160,
        preconditioner_gram_exponent=-60,
        final_hull_path=("research/runs/b252-directed-fixed-response-endpoint/b252-final-hull.bin"),
        final_hull_sha256=hull_sha256,
        congruence_gershgorin_lower_numerator=lower,
        exact_threshold_margin_integer=integer_margin,
        certified_lower_bound=ExactRational.from_fraction(certified),
        robustness_floor="1/10000000000",
        robustness_margin=ExactRational.from_fraction(margin),
        robustness_gate_passed=True,
        current_profile_adjoint_invertible=True,
    )
    payload = B252Payload(
        dependencies=DependencyLedger(
            b227_source_sha256=("752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0"),
            b233_source_sha256=("558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"),
            b234_source_sha256=("65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"),
            b239_source_sha256=("d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"),
            b239_report_sha256=("8a266eb3e633f86d091aa427a0367ec4fdb937bcd70c5f6bffe68a82e724ce6d"),
            b242_source_sha256=("888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"),
            b242_report_sha256=("ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"),
            b245_source_sha256=("cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"),
            b245_report_sha256=("4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a"),
            b249_source_sha256=("028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f"),
            b249_report_sha256=("c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043"),
            b249_archive_sha256=b249.TRIAL_SHA256,
            b250_source_sha256=("3ee1d64a9cd3aaf1c9b5c3d6a9a1921a1c0707f08f7556d1d4c1309012095b93"),
            b250_report_sha256=("4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef"),
            b251_source_sha256=("2a8342fc1dc7ba4cdf98c3655d6562544c9b4a5bc2aa8b70f47aaa74b601d9b1"),
            b251_report_sha256=("3472e1fb96c11cd29d38da61df35cedefd66d9e408d209e9eddf7bba78c98150"),
            b251_response_sha256=b251.RESPONSE_SHA256,
            proof_sha256=PROOF_SHA256,
        ),
        arithmetic=longdouble_evidence(),
        roots=root_evidence,
        grams=grams,
        analytic_bridge=analytic_bridge,
        budgets=BudgetEvidence(
            finite_action_width_upper=ExactRational.from_fraction(finite_action_width),
            finite_action_cap="1/1000000000000",
            diffusion_width="0",
            diffusion_cap="1/1000000000000000",
            analytic_error_upper=ExactRational.from_fraction(bridge[22]),
            analytic_cap="1/2000000000000",
            source_width="0",
            final_dyadic_unit="1/1267650600228229401496703205376",
            all_fail_early_caps_passed=True,
        ),
        certificate=certificate,
        truth=TruthBoundary(
            directed_fixed_response_lower_matrix_positive=True,
            current_profile_adjoint_invertible=True,
            all_mean_zero_l2_sources_compatible_for_frozen_streamwise_p_beta=True,
            specific_external_source_response_constructed=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    payload_sha256 = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B252DirectedFixedResponseReport(
        schema_version="b252-directed-fixed-response-v1",
        verdict="DIRECTED_FIXED_RESPONSE_LOWER_BOUND_ABOVE_1E_MINUS_10",
        payload=payload,
        payload_sha256=payload_sha256,
    )


def _require_external_artifacts(
    report: B252DirectedFixedResponseReport,
    hull_path: Path,
) -> None:
    certificate = report.payload.certificate
    try:
        preconditioner = np.load(PRECONDITIONER_PATH, allow_pickle=False)
    except (OSError, ValueError) as error:
        raise ValueError("the B252 preconditioner artifact is unreadable") from error
    if (
        hashlib.sha256(PRECONDITIONER_PATH.read_bytes()).hexdigest()
        != certificate.preconditioner_sha256
        or hashlib.sha256(np.ascontiguousarray(preconditioner).tobytes()).hexdigest()
        != certificate.preconditioner_raw_sha256
        or preconditioner.shape != certificate.preconditioner_shape
        or preconditioner.dtype.str != certificate.preconditioner_dtype
    ):
        raise ValueError("the B252 preconditioner evidence drifted")
    if (
        not hull_path.is_file()
        or hashlib.sha256(hull_path.read_bytes()).hexdigest() != certificate.final_hull_sha256
    ):
        raise ValueError("the B252 final hull evidence drifted")


def write_report(path: Path = REPORT_PATH) -> B252DirectedFixedResponseReport:
    report = build_b252_directed_fixed_response_endpoint()
    hull = final_certificate_values()[0]
    hull_path = HULL_PATH if path == REPORT_PATH else path.with_suffix(".hull.bin")
    hull_path.write_bytes(_canonical_integer_interval_blob(hull))
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def verify_report(path: Path = REPORT_PATH) -> B252DirectedFixedResponseReport:
    persisted = B252DirectedFixedResponseReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )
    hull_path = HULL_PATH if path == REPORT_PATH else path.with_suffix(".hull.bin")
    _require_external_artifacts(persisted, hull_path)
    built = build_b252_directed_fixed_response_endpoint()
    if persisted != built:
        raise ValueError("the persisted B252 report does not equal a fresh reconstruction")
    if path.read_text(encoding="utf-8") != built.model_dump_json(indent=2) + "\n":
        raise ValueError("the persisted B252 report bytes are not canonical")
    if path == REPORT_PATH:
        hull = final_certificate_values()[0]
        if hull_path.read_bytes() != _canonical_integer_interval_blob(hull):
            raise ValueError("the persisted B252 hull bytes are not canonical")
    return persisted


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B252 directed endpoint report")
    parser.add_argument("output", nargs="?", type=Path, default=REPORT_PATH)
    arguments = parser.parse_args()
    write_report(arguments.output)
    LOGGER.info("wrote B252 directed endpoint report to %s", arguments.output)


if __name__ == "__main__":
    main()
