from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import b46_fixed_center_p6_generator as generator
import pytest
import test_b56_attenuated_two_scale_launch as b56
import test_b93_positive_terminal_radius_two_slab as b93
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ModelPayload = dict[str, object]
type HorizontalMode = tuple[int, int]
type HorizontalGram = tuple[tuple[int, int], tuple[int, int]]
type GateBounds = tuple[Rational, Rational, Rational]
type Mode = exact.Mode
type ExactVector = exact.ExactVector
type ExactField = exact.ExactField

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b95-lattice-shear-wiener-basin.md"
SOURCE_B56_PROOF_PATH = REPOSITORY_ROOT / "proofs/b56-attenuated-two-scale-launch.md"
SOURCE_B56_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"
SOURCE_B93_PROOF_PATH = REPOSITORY_ROOT / "proofs/b93-positive-terminal-radius-two-slab.md"
SOURCE_B93_TEST_PATH = REPOSITORY_ROOT / "tests/test_b93_positive_terminal_radius_two_slab.py"
SOURCE_EXACT_TEST_PATH = REPOSITORY_ROOT / "tests/test_finite_support_clean_edge_obstruction.py"

PROOF_DIGEST: Digest = "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e"
SOURCE_B56_PROOF_DIGEST: Digest = "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097"
SOURCE_B56_TEST_DIGEST: Digest = "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
SOURCE_B93_PROOF_DIGEST: Digest = "c5669afd0861ec853449a2cef3eb38ef915d8d9180b17405291f5f5599d8064c"
SOURCE_B93_TEST_DIGEST: Digest = "52f1e8cd5517444893e3ee9c3c688d9676b2386f4724d313423c17fb012b8477"
SOURCE_EXACT_TEST_DIGEST: Digest = (
    "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346"
)
SCHEMA_VERSION: Literal["b95-lattice-shear-wiener-basin-v1"] = "b95-lattice-shear-wiener-basin-v1"
LATTICE_BASIS: tuple[HorizontalMode, HorizontalMode] = ((-46, 9), (9, 46))
VERTICAL_GENERATOR: Mode = (0, 0, 1)
LATTICE_GRAM: HorizontalGram = ((2_197, 0), (0, 2_197))
LATTICE_DETERMINANT = -2_197
HORIZONTAL_LATTICE_RANK = 2
FULL_LATTICE_RANK = 3
INVARIANT_HORIZONTAL_GAP = 2_197
R1_INTEGER_DIVISOR = 46
LAUNCH_SUPPORT_COUNT = 44
LAUNCH_SHEAR_COUNT = 4
LAUNCH_NONHORIZONTAL_COUNT = 40
LAUNCH_FIELD_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
LAUNCH_SHEAR_DIGEST: Digest = "1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690"
LAUNCH_OCCUPIED_HORIZONTAL_GAP = 48_268_090
B80_CENTER_OCCUPIED_HORIZONTAL_GAP = 186_745
LAUNCH_SHEAR_A = Fraction(22, 9)
LAUNCH_SHEAR_D = Fraction(26, 9)

A_DISSIPATION_FACTOR = 1
A_FORCING_FACTOR = 2
D_DISSIPATION_FACTOR = 1
D_FORCING_FACTOR = 4
R_A_R1_FACTOR = 2
R_D_R_FACTOR = 2
R_R_R1_FACTOR = 2
A_R_BRACKET_DENOMINATOR = 23
D_BRACKET_NUMERATOR = 2
D_BRACKET_DENOMINATOR = 2_197

GENERAL_GATE_FORMULA: Literal["c+(A0+R0+R0^2/(23c))/23+2(D0+4R0^2/c)/2197<1"] = (
    "c+(A0+R0+R0^2/(23c))/23+2(D0+4R0^2/c)/2197<1"
)
GENERAL_GATE_FORMULA_DIGEST: Digest = hashlib.sha256(GENERAL_GATE_FORMULA.encode()).hexdigest()
GENERAL_RESTART_NORM_FORMULA: Literal["K=A0+R0+R0^2/(23c)"] = "K=A0+R0+R0^2/(23c)"
GENERAL_RESTART_GATE: Literal["12K^2h<1"] = "12K^2h<1"

BOX_C = Fraction(1, 2)
BOX_A = Fraction(3)
BOX_D = Fraction(4)
BOX_R = Fraction(4)
BOX_A_MAX = Fraction(101, 23)
BOX_D_MAX = Fraction(132)
BOX_RETURN_CONSUMPTION = Fraction(563_677, 1_162_213)
BOX_FULL_GATE_LEFT = Fraction(2_289_567, 2_324_426)
BOX_STRICT_MARGIN = Fraction(34_859, 2_324_426)

