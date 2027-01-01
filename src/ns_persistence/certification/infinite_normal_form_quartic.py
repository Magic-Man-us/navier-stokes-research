from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, TypeAdapter, model_validator

from ns_persistence.certification.degree_three_storage import (
    EXPECTED_LAUNCH_DIGEST,
    EXPECTED_LAUNCH_SUPPORT_COUNT,
    FIRST_PARTNER_MODE,
    LOW_MODE,
    PAIR_HEAT_RATE,
    SECOND_PARTNER_MODE,
    TARGET_RATE,
    TARGET_VECTOR,
    B148DegreeThreeStorageCertificate,
)
from ns_persistence.certification.degree_three_storage import (
    EXPECTED_MATHEMATICAL_DIGEST as B148_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.first_feedback import (
    T4,
    TARGET_MODE,
    _add_modes,
    _bilinear_value,
    _canonical_digest,
    _mode_squared,
    _vector_add,
)
from ns_persistence.certification.tail_allowance import (
    DYNAMIC_TRANSVERSE_X_CAP,
    LAUNCH_L2_LOWER,
    _field_digest,
)
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    PositiveInteger,
    Sha256Digest,
    SymbolicTimeDegree,
)

SCHEMA_VERSION: Literal["b149-infinite-normal-form-quartic-v1"] = (
    "b149-infinite-normal-form-quartic-v1"
)
OUTCOME: Literal["infinite_explicit_cubic_storage_scalar_energy_obstruction"] = (
    "infinite_explicit_cubic_storage_scalar_energy_obstruction"
)
EXPECTED_MATHEMATICAL_DIGEST = "60c9abfc936a37ccb15eef40ec1b6bb927dadcd4254004b1a873bf96703264d2"

FIRST_PARAMETER = 1
SECOND_PARAMETER = 2
RESONANT_PARAMETER = -1
FIRST_RATE: FourierHeatRate = 2_970_350
SECOND_RATE: FourierHeatRate = 2_970_358
THIRD_PARTNER_MODE: FourierMode = (-338, 1_690, -3)
TARGET_NORM_INTEGER_CEILING: PositiveInteger = 1_724
PARTNER_NORM_INTEGER_CEILING: PositiveInteger = 1_724
TENSOR_NORM_INTEGER_CAP: PositiveInteger = 11_888_704
INVERSE_SQUARE_SUM_UPPER = Fraction(484, 147)
PHYSICAL_AMPLITUDE: PositiveInteger = 251

type BlockParameter = Annotated[int, Strict(), Field(description="Cubic heat-block index")]
type RatePolynomial = tuple[ExactRational, ExactRational, ExactRational]
type RawQuadraticOutput = tuple[FourierMode, ExactGaussianFourierVector]
type QuadraticOutputMap = dict[FourierMode, ExactGaussianFourierVector]

EXACT_FIELD_ADAPTER: TypeAdapter[ExactGaussianFourierField] = TypeAdapter(
    ExactGaussianFourierField,
    config=ConfigDict(strict=True),
)

ZERO = Fraction(0)
ZERO_GAUSSIAN = ZERO, ZERO
ZERO_VECTOR: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)
NEGATIVE_REAL_TRANSVERSE_VECTOR: ExactGaussianFourierVector = (
    (Fraction(-1_690), ZERO),
    (Fraction(-338), ZERO),
    ZERO_GAUSSIAN,
)
EXPECTED_SECOND_OUTPUT: ExactGaussianFourierVector = (
    (ZERO, Fraction(5_019_881_360)),
    (ZERO, Fraction(1_003_976_272)),
    ZERO_GAUSSIAN,
)
EXPECTED_FIRST_OUTPUT: ExactGaussianFourierVector = (
    (Fraction(14_910_774_478_387_840), ZERO),
    (Fraction(2_982_154_895_677_568), ZERO),
    ZERO_GAUSSIAN,
)
EXPECTED_TARGET_OUTPUT: ExactGaussianFourierVector = (
    (ZERO, Fraction(-44_290_129_507_232_450_216_960)),
    (ZERO, Fraction(-8_858_025_901_446_490_043_392)),
    ZERO_GAUSSIAN,
)


class InfiniteNormalFormQuarticError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class ExactPolynomialHeatAtom(_FrozenCertificateModel):
    rate: FourierHeatRate
    time_degree: SymbolicTimeDegree
    coefficient: ExactRational


class B149SourceReplayLedger(_FrozenCertificateModel):
    b148_schema_version: Literal["b148-degree-three-storage-v1"]
    b148_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    launch_energy_strict_lower: PositiveInteger
    b146_signed_cap: ExactRational
    every_explicit_family_partner_absent_from_launch: Literal[True]
    predecessor_certificate_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_sources(self: Self) -> Self:
        expected = (
            "b148-degree-three-storage-v1",
            B148_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            LAUNCH_L2_LOWER**2,
            DYNAMIC_TRANSVERSE_X_CAP,
        )
        observed = (
            self.b148_schema_version,
            self.b148_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
            self.launch_energy_strict_lower,
            self.b146_signed_cap,
        )
        if observed != expected:
            raise ValueError("the attached B148 or B56 evidence drifted")
        return self


