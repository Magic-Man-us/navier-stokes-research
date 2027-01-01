from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, TypeAdapter, model_validator

from ns_persistence.certification.first_feedback import (
    T4,
    TARGET_MODE,
    _add_modes,
    _bilinear_value,
    _canonical_digest,
    _mode_squared,
    _vector_add,
)
from ns_persistence.certification.signed_energy_adjoint import (
    EXPECTED_MATHEMATICAL_DIGEST as B147_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.signed_energy_adjoint import (
    B147SignedEnergyAdjointCertificate,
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
)

SCHEMA_VERSION: Literal["b148-degree-three-storage-v1"] = "b148-degree-three-storage-v1"
OUTCOME: Literal["selected_pair_quadratic_storage_scalar_energy_obstruction"] = (
    "selected_pair_quadratic_storage_scalar_energy_obstruction"
)
EXPECTED_MATHEMATICAL_DIGEST = "8011956bdada857d597f809eee39a94c3887ae7413faf23547123944bbe7fc7e"

EXPECTED_LAUNCH_SUPPORT_COUNT: PositiveInteger = 44
EXPECTED_LAUNCH_DIGEST: Sha256Digest = (
    "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
)
TARGET_RATE: FourierHeatRate = 2_970_344
LOW_MODE: FourierMode = (0, 0, 1)
FIRST_PARTNER_MODE: FourierMode = (-338, 1_690, -1)
SECOND_PARTNER_MODE: FourierMode = (-338, 1_690, -2)
PAIR_HEAT_RATE: FourierHeatRate = 2_970_346
SELECTED_CUBIC_HEAT_RATE: FourierHeatRate = 2_970_350
SECOND_CUBIC_HEAT_RATE: FourierHeatRate = 2_970_358
WITNESS_AMPLITUDE: PositiveInteger = 251
NEXT_WITNESS_AMPLITUDE: PositiveInteger = 252

type FamilyParameter = Annotated[int, Strict(), Field(description="Nonzero cubic-family index")]
type HeatRatePolynomial = tuple[ExactRational, ExactRational, ExactRational]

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
TARGET_VECTOR: ExactGaussianFourierVector = (
    (Fraction(-338), ZERO),
    (Fraction(1_690), ZERO),
    ZERO_GAUSSIAN,
)
IMAGINARY_TRANSVERSE_VECTOR: ExactGaussianFourierVector = (
    (ZERO, Fraction(1_690)),
    (ZERO, Fraction(338)),
    ZERO_GAUSSIAN,
)
REAL_TRANSVERSE_VECTOR: ExactGaussianFourierVector = (
    (Fraction(1_690), ZERO),
    (Fraction(338), ZERO),
    ZERO_GAUSSIAN,
)
EXPECTED_INNER_COEFFICIENT: ExactGaussianFourierVector = (
    (Fraction(5_019_881_360), ZERO),
    (Fraction(1_003_976_272), ZERO),
    ZERO_GAUSSIAN,
)
EXPECTED_OUTER_COEFFICIENT: ExactGaussianFourierVector = (
    (ZERO, Fraction(-14_910_774_478_387_840)),
    (ZERO, Fraction(-2_982_154_895_677_568)),
    ZERO_GAUSSIAN,
)


class DegreeThreeStorageError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class ExactHeatAtom(_FrozenCertificateModel):
    rate: FourierHeatRate
    coefficient: ExactRational


class B148SourceReplayLedger(_FrozenCertificateModel):
    b147_schema_version: Literal["b147-signed-energy-adjoint-v1"]
    b147_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    launch_energy_strict_lower: PositiveInteger
    b146_signed_cap: ExactRational
    first_partner_absent_from_launch: Literal[True]
    second_partner_absent_from_launch: Literal[True]
    predecessor_certificate_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_sources(self: Self) -> Self:
        expected = (
            "b147-signed-energy-adjoint-v1",
            B147_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            LAUNCH_L2_LOWER**2,
            DYNAMIC_TRANSVERSE_X_CAP,
        )
        observed = (
            self.b147_schema_version,
            self.b147_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
            self.launch_energy_strict_lower,
            self.b146_signed_cap,
        )
        if observed != expected:
            raise ValueError("the attached B147 or B56 evidence drifted")
        return self


class QuadraticNormalFormLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    target_rate: FourierHeatRate
    low_mode: FourierMode
    partner_mode: FourierMode
    pair_heat_rate: FourierHeatRate
    q_atoms: tuple[ExactHeatAtom, ...]
    g_atoms: tuple[ExactHeatAtom, ...]
    g_initial_value: ExactRational
    g_prime_plus_pair_rate_g_equals_q: Literal[True]
    quadratic_pair_cancelled_on_full_transverse_fiber: Literal[True]
    storage_vanishes_on_frozen_launch: Literal[True]

    @model_validator(mode="after")
    def reconstructs_normal_form(self: Self) -> Self:
        if (self.target_mode, self.low_mode, self.partner_mode) != (
            TARGET_MODE,
            LOW_MODE,
            FIRST_PARTNER_MODE,
        ):
            raise ValueError("the quadratic normal-form modes drifted")
        if _add_modes(self.low_mode, self.partner_mode) != self.target_mode:
            raise ValueError("the quadratic pair no longer reaches the target")
        expected_rates = (
            _mode_squared(self.target_mode),
            _mode_squared(self.low_mode) + _mode_squared(self.partner_mode),
        )
        if (self.target_rate, self.pair_heat_rate) != expected_rates:
            raise ValueError("the quadratic normal-form heat rates drifted")
        expected_q = (ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1)),)
        expected_g = (
            ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1, 2)),
            ExactHeatAtom(rate=PAIR_HEAT_RATE, coefficient=Fraction(-1, 2)),
        )
        if self.q_atoms != expected_q or self.g_atoms != expected_g:
            raise ValueError("the q or g heat atoms drifted")
        if self.g_initial_value != _heat_atom_initial_value(self.g_atoms):
            raise ValueError("the stored initial value of g drifted")
        if _heat_ode_atoms(self.g_atoms, self.pair_heat_rate) != self.q_atoms:
            raise ValueError("g no longer solves its exact normal-form ODE")
        return self