RESTART_NORM_CAP = Fraction(193, 23)
RECIPROCAL_E_UPPER = Fraction(3, 8)
RESTART_HORIZON = Fraction(1, 1_000)
RESTART_BETA_SQUARED_CAP = Fraction(3, 4_000)
RESTART_SQUARED_RATIO = Fraction(111_747, 132_250)
RESTART_STRICT_MARGIN = Fraction(20_503, 132_250)

NONCLAIMS = (
    "no B56 or B93 basin entry is proved",
    "no bridge trajectory is validated",
    "no support outside the invariant lattice is covered",
    "no finite retained-grid tail is accepted as a full-tail bound",
    "no arbitrary-data regularity theorem is proved",
    "no blowup or singularity result is proved",
    "no Clay Millennium problem solution is claimed",
)


def _digest(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _model_payload(model: BaseModel) -> ModelPayload:
    return {name: getattr(model, name) for name in type(model).model_fields}


def _horizontal_dot(left: HorizontalMode, right: HorizontalMode) -> int:
    return left[0] * right[0] + left[1] * right[1]


def _horizontal_determinant(first: HorizontalMode, second: HorizontalMode) -> int:
    return first[0] * second[1] - first[1] * second[0]


def _lattice_coordinates(mode: Mode) -> tuple[int, int]:
    x_value, y_value, _ = mode
    first_numerator = -46 * x_value + 9 * y_value
    second_numerator = 9 * x_value + 46 * y_value
    if (
        first_numerator % INVARIANT_HORIZONTAL_GAP != 0
        or second_numerator % INVARIANT_HORIZONTAL_GAP != 0
    ):
        raise ValueError("the launch acquired a horizontal mode outside Lambda")
    return (
        first_numerator // INVARIANT_HORIZONTAL_GAP,
        second_numerator // INVARIANT_HORIZONTAL_GAP,
    )


def _launch() -> ExactField:
    return b56._composite(b56.AMPLITUDE)


def _shear_launch() -> ExactField:
    return {mode: value for mode, value in _launch().items() if mode[:2] == (0, 0)}


def _expected_shear_coefficients() -> dict[Mode, ExactVector]:
    zero = Fraction(0)
    zero_gaussian = (zero, zero)
    return {
        (0, 0, -2): ((Fraction(2, 9), zero), zero_gaussian, zero_gaussian),
        (0, 0, -1): ((Fraction(1), zero), zero_gaussian, zero_gaussian),
        (0, 0, 1): ((Fraction(1), zero), zero_gaussian, zero_gaussian),
        (0, 0, 2): ((Fraction(2, 9), zero), zero_gaussian, zero_gaussian),
    }


def _bootstrap_bounds(
    c_value: PositiveRational,
    a_value: NonnegativeRational,
    d_value: NonnegativeRational,
    r_value: NonnegativeRational,
) -> GateBounds:
    return (
        a_value + r_value**2 / (A_R_BRACKET_DENOMINATOR * c_value),
        d_value + D_FORCING_FACTOR * r_value**2 / c_value,
        r_value,
    )


def _gate_return_consumption(bounds: GateBounds) -> Rational:
    a_max, d_max, r_max = bounds
    return (
        a_max + r_max
    ) / A_R_BRACKET_DENOMINATOR + D_BRACKET_NUMERATOR * d_max / D_BRACKET_DENOMINATOR


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    proof_digest: Digest
    b56_proof_digest: Digest
    b56_test_digest: Digest
    b93_proof_digest: Digest
    b93_test_digest: Digest
    exact_test_digest: Digest
    b56_certificate_reconstructed: Literal[True]
    b93_certificate_reconstructed: Literal[True]

    @model_validator(mode="after")
    def locks_proof_and_transitive_sources(self) -> Self:
        expected = (
            PROOF_DIGEST,
            SOURCE_B56_PROOF_DIGEST,
            SOURCE_B56_TEST_DIGEST,
            SOURCE_B93_PROOF_DIGEST,
            SOURCE_B93_TEST_DIGEST,
            SOURCE_EXACT_TEST_DIGEST,
        )
        observed = (
            self.proof_digest,
            self.b56_proof_digest,
            self.b56_test_digest,
            self.b93_proof_digest,
            self.b93_test_digest,
            self.exact_test_digest,
        )
        actual = (
            _digest(PROOF_PATH),
            _digest(SOURCE_B56_PROOF_PATH),
            _digest(SOURCE_B56_TEST_PATH),
            _digest(SOURCE_B93_PROOF_PATH),
            _digest(SOURCE_B93_TEST_PATH),
            _digest(SOURCE_EXACT_TEST_PATH),
        )
        b56_certificate = b56._certificate()
        b93_certificate = b93._certificate()
        if (
            observed != expected
            or actual != expected
            or b56_certificate.schema_version != "b56-attenuated-two-scale-launch-v1"
            or b93_certificate.schema_version != "b93-positive-terminal-radius-two-slab-v1"
        ):
            raise ValueError("the B95 proof or a locked source packet changed")
        return self


class LatticeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    basis: tuple[HorizontalMode, HorizontalMode]
    gram: HorizontalGram
    vertical_generator: Mode
    determinant: int
    absolute_determinant: PositiveInteger
    lattice_index: PositiveInteger
    horizontal_rank: Literal[2]
    full_rank: Literal[3]
    invariant_horizontal_gap: PositiveInteger
    r1_integer_divisor: PositiveInteger
    launch_support_count: PositiveInteger
    launch_shear_count: PositiveInteger
    launch_nonhorizontal_count: PositiveInteger
    launch_occupied_horizontal_gap: PositiveInteger
    every_launch_projection_in_lattice: Literal[True]
    heat_preserves_mode: Literal[True]
    leray_preserves_output_mode: Literal[True]
    convolution_uses_mode_addition: Literal[True]

    @model_validator(mode="after")
    def reconstructs_rank_gap_and_launch_membership(self) -> Self:
        first, second = self.basis
        gram = (
            (_horizontal_dot(first, first), _horizontal_dot(first, second)),
            (_horizontal_dot(second, first), _horizontal_dot(second, second)),
        )
        determinant = _horizontal_determinant(first, second)
        launch = _launch()
        nonhorizontal_modes = tuple(mode for mode in launch if mode[:2] != (0, 0))
        coordinates = tuple(_lattice_coordinates(mode) for mode in nonhorizontal_modes)
        occupied_gap = min(mode[0] ** 2 + mode[1] ** 2 for mode in nonhorizontal_modes)
        observed = (
            self.basis,
            self.gram,
            self.vertical_generator,
            self.determinant,
            self.absolute_determinant,
            self.lattice_index,
            self.horizontal_rank,
            self.full_rank,
            self.invariant_horizontal_gap,
            self.r1_integer_divisor,
            self.launch_support_count,
            self.launch_shear_count,
            self.launch_nonhorizontal_count,
            self.launch_occupied_horizontal_gap,
        )
        expected = (
            LATTICE_BASIS,
            LATTICE_GRAM,
            VERTICAL_GENERATOR,
            LATTICE_DETERMINANT,
            abs(LATTICE_DETERMINANT),
            abs(LATTICE_DETERMINANT),
            HORIZONTAL_LATTICE_RANK,
            FULL_LATTICE_RANK,
            INVARIANT_HORIZONTAL_GAP,
            R1_INTEGER_DIVISOR,
            LAUNCH_SUPPORT_COUNT,
            LAUNCH_SHEAR_COUNT,
            LAUNCH_NONHORIZONTAL_COUNT,
            LAUNCH_OCCUPIED_HORIZONTAL_GAP,
        )
        if observed != expected or not (
            gram == LATTICE_GRAM
            and determinant == LATTICE_DETERMINANT != 0
            and len(launch) == LAUNCH_SUPPORT_COUNT
            and len(nonhorizontal_modes) == LAUNCH_NONHORIZONTAL_COUNT
            and len(launch) - len(nonhorizontal_modes) == LAUNCH_SHEAR_COUNT
            and len(coordinates) == LAUNCH_NONHORIZONTAL_COUNT
            and occupied_gap == LAUNCH_OCCUPIED_HORIZONTAL_GAP
            and R1_INTEGER_DIVISOR**2 < INVARIANT_HORIZONTAL_GAP
            and self.invariant_horizontal_gap != self.launch_occupied_horizontal_gap
        ):
            raise ValueError("the invariant lattice rank, gap, or launch screen changed")
        return self


class LaunchShearLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    support_count: PositiveInteger
    field_digest: Digest
    shear_count: PositiveInteger
    shear_digest: Digest
    shear_a: PositiveRational
    shear_d: PositiveRational
    horizontal_components_only: Literal[True]
    mean_zero: Literal[True]
    no_other_horizontal_mean_modes: Literal[True]

    @model_validator(mode="after")
    def reconstructs_literal_launch_and_shear_norms(self) -> Self:
        launch = _launch()
        shear = _shear_launch()
        expected_shear = _expected_shear_coefficients()
        shear_a = sum((value[0][0] for value in expected_shear.values()), Fraction(0))
        shear_d = sum(
            (abs(mode[2]) * value[0][0] for mode, value in expected_shear.items()),
            Fraction(0),
        )
        observed = (
            self.support_count,
            self.field_digest,
            self.shear_count,
            self.shear_digest,
            self.shear_a,
            self.shear_d,
        )
        expected = (
            LAUNCH_SUPPORT_COUNT,
            LAUNCH_FIELD_DIGEST,
            LAUNCH_SHEAR_COUNT,
            LAUNCH_SHEAR_DIGEST,
            LAUNCH_SHEAR_A,
            LAUNCH_SHEAR_D,
        )
        if observed != expected or not (
            generator._field_digest(launch) == LAUNCH_FIELD_DIGEST
            and shear == expected_shear
            and generator._field_digest(shear) == LAUNCH_SHEAR_DIGEST
            and shear_a == LAUNCH_SHEAR_A
            and shear_d == LAUNCH_SHEAR_D
            and exact.ZERO_MODE not in launch
        ):
            raise ValueError("the exact B56 launch shear changed")
        return self


class SplitAndFactorLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    symmetric_q_denominator: Literal[2]
    output_derivative_constant: Literal[1]
    shear_self_interaction_zero: Literal[True]
    mean_of_cross_interaction_zero: Literal[True]
    shear_qq_equation_factor: Literal[1]
    complement_cross_equation_factor: Literal[2]
    complement_qq_equation_factor: Literal[1]
    a_dissipation_factor: Literal[1]
    a_forcing_factor: Literal[2]
    d_dissipation_factor: Literal[1]
    d_forcing_factor: Literal[4]
    r_a_r1_factor: Literal[2]
    r_d_r_factor: Literal[2]
    r_r_r1_factor: Literal[2]
    d_output_square_triangle_factor: Literal[2]
    d_ordered_slot_factor: Literal[2]
    r_from_r2_divisor: PositiveInteger
    r1_from_r2_divisor: PositiveInteger
    a_r_bracket_denominator: PositiveInteger
    d_bracket_numerator: PositiveInteger
    d_bracket_denominator: PositiveInteger

    @model_validator(mode="after")
    def reconstructs_every_factor_and_gap_conversion(self) -> Self:
        observed = (
            self.r_from_r2_divisor,
            self.r1_from_r2_divisor,
            self.a_r_bracket_denominator,
            self.d_bracket_numerator,
            self.d_bracket_denominator,
        )
        expected = (
            INVARIANT_HORIZONTAL_GAP,
            R1_INTEGER_DIVISOR,
            A_R_BRACKET_DENOMINATOR,
            D_BRACKET_NUMERATOR,
            D_BRACKET_DENOMINATOR,
        )
        if observed != expected or not (
            self.a_forcing_factor == self.complement_cross_equation_factor
            and self.d_forcing_factor
            == self.d_output_square_triangle_factor * self.d_ordered_slot_factor
            and self.r_a_r1_factor == self.complement_cross_equation_factor
            and self.r_d_r_factor == self.complement_cross_equation_factor
            and self.r_r_r1_factor == 2 * self.complement_qq_equation_factor
            and self.r1_from_r2_divisor**2 < self.r_from_r2_divisor
            and self.a_r_bracket_denominator == self.r1_from_r2_divisor // self.r_a_r1_factor
            and Fraction(self.r_a_r1_factor, self.r1_from_r2_divisor)
            == Fraction(1, self.a_r_bracket_denominator)
            and self.r_d_r_factor == self.d_bracket_numerator
            and self.r_from_r2_divisor == self.d_bracket_denominator
        ):
            raise ValueError("an A/D/R factor or spectral-gap conversion changed")
        return self


class GeneralGateLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    c_lower: NonnegativeRational
    c_upper: PositiveRational
    c_interval_open: Literal[True]
    formula: Literal["c+(A0+R0+R0^2/(23c))/23+2(D0+4R0^2/c)/2197<1"]
    formula_digest: Digest
    strict_return_required: Literal[True]
    r_nonincreasing_under_gate: Literal[True]
    integrated_r2_cap_numerator: Literal[1]
    first_exit_uses_strict_return: Literal[True]

    @model_validator(mode="after")
    def reconstructs_general_rational_gate(self) -> Self:
        if not (
            self.c_lower == 0
            and self.c_upper == 1
            and self.formula == GENERAL_GATE_FORMULA
            and self.formula_digest == GENERAL_GATE_FORMULA_DIGEST
        ):
            raise ValueError("the general c-gate formula or open domain changed")
        return self


class BoxCorollaryLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    c_value: PositiveRational
    a_bound: PositiveRational
    d_bound: PositiveRational
    r_bound: PositiveRational
    bounds_are_inclusive: Literal[True]
    a_max: PositiveRational
    d_max: PositiveRational
    r_max: PositiveRational
    return_consumption: PositiveRational
    full_gate_left: PositiveRational
    strict_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_box_corner_and_margin(self) -> Self:
        bounds = _bootstrap_bounds(self.c_value, self.a_bound, self.d_bound, self.r_bound)
        consumption = _gate_return_consumption(bounds)
        observed = (
            self.c_value,
            self.a_bound,
            self.d_bound,
            self.r_bound,
            self.a_max,
            self.d_max,
            self.r_max,
            self.return_consumption,
            self.full_gate_left,
            self.strict_margin,
        )
        expected = (
            BOX_C,
            BOX_A,
            BOX_D,
            BOX_R,
            BOX_A_MAX,
            BOX_D_MAX,
            BOX_R,
            BOX_RETURN_CONSUMPTION,
            BOX_FULL_GATE_LEFT,
            BOX_STRICT_MARGIN,
        )
        if observed != expected or not (
            bounds == (self.a_max, self.d_max, self.r_max)
            and consumption == self.return_consumption
            and self.full_gate_left == self.c_value + self.return_consumption
            and self.strict_margin == 1 - self.full_gate_left > 0
        ):
            raise ValueError("the explicit c=1/2 box arithmetic or strict margin changed")
        return self


class CutoffSmoothingLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    cutoff_restricts_output_modes: Literal[True]
    compact_interval_strictly_inside_maximal_interval: Literal[True]
    parabolic_smoothing_gives_absolute_polynomial_sums: Literal[True]
    coefficient_magnitude_upper_dini_used: Literal[True]
    nonlinear_majorants_nonnegative_and_nested: Literal[True]
    inequalities_integrated_before_cutoff_limit: Literal[True]
    monotone_convergence_used: Literal[True]
    infinite_sum_differentiated_at_handoff: Literal[False]
    d_has_independent_partial_sum: Literal[True]
    d_output_weight: Literal[1]
    d_heat_weight: Literal[3]
    d_forcing_factor: Literal[4]
    wiener_continuous_a_d_r_traces_required: Literal[True]
    positive_time_analytic_handoff: Literal[True]
    epsilon_first_exit_used: Literal[True]
    strict_gate_preserved_by_continuity: Literal[True]
    d_continuous_on_smoothed_interval: Literal[True]
    handoff_limit_only_in_integrated_form: Literal[True]

    @model_validator(mode="after")
    def locks_cutoff_smoothing_and_handoff_semantics(self) -> Self:
        if not (
            self.d_output_weight + 2 == self.d_heat_weight
            and self.d_forcing_factor == D_FORCING_FACTOR
        ):
            raise ValueError("the cutoff, D-partial-sum, or epsilon-handoff contract changed")
        return self


class RestartLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    general_norm_formula: Literal["K=A0+R0+R0^2/(23c)"]
    general_restart_gate: Literal["12K^2h<1"]
    total_wiener_norm_cap: PositiveRational
    reciprocal_e_upper: PositiveRational
    restart_horizon: PositiveRational
    beta_squared_cap: PositiveRational
    heat_center_norm_factor: Literal[1]
    error_ball_radius_factor: Literal[1]
    candidate_norm_factor: Literal[2]
    self_map_and_lipschitz_multiplier: Literal[4]
    squared_contraction_ratio: PositiveRational
    strict_margin: PositiveRational
    common_interval_for_every_trajectory_time: Literal[True]
    local_wiener_uniqueness_on_overlap: Literal[True]
    restart_extends_same_mild_solution: Literal[True]

    @model_validator(mode="after")
    def reconstructs_uniform_zero_radius_restart(self) -> Self:
        beta_squared_cap = 2 * self.restart_horizon * self.reciprocal_e_upper
        squared_ratio = (
            self.self_map_and_lipschitz_multiplier**2
            * self.total_wiener_norm_cap**2
            * beta_squared_cap
        )
        observed = (
            self.general_norm_formula,
            self.general_restart_gate,
            self.total_wiener_norm_cap,
            self.reciprocal_e_upper,
            self.restart_horizon,
            self.beta_squared_cap,
            self.squared_contraction_ratio,
            self.strict_margin,
        )
        expected = (
            GENERAL_RESTART_NORM_FORMULA,
            GENERAL_RESTART_GATE,
            RESTART_NORM_CAP,
            RECIPROCAL_E_UPPER,
            RESTART_HORIZON,
            RESTART_BETA_SQUARED_CAP,
            RESTART_SQUARED_RATIO,
            RESTART_STRICT_MARGIN,
        )
        if observed != expected or not (
            beta_squared_cap == self.beta_squared_cap
            and squared_ratio == self.squared_contraction_ratio
            and self.strict_margin == 1 - self.squared_contraction_ratio > 0
        ):
            raise ValueError("the K=193/23 uniform Wiener restart changed")
        return self


class ScopeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    conditional_lattice_basin_only: Literal[True]
    b56_or_b93_entry_proved: Literal[False]
    bridge_trajectory_validated: Literal[False]
    support_outside_lattice_covered: Literal[False]
    finite_retained_grid_is_full_tail: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    blowup_or_singularity_result: Literal[False]
    clay_solution_claimed: Literal[False]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def locks_theorem_scope(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the conditional basin scope or nonclaims changed")
        return self


class LatticeShearWienerBasinCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b95-lattice-shear-wiener-basin-v1"]
    sources: SourceLocks
    lattice: LatticeLedger
    launch: LaunchShearLedger
    factors: SplitAndFactorLedger
    general_gate: GeneralGateLedger
    box: BoxCorollaryLedger
    smoothing: CutoffSmoothingLedger
    restart: RestartLedger
    scope: ScopeLedger

    @model_validator(mode="after")
    def reconstructs_cross_ledger_theorem_chain(self) -> Self:
        if not (
            self.schema_version == SCHEMA_VERSION
            and self.lattice.invariant_horizontal_gap == self.factors.r_from_r2_divisor
            and self.lattice.r1_integer_divisor == self.factors.r1_from_r2_divisor
            and self.factors.d_forcing_factor == self.smoothing.d_forcing_factor
            and self.box.a_max + self.box.r_max == self.restart.total_wiener_norm_cap
            and self.general_gate.strict_return_required
            and self.box.strict_margin > 0
            and self.restart.strict_margin > 0
        ):
            raise ValueError("the B95 cross-ledger basin theorem chain changed")
        return self


@cache
def _certificate() -> LatticeShearWienerBasinCertificate:
    return LatticeShearWienerBasinCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            proof_digest=PROOF_DIGEST,
            b56_proof_digest=SOURCE_B56_PROOF_DIGEST,
            b56_test_digest=SOURCE_B56_TEST_DIGEST,
            b93_proof_digest=SOURCE_B93_PROOF_DIGEST,
            b93_test_digest=SOURCE_B93_TEST_DIGEST,
            exact_test_digest=SOURCE_EXACT_TEST_DIGEST,
            b56_certificate_reconstructed=True,
            b93_certificate_reconstructed=True,
        ),
        lattice=LatticeLedger(
            basis=LATTICE_BASIS,
            gram=LATTICE_GRAM,
            vertical_generator=VERTICAL_GENERATOR,
            determinant=LATTICE_DETERMINANT,
            absolute_determinant=abs(LATTICE_DETERMINANT),
            lattice_index=abs(LATTICE_DETERMINANT),
            horizontal_rank=2,
            full_rank=3,
            invariant_horizontal_gap=INVARIANT_HORIZONTAL_GAP,
            r1_integer_divisor=R1_INTEGER_DIVISOR,
            launch_support_count=LAUNCH_SUPPORT_COUNT,
            launch_shear_count=LAUNCH_SHEAR_COUNT,
            launch_nonhorizontal_count=LAUNCH_NONHORIZONTAL_COUNT,
            launch_occupied_horizontal_gap=LAUNCH_OCCUPIED_HORIZONTAL_GAP,
            every_launch_projection_in_lattice=True,
            heat_preserves_mode=True,
            leray_preserves_output_mode=True,
            convolution_uses_mode_addition=True,
        ),
        launch=LaunchShearLedger(
            support_count=LAUNCH_SUPPORT_COUNT,
            field_digest=LAUNCH_FIELD_DIGEST,
            shear_count=LAUNCH_SHEAR_COUNT,
            shear_digest=LAUNCH_SHEAR_DIGEST,
            shear_a=LAUNCH_SHEAR_A,
            shear_d=LAUNCH_SHEAR_D,
            horizontal_components_only=True,
            mean_zero=True,
            no_other_horizontal_mean_modes=True,
        ),
        factors=SplitAndFactorLedger(
            symmetric_q_denominator=2,
            output_derivative_constant=1,
            shear_self_interaction_zero=True,
            mean_of_cross_interaction_zero=True,
            shear_qq_equation_factor=1,
            complement_cross_equation_factor=2,
            complement_qq_equation_factor=1,
            a_dissipation_factor=1,
            a_forcing_factor=2,
            d_dissipation_factor=1,
            d_forcing_factor=4,
            r_a_r1_factor=2,
            r_d_r_factor=2,
            r_r_r1_factor=2,
            d_output_square_triangle_factor=2,
            d_ordered_slot_factor=2,
            r_from_r2_divisor=INVARIANT_HORIZONTAL_GAP,
            r1_from_r2_divisor=R1_INTEGER_DIVISOR,
            a_r_bracket_denominator=A_R_BRACKET_DENOMINATOR,
            d_bracket_numerator=D_BRACKET_NUMERATOR,
            d_bracket_denominator=D_BRACKET_DENOMINATOR,
        ),
        general_gate=GeneralGateLedger(
            c_lower=Fraction(0),
            c_upper=Fraction(1),
            c_interval_open=True,
            formula=GENERAL_GATE_FORMULA,
            formula_digest=GENERAL_GATE_FORMULA_DIGEST,
            strict_return_required=True,
            r_nonincreasing_under_gate=True,
            integrated_r2_cap_numerator=1,
            first_exit_uses_strict_return=True,
        ),
        box=BoxCorollaryLedger(
            c_value=BOX_C,
            a_bound=BOX_A,
            d_bound=BOX_D,
            r_bound=BOX_R,
            bounds_are_inclusive=True,
            a_max=BOX_A_MAX,
            d_max=BOX_D_MAX,
            r_max=BOX_R,
            return_consumption=BOX_RETURN_CONSUMPTION,
            full_gate_left=BOX_FULL_GATE_LEFT,
            strict_margin=BOX_STRICT_MARGIN,
        ),
        smoothing=CutoffSmoothingLedger(
            cutoff_restricts_output_modes=True,
            compact_interval_strictly_inside_maximal_interval=True,
            parabolic_smoothing_gives_absolute_polynomial_sums=True,
            coefficient_magnitude_upper_dini_used=True,
            nonlinear_majorants_nonnegative_and_nested=True,
            inequalities_integrated_before_cutoff_limit=True,
            monotone_convergence_used=True,
            infinite_sum_differentiated_at_handoff=False,
            d_has_independent_partial_sum=True,
            d_output_weight=1,
            d_heat_weight=3,
            d_forcing_factor=4,
            wiener_continuous_a_d_r_traces_required=True,
            positive_time_analytic_handoff=True,
            epsilon_first_exit_used=True,
            strict_gate_preserved_by_continuity=True,
            d_continuous_on_smoothed_interval=True,
            handoff_limit_only_in_integrated_form=True,
        ),
        restart=RestartLedger(
            general_norm_formula=GENERAL_RESTART_NORM_FORMULA,
            general_restart_gate=GENERAL_RESTART_GATE,
            total_wiener_norm_cap=RESTART_NORM_CAP,
            reciprocal_e_upper=RECIPROCAL_E_UPPER,
            restart_horizon=RESTART_HORIZON,
            beta_squared_cap=RESTART_BETA_SQUARED_CAP,
            heat_center_norm_factor=1,
            error_ball_radius_factor=1,
            candidate_norm_factor=2,
            self_map_and_lipschitz_multiplier=4,
            squared_contraction_ratio=RESTART_SQUARED_RATIO,
            strict_margin=RESTART_STRICT_MARGIN,
            common_interval_for_every_trajectory_time=True,
            local_wiener_uniqueness_on_overlap=True,
            restart_extends_same_mild_solution=True,
        ),
        scope=ScopeLedger(
            conditional_lattice_basin_only=True,
            b56_or_b93_entry_proved=False,
            bridge_trajectory_validated=False,
            support_outside_lattice_covered=False,
            finite_retained_grid_is_full_tail=False,
            arbitrary_data_regularity_proved=False,
            blowup_or_singularity_result=False,
            clay_solution_claimed=False,
            nonclaims=NONCLAIMS,
        ),
    )