class HeatBlockNormalFormLedger(_FrozenCertificateModel):
    target_rate: FourierHeatRate
    pair_rate: FourierHeatRate
    family_rate_coefficients: RatePolynomial
    rate_offset_coefficients: RatePolynomial
    first_parameter: BlockParameter
    first_rate: FourierHeatRate
    first_atoms: tuple[ExactPolynomialHeatAtom, ...]
    second_parameter: BlockParameter
    second_rate: FourierHeatRate
    second_atoms: tuple[ExactPolynomialHeatAtom, ...]
    resonant_parameter: BlockParameter
    resonant_rate: FourierHeatRate
    resonant_atoms: tuple[ExactPolynomialHeatAtom, ...]
    excluded_resonant_parameter: BlockParameter
    every_stored_block_has_zero_initial_value: Literal[True]
    every_stored_block_solves_h_prime_plus_a_h_equals_g: Literal[True]
    only_admissible_resonant_parameter_is_negative_one: Literal[True]
    all_block_coefficients_are_nonnegative_functions: Literal[True]
    integral_representation: Literal["h_n(s)=integral_0^s exp(-A_n(s-r))*g(r)dr"]
    block_upper_bound: Literal["0<=h_n(s)<=T4/A_n<=T4/n^2"]

    @model_validator(mode="after")
    def reconstructs_heat_blocks(self: Self) -> Self:
        if (self.target_rate, self.pair_rate) != (TARGET_RATE, PAIR_HEAT_RATE):
            raise ValueError("the inherited q/g heat rates drifted")
        if self.family_rate_coefficients != (
            Fraction(2),
            Fraction(2),
            Fraction(PAIR_HEAT_RATE),
        ):
            raise ValueError("the family heat polynomial drifted")
        if self.rate_offset_coefficients != (
            Fraction(2),
            Fraction(2),
            Fraction(2),
        ):
            raise ValueError("the heat-rate offset polynomial drifted")
        if (
            self.first_parameter,
            self.first_rate,
            self.second_parameter,
            self.second_rate,
            self.resonant_parameter,
            self.resonant_rate,
            self.excluded_resonant_parameter,
        ) != (
            FIRST_PARAMETER,
            FIRST_RATE,
            SECOND_PARAMETER,
            SECOND_RATE,
            RESONANT_PARAMETER,
            PAIR_HEAT_RATE,
            0,
        ):
            raise ValueError("the representative heat-block indices drifted")
        expected_first = _nonresonant_atoms(FIRST_PARAMETER)
        expected_second = _nonresonant_atoms(SECOND_PARAMETER)
        expected_resonant = (
            ExactPolynomialHeatAtom(
                rate=TARGET_RATE,
                time_degree=0,
                coefficient=Fraction(1, 4),
            ),
            ExactPolynomialHeatAtom(
                rate=PAIR_HEAT_RATE,
                time_degree=0,
                coefficient=Fraction(-1, 4),
            ),
            ExactPolynomialHeatAtom(
                rate=PAIR_HEAT_RATE,
                time_degree=1,
                coefficient=Fraction(-1, 2),
            ),
        )
        if (
            self.first_atoms,
            self.second_atoms,
            self.resonant_atoms,
        ) != (expected_first, expected_second, expected_resonant):
            raise ValueError("a stored heat-block solution drifted")
        expected_g = _g_atoms()
        for rate, atoms in (
            (self.first_rate, self.first_atoms),
            (self.second_rate, self.second_atoms),
            (self.resonant_rate, self.resonant_atoms),
        ):
            if _initial_value(atoms) != 0:
                raise ValueError("a block coefficient lost its zero initial value")
            if _polynomial_heat_ode(atoms, rate) != expected_g:
                raise ValueError("a block coefficient lost its normal-form ODE")
        if not _generic_block_algebra_holds():
            raise ValueError("the all-index heat-block algebra failed")
        return self