class CubicWitnessLedger(_FrozenCertificateModel):
    first_mode: FourierMode
    second_mode: FourierMode
    inner_output_mode: FourierMode
    target_mode: FourierMode
    first_vector: ExactGaussianFourierVector
    second_vector: ExactGaussianFourierVector
    inner_quadratic_coefficient: ExactGaussianFourierVector
    outer_target_coefficient: ExactGaussianFourierVector
    target_rate: FourierHeatRate
    cubic_terminal_pairing: PositiveInteger
    physical_hermitian_normalization_replayed: Literal[True]

    @model_validator(mode="after")
    def replays_both_bilinear_layers(self: Self) -> Self:
        if (
            self.first_mode,
            self.second_mode,
            self.inner_output_mode,
            self.target_mode,
        ) != (LOW_MODE, SECOND_PARTNER_MODE, FIRST_PARTNER_MODE, TARGET_MODE):
            raise ValueError("the selected cubic witness modes drifted")
        if self.first_vector != TARGET_VECTOR or self.second_vector != IMAGINARY_TRANSVERSE_VECTOR:
            raise ValueError("the selected cubic witness vectors drifted")
        if _add_modes(self.first_mode, self.second_mode) != self.inner_output_mode:
            raise ValueError("the selected inner interaction no longer closes")
        expected_inner = _vector_add(
            _bilinear_value(
                self.first_mode,
                self.first_vector,
                self.second_mode,
                self.second_vector,
            ),
            _bilinear_value(
                self.second_mode,
                self.second_vector,
                self.first_mode,
                self.first_vector,
            ),
        )
        if self.inner_quadratic_coefficient != expected_inner:
            raise ValueError("the exact inner bilinear replay drifted")
        expected_outer = _vector_add(
            _bilinear_value(
                self.first_mode,
                self.first_vector,
                self.inner_output_mode,
                self.inner_quadratic_coefficient,
            ),
            _bilinear_value(
                self.inner_output_mode,
                self.inner_quadratic_coefficient,
                self.first_mode,
                self.first_vector,
            ),
        )
        if self.outer_target_coefficient != expected_outer:
            raise ValueError("the exact outer bilinear replay drifted")
        if self.inner_quadratic_coefficient != EXPECTED_INNER_COEFFICIENT:
            raise ValueError("the selected inner coefficient drifted")
        if self.outer_target_coefficient != EXPECTED_OUTER_COEFFICIENT:
            raise ValueError("the selected outer coefficient drifted")
        if self.target_rate != _mode_squared(self.target_mode):
            raise ValueError("the selected witness target rate drifted")
        expected_pairing = -self.outer_target_coefficient[0][1]
        if self.cubic_terminal_pairing != expected_pairing:
            raise ValueError("the Hermitian terminal pairing drifted")
        if expected_pairing != 1_690 * self.target_rate**2:
            raise ValueError("the cubic terminal coefficient lost its closed form")
        return self


