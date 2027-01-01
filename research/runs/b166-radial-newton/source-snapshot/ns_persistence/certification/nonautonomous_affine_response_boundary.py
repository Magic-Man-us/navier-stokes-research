from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.degree_three_storage import (
    EXPECTED_LAUNCH_DIGEST,
    EXPECTED_LAUNCH_SUPPORT_COUNT,
)
from ns_persistence.certification.first_feedback import _canonical_digest, _mode_squared
from ns_persistence.certification.fock_ladder_resummation import EXACT_FIELD_ADAPTER
from ns_persistence.certification.jet_closed_heat_corrector_boundary import (
    EXPECTED_F1_AUGMENTED_DIGEST,
    EXPECTED_S1_FIELD_DIGEST,
    EXPECTED_S1_RATE_DIGEST,
    EXPECTED_S1_SUPPORT_DIGEST,
    B153JetClosedHeatCorrectorBoundaryCertificate,
)
from ns_persistence.certification.jet_closed_heat_corrector_boundary import (
    EXPECTED_MATHEMATICAL_DIGEST as B153_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.reachable_fock_jet_boundary import (
    _chain_mode,
    _material_jets,
    _negative_mode,
)
from ns_persistence.certification.tail_allowance import _field_digest
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b154-nonautonomous-affine-response-boundary-v1"] = (
    "b154-nonautonomous-affine-response-boundary-v1"
)
OUTCOME: Literal["conditional_one_mode_heat_corrector_obstruction"] = (
    "conditional_one_mode_heat_corrector_obstruction"
)
EXPECTED_MATHEMATICAL_DIGEST = "8c1e882449b3f09dea50680874ac4b9f666fd072cddbb521909d626e17b1eb83"

CHAIN_DEPTH: PositiveInteger = 5
SELECTED_MODE: FourierMode = (-13_182, 0, 0)
REFLECTED_SELECTED_MODE: FourierMode = (13_182, 0, 0)
SELECTED_HEAT_RATE: FourierHeatRate = 173_765_124
HORIZON = Fraction(1, 2_500_000)
HEAT_RATE_HORIZON = Fraction(43_441_281, 625_000)
CORRECTOR_NORM_THRESHOLD: PositiveInteger = 1_800_000_000
ENDPOINT_SOLUTION_NORM_CAP: PositiveInteger = 868_277
REMAINDER_NORM_THRESHOLD: PositiveInteger = 1_799_131_723
LAUNCH_NORM_INTEGER_LOWER: PositiveInteger = 868_276
LAUNCH_NORM_INTEGER_UPPER: PositiveInteger = 868_277

COEFFICIENT_NUMERATOR = -12_923_474_718_064_708_791_504_788_622_401_157_069_411_153_938_014_632_000
COEFFICIENT_DENOMINATOR: PositiveInteger = 15_835_395_825_780_528_276_922_761_279_529
ZERO = Fraction(0)
ZERO_GAUSSIAN = ZERO, ZERO
SELECTED_COEFFICIENT: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    (Fraction(COEFFICIENT_NUMERATOR, COEFFICIENT_DENOMINATOR), ZERO),
    ZERO_GAUSSIAN,
)
SELECTED_COEFFICIENT_SQUARE = Fraction(
    167_016_198_788_457_704_386_093_125_102_768_813_885_151_118_465_507_527_171_343_340_043_998_928_384_766_770_465_212_155_852_841_846_095_424_000_000,
    250_759_760_959_147_379_060_963_500_017_726_383_851_042_137_303_005_997_274_461_841,
)
HEAT_KERNEL_RATIONAL_LOWER = Fraction(
    42_816_281,
    18_871_448_949_209_610_000_000,
)
ONE_MODE_SQUARE_LOWER = Fraction(
    108_810_556_359_570_699_063_438_218_467_603_728_027_864_994_077_267_985_954_032_714_934_235_808_519_069_476_569_611_961,
    31_736_782_246_392_090_162_403_192_970_993_495_456_147_520_502_411_696_530_049_076_751_562_500,
)
LAUNCH_L2_SQUARE = Fraction(
    967_008_584_927_576_231_996_621_488_774_239_040_472_640_130,
    1_282_667_061_888_222_790_430_743_663_641_849,
)
LAUNCH_SQUARE_LOWER_MARGIN = Fraction(
    1_766_817_692_882_426_953_766_090_190_576_952_686_706,
    1_282_667_061_888_222_790_430_743_663_641_849,
)
LAUNCH_SQUARE_UPPER_MARGIN = Fraction(
    460_601_641_440_751_997_624_789_010_751_291_119_791,
    1_282_667_061_888_222_790_430_743_663_641_849,
)