class InfiniteFamilyConvergenceLedger(_FrozenCertificateModel):
    index_dimension: Literal[1]
    parameter_set: Literal["nonzero integers"]
    block_modes: Literal["e, n*e, k0-(n+1)*e"]
    target_norm_integer_ceiling: PositiveInteger
    partner_norm_integer_ceiling: PositiveInteger
    symmetrized_fixed_output_identity: Literal["S_r=-i*P_r[((r dot x)*y)+((r dot y)*x)]"]
    symmetrized_fixed_output_constant: PositiveInteger
    complete_hermitian_orbit_constant: PositiveInteger
    tensor_norm_integer_cap: PositiveInteger
    nonzero_integer_inverse_square_sum_upper: ExactRational
    h0_over_t4_strict_upper: PositiveInteger
    h1_over_t4_strict_upper: PositiveInteger
    hs_over_t4_strict_upper: PositiveInteger
    quartic_prefactor_over_tensor_t4_strict_upper: PositiveInteger
    fixed_output_coefficient_bound_used: Literal["|Q_j(u,u)|<=|j|E"]
    endpoint_majorant: Literal["M3*H0*E^(3/2)"]
    quartic_derivative_majorant: Literal["5*M3*T4*E^2"]
    truncation_scheme: Literal["J_R={n!=0:A_n<=R}"]
    endpoint_tail_mechanism: Literal["Cauchy-Schwarz tails in two l2 subsequences"]
    cubic_tail_mechanism: Literal["same l2 tails with g=h_prime+A_n*h"]
    quartic_tail_mechanism: Literal["H0, H1, Hs weighted l2 tails plus dominated convergence"]
    finite_mode_chain_rule_basis: Literal[
        "each Fourier coefficient is absolutely continuous by |Q_j|<=|j|E"
    ]
    heat_rate_dominates_parameter_square: Literal[True]
    partner_rate_dominated_by_block_rate: Literal[True]
    leray_hopf_energy_majorizes_limit_integrand: Literal[True]
    endpoint_series_absolutely_converges_on_l2: Literal[True]
    cubic_tail_converges_by_cauchy_schwarz: Literal[True]
    quartic_derivative_tails_converge_in_l1: Literal[True]
    finite_cylinder_chain_rules_pass_to_the_limit: Literal[True]
    explicit_family_cancelled_by_infinite_normal_form: Literal[True]
    other_full_lattice_cubic_families_owned: Literal[False]

    @model_validator(mode="after")
    def reconstructs_convergence_constants(self: Self) -> Self:
        if (
            self.target_norm_integer_ceiling,
            self.partner_norm_integer_ceiling,
        ) != (TARGET_NORM_INTEGER_CEILING, PARTNER_NORM_INTEGER_CEILING):
            raise ValueError("a Fourier norm ceiling drifted")
        if TARGET_NORM_INTEGER_CEILING**2 <= TARGET_RATE:
            raise ValueError("the target norm ceiling is no longer outward")
        if PARTNER_NORM_INTEGER_CEILING**2 <= _mode_squared(FIRST_PARTNER_MODE):
            raise ValueError("the partner norm ceiling is no longer outward")
        expected_tensor_cap = (
            self.complete_hermitian_orbit_constant
            * self.target_norm_integer_ceiling
            * self.partner_norm_integer_ceiling
        )
        if (
            self.symmetrized_fixed_output_constant,
            self.complete_hermitian_orbit_constant,
        ) != (2, 4):
            raise ValueError("a symmetrized tensor constant drifted")
        if self.tensor_norm_integer_cap != expected_tensor_cap:
            raise ValueError("the uniform cubic tensor cap drifted")
        if self.nonzero_integer_inverse_square_sum_upper != INVERSE_SQUARE_SUM_UPPER:
            raise ValueError("the inverse-square series bound drifted")
        if not INVERSE_SQUARE_SUM_UPPER < 4:
            raise ValueError("the H1 series no longer fits below four")
        if (
            self.h0_over_t4_strict_upper,
            self.h1_over_t4_strict_upper,
            self.hs_over_t4_strict_upper,
            self.quartic_prefactor_over_tensor_t4_strict_upper,
        ) != (1, 2, 2, 5):
            raise ValueError("an infinite-family norm bound drifted")
        if self.quartic_prefactor_over_tensor_t4_strict_upper != (
            self.h0_over_t4_strict_upper
            + self.h1_over_t4_strict_upper
            + self.hs_over_t4_strict_upper
        ):
            raise ValueError("the quartic derivative prefactor does not reconstruct")
        if not _one_dimensional_limit_bounds_hold():
            raise ValueError("the infinite-family limit bounds failed")
        return self


class QuarticLadderLedger(_FrozenCertificateModel):
    low_mode: FourierMode
    third_partner_mode: FourierMode
    second_output_mode: FourierMode
    first_output_mode: FourierMode
    target_mode: FourierMode
    target_rate: FourierHeatRate
    low_vector: ExactGaussianFourierVector
    third_partner_vector: ExactGaussianFourierVector
    second_output_coefficient: ExactGaussianFourierVector
    first_output_coefficient: ExactGaussianFourierVector
    target_output_coefficient: ExactGaussianFourierVector
    generated_pair_sum_modes: tuple[FourierMode, ...]
    raw_nonzero_quadratic_outputs: tuple[RawQuadraticOutput, ...]
    outer_replacement_has_no_admissible_parameter: Literal[True]
    inner_vertical_replacement_parameter: Literal[2]
    inner_vertical_generated_coefficient_zero: Literal[True]
    partner_replacement_parameters: tuple[BlockParameter, BlockParameter]
    negative_one_target_not_generated: Literal[True]
    selected_second_output_generated: Literal[True]
    quartic_terminal_pairing: PositiveInteger
    physical_amplitude: PositiveInteger
    physical_energy: PositiveInteger
    physical_enstrophy: PositiveInteger
    physical_quartic_remainder: PositiveInteger
    quartic_over_h1_energy: ExactRational
    twice_enstrophy_over_energy: ExactRational
    b147_quadratic_residual_zero: Literal[True]
    b148_quadratic_storage_residual_zero: Literal[True]
    uncancelled_explicit_cubic_residual_zero: Literal[True]
    every_other_explicit_cubic_block_quartic_residual_zero: Literal[True]
    only_selected_block_quartic_residual_survives: Literal[True]
    physical_hermitian_normalization_replayed: Literal[True]

    @model_validator(mode="after")
    def replays_complete_ladder_witness(self: Self) -> Self:
        if (
            self.low_mode,
            self.third_partner_mode,
            self.second_output_mode,
            self.first_output_mode,
            self.target_mode,
        ) != (
            LOW_MODE,
            THIRD_PARTNER_MODE,
            SECOND_PARTNER_MODE,
            FIRST_PARTNER_MODE,
            TARGET_MODE,
        ):
            raise ValueError("a quartic ladder mode drifted")
        if self.low_vector != TARGET_VECTOR:
            raise ValueError("the quartic ladder low vector drifted")
        if self.third_partner_vector != NEGATIVE_REAL_TRANSVERSE_VECTOR:
            raise ValueError("the quartic ladder third vector drifted")
        second = _ordered_pair_sum(
            self.low_mode,
            self.low_vector,
            self.third_partner_mode,
            self.third_partner_vector,
        )
        first = _ordered_pair_sum(
            self.low_mode,
            self.low_vector,
            self.second_output_mode,
            second,
        )
        target = _ordered_pair_sum(
            self.low_mode,
            self.low_vector,
            self.first_output_mode,
            first,
        )
        if (
            self.second_output_coefficient,
            self.first_output_coefficient,
            self.target_output_coefficient,
        ) != (second, first, target):
            raise ValueError("the three exact quartic ladder levels drifted")
        if (second, first, target) != (
            EXPECTED_SECOND_OUTPUT,
            EXPECTED_FIRST_OUTPUT,
            EXPECTED_TARGET_OUTPUT,
        ):
            raise ValueError("a frozen quartic ladder coefficient drifted")
        if self.target_rate != _mode_squared(self.target_mode):
            raise ValueError("the quartic ladder target rate drifted")
        terminal_pairing = _positive_integer(-target[0][1])
        if self.quartic_terminal_pairing != terminal_pairing:
            raise ValueError("the quartic terminal pairing drifted")
        if terminal_pairing != 1_690 * self.target_rate**3:
            raise ValueError("the quartic terminal pairing lost its closed form")
        generated_modes = _generated_witness_pair_sum_modes()
        if self.generated_pair_sum_modes != generated_modes:
            raise ValueError("the raw witness pair-sum support drifted")
        if self.raw_nonzero_quadratic_outputs != _raw_witness_quadratic_outputs():
            raise ValueError("a raw witness quadratic coefficient drifted")
        if self.partner_replacement_parameters != (-1, 1):
            raise ValueError("the partner-replacement parameters drifted")
        expected_energy = 4 * self.target_rate * self.physical_amplitude**2
        expected_enstrophy = (
            2 * self.target_rate * self.physical_amplitude**2 * (self.target_rate + 10)
        )
        expected_remainder = terminal_pairing * self.physical_amplitude**4
        expected_ratio = Fraction(845, 2) * self.target_rate**2 * self.physical_amplitude**2
        if (
            self.physical_amplitude,
            self.physical_energy,
            self.physical_enstrophy,
            self.physical_quartic_remainder,
            self.quartic_over_h1_energy,
            self.twice_enstrophy_over_energy,
        ) != (
            PHYSICAL_AMPLITUDE,
            expected_energy,
            expected_enstrophy,
            expected_remainder,
            expected_ratio,
            Fraction(self.target_rate + 10),
        ):
            raise ValueError("the physical quartic witness scaling drifted")
        if not _complete_witness_residual_is_isolated():
            raise ValueError("another residual survives on the quartic witness")
        return self