def test_b95_certificate_reconstructs_conditional_basin() -> None:
    certificate = _certificate()
    replay = LatticeShearWienerBasinCertificate.model_validate_json(certificate.model_dump_json())
    assert replay == certificate
    assert certificate.launch.shear_a == Fraction(22, 9)
    assert certificate.launch.shear_d == Fraction(26, 9)
    assert certificate.box.strict_margin == BOX_STRICT_MARGIN
    assert certificate.restart.strict_margin == RESTART_STRICT_MARGIN


def test_b95_proof_records_executable_scope() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        SOURCE_B56_PROOF_DIGEST,
        SOURCE_B56_TEST_DIGEST,
        SOURCE_B93_PROOF_DIGEST,
        SOURCE_B93_TEST_DIGEST,
        SOURCE_EXACT_TEST_DIGEST,
        "Gamma=span_Z{(-46,9,0),(9,46,0),(0,0,1)}",
        "A_shear(0)=22/9<3",
        "D_shear(0)=26/9<4",
        "Wiener-continuous traces",
        "No derivative of an infinite coefficient sum",
        "h_*=1/1000",
        "12K^2h_*<1",
        "20503/132250",
        "does not prove that B56 or B93 enters the basin",
        "Clay Millennium problem",
    )
    for phrase in required_phrases:
        assert phrase in proof


