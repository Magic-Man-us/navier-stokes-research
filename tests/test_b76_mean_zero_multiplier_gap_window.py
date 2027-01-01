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
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b67_cubic_stretching_two_cutoff_window as b67
import test_b70_sharp_tail_two_cutoff_window as b70
import test_b74_joint_gram_parameter_window as b74
import test_b75_local_tube_window as b75
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NegativeRational = Annotated[Fraction, Field(lt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Interval = tuple[Rational, Rational]
type ChartName = b75.ChartName
type PrimitiveIntervals = b75.PrimitiveIntervals
type ErrorQuintet = b75.ErrorQuintet
type GateMargins = b75.GateMargins

sys.set_int_max_str_digits(0)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b76-mean-zero-multiplier-gap-window.md"
SOURCE_B75_PROOF_PATH = REPOSITORY_ROOT / "proofs/b75-local-tube-window.md"
SOURCE_B75_TEST_PATH = REPOSITORY_ROOT / "tests/test_b75_local_tube_window.py"

SOURCE_B75_PROOF_DIGEST: Digest = "8b486b7055c72a066a5d8529bf9c68219e7806bc77e39b53736359ce72b194de"
SOURCE_B75_TEST_DIGEST: Digest = "0f03e1fd4fb88f7e71df2102c46a5d6860b2a31bc5b6115d92c30a2c2298997b"

GRID_SCALE: PositiveInteger = 10**21
GRID_STEP: PositiveRational = Fraction(1, GRID_SCALE)
MULTIPLIER_DENOMINATOR: PositiveInteger = 77_264_100
MULTIPLIER: PositiveRational = Fraction(MULTIPLIER_DENOMINATOR - 1, MULTIPLIER_DENOMINATOR)
ENDPOINT_HORIZON: PositiveRational = Fraction(12_281_092_071_034_950, GRID_SCALE)
ADJACENT_HORIZON: PositiveRational = ENDPOINT_HORIZON + GRID_STEP
NEXT_HORIZON: PositiveRational = ADJACENT_HORIZON + GRID_STEP
CHART_NAMES: tuple[ChartName, ChartName] = b75.CHART_NAMES
PREVIOUS_WINDOW: Interval = (b74.COMMON_WINDOW[0], b75.ENDPOINT_HORIZON)

EXTENSION_SLABS: tuple[Interval, ...] = (
    (Fraction(12_281_092_031_359_765, GRID_SCALE), Fraction(12_281_092_063_099_913, GRID_SCALE)),
    (Fraction(12_281_092_063_099_913, GRID_SCALE), Fraction(12_281_092_069_447_943, GRID_SCALE)),
    (Fraction(12_281_092_069_447_943, GRID_SCALE), Fraction(12_281_092_070_717_549, GRID_SCALE)),
    (Fraction(12_281_092_070_717_549, GRID_SCALE), Fraction(12_281_092_070_971_470, GRID_SCALE)),
    (Fraction(12_281_092_070_971_470, GRID_SCALE), Fraction(12_281_092_071_022_254, GRID_SCALE)),
    (Fraction(12_281_092_071_022_254, GRID_SCALE), Fraction(12_281_092_071_032_411, GRID_SCALE)),
    (Fraction(12_281_092_071_032_411, GRID_SCALE), Fraction(12_281_092_071_034_443, GRID_SCALE)),
    (Fraction(12_281_092_071_034_443, GRID_SCALE), Fraction(12_281_092_071_034_849, GRID_SCALE)),
    (Fraction(12_281_092_071_034_849, GRID_SCALE), Fraction(12_281_092_071_034_930, GRID_SCALE)),
    (Fraction(12_281_092_071_034_930, GRID_SCALE), Fraction(12_281_092_071_034_946, GRID_SCALE)),
    (Fraction(12_281_092_071_034_946, GRID_SCALE), ENDPOINT_HORIZON),
)

EXPECTED_TERMINAL_RADIUS_DIGEST: Digest = (
    "345b506f97226c9123bd965387777d5191a9030bf9bec8576e2249b0c353337a"
)
EXPECTED_ROW_DIGEST: Digest = "7a61e28a7ffb4d5a5bf1be50c2fd96dedf91e05f69b44b86bcba4b5cd40e216c"
EXPECTED_ROW_MARGIN_DIGEST: Digest = (
    "4f27372300f791b66df1675a1e2ae047fc3f1fbf6a71a40d243c652ecc020465"
)
EXPECTED_SLOPE_MARGIN_DIGEST: Digest = (
    "0083be7a8cdb8760499653c7604a4f0306f9268a56cdce398dee020f765f48e1"
)
EXPECTED_PARAMETER_DIGEST: Digest = (
    "9602400592e24251e614ae8b9f623bffa77c2c9f94b22fcfbe0d35e2c86c93ed"
)
EXPECTED_SCHEDULE_MARGIN_DIGEST: Digest = (
    "8b3e69a022d7ee4baa2af265ca2e1bd69e3a3f585683135b9d5ca68e5ed40992"
)
EXPECTED_SCHEDULE_CORNER_DIGEST: Digest = (
    "2a88045d310702ad55852d5d2b8d2092fa12452b56693ff1c3f792ebcbc9bc60"
)
EXPECTED_ENDPOINT_MARGIN_DIGEST: Digest = (
    "60c2afb51d53ee53ed4682e4fa568e82691e5adf72bc8caf0be58b47edec8acc"
)
EXPECTED_ENDPOINT_CORNER_DIGEST: Digest = (
    "944a6f53ca86ff4bde574b27fc6813484c5d182b2bc199a1bc83cfa57af256e6"
)
EXPECTED_ADJACENT_RADIUS_DIGEST: Digest = (
    "49fdd747c90a0cf83a4f98b7eb3ca763585baed31c71bbeea9774117af2e842f"
)
EXPECTED_ADJACENT_ROW_DIGEST: Digest = (
    "e916dc951c083680307a9769064b5cf8b2a985171bf36a3c94aa85f612d01617"
)
EXPECTED_ADJACENT_SLAB_T_DIGEST: Digest = (
    "214d74c8a704be09b9fa22a6f8c037e10bc2da356f698c32745302789c33ccee"
)
EXPECTED_ADJACENT_POINT_T_DIGEST: Digest = (
    "d80f841e921876d0353b95490e3c5747cb329612d8e15816da61ba71af6f8be0"
)
EXPECTED_NEXT_POINT_T_DIGEST: Digest = (
    "b661cc022ed1401d386f699d88e7cac16a515110bfddef382a619b235f7cab9c"
)
EXPECTED_OLD_HIGH_DIGEST: Digest = (
    "79dc5ece5fd8b76a4038c60a85f70d5c114fe4c006eb2e2da731b64f90dd90bf"
)
EXPECTED_NEW_HIGH_DIGEST: Digest = (
    "feb1a1c8bb93ad6c6de8b6fd2277e3d232a4bff3e6e659c8fc7731f57e2e9ab0"
)
EXPECTED_HIGH_IMPROVEMENT_DIGEST: Digest = (
    "8325b77913ce32d8a4a904b3b085d2f91f0330bf183daea0550ac6b0eb235919"
)
EXPECTED_OLD_HIGH_ROW_DIGEST: Digest = (
    "1f20d530596faa0167f82f1504a48378b10b9b7401a56e885368212ba95e1ffa"
)
EXPECTED_NEW_HIGH_ROW_DIGEST: Digest = (
    "905fdcdf68c055c35bfb5923f70434ec9e7e65258c7a717bbd7930ce9045660c"
)
EXPECTED_TRANSFER_DIGESTS: tuple[Digest, Digest] = (
    "24f49d62b012b9ca9ca6abdc22e5fc69582cf25def6856d6e7917aeb304b819b",
    "08a2514d17e0fc31e74549d16759ba87cd4fbac80ddbd93dfdcb695d068e64ad",
)

NONCLAIMS: tuple[ScopeStatement, ...] = (
    "the multiplier gap is specialized to the sealed mean-zero finite center",
    "the B75 transfer enclosure is unchanged",
    "the adjacent slab and point statements assess only the T lower enclosure",
    "no opposite-sign or continuum-optimal endpoint theorem is claimed",
    "no crossing, recurrence, open-ball, or P1 conclusion is proved",
    "no arbitrary-data continuation or blowup exclusion is proved",
    "no global regularity theorem is claimed",
    "no Clay Millennium problem solution is claimed",
)


class _StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class SourceLocks(_StrictModel):
    b75_proof_digest: Digest
    b75_test_digest: Digest

    @model_validator(mode="after")
    def matches_sealed_b75(self) -> Self:
        if self != _source_lock_values():
            raise ValueError("the sealed B75 proof or executable bytes changed")
        return self


class MultiplierGapLedger(_StrictModel):
    common_dilation: PositiveInteger
    first_term_ceiling: PositiveRational
    auxiliary_quadratic_discriminant: Literal[-8]
    auxiliary_quadratic_vertex: PositiveRational
    auxiliary_quadratic_minimum: PositiveRational
    nonzero_lattice_l1_minimum: PositiveRational
    multiplier_gap: PositiveRational
    multiplier: PositiveRational
    prefix_supports: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger]
    prefix_digests: tuple[Digest, Digest, Digest, Digest]
    c4_support: PositiveInteger
    c4_digest: Digest
    prefix_zero_modes_absent: Literal[True]
    c4_mean_zero_locked_transitively: Literal[True]
    mean_zero_center_required: Literal[True]
    zero_center_mode_excluded: Literal[True]
    zero_input_or_output_mode_allowed: Literal[True]
    complex_cross_product_norm_one: Literal[True]
    leray_operator_norm_one: Literal[True]
    hermitian_factor_already_signed: Literal[True]
    rounded_moment_scaling_safe: Literal[True]
    arbitrary_center_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_mean_zero_multiplier_gap(self) -> Self:
        if self != _multiplier_gap_values():
            raise ValueError("the exact mean-zero multiplier-gap lemma changed")
        return self


class HighRemainderLedger(_StrictModel):
    horizon: PositiveRational
    old_stretching_high: PositiveRational
    new_stretching_high: PositiveRational
    improvement: PositiveRational
    old_stretching_digest: Digest
    new_stretching_digest: Digest
    improvement_digest: Digest
    old_row_digest: Digest
    new_row_digest: Digest
    transfer_digests: tuple[Digest, Digest]
    only_stretching_high_scaled: Literal[True]
    b75_transfer_unchanged: Literal[True]

    @model_validator(mode="after")
    def reconstructs_specialized_high_remainder(self) -> Self:
        if self != _high_remainder_values(self.horizon):
            raise ValueError("the B76 specialized center-high remainder changed")
        return self


class TubeSummaryLedger(_StrictModel):
    horizon: PositiveRational
    row_count: Literal[256]
    radius_scale: Literal[10000000000000000000000000000000000000000]
    terminal_radius: PositiveRational
    terminal_radius_digest: Digest
    row_digest: Digest
    row_margin_digest: Digest
    slope_margin_digest: Digest
    parameter_digest: Digest
    minimum_row_margin: PositiveRational
    all_root_brackets_strict: Literal[True]
    all_branches_locked: Literal[True]
    all_slopes_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_256_row_tube(self) -> Self:
        if self != _tube_summary_values(self.horizon):
            raise ValueError("the exact B76 256-row tube summary changed")
        return self


class SlabLedger(_StrictModel):
    source_name: ChartName
    domain: Interval
    terminal_radius: PositiveRational
    primitives: PrimitiveIntervals
    margins: GateMargins
    corner_count: Literal[32]
    corner_digest: Digest
    transfer_digest: Digest
    all_required_gates_positive: Literal[True]
    all_32_corners_positive: Literal[True]

    @model_validator(mode="after")
    def reconstructs_mean_zero_gap_slab(self) -> Self:
        if self != _slab_values(self.source_name, self.domain):
            raise ValueError("the exact B76 diagnostic slab changed")
        return self


class ScheduleLedger(_StrictModel):
    domains: tuple[Interval, ...]
    slabs: tuple[SlabLedger, ...]
    margin_digest: Digest
    corner_digest: Digest
    endpoint_margin_digest: Digest
    endpoint_corner_digest: Digest
    gap_free: Literal[True]
    joined_to_b75: Literal[True]
    uses_one_uniform_terminal_radius: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gap_free_schedule(self) -> Self:
        if self != _schedule_values():
            raise ValueError("the exact B76 terminal-radius schedule changed")
        return self


class BoundaryLedger(_StrictModel):
    endpoint_horizon: PositiveRational
    adjacent_horizon: PositiveRational
    next_horizon: PositiveRational
    adjacent_slab_domain: Interval
    adjacent_tube_radius_digest: Digest
    adjacent_tube_row_digest: Digest
    adjacent_slab_t_margins: tuple[NegativeRational, NegativeRational]
    adjacent_point_t_margins: tuple[PositiveRational, PositiveRational]
    next_point_t_margins: tuple[NegativeRational, NegativeRational]
    adjacent_slab_t_digest: Digest
    adjacent_point_t_digest: Digest
    next_point_t_digest: Digest
    assessed_quantities: tuple[
        Literal["adjacent slab T lower"],
        Literal["adjacent point T lower"],
        Literal["next point T lower"],
    ]
    all_other_adjacent_gates_unassessed: Literal[True]
    adjacent_corners_unassessed: Literal[True]
    adjacent_tubes_rebuilt_independently: Literal[True]
    opposite_sign_claimed: Literal[False]
    continuum_optimal_claimed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_narrow_grid_boundary(self) -> Self:
        if self != _boundary_values():
            raise ValueError("the exact B76 adjacent T-only boundary changed")
        return self


class MeanZeroMultiplierGapCertificate(_StrictModel):
    source_locks: SourceLocks
    multiplier_gap: MultiplierGapLedger
    endpoint_high_remainder: HighRemainderLedger
    tube: TubeSummaryLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    common_window: Interval
    schedule: ScheduleLedger
    boundary: BoundaryLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_b76_certificate(self) -> Self:
        if self != _certificate_values():
            raise ValueError("the exact B76 mean-zero multiplier-gap certificate changed")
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
    proof_digest = _sha256(SOURCE_B75_PROOF_PATH)
    test_digest = _sha256(SOURCE_B75_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B75_PROOF_DIGEST, SOURCE_B75_TEST_DIGEST):
        raise ValueError("a frozen B75 source artifact changed")
    b75._source_lock_values()
    return SourceLocks.model_construct(
        b75_proof_digest=proof_digest,
        b75_test_digest=test_digest,
    )


@cache
def _multiplier_gap_values() -> MultiplierGapLedger:
    dilation = diagnostics._tail_certificate().common_dilation
    prefix = b67._input_fields()
    zero_mode = exact.ZERO_MODE
    prefix_zero_modes_absent = all(zero_mode not in field for field in prefix)
    denominator = 4 * (dilation + 1) ** 2
    gap = Fraction(1, denominator)
    multiplier = 1 - gap
    vertex = Fraction(4, 3)
    minimum = 3 * vertex**2 - 8 * vertex + 6
    if not (
        dilation == 4_394
        and denominator == MULTIPLIER_DENOMINATOR
        and multiplier == MULTIPLIER
        and minimum == Fraction(2, 3)
        and prefix_zero_modes_absent
    ):
        raise ValueError("the exact lattice gap or sealed mean-zero prefix changed")
    return MultiplierGapLedger.model_construct(
        common_dilation=dilation,
        first_term_ceiling=Fraction(3, 4),
        auxiliary_quadratic_discriminant=-8,
        auxiliary_quadratic_vertex=vertex,
        auxiliary_quadratic_minimum=minimum,
        nonzero_lattice_l1_minimum=Fraction(1, dilation),
        multiplier_gap=gap,
        multiplier=multiplier,
        prefix_supports=cast(
            tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger],
            tuple(len(field) for field in prefix),
        ),
        prefix_digests=b67.EXPECTED_DIGESTS,
        c4_support=b67.EXPECTED_C4_SUPPORT,
        c4_digest=b67.EXPECTED_C4_DIGEST,
        prefix_zero_modes_absent=True,
        c4_mean_zero_locked_transitively=True,
        mean_zero_center_required=True,
        zero_center_mode_excluded=True,
        zero_input_or_output_mode_allowed=True,
        complex_cross_product_norm_one=True,
        leray_operator_norm_one=True,
        hermitian_factor_already_signed=True,
        rounded_moment_scaling_safe=True,
        arbitrary_center_claimed=False,
    )