EXPECTED_COEFFICIENT_SQUARE_DIGEST = (
    "ec5cf2581c40c1e0d68c205503fb6b82ae76250d2f86da961e5184e0612941bd"
)
EXPECTED_HEAT_KERNEL_LOWER_DIGEST = (
    "d37558a5a8ce41c6af895e8afa5c5e0f1ed1c1b9208a5d9594ed5b2c023ec18a"
)
EXPECTED_ONE_MODE_SQUARE_LOWER_DIGEST = (
    "44d5b2a867bab08d3c0b4cc86921f6b398e895da8c22cef3fd665de601c2a2a6"
)
EXPECTED_CROSS_PRODUCT_MARGIN_DIGEST = (
    "265f68feed153c2ae605b5e5df0d4cf4d1b8736c1d06799977ac35468b010654"
)
EXPECTED_LAUNCH_L2_SQUARE_DIGEST = (
    "32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96"
)
EXPECTED_LAUNCH_SQUARE_LOWER_MARGIN_DIGEST = (
    "4e35c8a59ba3fb126554c72dc14ebabc552ca1cc1437fbce00f5008432f606b1"
)
EXPECTED_LAUNCH_SQUARE_UPPER_MARGIN_DIGEST = (
    "da8525ec482e76871a8fb6ec4c331da81734f870ee50c2b69ffadd371aecd119"
)

type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type InvariantFlag = bool
type VerificationMessage = str
type FourierSupportSet = frozenset[FourierMode]


class NonautonomousAffineResponseBoundaryError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B154SourceReplayLedger(_FrozenCertificateModel):
    b153_schema_version: Literal["b153-jet-closed-heat-corrector-boundary-v1"]
    b153_outcome: Literal["exact_jet_closed_heat_corrector_boundary"]
    b153_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    f1_augmented_support_count: PositiveInteger
    f1_augmented_support_digest: Sha256Digest
    s1_row_count: PositiveInteger
    s1_field_digest: Sha256Digest
    s1_support_digest: Sha256Digest
    s1_rate_ledger_digest: Sha256Digest
    predecessor_certificate_strictly_revalidated: Literal[True]
    launch_strictly_revalidated: Literal[True]
    complete_s1_reconstructed_from_launch: Literal[True]

    @model_validator(mode="after")
    def reconstructs_source(self: Self) -> Self:
        observed = (
            self.b153_schema_version,
            self.b153_outcome,
            self.b153_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
            self.f1_augmented_support_count,
            self.f1_augmented_support_digest,
            self.s1_row_count,
            self.s1_field_digest,
            self.s1_support_digest,
            self.s1_rate_ledger_digest,
        )
        expected = (
            "b153-jet-closed-heat-corrector-boundary-v1",
            "exact_jet_closed_heat_corrector_boundary",
            B153_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            680,
            EXPECTED_F1_AUGMENTED_DIGEST,
            6_810,
            EXPECTED_S1_FIELD_DIGEST,
            EXPECTED_S1_SUPPORT_DIGEST,
            EXPECTED_S1_RATE_DIGEST,
        )
        if observed != expected:
            raise ValueError("the attached B153 source reconstruction drifted")
        return self


class LaunchEnergyLedger(_FrozenCertificateModel):
    launch_support_count: PositiveInteger
    norm_convention: Literal["||U0||_2^2=sum_k |U0_k|^2"]
    complete_hermitian_coefficient_sum_used: Literal[True]
    half_lattice_factor_used: Literal[False]
    launch_l2_square: ExactRational
    launch_l2_square_digest: Sha256Digest
    lower_norm_integer: PositiveInteger
    upper_norm_integer: PositiveInteger
    lower_square: PositiveInteger
    upper_square: PositiveInteger
    lower_margin: ExactRational
    lower_margin_digest: Sha256Digest
    upper_margin: ExactRational
    upper_margin_digest: Sha256Digest
    exact_strict_square_bracket_proved: Literal[True]
    solution_class: Literal["B56-launched Leray-Hopf weak solution"]
    energy_inequality: Literal["||u(T4)||_2^2<=||U0||_2^2"]
    endpoint_solution_norm_strict_upper_bound: PositiveInteger
    endpoint_solution_norm_strict_upper_bound_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_launch_energy(self: Self) -> Self:
        if (
            self.launch_support_count != EXPECTED_LAUNCH_SUPPORT_COUNT
            or self.launch_l2_square != LAUNCH_L2_SQUARE
            or _rational_digest(self.launch_l2_square) != self.launch_l2_square_digest
            or self.launch_l2_square_digest != EXPECTED_LAUNCH_L2_SQUARE_DIGEST
            or self.lower_norm_integer != LAUNCH_NORM_INTEGER_LOWER
            or self.upper_norm_integer != LAUNCH_NORM_INTEGER_UPPER
            or self.lower_square != self.lower_norm_integer**2
            or self.upper_square != self.upper_norm_integer**2
            or self.lower_margin != self.launch_l2_square - self.lower_square
            or self.lower_margin != LAUNCH_SQUARE_LOWER_MARGIN
            or _rational_digest(self.lower_margin) != self.lower_margin_digest
            or self.lower_margin_digest != EXPECTED_LAUNCH_SQUARE_LOWER_MARGIN_DIGEST
            or self.upper_margin != self.upper_square - self.launch_l2_square
            or self.upper_margin != LAUNCH_SQUARE_UPPER_MARGIN
            or _rational_digest(self.upper_margin) != self.upper_margin_digest
            or self.upper_margin_digest != EXPECTED_LAUNCH_SQUARE_UPPER_MARGIN_DIGEST
            or self.lower_margin <= 0
            or self.upper_margin <= 0
            or self.endpoint_solution_norm_strict_upper_bound != self.upper_norm_integer
        ):
            raise ValueError("the exact B56 launch-energy attachment drifted")
        return self


