from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from itertools import pairwise
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
import test_b62_hilbert_flux_two_cutoff_window as b62
import test_b63_affine_stretching_two_cutoff_window as b63
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b66_affine_flux_two_cutoff_window as b66
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b68_analytic_quartic_stretching_two_cutoff_window as b68
import test_b70_sharp_tail_two_cutoff_window as b70
import test_b71_quadratic_flux_two_cutoff_window as b71
import test_b72_rational_shell_radius_window as b72
import test_b74_joint_gram_parameter_window as b74
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type NonpositiveRational = Annotated[Fraction, Field(le=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type ChartName = Literal["high", "low"]
type BarrierBranch = Literal["quadratic", "cubic"]
type GateName = Literal["X", "P", "T", "G", "H_gamma", "P2", "D", "-F"]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type GateMargins = b74.GateMargins
type GramTriple = tuple[Rational, Rational, Rational]
type SquareCoefficients = tuple[Rational, Rational, Rational]
type CompleteSquareCoefficients = tuple[Rational, Rational, Rational, Rational]
type ParameterValues = tuple[
    Rational,
    Rational,
    SquareCoefficients,
    SquareCoefficients,
    Digest,
]

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b75-local-tube-window.md"
SOURCE_B74_PROOF_PATH = REPOSITORY_ROOT / "proofs/b74-joint-gram-parameter-window.md"
SOURCE_B74_TEST_PATH = REPOSITORY_ROOT / "tests/test_b74_joint_gram_parameter_window.py"

SOURCE_B74_PROOF_DIGEST: Digest = "f9553803ee2140c1f0ba3e13ade68b01499151c74d0e8cfbb18513a36caa26e2"
SOURCE_B74_TEST_DIGEST: Digest = "f1d85e0dca6d3173736d371908763fb4290f634b47d12a9aa5e63aa1f1941a4b"

GRID_SCALE: PositiveInteger = 10**21
GRID_STEP: PositiveRational = Fraction(1, GRID_SCALE)
ROW_COUNT: PositiveInteger = 256
RADIUS_SCALE: PositiveInteger = 10**40
NONLINEAR_CONSTANT: PositiveRational = b72.SHARP_NONLINEAR_CONSTANT
COMMON_ROW_UPPER: PositiveRational = Fraction(3, NONLINEAR_CONSTANT)
ENDPOINT_HORIZON: PositiveRational = Fraction(12_281_092_031_359_765, GRID_SCALE)
FIRST_REJECTED_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
ENDPOINT_DOMAIN: Interval = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)
FIRST_REJECTED_DOMAIN: Interval = (FIRST_REJECTED_HORIZON, FIRST_REJECTED_HORIZON)
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
GATE_NAMES: tuple[GateName, ...] = ("X", "P", "T", "G", "H_gamma", "P2", "D", "-F")

EXPECTED_TERMINAL_RADIUS_DIGEST: Digest = (
    "701b623f969c28d3062cc0203fecf35f7194b5510c79bd5113d283cf5e83144f"
)
EXPECTED_ROW_DIGEST: Digest = "5cdb8e7d64272f8a25a2788cf8ef214c65996a9033d846101ff56ddfae8847cb"
EXPECTED_ROW_MARGIN_DIGEST: Digest = (
    "4934cb2a232882a59dd59abae84c1ea31de18e63fec15bf1871854621a100fc3"
)
EXPECTED_BRANCH_DIGEST: Digest = "fcde657510dc3f0b7c7e38e664b3d6a05f0e58e33a7d633d7c36d6d4496f2336"
EXPECTED_GRAM_DIGEST: Digest = b74.EXPECTED_GRAM_DIGEST
EXPECTED_KAPPA_DIGEST: Digest = b70.EXPECTED_KAPPA_DIGEST
EXPECTED_RESIDUAL_DIGEST: Digest = b70.EXPECTED_RESIDUAL_DIGEST

EXTENSION_SLABS: tuple[Interval, ...] = (
    (Fraction(12_280_647_058_036_572, GRID_SCALE), Fraction(12_281_003_101_787_999, GRID_SCALE)),
    (Fraction(12_281_003_101_787_999, GRID_SCALE), Fraction(12_281_074_258_660_730, GRID_SCALE)),
    (Fraction(12_281_074_258_660_730, GRID_SCALE), Fraction(12_281_088_479_469_296, GRID_SCALE)),
    (Fraction(12_281_088_479_469_296, GRID_SCALE), Fraction(12_281_091_321_511_473, GRID_SCALE)),
    (Fraction(12_281_091_321_511_473, GRID_SCALE), Fraction(12_281_091_889_496_001, GRID_SCALE)),
    (Fraction(12_281_091_889_496_001, GRID_SCALE), Fraction(12_281_092_003_008_176, GRID_SCALE)),
    (Fraction(12_281_092_003_008_176, GRID_SCALE), Fraction(12_281_092_025_693_677, GRID_SCALE)),
    (Fraction(12_281_092_025_693_677, GRID_SCALE), Fraction(12_281_092_030_227_393, GRID_SCALE)),
    (Fraction(12_281_092_030_227_393, GRID_SCALE), Fraction(12_281_092_031_133_460, GRID_SCALE)),
    (Fraction(12_281_092_031_133_460, GRID_SCALE), Fraction(12_281_092_031_314_538, GRID_SCALE)),
    (Fraction(12_281_092_031_314_538, GRID_SCALE), Fraction(12_281_092_031_350_726, GRID_SCALE)),
    (Fraction(12_281_092_031_350_726, GRID_SCALE), Fraction(12_281_092_031_357_959, GRID_SCALE)),
    (Fraction(12_281_092_031_357_959, GRID_SCALE), Fraction(12_281_092_031_359_404, GRID_SCALE)),
    (Fraction(12_281_092_031_359_404, GRID_SCALE), Fraction(12_281_092_031_359_693, GRID_SCALE)),
    (Fraction(12_281_092_031_359_693, GRID_SCALE), Fraction(12_281_092_031_359_751, GRID_SCALE)),
    (Fraction(12_281_092_031_359_751, GRID_SCALE), Fraction(12_281_092_031_359_762, GRID_SCALE)),
    (Fraction(12_281_092_031_359_762, GRID_SCALE), Fraction(12_281_092_031_359_764, GRID_SCALE)),
    (Fraction(12_281_092_031_359_764, GRID_SCALE), ENDPOINT_HORIZON),
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "a16427b67e88a5d4bb4321702a70a1ad335b13fad73fe4fe473c57dedf2878a3"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "3b321c83415e0fda8465fd4e86ae09c7a1df3c26ce705dc63e169f49e6beb508"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "357be9565588642975b761157de830623ae66430d98d6df17f848fc6cb6bc6ff"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "a4728448b79a8e53de2a8dca661fdb4005a77be1bdbedf3b6730d70b57952c4c"
)
EXPECTED_REJECTED_TUBE_RADIUS_DIGEST: Digest = (
    "a8a5a09412f5d587f5a7d28f773393e9359cb4fc1011ebdc571f6397f3152541"
)
EXPECTED_REJECTED_ROW_DIGEST: Digest = (
    "adee3d23cb11399f9454374ba7a28455e947ef92e49e6f5f79197f52641cf622"
)
EXPECTED_REJECTED_T_DIGEST: Digest = (
    "bc323df469ed4c09ae993ee35fe56bbcd94e28c8a28c8fbd9c7e571cc1aa1855"
)

EXPECTED_HIGH_BRANCH_COUNT: PositiveInteger = 6
EXPECTED_FIRST_HIGH_BRANCH_INDEX: PositiveInteger = 251

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the adjacent failure is only a terminal-radius rational-grid enclosure boundary",
    "the rowwise barrier parameter is not one fixed parameter for the whole interval",
    "zero boundary coercivity on a cubic row is not a loss of strict first-exit coercivity",
    "no continuum-optimal endpoint or parameter theorem is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b74_proof_digest: Digest
    b74_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_b74(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B74 proof or executable bytes changed")
        return self


class BarrierIdentityLedger(_StrictModel):
    nonlinear_constant: PositiveRational
    junction_radius: PositiveRational
    quadratic_value_at_junction: PositiveRational
    cubic_value_at_junction: PositiveRational
    quadratic_derivative_at_junction: PositiveRational
    cubic_derivative_at_junction: PositiveRational
    low_beta: PositiveRational
    low_alpha: PositiveRational
    low_lambda: PositiveRational
    low_square_coefficients: SquareCoefficients
    low_barrier_identity: Literal[True]
    continuous_at_junction: Literal[True]
    continuously_differentiable_at_junction: Literal[True]
    kappa_digest: Digest
    residual_digest: Digest

    @model_validator(mode="after")
    def reconstructs_piecewise_complete_square_barrier(self) -> Self:
        if self != _barrier_values():
            raise ValueError("the exact complete-square or piecewise barrier identity changed")
        return self


class CompleteSquareCoefficientLedger(_StrictModel):
    monomial_order: tuple[
        Literal["1"],
        Literal["theta*w"],
        Literal["w^2"],
        Literal["theta^2"],
    ]
    direct_coefficients: CompleteSquareCoefficients
    completed_square_coefficients: CompleteSquareCoefficients
    square_shift: PositiveRational
    added_theta_square: PositiveRational
    negative_square_coefficient: NegativeRational
    exact_polynomial_identity: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_complete_square(self) -> Self:
        if self != _complete_square_values():
            raise ValueError("the exact theta-w complete-square identity changed")
        return self


class PosteriorCompactnessLedger(_StrictModel):
    nonlinear_constant: PositiveRational
    norm_left_square_coefficients: SquareCoefficients
    norm_right_square_coefficients: SquareCoefficients
    norm_square_gap_coefficients: SquareCoefficients
    young_left_coefficients: SquareCoefficients
    young_right_coefficients: SquareCoefficients
    young_square_gap_coefficients: SquareCoefficients
    young_square_factor: PositiveRational
    norm_inequality_from_nonnegative_cross_term: Literal[True]
    nonlinear_absorption_from_exact_square: Literal[True]
    uniform_integrated_z_squared_recovered: Literal[True]

    @model_validator(mode="after")
    def reconstructs_posterior_compactness_inequalities(self) -> Self:
        if self != _compactness_values():
            raise ValueError("the posterior compactness recovery identities changed")
        return self


class FrozenGramLedger(_StrictModel):
    n0: PositiveRational
    cross: NegativeRational
    n1: PositiveRational
    gram_digest: Digest
    determinant: PositiveRational
    turning_point: PositiveRational
    endpoint_derivative: NegativeRational
    endpoint_ceiling: PositiveInteger
    compatible_signed_quadratic: Literal[True]

    @model_validator(mode="after")
    def reconstructs_frozen_b74_gram(self) -> Self:
        if self != _gram_values():
            raise ValueError("the frozen B74 signed Gram ledger changed")
        return self


class TubeRowLedger(_StrictModel):
    index: PositiveInteger
    step: PositiveRational
    right_time: PositiveRational
    previous_radius: NonnegativeRational
    radius_units: PositiveInteger
    root_lower: NonnegativeRational
    radius: PositiveRational
    lower_residual: NonpositiveRational
    residual_margin: PositiveRational
    slope_margin: PositiveRational
    branch: BarrierBranch
    branch_margin: PositiveRational
    beta: PositiveRational
    lambda_parameter: PositiveRational
    alpha: PositiveRational
    parameter_digest: Digest
    barrier_value: PositiveRational
    boundary_dissipation: NonnegativeRational
    exact_square_identity: Literal[True]
    exact_barrier_identity: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_backward_euler_row(self) -> Self:
        if self != _row_values(self.index, self.previous_radius, self.step):
            raise ValueError(f"the exact backward-Euler row {self.index} changed")
        return self


class TubeLedger(_StrictModel):
    horizon: PositiveRational
    step: PositiveRational
    row_count: Literal[256]
    radius_scale: Literal[10000000000000000000000000000000000000000]
    common_upper: PositiveRational
    rows: tuple[TubeRowLedger, ...]
    terminal_radius: PositiveRational
    terminal_radius_digest: Digest
    row_digest: Digest
    row_margin_digest: Digest
    slope_margin_digest: Digest
    parameter_digest: Digest
    minimum_row_margin: PositiveRational
    minimum_row_margin_digest: Digest
    branch_digest: Digest
    high_branch_count: PositiveInteger
    first_high_branch_index: PositiveInteger
    strictly_increasing: Literal[True]
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_uniform_local_tube(self) -> Self:
        if self != _tube_values(self.horizon):
            raise ValueError("the exact 256-row local tube ledger changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    terminal_radius: PositiveRational
    joint_ceiling: PositiveInteger
    gram_monotonicity_margin: PositiveRational
    primitives: PrimitiveIntervals
    margins: GateMargins
    corner_count: Literal[32]
    corner_digest: Digest
    all_required_gates_positive: Literal[True]
    all_32_corners_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_terminal_radius_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact terminal-radius diagnostic slab changed")
        return self


class ScheduleLedger(_StrictModel):
    domains: tuple[Interval, ...]
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest
    gap_free: Literal[True]
    joined_to_b74: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gap_free_terminal_radius_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the frozen B75 terminal-radius schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: tuple[SlabLedger, SlabLedger]
    endpoint_margin_digest: Digest
    endpoint_corner_digest: Digest
    first_rejected_horizon: PositiveRational
    rejected_tube: TubeLedger
    rejected_t_margins: tuple[NegativeRational, NegativeRational]
    rejected_t_digest: Digest
    assessed_gates: tuple[tuple[ChartName, Literal["T"]], ...]
    unassessed_gate_names: tuple[GateName, ...]
    h_gamma_and_corners_unassessed: Literal[True]
    adjacent_tube_rebuilt_independently: Literal[True]
    grid_maximal_for_this_tube_scheme_only: Literal[True]
    continuum_optimal_claimed: Literal[False]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_adjacent_terminal_radius_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the adjacent B75 terminal-radius boundary changed")
        return self


class LocalTubeWindowCertificate(_StrictModel):
    source_locks: SourceLocks
    barrier: BarrierIdentityLedger
    complete_square: CompleteSquareCoefficientLedger
    posterior_compactness: PosteriorCompactnessLedger
    gram: FrozenGramLedger
    tube: TubeLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b75_local_tube_window(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B75 local-tube certificate changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    digest = hashlib.sha256()
    for value in values:
        digest.update(f"{value.numerator}/{value.denominator};".encode())
    return digest.hexdigest()


def _interleaved_row_digest(rows: tuple[TubeRowLedger, ...]) -> Digest:
    values = tuple(
        value
        for row in rows
        for value in (
            row.right_time,
            row.radius,
            row.residual_margin,
            Fraction(row.branch == "cubic"),
        )
    )
    return _fractions_digest(values)


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B74_PROOF_PATH)
    test_digest = _sha256(SOURCE_B74_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B74_PROOF_DIGEST, SOURCE_B74_TEST_DIGEST):
        raise ValueError("a frozen B74 source artifact changed")
    return SourceLocks.model_construct(
        b74_proof_digest=proof_digest,
        b74_test_digest=test_digest,
    )


@cache
def _coefficient_rows() -> tuple[tuple[Rational, ...], tuple[Rational, ...]]:
    source = b70._sharp_coefficient_values()
    kappa = cast(tuple[Rational, ...], source.kappa)
    residual = cast(tuple[Rational, ...], source.residual_moments)
    if (
        b70._fractions_digest(cast(b70.CoefficientRow, kappa)),
        b70._fractions_digest(cast(b70.CoefficientRow, residual)),
    ) != (EXPECTED_KAPPA_DIGEST, EXPECTED_RESIDUAL_DIGEST):
        raise ValueError("the frozen B70 coefficient rows changed")
    return kappa, residual


def _mixing_density(time: NonnegativeRational) -> PositiveRational:
    kappa, _ = _coefficient_rows()
    return sum(
        (coefficient * time**degree for degree, coefficient in enumerate(kappa)),
        start=Fraction(),
    )


def _residual_density(time: NonnegativeRational) -> PositiveRational:
    _, residual = _coefficient_rows()
    return sum(
        (coefficient * time**degree for degree, coefficient in enumerate(residual, start=4)),
        start=Fraction(),
    )


def _phi(radius: NonnegativeRational) -> NonnegativeRational:
    if NONLINEAR_CONSTANT * radius <= 2:
        return NONLINEAR_CONSTANT * radius**2
    return radius + NONLINEAR_CONSTANT**2 * radius**3 / 4


def _phi_prime(radius: NonnegativeRational) -> PositiveRational:
    if NONLINEAR_CONSTANT * radius <= 2:
        return 2 * NONLINEAR_CONSTANT * radius
    return 1 + 3 * NONLINEAR_CONSTANT**2 * radius**2 / 4


def _row_beta(radius: PositiveRational) -> PositiveRational:
    if NONLINEAR_CONSTANT * radius <= 2:
        return Fraction(1, 2)
    return Fraction(1, NONLINEAR_CONSTANT * radius)


def _parameter_values(beta: PositiveRational) -> ParameterValues:
    lambda_parameter = Fraction(1, 2 * beta)
    alpha = beta + Fraction(1, 4 * beta)
    displacement = lambda_parameter**2 - 1
    left = (alpha**2 - 1, 2 * alpha * beta - 1, beta**2)
    right = (
        beta**2 * displacement**2,
        -2 * beta**2 * displacement,
        beta**2,
    )
    values = (beta, lambda_parameter, alpha, *left, *right)
    if not (
        0 < beta <= Fraction(1, 2)
        and lambda_parameter >= 1
        and alpha == Fraction(lambda_parameter + 1 / lambda_parameter, 2)
        and left == right
    ):
        raise ValueError("the rowwise complete-square parameter identity failed")
    return alpha, lambda_parameter, left, right, _fractions_digest(values)


@cache
def _barrier_values() -> BarrierIdentityLedger:
    junction = Fraction(2, NONLINEAR_CONSTANT)
    quadratic_value = NONLINEAR_CONSTANT * junction**2
    cubic_value = junction + NONLINEAR_CONSTANT**2 * junction**3 / 4
    quadratic_derivative = 2 * NONLINEAR_CONSTANT * junction
    cubic_derivative = 1 + 3 * NONLINEAR_CONSTANT**2 * junction**2 / 4
    beta = Fraction(1, 2)
    alpha, lambda_parameter, left, right, _ = _parameter_values(beta)
    if not (
        quadratic_value == cubic_value == Fraction(4, NONLINEAR_CONSTANT)
        and quadratic_derivative == cubic_derivative == 4
        and NONLINEAR_CONSTANT * alpha * junction**2 == _phi(junction)
        and left == right
    ):
        raise ValueError("the exact C1 barrier junction changed")
    return BarrierIdentityLedger.model_construct(
        nonlinear_constant=NONLINEAR_CONSTANT,
        junction_radius=junction,
        quadratic_value_at_junction=quadratic_value,
        cubic_value_at_junction=cubic_value,
        quadratic_derivative_at_junction=quadratic_derivative,
        cubic_derivative_at_junction=cubic_derivative,
        low_beta=beta,
        low_alpha=alpha,
        low_lambda=lambda_parameter,
        low_square_coefficients=left,
        low_barrier_identity=True,
        continuous_at_junction=True,
        continuously_differentiable_at_junction=True,
        kappa_digest=EXPECTED_KAPPA_DIGEST,
        residual_digest=EXPECTED_RESIDUAL_DIGEST,
    )


@cache
def _complete_square_values() -> CompleteSquareCoefficientLedger:
    direct: CompleteSquareCoefficients = (
        Fraction(1),
        Fraction(1),
        Fraction(-1),
        Fraction(),
    )
    shift = Fraction(1, 2)
    added_theta_square = Fraction(1, 4)
    completed: CompleteSquareCoefficients = (
        Fraction(1),
        2 * shift,
        Fraction(-1),
        added_theta_square - shift**2,
    )
    if direct != completed:
        raise ValueError("theta*w-(w^2-1) did not equal the completed square")
    return CompleteSquareCoefficientLedger.model_construct(
        monomial_order=("1", "theta*w", "w^2", "theta^2"),
        direct_coefficients=direct,
        completed_square_coefficients=completed,
        square_shift=shift,
        added_theta_square=added_theta_square,
        negative_square_coefficient=Fraction(-1),
        exact_polynomial_identity=True,
    )


@cache
def _compactness_values() -> PosteriorCompactnessLedger:
    norm_left = (Fraction(1), Fraction(), Fraction(1))
    norm_right = (Fraction(1), Fraction(2), Fraction(1))
    norm_gap = tuple(right - left for left, right in zip(norm_left, norm_right, strict=True))
    young_left = (Fraction(), Fraction(1), Fraction())
    young_right = (Fraction(1, 2), Fraction(), Fraction(1, 2))
    young_gap = tuple(right - left for left, right in zip(young_left, young_right, strict=True))
    expected_norm_gap = (Fraction(), Fraction(2), Fraction())
    expected_young_gap = (Fraction(1, 2), Fraction(-1), Fraction(1, 2))
    if not (
        norm_gap == expected_norm_gap
        and young_gap == expected_young_gap
        and all(value >= 0 for value in (norm_gap[1],))
    ):
        raise ValueError("the posterior norm or Young square coefficients changed")
    return PosteriorCompactnessLedger.model_construct(
        nonlinear_constant=NONLINEAR_CONSTANT,
        norm_left_square_coefficients=norm_left,
        norm_right_square_coefficients=norm_right,
        norm_square_gap_coefficients=cast(SquareCoefficients, norm_gap),
        young_left_coefficients=young_left,
        young_right_coefficients=young_right,
        young_square_gap_coefficients=cast(SquareCoefficients, young_gap),
        young_square_factor=Fraction(1, 2),
        norm_inequality_from_nonnegative_cross_term=True,
        nonlinear_absorption_from_exact_square=True,
        uniform_integrated_z_squared_recovered=True,
    )


def _ceil_square_root(value: PositiveRational) -> PositiveInteger:
    upper = isqrt(value.numerator // value.denominator) + 1
    if not ((upper - 1) ** 2 < value <= upper**2):
        raise ValueError("the exact Gram value did not have a strict integer ceiling")
    return upper


def _q(gram: GramTriple, horizon: Rational) -> PositiveRational:
    n0, cross, n1 = gram
    return n0 + 2 * cross * horizon + n1 * horizon**2


@cache
def _gram_values() -> FrozenGramLedger:
    gram = (
        b60.EXPECTED_K_SQUARED,
        b74.EXPECTED_CROSS,
        b63.EXPECTED_K1_SQUARED,
    )
    n0, cross, n1 = gram
    determinant = n0 * n1 - cross**2
    turning_point = -cross / n1
    endpoint_derivative = cross + n1 * ENDPOINT_HORIZON
    observed_digest = _fractions_digest(gram)
    if not (
        observed_digest == EXPECTED_GRAM_DIGEST
        and determinant > 0
        and endpoint_derivative < 0
        and ENDPOINT_HORIZON < turning_point
    ):
        raise ValueError("the hard-frozen B74 Gram invariants changed")
    return FrozenGramLedger.model_construct(
        n0=n0,
        cross=cross,
        n1=n1,
        gram_digest=observed_digest,
        determinant=determinant,
        turning_point=turning_point,
        endpoint_derivative=endpoint_derivative,
        endpoint_ceiling=_ceil_square_root(_q(gram, ENDPOINT_HORIZON)),
        compatible_signed_quadratic=True,
    )


def _vector_field(time: PositiveRational, radius: NonnegativeRational) -> PositiveRational:
    return _mixing_density(time) * radius + _residual_density(time) + _phi(radius)


def _row_residual(
    previous: NonnegativeRational,
    time: PositiveRational,
    step: PositiveRational,
    radius: NonnegativeRational,
) -> Rational:
    return radius - previous - step * _vector_field(time, radius)


def _least_supersolution_units(
    previous: NonnegativeRational,
    time: PositiveRational,
    step: PositiveRational,
) -> PositiveInteger:
    scaled_previous = previous * RADIUS_SCALE
    if scaled_previous.denominator != 1:
        raise ValueError("the previous tube radius left the frozen rational lattice")
    lower_units = scaled_previous.numerator
    maximum_units = int(COMMON_ROW_UPPER * RADIUS_SCALE)
    if not (
        _row_residual(previous, time, step, previous) < 0
        and _row_residual(
            previous,
            time,
            step,
            Fraction(maximum_units, RADIUS_SCALE),
        )
        > 0
    ):
        raise ValueError("the exact lattice row bracket changed")
    stride = 1
    upper_units = lower_units + stride
    while (
        _row_residual(
            previous,
            time,
            step,
            Fraction(upper_units, RADIUS_SCALE),
        )
        <= 0
    ):
        stride *= 2
        upper_units = min(lower_units + stride, maximum_units)
        if upper_units == maximum_units:
            break
    if (
        _row_residual(
            previous,
            time,
            step,
            Fraction(upper_units, RADIUS_SCALE),
        )
        <= 0
    ):
        raise ValueError("doubling did not locate a positive lattice row residual")
    while upper_units - lower_units > 1:
        midpoint_units = (lower_units + upper_units) // 2
        midpoint = Fraction(midpoint_units, RADIUS_SCALE)
        if _row_residual(previous, time, step, midpoint) > 0:
            upper_units = midpoint_units
        else:
            lower_units = midpoint_units
    return upper_units


@cache
def _row_values(
    index: PositiveInteger,
    previous: NonnegativeRational,
    step: PositiveRational,
) -> TubeRowLedger:
    if not 1 <= index <= ROW_COUNT:
        raise ValueError("the tube row index left the uniform mesh")
    right_time = index * step
    radius_units = _least_supersolution_units(previous, right_time, step)
    radius = Fraction(radius_units, RADIUS_SCALE)
    root_lower = Fraction(radius_units - 1, RADIUS_SCALE)
    lower_residual = _row_residual(previous, right_time, step, root_lower)
    residual_margin = _row_residual(previous, right_time, step, radius)
    slope_margin = 1 - step * (_mixing_density(right_time) + _phi_prime(radius))
    if NONLINEAR_CONSTANT * radius < 2:
        branch: BarrierBranch = "quadratic"
        branch_margin = 2 - NONLINEAR_CONSTANT * radius
    elif NONLINEAR_CONSTANT * root_lower > 2:
        branch = "cubic"
        branch_margin = NONLINEAR_CONSTANT * root_lower - 2
    else:
        raise ValueError("the exact lattice root bracket crossed the barrier junction")
    beta = _row_beta(radius)
    alpha, lambda_parameter, left, right, parameter_digest = _parameter_values(beta)
    barrier_value = NONLINEAR_CONSTANT * alpha * radius**2
    boundary_dissipation = 1 - NONLINEAR_CONSTANT * beta * radius
    if not (
        previous < radius < COMMON_ROW_UPPER
        and lower_residual <= 0 < residual_margin
        and slope_margin > 0
        and branch_margin > 0
        and left == right
        and barrier_value == _phi(radius)
        and boundary_dissipation >= 0
        and (boundary_dissipation > 0) == (branch == "quadratic")
    ):
        raise ValueError(f"the exact lattice invariants failed on row {index}")
    return TubeRowLedger.model_construct(
        index=index,
        step=step,
        right_time=right_time,
        previous_radius=previous,
        radius_units=radius_units,
        root_lower=root_lower,
        radius=radius,
        lower_residual=lower_residual,
        residual_margin=residual_margin,
        slope_margin=slope_margin,
        branch=branch,
        branch_margin=branch_margin,
        beta=beta,
        lambda_parameter=lambda_parameter,
        alpha=alpha,
        parameter_digest=parameter_digest,
        barrier_value=barrier_value,
        boundary_dissipation=boundary_dissipation,
        exact_square_identity=True,
        exact_barrier_identity=True,
    )


@cache
def _tube_values(horizon: PositiveRational) -> TubeLedger:
    step = horizon / ROW_COUNT
    rows: list[TubeRowLedger] = []
    previous = Fraction()
    for index in range(1, ROW_COUNT + 1):
        row = _row_values(index, previous, step)
        rows.append(row)
        previous = row.radius
    frozen_rows = tuple(rows)
    terminal_radius = frozen_rows[-1].radius
    row_digest = _interleaved_row_digest(frozen_rows)
    row_margin_digest = _fractions_digest(tuple(row.residual_margin for row in frozen_rows))
    slope_margin_digest = _fractions_digest(tuple(row.slope_margin for row in frozen_rows))
    parameter_digest = _fractions_digest(
        tuple(value for row in frozen_rows for value in (row.beta, row.alpha))
    )
    minimum_margin = min(row.residual_margin for row in frozen_rows)
    branches = tuple(row.branch == "cubic" for row in frozen_rows)
    branch_digest = hashlib.sha256(bytes(branches)).hexdigest()
    first_high = branches.index(True) + 1
    observed = (
        _fraction_digest(terminal_radius),
        row_digest,
        row_margin_digest,
        branch_digest,
    )
    if horizon == ENDPOINT_HORIZON:
        expected = (
            EXPECTED_TERMINAL_RADIUS_DIGEST,
            EXPECTED_ROW_DIGEST,
            EXPECTED_ROW_MARGIN_DIGEST,
            EXPECTED_BRANCH_DIGEST,
        )
        if observed != expected:
            raise ValueError(f"the frozen accepted lattice tube changed: {observed!r}")
    elif horizon == FIRST_REJECTED_HORIZON:
        if observed[0] != EXPECTED_REJECTED_TUBE_RADIUS_DIGEST:
            raise ValueError("the independently rebuilt adjacent tube radius changed")
        if observed[1] != EXPECTED_REJECTED_ROW_DIGEST:
            raise ValueError("the independently rebuilt adjacent tube rows changed")
    if not (
        len(frozen_rows) == ROW_COUNT
        and all(left.radius < right.radius for left, right in pairwise(frozen_rows))
        and sum(branches) == EXPECTED_HIGH_BRANCH_COUNT
        and first_high == EXPECTED_FIRST_HIGH_BRANCH_INDEX
        and branch_digest == EXPECTED_BRANCH_DIGEST
        and all(row.lower_residual <= 0 < row.residual_margin for row in frozen_rows)
        and all(row.branch_margin > 0 for row in frozen_rows)
        and all(row.slope_margin > 0 for row in frozen_rows)
    ):
        raise ValueError("the exact uniform local-tube invariants changed")
    return TubeLedger.model_construct(
        horizon=horizon,
        step=step,
        row_count=256,
        radius_scale=10000000000000000000000000000000000000000,
        common_upper=COMMON_ROW_UPPER,
        rows=frozen_rows,
        terminal_radius=terminal_radius,
        terminal_radius_digest=observed[0],
        row_digest=row_digest,
        row_margin_digest=row_margin_digest,
        slope_margin_digest=slope_margin_digest,
        parameter_digest=parameter_digest,
        minimum_row_margin=minimum_margin,
        minimum_row_margin_digest=_fraction_digest(minimum_margin),
        branch_digest=branch_digest,
        high_branch_count=sum(branches),
        first_high_branch_index=first_high,
        strictly_increasing=True,
        all_root_brackets_strict=True,
        all_branches_locked=True,
        all_slopes_positive=True,
    )


def _joint_ceiling(domain: Interval) -> PositiveInteger:
    ledger = _gram_values()
    gram = (ledger.n0, ledger.cross, ledger.n1)
    left_value = _q(gram, domain[0])
    right_value = _q(gram, domain[1])
    if not (ledger.cross + ledger.n1 * domain[1] < 0 and left_value >= right_value):
        raise ValueError("the signed Gram quadratic stopped decreasing on a B75 slab")
    return _ceil_square_root(left_value)


def _flux_transfer(
    name: ChartName,
    horizon: PositiveRational,
    radius: PositiveRational,
) -> PositiveRational:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    moments = source.wiener[2]
    terms = tuple(moments[degree] * horizon**degree for degree in range(1, 5))
    z1 = terms[0]
    z_ge3 = sum(terms[2:], start=Fraction())
    z = sum(terms, start=Fraction())
    remainder = (
        6 * moments[0] * z_ge3 * radius
        + 3 * (z**2 - z1**2) * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    index = CHART_NAMES.index(name)
    linear = (
        dilation**3
        * (
            b62.EXPECTED_K_F_UPPER[index]
            + horizon * b66.K_F1_UPPERS[index]
            + horizon**2 * b71.K_F2_UPPERS[index]
        )
        * radius
    )
    return linear + dilation**4 * source.lattice_constant * remainder


def _transfer_errors(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> ErrorQuintet:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    horizon = domain[1]
    moments = source.wiener[2]
    center = sum(
        (moment * horizon**degree for degree, moment in enumerate(moments)),
        start=Fraction(),
    )
    physical_center = dilation * center
    physical_tail = dilation * radius
    quadratic = 2 * physical_center * physical_tail + physical_tail**2
    generic = (quadratic / 2, dilation**2 * quadratic, dilation**4 * quadratic)
    linear_stretching = (
        dilation**3
        * radius
        * (_joint_ceiling(domain) + horizon**2 * b64.K2_UPPER + horizon**3 * b67.K3_UPPER)
    )
    stretching = linear_stretching + dilation**6 * (
        Fraction(1, 2) * b68._q_gt3_plain(horizon) * radius
        + Fraction(1, 2) * center * radius**2
        + source.lattice_constant * radius**3
    )
    return (*generic, stretching, _flux_transfer(name, horizon, radius))


@cache
def _primitive_intervals(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b70._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain, radius)
    return cast(
        PrimitiveIntervals,
        tuple(
            b59._add_intervals(
                b59._add_intervals(
                    b59._polynomial_interval(row, domain),
                    (-high_error, high_error),
                ),
                (-transfer_error, transfer_error),
            )
            for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
        ),
    )


def _gate_values(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> GateMargins:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain, radius)
    signal, _ = b59._diagnostic_intervals(primitives)
    kinetic_gap = 2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2
    corners = b65._corner_values(primitives)
    margins: GateMargins = (
        primitives[1][0],
        primitives[2][0],
        primitives[3][0],
        signal[0],
        min(corners),
        b59._p2_interval(primitives, source.cutoff)[0],
        kinetic_gap,
        -primitives[4][1],
    )
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("an accepted B75 slab lost a gate or B65 corner")
    return margins


def _rejected_t_value(
    name: ChartName,
    horizon: PositiveRational,
    radius: PositiveRational,
) -> NegativeRational:
    primitives = _primitive_intervals(name, (horizon, horizon), radius)
    value = primitives[3][0]
    if value >= 0:
        raise ValueError("the adjacent B75 T enclosure did not fail")
    return value


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    radius = _tube_values(ENDPOINT_HORIZON).terminal_radius
    primitives = _primitive_intervals(name, domain, radius)
    margins = _gate_values(name, domain, radius)
    corners = b65._corner_values(primitives)
    gram = _gram_values()
    monotonicity = -(gram.cross + gram.n1 * domain[1])
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        terminal_radius=radius,
        joint_ceiling=_joint_ceiling(domain),
        gram_monotonicity_margin=monotonicity,
        primitives=primitives,
        margins=margins,
        corner_count=32,
        corner_digest=_fractions_digest(corners),
        all_required_gates_positive=True,
        all_32_corners_positive=True,
    )


@cache
def _schedule_values() -> ScheduleLedger:
    if not EXTENSION_SLABS:
        raise ValueError("the B75 extension schedule is empty")
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B75 extension schedule is not gap-free")
    if not (
        b74.COMMON_WINDOW[1] == EXTENSION_SLABS[0][0] and EXTENSION_SLABS[-1][1] == ENDPOINT_HORIZON
    ):
        raise ValueError("the B74/B75 join or B75 endpoint changed")
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    observed = (_fractions_digest(margins), _fractions_digest(corners))
    expected = (EXPECTED_SCHEDULE_MARGIN_DIGEST, EXPECTED_SCHEDULE_CORNER_DIGEST)
    if observed != expected:
        raise ValueError(f"the frozen B75 schedule fingerprints changed: {observed!r}")
    return ScheduleLedger.model_construct(
        domains=EXTENSION_SLABS,
        slabs=slabs,
        margin_digest=observed[0],
        corner_digest=observed[1],
        gap_free=True,
        joined_to_b74=True,
    )


@cache
def _boundary_values() -> BoundaryLedger:
    endpoint = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, ENDPOINT_DOMAIN) for name in CHART_NAMES),
    )
    endpoint_margins = tuple(value for slab in endpoint for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in endpoint for value in b65._corner_values(slab.primitives)
    )
    endpoint_digests = (
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
    )
    if endpoint_digests != (
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
    ):
        raise ValueError(f"the B75 endpoint fingerprints changed: {endpoint_digests!r}")
    rejected_tube = _tube_values(FIRST_REJECTED_HORIZON)
    rejected_t = cast(
        tuple[NegativeRational, NegativeRational],
        tuple(
            _rejected_t_value(name, FIRST_REJECTED_HORIZON, rejected_tube.terminal_radius)
            for name in CHART_NAMES
        ),
    )
    if not (
        rejected_t[0] == rejected_t[1]
        and _fraction_digest(rejected_t[0]) == EXPECTED_REJECTED_T_DIGEST
    ):
        raise ValueError("the adjacent exact T-only failure changed")
    unassessed = cast(
        tuple[GateName, ...],
        tuple(name for name in GATE_NAMES if name != "T"),
    )
    return BoundaryLedger.model_construct(
        endpoint=endpoint,
        endpoint_margin_digest=endpoint_digests[0],
        endpoint_corner_digest=endpoint_digests[1],
        first_rejected_horizon=FIRST_REJECTED_HORIZON,
        rejected_tube=rejected_tube,
        rejected_t_margins=rejected_t,
        rejected_t_digest=EXPECTED_REJECTED_T_DIGEST,
        assessed_gates=(("high", "T"), ("low", "T")),
        unassessed_gate_names=unassessed,
        h_gamma_and_corners_unassessed=True,
        adjacent_tube_rebuilt_independently=True,
        grid_maximal_for_this_tube_scheme_only=True,
        continuum_optimal_claimed=False,
        opposite_sign_claimed=False,
    )


@cache
def _certificate_values() -> LocalTubeWindowCertificate:
    return LocalTubeWindowCertificate.model_construct(
        source_locks=_source_lock_values(),
        barrier=_barrier_values(),
        complete_square=_complete_square_values(),
        posterior_compactness=_compactness_values(),
        gram=_gram_values(),
        tube=_tube_values(ENDPOINT_HORIZON),
        previous_window=b74.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        common_window=(b74.COMMON_WINDOW[0], ENDPOINT_HORIZON),
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b74_source_complete_square_barrier_and_frozen_gram() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    barrier = BarrierIdentityLedger.model_validate(_barrier_values().model_dump())
    complete_square = CompleteSquareCoefficientLedger.model_validate(
        _complete_square_values().model_dump()
    )
    compactness = PosteriorCompactnessLedger.model_validate(_compactness_values().model_dump())
    gram = FrozenGramLedger.model_validate(_gram_values().model_dump())
    assert locks.b74_test_digest == SOURCE_B74_TEST_DIGEST
    assert barrier.continuous_at_junction
    assert barrier.continuously_differentiable_at_junction
    assert barrier.low_barrier_identity
    assert complete_square.exact_polynomial_identity
    assert complete_square.direct_coefficients == complete_square.completed_square_coefficients
    assert compactness.norm_inequality_from_nonnegative_cross_term
    assert compactness.nonlinear_absorption_from_exact_square
    assert compactness.uniform_integrated_z_squared_recovered
    assert gram.cross < 0 < gram.determinant
    assert gram.endpoint_derivative < 0
    assert gram.turning_point > ENDPOINT_HORIZON


def test_exact_256_row_lattice_tube_has_strict_residual_branch_and_slope_ledgers() -> None:
    tube = TubeLedger.model_validate(_tube_values(ENDPOINT_HORIZON).model_dump())
    assert tube.row_count == ROW_COUNT
    assert tube.radius_scale == RADIUS_SCALE
    assert tube.terminal_radius_digest == EXPECTED_TERMINAL_RADIUS_DIGEST
    assert tube.row_digest == EXPECTED_ROW_DIGEST
    assert tube.row_margin_digest == EXPECTED_ROW_MARGIN_DIGEST
    assert tube.branch_digest == EXPECTED_BRANCH_DIGEST
    assert tube.high_branch_count == EXPECTED_HIGH_BRANCH_COUNT
    assert tube.first_high_branch_index == EXPECTED_FIRST_HIGH_BRANCH_INDEX
    assert tube.strictly_increasing
    assert tube.all_root_brackets_strict
    assert tube.all_branches_locked
    assert tube.all_slopes_positive
    assert all(row.exact_square_identity and row.exact_barrier_identity for row in tube.rows)
    assert all(row.lower_residual <= 0 < row.residual_margin for row in tube.rows)


def test_terminal_tube_radius_closes_every_two_chart_schedule_slab() -> None:
    schedule = ScheduleLedger.model_validate(_schedule_values().model_dump())
    assert len(schedule.domains) == 18
    assert len(schedule.slabs) == 2 * len(schedule.domains)
    assert schedule.margin_digest == EXPECTED_SCHEDULE_MARGIN_DIGEST
    assert schedule.corner_digest == EXPECTED_SCHEDULE_CORNER_DIGEST
    assert schedule.gap_free and schedule.joined_to_b74
    assert all(slab.all_required_gates_positive for slab in schedule.slabs)
    assert all(slab.all_32_corners_positive for slab in schedule.slabs)
    assert all(
        slab.terminal_radius == _tube_values(ENDPOINT_HORIZON).terminal_radius
        for slab in schedule.slabs
    )


def test_adjacent_independent_tube_has_only_the_assessed_t_failure() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.endpoint_margin_digest == EXPECTED_ENDPOINT_MARGIN_DIGEST
    assert boundary.endpoint_corner_digest == EXPECTED_ENDPOINT_CORNER_DIGEST
    assert boundary.rejected_tube.horizon == FIRST_REJECTED_HORIZON
    assert boundary.rejected_tube.terminal_radius_digest == EXPECTED_REJECTED_TUBE_RADIUS_DIGEST
    assert boundary.rejected_tube.row_digest == EXPECTED_REJECTED_ROW_DIGEST
    assert boundary.rejected_t_digest == EXPECTED_REJECTED_T_DIGEST
    assert boundary.rejected_t_margins[0] == boundary.rejected_t_margins[1] < 0
    assert boundary.assessed_gates == (("high", "T"), ("low", "T"))
    assert "H_gamma" in boundary.unassessed_gate_names
    assert boundary.h_gamma_and_corners_unassessed
    assert boundary.adjacent_tube_rebuilt_independently
    assert boundary.grid_maximal_for_this_tube_scheme_only
    assert not boundary.continuum_optimal_claimed and not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_source_barrier_row_schedule_boundary_and_scope_forgery() -> None:
    certificate = _certificate_values()

    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b74_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B74"):
        SourceLocks.model_validate(source_forgery)

    barrier_forgery = certificate.barrier.model_dump()
    barrier_forgery["junction_radius"] = "1/1"
    with pytest.raises(ValidationError, match="piecewise barrier"):
        BarrierIdentityLedger.model_validate(barrier_forgery)

    complete_square_forgery = certificate.complete_square.model_dump()
    complete_square_forgery["direct_coefficients"] = (1, 1, 1, 0)
    with pytest.raises(ValidationError, match="theta-w complete-square"):
        CompleteSquareCoefficientLedger.model_validate(complete_square_forgery)

    compactness_forgery = certificate.posterior_compactness.model_dump()
    compactness_forgery["young_square_gap_coefficients"] = (1, 0, 1)
    with pytest.raises(ValidationError, match="posterior compactness"):
        PosteriorCompactnessLedger.model_validate(compactness_forgery)

    row_forgery = certificate.tube.rows[-1].model_dump()
    row_forgery["branch"] = "quadratic"
    with pytest.raises(ValidationError, match="backward-Euler row"):
        TubeRowLedger.model_validate(row_forgery)

    tube_forgery = certificate.tube.model_dump()
    tube_forgery["row_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="local tube ledger"):
        TubeLedger.model_validate(tube_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="terminal-radius schedule"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["rejected_t_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="terminal-radius boundary"):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="local-tube certificate"):
        LocalTubeWindowCertificate.model_validate(certificate_forgery)


def test_certificate_records_exact_scope_without_global_regularization_claims() -> None:
    certificate = LocalTubeWindowCertificate.model_validate(_certificate_values().model_dump())
    assert certificate.previous_window == b74.COMMON_WINDOW
    assert certificate.common_window == (b74.COMMON_WINDOW[0], ENDPOINT_HORIZON)
    assert certificate.extension_slabs == EXTENSION_SLABS
    assert certificate.nonclaims == NONCLAIMS
    assert "no global regularity theorem is claimed" in certificate.nonclaims
    assert "no Clay Millennium problem solution is claimed" in certificate.nonclaims


def test_proof_records_complete_square_lattice_tube_boundary_and_nonclaims() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "theta sqrt(1+x^2)-x^2",
        "1+theta^2/4-(w-theta/2)^2",
        "Phi_C(Y)",
        "C Y^2 Z <=(1/2)Z^2+(C^2/2)Y^4",
        "N=256",
        "Q=10^40",
        "12,281,092,031,359,765/10^21",
        "evaluates only the `T` lower enclosure",
        "`H_gamma` vertex, and corner is unassessed",
        "global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b74_transitive_source_certificate() -> None:
    source = b74._certificate_values()
    assert source.common_window == b74.COMMON_WINDOW
    assert source.source_locks.b73_test_digest == b74.SOURCE_B73_TEST_DIGEST
    b74.test_deferred_full_b73_transitive_source_certificate()