class QuarticScalarObstructionLedger(_FrozenCertificateModel):
    initial_window: ExactRational
    h1_polynomial_lower_coefficient: ExactRational
    integrating_factor_integral_lower: ExactRational
    terminal_retention_lower: ExactRational
    beta_endpoint_strict_lower: ExactRational
    launch_energy_strict_lower: PositiveInteger
    signed_cost_strict_lower: ExactRational
    b146_signed_cap: ExactRational
    signed_cost_gap: ExactRational
    admissible_initial_multiplier_is_nonnegative: Literal[True]
    low_mode_only_all_storage_residual_zero: Literal[True]
    infinite_explicit_family_scalar_energy_comparison_obstructed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_quartic_comparison(self: Self) -> Self:
        comparison_rate = TARGET_RATE + 10
        expected_window = Fraction(1, 2 * comparison_rate)
        expected_h_coefficient = 1 - TARGET_RATE * expected_window
        expected_integral = expected_window**3 / 24 - expected_window**4 / 48
        expected_retention = 1 - 2 * (T4 - expected_window)
        ladder_ratio = Fraction(845, 2) * TARGET_RATE**2 * PHYSICAL_AMPLITUDE**2
        expected_beta = (
            ladder_ratio * expected_h_coefficient * expected_integral * expected_retention
        )
        expected_cost = expected_beta * self.launch_energy_strict_lower
        expected_gap = expected_cost - self.b146_signed_cap
        if (
            self.initial_window,
            self.h1_polynomial_lower_coefficient,
            self.integrating_factor_integral_lower,
            self.terminal_retention_lower,
            self.beta_endpoint_strict_lower,
            self.signed_cost_strict_lower,
            self.signed_cost_gap,
        ) != (
            expected_window,
            expected_h_coefficient,
            expected_integral,
            expected_retention,
            expected_beta,
            expected_cost,
            expected_gap,
        ):
            raise ValueError("the exact quartic scalar comparison drifted")
        if expected_gap <= 0:
            raise ValueError("the quartic obstruction no longer exceeds B146")
        if not _low_mode_only_residual_is_zero():
            raise ValueError("the low-mode retention witness gained a storage residual")
        return self


class B149TruthLedger(_FrozenCertificateModel):
    infinite_explicit_cubic_normal_form_legal_on_energy_space: Literal[True]
    explicit_cubic_family_cancelled: Literal[True]
    quartic_remainder_time_integrable: Literal[True]
    infinite_explicit_family_scalar_energy_comparison_obstructed: Literal[True]
    complete_cubic_remainder_cancelled: Literal[False]
    degree_four_storage_improvement_proved: Literal[False]
    generating_function_improvement_proved: Literal[False]
    reachable_set_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B149InfiniteNormalFormQuarticCertificate(_FrozenCertificateModel):
    schema_version: Literal["b149-infinite-normal-form-quartic-v1"]
    outcome: Literal["infinite_explicit_cubic_storage_scalar_energy_obstruction"]
    source: B149SourceReplayLedger
    heat_blocks: HeatBlockNormalFormLedger
    infinite_family: InfiniteFamilyConvergenceLedger
    quartic_ladder: QuarticLadderLedger
    quartic_obstruction: QuarticScalarObstructionLedger
    truth: B149TruthLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        expected_digest = _mathematical_digest(
            self.source,
            self.heat_blocks,
            self.infinite_family,
            self.quartic_ladder,
            self.quartic_obstruction,
            self.truth,
        )
        if self.mathematical_digest != expected_digest:
            raise ValueError("the B149 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B149 mathematical digest drifted to {self.mathematical_digest}"
            )
        if self.source.launch_energy_strict_lower != (
            self.quartic_obstruction.launch_energy_strict_lower
        ):
            raise ValueError("the quartic energy bracket detached from B148")
        if not self.quartic_ladder.physical_energy < self.source.launch_energy_strict_lower:
            raise ValueError("the quartic ladder witness left the attached energy ball")
        if self.source.b146_signed_cap != self.quartic_obstruction.b146_signed_cap:
            raise ValueError("the quartic threshold detached from B146")
        return self