def _high_remainders(horizon: PositiveRational) -> ErrorQuintet:
    previous = b70._high_remainders(horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        MULTIPLIER * previous[3],
        previous[4],
    )


@cache
def _high_remainder_values(horizon: PositiveRational) -> HighRemainderLedger:
    old_row = b70._high_remainders(horizon)
    new_row = _high_remainders(horizon)
    old = old_row[3]
    new = new_row[3]
    improvement = old - new
    tube = b75._tube_values(horizon)
    transfer_digests = cast(
        tuple[Digest, Digest],
        tuple(
            _fractions_digest(b75._transfer_errors(name, (horizon, horizon), tube.terminal_radius))
            for name in CHART_NAMES
        ),
    )
    if not (
        new == MULTIPLIER * old
        and improvement == old / MULTIPLIER_DENOMINATOR
        and old_row[:3] == new_row[:3]
        and old_row[4] == new_row[4]
    ):
        raise ValueError("the B76 high-remainder specialization changed")
    observed = (
        _fraction_digest(old),
        _fraction_digest(new),
        _fraction_digest(improvement),
        _fractions_digest(old_row),
        _fractions_digest(new_row),
        *transfer_digests,
    )
    if horizon == ENDPOINT_HORIZON and observed != (
        EXPECTED_OLD_HIGH_DIGEST,
        EXPECTED_NEW_HIGH_DIGEST,
        EXPECTED_HIGH_IMPROVEMENT_DIGEST,
        EXPECTED_OLD_HIGH_ROW_DIGEST,
        EXPECTED_NEW_HIGH_ROW_DIGEST,
        *EXPECTED_TRANSFER_DIGESTS,
    ):
        raise ValueError(f"the frozen endpoint high/transfer fingerprints changed: {observed!r}")
    return HighRemainderLedger.model_construct(
        horizon=horizon,
        old_stretching_high=old,
        new_stretching_high=new,
        improvement=improvement,
        old_stretching_digest=observed[0],
        new_stretching_digest=observed[1],
        improvement_digest=observed[2],
        old_row_digest=observed[3],
        new_row_digest=observed[4],
        transfer_digests=transfer_digests,
        only_stretching_high_scaled=True,
        b75_transfer_unchanged=True,
    )


