from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from itertools import pairwise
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
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type ChartName = Literal["high", "low"]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type GateMargins = tuple[
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
    Rational,
]
type QuadraticCoefficients = tuple[Rational, Rational, Rational]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B72_PROOF_PATH = REPOSITORY_ROOT / "proofs/b72-rational-shell-radius-window.md"
SOURCE_B72_TEST_PATH = REPOSITORY_ROOT / "tests/test_b72_rational_shell_radius_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b73-parameterized-coercivity-window.md"
SOURCE_B72_PROOF_DIGEST: Digest = "512ffe8f5a9c300565b0b9d732d8c31b1b34fb9a174eb75863d1eb2a93ed52c5"
SOURCE_B72_TEST_DIGEST: Digest = "948c2d3368d0b657ba52971f85d295bd9bb08285d181cb806c7539a6631510c0"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
GRID_SCALE: PositiveInteger = 10**21
GRID_STEP: PositiveRational = Fraction(1, GRID_SCALE)
RADIUS_BISECTION_STEPS: PositiveInteger = 256
SLAB_COUNT: PositiveInteger = 128
BETA: PositiveRational = Fraction(61, 200)
LAMBDA: PositiveRational = Fraction(100, 61)
ALPHA: PositiveRational = Fraction(13_721, 12_200)
ENDPOINT_HORIZON: PositiveRational = Fraction(12_278_119_742_045_931, GRID_SCALE)
FIRST_REJECTED_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
START_TICK: PositiveInteger = int(b72.ENDPOINT_HORIZON * GRID_SCALE)
ENDPOINT_TICK: PositiveInteger = int(ENDPOINT_HORIZON * GRID_SCALE)
EXTENSION_WIDTH_TICKS: PositiveInteger = ENDPOINT_TICK - START_TICK
BOUNDARY_TICKS: tuple[PositiveInteger, ...] = tuple(
    START_TICK + EXTENSION_WIDTH_TICKS * index // SLAB_COUNT for index in range(SLAB_COUNT + 1)
)
EXTENSION_SLABS: tuple[Interval, ...] = tuple(
    (Fraction(left, GRID_SCALE), Fraction(right, GRID_SCALE))
    for left, right in pairwise(BOUNDARY_TICKS)
)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (b72.COMMON_WINDOW[0], ENDPOINT_HORIZON)
ENDPOINT_DOMAIN: Interval = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)
EXPECTED_PARAMETER_DIGEST: Digest = (
    "99147e2d87f7492e52baab6f5f51224230e1099334deb0c0c2e4cbe478375317"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "d89433b6c5ba0fd542593016d4c6c23e44d60f40c4183b6a90e6e6e9484d8303"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "11ea81f5a81c38a828c84aa1549aec2b67ae92fc5655eb6409810b94ec715051"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "2b28fdf50c51c6661075a0b230072556d3b3e1249a6f1afb79f09dcdadad9c1f"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "fdffc41074e536f40d1df322c890fc0eefd0ff4c27b210b438cafdee7d547b8f"
)
EXPECTED_ENDPOINT_RADIUS_DIGEST: Digest = (
    "ab4bedd2000259ea7adb91cc7407f59e9e37f49043ee47a96aa7cfe20ccacc49"
)
EXPECTED_REJECTED_CAP_POLYNOMIAL_DIGEST: Digest = (
    "6c899d5a6a1fd373d3eedd52ccd05e5938bf3114427c895a3f240a5b5a91f176"
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the adjacent radius-cap failure is not an opposite-sign diagnostic theorem",
    "no continuum-optimal parameter or endpoint is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b72_proof_digest: Digest
    b72_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B72 source bytes changed")
        return self


class CoercivityParameterLedger(_StrictModel):
    beta: PositiveRational
    lambda_parameter: PositiveRational
    alpha: PositiveRational
    beta_lambda_identity: bool
    alpha_lambda_identity: bool
    left_square_coefficients: QuadraticCoefficients
    right_square_coefficients: QuadraticCoefficients
    exact_square_identity: bool
    parameter_digest: Digest

    @model_validator(mode="after")
    def reconstructs_parameterized_young_inequality(self) -> Self:
        if self != _parameter_values():
            raise ValueError("the parameterized coercivity ledger changed")
        return self


class ParameterizedRadiusLedger(_StrictModel):
    horizon: PositiveRational
    integrated_mixing: NonnegativeRational
    forcing: PositiveRational
    root_lower: PositiveRational
    radius: PositiveRational
    root_bracket_width: PositiveRational
    polynomial_at_lower: NonnegativeRational
    polynomial_at_radius: Rational
    radius_cap: PositiveRational
    dissipation_coefficient: PositiveRational
    radius_digest: Digest
    regularized_uniform_bound: bool
    compactness_recovery: bool

    @model_validator(mode="after")
    def reconstructs_parameterized_low_root(self) -> Self:
        if self != _radius_values(self.horizon):
            raise ValueError("the parameterized low-root radius changed")
        return self


class FluxTransferLedger(_StrictModel):
    source_name: ChartName
    cutoff: PositiveInteger
    horizon: PositiveRational
    radius: PositiveRational
    old_remainder: PositiveRational
    revised_remainder: PositiveRational
    removed_lattice_one_tail: PositiveRational
    inserted_quadratic_transfer: PositiveRational
    old_flux_transfer: PositiveRational
    total_flux_transfer: PositiveRational
    improvement: PositiveRational
    exact_old_new_identity: bool

    @model_validator(mode="after")
    def reconstructs_flux_transfer_at_parameterized_radius(self) -> Self:
        if self != _flux_transfer(self.source_name, self.horizon):
            raise ValueError("the parameterized-radius quadratic flux transfer changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    radius_digest: Digest
    transfer: FluxTransferLedger
    primitives: PrimitiveIntervals
    margins: GateMargins
    sign_h_gamma_lower: PositiveRational
    margin_digest: Digest
    corner_digest: Digest
    all_32_corners_positive: bool
    all_required_gates_positive: bool

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact B73 slab changed")
        return self


class ScheduleLedger(_StrictModel):
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B73 schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: tuple[SlabLedger, SlabLedger]
    endpoint_radius_digest: Digest
    first_rejected_horizon: PositiveRational
    radius_cap: PositiveRational
    integrated_mixing_below_one: bool
    vertex_polynomial_negative: bool
    cap_polynomial: PositiveRational
    cap_polynomial_digest: Digest
    failure_kind: Literal["positive_dissipation_radius_cap"]
    diagnostics_evaluated_at_rejected_point: Literal[False]
    grid_maximal_only: Literal[True]
    parameter_optimal_claimed: Literal[False]
    continuum_optimal_claimed: Literal[False]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_grid_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B73 radius-cap boundary changed")
        return self


class ParameterizedCoercivityCertificate(_StrictModel):
    source_locks: SourceLocks
    parameter: CoercivityParameterLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_parameterized_coercivity_window(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B73 theorem certificate changed")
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


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B72_PROOF_PATH)
    test_digest = _sha256(SOURCE_B72_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B72_PROOF_DIGEST, SOURCE_B72_TEST_DIGEST):
        raise ValueError("the frozen B72 artifacts changed")
    return SourceLocks.model_construct(
        b72_proof_digest=proof_digest,
        b72_test_digest=test_digest,
    )


@cache
def _raw_parameter_values() -> CoercivityParameterLedger:
    displacement = LAMBDA**2 - 1
    left = (ALPHA**2 - 1, 2 * ALPHA * BETA - 1, BETA**2)
    right = (BETA**2 * displacement**2, -2 * BETA**2 * displacement, BETA**2)
    values = (BETA, LAMBDA, ALPHA, *left, *right)
    if not (
        LAMBDA >= 1
        and BETA == Fraction(1, 2 * LAMBDA)
        and ALPHA == Fraction(LAMBDA + 1 / LAMBDA, 2)
        and ALPHA == BETA + Fraction(1, 4 * BETA)
        and left == right
    ):
        raise ValueError("the exact parameterized square identity changed")
    return CoercivityParameterLedger.model_construct(
        beta=BETA,
        lambda_parameter=LAMBDA,
        alpha=ALPHA,
        beta_lambda_identity=BETA == Fraction(1, 2 * LAMBDA),
        alpha_lambda_identity=ALPHA == Fraction(LAMBDA + 1 / LAMBDA, 2),
        left_square_coefficients=left,
        right_square_coefficients=right,
        exact_square_identity=left == right,
        parameter_digest=_fractions_digest(values),
    )


@cache
def _parameter_values() -> CoercivityParameterLedger:
    ledger = _raw_parameter_values()
    if ledger.parameter_digest != EXPECTED_PARAMETER_DIGEST:
        raise ValueError(
            f"the frozen parameterized coercivity fingerprint changed: {ledger.parameter_digest}"
        )
    return ledger


def _radius_polynomial(horizon: PositiveRational, radius: NonnegativeRational) -> Rational:
    return (
        b70._forcing(horizon)
        - (1 - b70._integrated_mixing(horizon)) * radius
        + b72.SHARP_NONLINEAR_CONSTANT * ALPHA * horizon * radius**2
    )


@cache
def _radius_values(horizon: PositiveRational) -> ParameterizedRadiusLedger:
    integrated = b70._integrated_mixing(horizon)
    if integrated >= 1:
        raise ValueError("the integrated sharp mixing coefficient did not close")
    coefficient = b72.SHARP_NONLINEAR_CONSTANT * ALPHA
    vertex = (1 - integrated) / (2 * coefficient * horizon)
    if _radius_polynomial(horizon, vertex) >= 0:
        raise ValueError("the parameterized low-branch polynomial has no negative interval")
    lower = Fraction()
    upper = vertex
    for _ in range(RADIUS_BISECTION_STEPS):
        midpoint = (lower + upper) / 2
        if _radius_polynomial(horizon, midpoint) < 0:
            upper = midpoint
        else:
            lower = midpoint
    radius_cap = Fraction(1, b72.SHARP_NONLINEAR_CONSTANT * BETA)
    polynomial_at_lower = _radius_polynomial(horizon, lower)
    polynomial_at_radius = _radius_polynomial(horizon, upper)
    dissipation = 1 - b72.SHARP_NONLINEAR_CONSTANT * BETA * upper
    values = (
        horizon,
        integrated,
        b70._forcing(horizon),
        lower,
        upper,
        upper - lower,
        polynomial_at_lower,
        polynomial_at_radius,
        radius_cap,
        dissipation,
    )
    if not (
        0 < lower < upper < radius_cap
        and polynomial_at_lower >= 0 > polynomial_at_radius
        and dissipation > 0
    ):
        raise ValueError("the parameterized low-root bracket or dissipation gate failed")
    return ParameterizedRadiusLedger.model_construct(
        horizon=horizon,
        integrated_mixing=integrated,
        forcing=b70._forcing(horizon),
        root_lower=lower,
        radius=upper,
        root_bracket_width=upper - lower,
        polynomial_at_lower=polynomial_at_lower,
        polynomial_at_radius=polynomial_at_radius,
        radius_cap=radius_cap,
        dissipation_coefficient=dissipation,
        radius_digest=_fractions_digest(values),
        regularized_uniform_bound=True,
        compactness_recovery=True,
    )


def _flux_transfer(name: ChartName, horizon: PositiveRational) -> FluxTransferLedger:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    radius = _radius_values(horizon).radius
    moments = source.wiener[2]
    terms = tuple(moments[degree] * horizon**degree for degree in range(1, 5))
    z1, z2 = terms[:2]
    z_ge3 = sum(terms[2:], start=Fraction())
    z = sum(terms, start=Fraction())
    old_remainder = (
        6 * moments[0] * (z2 + z_ge3) * radius
        + 3 * z**2 * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    revised_remainder = (
        6 * moments[0] * z_ge3 * radius
        + 3 * (z**2 - z1**2) * radius
        + 3 * (moments[0] + z) * radius**2
        + radius**3
    )
    index = CHART_NAMES.index(name)
    affine = (
        source.common_dilation**3
        * (b62.EXPECTED_K_F_UPPER[index] + horizon * b66.K_F1_UPPERS[index])
        * radius
    )
    inserted = dilation**3 * horizon**2 * b71.K_F2_UPPERS[index] * radius
    old_total = affine + dilation**4 * source.lattice_constant * old_remainder
    total = inserted + affine + dilation**4 * source.lattice_constant * revised_remainder
    removed = dilation**4 * source.lattice_constant * (6 * moments[0] * z2 + 3 * z1**2) * radius
    improvement = old_total - total
    return FluxTransferLedger.model_construct(
        source_name=name,
        cutoff=b71.CUTOFFS[index],
        horizon=horizon,
        radius=radius,
        old_remainder=old_remainder,
        revised_remainder=revised_remainder,
        removed_lattice_one_tail=removed,
        inserted_quadratic_transfer=inserted,
        old_flux_transfer=old_total,
        total_flux_transfer=total,
        improvement=improvement,
        exact_old_new_identity=(
            old_remainder - revised_remainder == (6 * moments[0] * z2 + 3 * z1**2) * radius
            and improvement == removed - inserted
        ),
    )


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    radius = _radius_values(horizon).radius
    moments = source.wiener[2]
    center = sum(
        (moment * horizon**degree for degree, moment in enumerate(moments)),
        start=Fraction(),
    )
    physical_center = dilation * center
    physical_tail = dilation * radius
    quadratic = 2 * physical_center * physical_tail + physical_tail**2
    generic = (
        quadratic / 2,
        dilation**2 * quadratic,
        dilation**4 * quadratic,
    )
    linear_stretching = (
        dilation**3
        * radius
        * (
            b60.K_S_UPPER
            + horizon * b63.K1_UPPER
            + horizon**2 * b64.K2_UPPER
            + horizon**3 * b67.K3_UPPER
        )
    )
    stretching = linear_stretching + dilation**6 * (
        Fraction(1, 2) * b68._q_gt3_plain(horizon) * radius
        + Fraction(1, 2) * center * radius**2
        + source.lattice_constant * radius**3
    )
    return (*generic, stretching, _flux_transfer(name, horizon).total_flux_transfer)


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b70._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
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


def _gate_values(name: ChartName, domain: Interval) -> tuple[GateMargins, PositiveRational]:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, _ = b59._diagnostic_intervals(primitives)
    kinetic_gap = 2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2
    sign_h_gamma = primitives[3][0] * kinetic_gap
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
    if not (
        all(value > 0 for value in margins) and sign_h_gamma > 0 and min(corners) >= sign_h_gamma
    ):
        raise ValueError("the proposed B73 slab failed a sign-cone or diagnostic gate")
    return margins, sign_h_gamma


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    primitives = _primitive_intervals(name, domain)
    margins, sign_h_gamma = _gate_values(name, domain)
    corners = b65._corner_values(primitives)
    radius = _radius_values(domain[1])
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        radius_digest=radius.radius_digest,
        transfer=_flux_transfer(name, domain[1]),
        primitives=primitives,
        margins=margins,
        sign_h_gamma_lower=sign_h_gamma,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
        all_32_corners_positive=all(value > 0 for value in corners),
        all_required_gates_positive=all(value > 0 for value in margins),
    )


@cache
def _raw_schedule_values() -> ScheduleLedger:
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    return ScheduleLedger.model_construct(
        slabs=slabs,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
    )


@cache
def _schedule_values() -> ScheduleLedger:
    ledger = _raw_schedule_values()
    if (ledger.margin_digest, ledger.corner_digest) != (
        EXPECTED_SCHEDULE_MARGIN_DIGEST,
        EXPECTED_SCHEDULE_CORNER_DIGEST,
    ):
        raise ValueError(
            "the frozen B73 schedule fingerprints changed: "
            f"{(ledger.margin_digest, ledger.corner_digest)!r}"
        )
    return ledger


@cache
def _raw_boundary_values() -> BoundaryLedger:
    endpoint = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, ENDPOINT_DOMAIN) for name in CHART_NAMES),
    )
    endpoint_radius = _radius_values(ENDPOINT_HORIZON)
    radius_cap = Fraction(1, b72.SHARP_NONLINEAR_CONSTANT * BETA)
    integrated = b70._integrated_mixing(FIRST_REJECTED_HORIZON)
    coefficient = b72.SHARP_NONLINEAR_CONSTANT * ALPHA
    vertex = (1 - integrated) / (2 * coefficient * FIRST_REJECTED_HORIZON)
    vertex_polynomial = _radius_polynomial(FIRST_REJECTED_HORIZON, vertex)
    cap_polynomial = _radius_polynomial(FIRST_REJECTED_HORIZON, radius_cap)
    if not (integrated < 1 and vertex_polynomial < 0 < cap_polynomial and radius_cap < vertex):
        raise ValueError("the adjacent parameterized radius-cap classification changed")
    with pytest.raises(ValueError, match="low-root bracket or dissipation gate"):
        _radius_values(FIRST_REJECTED_HORIZON)
    return BoundaryLedger.model_construct(
        endpoint=endpoint,
        endpoint_radius_digest=endpoint_radius.radius_digest,
        first_rejected_horizon=FIRST_REJECTED_HORIZON,
        radius_cap=radius_cap,
        integrated_mixing_below_one=integrated < 1,
        vertex_polynomial_negative=vertex_polynomial < 0,
        cap_polynomial=cap_polynomial,
        cap_polynomial_digest=_fraction_digest(cap_polynomial),
        failure_kind="positive_dissipation_radius_cap",
        diagnostics_evaluated_at_rejected_point=False,
        grid_maximal_only=True,
        parameter_optimal_claimed=False,
        continuum_optimal_claimed=False,
        opposite_sign_claimed=False,
    )