def _positive_integer(value: ExactRational) -> PositiveInteger:
    if value.denominator != 1 or value <= 0:
        raise InfiniteNormalFormQuarticError("an expected positive-integer coefficient drifted")
    return value.numerator


def _block_rate(parameter: BlockParameter) -> FourierHeatRate:
    return TARGET_RATE + 2 * parameter**2 + 2 * parameter + 2


def _g_atoms() -> tuple[ExactPolynomialHeatAtom, ...]:
    return (
        ExactPolynomialHeatAtom(
            rate=TARGET_RATE,
            time_degree=0,
            coefficient=Fraction(1, 2),
        ),
        ExactPolynomialHeatAtom(
            rate=PAIR_HEAT_RATE,
            time_degree=0,
            coefficient=Fraction(-1, 2),
        ),
    )


def _nonresonant_atoms(
    parameter: BlockParameter,
) -> tuple[ExactPolynomialHeatAtom, ...]:
    rate = _block_rate(parameter)
    offset = rate - TARGET_RATE
    pair_offset = rate - PAIR_HEAT_RATE
    if pair_offset == 0:
        raise InfiniteNormalFormQuarticError("a resonant block needs polynomial heat atoms")
    return (
        ExactPolynomialHeatAtom(
            rate=TARGET_RATE,
            time_degree=0,
            coefficient=Fraction(1, 2 * offset),
        ),
        ExactPolynomialHeatAtom(
            rate=PAIR_HEAT_RATE,
            time_degree=0,
            coefficient=Fraction(-1, 2 * pair_offset),
        ),
        ExactPolynomialHeatAtom(
            rate=rate,
            time_degree=0,
            coefficient=Fraction(1, offset * pair_offset),
        ),
    )


def _initial_value(atoms: tuple[ExactPolynomialHeatAtom, ...]) -> ExactRational:
    return sum(
        (atom.coefficient for atom in atoms if atom.time_degree == 0),
        start=Fraction(0),
    )


def _polynomial_heat_ode(
    atoms: tuple[ExactPolynomialHeatAtom, ...],
    linear_rate: FourierHeatRate,
) -> tuple[ExactPolynomialHeatAtom, ...]:
    coefficients: dict[tuple[FourierHeatRate, SymbolicTimeDegree], ExactRational] = {}
    for atom in atoms:
        key = atom.rate, atom.time_degree
        coefficients[key] = coefficients.get(key, Fraction(0)) + (
            (linear_rate - atom.rate) * atom.coefficient
        )
        if atom.time_degree > 0:
            derivative_key = atom.rate, atom.time_degree - 1
            coefficients[derivative_key] = (
                coefficients.get(
                    derivative_key,
                    Fraction(0),
                )
                + atom.time_degree * atom.coefficient
            )
    return tuple(
        ExactPolynomialHeatAtom(
            rate=rate,
            time_degree=degree,
            coefficient=coefficient,
        )
        for (rate, degree), coefficient in sorted(coefficients.items())
        if coefficient != 0
    )


def _generic_block_algebra_holds() -> bool:
    if _block_rate(RESONANT_PARAMETER) != PAIR_HEAT_RATE:
        return False
    if _block_rate(0) != PAIR_HEAT_RATE:
        return False
    if RESONANT_PARAMETER == 0:
        return False
    for parameter in (-4, -3, -2, 1, 2, 3, 4):
        offset = 2 * (parameter**2 + parameter + 1)
        if offset <= 0 or offset - 2 == 0:
            return False
        if (
            _polynomial_heat_ode(
                _nonresonant_atoms(parameter),
                _block_rate(parameter),
            )
            != _g_atoms()
        ):
            return False
    return True