class SelectedModeReplayLedger(_FrozenCertificateModel):
    selected_mode: FourierMode
    reflected_selected_mode: FourierMode
    selected_heat_rate: FourierHeatRate
    selected_mode_outside_f1_augmented: Literal[True]
    selected_coefficient: ExactGaussianFourierVector
    reflected_coefficient: ExactGaussianFourierVector
    coefficient_is_real: Literal[True]
    coefficient_is_transverse: Literal[True]
    hermitian_partner_reconstructed: Literal[True]
    coefficient_square: ExactRational
    coefficient_square_digest: Sha256Digest
    coefficient_square_is_reduced: Literal[True]
    one_displayed_mode_is_sufficient: Literal[True]

    @model_validator(mode="after")
    def reconstructs_selected_mode(self: Self) -> Self:
        observed = (
            self.selected_mode,
            self.reflected_selected_mode,
            self.selected_heat_rate,
            self.selected_coefficient,
            self.reflected_coefficient,
            self.coefficient_square,
            self.coefficient_square_digest,
        )
        expected = (
            SELECTED_MODE,
            REFLECTED_SELECTED_MODE,
            SELECTED_HEAT_RATE,
            SELECTED_COEFFICIENT,
            SELECTED_COEFFICIENT,
            SELECTED_COEFFICIENT_SQUARE,
            EXPECTED_COEFFICIENT_SQUARE_DIGEST,
        )
        if observed != expected:
            raise ValueError("the exact selected S1 coefficient drifted")
        if (
            _mode_squared(self.selected_mode) != self.selected_heat_rate
            or _vector_square(self.selected_coefficient) != self.coefficient_square
            or _rational_digest(self.coefficient_square) != self.coefficient_square_digest
            or self.coefficient_square.numerator <= 0
            or self.coefficient_square.denominator <= 0
        ):
            raise ValueError("the selected coefficient arithmetic detached from its source")
        return self


class HeatKernelLowerBoundLedger(_FrozenCertificateModel):
    heat_rate: FourierHeatRate
    horizon: ExactRational
    heat_rate_times_horizon: ExactRational
    heat_rate_times_horizon_exceeds_one: Literal[True]
    kernel_formula: Literal["K_a(t)=(a*t-1+exp(-a*t))/a^2"]
    initial_value_identity: Literal["K_a(0)=0"]
    differential_identity: Literal["K_a'(t)+a*K_a(t)=t"]
    nonnegativity_lemma: Literal["exp(-x)>=1-x"]
    kernel_nonnegative_for_nonnegative_time: Literal[True]
    exponential_is_strictly_positive: Literal[True]
    rational_lower_bound: ExactRational
    rational_lower_bound_digest: Sha256Digest
    endpoint_strict_lower_bound: Literal["K_a(T4)>(a*T4-1)/a^2"]
    heat_sign_convention: Literal["Lambda=-Delta with positive mode rate |k|^2"]

    @model_validator(mode="after")
    def reconstructs_kernel(self: Self) -> Self:
        if (
            self.heat_rate != SELECTED_HEAT_RATE
            or self.horizon != HORIZON
            or self.heat_rate_times_horizon != HEAT_RATE_HORIZON
            or self.heat_rate_times_horizon <= 1
            or self.rational_lower_bound != (self.heat_rate_times_horizon - 1) / self.heat_rate**2
            or self.rational_lower_bound != HEAT_KERNEL_RATIONAL_LOWER
            or _rational_digest(self.rational_lower_bound) != self.rational_lower_bound_digest
            or self.rational_lower_bound_digest != EXPECTED_HEAT_KERNEL_LOWER_DIGEST
        ):
            raise ValueError("the exact endpoint heat-kernel lower bound drifted")
        return self