@cache
def _boundary_values() -> BoundaryLedger:
    ledger = _raw_boundary_values()
    endpoint_margins = tuple(value for slab in ledger.endpoint for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in ledger.endpoint for value in b65._corner_values(slab.primitives)
    )
    observed = (
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
        ledger.endpoint_radius_digest,
        ledger.cap_polynomial_digest,
    )
    expected = (
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
        EXPECTED_ENDPOINT_RADIUS_DIGEST,
        EXPECTED_REJECTED_CAP_POLYNOMIAL_DIGEST,
    )
    if observed != expected:
        raise ValueError(f"the frozen B73 boundary fingerprints changed: {observed!r}")
    return ledger


@cache
def _certificate_values() -> ParameterizedCoercivityCertificate:
    if len(EXTENSION_SLABS) != SLAB_COUNT:
        raise ValueError("the B73 slab count changed")
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B73 extension schedule is not gap-free")
    if b72.COMMON_WINDOW[1] != EXTENSION_WINDOW[0]:
        raise ValueError("the B72/B73 join changed")
    return ParameterizedCoercivityCertificate.model_construct(
        source_locks=_source_lock_values(),
        parameter=_parameter_values(),
        previous_window=b72.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b72_bytes_and_exact_parameterized_coercivity_lemma() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    parameter = CoercivityParameterLedger.model_validate(_parameter_values().model_dump())
    assert locks.b72_proof_digest == SOURCE_B72_PROOF_DIGEST
    assert locks.b72_test_digest == SOURCE_B72_TEST_DIGEST
    assert parameter.beta == BETA and parameter.lambda_parameter == LAMBDA
    assert parameter.alpha == ALPHA
    assert parameter.beta_lambda_identity and parameter.alpha_lambda_identity
    assert parameter.left_square_coefficients == parameter.right_square_coefficients
    assert parameter.exact_square_identity


def test_parameterized_riccati_radius_closes_with_positive_dissipation() -> None:
    ledger = ParameterizedRadiusLedger.model_validate(_radius_values(ENDPOINT_HORIZON).model_dump())
    assert ledger.polynomial_at_lower >= 0 > ledger.polynomial_at_radius
    assert ledger.radius < Fraction(1, b72.SHARP_NONLINEAR_CONSTANT * BETA)
    assert ledger.dissipation_coefficient > 0
    assert ledger.root_bracket_width < ledger.radius / 2**230
    assert ledger.regularized_uniform_bound and ledger.compactness_recovery


def test_gap_free_128_slab_schedule_extends_both_cutoff_charts() -> None:
    certificate = ParameterizedCoercivityCertificate.model_validate(
        _certificate_values().model_dump()
    )
    assert len(certificate.extension_slabs) == SLAB_COUNT
    assert certificate.extension_window[0] == b72.COMMON_WINDOW[1]
    assert certificate.common_window[1] == ENDPOINT_HORIZON
    assert all(slab.all_32_corners_positive for slab in certificate.schedule.slabs)
    assert all(slab.all_required_gates_positive for slab in certificate.schedule.slabs)
    assert all(value > 0 for slab in certificate.boundary.endpoint for value in slab.margins)


def test_next_grid_point_fails_only_the_positive_dissipation_radius_cap() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.first_rejected_horizon == ENDPOINT_HORIZON + GRID_STEP
    assert boundary.vertex_polynomial_negative and boundary.cap_polynomial > 0
    assert boundary.failure_kind == "positive_dissipation_radius_cap"
    assert not boundary.diagnostics_evaluated_at_rejected_point
    assert boundary.grid_maximal_only and not boundary.parameter_optimal_claimed
    assert not boundary.continuum_optimal_claimed and not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_parameter_schedule_boundary_and_scope_forgeries() -> None:
    certificate = _certificate_values()
    parameter_forgery = certificate.parameter.model_dump()
    parameter_forgery["exact_square_identity"] = False
    with pytest.raises(ValidationError, match="coercivity ledger changed"):
        CoercivityParameterLedger.model_validate(parameter_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="schedule changed"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["parameter_optimal_claimed"] = True
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="theorem certificate changed"):
        ParameterizedCoercivityCertificate.model_validate(certificate_forgery)


def test_proof_records_parameterized_coercivity_theorem_and_exact_scope() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "lambda=100/61",
        "beta=61/200",
        "alpha=13,721/12,200",
        "(x^2-(lambda^2-1))^2/(4lambda^2)",
        "p_(H,beta)(R)=F(H)-[1-I_mu(H)]R+C_N^* alpha H R^2",
        "1.2278119742045931e-5",
        "positive-dissipation radius cap",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b72_transitive_source_certificate() -> None:
    source = b72._certificate_values()
    assert source.common_window == b72.COMMON_WINDOW
    assert source.source_locks.b71_proof_digest == b72.SOURCE_B71_PROOF_DIGEST
    assert source.source_locks.b71_test_digest == b72.SOURCE_B71_TEST_DIGEST
    b72.test_deferred_full_b71_transitive_source_certificate()
