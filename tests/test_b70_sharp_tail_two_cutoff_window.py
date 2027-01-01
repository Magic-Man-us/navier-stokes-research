from __future__ import annotations

import hashlib
import sys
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
import test_b69_mixed_hilbert_tail_two_cutoff_window as b69
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ChartName = Literal["high", "low"]
type GateName = Literal["X", "P", "T", "G", "H_gamma", "P2"]
type GateMargins = tuple[Rational, Rational, Rational, Rational, Rational, Rational]
type MomentRow = tuple[
    NonnegativeRational,
    NonnegativeRational,
    NonnegativeRational,
    NonnegativeRational,
    NonnegativeRational,
]
type MomentTable = tuple[MomentRow, MomentRow, MomentRow, MomentRow, MomentRow]
type CoefficientRow = tuple[
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
    PositiveRational,
]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B69_PROOF_PATH = REPOSITORY_ROOT / "proofs/b69-mixed-hilbert-tail-two-cutoff-window.md"
SOURCE_B69_TEST_PATH = REPOSITORY_ROOT / "tests/test_b69_mixed_hilbert_tail_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b70-sharp-tail-two-cutoff-window.md"
SOURCE_B69_PROOF_DIGEST: Digest = "af7136b879d71147bdf06ef692c42fb6629902243a9b8203f494871f73fa7107"
SOURCE_B69_TEST_DIGEST: Digest = "c736e247a83de503b7f4ffe179d53294fac5bd72e37a837e1d092304e821bfed"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
GATE_NAMES: tuple[GateName, GateName, GateName, GateName, GateName, GateName] = (
    "X",
    "P",
    "T",
    "G",
    "H_gamma",
    "P2",
)
RADIUS_BISECTION_STEPS: PositiveInteger = 256
GRID_STEP: PositiveRational = Fraction(1, 10**21)
EXTENSION_SLABS: tuple[Interval, ...] = (
    (Fraction(2_983_705_141_106_229, 5 * 10**20), Fraction(2_001_001_501, 25 * 10**13)),
    (Fraction(2_001_001_501, 25 * 10**13), Fraction(4_166_933_447, 5 * 10**14)),
    (Fraction(4_166_933_447, 5 * 10**14), Fraction(8_380_205_911, 10**15)),
    (Fraction(8_380_205_911, 10**15), Fraction(8_386_586_813, 10**15)),
    (Fraction(8_386_586_813, 10**15), Fraction(8_387_463_051, 10**15)),
    (Fraction(8_387_463_051, 10**15), Fraction(2_096_895_833, 25 * 10**13)),
    (Fraction(2_096_895_833, 25 * 10**13), Fraction(4_193_799_921, 5 * 10**14)),
    (Fraction(4_193_799_921, 5 * 10**14), Fraction(2_096_900_527, 25 * 10**13)),
    (Fraction(2_096_900_527, 25 * 10**13), Fraction(8_387_602_419, 10**15)),
    (Fraction(8_387_602_419, 10**15), Fraction(4_193_801_231, 5 * 10**14)),
    (Fraction(4_193_801_231, 5 * 10**14), Fraction(2_096_900_617, 25 * 10**13)),
    (Fraction(2_096_900_617, 25 * 10**13), Fraction(8_387_602_469, 10**15)),
    (Fraction(8_387_602_469, 10**15), Fraction(8_387_602_469_331_521, 10**21)),
    (
        Fraction(8_387_602_469_331_521, 10**21),
        Fraction(4_193_801_234_688_513, 5 * 10**20),
    ),
    (
        Fraction(4_193_801_234_688_513, 5 * 10**20),
        Fraction(1_048_450_308_672_909, 125 * 10**18),
    ),
    (
        Fraction(1_048_450_308_672_909, 125 * 10**18),
        Fraction(8_387_602_469_384_129, 10**21),
    ),
    (Fraction(8_387_602_469_384_129, 10**21), Fraction(8_387_602_469_384_247, 10**21)),
    (Fraction(8_387_602_469_384_247, 10**21), Fraction(8_387_602_469_384_263, 10**21)),
    (
        Fraction(8_387_602_469_384_263, 10**21),
        Fraction(1_677_520_493_876_853, 2 * 10**20),
    ),
    (
        Fraction(1_677_520_493_876_853, 2 * 10**20),
        Fraction(4_193_801_234_692_133, 5 * 10**20),
    ),
)
EXTENSION_WINDOW: Interval = (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1])
COMMON_WINDOW: Interval = (b69.COMMON_WINDOW[0], EXTENSION_WINDOW[1])
ENDPOINT_DOMAIN: Interval = (EXTENSION_WINDOW[1], EXTENSION_WINDOW[1])
FIRST_REJECTED_HORIZON: PositiveRational = EXTENSION_WINDOW[1] + GRID_STEP
FIRST_REJECTED_DOMAIN: Interval = (FIRST_REJECTED_HORIZON, FIRST_REJECTED_HORIZON)
EXPECTED_LOWER_MOMENTS_DIGEST: Digest = (
    "9db0fd7388754f256bfc62e92c79f2aa1d4ff198aae9e979ff5d42b3ba5695c9"
)
EXPECTED_KAPPA_DIGEST: Digest = "2d60476752a2ceeb63fa9bafa47dd9d1de166535f27eae51d6107517236b06c5"
EXPECTED_RESIDUAL_DIGEST: Digest = (
    "a88f123dfaee300e555955ed2fc1d5ddca51fd8e6048a6179eb80dd2642f0432"
)
EXPECTED_RADIUS_LEDGER_DIGEST: Digest = (
    "3908d6ae5aaaf980e260d36852ca6575e8544880fd54d965d24e8927c20dfd54"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "10e18e980cf80d0a854208ff13c42b4e605332fb342fe29df966d1e8a15db793"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "3384d73bf31c5bffdfecce41ca79bcff146748f2a56fc0d1a5fd8718362de3c1"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "33f956e969ad6c2f497e55052f3e5d9f9898b043eab5ae400239469ba4ba00dd"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "a2a58f2f4703ac3f7b827427809348d910a7461e7ee937c6eeb7d701df248333"
)
EXPECTED_REJECTED_MARGIN_DIGEST: Digest = (
    "8f4e58a35998feaf2ae1b4001a9a13fa2fadd930168826eed66d5c0ffbe82e08"
)
EXPECTED_REJECTED_CORNER_DIGEST: Digest = (
    "d3da0c866e11875465d8f996daf073ef5cf6d61132226c991746e36db5313df4"
)
EXPECTED_ENDPOINT_RADIUS_DIGEST: Digest = (
    "4d510b3243486d31dee8ce9a62e7187cdb63659374bdf95266f3ac9ccd98a477"
)
EXPECTED_TERMINAL_RADIUS_DIGEST: Digest = (
    "b2b9fa60f0783320c192509386b09baf6bea59a874263a53a4a8149bbbf34125"
)
NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the rejected high H_gamma enclosure is not an opposite-sign theorem",
    "no continuum-optimal endpoint or result beyond the frozen grid is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b69_proof_digest: Digest
    b69_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_sources(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B69 source bytes changed")
        return self


class SharpCoefficientLedger(_StrictModel):
    common_dilation: PositiveInteger
    round_scale: PositiveInteger
    support_counts: tuple[PositiveInteger, ...]
    lower_moments: MomentTable
    kappa: CoefficientRow
    residual_moments: CoefficientRow
    lower_moments_digest: Digest
    kappa_digest: Digest
    residual_digest: Digest
    normalized_q_inverse_dilation: PositiveRational
    ordered_residual_factor: Literal[1]
    zero_mode_projector_convention: Literal["contractive_identity"]

    @model_validator(mode="after")
    def reconstructs_sharp_coefficients(self) -> Self:
        if self != _sharp_coefficient_values():
            raise ValueError("the rounding-corrected sharp coefficient ledger changed")
        return self


class RadiusLedger(_StrictModel):
    horizon: PositiveRational
    integrated_mixing: PositiveRational
    forcing: PositiveRational
    root_lower: PositiveRational
    radius: PositiveRational
    root_bracket_width: PositiveRational
    polynomial_at_lower: NonnegativeRational
    polynomial_at_radius: NegativeRational
    radius_cap: PositiveRational
    dissipation_coefficient: PositiveRational
    radius_digest: Digest
    regularized_uniform_bound: Literal[True]
    compactness_recovery: Literal[True]

    @model_validator(mode="after")
    def reconstructs_low_branch_radius(self) -> Self:
        if self != _radius_values(self.horizon):
            raise ValueError("the exact low-branch Riccati radius changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    radius: RadiusLedger
    primitives: PrimitiveIntervals
    margins: GateMargins
    margin_digest: Digest
    corner_digest: Digest
    all_required_gates_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact accepted B70 slab changed")
        return self


class ScheduleLedger(_StrictModel):
    slabs: tuple[SlabLedger, ...]
    radius_ledger_digest: Digest
    margin_digest: Digest
    corner_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the frozen B70 schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint: tuple[SlabLedger, SlabLedger]
    first_rejected_horizon: PositiveRational
    rejected_margins: tuple[GateMargins, GateMargins]
    rejected_margin_digest: Digest
    rejected_corner_digest: Digest
    failed_enclosures: tuple[tuple[ChartName, GateName], ...]
    retained_positive_enclosures: tuple[tuple[ChartName, GateName], ...]
    grid_step: PositiveRational
    grid_maximal_only: Literal[True]
    opposite_sign_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_grid_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B70 grid boundary changed")
        return self


class SharpTailTwoCutoffCertificate(_StrictModel):
    source_locks: SourceLocks
    coefficients: SharpCoefficientLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_sharp_tail_window(self) -> Self:
        if self != _local_certificate_values():
            raise ValueError("the exact B70 theorem certificate changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _fractions_digest(values: tuple[Rational, ...]) -> Digest:
    payload = "".join(f"{value.numerator}/{value.denominator}\n" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


@cache
def _source_lock_values() -> SourceLocks:
    proof_digest = _sha256(SOURCE_B69_PROOF_PATH)
    test_digest = _sha256(SOURCE_B69_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B69_PROOF_DIGEST, SOURCE_B69_TEST_DIGEST):
        raise ValueError("the sealed B69 source bytes changed")
    return SourceLocks.model_construct(
        b69_proof_digest=proof_digest,
        b69_test_digest=test_digest,
    )


@cache
def _sharp_coefficient_values() -> SharpCoefficientLedger:
    source = diagnostics._tail_certificate()
    supports = source.support_counts
    moments = source.wiener
    lower = cast(
        MomentTable,
        tuple(
            tuple(
                max(
                    Fraction(),
                    moments[weight][degree] - Fraction(supports[degree], source.round_scale),
                )
                for degree in range(5)
            )
            for weight in range(5)
        ),
    )
    kappa = cast(
        CoefficientRow,
        tuple(
            2 * moments[3][degree]
            - Fraction(11, 2) * lower[2][degree]
            + 9 * moments[1][degree]
            - Fraction(11, 2) * lower[0][degree]
            for degree in range(5)
        ),
    )
    residual: list[PositiveRational] = []
    for degree in range(4, 9):
        value = moments[4][4] if degree == 4 else Fraction()
        value += sum(
            (
                moments[2][left] * moments[3][degree - left]
                for left in range(5)
                if 0 <= degree - left < 5
            ),
            start=Fraction(),
        )
        residual.append(value)
    residual_moments = cast(CoefficientRow, tuple(residual))
    flattened_lower = cast(tuple[Rational, ...], tuple(value for row in lower for value in row))
    ledger = SharpCoefficientLedger.model_construct(
        common_dilation=source.common_dilation,
        round_scale=source.round_scale,
        support_counts=supports,
        lower_moments=lower,
        kappa=kappa,
        residual_moments=residual_moments,
        lower_moments_digest=_fractions_digest(flattened_lower),
        kappa_digest=_fractions_digest(kappa),
        residual_digest=_fractions_digest(residual_moments),
        normalized_q_inverse_dilation=Fraction(1, source.common_dilation),
        ordered_residual_factor=1,
        zero_mode_projector_convention="contractive_identity",
    )
    if (
        ledger.lower_moments_digest,
        ledger.kappa_digest,
        ledger.residual_digest,
    ) != (
        EXPECTED_LOWER_MOMENTS_DIGEST,
        EXPECTED_KAPPA_DIGEST,
        EXPECTED_RESIDUAL_DIGEST,
    ):
        raise ValueError("the frozen sharp-coefficient fingerprints changed")
    if not all(value > 0 for value in (*kappa, *residual_moments)):
        raise ValueError("the sharp coefficient ledger stopped being positive")
    return ledger


def _integrated_mixing(horizon: PositiveRational) -> PositiveRational:
    return sum(
        (
            coefficient * horizon ** (degree + 1) / (degree + 1)
            for degree, coefficient in enumerate(_sharp_coefficient_values().kappa)
        ),
        start=Fraction(),
    )


def _forcing(horizon: PositiveRational) -> PositiveRational:
    return sum(
        (
            coefficient * horizon ** (degree + 1) / (degree + 1)
            for degree, coefficient in enumerate(
                _sharp_coefficient_values().residual_moments,
                start=4,
            )
        ),
        start=Fraction(),
    )


def _radius_polynomial(horizon: PositiveRational, radius: NonnegativeRational) -> Rational:
    nonlinear = diagnostics._tail_certificate().nonlinear_constant
    return (
        _forcing(horizon)
        - (1 - _integrated_mixing(horizon)) * radius
        + nonlinear * horizon * radius**2
    )


@cache
def _radius_values(horizon: PositiveRational) -> RadiusLedger:
    source = diagnostics._tail_certificate()
    integrated = _integrated_mixing(horizon)
    if integrated >= 1:
        raise ValueError("the integrated sharp mixing coefficient did not close")
    vertex = (1 - integrated) / (2 * source.nonlinear_constant * horizon)
    if _radius_polynomial(horizon, vertex) >= 0:
        raise ValueError("the low-branch Riccati polynomial has no negative interval")
    lower = Fraction()
    upper = vertex
    for _ in range(RADIUS_BISECTION_STEPS):
        midpoint = (lower + upper) / 2
        if _radius_polynomial(horizon, midpoint) < 0:
            upper = midpoint
        else:
            lower = midpoint
    polynomial_at_lower = _radius_polynomial(horizon, lower)
    polynomial_at_radius = _radius_polynomial(horizon, upper)
    radius_cap = Fraction(2, source.nonlinear_constant)
    dissipation = 1 - source.nonlinear_constant * upper / 2
    values = (
        horizon,
        integrated,
        _forcing(horizon),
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
        raise ValueError("the explicit low-root bracket or dissipation gate failed")
    return RadiusLedger.model_construct(
        horizon=horizon,
        integrated_mixing=integrated,
        forcing=_forcing(horizon),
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


def _high_remainders(horizon: PositiveRational) -> ErrorQuintet:
    previous = b59._high_remainders(horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        b69._center_high(horizon).total_stretching_high,
        previous[4],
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
    q_gt3_plain = b68._q_gt3_plain(horizon)
    stretching = linear_stretching + dilation**6 * (
        Fraction(1, 2) * q_gt3_plain * radius
        + Fraction(1, 2) * center * radius**2
        + source.lattice_constant * radius**3
    )
    chart_index = CHART_NAMES.index(name)
    center_terms = tuple(moments[degree] * horizon**degree for degree in range(1, 5))
    center_tail = sum(center_terms, start=Fraction())
    center_tail_ge2 = sum(center_terms[1:], start=Fraction())
    flux_remainder = (
        6 * moments[0] * center_tail_ge2 * radius
        + 3 * center_tail**2 * radius
        + 3 * (moments[0] + center_tail) * radius**2
        + radius**3
    )
    flux = (
        dilation**3
        * (b62.EXPECTED_K_F_UPPER[chart_index] + horizon * b66.K_F1_UPPERS[chart_index])
        * radius
        + dilation**4 * source.lattice_constant * flux_remainder
    )
    return (*generic, stretching, flux)


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = _high_remainders(domain[1])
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


def _gate_margins(name: ChartName, domain: Interval) -> GateMargins:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, _ = b59._diagnostic_intervals(primitives)
    if primitives[3][0] <= 0:
        h_gamma = Fraction(-1)
    else:
        h_gamma = min(b65._corner_values(primitives))
    return (
        primitives[1][0],
        primitives[2][0],
        primitives[3][0],
        signal[0],
        h_gamma,
        b59._p2_interval(primitives, source.cutoff)[0],
    )


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    primitives = _primitive_intervals(name, domain)
    margins = _gate_margins(name, domain)
    if not all(value > 0 for value in margins):
        raise ValueError("the proposed B70 slab has a failed required enclosure")
    corners = b65._corner_values(primitives)
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        radius=_radius_values(domain[1]),
        primitives=primitives,
        margins=margins,
        margin_digest=_fractions_digest(margins),
        corner_digest=_fractions_digest(corners),
        all_required_gates_positive=True,
    )


def _schedule_margin_values(slabs: tuple[SlabLedger, ...]) -> tuple[Rational, ...]:
    return tuple(value for slab in slabs for value in slab.margins)


def _schedule_corner_values(slabs: tuple[SlabLedger, ...]) -> tuple[Rational, ...]:
    return tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))


@cache
def _schedule_values() -> ScheduleLedger:
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    radii = tuple(
        value
        for domain in EXTENSION_SLABS
        for value in (
            _radius_values(domain[1]).horizon,
            _radius_values(domain[1]).integrated_mixing,
            _radius_values(domain[1]).forcing,
            _radius_values(domain[1]).radius,
            _radius_values(domain[1]).polynomial_at_radius,
            _radius_values(domain[1]).dissipation_coefficient,
        )
    )
    ledger = ScheduleLedger.model_construct(
        slabs=slabs,
        radius_ledger_digest=_fractions_digest(radii),
        margin_digest=_fractions_digest(_schedule_margin_values(slabs)),
        corner_digest=_fractions_digest(_schedule_corner_values(slabs)),
    )
    if (
        ledger.radius_ledger_digest,
        ledger.margin_digest,
        ledger.corner_digest,
    ) != (
        EXPECTED_RADIUS_LEDGER_DIGEST,
        EXPECTED_SCHEDULE_MARGIN_DIGEST,
        EXPECTED_SCHEDULE_CORNER_DIGEST,
    ):
        raise ValueError("the frozen B70 schedule fingerprints changed")
    return ledger


@cache
def _boundary_values() -> BoundaryLedger:
    endpoint = cast(
        tuple[SlabLedger, SlabLedger],
        tuple(_slab_values(name, ENDPOINT_DOMAIN) for name in CHART_NAMES),
    )
    rejected_margins = cast(
        tuple[GateMargins, GateMargins],
        tuple(_gate_margins(name, FIRST_REJECTED_DOMAIN) for name in CHART_NAMES),
    )
    rejected_primitives = tuple(
        _primitive_intervals(name, FIRST_REJECTED_DOMAIN) for name in CHART_NAMES
    )
    failed = tuple(
        (name, gate)
        for name, margins in zip(CHART_NAMES, rejected_margins, strict=True)
        for gate, value in zip(GATE_NAMES, margins, strict=True)
        if value <= 0
    )
    retained = tuple(
        (name, gate)
        for name, margins in zip(CHART_NAMES, rejected_margins, strict=True)
        for gate, value in zip(GATE_NAMES, margins, strict=True)
        if value > 0
    )
    endpoint_margins = tuple(value for slab in endpoint for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in endpoint for value in b65._corner_values(slab.primitives)
    )
    rejected_flat = tuple(value for margins in rejected_margins for value in margins)
    rejected_corners = tuple(
        value for primitives in rejected_primitives for value in b65._corner_values(primitives)
    )
    endpoint_radius = _radius_values(EXTENSION_WINDOW[1])
    endpoint_radius_values = (
        endpoint_radius.horizon,
        endpoint_radius.integrated_mixing,
        endpoint_radius.forcing,
        endpoint_radius.radius,
        endpoint_radius.polynomial_at_radius,
        endpoint_radius.dissipation_coefficient,
    )
    if (
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
        _fractions_digest(rejected_flat),
        _fractions_digest(rejected_corners),
        _fractions_digest(endpoint_radius_values),
        endpoint_radius.radius_digest,
    ) != (
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
        EXPECTED_REJECTED_MARGIN_DIGEST,
        EXPECTED_REJECTED_CORNER_DIGEST,
        EXPECTED_ENDPOINT_RADIUS_DIGEST,
        EXPECTED_TERMINAL_RADIUS_DIGEST,
    ):
        raise ValueError("the frozen B70 endpoint fingerprints changed")
    if failed != (("high", "H_gamma"),) or len(retained) != 11:
        raise ValueError("the first rejected B70 enclosure classification changed")
    return BoundaryLedger.model_construct(
        endpoint=endpoint,
        first_rejected_horizon=FIRST_REJECTED_HORIZON,
        rejected_margins=rejected_margins,
        rejected_margin_digest=_fractions_digest(rejected_flat),
        rejected_corner_digest=_fractions_digest(rejected_corners),
        failed_enclosures=failed,
        retained_positive_enclosures=retained,
        grid_step=GRID_STEP,
        grid_maximal_only=True,
        opposite_sign_claimed=False,
    )


@cache
def _local_certificate_values() -> SharpTailTwoCutoffCertificate:
    if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B70 extension schedule is not gap-free")
    if b69.COMMON_WINDOW[1] != EXTENSION_WINDOW[0]:
        raise ValueError("the B69/B70 join changed")
    return SharpTailTwoCutoffCertificate.model_construct(
        source_locks=_source_lock_values(),
        coefficients=_sharp_coefficient_values(),
        previous_window=b69.COMMON_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b69_bytes_and_sharp_rounding_corrected_coefficients() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    coefficients = SharpCoefficientLedger.model_validate(_sharp_coefficient_values().model_dump())
    source = diagnostics._tail_certificate()
    assert locks.b69_proof_digest == SOURCE_B69_PROOF_DIGEST
    assert locks.b69_test_digest == SOURCE_B69_TEST_DIGEST
    assert coefficients.normalized_q_inverse_dilation == Fraction(1, source.common_dilation)
    assert coefficients.ordered_residual_factor == 1
    assert coefficients.zero_mode_projector_convention == "contractive_identity"
    assert all(
        lower
        == max(
            Fraction(),
            source.wiener[weight][degree]
            - Fraction(source.support_counts[degree], source.round_scale),
        )
        for weight, row in enumerate(coefficients.lower_moments)
        for degree, lower in enumerate(row)
    )


def test_exact_integrated_riccati_radius_closes_with_positive_dissipation() -> None:
    for horizon in (EXTENSION_SLABS[0][1], EXTENSION_WINDOW[1]):
        ledger = RadiusLedger.model_validate(_radius_values(horizon).model_dump())
        assert ledger.integrated_mixing == _integrated_mixing(horizon)
        assert ledger.polynomial_at_lower >= 0 > ledger.polynomial_at_radius
        assert ledger.radius < Fraction(2, diagnostics._tail_certificate().nonlinear_constant)
        assert ledger.dissipation_coefficient > 0
        assert ledger.root_bracket_width < ledger.radius / 2**230
        assert ledger.regularized_uniform_bound and ledger.compactness_recovery


def test_gap_free_schedule_certifies_both_cutoffs_and_terminal_point() -> None:
    certificate = SharpTailTwoCutoffCertificate.model_validate(
        _local_certificate_values().model_dump()
    )
    assert len(certificate.extension_slabs) == 20
    assert certificate.extension_window[0] == b69.COMMON_WINDOW[1]
    assert certificate.common_window[1] == Fraction(4_193_801_234_692_133, 5 * 10**20)
    assert all(slab.all_required_gates_positive for slab in certificate.schedule.slabs)
    assert all(value > 0 for slab in certificate.boundary.endpoint for value in slab.margins)


def test_next_grid_point_fails_only_the_high_h_gamma_enclosure() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.first_rejected_horizon == EXTENSION_WINDOW[1] + GRID_STEP
    assert boundary.failed_enclosures == (("high", "H_gamma"),)
    assert len(boundary.retained_positive_enclosures) == 11
    assert boundary.rejected_margins[0][4] < 0
    assert all(value > 0 for index, value in enumerate(boundary.rejected_margins[0]) if index != 4)
    assert all(value > 0 for value in boundary.rejected_margins[1])
    assert not boundary.opposite_sign_claimed


def test_fail_closed_models_reject_source_coefficient_schedule_and_boundary_forgeries() -> None:
    certificate = _local_certificate_values()
    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b69_proof_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B69"):
        SourceLocks.model_validate(source_forgery)

    coefficient_forgery = certificate.coefficients.model_dump()
    coefficient_forgery["ordered_residual_factor"] = 3
    with pytest.raises(ValidationError):
        SharpCoefficientLedger.model_validate(coefficient_forgery)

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
        SharpTailTwoCutoffCertificate.model_validate(certificate_forgery)


def test_proof_records_sharp_tail_theorem_and_exact_scope() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "Q(a,b)=L_c^-1 P(a cross curl b)",
        "L_(j,n)=max{0,M_(j,n)-S_n/10^40}",
        "kappa_n=2M_(3,n)-(11/2)L_(2,n)+9M_(1,n)-(11/2)L_(0,n)",
        "rho_d=1_(d=4)M_(4,4)+sum_(i+j=d)M_(2,i)M_(3,j)",
        "p_H(R)=F(H)-[1-I_mu(H)]R+C_N H R^2",
        "R<2/C_N",
        "Y_epsilon",
        "compactness",
        "8.387602469384266e-6",
        "high-cutoff H_gamma lower enclosure",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    assert all(fragment in text for fragment in required)


def test_deferred_full_b69_transitive_source_certificate() -> None:
    source = b69._certificate()
    assert source.common_window == b69.COMMON_WINDOW
    assert source.source_locks.b68_proof_digest == b69.SOURCE_B68_PROOF_DIGEST
    assert source.source_locks.b68_test_digest == b69.SOURCE_B68_TEST_DIGEST