def test_models_are_strict_frozen_and_forbid_extra_fields() -> None:
    certificate = _certificate()
    ledger_types = (
        SourceLocks,
        LatticeLedger,
        LaunchShearLedger,
        SplitAndFactorLedger,
        GeneralGateLedger,
        BoxCorollaryLedger,
        CutoffSmoothingLedger,
        RestartLedger,
        ScopeLedger,
        LatticeShearWienerBasinCertificate,
    )
    assert all(ledger_type.model_config.get("strict") is True for ledger_type in ledger_types)
    assert all(ledger_type.model_config.get("frozen") is True for ledger_type in ledger_types)
    assert all(ledger_type.model_config.get("extra") == "forbid" for ledger_type in ledger_types)
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        LatticeShearWienerBasinCertificate.model_validate(
            {**_model_payload(certificate), "unexpected": True}
        )


def test_source_lattice_and_launch_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_source = certificate.sources.model_copy(update={"proof_digest": "0" * 64})
    with pytest.raises(ValidationError, match="proof or a locked source packet"):
        SourceLocks.model_validate(_model_payload(forged_source))

    forged_gap = certificate.lattice.model_copy(
        update={"invariant_horizontal_gap": B80_CENTER_OCCUPIED_HORIZONTAL_GAP}
    )
    with pytest.raises(ValidationError, match="lattice rank, gap, or launch screen"):
        LatticeLedger.model_validate(_model_payload(forged_gap))

    forged_determinant = certificate.lattice.model_copy(
        update={"determinant": -INVARIANT_HORIZONTAL_GAP + 1, "absolute_determinant": 2_196}
    )
    with pytest.raises(ValidationError, match="lattice rank, gap, or launch screen"):
        LatticeLedger.model_validate(_model_payload(forged_determinant))

    forged_shear = certificate.launch.model_copy(
        update={"shear_a": Fraction(20, 9), "shear_digest": "1" * 64}
    )
    with pytest.raises(ValidationError, match="exact B56 launch shear"):
        LaunchShearLedger.model_validate(_model_payload(forged_shear))