class SelectedPairStorageObstructionLedger(_FrozenCertificateModel):
    amplitude: PositiveInteger
    physical_energy: PositiveInteger
    physical_enstrophy: PositiveInteger
    physical_cubic_remainder: PositiveInteger
    next_integer_amplitude_energy: PositiveInteger
    launch_energy_strict_lower: PositiveInteger
    cubic_over_energy: ExactRational
    twice_enstrophy_over_energy: ExactRational
    initial_window: ExactRational
    g_polynomial_lower_coefficient: ExactRational
    integrating_factor_integral_lower: ExactRational
    terminal_retention_lower: ExactRational
    beta_endpoint_strict_lower: ExactRational
    signed_cost_strict_lower: ExactRational
    b146_signed_cap: ExactRational
    signed_cost_gap: ExactRational
    admissible_initial_multiplier_is_nonnegative: Literal[True]
    low_mode_only_storage_residual_zero: Literal[True]
    selected_pair_storage_scalar_energy_comparison_obstructed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_scalar_comparison(self: Self) -> Self:
        if self.amplitude != WITNESS_AMPLITUDE:
            raise ValueError("the maximal integer witness amplitude drifted")
        expected_energy = 4 * TARGET_RATE * self.amplitude**2
        expected_enstrophy = 2 * TARGET_RATE * self.amplitude**2 * (TARGET_RATE + 5)
        expected_cubic_remainder = 1_690 * TARGET_RATE**2 * self.amplitude**3
        expected_next_energy = 4 * TARGET_RATE * NEXT_WITNESS_AMPLITUDE**2
        if (
            self.physical_energy,
            self.physical_enstrophy,
            self.physical_cubic_remainder,
            self.next_integer_amplitude_energy,
        ) != (
            expected_energy,
            expected_enstrophy,
            expected_cubic_remainder,
            expected_next_energy,
        ):
            raise ValueError("the physical Hermitian energy bracket drifted")
        if not self.physical_energy < self.launch_energy_strict_lower < expected_next_energy:
            raise ValueError("the integer-amplitude launch-energy bracket drifted")
        expected_cubic_ratio = Fraction(845, 2) * TARGET_RATE * self.amplitude
        expected_dissipation_ratio = Fraction(TARGET_RATE + 5)
        if (self.cubic_over_energy, self.twice_enstrophy_over_energy) != (
            expected_cubic_ratio,
            expected_dissipation_ratio,
        ):
            raise ValueError("the cubic Rayleigh ratios drifted")
        expected_window = Fraction(1, 2 * (TARGET_RATE + 5))
        expected_g_coefficient = Fraction(TARGET_RATE + 10, 2 * (TARGET_RATE + 5))
        expected_integral = expected_window**2 / 4 - expected_window**3 / 6
        expected_retention = 1 - 2 * (T4 - expected_window)
        expected_beta = (
            expected_cubic_ratio * expected_g_coefficient * expected_integral * expected_retention
        )
        expected_cost = expected_beta * self.launch_energy_strict_lower
        expected_gap = expected_cost - self.b146_signed_cap
        observed = (
            self.initial_window,
            self.g_polynomial_lower_coefficient,
            self.integrating_factor_integral_lower,
            self.terminal_retention_lower,
            self.beta_endpoint_strict_lower,
            self.signed_cost_strict_lower,
            self.signed_cost_gap,
        )
        expected = (
            expected_window,
            expected_g_coefficient,
            expected_integral,
            expected_retention,
            expected_beta,
            expected_cost,
            expected_gap,
        )
        if observed != expected:
            raise ValueError("the exact scalar-energy comparison drifted")
        if expected_gap <= 0:
            raise ValueError("the selected-pair obstruction no longer exceeds B146")
        negative_low_mode = (0, 0, -1)
        low_mode_self_interactions = (
            _bilinear_value(LOW_MODE, TARGET_VECTOR, LOW_MODE, TARGET_VECTOR),
            _bilinear_value(
                negative_low_mode,
                TARGET_VECTOR,
                negative_low_mode,
                TARGET_VECTOR,
            ),
            _vector_add(
                _bilinear_value(
                    LOW_MODE,
                    TARGET_VECTOR,
                    negative_low_mode,
                    TARGET_VECTOR,
                ),
                _bilinear_value(
                    negative_low_mode,
                    TARGET_VECTOR,
                    LOW_MODE,
                    TARGET_VECTOR,
                ),
            ),
        )
        if any(value != ZERO_VECTOR for value in low_mode_self_interactions):
            raise ValueError("the low-mode retention witness gained a storage residual")
        return self


