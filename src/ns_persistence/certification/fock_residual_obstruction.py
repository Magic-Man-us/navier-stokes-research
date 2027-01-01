from __future__ import annotations

from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Strict, model_validator

from ns_persistence.certification.degree_three_storage import (
    EXPECTED_LAUNCH_DIGEST,
    EXPECTED_LAUNCH_SUPPORT_COUNT,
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
from ns_persistence.certification.fock_ladder_resummation import (
    EXACT_FIELD_ADAPTER,
    LOW_COORDINATE_INTEGER_CEILING,
    B150FockLadderResummationCertificate,
    _launch_energy,
)
from ns_persistence.certification.fock_ladder_resummation import (
    EXPECTED_MATHEMATICAL_DIGEST as B150_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.infinite_normal_form_quartic import _ordered_pair_sum
from ns_persistence.certification.tail_allowance import (
    DYNAMIC_TRANSVERSE_X_CAP,
    LAUNCH_L2_LOWER,
    LAUNCH_L2_UPPER,
    _field_digest,
)
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    GaussianRationalCoefficient,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b151-fock-residual-obstruction-v1"] = "b151-fock-residual-obstruction-v1"
OUTCOME: Literal["invariant_lattice_fock_scalar_energy_obstruction"] = (
    "invariant_lattice_fock_scalar_energy_obstruction"
)
EXPECTED_MATHEMATICAL_DIGEST = "ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4"

TARGET_RATE: FourierHeatRate = 2_970_344
LOW_MODE: FourierMode = (0, 0, 1)
WITNESS_LOW_MODE: FourierMode = (0, 0, 2)
WITNESS_PARTNER_MODE: FourierMode = (-338, 1_690, -2)
WITNESS_REFLECTED_OUTPUT_MODE: FourierMode = (-338, 1_690, -4)
INVARIANT_HORIZONTAL_GAP: PositiveInteger = 2_197
EXPONENTIAL_RAMP_LOWER = Fraction(1, 3)

type HorizontalLatticeCoordinates = tuple[int, int]
type GammaCoordinates = tuple[int, int, int]
type ChainIndex = Annotated[int, Strict()]

ZERO = Fraction(0)
ZERO_GAUSSIAN: GaussianRationalCoefficient = ZERO, ZERO
ZERO_VECTOR: ExactGaussianFourierVector = ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN
TARGET_VECTOR: ExactGaussianFourierVector = (
    (Fraction(-338), ZERO),
    (Fraction(1_690), ZERO),
    ZERO_GAUSSIAN,
)
TRANSVERSE_VECTOR: ExactGaussianFourierVector = (
    (Fraction(1_690), ZERO),
    (Fraction(338), ZERO),
    ZERO_GAUSSIAN,
)
NEGATIVE_IMAGINARY_TARGET_OUTPUT: ExactGaussianFourierVector = (
    (ZERO, Fraction(-5_019_881_360)),
    (ZERO, Fraction(-1_003_976_272)),
    ZERO_GAUSSIAN,
)


class FockResidualObstructionError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B151SourceReplayLedger(_FrozenCertificateModel):
    b150_schema_version: Literal["b150-fock-ladder-resummation-v1"]
    b150_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    launch_l2_strict_lower: PositiveInteger
    launch_l2_strict_upper: PositiveInteger
    b146_signed_cap: ExactRational
    every_launch_mode_inside_invariant_gamma: Literal[True]
    launch_target_horizontal_fiber_absent: Literal[True]
    predecessor_certificate_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_source(self: Self) -> Self:
        expected = (
            "b150-fock-ladder-resummation-v1",
            B150_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            LAUNCH_L2_LOWER,
            LAUNCH_L2_UPPER,
            DYNAMIC_TRANSVERSE_X_CAP,
        )
        observed = (
            self.b150_schema_version,
            self.b150_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
            self.launch_l2_strict_lower,
            self.launch_l2_strict_upper,
            self.b146_signed_cap,
        )
        if observed != expected:
            raise ValueError("the attached B150 or B56 evidence drifted")
        return self


class ActualHistoryDualLedger(_FrozenCertificateModel):
    real_chain_pairing: Literal["Re sum_d conj(g_d)*c_d"]
    chain_generator: Literal[
        "(A_x(t)c)_d=-(lambda+d^2)c_d-i*lambda*(x(t)c_(d+1)+conj(x(t))*c_(d-1))"
    ]
    propagator_contraction: Literal["||U_x(t,s)||<=e^-lambda(t-s)"]
    terminal_covector: Literal["g_*=-1690*i*e_0"]
    backward_dual: Literal["psi(t)=U_x(T4,t)^*g_*"]
    backward_dual_norm_bound: Literal["||psi(t)||<=1690*e^-lambda*(T4-t)"]
    low_action_definition: Literal["I(s)=lambda*integral_(T4-s)^T4 |x(t)|dt"]
    twice_low_action_strict_upper: ExactRational
    twice_low_action_integer_upper: PositiveInteger
    weighted_adjoint_l1_bound: Literal["sum_d(1+|d|)|psi_d|<=1690*e^-lambda*s*e^(2I(s))*(1+2I(s))"]
    residual_pairing_bound: Literal["|[psi,R]|<=E*sum_d(1+|d|)|psi_d|+2*lambda*|x|*||psi||2*||c||2"]
    launch_low_coordinate: ExactRational
    launch_chain_identically_zero: Literal[True]
    exact_duhamel_identity: Literal[
        "-Im(u_k0,x(T4))=integral_0^T4 Re sum_d conj(psi_d(t))*R_d(t) dt"
    ]
    actual_low_history_absorbs_low_forcing: Literal[True]
    separate_dx_fock_term_required: Literal[False]
    absolute_residual_pairing_time_integrable: Literal[True]
    finite_chain_boundary_passage_proved: Literal[True]
    residual_l1_time_l2_chain_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_dual_legality(self: Self) -> Self:
        if self.launch_low_coordinate != Fraction(-1, 8_788):
            raise ValueError("the exact B56 low coordinate drifted")
        expected_action_upper = 2 * TARGET_RATE * T4 * LOW_COORDINATE_INTEGER_CEILING
        if (
            self.twice_low_action_strict_upper,
            self.twice_low_action_integer_upper,
        ) != (expected_action_upper, 849):
            raise ValueError("the actual-history dual action bound drifted")
        if not expected_action_upper < self.twice_low_action_integer_upper:
            raise ValueError("the weighted adjoint action is no longer finite")
        return self


class ReachableSupportGateLedger(_FrozenCertificateModel):
    launch_energy_strict_upper: PositiveInteger
    b146_signed_cap: ExactRational
    support_rate_integral_strict_upper_target: ExactRational
    average_support_rate_strict_upper_target: ExactRational
    dissipative_endpoint_gate: Literal["beta(T4)*868277^2<X_*"]
    frozen_datum_reachable_enclosure_required: Literal[True]
    support_rate_gate_proved: Literal[False]
    dissipative_endpoint_gate_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_budget_gate(self: Self) -> Self:
        expected_energy = LAUNCH_L2_UPPER**2
        expected_integral = DYNAMIC_TRANSVERSE_X_CAP / expected_energy
        expected_average = expected_integral / T4
        if (
            self.launch_energy_strict_upper,
            self.b146_signed_cap,
            self.support_rate_integral_strict_upper_target,
            self.average_support_rate_strict_upper_target,
        ) != (
            expected_energy,
            DYNAMIC_TRANSVERSE_X_CAP,
            expected_integral,
            expected_average,
        ):
            raise ValueError("the reachable support gate drifted")
        return self


class ExactQuadraticOutputLedger(_FrozenCertificateModel):
    mode: FourierMode
    gamma_coordinates: GammaCoordinates
    value: ExactGaussianFourierVector


class InvariantLatticeWitnessLedger(_FrozenCertificateModel):
    low_mode: FourierMode
    partner_mode: FourierMode
    output_mode: FourierMode
    reflected_output_mode: FourierMode
    low_vector: ExactGaussianFourierVector
    partner_vector: ExactGaussianFourierVector
    low_lattice_coordinates: HorizontalLatticeCoordinates
    partner_lattice_coordinates: HorizontalLatticeCoordinates
    low_gamma_coordinates: GammaCoordinates
    partner_gamma_coordinates: GammaCoordinates
    low_transverse_dot: ExactRational
    partner_transverse_dot: ExactRational
    target_quadratic_coefficient: ExactGaussianFourierVector
    target_quadratic_multiplier: FourierHeatRate
    nonzero_quadratic_outputs: tuple[ExactQuadraticOutputLedger, ...]
    complete_ordered_pair_normalization_owned: Literal[True]
    physical_hermitian_normalization_owned: Literal[True]
    witness_inside_invariant_gamma_lattice: Literal[True]

    @model_validator(mode="after")
    def reconstructs_witness(self: Self) -> Self:
        if (
            self.low_mode,
            self.partner_mode,
            self.output_mode,
            self.reflected_output_mode,
            self.low_vector,
            self.partner_vector,
        ) != (
            WITNESS_LOW_MODE,
            WITNESS_PARTNER_MODE,
            TARGET_MODE,
            WITNESS_REFLECTED_OUTPUT_MODE,
            TARGET_VECTOR,
            TRANSVERSE_VECTOR,
        ):
            raise ValueError("the in-lattice witness geometry drifted")
        if _add_modes(self.low_mode, self.partner_mode) != self.output_mode:
            raise ValueError("the witness pair no longer reaches the target")
        expected_coordinates = (
            _horizontal_lattice_coordinates(self.low_mode),
            _horizontal_lattice_coordinates(self.partner_mode),
        )
        if (self.low_lattice_coordinates, self.partner_lattice_coordinates) != (
            expected_coordinates
        ):
            raise ValueError("the witness left the invariant Gamma lattice")
        expected_gamma_coordinates = (
            _gamma_coordinates(self.low_mode),
            _gamma_coordinates(self.partner_mode),
        )
        if (self.low_gamma_coordinates, self.partner_gamma_coordinates) != (
            expected_gamma_coordinates
        ):
            raise ValueError("the witness full Gamma coordinates drifted")
        expected_dots = (
            _real_mode_vector_dot(self.low_mode, self.low_vector),
            _real_mode_vector_dot(self.partner_mode, self.partner_vector),
        )
        if (self.low_transverse_dot, self.partner_transverse_dot) != expected_dots:
            raise ValueError("a witness transversality ledger drifted")
        if expected_dots != (Fraction(0), Fraction(0)):
            raise ValueError("an in-lattice witness coefficient is not transverse")
        target_output = _ordered_pair_sum(
            self.low_mode,
            self.low_vector,
            self.partner_mode,
            self.partner_vector,
        )
        if (
            self.target_quadratic_coefficient,
            self.target_quadratic_multiplier,
        ) != (target_output, TARGET_RATE):
            raise ValueError("the exact target interaction drifted")
        if target_output != NEGATIVE_IMAGINARY_TARGET_OUTPUT:
            raise ValueError("the target output lost its exact orientation")
        expected_outputs = tuple(
            ExactQuadraticOutputLedger(
                mode=mode,
                gamma_coordinates=_gamma_coordinates(mode),
                value=value,
            )
            for mode, value in _nonzero_witness_outputs()
        )
        if self.nonzero_quadratic_outputs != expected_outputs:
            raise ValueError("the complete witness output census drifted")
        return self


class ActiveChainResidualLedger(_FrozenCertificateModel):
    index: ChainIndex
    value: GaussianRationalCoefficient


class FockDefectIsolationLedger(_FrozenCertificateModel):
    normalized_low_coordinate: ExactRational
    only_nonzero_positive_chain_coordinate_index: PositiveInteger
    only_nonzero_positive_chain_coordinate_value: ExactRational
    low_forcing_is_zero: Literal[True]
    degree_zero_chain_residual: GaussianRationalCoefficient
    active_chain_residuals: tuple[ActiveChainResidualLedger, ...]
    terminal_defect_coefficient: PositiveInteger
    exact_defect_formula: Literal["5019881360*e^(-lambda*s)"]
    every_positive_degree_dc_term_vanishes: Literal[True]
    every_dx_term_vanishes: Literal[True]
    complete_fock_defect_isolated_for_every_reverse_time: Literal[True]

    @model_validator(mode="after")
    def reconstructs_isolation(self: Self) -> Self:
        if (
            self.normalized_low_coordinate,
            self.only_nonzero_positive_chain_coordinate_index,
            self.only_nonzero_positive_chain_coordinate_value,
            self.degree_zero_chain_residual,
            self.terminal_defect_coefficient,
        ) != (
            ZERO,
            2,
            Fraction(1),
            (ZERO, Fraction(-TARGET_RATE)),
            1_690 * TARGET_RATE,
        ):
            raise ValueError("the exact Fock defect isolation drifted")
        if any(mode == LOW_MODE for mode, _ in _nonzero_witness_outputs()):
            raise ValueError("the off-ladder witness unexpectedly forces the low coordinate")
        expected_residuals = (
            ActiveChainResidualLedger(index=0, value=(ZERO, Fraction(-TARGET_RATE))),
            ActiveChainResidualLedger(index=4, value=(ZERO, Fraction(-TARGET_RATE))),
        )
        if self.active_chain_residuals != expected_residuals:
            raise ValueError("the active target-fiber residual census drifted")
        return self


class ScalarEnergyObstructionLedger(_FrozenCertificateModel):
    horizon: ExactRational
    hermitian_energy: PositiveInteger
    hermitian_dissipation: PositiveInteger
    defect_over_energy: ExactRational
    twice_dissipation_over_energy: FourierHeatRate
    initial_window: ExactRational
    heat_factor_lower: ExactRational
    exponential_ramp_lower: ExactRational
    retention_lower: ExactRational
    beta_endpoint_strict_lower: ExactRational
    launch_energy_strict_lower: PositiveInteger
    signed_cost_strict_lower: ExactRational
    b146_signed_cap: ExactRational
    signed_cost_gap: ExactRational
    admissible_initial_multiplier_is_nonnegative: Literal[True]
    invariant_lattice_universal_scalar_energy_comparison_obstructed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_obstruction(self: Self) -> Self:
        low_norm = _vector_square(TARGET_VECTOR)
        partner_norm = _vector_square(TRANSVERSE_VECTOR)
        expected_energy = 2 * (low_norm + partner_norm)
        expected_dissipation = 2 * (
            _mode_squared(WITNESS_LOW_MODE) * low_norm
            + _mode_squared(WITNESS_PARTNER_MODE) * partner_norm
        )
        expected_defect_ratio = Fraction(1_690 * TARGET_RATE, expected_energy)
        expected_beta_rate = 2 * expected_dissipation / expected_energy
        if expected_beta_rate.denominator != 1:
            raise ValueError("the witness comparison rate is not integral")
        expected_window = Fraction(1, 2 * expected_beta_rate)
        expected_heat = 1 - TARGET_RATE * expected_window
        expected_retention = 1 - 2 * (T4 - expected_window)
        expected_beta = (
            expected_defect_ratio
            * expected_heat
            * EXPONENTIAL_RAMP_LOWER
            / expected_beta_rate
            * expected_retention
        )
        expected_cost = expected_beta * LAUNCH_L2_LOWER**2
        expected_gap = expected_cost - DYNAMIC_TRANSVERSE_X_CAP
        observed = (
            self.horizon,
            self.hermitian_energy,
            self.hermitian_dissipation,
            self.defect_over_energy,
            self.twice_dissipation_over_energy,
            self.initial_window,
            self.heat_factor_lower,
            self.exponential_ramp_lower,
            self.retention_lower,
            self.beta_endpoint_strict_lower,
            self.launch_energy_strict_lower,
            self.signed_cost_strict_lower,
            self.b146_signed_cap,
            self.signed_cost_gap,
        )
        expected = (
            T4,
            _positive_integer(expected_energy),
            _positive_integer(expected_dissipation),
            expected_defect_ratio,
            expected_beta_rate.numerator,
            expected_window,
            expected_heat,
            EXPONENTIAL_RAMP_LOWER,
            expected_retention,
            expected_beta,
            LAUNCH_L2_LOWER**2,
            expected_cost,
            DYNAMIC_TRANSVERSE_X_CAP,
            expected_gap,
        )
        if observed != expected:
            raise ValueError("the invariant-lattice scalar obstruction drifted")
        if expected_gap <= 0:
            raise ValueError("the Fock residual obstruction no longer exceeds B146")
        return self


class B151TruthLedger(_FrozenCertificateModel):
    actual_low_history_duhamel_reduction_proved: Literal[True]
    b150_fock_scalar_energy_universal_comparison_obstructed: Literal[True]
    invariant_gamma_lattice_comparison_obstructed: Literal[True]
    reachable_set_comparison_obstructed: Literal[False]
    mode_weighted_comparison_obstructed: Literal[False]
    complete_navier_stokes_residual_control_proved: Literal[False]
    reachable_set_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B151FockResidualObstructionCertificate(_FrozenCertificateModel):
    schema_version: Literal["b151-fock-residual-obstruction-v1"]
    outcome: Literal["invariant_lattice_fock_scalar_energy_obstruction"]
    source: B151SourceReplayLedger
    dual: ActualHistoryDualLedger
    reachable_gate: ReachableSupportGateLedger
    witness: InvariantLatticeWitnessLedger
    isolation: FockDefectIsolationLedger
    obstruction: ScalarEnergyObstructionLedger
    truth: B151TruthLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        expected_digest = _mathematical_digest(
            self.source,
            self.dual,
            self.reachable_gate,
            self.witness,
            self.isolation,
            self.obstruction,
            self.truth,
        )
        if self.mathematical_digest != expected_digest:
            raise ValueError("the B151 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B151 mathematical digest drifted to {self.mathematical_digest}"
            )
        if self.source.b146_signed_cap != self.obstruction.b146_signed_cap:
            raise ValueError("the B151 obstruction detached from B146")
        if self.source.launch_l2_strict_upper**2 != (
            self.reachable_gate.launch_energy_strict_upper
        ):
            raise ValueError("the reachable gate detached from the B56 launch")
        return self


def _positive_integer(value: ExactRational) -> PositiveInteger:
    if value.denominator != 1 or value <= 0:
        raise FockResidualObstructionError("an expected positive integer drifted")
    return value.numerator


def _vector_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        start=Fraction(0),
    )


def _real_mode_vector_dot(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> ExactRational:
    if any(imaginary != 0 for _, imaginary in value):
        raise FockResidualObstructionError("the witness vector must be real")
    return sum(
        (Fraction(component) * value[index][0] for index, component in enumerate(mode)),
        start=Fraction(0),
    )


def _horizontal_lattice_coordinates(mode: FourierMode) -> HorizontalLatticeCoordinates:
    x_value, y_value, _ = mode
    first_numerator = -46 * x_value + 9 * y_value
    second_numerator = 9 * x_value + 46 * y_value
    if (
        first_numerator % INVARIANT_HORIZONTAL_GAP != 0
        or second_numerator % INVARIANT_HORIZONTAL_GAP != 0
    ):
        raise FockResidualObstructionError("a witness mode left the invariant Gamma lattice")
    return (
        first_numerator // INVARIANT_HORIZONTAL_GAP,
        second_numerator // INVARIANT_HORIZONTAL_GAP,
    )


def _gamma_coordinates(mode: FourierMode) -> GammaCoordinates:
    first, second = _horizontal_lattice_coordinates(mode)
    return first, second, mode[2]


def _negative_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _witness_field() -> ExactGaussianFourierField:
    negative_low = _negative_mode(WITNESS_LOW_MODE)
    negative_partner = _negative_mode(WITNESS_PARTNER_MODE)
    return {
        WITNESS_LOW_MODE: TARGET_VECTOR,
        negative_low: TARGET_VECTOR,
        WITNESS_PARTNER_MODE: TRANSVERSE_VECTOR,
        negative_partner: TRANSVERSE_VECTOR,
    }


def _nonzero_witness_outputs() -> tuple[
    tuple[FourierMode, ExactGaussianFourierVector],
    ...,
]:
    outputs: dict[FourierMode, ExactGaussianFourierVector] = {}
    for left_mode, left_value in _witness_field().items():
        for right_mode, right_value in _witness_field().items():
            output_mode = _add_modes(left_mode, right_mode)
            outputs[output_mode] = _vector_add(
                outputs.get(output_mode, ZERO_VECTOR),
                _bilinear_value(left_mode, left_value, right_mode, right_value),
            )
    return tuple((mode, value) for mode, value in sorted(outputs.items()) if value != ZERO_VECTOR)


def _field_inside_invariant_gamma(field: ExactGaussianFourierField) -> bool:
    try:
        for mode in field:
            _gamma_coordinates(mode)
    except FockResidualObstructionError:
        return False
    return True


def _build_components() -> tuple[
    B151SourceReplayLedger,
    ActualHistoryDualLedger,
    ReachableSupportGateLedger,
    InvariantLatticeWitnessLedger,
    FockDefectIsolationLedger,
    ScalarEnergyObstructionLedger,
    B151TruthLedger,
]:
    source = B151SourceReplayLedger(
        b150_schema_version="b150-fock-ladder-resummation-v1",
        b150_mathematical_digest=B150_MATHEMATICAL_DIGEST,
        launch_support_count=EXPECTED_LAUNCH_SUPPORT_COUNT,
        launch_digest=EXPECTED_LAUNCH_DIGEST,
        launch_l2_strict_lower=LAUNCH_L2_LOWER,
        launch_l2_strict_upper=LAUNCH_L2_UPPER,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        every_launch_mode_inside_invariant_gamma=True,
        launch_target_horizontal_fiber_absent=True,
        predecessor_certificate_strictly_revalidated=True,
    )
    dual = ActualHistoryDualLedger(
        real_chain_pairing="Re sum_d conj(g_d)*c_d",
        chain_generator=("(A_x(t)c)_d=-(lambda+d^2)c_d-i*lambda*(x(t)c_(d+1)+conj(x(t))*c_(d-1))"),
        propagator_contraction="||U_x(t,s)||<=e^-lambda(t-s)",
        terminal_covector="g_*=-1690*i*e_0",
        backward_dual="psi(t)=U_x(T4,t)^*g_*",
        backward_dual_norm_bound="||psi(t)||<=1690*e^-lambda*(T4-t)",
        low_action_definition="I(s)=lambda*integral_(T4-s)^T4 |x(t)|dt",
        twice_low_action_strict_upper=(2 * TARGET_RATE * T4 * LOW_COORDINATE_INTEGER_CEILING),
        twice_low_action_integer_upper=849,
        weighted_adjoint_l1_bound=("sum_d(1+|d|)|psi_d|<=1690*e^-lambda*s*e^(2I(s))*(1+2I(s))"),
        residual_pairing_bound=("|[psi,R]|<=E*sum_d(1+|d|)|psi_d|+2*lambda*|x|*||psi||2*||c||2"),
        launch_low_coordinate=Fraction(-1, 8_788),
        launch_chain_identically_zero=True,
        exact_duhamel_identity=("-Im(u_k0,x(T4))=integral_0^T4 Re sum_d conj(psi_d(t))*R_d(t) dt"),
        actual_low_history_absorbs_low_forcing=True,
        separate_dx_fock_term_required=False,
        absolute_residual_pairing_time_integrable=True,
        finite_chain_boundary_passage_proved=True,
        residual_l1_time_l2_chain_proved=False,
    )
    launch_energy_upper = LAUNCH_L2_UPPER**2
    support_integral_target = DYNAMIC_TRANSVERSE_X_CAP / launch_energy_upper
    reachable_gate = ReachableSupportGateLedger(
        launch_energy_strict_upper=launch_energy_upper,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        support_rate_integral_strict_upper_target=support_integral_target,
        average_support_rate_strict_upper_target=support_integral_target / T4,
        dissipative_endpoint_gate="beta(T4)*868277^2<X_*",
        frozen_datum_reachable_enclosure_required=True,
        support_rate_gate_proved=False,
        dissipative_endpoint_gate_proved=False,
    )
    witness = InvariantLatticeWitnessLedger(
        low_mode=WITNESS_LOW_MODE,
        partner_mode=WITNESS_PARTNER_MODE,
        output_mode=TARGET_MODE,
        reflected_output_mode=WITNESS_REFLECTED_OUTPUT_MODE,
        low_vector=TARGET_VECTOR,
        partner_vector=TRANSVERSE_VECTOR,
        low_lattice_coordinates=_horizontal_lattice_coordinates(WITNESS_LOW_MODE),
        partner_lattice_coordinates=_horizontal_lattice_coordinates(WITNESS_PARTNER_MODE),
        low_gamma_coordinates=_gamma_coordinates(WITNESS_LOW_MODE),
        partner_gamma_coordinates=_gamma_coordinates(WITNESS_PARTNER_MODE),
        low_transverse_dot=_real_mode_vector_dot(WITNESS_LOW_MODE, TARGET_VECTOR),
        partner_transverse_dot=_real_mode_vector_dot(
            WITNESS_PARTNER_MODE,
            TRANSVERSE_VECTOR,
        ),
        target_quadratic_coefficient=_ordered_pair_sum(
            WITNESS_LOW_MODE,
            TARGET_VECTOR,
            WITNESS_PARTNER_MODE,
            TRANSVERSE_VECTOR,
        ),
        target_quadratic_multiplier=TARGET_RATE,
        nonzero_quadratic_outputs=tuple(
            ExactQuadraticOutputLedger(
                mode=mode,
                gamma_coordinates=_gamma_coordinates(mode),
                value=value,
            )
            for mode, value in _nonzero_witness_outputs()
        ),
        complete_ordered_pair_normalization_owned=True,
        physical_hermitian_normalization_owned=True,
        witness_inside_invariant_gamma_lattice=True,
    )
    isolation = FockDefectIsolationLedger(
        normalized_low_coordinate=ZERO,
        only_nonzero_positive_chain_coordinate_index=2,
        only_nonzero_positive_chain_coordinate_value=Fraction(1),
        low_forcing_is_zero=True,
        degree_zero_chain_residual=(ZERO, Fraction(-TARGET_RATE)),
        active_chain_residuals=(
            ActiveChainResidualLedger(index=0, value=(ZERO, Fraction(-TARGET_RATE))),
            ActiveChainResidualLedger(index=4, value=(ZERO, Fraction(-TARGET_RATE))),
        ),
        terminal_defect_coefficient=1_690 * TARGET_RATE,
        exact_defect_formula="5019881360*e^(-lambda*s)",
        every_positive_degree_dc_term_vanishes=True,
        every_dx_term_vanishes=True,
        complete_fock_defect_isolated_for_every_reverse_time=True,
    )
    energy = 4 * TARGET_RATE
    dissipation = 2 * TARGET_RATE * (TARGET_RATE + 8)
    beta_rate = Fraction(2 * dissipation, energy)
    initial_window = Fraction(1, 2 * beta_rate)
    heat_lower = 1 - TARGET_RATE * initial_window
    retention = 1 - 2 * (T4 - initial_window)
    defect_ratio = Fraction(1_690 * TARGET_RATE, energy)
    beta_lower = defect_ratio * heat_lower * EXPONENTIAL_RAMP_LOWER / beta_rate * retention
    cost = beta_lower * LAUNCH_L2_LOWER**2
    obstruction = ScalarEnergyObstructionLedger(
        horizon=T4,
        hermitian_energy=energy,
        hermitian_dissipation=dissipation,
        defect_over_energy=defect_ratio,
        twice_dissipation_over_energy=beta_rate.numerator,
        initial_window=initial_window,
        heat_factor_lower=heat_lower,
        exponential_ramp_lower=EXPONENTIAL_RAMP_LOWER,
        retention_lower=retention,
        beta_endpoint_strict_lower=beta_lower,
        launch_energy_strict_lower=LAUNCH_L2_LOWER**2,
        signed_cost_strict_lower=cost,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        signed_cost_gap=cost - DYNAMIC_TRANSVERSE_X_CAP,
        admissible_initial_multiplier_is_nonnegative=True,
        invariant_lattice_universal_scalar_energy_comparison_obstructed=True,
    )
    truth = B151TruthLedger(
        actual_low_history_duhamel_reduction_proved=True,
        b150_fock_scalar_energy_universal_comparison_obstructed=True,
        invariant_gamma_lattice_comparison_obstructed=True,
        reachable_set_comparison_obstructed=False,
        mode_weighted_comparison_obstructed=False,
        complete_navier_stokes_residual_control_proved=False,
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
    return source, dual, reachable_gate, witness, isolation, obstruction, truth


def _mathematical_digest(
    source: B151SourceReplayLedger,
    dual: ActualHistoryDualLedger,
    reachable_gate: ReachableSupportGateLedger,
    witness: InvariantLatticeWitnessLedger,
    isolation: FockDefectIsolationLedger,
    obstruction: ScalarEnergyObstructionLedger,
    truth: B151TruthLedger,
) -> Sha256Digest:
    payload = [
        SCHEMA_VERSION,
        OUTCOME,
        source.model_dump(mode="json"),
        dual.model_dump(mode="json"),
        reachable_gate.model_dump(mode="json"),
        witness.model_dump(mode="json"),
        isolation.model_dump(mode="json"),
        obstruction.model_dump(mode="json"),
        truth.model_dump(mode="json"),
    ]
    return _canonical_digest(payload)


def _reconstructed_mathematical_digest() -> Sha256Digest:
    return _mathematical_digest(*_build_components())


def _validated_source(
    b150_certificate: B150FockLadderResummationCertificate,
    launch: ExactGaussianFourierField,
) -> B151SourceReplayLedger:
    validated = B150FockLadderResummationCertificate.model_validate_json(
        b150_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    launch_energy = _launch_energy(validated_launch)
    low_coefficient = validated_launch.get(LOW_MODE)
    target_horizontal = TARGET_MODE[:2]
    if (
        len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or _field_digest(validated_launch) != EXPECTED_LAUNCH_DIGEST
        or not LAUNCH_L2_LOWER**2 < launch_energy < LAUNCH_L2_UPPER**2
        or low_coefficient
        != (
            (Fraction(1), ZERO),
            ZERO_GAUSSIAN,
            ZERO_GAUSSIAN,
        )
        or not _field_inside_invariant_gamma(validated_launch)
        or any(mode[:2] == target_horizontal for mode in validated_launch)
    ):
        raise FockResidualObstructionError("the supplied B150/B56 source pair drifted")
    return B151SourceReplayLedger(
        b150_schema_version=validated.schema_version,
        b150_mathematical_digest=validated.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=_field_digest(validated_launch),
        launch_l2_strict_lower=validated.source.launch_l2_strict_lower,
        launch_l2_strict_upper=validated.source.launch_l2_strict_upper,
        b146_signed_cap=validated.finite_degree_boundary.b146_signed_cap,
        every_launch_mode_inside_invariant_gamma=True,
        launch_target_horizontal_fiber_absent=True,
        predecessor_certificate_strictly_revalidated=True,
    )


def build_b151_fock_residual_obstruction_certificate(
    b150_certificate: B150FockLadderResummationCertificate,
    launch: ExactGaussianFourierField,
) -> B151FockResidualObstructionCertificate:
    source, dual, reachable_gate, witness, isolation, obstruction, truth = _build_components()
    if _validated_source(b150_certificate, launch) != source:
        raise FockResidualObstructionError("the supplied B150/B56 source pair drifted")
    return B151FockResidualObstructionCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        source=source,
        dual=dual,
        reachable_gate=reachable_gate,
        witness=witness,
        isolation=isolation,
        obstruction=obstruction,
        truth=truth,
        mathematical_digest=_mathematical_digest(
            source,
            dual,
            reachable_gate,
            witness,
            isolation,
            obstruction,
            truth,
        ),
    )