def test_factor_and_gap_conversion_forgeries_are_rejected() -> None:
    factors = _certificate().factors
    for field_name, forged_value in (
        ("a_forcing_factor", 1),
        ("d_forcing_factor", 2),
        ("r_r_r1_factor", 1),
        ("d_output_square_triangle_factor", 1),
        ("r_from_r2_divisor", B80_CENTER_OCCUPIED_HORIZONTAL_GAP),
        ("r1_from_r2_divisor", 47),
        ("a_r_bracket_denominator", 24),
    ):
        forged = factors.model_copy(update={field_name: forged_value})
        with pytest.raises(ValidationError):
            SplitAndFactorLedger.model_validate(_model_payload(forged))


def test_general_gate_and_box_forgeries_are_rejected() -> None:
    certificate = _certificate()
    forged_formula = certificate.general_gate.model_copy(update={"formula_digest": "0" * 64})
    with pytest.raises(ValidationError, match="general c-gate formula"):
        GeneralGateLedger.model_validate(_model_payload(forged_formula))

    for field_name in ("a_max", "d_max", "return_consumption", "full_gate_left", "strict_margin"):
        forged_box = certificate.box.model_copy(
            update={field_name: getattr(certificate.box, field_name) + Fraction(1, 10**6)}
        )
        with pytest.raises(ValidationError, match="box arithmetic or strict margin"):
            BoxCorollaryLedger.model_validate(_model_payload(forged_box))