@cache
def _tube_summary_values(horizon: PositiveRational) -> TubeSummaryLedger:
    tube = b75._tube_values(horizon)
    summary = TubeSummaryLedger.model_construct(
        horizon=horizon,
        row_count=256,
        radius_scale=10000000000000000000000000000000000000000,
        terminal_radius=tube.terminal_radius,
        terminal_radius_digest=tube.terminal_radius_digest,
        row_digest=tube.row_digest,
        row_margin_digest=tube.row_margin_digest,
        slope_margin_digest=tube.slope_margin_digest,
        parameter_digest=tube.parameter_digest,
        minimum_row_margin=tube.minimum_row_margin,
        all_root_brackets_strict=tube.all_root_brackets_strict,
        all_branches_locked=tube.all_branches_locked,
        all_slopes_positive=tube.all_slopes_positive,
    )
    if horizon == ENDPOINT_HORIZON and (
        summary.terminal_radius_digest,
        summary.row_digest,
        summary.row_margin_digest,
        summary.slope_margin_digest,
        summary.parameter_digest,
    ) != (
        EXPECTED_TERMINAL_RADIUS_DIGEST,
        EXPECTED_ROW_DIGEST,
        EXPECTED_ROW_MARGIN_DIGEST,
        EXPECTED_SLOPE_MARGIN_DIGEST,
        EXPECTED_PARAMETER_DIGEST,
    ):
        raise ValueError("the frozen B76 endpoint tube fingerprints changed")
    if horizon == ADJACENT_HORIZON and (
        summary.terminal_radius_digest,
        summary.row_digest,
    ) != (EXPECTED_ADJACENT_RADIUS_DIGEST, EXPECTED_ADJACENT_ROW_DIGEST):
        raise ValueError("the frozen adjacent B76 tube fingerprints changed")
    return summary