def _ordered_pair_sum(
    left_mode: FourierMode,
    left_value: ExactGaussianFourierVector,
    right_mode: FourierMode,
    right_value: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    return _vector_add(
        _bilinear_value(left_mode, left_value, right_mode, right_value),
        _bilinear_value(right_mode, right_value, left_mode, left_value),
    )


def _complete_witness_residual_is_isolated() -> bool:
    negative_low = (0, 0, -1)
    negative_third = (338, -1_690, 3)
    support = {LOW_MODE, negative_low, THIRD_PARTNER_MODE, negative_third}
    pair_sums = set(_generated_witness_pair_sum_modes())
    raw_outputs = dict(_raw_witness_quadratic_outputs())
    if any(mode in pair_sums for mode in (LOW_MODE, TARGET_MODE, FIRST_PARTNER_MODE)):
        return False
    vertical_parameters = {mode[2] for mode in support if mode[:2] == (0, 0) and mode[2] != 0}
    if vertical_parameters != {-1, 1}:
        return False
    partner_modes = {
        parameter: (
            TARGET_MODE[0],
            TARGET_MODE[1],
            -(parameter + 1),
        )
        for parameter in vertical_parameters
    }
    if partner_modes != {-1: TARGET_MODE, 1: SECOND_PARTNER_MODE}:
        return False
    cubic_support_parameters = {
        parameter for parameter, partner in partner_modes.items() if partner in support
    }
    if cubic_support_parameters:
        return False
    horizontal_partner_parameters = {
        -(mode[2] + 1) for mode in support if mode[:2] == TARGET_MODE[:2]
    }
    if horizontal_partner_parameters != {2}:
        return False
    two_low = _ordered_pair_sum(LOW_MODE, TARGET_VECTOR, LOW_MODE, TARGET_VECTOR)
    if two_low != ZERO_VECTOR:
        return False
    second_output = _ordered_pair_sum(
        LOW_MODE,
        TARGET_VECTOR,
        THIRD_PARTNER_MODE,
        NEGATIVE_REAL_TRANSVERSE_VECTOR,
    )
    if second_output != EXPECTED_SECOND_OUTPUT:
        return False
    expected_nonzero_modes = {
        (-338, 1_690, -4),
        SECOND_PARTNER_MODE,
        (338, -1_690, 2),
        (338, -1_690, 4),
    }
    if set(raw_outputs) != expected_nonzero_modes:
        return False
    if raw_outputs[SECOND_PARTNER_MODE] != EXPECTED_SECOND_OUTPUT:
        return False
    if TARGET_MODE in raw_outputs or FIRST_PARTNER_MODE in raw_outputs:
        return False
    return (0, 0, 2) not in raw_outputs


def _generated_witness_pair_sum_modes() -> tuple[FourierMode, ...]:
    negative_low = (0, 0, -1)
    negative_third = (338, -1_690, 3)
    support = {LOW_MODE, negative_low, THIRD_PARTNER_MODE, negative_third}
    return tuple(sorted({_add_modes(left, right) for left in support for right in support}))


def _raw_witness_quadratic_outputs() -> tuple[RawQuadraticOutput, ...]:
    negative_low: FourierMode = (0, 0, -1)
    negative_third: FourierMode = (338, -1_690, 3)
    witness_field: ExactGaussianFourierField = {
        LOW_MODE: TARGET_VECTOR,
        negative_low: TARGET_VECTOR,
        THIRD_PARTNER_MODE: NEGATIVE_REAL_TRANSVERSE_VECTOR,
        negative_third: NEGATIVE_REAL_TRANSVERSE_VECTOR,
    }
    outputs: QuadraticOutputMap = {}
    for left_mode, left_value in witness_field.items():
        for right_mode, right_value in witness_field.items():
            output_mode = _add_modes(left_mode, right_mode)
            outputs[output_mode] = _vector_add(
                outputs.get(output_mode, ZERO_VECTOR),
                _bilinear_value(
                    left_mode,
                    left_value,
                    right_mode,
                    right_value,
                ),
            )
    return tuple((mode, value) for mode, value in sorted(outputs.items()) if value != ZERO_VECTOR)


def _one_dimensional_limit_bounds_hold() -> bool:
    if TENSOR_NORM_INTEGER_CAP != (4 * TARGET_NORM_INTEGER_CEILING * PARTNER_NORM_INTEGER_CEILING):
        return False
    if not INVERSE_SQUARE_SUM_UPPER < 4:
        return False
    for parameter in (-10, -3, -2, -1, 1, 2, 7, 11):
        block_rate = _block_rate(parameter)
        partner_rate = TARGET_RATE + (parameter + 1) ** 2
        if block_rate < parameter**2 or block_rate < partner_rate:
            return False
    return True


def _low_mode_only_residual_is_zero() -> bool:
    negative_low = (0, 0, -1)
    return all(
        value == ZERO_VECTOR
        for value in (
            _ordered_pair_sum(LOW_MODE, TARGET_VECTOR, LOW_MODE, TARGET_VECTOR),
            _ordered_pair_sum(
                negative_low,
                TARGET_VECTOR,
                negative_low,
                TARGET_VECTOR,
            ),
            _ordered_pair_sum(
                LOW_MODE,
                TARGET_VECTOR,
                negative_low,
                TARGET_VECTOR,
            ),
        )
    )


def _build_components() -> tuple[
    B149SourceReplayLedger,
    HeatBlockNormalFormLedger,
    InfiniteFamilyConvergenceLedger,
    QuarticLadderLedger,
    QuarticScalarObstructionLedger,
    B149TruthLedger,
]:
    source = B149SourceReplayLedger(
        b148_schema_version="b148-degree-three-storage-v1",
        b148_mathematical_digest=B148_MATHEMATICAL_DIGEST,
        launch_support_count=EXPECTED_LAUNCH_SUPPORT_COUNT,
        launch_digest=EXPECTED_LAUNCH_DIGEST,
        launch_energy_strict_lower=LAUNCH_L2_LOWER**2,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        every_explicit_family_partner_absent_from_launch=True,
        predecessor_certificate_strictly_revalidated=True,
    )
    heat_blocks = HeatBlockNormalFormLedger(
        target_rate=TARGET_RATE,
        pair_rate=PAIR_HEAT_RATE,
        family_rate_coefficients=(Fraction(2), Fraction(2), Fraction(PAIR_HEAT_RATE)),
        rate_offset_coefficients=(Fraction(2), Fraction(2), Fraction(2)),
        first_parameter=FIRST_PARAMETER,
        first_rate=FIRST_RATE,
        first_atoms=_nonresonant_atoms(FIRST_PARAMETER),
        second_parameter=SECOND_PARAMETER,
        second_rate=SECOND_RATE,
        second_atoms=_nonresonant_atoms(SECOND_PARAMETER),
        resonant_parameter=RESONANT_PARAMETER,
        resonant_rate=PAIR_HEAT_RATE,
        resonant_atoms=(
            ExactPolynomialHeatAtom(
                rate=TARGET_RATE,
                time_degree=0,
                coefficient=Fraction(1, 4),
            ),
            ExactPolynomialHeatAtom(
                rate=PAIR_HEAT_RATE,
                time_degree=0,
                coefficient=Fraction(-1, 4),
            ),
            ExactPolynomialHeatAtom(
                rate=PAIR_HEAT_RATE,
                time_degree=1,
                coefficient=Fraction(-1, 2),
            ),
        ),
        excluded_resonant_parameter=0,
        every_stored_block_has_zero_initial_value=True,
        every_stored_block_solves_h_prime_plus_a_h_equals_g=True,
        only_admissible_resonant_parameter_is_negative_one=True,
        all_block_coefficients_are_nonnegative_functions=True,
        integral_representation="h_n(s)=integral_0^s exp(-A_n(s-r))*g(r)dr",
        block_upper_bound="0<=h_n(s)<=T4/A_n<=T4/n^2",
    )
    infinite_family = InfiniteFamilyConvergenceLedger(
        index_dimension=1,
        parameter_set="nonzero integers",
        block_modes="e, n*e, k0-(n+1)*e",
        target_norm_integer_ceiling=TARGET_NORM_INTEGER_CEILING,
        partner_norm_integer_ceiling=PARTNER_NORM_INTEGER_CEILING,
        symmetrized_fixed_output_identity=("S_r=-i*P_r[((r dot x)*y)+((r dot y)*x)]"),
        symmetrized_fixed_output_constant=2,
        complete_hermitian_orbit_constant=4,
        tensor_norm_integer_cap=TENSOR_NORM_INTEGER_CAP,
        nonzero_integer_inverse_square_sum_upper=INVERSE_SQUARE_SUM_UPPER,
        h0_over_t4_strict_upper=1,
        h1_over_t4_strict_upper=2,
        hs_over_t4_strict_upper=2,
        quartic_prefactor_over_tensor_t4_strict_upper=5,
        fixed_output_coefficient_bound_used="|Q_j(u,u)|<=|j|E",
        endpoint_majorant="M3*H0*E^(3/2)",
        quartic_derivative_majorant="5*M3*T4*E^2",
        truncation_scheme="J_R={n!=0:A_n<=R}",
        endpoint_tail_mechanism="Cauchy-Schwarz tails in two l2 subsequences",
        cubic_tail_mechanism="same l2 tails with g=h_prime+A_n*h",
        quartic_tail_mechanism=("H0, H1, Hs weighted l2 tails plus dominated convergence"),
        finite_mode_chain_rule_basis=(
            "each Fourier coefficient is absolutely continuous by |Q_j|<=|j|E"
        ),
        heat_rate_dominates_parameter_square=True,
        partner_rate_dominated_by_block_rate=True,
        leray_hopf_energy_majorizes_limit_integrand=True,
        endpoint_series_absolutely_converges_on_l2=True,
        cubic_tail_converges_by_cauchy_schwarz=True,
        quartic_derivative_tails_converge_in_l1=True,
        finite_cylinder_chain_rules_pass_to_the_limit=True,
        explicit_family_cancelled_by_infinite_normal_form=True,
        other_full_lattice_cubic_families_owned=False,
    )
    second = _ordered_pair_sum(
        LOW_MODE,
        TARGET_VECTOR,
        THIRD_PARTNER_MODE,
        NEGATIVE_REAL_TRANSVERSE_VECTOR,
    )
    first = _ordered_pair_sum(
        LOW_MODE,
        TARGET_VECTOR,
        SECOND_PARTNER_MODE,
        second,
    )
    target = _ordered_pair_sum(
        LOW_MODE,
        TARGET_VECTOR,
        FIRST_PARTNER_MODE,
        first,
    )
    terminal_pairing = _positive_integer(-target[0][1])
    energy = 4 * TARGET_RATE * PHYSICAL_AMPLITUDE**2
    enstrophy = 2 * TARGET_RATE * PHYSICAL_AMPLITUDE**2 * (TARGET_RATE + 10)
    quartic_remainder = terminal_pairing * PHYSICAL_AMPLITUDE**4
    quartic_ratio = Fraction(845, 2) * TARGET_RATE**2 * PHYSICAL_AMPLITUDE**2
    ladder = QuarticLadderLedger(
        low_mode=LOW_MODE,
        third_partner_mode=THIRD_PARTNER_MODE,
        second_output_mode=SECOND_PARTNER_MODE,
        first_output_mode=FIRST_PARTNER_MODE,
        target_mode=TARGET_MODE,
        target_rate=TARGET_RATE,
        low_vector=TARGET_VECTOR,
        third_partner_vector=NEGATIVE_REAL_TRANSVERSE_VECTOR,
        second_output_coefficient=second,
        first_output_coefficient=first,
        target_output_coefficient=target,
        generated_pair_sum_modes=_generated_witness_pair_sum_modes(),
        raw_nonzero_quadratic_outputs=_raw_witness_quadratic_outputs(),
        outer_replacement_has_no_admissible_parameter=True,
        inner_vertical_replacement_parameter=2,
        inner_vertical_generated_coefficient_zero=True,
        partner_replacement_parameters=(-1, 1),
        negative_one_target_not_generated=True,
        selected_second_output_generated=True,
        quartic_terminal_pairing=terminal_pairing,
        physical_amplitude=PHYSICAL_AMPLITUDE,
        physical_energy=energy,
        physical_enstrophy=enstrophy,
        physical_quartic_remainder=quartic_remainder,
        quartic_over_h1_energy=quartic_ratio,
        twice_enstrophy_over_energy=Fraction(TARGET_RATE + 10),
        b147_quadratic_residual_zero=True,
        b148_quadratic_storage_residual_zero=True,
        uncancelled_explicit_cubic_residual_zero=True,
        every_other_explicit_cubic_block_quartic_residual_zero=True,
        only_selected_block_quartic_residual_survives=True,
        physical_hermitian_normalization_replayed=True,
    )
    initial_window = Fraction(1, 2 * (TARGET_RATE + 10))
    h_lower_coefficient = 1 - TARGET_RATE * initial_window
    integrating_factor_integral = initial_window**3 / 24 - initial_window**4 / 48
    terminal_retention = 1 - 2 * (T4 - initial_window)
    beta_lower = (
        quartic_ratio * h_lower_coefficient * integrating_factor_integral * terminal_retention
    )
    signed_cost = beta_lower * LAUNCH_L2_LOWER**2
    obstruction = QuarticScalarObstructionLedger(
        initial_window=initial_window,
        h1_polynomial_lower_coefficient=h_lower_coefficient,
        integrating_factor_integral_lower=integrating_factor_integral,
        terminal_retention_lower=terminal_retention,
        beta_endpoint_strict_lower=beta_lower,
        launch_energy_strict_lower=LAUNCH_L2_LOWER**2,
        signed_cost_strict_lower=signed_cost,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        signed_cost_gap=signed_cost - DYNAMIC_TRANSVERSE_X_CAP,
        admissible_initial_multiplier_is_nonnegative=True,
        low_mode_only_all_storage_residual_zero=True,
        infinite_explicit_family_scalar_energy_comparison_obstructed=True,
    )
    truth = B149TruthLedger(
        infinite_explicit_cubic_normal_form_legal_on_energy_space=True,
        explicit_cubic_family_cancelled=True,
        quartic_remainder_time_integrable=True,
        infinite_explicit_family_scalar_energy_comparison_obstructed=True,
        complete_cubic_remainder_cancelled=False,
        degree_four_storage_improvement_proved=False,
        generating_function_improvement_proved=False,
        reachable_set_bound_proved=False,
        b106_entry_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        b95_entry_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )
    return source, heat_blocks, infinite_family, ladder, obstruction, truth


def _mathematical_digest(
    source: B149SourceReplayLedger,
    heat_blocks: HeatBlockNormalFormLedger,
    infinite_family: InfiniteFamilyConvergenceLedger,
    quartic_ladder: QuarticLadderLedger,
    quartic_obstruction: QuarticScalarObstructionLedger,
    truth: B149TruthLedger,
) -> Sha256Digest:
    payload = [
        SCHEMA_VERSION,
        OUTCOME,
        source.model_dump(mode="json"),
        heat_blocks.model_dump(mode="json"),
        infinite_family.model_dump(mode="json"),
        quartic_ladder.model_dump(mode="json"),
        quartic_obstruction.model_dump(mode="json"),
        truth.model_dump(mode="json"),
    ]
    return _canonical_digest(payload)


def _reconstructed_mathematical_digest() -> Sha256Digest:
    return _mathematical_digest(*_build_components())


def _validated_source(
    b148_certificate: B148DegreeThreeStorageCertificate,
    launch: ExactGaussianFourierField,
) -> B149SourceReplayLedger:
    validated = B148DegreeThreeStorageCertificate.model_validate_json(
        b148_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    if (
        len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or _field_digest(validated_launch) != EXPECTED_LAUNCH_DIGEST
    ):
        raise InfiniteNormalFormQuarticError("the supplied B56 launch field drifted")
    target_horizontal = TARGET_MODE[0], TARGET_MODE[1]
    forbidden_horizontals = {
        target_horizontal,
        (-target_horizontal[0], -target_horizontal[1]),
    }
    if any(mode[:2] in forbidden_horizontals for mode in validated_launch):
        raise InfiniteNormalFormQuarticError(
            "an explicit cubic-family partner is present in the B56 launch"
        )
    return B149SourceReplayLedger(
        b148_schema_version=validated.schema_version,
        b148_mathematical_digest=validated.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=_field_digest(validated_launch),
        launch_energy_strict_lower=validated.source.launch_energy_strict_lower,
        b146_signed_cap=validated.source.b146_signed_cap,
        every_explicit_family_partner_absent_from_launch=True,
        predecessor_certificate_strictly_revalidated=True,
    )


def build_b149_infinite_normal_form_quartic_certificate(
    b148_certificate: B148DegreeThreeStorageCertificate,
    launch: ExactGaussianFourierField,
) -> B149InfiniteNormalFormQuarticCertificate:
    source, heat_blocks, infinite_family, ladder, obstruction, truth = _build_components()
    if _validated_source(b148_certificate, launch) != source:
        raise InfiniteNormalFormQuarticError("the supplied B148/B56 source pair drifted")
    return B149InfiniteNormalFormQuarticCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        source=source,
        heat_blocks=heat_blocks,
        infinite_family=infinite_family,
        quartic_ladder=ladder,
        quartic_obstruction=obstruction,
        truth=truth,
        mathematical_digest=_mathematical_digest(
            source,
            heat_blocks,
            infinite_family,
            ladder,
            obstruction,
            truth,
        ),
    )