class CubicFamilyWitness(_FrozenCertificateModel):
    parameter: FamilyParameter
    inner_left_mode: FourierMode
    inner_right_mode: FourierMode
    inner_output_mode: FourierMode
    outer_mode: FourierMode
    target_mode: FourierMode
    heat_rate: FourierHeatRate
    inner_coefficient: ExactGaussianFourierVector
    outer_coefficient: ExactGaussianFourierVector
    terminal_pairing: PositiveInteger

    @model_validator(mode="after")
    def replays_family_member(self: Self) -> Self:
        if self.parameter == 0:
            raise ValueError("the cubic family excludes the zero Fourier mode")
        expected_left = (0, 0, self.parameter)
        expected_right = (
            TARGET_MODE[0],
            TARGET_MODE[1],
            -(self.parameter + 1),
        )
        if (
            self.inner_left_mode,
            self.inner_right_mode,
            self.inner_output_mode,
            self.outer_mode,
            self.target_mode,
        ) != (
            expected_left,
            expected_right,
            FIRST_PARTNER_MODE,
            LOW_MODE,
            TARGET_MODE,
        ):
            raise ValueError("a cubic-family mode identity drifted")
        expected_inner = _vector_add(
            _bilinear_value(
                expected_left,
                TARGET_VECTOR,
                expected_right,
                IMAGINARY_TRANSVERSE_VECTOR,
            ),
            _bilinear_value(
                expected_right,
                IMAGINARY_TRANSVERSE_VECTOR,
                expected_left,
                TARGET_VECTOR,
            ),
        )
        expected_outer = _vector_add(
            _bilinear_value(LOW_MODE, TARGET_VECTOR, FIRST_PARTNER_MODE, expected_inner),
            _bilinear_value(FIRST_PARTNER_MODE, expected_inner, LOW_MODE, TARGET_VECTOR),
        )
        expected_rate = TARGET_RATE + 2 * self.parameter**2 + 2 * self.parameter + 2
        expected_terminal_pairing = _positive_integer(-expected_outer[0][1])
        if (
            self.inner_coefficient,
            self.outer_coefficient,
            self.heat_rate,
            self.terminal_pairing,
        ) != (
            expected_inner,
            expected_outer,
            expected_rate,
            expected_terminal_pairing,
        ):
            raise ValueError("the direct cubic-family replay drifted")
        if expected_inner != EXPECTED_INNER_COEFFICIENT:
            raise ValueError("the cubic-family inner coefficient depends on its index")
        if -expected_outer[0][1] != 1_690 * TARGET_RATE**2:
            raise ValueError("the cubic-family terminal pairing drifted")
        return self