def _primitive_intervals(
    name: ChartName,
    domain: Interval,
    radius: PositiveRational,
) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = _high_remainders(domain[1])
    transfer = b75._transfer_errors(name, domain, radius)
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
) -> tuple[GateMargins, tuple[Rational, ...]]:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain, radius)
    signal, _ = b59._diagnostic_intervals(primitives)
    corners = b65._corner_values(primitives)
    margins: GateMargins = (
        primitives[1][0],
        primitives[2][0],
        primitives[3][0],
        signal[0],
        min(corners),
        b59._p2_interval(primitives, source.cutoff)[0],
        2 * primitives[0][0] * primitives[2][0] - primitives[1][1] ** 2,
        -primitives[4][1],
    )
    if len(corners) != 32 or not all(value > 0 for value in (*margins, *corners)):
        raise ValueError("an accepted B76 slab lost a gate or B65 corner")
    return margins, corners


@cache
def _slab_values(name: ChartName, domain: Interval) -> SlabLedger:
    radius = _tube_summary_values(ENDPOINT_HORIZON).terminal_radius
    primitives = _primitive_intervals(name, domain, radius)
    margins, corners = _gate_values(name, domain, radius)
    transfer = b75._transfer_errors(name, domain, radius)
    return SlabLedger.model_construct(
        source_name=name,
        domain=domain,
        terminal_radius=radius,
        primitives=primitives,
        margins=margins,
        corner_count=32,
        corner_digest=_fractions_digest(corners),
        transfer_digest=_fractions_digest(transfer),
        all_required_gates_positive=True,
        all_32_corners_positive=True,
    )