class OneModeObstructionLedger(_FrozenCertificateModel):
    coefficient_square: ExactRational
    heat_kernel_rational_lower: ExactRational
    one_mode_square_lower: ExactRational
    one_mode_square_lower_digest: Sha256Digest
    corrector_norm_threshold: PositiveInteger
    corrector_norm_threshold_square: PositiveInteger
    cross_product_left: PositiveInteger
    cross_product_right: PositiveInteger
    cross_product_margin: PositiveInteger
    cross_product_margin_digest: Sha256Digest
    exact_integer_cross_product_is_strict: Literal[True]
    selected_endpoint_coefficient_square_exceeds_lower: Literal[True]
    total_corrector_square_dominates_selected_mode: Literal[True]
    hermitian_pair_factor_used: Literal[False]
    corrector_endpoint_norm_strict_lower_bound_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_obstruction(self: Self) -> Self:
        expected_left, expected_right = _threshold_cross_products(
            self.coefficient_square,
            self.corrector_norm_threshold,
        )
        if (
            self.coefficient_square != SELECTED_COEFFICIENT_SQUARE
            or self.heat_kernel_rational_lower != HEAT_KERNEL_RATIONAL_LOWER
            or self.one_mode_square_lower
            != self.coefficient_square * self.heat_kernel_rational_lower**2
            or self.one_mode_square_lower != ONE_MODE_SQUARE_LOWER
            or _rational_digest(self.one_mode_square_lower) != self.one_mode_square_lower_digest
            or self.one_mode_square_lower_digest != EXPECTED_ONE_MODE_SQUARE_LOWER_DIGEST
            or self.corrector_norm_threshold != CORRECTOR_NORM_THRESHOLD
            or self.corrector_norm_threshold_square != self.corrector_norm_threshold**2
            or (self.cross_product_left, self.cross_product_right)
            != (expected_left, expected_right)
            or self.cross_product_margin != expected_left - expected_right
            or self.cross_product_margin <= 0
            or _integer_digest(self.cross_product_margin) != self.cross_product_margin_digest
            or self.cross_product_margin_digest != EXPECTED_CROSS_PRODUCT_MARGIN_DIGEST
        ):
            raise ValueError("the exact one-mode lower-bound cross product drifted")
        return self


class ConditionalSmallRemainderLedger(_FrozenCertificateModel):
    solution_class: Literal["B56-launched Leray-Hopf weak solution"]
    decomposition_assumption: Literal["h=Y1+rho at T4"]
    endpoint_solution_norm_source: Literal[
        "exact B56 launch norm plus Leray-Hopf energy inequality"
    ]
    endpoint_solution_norm_strict_upper_bound: PositiveInteger
    endpoint_solution_norm_strict_upper_bound_proved: Literal[True]
    tail_definition: Literal["h=(I-P_(F1+))*u"]
    orthogonal_projection_contraction: Literal["||h(T4)||_2<=||u(T4)||_2"]
    endpoint_tail_norm_strict_upper_bound: PositiveInteger
    reverse_triangle_inequality: Literal["||rho(T4)||_2>=||Y1(T4)||_2-||h(T4)||_2"]
    corrector_norm_strict_lower_bound: PositiveInteger
    remainder_norm_strict_lower_bound: PositiveInteger
    subtraction_identity: Literal["1800000000-868277=1799131723"]
    small_remainder_predicate: Literal["SmallL2RemainderAroundY1 := [||rho(T4)||_2<=1799131723]"]
    conditional_remainder_lower_bound_proved: Literal[True]
    small_l2_remainder_around_y1_is_false_under_assumptions: Literal[True]
    actual_tail_is_large_proved: Literal[False]
    exact_heat_kernel_rejected: Literal[False]
    f1_augmented_support_rejected: Literal[False]

    @model_validator(mode="after")
    def reconstructs_implications(self: Self) -> Self:
        if (
            self.endpoint_solution_norm_strict_upper_bound != ENDPOINT_SOLUTION_NORM_CAP
            or self.endpoint_tail_norm_strict_upper_bound != ENDPOINT_SOLUTION_NORM_CAP
            or self.corrector_norm_strict_lower_bound != CORRECTOR_NORM_THRESHOLD
            or self.remainder_norm_strict_lower_bound
            != self.corrector_norm_strict_lower_bound - self.endpoint_tail_norm_strict_upper_bound
            or self.remainder_norm_strict_lower_bound != REMAINDER_NORM_THRESHOLD
        ):
            raise ValueError("the conditional reverse-triangle implication drifted")
        return self


class NonautonomousDesignLedger(_FrozenCertificateModel):
    projected_center_equation: Literal["c_F'=-Lambda*c_F+P*Q(c_F,c_F); c_F(0)=U0"]
    projected_defect: Literal["d_F=(I-P)*Q(c_F,c_F)"]
    projected_correction_identity: Literal["v_F'=L_F(t)*v_F+d_F+Q(v_F,v_F); v_F(0)=0"]
    b122_center_identity: Literal["c_122'=-Lambda*c_122+Q(c_122,c_122)-Q(b,b)"]
    b122_defect: Literal["d_122=Q(b,b)"]
    b122_correction_identity: Literal["v_122'=L_122(t)*v_122+d_122+Q(v_122,v_122); v_122(0)=0"]
    affine_response_design: Literal["y_c'=L_c(t)*y_c+d_c; y_c(0)=0"]
    affine_remainder_design: Literal["rho_c'=L_c(t)*rho_c+Q(y_c+rho_c,y_c+rho_c); rho_c(0)=0"]
    backward_adjoint_design: Literal["-psi_c'=L_c(t)^*psi_c; psi_c(T4)=g"]
    endpoint_pairing_design: Literal[
        "[g,u(T4)]_R=[g,c(T4)]_R+integral[psi_c,d_c]_R+integral[psi_c,Q(v,v)]_R"
    ]
    algebraic_design_identities_recorded: Literal[True]
    infinite_dimensional_adjoint_identity_proved: Literal[False]