class InfiniteCubicBoundaryLedger(_FrozenCertificateModel):
    family_mode_formula: Literal["m=n*e, partner=k0-(n+1)*e, n!=0"]
    family_heat_rate_coefficients: HeatRatePolynomial
    parameter_zero_excluded_by_mean_zero_space: Literal[True]
    first_parameter: FamilyParameter
    first_heat_rate: FourierHeatRate
    second_parameter: FamilyParameter
    second_heat_rate: FourierHeatRate
    selected_heat_block_parameters: tuple[FamilyParameter, FamilyParameter]
    heat_rate_symmetry_formula: Literal["A_n=A_(-n-1)"]
    direct_witnesses: tuple[
        CubicFamilyWitness,
        CubicFamilyWitness,
        CubicFamilyWitness,
    ]
    family_transversality_identity_proved: Literal[True]
    family_inner_coefficient_is_lambda_b: Literal[True]
    family_outer_pairing_is_1690_lambda_squared: Literal[True]
    infinitely_many_distinct_heat_rates_proved: Literal[True]
    h_atoms: tuple[ExactHeatAtom, ...]
    h_prime_plus_selected_rate_h_equals_g: Literal[True]
    g_strictly_positive_for_positive_time: Literal[True]
    selected_cubic_storage_vanishes_on_frozen_launch: Literal[True]
    common_h_second_block_ode_conflict_multiplier: ExactRational
    common_h_conflict_is_hypothetical_extension: Literal[True]
    actual_omitted_second_block_coefficient: Literal["g"]
    single_h_closes_complete_cubic_remainder: Literal[False]
    complete_infinite_cubic_tail_owned: Literal[False]

    @model_validator(mode="after")
    def reconstructs_infinite_family_boundary(self: Self) -> Self:
        if self.family_heat_rate_coefficients != (
            Fraction(2),
            Fraction(2),
            Fraction(PAIR_HEAT_RATE),
        ):
            raise ValueError("the cubic-family heat-rate polynomial drifted")
        if (self.first_parameter, self.second_parameter) != (1, 2):
            raise ValueError("the two incompatible cubic-family indices drifted")
        if self.selected_heat_block_parameters != (1, -2):
            raise ValueError("the selected cubic heat-rate block drifted")
        expected_witnesses = (
            _cubic_family_witness(-2),
            _cubic_family_witness(1),
            _cubic_family_witness(2),
        )
        if self.direct_witnesses != expected_witnesses:
            raise ValueError("the direct cubic-family witnesses drifted")
        if (self.first_heat_rate, self.second_heat_rate) != (
            expected_witnesses[1].heat_rate,
            expected_witnesses[2].heat_rate,
        ):
            raise ValueError("the incompatible cubic heat rates drifted")
        expected_h = (
            ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1, 12)),
            ExactHeatAtom(rate=PAIR_HEAT_RATE, coefficient=Fraction(-1, 8)),
            ExactHeatAtom(rate=SELECTED_CUBIC_HEAT_RATE, coefficient=Fraction(1, 24)),
        )
        if self.h_atoms != expected_h:
            raise ValueError("the selected cubic coefficient h drifted")
        expected_g = (
            ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1, 2)),
            ExactHeatAtom(rate=PAIR_HEAT_RATE, coefficient=Fraction(-1, 2)),
        )
        if _heat_ode_atoms(self.h_atoms, self.first_heat_rate) != expected_g:
            raise ValueError("h no longer cancels the selected cubic monomial")
        expected_residual = self.first_heat_rate - self.second_heat_rate
        if self.common_h_second_block_ode_conflict_multiplier != expected_residual:
            raise ValueError("the second cubic residual multiplier drifted")
        if expected_residual == 0:
            raise ValueError("the two cubic normal-form ODEs no longer conflict")
        if not _generic_cubic_family_algebra_holds():
            raise ValueError("the all-index cubic-family identity failed")
        return self


class B148TruthLedger(_FrozenCertificateModel):
    finite_quadratic_pair_storage_identity_proved: Literal[True]
    selected_pair_storage_scalar_energy_comparison_obstructed: Literal[True]
    selected_cubic_heat_block_coefficient_identity_proved: Literal[True]
    nonzero_infinite_cubic_family_proved: Literal[True]
    complete_cubic_tail_bound_proved: Literal[False]
    degree_three_storage_improvement_proved: Literal[False]
    reachable_set_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B148DegreeThreeStorageCertificate(_FrozenCertificateModel):
    schema_version: Literal["b148-degree-three-storage-v1"]
    outcome: Literal["selected_pair_quadratic_storage_scalar_energy_obstruction"]
    source: B148SourceReplayLedger
    quadratic_normal_form: QuadraticNormalFormLedger
    cubic_witness: CubicWitnessLedger
    selected_pair_obstruction: SelectedPairStorageObstructionLedger
    infinite_cubic_boundary: InfiniteCubicBoundaryLedger
    truth: B148TruthLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        expected_digest = _mathematical_digest(
            self.source,
            self.quadratic_normal_form,
            self.cubic_witness,
            self.selected_pair_obstruction,
            self.infinite_cubic_boundary,
            self.truth,
        )
        if self.mathematical_digest != expected_digest:
            raise ValueError("the B148 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B148 mathematical digest drifted to {self.mathematical_digest}"
            )
        if self.source.launch_energy_strict_lower != (
            self.selected_pair_obstruction.launch_energy_strict_lower
        ):
            raise ValueError("the B148 energy bracket detached from its source")
        if self.source.b146_signed_cap != self.selected_pair_obstruction.b146_signed_cap:
            raise ValueError("the B148 obstruction threshold detached from B146")
        return self


def _heat_atom_initial_value(atoms: tuple[ExactHeatAtom, ...]) -> ExactRational:
    return sum((atom.coefficient for atom in atoms), start=Fraction(0))


def _positive_integer(value: ExactRational) -> PositiveInteger:
    if value.denominator != 1 or value <= 0:
        raise DegreeThreeStorageError("an expected positive-integer coefficient drifted")
    return value.numerator