@cache
def _schedule_values() -> ScheduleLedger:
    if not EXTENSION_SLABS or any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
        raise ValueError("the B76 extension schedule is empty or not gap-free")
    if not (
        EXTENSION_SLABS[0][0] == b75.ENDPOINT_HORIZON and EXTENSION_SLABS[-1][1] == ENDPOINT_HORIZON
    ):
        raise ValueError("the B75/B76 join or B76 endpoint changed")
    slabs = tuple(_slab_values(name, domain) for domain in EXTENSION_SLABS for name in CHART_NAMES)
    margins = tuple(value for slab in slabs for value in slab.margins)
    corners = tuple(value for slab in slabs for value in b65._corner_values(slab.primitives))
    endpoint_domain = (ENDPOINT_HORIZON, ENDPOINT_HORIZON)
    endpoint_slabs = tuple(_slab_values(name, endpoint_domain) for name in CHART_NAMES)
    endpoint_margins = tuple(value for slab in endpoint_slabs for value in slab.margins)
    endpoint_corners = tuple(
        value for slab in endpoint_slabs for value in b65._corner_values(slab.primitives)
    )
    observed = (
        _fractions_digest(margins),
        _fractions_digest(corners),
        _fractions_digest(endpoint_margins),
        _fractions_digest(endpoint_corners),
    )
    expected = (
        EXPECTED_SCHEDULE_MARGIN_DIGEST,
        EXPECTED_SCHEDULE_CORNER_DIGEST,
        EXPECTED_ENDPOINT_MARGIN_DIGEST,
        EXPECTED_ENDPOINT_CORNER_DIGEST,
    )
    if observed != expected:
        raise ValueError(f"the frozen B76 schedule fingerprints changed: {observed!r}")
    return ScheduleLedger.model_construct(
        domains=EXTENSION_SLABS,
        slabs=slabs,
        margin_digest=observed[0],
        corner_digest=observed[1],
        endpoint_margin_digest=observed[2],
        endpoint_corner_digest=observed[3],
        gap_free=True,
        joined_to_b75=True,
        uses_one_uniform_terminal_radius=True,
    )