def test_smoothing_restart_and_scope_forgeries_are_rejected() -> None:
    certificate = _certificate()
    for field_name, forged_value in (
        ("cutoff_restricts_output_modes", False),
        ("infinite_sum_differentiated_at_handoff", True),
        ("d_has_independent_partial_sum", False),
        ("wiener_continuous_a_d_r_traces_required", False),
        ("epsilon_first_exit_used", False),
    ):
        forged_smoothing = certificate.smoothing.model_copy(update={field_name: forged_value})
        with pytest.raises(ValidationError):
            CutoffSmoothingLedger.model_validate(_model_payload(forged_smoothing))

    for field_name in (
        "total_wiener_norm_cap",
        "restart_horizon",
        "squared_contraction_ratio",
        "strict_margin",
    ):
        forged_restart = certificate.restart.model_copy(
            update={field_name: getattr(certificate.restart, field_name) + Fraction(1, 10**6)}
        )
        with pytest.raises(ValidationError, match="uniform Wiener restart"):
            RestartLedger.model_validate(_model_payload(forged_restart))

    forged_scope = certificate.scope.model_copy(update={"nonclaims": NONCLAIMS[:-1]})
    with pytest.raises(ValidationError, match="scope or nonclaims"):
        ScopeLedger.model_validate(_model_payload(forged_scope))
