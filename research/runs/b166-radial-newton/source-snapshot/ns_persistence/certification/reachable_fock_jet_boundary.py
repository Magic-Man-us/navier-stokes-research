from __future__ import annotations

import hashlib
from fractions import Fraction
from math import factorial
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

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
    _gaussian_add,
    _gaussian_conjugate,
    _gaussian_multiply,
    _mode_squared,
    _vector_add,
    _vector_conjugate,
    _vector_rational_scale,
)
from ns_persistence.certification.fock_ladder_resummation import EXACT_FIELD_ADAPTER
from ns_persistence.certification.fock_residual_obstruction import (
    EXPECTED_MATHEMATICAL_DIGEST as B151_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.fock_residual_obstruction import (
    B151FockResidualObstructionCertificate,
    _field_inside_invariant_gamma,
)
from ns_persistence.certification.tail_allowance import _field_digest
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

SCHEMA_VERSION: Literal["b152-reachable-fock-jet-boundary-v1"] = (
    "b152-reachable-fock-jet-boundary-v1"
)
OUTCOME: Literal["exact_reachable_core_and_third_material_jet_boundary"] = (
    "exact_reachable_core_and_third_material_jet_boundary"
)
EXPECTED_MATHEMATICAL_DIGEST = "18257b3fb7a9415ebb0819536a12581b38783125a36d5f398fcda9b22db5a6fc"

LOW_MODE: FourierMode = (0, 0, 1)
DOUBLE_LOW_MODE: FourierMode = (0, 0, 2)
TARGET_RATE: FourierHeatRate = 2_970_344
CHAIN_DEPTH: PositiveInteger = 5
TARGET_POLARIZATION: tuple[int, int, int] = (-338, 1_690, 0)
TRANSVERSE_POLARIZATION: tuple[int, int, int] = (1_690, 338, 0)
ANCESTOR_ALPHA: FourierMode = (6_591, 2_197, 0)
ANCESTOR_BETA: FourierMode = (-6_929, -507, 0)
ANCESTOR_VERTICAL_LEAF: FourierMode = (0, 0, -2)
ANCESTOR_HEAT_RATE: FourierHeatRate = 48_268_090
SELECTED_CHAIN_RATE: FourierHeatRate = 2_970_348
SELECTED_RATE_GAP: PositiveInteger = 93_565_836
SELECTED_SOURCE_RATE: FourierHeatRate = 96_536_184
ANCESTOR_VECTOR: tuple[int, int, int] = (1, -5, -4_394)

EXPECTED_CORE_SUPPORT_DIGEST = "247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4"
EXPECTED_Q0_DIGEST = "3991691cd02f9234fd6488e94e2f4a80672e29b925032e2512185956f82a3c5d"
EXPECTED_J1_DIGEST = "4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a"
EXPECTED_J2_DIGEST = "98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788"
EXPECTED_J3_DIGEST = "a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb"
EXPECTED_J1_CORE_DIGEST = "450d992b5ea892f4e5af3c7604f9f7757caf3dbbacf6ed887ca64c2ad9062775"
EXPECTED_J2_CORE_DIGEST = "40f068f2d4f4f1ec5059c269c69719ad01ccd1b8820e5f25859abac654add878"
EXPECTED_J3_CORE_DIGEST = "ac4bb0972b8b5f1121204e23aec9408f079382aa6bfc73415c0c2ee4eeb8d873"

A2 = Fraction(
    127_903_633_641_306_322_383_639_802_736_053_517_639_680_000,
    35_277_477_240_236_655_454_725_727_590_844_804_569,
)
A3 = Fraction(
    7_826_110_290_392_169_463_701_553_382_098_920_870_665_564_280_615_665_947_244_819_914_277_535_150_080_000,
    3_043_975_721_373_276_798_152_013_100_210_754_625_816_411_440_942_507_841_591_021,
)
BARE_C2_T4_CUBIC = Fraction(
    382_134_291_523_055_149_594_802_411_235_298_870_637_967_005_889_436_813_830_313_472_376_832_771,
    13_934_215_033_141_831_046_228_087_311_755_773_738_783_621_708_416_021_003_376_866_149_902_343_750,
)
C1 = Fraction(
    718_989_464_173_375_948_747_138_547_164_843_064_558_703_447_942_613_964_800_000_000,
    63_014_919_439_496_274_627_661_627_440_563_270_266_423_237_333,
)
C2 = Fraction(
    -140_952_638_704_059_745_800_954_453_048_827_368_111_734_790_668_793_278_487_552_819_200_000_000,
    63_014_919_439_496_274_627_661_627_440_563_270_266_423_237_333,
)
B2 = Fraction(
    26_310_312_894_790_228_091_081_551_648_340_269_295_559_954_998_325_640_149_232_165_241_475_216_708_625_584_456_706_087_239_967_692_415_334_770_106_279_754_939_965_385_342_279_680_000,
    1_539_649_318_055_116_797_763_551_370_150_796_394_291_508_365_971_513_202_135_944_358_942_959_827_384_226_372_301_530_840_967_863_461_997_854_612_059,
)
SELECTED_PAIR_B2 = Fraction(
    639_518_168_206_531_611_918_199_013_680_267_588_198_400_000,
    317_497_295_162_129_899_092_531_548_317_603_241_121,
)
SIGNED_DEGREE_ZERO_B2 = Fraction(
    -44_464_428_792_195_485_473_927_822_285_695_055_109_496_323_947_170_331_852_202_359_258_093_116_237_577_237_731_833_287_435_545_400_181_915_761_479_612_785_848_541_501_228_452_659_200_000,
    1_539_649_318_055_116_797_763_551_370_150_796_394_291_508_365_971_513_202_135_944_358_942_959_827_384_226_372_301_530_840_967_863_461_997_854_612_059,
)

ZERO = Fraction(0)
ZERO_GAUSSIAN: GaussianRationalCoefficient = ZERO, ZERO
ZERO_VECTOR: ExactGaussianFourierVector = ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN

type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type ChainIndex = Annotated[int, Strict(), Field(ge=-CHAIN_DEPTH, le=CHAIN_DEPTH)]
type PolarizationVector = tuple[int, int, int]
type CoreSupport = frozenset[FourierMode]
type MaterialJetReplay = tuple[
    ExactGaussianFourierField,
    ExactGaussianFourierField,
    ExactGaussianFourierField,
    ExactGaussianFourierField,
    ExactGaussianFourierField,
]
type JetFields = tuple[
    ExactGaussianFourierField,
    ExactGaussianFourierField,
    ExactGaussianFourierField,
    ExactGaussianFourierField,
]
type ResidualCoefficients = tuple[
    GaussianRationalCoefficient,
    GaussianRationalCoefficient,
    GaussianRationalCoefficient,
]
type InvariantFlag = bool
type VerificationMessage = str


class ReachableFockJetBoundaryError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B152SourceReplayLedger(_FrozenCertificateModel):
    b151_schema_version: Literal["b151-fock-residual-obstruction-v1"]
    b151_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    predecessor_certificate_strictly_revalidated: Literal[True]
    launch_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_source(self: Self) -> Self:
        if (
            self.b151_schema_version,
            self.b151_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
        ) != (
            "b151-fock-residual-obstruction-v1",
            B151_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
        ):
            raise ValueError("the attached B151 or frozen launch drifted")
        return self


class FiniteCoreLedger(_FrozenCertificateModel):
    chain_depth: PositiveInteger
    launch_support_count: PositiveInteger
    chain_support_count: PositiveInteger
    launch_chain_intersection_count: NonnegativeCount
    core_support_count: PositiveInteger
    hermitian_representative_count: PositiveInteger
    core_support_digest: Sha256Digest
    ordered_core_pair_count: PositiveInteger
    core_modes_reached_by_ordered_pairs: PositiveInteger
    distinct_heat_rate_count: PositiveInteger
    maximum_heat_rate: FourierHeatRate
    initial_tail_energy_is_zero: Literal[True]

    @model_validator(mode="after")
    def reconstructs_core(self: Self) -> Self:
        observed = (
            self.chain_depth,
            self.launch_support_count,
            self.chain_support_count,
            self.launch_chain_intersection_count,
            self.core_support_count,
            self.hermitian_representative_count,
            self.core_support_digest,
            self.ordered_core_pair_count,
            self.core_modes_reached_by_ordered_pairs,
            self.distinct_heat_rate_count,
            self.maximum_heat_rate,
        )
        expected = (
            CHAIN_DEPTH,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            22,
            0,
            66,
            33,
            EXPECTED_CORE_SUPPORT_DIGEST,
            330,
            66,
            12,
            1_254_970_340,
        )
        if observed != expected:
            raise ValueError("the exact 66-mode reachable core drifted")
        return self


class MaterialJetLedger(_FrozenCertificateModel):
    first_jet_formula: Literal["J1=-Lambda*U0+Q(U0,U0)"]
    second_jet_formula: Literal["J2=-Lambda*J1+Q(J1,U0)+Q(U0,J1)"]
    third_jet_formula: Literal["J3=-Lambda*J2+Q(J2,U0)+2Q(J1,J1)+Q(U0,J2)"]
    q0_support_count: PositiveInteger
    q0_digest: Sha256Digest
    j1_support_count: PositiveInteger
    j1_digest: Sha256Digest
    j2_support_count: PositiveInteger
    j2_digest: Sha256Digest
    j3_support_count: PositiveInteger
    j3_digest: Sha256Digest
    j1_core_support_count: PositiveInteger
    j1_core_digest: Sha256Digest
    j2_core_support_count: PositiveInteger
    j2_core_digest: Sha256Digest
    j3_core_support_count: PositiveInteger
    j3_core_digest: Sha256Digest
    u0_target_fiber_count: NonnegativeCount
    j1_target_fiber_count: NonnegativeCount
    j2_target_fiber_count: PositiveInteger
    j3_target_fiber_count: PositiveInteger
    every_replayed_field_is_mean_zero: Literal[True]
    every_replayed_field_is_hermitian: Literal[True]
    every_replayed_field_is_transverse: Literal[True]
    every_replayed_field_is_gamma_supported: Literal[True]

    @model_validator(mode="after")
    def reconstructs_material_jets(self: Self) -> Self:
        observed = (
            self.q0_support_count,
            self.q0_digest,
            self.j1_support_count,
            self.j1_digest,
            self.j2_support_count,
            self.j2_digest,
            self.j3_support_count,
            self.j3_digest,
            self.j1_core_support_count,
            self.j1_core_digest,
            self.j2_core_support_count,
            self.j2_core_digest,
            self.j3_core_support_count,
            self.j3_core_digest,
            self.u0_target_fiber_count,
            self.j1_target_fiber_count,
            self.j2_target_fiber_count,
            self.j3_target_fiber_count,
        )
        expected = (
            622,
            EXPECTED_Q0_DIGEST,
            658,
            EXPECTED_J1_DIGEST,
            7_478,
            EXPECTED_J2_DIGEST,
            58_142,
            EXPECTED_J3_DIGEST,
            44,
            EXPECTED_J1_CORE_DIGEST,
            54,
            EXPECTED_J2_CORE_DIGEST,
            62,
            EXPECTED_J3_CORE_DIGEST,
            0,
            0,
            5,
            9,
        )
        if observed != expected:
            raise ValueError("the exact material-jet replay drifted")
        return self


class PolarizationDelayLedger(_FrozenCertificateModel):
    low_mode: FourierMode
    double_low_mode: FourierMode
    selected_chain_index: ChainIndex
    selected_chain_mode: FourierMode
    launch_low_coordinate: ExactRational
    launch_double_low_a_coordinate: ExactRational
    launch_double_low_value: ExactGaussianFourierVector
    first_jet_low_value: ExactGaussianFourierVector
    first_jet_double_low_value: ExactGaussianFourierVector
    launch_selected_chain_value: ExactGaussianFourierVector
    first_jet_selected_chain_value: ExactGaussianFourierVector
    second_jet_selected_chain_value: ExactGaussianFourierVector
    second_jet_scalar: ExactRational
    second_jet_scalar_digest: Sha256Digest
    selected_chain_derivatives_through_three: tuple[
        GaussianRationalCoefficient,
        GaussianRationalCoefficient,
        GaussianRationalCoefficient,
        GaussianRationalCoefficient,
    ]
    third_jet_scalar: ExactRational
    third_jet_scalar_digest: Sha256Digest
    dangerous_chain_coordinate_first_material_order: PositiveInteger
    bare_cubic_taylor_at_t4: ExactRational
    bare_cubic_taylor_digest: Sha256Digest
    bare_cubic_taylor_has_remainder_enclosure: Literal[False]

    @model_validator(mode="after")
    def reconstructs_delay(self: Self) -> Self:
        expected_second = (
            (A2, ZERO),
            (-5 * A2, ZERO),
            (-4_394 * A2, ZERO),
        )
        observed = (
            self.low_mode,
            self.double_low_mode,
            self.selected_chain_index,
            self.selected_chain_mode,
            self.launch_low_coordinate,
            self.launch_double_low_a_coordinate,
            self.launch_double_low_value,
            self.first_jet_low_value,
            self.first_jet_double_low_value,
            self.launch_selected_chain_value,
            self.first_jet_selected_chain_value,
            self.second_jet_selected_chain_value,
            self.second_jet_scalar,
            self.second_jet_scalar_digest,
            self.selected_chain_derivatives_through_three,
            self.third_jet_scalar,
            self.third_jet_scalar_digest,
            self.dangerous_chain_coordinate_first_material_order,
            self.bare_cubic_taylor_at_t4,
            self.bare_cubic_taylor_digest,
        )
        expected = (
            LOW_MODE,
            DOUBLE_LOW_MODE,
            2,
            _chain_mode(2),
            Fraction(-1, 8_788),
            Fraction(-1, 39_546),
            ((Fraction(2, 9), ZERO), ZERO_GAUSSIAN, ZERO_GAUSSIAN),
            ((Fraction(-1), ZERO), ZERO_GAUSSIAN, ZERO_GAUSSIAN),
            ((Fraction(-8, 9), ZERO), ZERO_GAUSSIAN, ZERO_GAUSSIAN),
            ZERO_VECTOR,
            ZERO_VECTOR,
            expected_second,
            A2,
            "d241d39c479a969086f5a79d69bc5d7bbeca05ad7bef81580c8c4f99d27d18ee",
            (ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN, (ZERO, A3)),
            A3,
            "d01c07de6f2a403fc750b911b0a37c675164a3bb9656b3d6e02425b9fec7b018",
            3,
            BARE_C2_T4_CUBIC,
            "5461be175f50e553ca686c48e2009d02ddf7872b0fb94362ad48edd29a2bd805",
        )
        if observed != expected:
            raise ValueError("the exact polarization-delay ledger drifted")
        return self


class CompleteResidualJetLedger(_FrozenCertificateModel):
    residual_definition: Literal["R_d=(b.Q_r_d(u,u))/lambda+i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))"]
    taylor_convention: Literal["R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3)"]
    direct_convolution_coefficients: ResidualCoefficients
    chain_ode_coefficients: ResidualCoefficients
    coefficient_digests: tuple[Sha256Digest, Sha256Digest, Sha256Digest]
    linear_real_coefficient: ExactRational
    quadratic_real_coefficient: ExactRational
    quadratic_imaginary_coefficient: ExactRational
    selected_pair_quadratic_coefficient: GaussianRationalCoefficient
    selected_pair_quadratic_scalar: ExactRational
    signed_degree_zero_quadratic_coefficient: ExactRational
    direct_and_chain_ode_paths_agree: Literal[True]
    complete_quadratic_imaginary_coefficient_is_positive: Literal[True]
    signed_degree_zero_quadratic_coefficient_is_negative: Literal[True]
    selected_pair_is_only_a_strict_subblock: Literal[True]
    selected_pair_owned_without_omitting_other_blocks: Literal[True]
    complete_residual_interval_sign_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_complete_residual(self: Self) -> Self:
        coefficients: ResidualCoefficients = (
            ZERO_GAUSSIAN,
            (C1, ZERO),
            (C2, B2),
        )
        observed = (
            self.direct_convolution_coefficients,
            self.chain_ode_coefficients,
            self.coefficient_digests,
            self.linear_real_coefficient,
            self.quadratic_real_coefficient,
            self.quadratic_imaginary_coefficient,
            self.selected_pair_quadratic_coefficient,
            self.selected_pair_quadratic_scalar,
            self.signed_degree_zero_quadratic_coefficient,
        )
        expected = (
            coefficients,
            coefficients,
            (
                "b046757b1e5c3945fd149a35aaf22851c8b21d0453f3678458a6b1ca09f776e5",
                "65ac6ba8d71ee90a3433c01509d6017aeadd5ec1f5b5168b315ecc854c8e8999",
                "8fc38d005ae585a47e75321888239d6d0051c504527d7f976dfa446b09dbf692",
            ),
            C1,
            C2,
            B2,
            (ZERO, SELECTED_PAIR_B2),
            SELECTED_PAIR_B2,
            SIGNED_DEGREE_ZERO_B2,
        )
        if observed != expected:
            raise ValueError("the complete exact R0 Taylor ledger drifted")
        if not 0 < SELECTED_PAIR_B2 < B2 or SIGNED_DEGREE_ZERO_B2 != -1_690 * B2:
            raise ValueError("the selected pair was confused with the complete residual")
        return self


class SelectedHomogeneousAncestryLedger(_FrozenCertificateModel):
    amplitude_hierarchy: Literal["(partial_t+Lambda)u^[m]=sum_(j=1)^(m-1)Q(u^[j],u^[m-j])"]
    alpha_mode: FourierMode
    beta_mode: FourierMode
    vertical_leaf_mode: FourierMode
    selected_chain_mode: FourierMode
    unique_unordered_nonvertical_target_pair_count: PositiveInteger
    unique_unordered_nonvertical_target_pair: tuple[FourierMode, FourierMode]
    selected_leaves_and_hermitian_reflections_present: Literal[True]
    every_nonvertical_launch_mode_has_zero_vertical_grade: Literal[True]
    alpha_heat_rate: FourierHeatRate
    beta_heat_rate: FourierHeatRate
    selected_chain_rate: FourierHeatRate
    selected_rate_gap: PositiveInteger
    selected_source_rate: FourierHeatRate
    source_rate_identity: Literal["2H+4=L+delta"]
    direct_alpha_beta_ordered_pair_sum: ExactGaussianFourierVector
    first_shear_tree_digest: Sha256Digest
    second_shear_tree_digest: Sha256Digest
    filtered_second_jet_value: ExactGaussianFourierVector
    filtered_second_jet_scalar: ExactRational
    selected_direction: tuple[int, int, int]
    chain_mode_dot_selected_direction: ExactRational
    transverse_polarization_dot_selected_direction: ExactRational
    selected_source_formula: Literal["(partial_t+L)u_q,sel^[3]=A*t*exp(-(L+delta)*t)*v"]
    selected_duhamel_formula: Literal[
        "u_q,sel^[3]=A*exp(-L*t)*(1-exp(-delta*t)*(1+delta*t))/delta^2*v"
    ]
    selected_residual_formula: Literal[
        "R_0,pq^[4]=i*(1690*A/1521)*exp(-(lambda+8)*t)*(1-exp(-delta*t)*(1+delta*t))/delta^2"
    ]
    selected_residual_amplitude: ExactRational
    selected_residual_amplitude_digest: Sha256Digest
    small_time_quadratic_imaginary_coefficient: ExactRational
    exponential_strict_convexity_lemma: Literal["exp(y)>1+y for y>0"]
    selected_scalar_factor_positive_for_every_positive_time: Literal[True]
    selected_degree_four_imaginary_residual_positive_for_every_positive_time: Literal[True]
    selected_degree_four_dual_pairing_negative_for_every_positive_time: Literal[True]
    complete_degree_four_homogeneous_sum_signed: Literal[False]

    @model_validator(mode="after")
    def reconstructs_selected_ancestry(self: Self) -> Self:
        expected_vector: ExactGaussianFourierVector = (
            (A2, ZERO),
            (-5 * A2, ZERO),
            (-4_394 * A2, ZERO),
        )
        observed = (
            self.alpha_mode,
            self.beta_mode,
            self.vertical_leaf_mode,
            self.selected_chain_mode,
            self.unique_unordered_nonvertical_target_pair_count,
            self.unique_unordered_nonvertical_target_pair,
            self.alpha_heat_rate,
            self.beta_heat_rate,
            self.selected_chain_rate,
            self.selected_rate_gap,
            self.selected_source_rate,
            self.direct_alpha_beta_ordered_pair_sum,
            self.first_shear_tree_digest,
            self.second_shear_tree_digest,
            self.filtered_second_jet_value,
            self.filtered_second_jet_scalar,
            self.selected_direction,
            self.chain_mode_dot_selected_direction,
            self.transverse_polarization_dot_selected_direction,
            self.selected_residual_amplitude,
            self.selected_residual_amplitude_digest,
            self.small_time_quadratic_imaginary_coefficient,
        )
        expected = (
            ANCESTOR_ALPHA,
            ANCESTOR_BETA,
            ANCESTOR_VERTICAL_LEAF,
            _chain_mode(2),
            1,
            (ANCESTOR_BETA, ANCESTOR_ALPHA),
            ANCESTOR_HEAT_RATE,
            ANCESTOR_HEAT_RATE,
            SELECTED_CHAIN_RATE,
            SELECTED_RATE_GAP,
            SELECTED_SOURCE_RATE,
            ZERO_VECTOR,
            "710ed4df7d90ae98ec7ab2003451fea790fef768e2e0369010adecdd3e63725e",
            "d42d480d598317e9c1d78f28b8d496afa15f15b804b0c7419e3b00d8d615ee52",
            expected_vector,
            A2,
            ANCESTOR_VECTOR,
            ZERO,
            ZERO,
            Fraction(1_690, 1_521) * A2,
            "1c4323cbe162eff89d20aa106547c4e173b91066cf3fedd133c71a44a47a9f10",
            SELECTED_PAIR_B2,
        )
        if observed != expected:
            raise ValueError("the selected homogeneous ancestry drifted")
        if (
            2 * self.alpha_heat_rate + 4 != self.selected_chain_rate + self.selected_rate_gap
            or self.selected_source_rate != self.selected_chain_rate + self.selected_rate_gap
            or self.selected_rate_gap <= 0
            or self.filtered_second_jet_scalar <= 0
        ):
            raise ValueError("the all-time selected Duhamel sign prerequisites drifted")
        return self


class B152TruthLedger(_FrozenCertificateModel):
    exact_66_mode_core_replayed: Literal[True]
    exact_material_jets_through_order_three_replayed: Literal[True]
    exact_polarization_delay_replayed: Literal[True]
    exact_complete_r0_coefficients_through_order_two_replayed: Literal[True]
    selected_pair_subblock_replayed: Literal[True]
    selected_degree_three_ancestry_replayed: Literal[True]
    resummed_degree_four_pair_channel_proved: Literal[True]
    action_gate_proved: Literal[False]
    rational_center_tube_proved: Literal[False]
    zero_start_tail_energy_envelope_proved: Literal[False]
    complete_residual_interval_sign_proved: Literal[False]
    signed_finite_residual_integral_proved: Literal[False]
    endpoint_target_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B152ReachableFockJetBoundaryLedger(_FrozenCertificateModel):
    source: B152SourceReplayLedger
    core: FiniteCoreLedger
    jets: MaterialJetLedger
    delay: PolarizationDelayLedger
    selected_ancestry: SelectedHomogeneousAncestryLedger
    residual: CompleteResidualJetLedger
    truth: B152TruthLedger

    @model_validator(mode="after")
    def reconstructs_boundary(self: Self) -> Self:
        if self.source.launch_support_count != self.core.launch_support_count:
            raise ValueError("the finite core detached from the frozen launch")
        if self.jets.j2_target_fiber_count <= self.jets.j1_target_fiber_count:
            raise ValueError("the second-jet target-fiber onset drifted")
        if self.delay.third_jet_scalar != self.delay.selected_chain_derivatives_through_three[3][1]:
            raise ValueError("the polarization delay detached from the third jet")
        if (
            self.residual.quadratic_imaginary_coefficient
            <= self.residual.selected_pair_quadratic_scalar
        ):
            raise ValueError("the selected pair was promoted as the complete residual")
        if (
            self.selected_ancestry.small_time_quadratic_imaginary_coefficient
            != self.residual.selected_pair_quadratic_scalar
        ):
            raise ValueError("the all-time selected row detached from its exact Taylor jet")
        return self


class B152ReachableFockJetBoundaryCertificate(_FrozenCertificateModel):
    schema_version: Literal["b152-reachable-fock-jet-boundary-v1"]
    outcome: Literal["exact_reachable_core_and_third_material_jet_boundary"]
    ledger: B152ReachableFockJetBoundaryLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = _mathematical_digest(self.ledger)
        if self.mathematical_digest != observed:
            raise ValueError("the B152 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B152 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


def _chain_mode(index: ChainIndex) -> FourierMode:
    return TARGET_MODE[0], TARGET_MODE[1], -index


def _verified(value: InvariantFlag, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise ReachableFockJetBoundaryError(message)
    return True


def _negative_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _core_support(launch: ExactGaussianFourierField) -> CoreSupport:
    positive = {_chain_mode(index) for index in range(-CHAIN_DEPTH, CHAIN_DEPTH + 1)}
    chain = positive | {_negative_mode(mode) for mode in positive}
    return frozenset(set(launch) | chain)


def _core_support_digest(support: CoreSupport) -> Sha256Digest:
    return _canonical_digest([list(mode) for mode in sorted(support)])


def _add_field_mode(
    field: ExactGaussianFourierField,
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> None:
    combined = _vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def _field_add(*fields: ExactGaussianFourierField) -> ExactGaussianFourierField:
    result: ExactGaussianFourierField = {}
    for field in fields:
        for mode, value in field.items():
            _add_field_mode(result, mode, value)
    return result


def _field_scale(
    field: ExactGaussianFourierField,
    scalar: ExactRational,
) -> ExactGaussianFourierField:
    return {
        mode: scaled
        for mode, value in field.items()
        if (scaled := _vector_rational_scale(value, scalar)) != ZERO_VECTOR
    }


def _negative_laplacian(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    return {
        mode: _vector_rational_scale(value, Fraction(-_mode_squared(mode)))
        for mode, value in field.items()
    }


def _bilinear_field(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    result: ExactGaussianFourierField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            _add_field_mode(
                result,
                _add_modes(left_mode, right_mode),
                _bilinear_value(left_mode, left_value, right_mode, right_value),
            )
    return result


def _material_jets(launch: ExactGaussianFourierField) -> MaterialJetReplay:
    q0 = _bilinear_field(launch, launch)
    jet1 = _field_add(_negative_laplacian(launch), q0)
    jet2 = _field_add(
        _negative_laplacian(jet1),
        _bilinear_field(jet1, launch),
        _bilinear_field(launch, jet1),
    )
    jet3 = _field_add(
        _negative_laplacian(jet2),
        _bilinear_field(jet2, launch),
        _field_scale(_bilinear_field(jet1, jet1), Fraction(2)),
        _bilinear_field(launch, jet2),
    )
    return q0, jet1, jet2, jet3, launch


def _field_is_mean_zero(field: ExactGaussianFourierField) -> InvariantFlag:
    return (0, 0, 0) not in field


def _field_is_hermitian(field: ExactGaussianFourierField) -> InvariantFlag:
    return all(
        field.get(_negative_mode(mode)) == _vector_conjugate(value) for mode, value in field.items()
    )


def _mode_vector_dot(
    mode: PolarizationVector,
    value: ExactGaussianFourierVector,
) -> GaussianRationalCoefficient:
    result = ZERO_GAUSSIAN
    for index, component in enumerate(mode):
        result = _gaussian_add(
            result,
            (Fraction(component) * value[index][0], Fraction(component) * value[index][1]),
        )
    return result


def _field_is_transverse(field: ExactGaussianFourierField) -> InvariantFlag:
    return all(_mode_vector_dot(mode, value) == ZERO_GAUSSIAN for mode, value in field.items())


def _target_fiber_count(field: ExactGaussianFourierField) -> NonnegativeCount:
    return sum(mode[:2] == TARGET_MODE[:2] for mode in field)


def _restrict_field(
    field: ExactGaussianFourierField,
    support: CoreSupport,
) -> ExactGaussianFourierField:
    return {mode: value for mode, value in field.items() if mode in support}


def _target_bilinear(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
    target: FourierMode,
) -> ExactGaussianFourierVector:
    result = ZERO_VECTOR
    for left_mode, left_value in left.items():
        right_mode = (
            target[0] - left_mode[0],
            target[1] - left_mode[1],
            target[2] - left_mode[2],
        )
        right_value = right.get(right_mode)
        if right_value is not None:
            result = _vector_add(
                result,
                _bilinear_value(left_mode, left_value, right_mode, right_value),
            )
    return result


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


def _shear_first_tree(
    first_mode: FourierMode,
    second_mode: FourierMode,
    remaining_mode: FourierMode,
    launch: ExactGaussianFourierField,
) -> ExactGaussianFourierVector:
    inner = _ordered_pair_sum(
        first_mode,
        launch[first_mode],
        second_mode,
        launch[second_mode],
    )
    inner_mode = _add_modes(first_mode, second_mode)
    return _ordered_pair_sum(
        inner_mode,
        inner,
        remaining_mode,
        launch[remaining_mode],
    )


def _normalized_coordinate(
    field: ExactGaussianFourierField,
    mode: FourierMode,
    polarization: PolarizationVector,
) -> GaussianRationalCoefficient:
    real, imaginary = _mode_vector_dot(polarization, field.get(mode, ZERO_VECTOR))
    return real / TARGET_RATE, imaginary / TARGET_RATE


def _multiply_i(value: GaussianRationalCoefficient) -> GaussianRationalCoefficient:
    return -value[1], value[0]


def _vector_scalar(
    value: GaussianRationalCoefficient,
    scalar: ExactRational,
) -> GaussianRationalCoefficient:
    return scalar * value[0], scalar * value[1]


def _ladder_taylor_coefficient(
    jets: JetFields,
    order: NonnegativeCount,
) -> GaussianRationalCoefficient:
    result = ZERO_GAUSSIAN
    for left_order in range(order + 1):
        right_order = order - left_order
        x_value = _normalized_coordinate(jets[left_order], LOW_MODE, TARGET_POLARIZATION)
        c_plus = _normalized_coordinate(
            jets[right_order],
            _chain_mode(1),
            TRANSVERSE_POLARIZATION,
        )
        c_minus = _normalized_coordinate(
            jets[right_order],
            _chain_mode(-1),
            TRANSVERSE_POLARIZATION,
        )
        factor = Fraction(1, factorial(left_order) * factorial(right_order))
        pair = _gaussian_add(
            _gaussian_multiply(x_value, c_plus),
            _gaussian_multiply(_gaussian_conjugate(x_value), c_minus),
        )
        result = _gaussian_add(result, _vector_scalar(pair, factor))
    return _multiply_i(_vector_scalar(result, Fraction(TARGET_RATE)))


def _direct_residual_coefficient(
    jets: JetFields,
    order: NonnegativeCount,
) -> GaussianRationalCoefficient:
    quadratic = ZERO_VECTOR
    for left_order in range(order + 1):
        right_order = order - left_order
        left = _field_scale(jets[left_order], Fraction(1, factorial(left_order)))
        right = _field_scale(jets[right_order], Fraction(1, factorial(right_order)))
        quadratic = _vector_add(quadratic, _target_bilinear(left, right, TARGET_MODE))
    real, imaginary = _mode_vector_dot(TRANSVERSE_POLARIZATION, quadratic)
    normalized = real / TARGET_RATE, imaginary / TARGET_RATE
    return _gaussian_add(normalized, _ladder_taylor_coefficient(jets, order))


def _chain_ode_residual_coefficient(
    jets: JetFields,
    order: NonnegativeCount,
) -> GaussianRationalCoefficient:
    current = _normalized_coordinate(jets[order], TARGET_MODE, TRANSVERSE_POLARIZATION)
    following = _normalized_coordinate(jets[order + 1], TARGET_MODE, TRANSVERSE_POLARIZATION)
    factor = Fraction(1, factorial(order))
    linear = _gaussian_add(
        _vector_scalar(following, factor),
        _vector_scalar(current, factor * TARGET_RATE),
    )
    return _gaussian_add(linear, _ladder_taylor_coefficient(jets, order))


def _gaussian_digest(value: GaussianRationalCoefficient) -> Sha256Digest:
    real, imaginary = value
    payload = f"{real.numerator}/{real.denominator},{imaginary.numerator}/{imaginary.denominator}"
    return hashlib.sha256(payload.encode()).hexdigest()


def _vector_digest(value: ExactGaussianFourierVector) -> Sha256Digest:
    payload = [
        [
            [component[0].numerator, component[0].denominator],
            [component[1].numerator, component[1].denominator],
        ]
        for component in value
    ]
    return _canonical_digest(payload)


def _rational_digest(value: ExactRational) -> Sha256Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _selected_pair_coefficient(jets: JetFields) -> GaussianRationalCoefficient:
    low_value = jets[0][DOUBLE_LOW_MODE]
    chain_value = _vector_rational_scale(jets[2][_chain_mode(2)], Fraction(1, 2))
    output = _vector_add(
        _bilinear_value(DOUBLE_LOW_MODE, low_value, _chain_mode(2), chain_value),
        _bilinear_value(_chain_mode(2), chain_value, DOUBLE_LOW_MODE, low_value),
    )
    real, imaginary = _mode_vector_dot(TRANSVERSE_POLARIZATION, output)
    return real / TARGET_RATE, imaginary / TARGET_RATE


def _validated_source(
    b151_certificate: B151FockResidualObstructionCertificate,
    launch: ExactGaussianFourierField,
) -> tuple[B152SourceReplayLedger, ExactGaussianFourierField]:
    validated_predecessor = B151FockResidualObstructionCertificate.model_validate_json(
        b151_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    if (
        validated_predecessor.mathematical_digest != B151_MATHEMATICAL_DIGEST
        or len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or _field_digest(validated_launch) != EXPECTED_LAUNCH_DIGEST
        or validated_predecessor.source.launch_support_count != len(validated_launch)
        or validated_predecessor.source.launch_digest != _field_digest(validated_launch)
    ):
        raise ReachableFockJetBoundaryError("the supplied B151/B56 source pair drifted")
    source = B152SourceReplayLedger(
        b151_schema_version=validated_predecessor.schema_version,
        b151_mathematical_digest=validated_predecessor.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=_field_digest(validated_launch),
        predecessor_certificate_strictly_revalidated=True,
        launch_strictly_revalidated=True,
    )
    return source, validated_launch


def _build_core_ledger(
    launch: ExactGaussianFourierField,
    support: CoreSupport,
) -> FiniteCoreLedger:
    positive = {_chain_mode(index) for index in range(-CHAIN_DEPTH, CHAIN_DEPTH + 1)}
    chain = positive | {_negative_mode(mode) for mode in positive}
    ordered_pairs = tuple(
        (left, right) for left in support for right in support if _add_modes(left, right) in support
    )
    reached = {_add_modes(left, right) for left, right in ordered_pairs}
    return FiniteCoreLedger(
        chain_depth=CHAIN_DEPTH,
        launch_support_count=len(launch),
        chain_support_count=len(chain),
        launch_chain_intersection_count=len(set(launch) & chain),
        core_support_count=len(support),
        hermitian_representative_count=len(support) // 2,
        core_support_digest=_core_support_digest(support),
        ordered_core_pair_count=len(ordered_pairs),
        core_modes_reached_by_ordered_pairs=len(reached),
        distinct_heat_rate_count=len({_mode_squared(mode) for mode in support}),
        maximum_heat_rate=max(_mode_squared(mode) for mode in support),
        initial_tail_energy_is_zero=_verified(
            set(launch) <= support,
            "the finite core does not contain the complete launch",
        ),
    )


def _build_jet_ledger(
    replay: MaterialJetReplay,
    support: CoreSupport,
) -> MaterialJetLedger:
    q0, jet1, jet2, jet3, launch = replay
    fields: JetFields = launch, jet1, jet2, jet3
    invariant_fields = (q0, *fields)
    jet1_core = _restrict_field(jet1, support)
    jet2_core = _restrict_field(jet2, support)
    jet3_core = _restrict_field(jet3, support)
    return MaterialJetLedger(
        first_jet_formula="J1=-Lambda*U0+Q(U0,U0)",
        second_jet_formula="J2=-Lambda*J1+Q(J1,U0)+Q(U0,J1)",
        third_jet_formula="J3=-Lambda*J2+Q(J2,U0)+2Q(J1,J1)+Q(U0,J2)",
        q0_support_count=len(q0),
        q0_digest=_field_digest(q0),
        j1_support_count=len(jet1),
        j1_digest=_field_digest(jet1),
        j2_support_count=len(jet2),
        j2_digest=_field_digest(jet2),
        j3_support_count=len(jet3),
        j3_digest=_field_digest(jet3),
        j1_core_support_count=len(jet1_core),
        j1_core_digest=_field_digest(jet1_core),
        j2_core_support_count=len(jet2_core),
        j2_core_digest=_field_digest(jet2_core),
        j3_core_support_count=len(jet3_core),
        j3_core_digest=_field_digest(jet3_core),
        u0_target_fiber_count=_target_fiber_count(launch),
        j1_target_fiber_count=_target_fiber_count(jet1),
        j2_target_fiber_count=_target_fiber_count(jet2),
        j3_target_fiber_count=_target_fiber_count(jet3),
        every_replayed_field_is_mean_zero=_verified(
            all(_field_is_mean_zero(field) for field in invariant_fields),
            "a material jet acquired a mean mode",
        ),
        every_replayed_field_is_hermitian=_verified(
            all(_field_is_hermitian(field) for field in invariant_fields),
            "a material jet lost Hermitian symmetry",
        ),
        every_replayed_field_is_transverse=_verified(
            all(_field_is_transverse(field) for field in invariant_fields),
            "a material jet lost transversality",
        ),
        every_replayed_field_is_gamma_supported=_verified(
            all(_field_inside_invariant_gamma(field) for field in invariant_fields),
            "a material jet left the invariant Gamma lattice",
        ),
    )


def _build_delay_ledger(jets: JetFields) -> PolarizationDelayLedger:
    selected_mode = _chain_mode(2)
    derivatives = (
        _normalized_coordinate(jets[0], selected_mode, TRANSVERSE_POLARIZATION),
        _normalized_coordinate(jets[1], selected_mode, TRANSVERSE_POLARIZATION),
        _normalized_coordinate(jets[2], selected_mode, TRANSVERSE_POLARIZATION),
        _normalized_coordinate(jets[3], selected_mode, TRANSVERSE_POLARIZATION),
    )
    second_value = jets[2][selected_mode]
    second_scalar = second_value[0][0]
    third_scalar = derivatives[3][1]
    return PolarizationDelayLedger(
        low_mode=LOW_MODE,
        double_low_mode=DOUBLE_LOW_MODE,
        selected_chain_index=2,
        selected_chain_mode=selected_mode,
        launch_low_coordinate=_normalized_coordinate(jets[0], LOW_MODE, TARGET_POLARIZATION)[0],
        launch_double_low_a_coordinate=_normalized_coordinate(
            jets[0], DOUBLE_LOW_MODE, TARGET_POLARIZATION
        )[0],
        launch_double_low_value=jets[0][DOUBLE_LOW_MODE],
        first_jet_low_value=jets[1][LOW_MODE],
        first_jet_double_low_value=jets[1][DOUBLE_LOW_MODE],
        launch_selected_chain_value=jets[0].get(selected_mode, ZERO_VECTOR),
        first_jet_selected_chain_value=jets[1].get(selected_mode, ZERO_VECTOR),
        second_jet_selected_chain_value=second_value,
        second_jet_scalar=second_scalar,
        second_jet_scalar_digest=_rational_digest(second_scalar),
        selected_chain_derivatives_through_three=derivatives,
        third_jet_scalar=third_scalar,
        third_jet_scalar_digest=_rational_digest(third_scalar),
        dangerous_chain_coordinate_first_material_order=3,
        bare_cubic_taylor_at_t4=third_scalar * T4**3 / 6,
        bare_cubic_taylor_digest=_rational_digest(third_scalar * T4**3 / 6),
        bare_cubic_taylor_has_remainder_enclosure=False,
    )


def _build_selected_ancestry_ledger(
    launch: ExactGaussianFourierField,
) -> SelectedHomogeneousAncestryLedger:
    nonvertical_modes = tuple(sorted(mode for mode in launch if mode[:2] != (0, 0)))
    unordered_pairs = tuple(
        (left, right)
        for index, left in enumerate(nonvertical_modes)
        for right in nonvertical_modes[index + 1 :]
        if _add_modes(left, right) == TARGET_MODE
    )
    direct_pair = _ordered_pair_sum(
        ANCESTOR_ALPHA,
        launch[ANCESTOR_ALPHA],
        ANCESTOR_BETA,
        launch[ANCESTOR_BETA],
    )
    first_tree = _shear_first_tree(
        ANCESTOR_ALPHA,
        ANCESTOR_VERTICAL_LEAF,
        ANCESTOR_BETA,
        launch,
    )
    second_tree = _shear_first_tree(
        ANCESTOR_BETA,
        ANCESTOR_VERTICAL_LEAF,
        ANCESTOR_ALPHA,
        launch,
    )
    filtered = _vector_add(first_tree, second_tree)
    selected_amplitude = Fraction(1_690, 1_521) * A2
    selected_direction_vector: ExactGaussianFourierVector = (
        (Fraction(ANCESTOR_VECTOR[0]), ZERO),
        (Fraction(ANCESTOR_VECTOR[1]), ZERO),
        (Fraction(ANCESTOR_VECTOR[2]), ZERO),
    )
    selected_leaves = {
        ANCESTOR_ALPHA,
        ANCESTOR_BETA,
        ANCESTOR_VERTICAL_LEAF,
        _negative_mode(ANCESTOR_ALPHA),
        _negative_mode(ANCESTOR_BETA),
        _negative_mode(ANCESTOR_VERTICAL_LEAF),
    }
    return SelectedHomogeneousAncestryLedger(
        amplitude_hierarchy=("(partial_t+Lambda)u^[m]=sum_(j=1)^(m-1)Q(u^[j],u^[m-j])"),
        alpha_mode=ANCESTOR_ALPHA,
        beta_mode=ANCESTOR_BETA,
        vertical_leaf_mode=ANCESTOR_VERTICAL_LEAF,
        selected_chain_mode=_chain_mode(2),
        unique_unordered_nonvertical_target_pair_count=len(unordered_pairs),
        unique_unordered_nonvertical_target_pair=unordered_pairs[0],
        selected_leaves_and_hermitian_reflections_present=_verified(
            selected_leaves <= set(launch),
            "a selected homogeneous-ancestry leaf is absent",
        ),
        every_nonvertical_launch_mode_has_zero_vertical_grade=_verified(
            all(mode[2] == 0 for mode in nonvertical_modes),
            "a nonvertical launch mode acquired nonzero vertical grade",
        ),
        alpha_heat_rate=_mode_squared(ANCESTOR_ALPHA),
        beta_heat_rate=_mode_squared(ANCESTOR_BETA),
        selected_chain_rate=_mode_squared(_chain_mode(2)),
        selected_rate_gap=(
            2 * _mode_squared(ANCESTOR_ALPHA)
            + _mode_squared(ANCESTOR_VERTICAL_LEAF)
            - _mode_squared(_chain_mode(2))
        ),
        selected_source_rate=(
            2 * _mode_squared(ANCESTOR_ALPHA) + _mode_squared(ANCESTOR_VERTICAL_LEAF)
        ),
        source_rate_identity="2H+4=L+delta",
        direct_alpha_beta_ordered_pair_sum=direct_pair,
        first_shear_tree_digest=_vector_digest(first_tree),
        second_shear_tree_digest=_vector_digest(second_tree),
        filtered_second_jet_value=filtered,
        filtered_second_jet_scalar=filtered[0][0],
        selected_direction=ANCESTOR_VECTOR,
        chain_mode_dot_selected_direction=_mode_vector_dot(
            _chain_mode(2),
            selected_direction_vector,
        )[0],
        transverse_polarization_dot_selected_direction=_mode_vector_dot(
            TRANSVERSE_POLARIZATION,
            selected_direction_vector,
        )[0],
        selected_source_formula=("(partial_t+L)u_q,sel^[3]=A*t*exp(-(L+delta)*t)*v"),
        selected_duhamel_formula=(
            "u_q,sel^[3]=A*exp(-L*t)*(1-exp(-delta*t)*(1+delta*t))/delta^2*v"
        ),
        selected_residual_formula=(
            "R_0,pq^[4]=i*(1690*A/1521)*exp(-(lambda+8)*t)*(1-exp(-delta*t)*(1+delta*t))/delta^2"
        ),
        selected_residual_amplitude=selected_amplitude,
        selected_residual_amplitude_digest=_rational_digest(selected_amplitude),
        small_time_quadratic_imaginary_coefficient=selected_amplitude / 2,
        exponential_strict_convexity_lemma="exp(y)>1+y for y>0",
        selected_scalar_factor_positive_for_every_positive_time=_verified(
            SELECTED_RATE_GAP > 0 and A2 > 0,
            "the selected Duhamel scalar lost a positivity prerequisite",
        ),
        selected_degree_four_imaginary_residual_positive_for_every_positive_time=_verified(
            selected_amplitude > 0,
            "the selected degree-four imaginary residual lost its sign",
        ),
        selected_degree_four_dual_pairing_negative_for_every_positive_time=_verified(
            selected_amplitude > 0,
            "the selected degree-four dual pairing lost its sign",
        ),
        complete_degree_four_homogeneous_sum_signed=False,
    )


def _build_residual_ledger(jets: JetFields) -> CompleteResidualJetLedger:
    direct: ResidualCoefficients = (
        _direct_residual_coefficient(jets, 0),
        _direct_residual_coefficient(jets, 1),
        _direct_residual_coefficient(jets, 2),
    )
    chain: ResidualCoefficients = (
        _chain_ode_residual_coefficient(jets, 0),
        _chain_ode_residual_coefficient(jets, 1),
        _chain_ode_residual_coefficient(jets, 2),
    )
    selected = _selected_pair_coefficient(jets)
    return CompleteResidualJetLedger(
        residual_definition=("R_d=(b.Q_r_d(u,u))/lambda+i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))"),
        taylor_convention="R0(t)=C1*t+(C2+i*B2)*t^2+O(t^3)",
        direct_convolution_coefficients=direct,
        chain_ode_coefficients=chain,
        coefficient_digests=(
            _gaussian_digest(direct[0]),
            _gaussian_digest(direct[1]),
            _gaussian_digest(direct[2]),
        ),
        linear_real_coefficient=direct[1][0],
        quadratic_real_coefficient=direct[2][0],
        quadratic_imaginary_coefficient=direct[2][1],
        selected_pair_quadratic_coefficient=selected,
        selected_pair_quadratic_scalar=selected[1],
        signed_degree_zero_quadratic_coefficient=-1_690 * direct[2][1],
        direct_and_chain_ode_paths_agree=_verified(
            direct == chain,
            "the direct and chain-ODE R0 paths disagree",
        ),
        complete_quadratic_imaginary_coefficient_is_positive=_verified(
            direct[2][1] > 0,
            "the complete quadratic imaginary coefficient lost its sign",
        ),
        signed_degree_zero_quadratic_coefficient_is_negative=_verified(
            -1_690 * direct[2][1] < 0,
            "the degree-zero dual coefficient lost its sign",
        ),
        selected_pair_is_only_a_strict_subblock=_verified(
            0 < selected[1] < direct[2][1],
            "the selected pair is not a strict subblock of the complete coefficient",
        ),
        selected_pair_owned_without_omitting_other_blocks=True,
        complete_residual_interval_sign_proved=False,
    )


def _build_truth_ledger() -> B152TruthLedger:
    return B152TruthLedger(
        exact_66_mode_core_replayed=True,
        exact_material_jets_through_order_three_replayed=True,
        exact_polarization_delay_replayed=True,
        exact_complete_r0_coefficients_through_order_two_replayed=True,
        selected_pair_subblock_replayed=True,
        selected_degree_three_ancestry_replayed=True,
        resummed_degree_four_pair_channel_proved=True,
        action_gate_proved=False,
        rational_center_tube_proved=False,
        zero_start_tail_energy_envelope_proved=False,
        complete_residual_interval_sign_proved=False,
        signed_finite_residual_integral_proved=False,
        endpoint_target_bound_proved=False,
        b106_entry_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        b95_entry_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )


def _mathematical_digest(ledger: B152ReachableFockJetBoundaryLedger) -> Sha256Digest:
    return _canonical_digest(
        [
            SCHEMA_VERSION,
            OUTCOME,
            ledger.model_dump(mode="json"),
        ]
    )


def build_b152_reachable_fock_jet_boundary_certificate(
    b151_certificate: B151FockResidualObstructionCertificate,
    launch: ExactGaussianFourierField,
) -> B152ReachableFockJetBoundaryCertificate:
    source, validated_launch = _validated_source(b151_certificate, launch)
    support = _core_support(validated_launch)
    replay = _material_jets(validated_launch)
    _, jet1, jet2, jet3, replayed_launch = replay
    jets: JetFields = replayed_launch, jet1, jet2, jet3
    ledger = B152ReachableFockJetBoundaryLedger(
        source=source,
        core=_build_core_ledger(validated_launch, support),
        jets=_build_jet_ledger(replay, support),
        delay=_build_delay_ledger(jets),
        selected_ancestry=_build_selected_ancestry_ledger(validated_launch),
        residual=_build_residual_ledger(jets),
        truth=_build_truth_ledger(),
    )
    return B152ReachableFockJetBoundaryCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=_mathematical_digest(ledger),
    )