def _t_values(
    horizon: PositiveRational,
    domain: Interval,
) -> tuple[Rational, Rational]:
    radius = _tube_summary_values(horizon).terminal_radius
    return cast(
        tuple[Rational, Rational],
        tuple(_primitive_intervals(name, domain, radius)[3][0] for name in CHART_NAMES),
    )


@cache
def _boundary_values() -> BoundaryLedger:
    adjacent_slab_domain = (ENDPOINT_HORIZON, ADJACENT_HORIZON)
    adjacent_slab_t = _t_values(ADJACENT_HORIZON, adjacent_slab_domain)
    adjacent_point_t = _t_values(
        ADJACENT_HORIZON,
        (ADJACENT_HORIZON, ADJACENT_HORIZON),
    )
    next_point_t = _t_values(
        NEXT_HORIZON,
        (NEXT_HORIZON, NEXT_HORIZON),
    )
    if not (
        adjacent_slab_t[0] == adjacent_slab_t[1] < 0
        and adjacent_point_t[0] == adjacent_point_t[1] > 0
        and next_point_t[0] == next_point_t[1] < 0
    ):
        raise ValueError("the narrow B76 adjacent T sign classification changed")
    digests = (
        _fraction_digest(adjacent_slab_t[0]),
        _fraction_digest(adjacent_point_t[0]),
        _fraction_digest(next_point_t[0]),
    )
    if digests != (
        EXPECTED_ADJACENT_SLAB_T_DIGEST,
        EXPECTED_ADJACENT_POINT_T_DIGEST,
        EXPECTED_NEXT_POINT_T_DIGEST,
    ):
        raise ValueError(f"the frozen B76 boundary fingerprints changed: {digests!r}")
    adjacent_tube = _tube_summary_values(ADJACENT_HORIZON)
    return BoundaryLedger.model_construct(
        endpoint_horizon=ENDPOINT_HORIZON,
        adjacent_horizon=ADJACENT_HORIZON,
        next_horizon=NEXT_HORIZON,
        adjacent_slab_domain=adjacent_slab_domain,
        adjacent_tube_radius_digest=adjacent_tube.terminal_radius_digest,
        adjacent_tube_row_digest=adjacent_tube.row_digest,
        adjacent_slab_t_margins=adjacent_slab_t,
        adjacent_point_t_margins=adjacent_point_t,
        next_point_t_margins=next_point_t,
        adjacent_slab_t_digest=digests[0],
        adjacent_point_t_digest=digests[1],
        next_point_t_digest=digests[2],
        assessed_quantities=(
            "adjacent slab T lower",
            "adjacent point T lower",
            "next point T lower",
        ),
        all_other_adjacent_gates_unassessed=True,
        adjacent_corners_unassessed=True,
        adjacent_tubes_rebuilt_independently=True,
        opposite_sign_claimed=False,
        continuum_optimal_claimed=False,
    )


