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

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B71_PROOF_PATH = REPOSITORY_ROOT / "proofs/b71-quadratic-flux-two-cutoff-window.md"
SOURCE_B71_TEST_PATH = REPOSITORY_ROOT / "tests/test_b71_quadratic_flux_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b72-rational-shell-radius-window.md"
SOURCE_B71_PROOF_DIGEST: Digest = "1caad9af6057e55af6a34a85a09745afa2467c098d79bb789250fd2496f51c44"
SOURCE_B71_TEST_DIGEST: Digest = "96c8b53fb19fb26e4a48514a8c6cea6ab083a20cd5f62fa4216f59a902ee1a67"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
GRID_SCALE: PositiveInteger = 10**21
GRID_STEP: PositiveRational = Fraction(1, GRID_SCALE)
RADIUS_BISECTION_STEPS: PositiveInteger = 256
RATIONAL_LATTICE_CONSTANT: PositiveRational = Fraction(6_590_883, 4)
SHARP_NONLINEAR_CONSTANT: PositiveRational = Fraction(32_954_415, 8)
ENDPOINT_HORIZON: PositiveRational = Fraction(11_230_101_277_635_185, GRID_SCALE)
FIRST_REJECTED_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
EXTENSION_SLABS: tuple[Interval, ...] = ((b71.COMMON_WINDOW[1], ENDPOINT_HORIZON),)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (b71.COMMON_WINDOW[0], ENDPOINT_HORIZON)
ENDPOINT_DOMAIN: Interval = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)
EXPECTED_SHELL_LEDGER_DIGEST: Digest = (
    "d5c89576bc2e0182fab141acac10c6b9011ea2ffed1e65a5975a180e1b251e05"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "a0325cd2df2308efb6b4cb0eaa7be4e151aeace2896ddb3a00344929fad682b2"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "0bf079e35f4eed032ec3dfd95b22e14e3c32993a05fb930251de8ce9034162d3"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "7e0777f33918db20d38f7a6663280755b66bbea08474206ba6f02e2c2d066fba"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "49a44770aff56f1eec0dd02787bb67d40fad462f6989a775a32383b4487c6a07"
)
EXPECTED_ENDPOINT_RADIUS_DIGEST: Digest = (
    "cdb1e93f643fcdf089da65666ae4cd8cd6451a84f66cb3adb4ca2308863f955d"
)
EXPECTED_REJECTED_CAP_POLYNOMIAL_DIGEST: Digest = (
    "86c763577302210ecfcefcf1cac4a7d7a87e4edaf67913d6c07ef8446f5e5b7f"
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the adjacent radius-cap failure is not an opposite-sign diagnostic theorem",
    "no continuum-optimal endpoint or result beyond the frozen grid is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b71_proof_digest: Digest
    b71_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B71 source bytes changed")
        return self


class RationalShellLedger(_StrictModel):
    dilation: PositiveInteger
    shell_bound: PositiveRational
    old_integer_lattice_constant: PositiveInteger
    rational_lattice_constant: PositiveRational
    rational_square_excess: PositiveRational
    old_nonlinear_constant: PositiveRational
    sharp_nonlinear_constant: PositiveRational
    nonlinear_improvement: PositiveRational
    strict_shell_comparison: bool
    ledger_digest: Digest

    @model_validator(mode="after")
    def reconstructs_rational_shell_bound(self) -> Self:
        if self != _shell_values():
            raise ValueError("the rational lattice-shell ledger changed")
        return self


class SharpRadiusLedger(_StrictModel):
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
    def reconstructs_sharp_low_root(self) -> Self:
        if self != _radius_values(self.horizon):
            raise ValueError("the sharp rational-shell radius changed")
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
    def reconstructs_flux_transfer_at_sharp_radius(self) -> Self:
        if self != _flux_transfer(self.source_name, self.horizon):
            raise ValueError("the sharp-radius quadratic flux transfer changed")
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
            raise ValueError("the exact B72 slab changed")
        return self


class ScheduleLedger(_StrictModel):
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B72 schedule changed")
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
    continuum_optimal_claimed: Literal[False]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_grid_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B72 radius-cap boundary changed")
        return self


class RationalShellRadiusCertificate(_StrictModel):
    source_locks: SourceLocks
    shell: RationalShellLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_rational_shell_radius_window(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B72 theorem certificate changed")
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
    proof_digest = _sha256(SOURCE_B71_PROOF_PATH)
    test_digest = _sha256(SOURCE_B71_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B71_PROOF_DIGEST, SOURCE_B71_TEST_DIGEST):
        raise ValueError("the frozen B71 artifacts changed")
    return SourceLocks.model_construct(
        b71_proof_digest=proof_digest,
        b71_test_digest=test_digest,
    )


@cache
def _raw_shell_values() -> RationalShellLedger:
    source = diagnostics._tail_certificate()
    dilation = source.common_dilation
    shell_bound = 32 * dilation**3 + 12 * dilation**2 + Fraction(20 * dilation, 3) + 1
    square_excess = RATIONAL_LATTICE_CONSTANT**2 - shell_bound
    sharp_nonlinear = Fraction(5, 2) * RATIONAL_LATTICE_CONSTANT
    values = (
        shell_bound,
        Fraction(source.lattice_constant),
        RATIONAL_LATTICE_CONSTANT,
        square_excess,
        source.nonlinear_constant,
        sharp_nonlinear,
        source.nonlinear_constant - sharp_nonlinear,
    )
    if not (
        dilation == 4_394
        and shell_bound == Fraction(8_144_950_666_843, 3)
        and source.lattice_constant == 1_647_721
        and square_excess == Fraction(5_489_579, 48)
        and sharp_nonlinear == SHARP_NONLINEAR_CONSTANT
        and source.nonlinear_constant - sharp_nonlinear == Fraction(5, 8)
    ):
        raise ValueError("the exact rational shell comparison changed")
    return RationalShellLedger.model_construct(
        dilation=dilation,
        shell_bound=shell_bound,
        old_integer_lattice_constant=source.lattice_constant,
        rational_lattice_constant=RATIONAL_LATTICE_CONSTANT,
        rational_square_excess=square_excess,
        old_nonlinear_constant=source.nonlinear_constant,
        sharp_nonlinear_constant=sharp_nonlinear,
        nonlinear_improvement=source.nonlinear_constant - sharp_nonlinear,
        strict_shell_comparison=square_excess > 0,
        ledger_digest=_fractions_digest(values),
    )


@cache
def _shell_values() -> RationalShellLedger:
    ledger = _raw_shell_values()
    if ledger.ledger_digest != EXPECTED_SHELL_LEDGER_DIGEST:
        raise ValueError(f"the frozen rational shell fingerprint changed: {ledger.ledger_digest}")
    return ledger


def _radius_polynomial(horizon: PositiveRational, radius: NonnegativeRational) -> Rational:
    return (
        b70._forcing(horizon)
        - (1 - b70._integrated_mixing(horizon)) * radius
        + SHARP_NONLINEAR_CONSTANT * horizon * radius**2
    )


@cache
def _radius_values(horizon: PositiveRational) -> SharpRadiusLedger:
    integrated = b70._integrated_mixing(horizon)
    if integrated >= 1:
        raise ValueError("the integrated sharp mixing coefficient did not close")
    vertex = (1 - integrated) / (2 * SHARP_NONLINEAR_CONSTANT * horizon)
    if _radius_polynomial(horizon, vertex) >= 0:
        raise ValueError("the sharp low-branch Riccati polynomial has no negative interval")
    lower = Fraction()
    upper = vertex
    for _ in range(RADIUS_BISECTION_STEPS):
        midpoint = (lower + upper) / 2
        if _radius_polynomial(horizon, midpoint) < 0:
            upper = midpoint
        else:
            lower = midpoint
    radius_cap = Fraction(2, SHARP_NONLINEAR_CONSTANT)
    polynomial_at_lower = _radius_polynomial(horizon, lower)
    polynomial_at_radius = _radius_polynomial(horizon, upper)
    dissipation = 1 - SHARP_NONLINEAR_CONSTANT * upper / 2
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
        raise ValueError("the sharp low-root bracket or dissipation gate failed")
    return SharpRadiusLedger.model_construct(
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
        dilation**3 * (b62.EXPECTED_K_F_UPPER[index] + horizon * b66.K_F1_UPPERS[index]) * radius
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
        raise ValueError("the proposed B72 slab failed a sign-cone or diagnostic gate")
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
            "the frozen B72 schedule fingerprints changed: "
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
    radius_cap = Fraction(2, SHARP_NONLINEAR_CONSTANT)
    integrated = b70._integrated_mixing(FIRST_REJECTED_HORIZON)
    vertex = (1 - integrated) / (2 * SHARP_NONLINEAR_CONSTANT * FIRST_REJECTED_HORIZON)
    vertex_polynomial = _radius_polynomial(FIRST_REJECTED_HORIZON, vertex)
    cap_polynomial = _radius_polynomial(FIRST_REJECTED_HORIZON, radius_cap)
    if not (integrated < 1 and vertex_polynomial < 0 < cap_polynomial and radius_cap < vertex):
        raise ValueError("the adjacent rational-shell radius-cap classification changed")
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
        raise ValueError(f"the frozen B72 boundary fingerprints changed: {observed!r}")
    return ledger


@cache
def _certificate_values() -> RationalShellRadiusCertificate:
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B72 extension schedule is not gap-free")
    if b71.COMMON_WINDOW[1] != EXTENSION_WINDOW[0]:
        raise ValueError("the B71/B72 join changed")
    return RationalShellRadiusCertificate.model_construct(
        source_locks=_source_lock_values(),
        shell=_shell_values(),
        previous_window=b71.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b71_bytes_and_exact_rational_shell_sharpening() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    shell = RationalShellLedger.model_validate(_shell_values().model_dump())
    assert locks.b71_proof_digest == SOURCE_B71_PROOF_DIGEST
    assert locks.b71_test_digest == SOURCE_B71_TEST_DIGEST
    assert shell.rational_lattice_constant**2 > shell.shell_bound
    assert shell.rational_square_excess == Fraction(5_489_579, 48)
    assert shell.sharp_nonlinear_constant == SHARP_NONLINEAR_CONSTANT
    assert shell.nonlinear_improvement == Fraction(5, 8)


def test_sharp_integrated_riccati_radius_closes_with_positive_dissipation() -> None:
    ledger = SharpRadiusLedger.model_validate(_radius_values(ENDPOINT_HORIZON).model_dump())
    assert ledger.polynomial_at_lower >= 0 > ledger.polynomial_at_radius
    assert ledger.radius < Fraction(2, SHARP_NONLINEAR_CONSTANT)
    assert ledger.dissipation_coefficient > 0
    assert ledger.root_bracket_width < ledger.radius / 2**230
    assert ledger.regularized_uniform_bound and ledger.compactness_recovery


def test_gap_free_schedule_extends_both_cutoff_charts() -> None:
    certificate = RationalShellRadiusCertificate.model_validate(_certificate_values().model_dump())
    assert certificate.extension_window[0] == b71.COMMON_WINDOW[1]
    assert certificate.common_window[1] == ENDPOINT_HORIZON
    assert all(slab.all_32_corners_positive for slab in certificate.schedule.slabs)
    assert all(slab.all_required_gates_positive for slab in certificate.schedule.slabs)
    assert all(value > 0 for slab in certificate.boundary.endpoint for value in slab.margins)


def test_next_grid_point_fails_only_the_positive_dissipation_radius_cap() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.first_rejected_horizon == ENDPOINT_HORIZON + GRID_STEP
    assert boundary.vertex_polynomial_negative
    assert boundary.cap_polynomial > 0
    assert boundary.failure_kind == "positive_dissipation_radius_cap"
    assert not boundary.diagnostics_evaluated_at_rejected_point
    assert boundary.grid_maximal_only and not boundary.continuum_optimal_claimed
    assert not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_source_shell_schedule_and_boundary_forgeries() -> None:
    certificate = _certificate_values()
    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b71_proof_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B71"):
        SourceLocks.model_validate(source_forgery)

    shell_forgery = certificate.shell.model_dump()
    shell_forgery["old_integer_lattice_constant"] += 1
    with pytest.raises(ValidationError, match="shell ledger changed"):
        RationalShellLedger.model_validate(shell_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="schedule changed"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["opposite_sign_claimed"] = True
    with pytest.raises(ValidationError):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="theorem certificate changed"):
        RationalShellRadiusCertificate.model_validate(certificate_forgery)


def test_proof_records_rational_shell_radius_theorem_and_exact_scope() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "C_L^*=6,590,883/4",
        "(C_L^*)^2-S_L=5,489,579/48>0",
        "C_N^*=(5/2)C_L^*=32,954,415/8",
        "p_H^*(R)=F(H)-[1-I_mu(H)]R+C_N^* H R^2",
        "1.1230101277635185e-5",
        "positive-dissipation radius cap",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b71_transitive_source_certificate() -> None:
    source = b71._certificate_values()
    assert source.common_window == b71.COMMON_WINDOW
    assert source.source_locks.b70_proof_digest == b71.SOURCE_B70_PROOF_DIGEST
    assert source.source_locks.b70_test_digest == b71.SOURCE_B70_TEST_DIGEST
    b71.test_deferred_full_b70_transitive_source_certificate()