def _heat_ode_atoms(
    atoms: tuple[ExactHeatAtom, ...],
    linear_rate: FourierHeatRate,
) -> tuple[ExactHeatAtom, ...]:
    coefficients: dict[FourierHeatRate, ExactRational] = {}
    for atom in atoms:
        coefficient = (linear_rate - atom.rate) * atom.coefficient
        coefficients[atom.rate] = coefficients.get(atom.rate, Fraction(0)) + coefficient
    return tuple(
        ExactHeatAtom(rate=rate, coefficient=coefficient)
        for rate, coefficient in sorted(coefficients.items())
        if coefficient != 0
    )


def _cubic_family_witness(parameter: FamilyParameter) -> CubicFamilyWitness:
    left_mode = (0, 0, parameter)
    right_mode = (TARGET_MODE[0], TARGET_MODE[1], -(parameter + 1))
    inner = _vector_add(
        _bilinear_value(left_mode, TARGET_VECTOR, right_mode, IMAGINARY_TRANSVERSE_VECTOR),
        _bilinear_value(right_mode, IMAGINARY_TRANSVERSE_VECTOR, left_mode, TARGET_VECTOR),
    )
    outer = _vector_add(
        _bilinear_value(LOW_MODE, TARGET_VECTOR, FIRST_PARTNER_MODE, inner),
        _bilinear_value(FIRST_PARTNER_MODE, inner, LOW_MODE, TARGET_VECTOR),
    )
    return CubicFamilyWitness(
        parameter=parameter,
        inner_left_mode=left_mode,
        inner_right_mode=right_mode,
        inner_output_mode=FIRST_PARTNER_MODE,
        outer_mode=LOW_MODE,
        target_mode=TARGET_MODE,
        heat_rate=(TARGET_RATE + 2 * parameter**2 + 2 * parameter + 2),
        inner_coefficient=inner,
        outer_coefficient=outer,
        terminal_pairing=_positive_integer(-outer[0][1]),
    )


def _generic_cubic_family_algebra_holds() -> bool:
    target_dot_transverse = (
        TARGET_MODE[0] * REAL_TRANSVERSE_VECTOR[0][0]
        + TARGET_MODE[1] * REAL_TRANSVERSE_VECTOR[1][0]
    )
    target_norm_square = TARGET_MODE[0] ** 2 + TARGET_MODE[1] ** 2
    target_has_no_vertical_component = TARGET_VECTOR[2] == ZERO_GAUSSIAN
    transverse_has_no_vertical_component = REAL_TRANSVERSE_VECTOR[2] == ZERO_GAUSSIAN
    inner_output_dot_target = (
        FIRST_PARTNER_MODE[0] * TARGET_VECTOR[0][0]
        + FIRST_PARTNER_MODE[1] * TARGET_VECTOR[1][0]
        + FIRST_PARTNER_MODE[2] * TARGET_VECTOR[2][0]
    )
    inner_output_dot_transverse = (
        FIRST_PARTNER_MODE[0] * REAL_TRANSVERSE_VECTOR[0][0]
        + FIRST_PARTNER_MODE[1] * REAL_TRANSVERSE_VECTOR[1][0]
        + FIRST_PARTNER_MODE[2] * REAL_TRANSVERSE_VECTOR[2][0]
    )
    return (
        target_dot_transverse == 0
        and target_norm_square == TARGET_RATE
        and target_has_no_vertical_component
        and transverse_has_no_vertical_component
        and inner_output_dot_target == TARGET_RATE
        and inner_output_dot_transverse == 0
    )