class B154TruthLedger(_FrozenCertificateModel):
    exact_b153_source_replayed: Literal[True]
    exact_launch_energy_cap_proved: Literal[True]
    leray_hopf_endpoint_norm_cap_proved: Literal[True]
    exact_selected_s1_coefficient_replayed: Literal[True]
    exact_heat_kernel_rational_lower_bound_proved: Literal[True]
    exact_one_mode_corrector_lower_bound_proved: Literal[True]
    conditional_small_l2_remainder_around_y1_rejected: Literal[True]
    projected_center_trajectory_enclosed: Literal[False]
    b122_center_trajectory_enclosed: Literal[False]
    projected_affine_response_enclosed: Literal[False]
    b122_affine_response_enclosed: Literal[False]
    adjoint_evolution_enclosed: Literal[False]
    adjoint_cylinder_passage_proved: Literal[False]
    actual_history_remainder_tube_proved: Literal[False]
    signed_center_budget_proved: Literal[False]
    signed_affine_budget_proved: Literal[False]
    signed_nonlinear_budget_proved: Literal[False]
    complete_residual_budget_proved: Literal[False]
    endpoint_target_bound_proved: Literal[False]
    b151_action_gate_proved: Literal[False]
    b146_improvement_proved: Literal[False]
    b106_entry_proved: Literal[False]
    b95_entry_proved: Literal[False]
    lifespan_through_t4_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B154NonautonomousAffineResponseBoundaryLedger(_FrozenCertificateModel):
    source: B154SourceReplayLedger
    launch_energy: LaunchEnergyLedger
    selected_mode: SelectedModeReplayLedger
    heat_kernel: HeatKernelLowerBoundLedger
    obstruction: OneModeObstructionLedger
    conditional: ConditionalSmallRemainderLedger
    design: NonautonomousDesignLedger
    truth: B154TruthLedger

    @model_validator(mode="after")
    def reconstructs_boundary(self: Self) -> Self:
        if (
            self.source.launch_support_count != self.launch_energy.launch_support_count
            or self.launch_energy.endpoint_solution_norm_strict_upper_bound
            != self.conditional.endpoint_solution_norm_strict_upper_bound
            or self.launch_energy.endpoint_solution_norm_strict_upper_bound
            != self.conditional.endpoint_tail_norm_strict_upper_bound
            or self.selected_mode.coefficient_square != self.obstruction.coefficient_square
            or self.heat_kernel.rational_lower_bound != self.obstruction.heat_kernel_rational_lower
            or self.obstruction.corrector_norm_threshold
            != self.conditional.corrector_norm_strict_lower_bound
            or not self.truth.conditional_small_l2_remainder_around_y1_rejected
            or self.conditional.actual_tail_is_large_proved
        ):
            raise ValueError("the exact B154 implication chain detached")
        return self