@cache
def _certificate_values() -> MeanZeroMultiplierGapCertificate:
    return MeanZeroMultiplierGapCertificate.model_construct(
        source_locks=_source_lock_values(),
        multiplier_gap=_multiplier_gap_values(),
        endpoint_high_remainder=_high_remainder_values(ENDPOINT_HORIZON),
        tube=_tube_summary_values(ENDPOINT_HORIZON),
        previous_window=PREVIOUS_WINDOW,
        extension_slabs=EXTENSION_SLABS,
        common_window=(PREVIOUS_WINDOW[0], ENDPOINT_HORIZON),
        schedule=_schedule_values(),
        boundary=_boundary_values(),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b75_source_and_exact_mean_zero_multiplier_gap() -> None:
    locks = SourceLocks.model_validate(_source_lock_values().model_dump())
    gap = MultiplierGapLedger.model_validate(_multiplier_gap_values().model_dump())
    high = HighRemainderLedger.model_validate(_high_remainder_values(ENDPOINT_HORIZON).model_dump())
    assert locks.b75_test_digest == SOURCE_B75_TEST_DIGEST
    assert gap.first_term_ceiling == Fraction(3, 4)
    assert gap.auxiliary_quadratic_minimum == Fraction(2, 3)
    assert gap.multiplier_gap == Fraction(1, 77_264_100)
    assert gap.multiplier == Fraction(77_264_099, 77_264_100)
    assert gap.mean_zero_center_required and gap.zero_center_mode_excluded
    assert not gap.arbitrary_center_claimed
    assert high.new_stretching_high == MULTIPLIER * high.old_stretching_high
    assert high.improvement > 0
    assert high.only_stretching_high_scaled and high.b75_transfer_unchanged
    assert high.transfer_digests == EXPECTED_TRANSFER_DIGESTS


def test_exact_256_row_tube_and_uniform_radius_close_all_eleven_slabs() -> None:
    tube = b75.TubeLedger.model_validate(b75._tube_values(ENDPOINT_HORIZON).model_dump())
    summary = TubeSummaryLedger.model_validate(_tube_summary_values(ENDPOINT_HORIZON).model_dump())
    schedule = ScheduleLedger.model_validate(_schedule_values().model_dump())
    assert len(tube.rows) == summary.row_count == 256
    assert tube.terminal_radius == summary.terminal_radius
    assert summary.terminal_radius_digest == EXPECTED_TERMINAL_RADIUS_DIGEST
    assert summary.row_digest == EXPECTED_ROW_DIGEST
    assert summary.row_margin_digest == EXPECTED_ROW_MARGIN_DIGEST
    assert summary.slope_margin_digest == EXPECTED_SLOPE_MARGIN_DIGEST
    assert summary.parameter_digest == EXPECTED_PARAMETER_DIGEST
    assert all(row.lower_residual <= 0 < row.residual_margin for row in tube.rows)
    assert all(row.slope_margin > 0 for row in tube.rows)
    assert len(schedule.domains) == 11
    assert len(schedule.slabs) == 22
    assert schedule.gap_free and schedule.joined_to_b75
    assert schedule.uses_one_uniform_terminal_radius
    assert all(slab.terminal_radius == summary.terminal_radius for slab in schedule.slabs)
    assert all(slab.all_required_gates_positive for slab in schedule.slabs)
    assert all(slab.all_32_corners_positive for slab in schedule.slabs)


def test_adjacent_slab_point_and_next_point_have_only_narrow_t_classification() -> None:
    boundary = BoundaryLedger.model_validate(_boundary_values().model_dump())
    assert boundary.adjacent_slab_domain == (ENDPOINT_HORIZON, ADJACENT_HORIZON)
    assert boundary.adjacent_slab_t_margins[0] == boundary.adjacent_slab_t_margins[1] < 0
    assert boundary.adjacent_point_t_margins[0] == boundary.adjacent_point_t_margins[1] > 0
    assert boundary.next_point_t_margins[0] == boundary.next_point_t_margins[1] < 0
    assert boundary.adjacent_slab_t_digest == EXPECTED_ADJACENT_SLAB_T_DIGEST
    assert boundary.adjacent_point_t_digest == EXPECTED_ADJACENT_POINT_T_DIGEST
    assert boundary.next_point_t_digest == EXPECTED_NEXT_POINT_T_DIGEST
    assert boundary.all_other_adjacent_gates_unassessed
    assert boundary.adjacent_corners_unassessed
    assert boundary.adjacent_tubes_rebuilt_independently
    assert not boundary.opposite_sign_claimed and not boundary.continuum_optimal_claimed


def test_fail_closed_models_reject_gap_high_tube_schedule_and_boundary_forgery() -> None:
    certificate = _certificate_values()

    source_forgery = certificate.source_locks.model_dump()
    source_forgery["b75_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed B75"):
        SourceLocks.model_validate(source_forgery)

    gap_forgery = certificate.multiplier_gap.model_dump()
    gap_forgery["multiplier"] = Fraction(1)
    with pytest.raises(ValidationError, match="multiplier-gap lemma"):
        MultiplierGapLedger.model_validate(gap_forgery)

    high_forgery = certificate.endpoint_high_remainder.model_dump()
    high_forgery["b75_transfer_unchanged"] = False
    with pytest.raises(ValidationError):
        HighRemainderLedger.model_validate(high_forgery)

    tube_forgery = certificate.tube.model_dump()
    tube_forgery["row_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="256-row tube"):
        TubeSummaryLedger.model_validate(tube_forgery)

    schedule_forgery = certificate.schedule.model_dump()
    schedule_forgery["margin_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="terminal-radius schedule"):
        ScheduleLedger.model_validate(schedule_forgery)

    boundary_forgery = certificate.boundary.model_dump()
    boundary_forgery["adjacent_point_t_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="adjacent T-only"):
        BoundaryLedger.model_validate(boundary_forgery)

    certificate_forgery = certificate.model_dump()
    certificate_forgery["nonclaims"] = certificate_forgery["nonclaims"][:-1]
    with pytest.raises(ValidationError, match="B76 mean-zero"):
        MeanZeroMultiplierGapCertificate.model_validate(certificate_forgery)

    extra_forgery = certificate.source_locks.model_dump()
    extra_forgery["unexpected"] = True
    with pytest.raises(ValidationError):
        SourceLocks.model_validate(extra_forgery)


def test_certificate_records_fixed_datum_grid_ledger_scope_and_nonclaims() -> None:
    certificate = MeanZeroMultiplierGapCertificate.model_validate(
        _certificate_values().model_dump()
    )
    assert certificate.previous_window == PREVIOUS_WINDOW
    assert certificate.extension_slabs == EXTENSION_SLABS
    assert certificate.common_window == (PREVIOUS_WINDOW[0], ENDPOINT_HORIZON)
    assert certificate.nonclaims == NONCLAIMS
    assert "the B75 transfer enclosure is unchanged" in certificate.nonclaims
    assert "no global regularity theorem is claimed" in certificate.nonclaims
    assert "no Clay Millennium problem solution is claimed" in certificate.nonclaims


def test_proof_records_specialized_lemma_schedule_boundary_and_truth_scope() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "3s^2-8s+6 = 3(s-4/3)^2+2/3 > 0",
        "N/[(1+r^2)(1+b^2)] <= 3a^2/4+2a+1",
        "If `p=0`, it is unavailable",
        "kappa L_c^3 M_2(A) ||B||_B ||e||_B",
        "90 ordered triples",
        "B76 replaces only this component",
        "12,281,092,071,034,950/10^21",
        "positive point enclosure at `H_adj` does not close a positive-width interval",
        "no global regularity theorem",
        "no Clay Millennium problem solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase


def test_deferred_full_b75_transitive_source_certificate() -> None:
    source = b75._certificate_values()
    assert source.common_window == PREVIOUS_WINDOW
    assert source.source_locks.b74_test_digest == b75.SOURCE_B74_TEST_DIGEST
    b75.test_deferred_full_b74_transitive_source_certificate()