def _build_components() -> tuple[
    B148SourceReplayLedger,
    QuadraticNormalFormLedger,
    CubicWitnessLedger,
    SelectedPairStorageObstructionLedger,
    InfiniteCubicBoundaryLedger,
    B148TruthLedger,
]:
    source = B148SourceReplayLedger(
        b147_schema_version="b147-signed-energy-adjoint-v1",
        b147_mathematical_digest=B147_MATHEMATICAL_DIGEST,
        launch_support_count=EXPECTED_LAUNCH_SUPPORT_COUNT,
        launch_digest=EXPECTED_LAUNCH_DIGEST,
        launch_energy_strict_lower=LAUNCH_L2_LOWER**2,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        first_partner_absent_from_launch=True,
        second_partner_absent_from_launch=True,
        predecessor_certificate_strictly_revalidated=True,
    )
    quadratic = QuadraticNormalFormLedger(
        target_mode=TARGET_MODE,
        target_rate=TARGET_RATE,
        low_mode=LOW_MODE,
        partner_mode=FIRST_PARTNER_MODE,
        pair_heat_rate=PAIR_HEAT_RATE,
        q_atoms=(ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1)),),
        g_atoms=(
            ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1, 2)),
            ExactHeatAtom(rate=PAIR_HEAT_RATE, coefficient=Fraction(-1, 2)),
        ),
        g_initial_value=Fraction(0),
        g_prime_plus_pair_rate_g_equals_q=True,
        quadratic_pair_cancelled_on_full_transverse_fiber=True,
        storage_vanishes_on_frozen_launch=True,
    )
    inner = _vector_add(
        _bilinear_value(LOW_MODE, TARGET_VECTOR, SECOND_PARTNER_MODE, IMAGINARY_TRANSVERSE_VECTOR),
        _bilinear_value(SECOND_PARTNER_MODE, IMAGINARY_TRANSVERSE_VECTOR, LOW_MODE, TARGET_VECTOR),
    )
    outer = _vector_add(
        _bilinear_value(LOW_MODE, TARGET_VECTOR, FIRST_PARTNER_MODE, inner),
        _bilinear_value(FIRST_PARTNER_MODE, inner, LOW_MODE, TARGET_VECTOR),
    )
    cubic = CubicWitnessLedger(
        first_mode=LOW_MODE,
        second_mode=SECOND_PARTNER_MODE,
        inner_output_mode=FIRST_PARTNER_MODE,
        target_mode=TARGET_MODE,
        first_vector=TARGET_VECTOR,
        second_vector=IMAGINARY_TRANSVERSE_VECTOR,
        inner_quadratic_coefficient=inner,
        outer_target_coefficient=outer,
        target_rate=TARGET_RATE,
        cubic_terminal_pairing=_positive_integer(-outer[0][1]),
        physical_hermitian_normalization_replayed=True,
    )
    initial_window = Fraction(1, 2 * (TARGET_RATE + 5))
    g_lower_coefficient = Fraction(TARGET_RATE + 10, 2 * (TARGET_RATE + 5))
    integrating_factor_integral = initial_window**2 / 4 - initial_window**3 / 6
    terminal_retention = 1 - 2 * (T4 - initial_window)
    cubic_over_energy = Fraction(845, 2) * TARGET_RATE * WITNESS_AMPLITUDE
    beta_lower = (
        cubic_over_energy * g_lower_coefficient * integrating_factor_integral * terminal_retention
    )
    signed_cost = beta_lower * LAUNCH_L2_LOWER**2
    obstruction = SelectedPairStorageObstructionLedger(
        amplitude=WITNESS_AMPLITUDE,
        physical_energy=4 * TARGET_RATE * WITNESS_AMPLITUDE**2,
        physical_enstrophy=(2 * TARGET_RATE * WITNESS_AMPLITUDE**2 * (TARGET_RATE + 5)),
        physical_cubic_remainder=(1_690 * TARGET_RATE**2 * WITNESS_AMPLITUDE**3),
        next_integer_amplitude_energy=4 * TARGET_RATE * NEXT_WITNESS_AMPLITUDE**2,
        launch_energy_strict_lower=LAUNCH_L2_LOWER**2,
        cubic_over_energy=cubic_over_energy,
        twice_enstrophy_over_energy=Fraction(TARGET_RATE + 5),
        initial_window=initial_window,
        g_polynomial_lower_coefficient=g_lower_coefficient,
        integrating_factor_integral_lower=integrating_factor_integral,
        terminal_retention_lower=terminal_retention,
        beta_endpoint_strict_lower=beta_lower,
        signed_cost_strict_lower=signed_cost,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        signed_cost_gap=signed_cost - DYNAMIC_TRANSVERSE_X_CAP,
        admissible_initial_multiplier_is_nonnegative=True,
        low_mode_only_storage_residual_zero=True,
        selected_pair_storage_scalar_energy_comparison_obstructed=True,
    )
    boundary = InfiniteCubicBoundaryLedger(
        family_mode_formula="m=n*e, partner=k0-(n+1)*e, n!=0",
        family_heat_rate_coefficients=(
            Fraction(2),
            Fraction(2),
            Fraction(PAIR_HEAT_RATE),
        ),
        parameter_zero_excluded_by_mean_zero_space=True,
        first_parameter=1,
        first_heat_rate=SELECTED_CUBIC_HEAT_RATE,
        second_parameter=2,
        second_heat_rate=SECOND_CUBIC_HEAT_RATE,
        selected_heat_block_parameters=(1, -2),
        heat_rate_symmetry_formula="A_n=A_(-n-1)",
        direct_witnesses=(
            _cubic_family_witness(-2),
            _cubic_family_witness(1),
            _cubic_family_witness(2),
        ),
        family_transversality_identity_proved=True,
        family_inner_coefficient_is_lambda_b=True,
        family_outer_pairing_is_1690_lambda_squared=True,
        infinitely_many_distinct_heat_rates_proved=True,
        h_atoms=(
            ExactHeatAtom(rate=TARGET_RATE, coefficient=Fraction(1, 12)),
            ExactHeatAtom(rate=PAIR_HEAT_RATE, coefficient=Fraction(-1, 8)),
            ExactHeatAtom(rate=SELECTED_CUBIC_HEAT_RATE, coefficient=Fraction(1, 24)),
        ),
        h_prime_plus_selected_rate_h_equals_g=True,
        g_strictly_positive_for_positive_time=True,
        selected_cubic_storage_vanishes_on_frozen_launch=True,
        common_h_second_block_ode_conflict_multiplier=Fraction(-8),
        common_h_conflict_is_hypothetical_extension=True,
        actual_omitted_second_block_coefficient="g",
        single_h_closes_complete_cubic_remainder=False,
        complete_infinite_cubic_tail_owned=False,
    )
    truth = B148TruthLedger(
        finite_quadratic_pair_storage_identity_proved=True,
        selected_pair_storage_scalar_energy_comparison_obstructed=True,
        selected_cubic_heat_block_coefficient_identity_proved=True,
        nonzero_infinite_cubic_family_proved=True,
        complete_cubic_tail_bound_proved=False,
        degree_three_storage_improvement_proved=False,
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
    return source, quadratic, cubic, obstruction, boundary, truth


def _mathematical_digest(
    source: B148SourceReplayLedger,
    quadratic: QuadraticNormalFormLedger,
    cubic: CubicWitnessLedger,
    obstruction: SelectedPairStorageObstructionLedger,
    boundary: InfiniteCubicBoundaryLedger,
    truth: B148TruthLedger,
) -> Sha256Digest:
    payload = [
        SCHEMA_VERSION,
        OUTCOME,
        source.model_dump(mode="json"),
        quadratic.model_dump(mode="json"),
        cubic.model_dump(mode="json"),
        obstruction.model_dump(mode="json"),
        boundary.model_dump(mode="json"),
        truth.model_dump(mode="json"),
    ]
    return _canonical_digest(payload)


def _reconstructed_mathematical_digest() -> Sha256Digest:
    return _mathematical_digest(*_build_components())


def _validated_source(
    b147_certificate: B147SignedEnergyAdjointCertificate,
    launch: ExactGaussianFourierField,
) -> B148SourceReplayLedger:
    validated = B147SignedEnergyAdjointCertificate.model_validate_json(
        b147_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    if len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT or _field_digest(
        validated_launch
    ) != (EXPECTED_LAUNCH_DIGEST):
        raise DegreeThreeStorageError("the supplied B56 launch field drifted")
    if FIRST_PARTNER_MODE in validated_launch or SECOND_PARTNER_MODE in validated_launch:
        raise DegreeThreeStorageError("a normal-form partner is present in the B56 launch")
    return B148SourceReplayLedger(
        b147_schema_version=validated.schema_version,
        b147_mathematical_digest=validated.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=_field_digest(validated_launch),
        launch_energy_strict_lower=validated.source.launch_energy_strict_lower,
        b146_signed_cap=validated.source.rational_component_cap,
        first_partner_absent_from_launch=True,
        second_partner_absent_from_launch=True,
        predecessor_certificate_strictly_revalidated=True,
    )


def build_b148_degree_three_storage_certificate(
    b147_certificate: B147SignedEnergyAdjointCertificate,
    launch: ExactGaussianFourierField,
) -> B148DegreeThreeStorageCertificate:
    source, quadratic, cubic, obstruction, boundary, truth = _build_components()
    if _validated_source(b147_certificate, launch) != source:
        raise DegreeThreeStorageError("the supplied B147/B56 source pair drifted")
    return B148DegreeThreeStorageCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        source=source,
        quadratic_normal_form=quadratic,
        cubic_witness=cubic,
        selected_pair_obstruction=obstruction,
        infinite_cubic_boundary=boundary,
        truth=truth,
        mathematical_digest=_mathematical_digest(
            source,
            quadratic,
            cubic,
            obstruction,
            boundary,
            truth,
        ),
    )