class B154NonautonomousAffineResponseBoundaryCertificate(_FrozenCertificateModel):
    schema_version: Literal["b154-nonautonomous-affine-response-boundary-v1"]
    outcome: Literal["conditional_one_mode_heat_corrector_obstruction"]
    ledger: B154NonautonomousAffineResponseBoundaryLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = _mathematical_digest(self.ledger)
        if self.mathematical_digest != observed:
            raise ValueError("the B154 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B154 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


def _verified(value: InvariantFlag, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise NonautonomousAffineResponseBoundaryError(message)
    return True


def _rational_digest(value: ExactRational) -> Sha256Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> Sha256Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


def _vector_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        start=Fraction(0),
    )


def _field_square(value: ExactGaussianFourierField) -> ExactRational:
    return sum((_vector_square(coefficient) for coefficient in value.values()), start=Fraction(0))


def _vector_is_real(value: ExactGaussianFourierVector) -> InvariantFlag:
    return all(imaginary == 0 for _, imaginary in value)


def _vector_is_transverse(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> InvariantFlag:
    return all(
        sum(Fraction(mode[index]) * value[index][part] for index in range(3)) == 0
        for part in range(2)
    )


def _vector_conjugate(value: ExactGaussianFourierVector) -> ExactGaussianFourierVector:
    return (
        (value[0][0], -value[0][1]),
        (value[1][0], -value[1][1]),
        (value[2][0], -value[2][1]),
    )


def _support_digest(support: FourierSupportSet) -> Sha256Digest:
    return _canonical_digest([list(mode) for mode in sorted(support)])


def _rate_ledger_digest(field: ExactGaussianFourierField) -> Sha256Digest:
    return _canonical_digest([[list(mode), _mode_squared(mode)] for mode in sorted(field)])


def _chain_support() -> FourierSupportSet:
    positive = {_chain_mode(index) for index in range(-CHAIN_DEPTH, CHAIN_DEPTH + 1)}
    return frozenset(positive | {_negative_mode(mode) for mode in positive})


def _threshold_cross_products(
    coefficient_square: ExactRational,
    threshold: PositiveInteger,
) -> tuple[PositiveInteger, PositiveInteger]:
    kernel_numerator = 42_816_281
    kernel_denominator = 625_000 * SELECTED_HEAT_RATE**2
    left = coefficient_square.numerator * kernel_numerator**2
    right = threshold**2 * coefficient_square.denominator * kernel_denominator**2
    return left, right


def _validated_source(
    b153_certificate: B153JetClosedHeatCorrectorBoundaryCertificate,
    launch: ExactGaussianFourierField,
) -> tuple[
    B153JetClosedHeatCorrectorBoundaryCertificate,
    ExactGaussianFourierField,
]:
    validated_predecessor = B153JetClosedHeatCorrectorBoundaryCertificate.model_validate_json(
        b153_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    launch_digest = _field_digest(validated_launch)
    if (
        validated_predecessor.mathematical_digest != B153_MATHEMATICAL_DIGEST
        or len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or launch_digest != EXPECTED_LAUNCH_DIGEST
        or validated_predecessor.ledger.source.launch_support_count != len(validated_launch)
        or validated_predecessor.ledger.source.launch_digest != launch_digest
    ):
        raise NonautonomousAffineResponseBoundaryError("the supplied B153/B56 source pair drifted")
    return validated_predecessor, validated_launch


def _reconstruct_s1(
    predecessor: B153JetClosedHeatCorrectorBoundaryCertificate,
    launch: ExactGaussianFourierField,
) -> tuple[B154SourceReplayLedger, FourierSupportSet, ExactGaussianFourierField]:
    _, jet1, jet2, _, replayed_launch = _material_jets(launch)
    f1 = frozenset(set(replayed_launch) | set(jet1))
    f1_augmented = frozenset(set(f1) | set(_chain_support()))
    s1 = {mode: value for mode, value in jet2.items() if mode not in f1_augmented}
    source = B154SourceReplayLedger(
        b153_schema_version=predecessor.schema_version,
        b153_outcome=predecessor.outcome,
        b153_mathematical_digest=predecessor.mathematical_digest,
        launch_support_count=len(launch),
        launch_digest=_field_digest(launch),
        f1_augmented_support_count=len(f1_augmented),
        f1_augmented_support_digest=_support_digest(f1_augmented),
        s1_row_count=len(s1),
        s1_field_digest=_field_digest(s1),
        s1_support_digest=_support_digest(frozenset(s1)),
        s1_rate_ledger_digest=_rate_ledger_digest(s1),
        predecessor_certificate_strictly_revalidated=True,
        launch_strictly_revalidated=True,
        complete_s1_reconstructed_from_launch=True,
    )
    corrector = predecessor.ledger.corrector
    if (
        source.f1_augmented_support_count != corrector.dynamic_core_support_count
        or source.f1_augmented_support_digest != corrector.dynamic_core_support_digest
        or source.s1_row_count != corrector.omitted_jet_row_count
        or source.s1_field_digest != corrector.omitted_jet_field_digest
        or source.s1_support_digest != corrector.omitted_jet_support_digest
        or source.s1_rate_ledger_digest != corrector.omitted_jet_rate_ledger_digest
    ):
        raise NonautonomousAffineResponseBoundaryError(
            "the independently reconstructed S1 field detached from B153"
        )
    return source, f1_augmented, s1


def _build_selected_mode_ledger(
    f1_augmented: FourierSupportSet,
    s1: ExactGaussianFourierField,
) -> SelectedModeReplayLedger:
    coefficient = s1.get(SELECTED_MODE)
    reflected = s1.get(REFLECTED_SELECTED_MODE)
    if coefficient is None or reflected is None:
        raise NonautonomousAffineResponseBoundaryError(
            "the selected Hermitian S1 mode pair is absent"
        )
    coefficient_square = _vector_square(coefficient)
    return SelectedModeReplayLedger(
        selected_mode=SELECTED_MODE,
        reflected_selected_mode=REFLECTED_SELECTED_MODE,
        selected_heat_rate=_mode_squared(SELECTED_MODE),
        selected_mode_outside_f1_augmented=_verified(
            SELECTED_MODE not in f1_augmented,
            "the selected obstruction mode entered F1+",
        ),
        selected_coefficient=coefficient,
        reflected_coefficient=reflected,
        coefficient_is_real=_verified(
            _vector_is_real(coefficient),
            "the selected S1 coefficient is no longer real",
        ),
        coefficient_is_transverse=_verified(
            _vector_is_transverse(SELECTED_MODE, coefficient),
            "the selected S1 coefficient lost transversality",
        ),
        hermitian_partner_reconstructed=_verified(
            reflected == _vector_conjugate(coefficient),
            "the selected S1 coefficient lost its Hermitian partner",
        ),
        coefficient_square=coefficient_square,
        coefficient_square_digest=_rational_digest(coefficient_square),
        coefficient_square_is_reduced=True,
        one_displayed_mode_is_sufficient=True,
    )


def _build_launch_energy_ledger(launch: ExactGaussianFourierField) -> LaunchEnergyLedger:
    launch_l2_square = _field_square(launch)
    lower_square = LAUNCH_NORM_INTEGER_LOWER**2
    upper_square = LAUNCH_NORM_INTEGER_UPPER**2
    lower_margin = launch_l2_square - lower_square
    upper_margin = upper_square - launch_l2_square
    return LaunchEnergyLedger(
        launch_support_count=len(launch),
        norm_convention="||U0||_2^2=sum_k |U0_k|^2",
        complete_hermitian_coefficient_sum_used=True,
        half_lattice_factor_used=False,
        launch_l2_square=launch_l2_square,
        launch_l2_square_digest=_rational_digest(launch_l2_square),
        lower_norm_integer=LAUNCH_NORM_INTEGER_LOWER,
        upper_norm_integer=LAUNCH_NORM_INTEGER_UPPER,
        lower_square=lower_square,
        upper_square=upper_square,
        lower_margin=lower_margin,
        lower_margin_digest=_rational_digest(lower_margin),
        upper_margin=upper_margin,
        upper_margin_digest=_rational_digest(upper_margin),
        exact_strict_square_bracket_proved=_verified(
            lower_margin > 0 and upper_margin > 0,
            "the exact launch norm escaped its strict integer bracket",
        ),
        solution_class="B56-launched Leray-Hopf weak solution",
        energy_inequality="||u(T4)||_2^2<=||U0||_2^2",
        endpoint_solution_norm_strict_upper_bound=LAUNCH_NORM_INTEGER_UPPER,
        endpoint_solution_norm_strict_upper_bound_proved=True,
    )


def _build_heat_kernel_ledger() -> HeatKernelLowerBoundLedger:
    return HeatKernelLowerBoundLedger(
        heat_rate=SELECTED_HEAT_RATE,
        horizon=HORIZON,
        heat_rate_times_horizon=SELECTED_HEAT_RATE * HORIZON,
        heat_rate_times_horizon_exceeds_one=True,
        kernel_formula="K_a(t)=(a*t-1+exp(-a*t))/a^2",
        initial_value_identity="K_a(0)=0",
        differential_identity="K_a'(t)+a*K_a(t)=t",
        nonnegativity_lemma="exp(-x)>=1-x",
        kernel_nonnegative_for_nonnegative_time=True,
        exponential_is_strictly_positive=True,
        rational_lower_bound=HEAT_KERNEL_RATIONAL_LOWER,
        rational_lower_bound_digest=_rational_digest(HEAT_KERNEL_RATIONAL_LOWER),
        endpoint_strict_lower_bound="K_a(T4)>(a*T4-1)/a^2",
        heat_sign_convention="Lambda=-Delta with positive mode rate |k|^2",
    )


def _build_obstruction_ledger() -> OneModeObstructionLedger:
    left, right = _threshold_cross_products(
        SELECTED_COEFFICIENT_SQUARE,
        CORRECTOR_NORM_THRESHOLD,
    )
    margin = left - right
    return OneModeObstructionLedger(
        coefficient_square=SELECTED_COEFFICIENT_SQUARE,
        heat_kernel_rational_lower=HEAT_KERNEL_RATIONAL_LOWER,
        one_mode_square_lower=ONE_MODE_SQUARE_LOWER,
        one_mode_square_lower_digest=_rational_digest(ONE_MODE_SQUARE_LOWER),
        corrector_norm_threshold=CORRECTOR_NORM_THRESHOLD,
        corrector_norm_threshold_square=CORRECTOR_NORM_THRESHOLD**2,
        cross_product_left=left,
        cross_product_right=right,
        cross_product_margin=margin,
        cross_product_margin_digest=_integer_digest(margin),
        exact_integer_cross_product_is_strict=_verified(
            margin > 0,
            "the one-mode lower-bound cross product is no longer strict",
        ),
        selected_endpoint_coefficient_square_exceeds_lower=True,
        total_corrector_square_dominates_selected_mode=True,
        hermitian_pair_factor_used=False,
        corrector_endpoint_norm_strict_lower_bound_proved=True,
    )


def _build_conditional_ledger(
    launch_energy: LaunchEnergyLedger,
) -> ConditionalSmallRemainderLedger:
    return ConditionalSmallRemainderLedger(
        solution_class=launch_energy.solution_class,
        decomposition_assumption="h=Y1+rho at T4",
        endpoint_solution_norm_source=("exact B56 launch norm plus Leray-Hopf energy inequality"),
        endpoint_solution_norm_strict_upper_bound=(
            launch_energy.endpoint_solution_norm_strict_upper_bound
        ),
        endpoint_solution_norm_strict_upper_bound_proved=True,
        tail_definition="h=(I-P_(F1+))*u",
        orthogonal_projection_contraction="||h(T4)||_2<=||u(T4)||_2",
        endpoint_tail_norm_strict_upper_bound=ENDPOINT_SOLUTION_NORM_CAP,
        reverse_triangle_inequality=("||rho(T4)||_2>=||Y1(T4)||_2-||h(T4)||_2"),
        corrector_norm_strict_lower_bound=CORRECTOR_NORM_THRESHOLD,
        remainder_norm_strict_lower_bound=REMAINDER_NORM_THRESHOLD,
        subtraction_identity="1800000000-868277=1799131723",
        small_remainder_predicate=("SmallL2RemainderAroundY1 := [||rho(T4)||_2<=1799131723]"),
        conditional_remainder_lower_bound_proved=True,
        small_l2_remainder_around_y1_is_false_under_assumptions=True,
        actual_tail_is_large_proved=False,
        exact_heat_kernel_rejected=False,
        f1_augmented_support_rejected=False,
    )


def _build_design_ledger() -> NonautonomousDesignLedger:
    return NonautonomousDesignLedger(
        projected_center_equation="c_F'=-Lambda*c_F+P*Q(c_F,c_F); c_F(0)=U0",
        projected_defect="d_F=(I-P)*Q(c_F,c_F)",
        projected_correction_identity=("v_F'=L_F(t)*v_F+d_F+Q(v_F,v_F); v_F(0)=0"),
        b122_center_identity=("c_122'=-Lambda*c_122+Q(c_122,c_122)-Q(b,b)"),
        b122_defect="d_122=Q(b,b)",
        b122_correction_identity=("v_122'=L_122(t)*v_122+d_122+Q(v_122,v_122); v_122(0)=0"),
        affine_response_design="y_c'=L_c(t)*y_c+d_c; y_c(0)=0",
        affine_remainder_design=("rho_c'=L_c(t)*rho_c+Q(y_c+rho_c,y_c+rho_c); rho_c(0)=0"),
        backward_adjoint_design="-psi_c'=L_c(t)^*psi_c; psi_c(T4)=g",
        endpoint_pairing_design=(
            "[g,u(T4)]_R=[g,c(T4)]_R+integral[psi_c,d_c]_R+integral[psi_c,Q(v,v)]_R"
        ),
        algebraic_design_identities_recorded=True,
        infinite_dimensional_adjoint_identity_proved=False,
    )


def _build_truth_ledger() -> B154TruthLedger:
    return B154TruthLedger(
        exact_b153_source_replayed=True,
        exact_launch_energy_cap_proved=True,
        leray_hopf_endpoint_norm_cap_proved=True,
        exact_selected_s1_coefficient_replayed=True,
        exact_heat_kernel_rational_lower_bound_proved=True,
        exact_one_mode_corrector_lower_bound_proved=True,
        conditional_small_l2_remainder_around_y1_rejected=True,
        projected_center_trajectory_enclosed=False,
        b122_center_trajectory_enclosed=False,
        projected_affine_response_enclosed=False,
        b122_affine_response_enclosed=False,
        adjoint_evolution_enclosed=False,
        adjoint_cylinder_passage_proved=False,
        actual_history_remainder_tube_proved=False,
        signed_center_budget_proved=False,
        signed_affine_budget_proved=False,
        signed_nonlinear_budget_proved=False,
        complete_residual_budget_proved=False,
        endpoint_target_bound_proved=False,
        b151_action_gate_proved=False,
        b146_improvement_proved=False,
        b106_entry_proved=False,
        b95_entry_proved=False,
        lifespan_through_t4_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )


def _mathematical_digest(
    ledger: B154NonautonomousAffineResponseBoundaryLedger,
) -> Sha256Digest:
    return _canonical_digest([SCHEMA_VERSION, OUTCOME, ledger.model_dump(mode="json")])


def build_b154_nonautonomous_affine_response_boundary_certificate(
    b153_certificate: B153JetClosedHeatCorrectorBoundaryCertificate,
    launch: ExactGaussianFourierField,
) -> B154NonautonomousAffineResponseBoundaryCertificate:
    predecessor, validated_launch = _validated_source(b153_certificate, launch)
    source, f1_augmented, s1 = _reconstruct_s1(predecessor, validated_launch)
    launch_energy = _build_launch_energy_ledger(validated_launch)
    ledger = B154NonautonomousAffineResponseBoundaryLedger(
        source=source,
        launch_energy=launch_energy,
        selected_mode=_build_selected_mode_ledger(f1_augmented, s1),
        heat_kernel=_build_heat_kernel_ledger(),
        obstruction=_build_obstruction_ledger(),
        conditional=_build_conditional_ledger(launch_energy),
        design=_build_design_ledger(),
        truth=_build_truth_ledger(),
    )
    return B154NonautonomousAffineResponseBoundaryCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=_mathematical_digest(ledger),
    )
