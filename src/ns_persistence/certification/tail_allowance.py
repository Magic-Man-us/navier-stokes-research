from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.first_feedback import (
    DOWNWARD,
    T4,
    TARGET_MODE,
    UPWARD,
    ZERO_VECTOR,
    _add_symbolic,
    _bilinear_value,
    _canonical_digest,
    _mode_squared,
    _negate_mode,
    _row_digest,
    _vector_add,
    _vector_conjugate,
    _vector_rational_scale,
    build_b144_first_feedback_certificate,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_CENTER_DIGEST as B144_CENTER_DIGEST,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_CENTER_ROW_COUNT as B144_CENTER_ROW_COUNT,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_DEFECT_DIGEST as B144_DEFECT_DIGEST,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_DEFECT_ROW_COUNT as B144_DEFECT_ROW_COUNT,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_MATHEMATICAL_DIGEST as B144_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.second_feedback import (
    EXPECTED_MATHEMATICAL_DIGEST as B145_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.second_feedback import (
    B145SecondFeedbackCertificate,
    SecondEndpointLedger,
)
from ns_persistence.types import (
    DirectedDecimalInterval,
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    ExactSymbolicHeatField,
    FourierHeatRate,
    FourierMode,
    PositiveInteger,
    Sha256Digest,
    SymbolicTimeDegree,
)

SCHEMA_VERSION: Literal["b146-tail-allowance-v1"] = "b146-tail-allowance-v1"
SIGN_CONVENTION: Literal["w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"] = (
    "w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"
)

EXPECTED_LAUNCH_SUPPORT_COUNT = 44
EXPECTED_LAUNCH_DIGEST = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_RATE_GROUP_COUNT = 630
EXPECTED_RATE_GROUP_DIGEST = "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"
EXPECTED_D1_MODE_COUNT = 622
EXPECTED_CENTER_WORD_RADIUS = 2
EXPECTED_DEFECT_WORD_RADIUS = 4
TARGET_GAMMA_COORDINATE = (14, 34)
TARGET_ORDERED_GAMMA_WITNESSES = (
    ((-129, 73), (143, -39)),
    ((143, -39), (-129, 73)),
)
EXPECTED_TARGET_WORD_WITNESS_DIGEST = (
    "c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51"
)
TARGET_PHYSICAL_WITNESS = (
    (6_591, 2_197, 0),
    (-6_929, -507, 0),
)

SQRT_DENOMINATOR = 10**12
CENTER_WIENER_CAP = 10_156_910
EXPECTED_CENTER_WIENER_DIGEST = "c531e7845258673b6ad2f6a1454f18c2075afefee728657b9828c01dbe711706"
EXPECTED_CENTER_WIENER_DIGITS = (177, 170)
EXPECTED_MINIMUM_GROUP_MAX_RATE = 48_268_091
PI_UPPER = Fraction(22, 7)
E_LOWER = Fraction(19, 7)
QBAR_SQUARED = Fraction(11_347_910_282_291, 118_750)
QBAR_INTEGER_CEILING = 9_776
LINEAR_TAIL_START: Literal[3] = 3

EXPECTED_DEFECT_DEGREE_COUNTS = ((0, 130_824), (1, 108_392), (2, 7_244))
EXPECTED_MINIMUM_DEFECT_RATE = 15_223_014
EXPECTED_MAXIMUM_DEFECT_RATE = 3_686_196_908
EXPECTED_MINIMUM_KERNEL_MAX_RATE = 15_223_014
EXPECTED_MAXIMUM_KERNEL_MAX_RATE = 7_179_321_452
EXPECTED_GAMMA_D0_DIGEST = "955af804fb37163e43d041f2a699e63c28330ea83e5ebf00d2e6a292fbbd52a9"
EXPECTED_GAMMA_D0_DIGITS = (16_283, 16_274)
GAMMA_D0_CEILING = 5_578_565_277
EXPECTED_POSITIVE_KERNEL_D0_DIGEST = (
    "cf118efd8c1750075a3b2c589a39160f0bc0a5dc9b304a4e2aeb851532830650"
)
EXPECTED_POSITIVE_KERNEL_D0_DIGITS = (34_017, 34_007)
POSITIVE_KERNEL_D0_CEILING = 4_813_321_773

EXPECTED_LAUNCH_L2_SQUARE_DIGEST = (
    "32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96"
)
EXPECTED_D1_MODE_LEDGER_DIGEST = "64777e3393eb5cb7df506bd2d8885a15105371ede2cc901d3a73dd01fc80ddde"
EXPECTED_D1_L2_SQUARE_DIGEST = "07e4e24da6e6dd0b6bd9552b4f7f7e850745192cd44ea1a33f0284130791a067"
LAUNCH_L2_LOWER = 868_276
LAUNCH_L2_UPPER = 868_277
D1_L2_LOWER = 3_206_434
D1_L2_UPPER = 3_206_435
CENTER_L2_TRIANGLE_CAP = 4_074_712
ENERGY_COEFFICIENT_CAP = Fraction(76_745_551_053_475_001, 125_000_000_000)
EXPECTED_ENERGY_COEFFICIENT_CAP_DIGEST = (
    "ecc2534650740e74055c33b2fa9a54e689745b1a84e8bfd09d31bf2c4e3441df"
)
ENERGY_COEFFICIENT_GRID_NUMERATOR = 613_964_408_427_800_008
DYNAMIC_MODE_NORM_UPPER = Fraction(4_308_671_489, 2_500_000)
DYNAMIC_ENERGY_COEFFICIENT_CAP = Fraction(76_692_557, 125)
EXPECTED_DYNAMIC_ENERGY_CAP_DIGEST = (
    "76a6cc5c758826e61917f2fc9b8ec9022dc18fb5581c6d4b3c044ba324a11223"
)
EXPECTED_DYNAMIC_ENERGY_GAP_DIGEST = (
    "c11c6ec7860f37384f145f0858265dcc36303c83219b443808f394ffb8ad323c"
)
DYNAMIC_HERMITIAN_PAIR_CAP = Fraction(11_763_496_598_396_498, 15_625)
EXPECTED_DYNAMIC_HERMITIAN_PAIR_CAP_DIGEST = (
    "0d5dff25427ed41bf2f02266a03d3a27135fa48eb7e1a253133aebf01ef651a3"
)
DYNAMIC_SERIES_TERM_COUNT: Literal[20] = 20
B145_PREFIX_MAGNITUDE: DirectedDecimalInterval = (
    Decimal(
        "1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667"
    ),
    Decimal(
        "1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327"
    ),
)
EXPECTED_B145_PREFIX_MAGNITUDE_DIGEST = (
    "50d30749447704d9a091dac2378f2a8e5e752b98495bb54bd534e9c484c29cf2"
)
AGGREGATE_OMITTED_RESPONSE_ANNULUS: DirectedDecimalInterval = (
    Decimal(
        "531973.86371040524395068684682528631767339233044199579546057011033376901638283775085761667"
    ),
    Decimal(
        "1759054.77571040524395068684682528631767339233044199579546057011033376901638283775085794327"
    ),
)
EXPECTED_ANNULUS_DIGEST = "2e6fb1289e1c66183409cf7c1b9f1b0770bae008eece0b37a25dd0e4b62a5909"
B145_PREFIX_COMPONENT_INTERVAL_DIGEST = (
    "ee9ce305e788b3736314998d6ebea1aa8a3d4a650e697abeae7a66e43a2bb911"
)
B145_PREFIX_IMAGINARY_X: DirectedDecimalInterval = (
    Decimal(
        "-1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614041809"
    ),
    Decimal(
        "-1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614009121"
    ),
)
TRANSVERSALITY_Y_OVER_X = Fraction(1, 5)
DYNAMIC_TRANSVERSE_X_GRID_STEP = Fraction(1, 10**9)
DYNAMIC_TRANSVERSE_X_CAP = Fraction(150_406_478_727_049, 250_000_000)
EXPECTED_DYNAMIC_TRANSVERSE_X_CAP_DIGEST = (
    "af15b33982c7e9f89dc81f2a526544a2f22ff745177301840ba3702e7be9bf2b"
)
SIGNED_OMITTED_IMAGINARY_X_LOWER = Fraction(
    Decimal(
        "519767.38529193104065309696634812655826647425824929164941708672473044362841490628614009121"
    )
)
SIGNED_OMITTED_IMAGINARY_Y_LOWER = Fraction(
    Decimal(
        "103953.477058386208130619393269625311653294851649858329883417344946088725682981257228018242"
    )
)
EXPECTED_SIGNED_TRANSVERSE_PORTAL_DIGEST = (
    "5f90ea32bbc7de80836987990297c05941d1fbe0c444aa90504956fc025bee5e"
)

HORIZONTAL_COERCIVITY = Fraction(2_197, 200)
MINIMUM_HORIZONTAL_CUTOFF = 6_129_027
MINIMUM_VERTICAL_CUTOFF = 20_313_820
FULL_DIAMOND_RADIUS = 612_902
HORIZONTAL_DIAMOND_SITE_COUNT = 751_298_949_013
VERTICAL_GRADE_COUNT = 40_627_641
RECTANGULAR_SCALAR_SITE_COUNT = 30_523_503_984_177_468_333
RECTANGULAR_BINARY64_BYTE_COUNT = 244_188_031_873_419_746_664
REFERENCE_MEMORY_BYTES = 128 * 2**30
REFERENCE_MEMORY_RATIO = Fraction(30_523_503_984_177_468_333, 17_179_869_184)
CORRECTION_L2_TRIANGLE_CAP = 4_942_989
TARGET_MODE_NORM_LOWER = 1_723
RAW_NONLINEAR_COEFFICIENT_CAP = Fraction(24_433_140_254_121, 1_723)
CONSERVATIVE_SUFFICIENT_RADIUS = Fraction(2_221_327, 50)
EXACT_MODE_SUFFICIENT_RADIUS = Fraction(2_221_629, 50)

EXPECTED_MATHEMATICAL_DIGEST = "31a928d3d6efb0b06c40fa5feffd98d513833f90012336261e753dc0d6372476"

type RateGroupKey = tuple[FourierMode, FourierHeatRate]
type RateGroups = dict[RateGroupKey, ExactGaussianFourierVector]
type HorizontalCoordinate = tuple[int, int]
type WordSet = frozenset[HorizontalCoordinate]
type OrderedGammaWitness = tuple[HorizontalCoordinate, HorizontalCoordinate]
type D0Formula = Literal["gamma_integral", "positive_kernel"]
NonnegativeInteger = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Exact nonnegative count or index"),
]


class TailAllowanceError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class SourceReplayLedger(_FrozenCertificateModel):
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    rate_group_count: PositiveInteger
    rate_group_digest: Sha256Digest
    d1_mode_count: PositiveInteger
    center_row_count: PositiveInteger
    center_digest: Sha256Digest
    defect_row_count: PositiveInteger
    defect_digest: Sha256Digest
    center_maximum_word_radius: NonnegativeInteger
    defect_maximum_word_radius: NonnegativeInteger
    target_gamma_coordinate: HorizontalCoordinate
    target_shortest_word_radius: Literal[2]
    target_ordered_gamma_witnesses: tuple[OrderedGammaWitness, ...]
    target_unordered_witness_count: Literal[1]
    target_word_witness_digest: Sha256Digest
    target_unique_unordered_physical_witness: tuple[FourierMode, FourierMode]
    b144_mathematical_digest: Sha256Digest
    b145_mathematical_digest: Sha256Digest
    b144_predecessor_reconstructed: Literal[True]
    b145_predecessor_reconstructed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_sources(self: Self) -> Self:
        observed = (
            self.launch_support_count,
            self.launch_digest,
            self.rate_group_count,
            self.rate_group_digest,
            self.d1_mode_count,
            self.center_row_count,
            self.center_digest,
            self.defect_row_count,
            self.defect_digest,
            self.center_maximum_word_radius,
            self.defect_maximum_word_radius,
            self.target_gamma_coordinate,
            self.target_shortest_word_radius,
            self.target_ordered_gamma_witnesses,
            self.target_unordered_witness_count,
            self.target_word_witness_digest,
            self.target_unique_unordered_physical_witness,
            self.b144_mathematical_digest,
            self.b145_mathematical_digest,
        )
        expected = (
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            EXPECTED_RATE_GROUP_COUNT,
            EXPECTED_RATE_GROUP_DIGEST,
            EXPECTED_D1_MODE_COUNT,
            B144_CENTER_ROW_COUNT,
            B144_CENTER_DIGEST,
            B144_DEFECT_ROW_COUNT,
            B144_DEFECT_DIGEST,
            EXPECTED_CENTER_WORD_RADIUS,
            EXPECTED_DEFECT_WORD_RADIUS,
            TARGET_GAMMA_COORDINATE,
            EXPECTED_CENTER_WORD_RADIUS,
            TARGET_ORDERED_GAMMA_WITNESSES,
            1,
            EXPECTED_TARGET_WORD_WITNESS_DIGEST,
            TARGET_PHYSICAL_WITNESS,
            B144_MATHEMATICAL_DIGEST,
            B145_MATHEMATICAL_DIGEST,
        )
        if observed != expected:
            raise ValueError("the exact B146 source replay drifted")
        if any(
            (
                left[0] + right[0],
                left[1] + right[1],
            )
            != self.target_gamma_coordinate
            for left, right in self.target_ordered_gamma_witnesses
        ):
            raise ValueError("an ordered Gamma witness does not sum to the target")
        normalized_witnesses = {
            tuple(sorted(witness)) for witness in self.target_ordered_gamma_witnesses
        }
        if len(normalized_witnesses) != self.target_unordered_witness_count:
            raise ValueError("the target unordered Gamma witness is not unique")
        witness_payload = [
            [list(left), list(right)] for left, right in self.target_ordered_gamma_witnesses
        ]
        if _canonical_digest(witness_payload) != self.target_word_witness_digest:
            raise ValueError("the target Gamma witness digest did not reconstruct")
        if (
            tuple(
                _physical_mode_from_gamma(coordinate)
                for coordinate in next(iter(normalized_witnesses))
            )
            != self.target_unique_unordered_physical_witness
        ):
            raise ValueError("the target physical witness detached from its Gamma pair")
        if (
            tuple(
                sum(mode[index] for mode in self.target_unique_unordered_physical_witness)
                for index in range(3)
            )
            != TARGET_MODE
        ):
            raise ValueError("the target physical witness does not sum to the target mode")
        return self


class HalfKernelNormalizationLedger(_FrozenCertificateModel):
    horizon: ExactRational
    center_wiener_fraction_digest: Sha256Digest
    center_wiener_numerator_digits: PositiveInteger
    center_wiener_denominator_digits: PositiveInteger
    center_wiener_integer_ceiling: PositiveInteger
    minimum_group_max_rate: PositiveInteger
    every_group_max_rate_exceeds_inverse_horizon: Literal[True]
    linearization_factor: Literal[2]
    heat_half_kernel: Literal["(2*e*t)^(-1/2)"]
    ordered_simplex_denominator: Literal["Gamma(n/2+1)"]
    pi_upper: ExactRational
    e_lower: ExactRational
    qbar_squared: ExactRational
    qbar_integer_ceiling: PositiveInteger
    zero_power_is_equality: Literal[True]
    strict_q_power_comparison_minimum_power: Literal[1]
    omitted_linear_tail_start: Literal[3]

    @model_validator(mode="after")
    def reconstructs_half_kernel_normalization(self: Self) -> Self:
        if (
            self.horizon,
            self.center_wiener_fraction_digest,
            self.center_wiener_numerator_digits,
            self.center_wiener_denominator_digits,
            self.center_wiener_integer_ceiling,
            self.minimum_group_max_rate,
            self.pi_upper,
            self.e_lower,
            self.qbar_squared,
            self.qbar_integer_ceiling,
        ) != (
            T4,
            EXPECTED_CENTER_WIENER_DIGEST,
            *EXPECTED_CENTER_WIENER_DIGITS,
            CENTER_WIENER_CAP,
            EXPECTED_MINIMUM_GROUP_MAX_RATE,
            PI_UPPER,
            E_LOWER,
            QBAR_SQUARED,
            QBAR_INTEGER_CEILING,
        ):
            raise ValueError("the rational half-kernel normalization drifted")
        expected_qbar_squared = Fraction(44, 19) * CENTER_WIENER_CAP**2 * T4
        if self.qbar_squared != expected_qbar_squared:
            raise ValueError("the factor-two qbar normalization was not reconstructed")
        if not self.qbar_squared < self.qbar_integer_ceiling**2:
            raise ValueError("the strict qbar integer ceiling failed")
        return self


class RawD0BoundLedger(_FrozenCertificateModel):
    formula: D0Formula
    fraction_digest: Sha256Digest
    numerator_digits: PositiveInteger
    denominator_digits: PositiveInteger
    strict_integer_ceiling: PositiveInteger
    ceiling_is_minimal: Literal[True]

    @model_validator(mode="after")
    def reconstructs_frozen_raw_bound(self: Self) -> Self:
        expected = {
            "gamma_integral": (
                EXPECTED_GAMMA_D0_DIGEST,
                *EXPECTED_GAMMA_D0_DIGITS,
                GAMMA_D0_CEILING,
            ),
            "positive_kernel": (
                EXPECTED_POSITIVE_KERNEL_D0_DIGEST,
                *EXPECTED_POSITIVE_KERNEL_D0_DIGITS,
                POSITIVE_KERNEL_D0_CEILING,
            ),
        }[self.formula]
        observed = (
            self.fraction_digest,
            self.numerator_digits,
            self.denominator_digits,
            self.strict_integer_ceiling,
        )
        if observed != expected:
            raise ValueError(f"the {self.formula} raw D0 ledger drifted to {observed!r}")
        return self


class LinearTailLedger(_FrozenCertificateModel):
    source_row_count: PositiveInteger
    degree_counts: tuple[tuple[SymbolicTimeDegree, PositiveInteger], ...]
    minimum_forcing_rate: PositiveInteger
    maximum_forcing_rate: PositiveInteger
    minimum_kernel_max_rate: PositiveInteger
    maximum_kernel_max_rate: PositiveInteger
    every_source_rate_is_positive: Literal[True]
    positive_kernel_uses_minimum_time_or_rate_bound: Literal[True]
    every_positive_kernel_rate_branch_is_selected: Literal[True]
    gamma_integral_bound: RawD0BoundLedger
    positive_kernel_bound: RawD0BoundLedger
    selected_d0_ceiling: PositiveInteger
    selected_bound: Literal["positive_kernel"]
    omitted_tail_start: Literal[3]
    upper_prefactor: PositiveInteger
    exponential_power: PositiveInteger
    upper_expression: Literal["2*4813321773*exp(9776^2)"]
    linear_volterra_series_converges_in_operator_norm: Literal[True]
    complete_omitted_linear_tail_is_finite: Literal[True]

    @model_validator(mode="after")
    def reconstructs_complete_linear_tail(self: Self) -> Self:
        observed = (
            self.source_row_count,
            self.degree_counts,
            self.minimum_forcing_rate,
            self.maximum_forcing_rate,
            self.minimum_kernel_max_rate,
            self.maximum_kernel_max_rate,
            self.selected_d0_ceiling,
            self.omitted_tail_start,
            self.upper_prefactor,
            self.exponential_power,
        )
        expected = (
            B144_DEFECT_ROW_COUNT,
            EXPECTED_DEFECT_DEGREE_COUNTS,
            EXPECTED_MINIMUM_DEFECT_RATE,
            EXPECTED_MAXIMUM_DEFECT_RATE,
            EXPECTED_MINIMUM_KERNEL_MAX_RATE,
            EXPECTED_MAXIMUM_KERNEL_MAX_RATE,
            POSITIVE_KERNEL_D0_CEILING,
            LINEAR_TAIL_START,
            2 * POSITIVE_KERNEL_D0_CEILING,
            QBAR_INTEGER_CEILING**2,
        )
        if observed != expected:
            raise ValueError(f"the complete B146 linear-tail ledger drifted to {observed!r}")
        if not (
            self.positive_kernel_bound.strict_integer_ceiling
            < self.gamma_integral_bound.strict_integer_ceiling
        ):
            raise ValueError("the selected positive-kernel D0 bound is not sharper")
        return self


class EnergyAnnulusLedger(_FrozenCertificateModel):
    launch_l2_square_digest: Sha256Digest
    launch_l2_strict_lower: PositiveInteger
    launch_l2_strict_upper: PositiveInteger
    d1_mode_count: PositiveInteger
    d1_per_mode_ledger_digest: Sha256Digest
    d1_l2_square_digest: Sha256Digest
    d1_l2_strict_lower: PositiveInteger
    d1_l2_strict_upper: PositiveInteger
    center_l2_triangle_cap: PositiveInteger
    target_mode: FourierMode
    target_rate: PositiveInteger
    initial_target_coefficient_is_zero: Literal[True]
    reconstructed_center_has_target_mode: Literal[False]
    launch_is_mean_zero: Literal[True]
    launch_is_hermitian: Literal[True]
    both_target_signs_absent_from_launch: Literal[True]
    both_target_signs_absent_from_center: Literal[True]
    minimum_nonzero_lattice_rate: Literal[1]
    hermitian_energy_coefficient_cap: ExactRational
    hermitian_energy_coefficient_cap_digest: Sha256Digest
    square_root_grid_denominator: PositiveInteger
    square_root_grid_numerator: PositiveInteger
    upper_grid_point_squares_above_launch_pair_energy: Literal[True]
    predecessor_grid_point_squares_below_launch_pair_energy: Literal[True]
    dynamic_mode_norm_upper: ExactRational
    dynamic_mode_norm_upper_is_minimal_on_grid: Literal[True]
    terminal_ramp_fits_inside_horizon: Literal[True]
    dynamic_energy_coefficient_cap: ExactRational
    dynamic_energy_coefficient_cap_digest: Sha256Digest
    dynamic_hermitian_pair_cap: ExactRational
    dynamic_hermitian_pair_cap_digest: Sha256Digest
    dynamic_series_term_count: Literal[20]
    dynamic_weighted_energy_gap_digest: Sha256Digest
    dynamic_weighted_energy_gap_is_positive: Literal[True]
    dynamic_gap_function_is_strictly_increasing: Literal[True]
    dynamic_cap_is_strictly_sharper_than_static_cap: Literal[True]
    fixed_mode_forcing_bound: Literal["|Q_k|<=sqrt(lambda)*(S-r^2)"]
    backward_integral_series: Literal["sum(n=1..20,R^(2n+1)/((2n+1)*Kplus*S^n))"]
    b145_prefix_magnitude: DirectedDecimalInterval
    b145_prefix_magnitude_digest: Sha256Digest
    aggregate_omitted_response_annulus: DirectedDecimalInterval
    aggregate_omitted_response_annulus_digest: Sha256Digest
    global_leray_hopf_weak_solution_exists: Literal[True]
    energy_inequality_controls_every_such_solution: Literal[True]
    reality_supplies_the_opposite_target_coefficient: Literal[True]
    fixed_mode_quadratic_forcing_is_time_integrable: Literal[True]
    coefficientwise_weak_to_duhamel_lemma_applies: Literal[True]
    finite_center_substitutions_are_legitimate: Literal[True]
    omitted_response_identity: Literal["h2=L^3w+(I+L+L^2)N(w)"]
    annulus_applies_to_every_energy_inequality_solution: Literal[True]

    @model_validator(mode="after")
    def reconstructs_energy_annulus(self: Self) -> Self:
        observed = (
            self.launch_l2_square_digest,
            self.launch_l2_strict_lower,
            self.launch_l2_strict_upper,
            self.d1_mode_count,
            self.d1_per_mode_ledger_digest,
            self.d1_l2_square_digest,
            self.d1_l2_strict_lower,
            self.d1_l2_strict_upper,
            self.center_l2_triangle_cap,
            self.target_mode,
            self.target_rate,
            self.hermitian_energy_coefficient_cap,
            self.hermitian_energy_coefficient_cap_digest,
            self.square_root_grid_denominator,
            self.square_root_grid_numerator,
            self.dynamic_mode_norm_upper,
            self.dynamic_energy_coefficient_cap,
            self.dynamic_energy_coefficient_cap_digest,
            self.dynamic_hermitian_pair_cap,
            self.dynamic_hermitian_pair_cap_digest,
            self.dynamic_weighted_energy_gap_digest,
            self.b145_prefix_magnitude,
            self.b145_prefix_magnitude_digest,
            self.aggregate_omitted_response_annulus,
            self.aggregate_omitted_response_annulus_digest,
        )
        expected = (
            EXPECTED_LAUNCH_L2_SQUARE_DIGEST,
            LAUNCH_L2_LOWER,
            LAUNCH_L2_UPPER,
            EXPECTED_D1_MODE_COUNT,
            EXPECTED_D1_MODE_LEDGER_DIGEST,
            EXPECTED_D1_L2_SQUARE_DIGEST,
            D1_L2_LOWER,
            D1_L2_UPPER,
            CENTER_L2_TRIANGLE_CAP,
            TARGET_MODE,
            _mode_squared(TARGET_MODE),
            ENERGY_COEFFICIENT_CAP,
            EXPECTED_ENERGY_COEFFICIENT_CAP_DIGEST,
            SQRT_DENOMINATOR,
            ENERGY_COEFFICIENT_GRID_NUMERATOR,
            DYNAMIC_MODE_NORM_UPPER,
            DYNAMIC_ENERGY_COEFFICIENT_CAP,
            EXPECTED_DYNAMIC_ENERGY_CAP_DIGEST,
            DYNAMIC_HERMITIAN_PAIR_CAP,
            EXPECTED_DYNAMIC_HERMITIAN_PAIR_CAP_DIGEST,
            EXPECTED_DYNAMIC_ENERGY_GAP_DIGEST,
            B145_PREFIX_MAGNITUDE,
            EXPECTED_B145_PREFIX_MAGNITUDE_DIGEST,
            AGGREGATE_OMITTED_RESPONSE_ANNULUS,
            EXPECTED_ANNULUS_DIGEST,
        )
        if observed != expected:
            raise ValueError("the exact Hermitian energy annulus drifted")
        cap_decimal = Decimal("613540.456")
        expected_annulus = (
            DOWNWARD.subtract(self.b145_prefix_magnitude[0], cap_decimal),
            UPWARD.add(self.b145_prefix_magnitude[1], cap_decimal),
        )
        if self.aggregate_omitted_response_annulus != expected_annulus:
            raise ValueError("the aggregate omitted-response annulus did not reconstruct")
        if self.dynamic_hermitian_pair_cap != 2 * self.dynamic_energy_coefficient_cap**2:
            raise ValueError("the dynamic Hermitian-pair energy cap drifted")
        if not self.dynamic_energy_coefficient_cap < self.hermitian_energy_coefficient_cap:
            raise ValueError("the dynamic energy cap is not sharper than the static fallback")
        if not (
            2
            * self.hermitian_energy_coefficient_cap
            / (TARGET_MODE_NORM_LOWER * self.launch_l2_strict_lower**2)
            < T4
        ):
            raise ValueError("the static-cap terminal ramp does not fit inside T4")
        return self


class SignedTransversePortalLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    b145_prefix_component_interval_digest: Sha256Digest
    b145_prefix_imaginary_x: DirectedDecimalInterval
    transversality_y_over_x: ExactRational
    dynamic_vector_cap: ExactRational
    transverse_x_grid_step: ExactRational
    dynamic_transverse_x_cap: ExactRational
    dynamic_transverse_x_cap_digest: Sha256Digest
    cap_is_minimal_strict_grid_point: Literal[True]
    omitted_imaginary_x_strict_lower: ExactRational
    omitted_imaginary_y_strict_lower: ExactRational
    signed_halfspace_digest: Sha256Digest
    signed_halfspaces_apply_to_every_leray_hopf_solution: Literal[True]
    radial_annulus_is_energy_support_optimal: Literal[True]
    b106_endpoint_box_follows: Literal[False]

    @model_validator(mode="after")
    def reconstructs_signed_transverse_portal(self: Self) -> Self:
        observed = (
            self.target_mode,
            self.b145_prefix_component_interval_digest,
            self.b145_prefix_imaginary_x,
            self.transversality_y_over_x,
            self.dynamic_vector_cap,
            self.transverse_x_grid_step,
            self.dynamic_transverse_x_cap,
            self.dynamic_transverse_x_cap_digest,
            self.omitted_imaginary_x_strict_lower,
            self.omitted_imaginary_y_strict_lower,
            self.signed_halfspace_digest,
        )
        expected = (
            TARGET_MODE,
            B145_PREFIX_COMPONENT_INTERVAL_DIGEST,
            B145_PREFIX_IMAGINARY_X,
            TRANSVERSALITY_Y_OVER_X,
            DYNAMIC_ENERGY_COEFFICIENT_CAP,
            DYNAMIC_TRANSVERSE_X_GRID_STEP,
            DYNAMIC_TRANSVERSE_X_CAP,
            EXPECTED_DYNAMIC_TRANSVERSE_X_CAP_DIGEST,
            SIGNED_OMITTED_IMAGINARY_X_LOWER,
            SIGNED_OMITTED_IMAGINARY_Y_LOWER,
            EXPECTED_SIGNED_TRANSVERSE_PORTAL_DIGEST,
        )
        if observed != expected:
            raise ValueError("the signed transverse portal drifted")

        x_coefficient, y_coefficient, _ = self.target_mode
        if x_coefficient + y_coefficient * self.transversality_y_over_x != 0:
            raise ValueError("the target-mode transverse ratio drifted")
        predecessor = self.dynamic_transverse_x_cap - self.transverse_x_grid_step
        if not (
            26 * self.dynamic_transverse_x_cap**2 > 25 * self.dynamic_vector_cap**2
            and 26 * predecessor**2 <= 25 * self.dynamic_vector_cap**2
        ):
            raise ValueError("the minimal strict transverse grid cap failed")
        expected_x_lower = -Fraction(self.b145_prefix_imaginary_x[1]) - (
            self.dynamic_transverse_x_cap
        )
        if self.omitted_imaginary_x_strict_lower != expected_x_lower:
            raise ValueError("the signed omitted x halfspace did not reconstruct")
        if (
            self.omitted_imaginary_y_strict_lower
            != self.transversality_y_over_x * self.omitted_imaginary_x_strict_lower
        ):
            raise ValueError("the signed omitted y halfspace did not reconstruct")
        signed_payload = [
            list(self.target_mode),
            self.b145_prefix_component_interval_digest,
            [str(endpoint) for endpoint in self.b145_prefix_imaginary_x],
            _fraction_text(self.transversality_y_over_x),
            _fraction_text(self.dynamic_vector_cap),
            _fraction_text(self.transverse_x_grid_step),
            _fraction_text(self.dynamic_transverse_x_cap),
            _fraction_text(self.omitted_imaginary_x_strict_lower),
            _fraction_text(self.omitted_imaginary_y_strict_lower),
        ]
        if self.signed_halfspace_digest != _canonical_digest(signed_payload):
            raise ValueError("the signed transverse payload digest did not reconstruct")
        return self


class MaterializationAndNonlinearLedger(_FrozenCertificateModel):
    center_wiener_ceiling: PositiveInteger
    diagonal_tail_numerator_factor: Literal[2]
    horizontal_coercivity: ExactRational
    minimum_horizontal_cutoff: PositiveInteger
    minimum_vertical_cutoff: PositiveInteger
    horizontal_cutoff_predecessor_fails_strict_gate: Literal[True]
    vertical_cutoff_predecessor_fails_strict_gate: Literal[True]
    full_horizontal_diamond_radius: PositiveInteger
    horizontal_diamond_site_count: PositiveInteger
    vertical_grade_count: PositiveInteger
    rectangular_scalar_site_count: PositiveInteger
    binary64_byte_count: PositiveInteger
    reference_memory_bytes: PositiveInteger
    byte_to_reference_memory_ratio: ExactRational
    target_mode_norm_integer_lower: PositiveInteger
    correction_l2_triangle_cap: PositiveInteger
    raw_nonlinear_coefficient_cap: ExactRational
    conservative_sufficient_radius: ExactRational
    exact_mode_sufficient_radius: ExactRational
    radius_conditions_are_sufficient_not_necessary: Literal[True]
    nonlinear_response_bound_promoted: Literal[False]

    @model_validator(mode="after")
    def reconstructs_resource_and_nonlinear_boundaries(self: Self) -> Self:
        observed = (
            self.center_wiener_ceiling,
            self.horizontal_coercivity,
            self.minimum_horizontal_cutoff,
            self.minimum_vertical_cutoff,
            self.full_horizontal_diamond_radius,
            self.horizontal_diamond_site_count,
            self.vertical_grade_count,
            self.rectangular_scalar_site_count,
            self.binary64_byte_count,
            self.reference_memory_bytes,
            self.byte_to_reference_memory_ratio,
            self.target_mode_norm_integer_lower,
            self.correction_l2_triangle_cap,
            self.raw_nonlinear_coefficient_cap,
            self.conservative_sufficient_radius,
            self.exact_mode_sufficient_radius,
        )
        expected = (
            CENTER_WIENER_CAP,
            HORIZONTAL_COERCIVITY,
            MINIMUM_HORIZONTAL_CUTOFF,
            MINIMUM_VERTICAL_CUTOFF,
            FULL_DIAMOND_RADIUS,
            HORIZONTAL_DIAMOND_SITE_COUNT,
            VERTICAL_GRADE_COUNT,
            RECTANGULAR_SCALAR_SITE_COUNT,
            RECTANGULAR_BINARY64_BYTE_COUNT,
            REFERENCE_MEMORY_BYTES,
            REFERENCE_MEMORY_RATIO,
            TARGET_MODE_NORM_LOWER,
            CORRECTION_L2_TRIANGLE_CAP,
            RAW_NONLINEAR_COEFFICIENT_CAP,
            CONSERVATIVE_SUFFICIENT_RADIUS,
            EXACT_MODE_SUFFICIENT_RADIUS,
        )
        if observed != expected:
            raise ValueError("the B146 resource or nonlinear boundary drifted")
        threshold_squared = (2 * self.center_wiener_ceiling) ** 2
        if not (
            self.horizontal_coercivity * (self.minimum_horizontal_cutoff + 1) ** 2
            > threshold_squared
            >= self.horizontal_coercivity * self.minimum_horizontal_cutoff**2
        ):
            raise ValueError("the minimum horizontal cutoff was not reconstructed")
        if not (
            self.minimum_vertical_cutoff + 1
            > 2 * self.center_wiener_ceiling
            >= self.minimum_vertical_cutoff
        ):
            raise ValueError("the minimum vertical cutoff was not reconstructed")
        if self.raw_nonlinear_coefficient_cap != Fraction(
            self.correction_l2_triangle_cap**2,
            self.target_mode_norm_integer_lower,
        ):
            raise ValueError("the raw coefficient energy bound drifted")
        cancellation_margin = Fraction(B145_PREFIX_MAGNITUDE[0]) - Fraction(213, 100)
        if not (
            self.conservative_sufficient_radius**2 / self.target_mode_norm_integer_lower
            < cancellation_margin
        ):
            raise ValueError("the conservative sufficient-radius gate failed")
        if not (
            self.exact_mode_sufficient_radius**4 / _mode_squared(TARGET_MODE)
            < cancellation_margin**2
        ):
            raise ValueError("the exact-mode sufficient-radius gate failed")
        return self


class TailAllowanceTruthBoundary(_FrozenCertificateModel):
    complete_linear_volterra_series_converges: Literal[True]
    omitted_linear_tail_is_finite: Literal[True]
    aggregate_energy_annulus_proved_for_every_leray_hopf_solution: Literal[True]
    signed_aggregate_halfspace_proved_for_every_leray_hopf_solution: Literal[True]
    signed_aggregate_response_direction_determined: Literal[False]
    b106_endpoint_box_proved: Literal[False]
    strong_solution_through_t4_proved: Literal[False]
    mild_solution_uniqueness_through_t4_proved: Literal[False]
    b106_path_membership_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_smoothness_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B146TailAllowanceLedger(_FrozenCertificateModel):
    sign_convention: Literal["w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"]
    horizon: ExactRational
    sources: SourceReplayLedger
    half_kernel: HalfKernelNormalizationLedger
    linear_tail: LinearTailLedger
    energy_annulus: EnergyAnnulusLedger
    signed_transverse_portal: SignedTransversePortalLedger
    materialization_and_nonlinear: MaterializationAndNonlinearLedger
    truth_boundary: TailAllowanceTruthBoundary

    @model_validator(mode="after")
    def reconstructs_cross_ledger_scope(self: Self) -> Self:
        if self.sign_convention != SIGN_CONVENTION or self.horizon != T4:
            raise ValueError("the B146 equation or horizon drifted")
        if self.half_kernel.omitted_linear_tail_start != self.linear_tail.omitted_tail_start:
            raise ValueError("the half-kernel and linear-tail indices disagree")
        if (
            self.half_kernel.center_wiener_integer_ceiling
            != self.materialization_and_nonlinear.center_wiener_ceiling
        ):
            raise ValueError("the resource split detached from the center Wiener cap")
        if not (
            self.truth_boundary.complete_linear_volterra_series_converges
            and self.truth_boundary.omitted_linear_tail_is_finite
            and self.truth_boundary.aggregate_energy_annulus_proved_for_every_leray_hopf_solution
            and self.truth_boundary.signed_aggregate_halfspace_proved_for_every_leray_hopf_solution
        ):
            raise ValueError("a positive B146 conclusion was lost")
        if (
            self.signed_transverse_portal.dynamic_vector_cap
            != self.energy_annulus.dynamic_energy_coefficient_cap
        ):
            raise ValueError("the signed portal detached from the dynamic energy cap")
        return self


class B146TailAllowanceCertificate(_FrozenCertificateModel):
    schema_version: Literal["b146-tail-allowance-v1"]
    ledger: B146TailAllowanceLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != observed:
            raise ValueError("the B146 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B146 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


def _fraction_text(value: ExactRational) -> str:
    return f"{value.numerator}/{value.denominator}"


def _fraction_digest(value: ExactRational) -> Sha256Digest:
    return hashlib.sha256(_fraction_text(value).encode()).hexdigest()


def _fraction_digits(value: ExactRational) -> tuple[PositiveInteger, PositiveInteger]:
    return len(str(value.numerator)), len(str(value.denominator))


def _field_digest(field: ExactGaussianFourierField) -> Sha256Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _vector_payload(value: ExactGaussianFourierVector) -> list[object]:
    return [
        [
            [component[0].numerator, component[0].denominator],
            [component[1].numerator, component[1].denominator],
        ]
        for component in value
    ]


def _rate_group_digest(groups: RateGroups) -> Sha256Digest:
    rows: list[object] = []
    for (mode, rate), value in sorted(groups.items()):
        rows.append([list(mode), rate, _vector_payload(value)])
    return _canonical_digest(rows)


def _active_rate_groups(launch: ExactGaussianFourierField) -> RateGroups:
    groups: defaultdict[RateGroupKey, ExactGaussianFourierVector] = defaultdict(lambda: ZERO_VECTOR)
    for left_mode, left_value in launch.items():
        for right_mode, right_value in launch.items():
            result = _bilinear_value(left_mode, left_value, right_mode, right_value)
            if result == ZERO_VECTOR:
                continue
            key = (
                (
                    left_mode[0] + right_mode[0],
                    left_mode[1] + right_mode[1],
                    left_mode[2] + right_mode[2],
                ),
                _mode_squared(left_mode) + _mode_squared(right_mode),
            )
            groups[key] = _vector_add(groups[key], result)
    return {key: value for key, value in groups.items() if value != ZERO_VECTOR}


def _symbolic_center(
    launch: ExactGaussianFourierField,
    groups: RateGroups,
) -> tuple[ExactSymbolicHeatField, ExactSymbolicHeatField, ExactSymbolicHeatField]:
    heat: ExactSymbolicHeatField = {}
    d1: ExactSymbolicHeatField = {}
    for mode, value in launch.items():
        _add_symbolic(heat, (mode, _mode_squared(mode), 0), value)
    for (mode, input_rate), value in groups.items():
        output_rate = _mode_squared(mode)
        if output_rate == input_rate:
            _add_symbolic(d1, (mode, output_rate, 1), value)
            continue
        factor = Fraction(1, output_rate - input_rate)
        _add_symbolic(d1, (mode, input_rate, 0), _vector_rational_scale(value, factor))
        _add_symbolic(d1, (mode, output_rate, 0), _vector_rational_scale(value, -factor))
    return heat, d1, _field_add(heat, d1)


def _field_add(
    left: ExactSymbolicHeatField,
    right: ExactSymbolicHeatField,
) -> ExactSymbolicHeatField:
    result = dict(left)
    for key, value in right.items():
        _add_symbolic(result, key, value)
    return result


def _upward_sqrt(value: ExactRational) -> ExactRational:
    if value < 0:
        raise TailAllowanceError("a rational square-root input is negative")
    scaled = (value.numerator * SQRT_DENOMINATOR**2 + value.denominator - 1) // value.denominator
    numerator = math.isqrt(scaled)
    if numerator * numerator < scaled:
        numerator += 1
    result = Fraction(numerator, SQRT_DENOMINATOR)
    if result * result < value:
        raise TailAllowanceError("a rational square-root enclosure rounded downward")
    return result


def _magnitude_ceiling(value: ExactGaussianFourierVector) -> ExactRational:
    square = sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        Fraction(),
    )
    return _upward_sqrt(square)


def _center_wiener_bound(
    launch: ExactGaussianFourierField,
    groups: RateGroups,
) -> ExactRational:
    launch_sum = sum((_magnitude_ceiling(value) for value in launch.values()), Fraction())
    group_sum = sum(
        (
            _magnitude_ceiling(value) / max(_mode_squared(mode), rate)
            for (mode, rate), value in groups.items()
        ),
        Fraction(),
    )
    return launch_sum + group_sum


def _gamma_coordinate(mode: FourierMode) -> tuple[int, int, int]:
    x_value, y_value, z_value = mode
    numerator_a = -46 * x_value + 9 * y_value
    numerator_b = 9 * x_value + 46 * y_value
    if numerator_a % 2_197 or numerator_b % 2_197:
        raise TailAllowanceError("an exact source mode escaped the B56 Gamma lattice")
    return numerator_a // 2_197, numerator_b // 2_197, z_value


def _physical_mode_from_gamma(coordinate: HorizontalCoordinate) -> FourierMode:
    a_value, b_value = coordinate
    return -46 * a_value + 9 * b_value, 9 * a_value + 46 * b_value, 0


def _word_sets(launch: ExactGaussianFourierField) -> tuple[WordSet, ...]:
    generators = frozenset(
        (a_value, b_value)
        for mode in launch
        for a_value, b_value, z_value in (_gamma_coordinate(mode),)
        if z_value == 0
    )
    if len(generators) != 40:
        raise TailAllowanceError("the reconstructed B56 horizontal generator set drifted")
    exact_sets: list[WordSet] = [frozenset({(0, 0)}), generators]
    for _ in range(2, EXPECTED_DEFECT_WORD_RADIUS + 1):
        exact_sets.append(
            frozenset(
                (left[0] + right[0], left[1] + right[1])
                for left in exact_sets[-1]
                for right in generators
            )
        )
    return tuple(exact_sets)


def _maximum_word_radius(
    modes: frozenset[FourierMode],
    word_sets: tuple[WordSet, ...],
) -> NonnegativeInteger:
    minimum_depth = {
        coordinate: depth
        for depth, coordinates in reversed(tuple(enumerate(word_sets)))
        for coordinate in coordinates
    }
    radii: list[int] = []
    for mode in modes:
        a_value, b_value, _ = _gamma_coordinate(mode)
        radius = minimum_depth.get((a_value, b_value))
        if radius is None:
            raise TailAllowanceError("an exact source lies outside the reconstructed word radius")
        radii.append(radius)
    return max(radii, default=0)


def _balanced_fraction_sum(values: list[ExactRational]) -> ExactRational:
    if not values:
        return Fraction()
    active = values
    while len(active) > 1:
        paired = [active[index] + active[index + 1] for index in range(0, len(active) - 1, 2)]
        if len(active) % 2:
            paired.append(active[-1])
        active = paired
    return active[0]


def _raw_source_bounds(
    defect: ExactSymbolicHeatField,
) -> tuple[
    ExactRational,
    ExactRational,
    Counter[SymbolicTimeDegree],
    int,
    int,
    int,
    int,
]:
    gamma_terms: list[ExactRational] = []
    positive_kernel_terms: list[ExactRational] = []
    degree_counts: Counter[SymbolicTimeDegree] = Counter()
    forcing_rates: list[int] = []
    kernel_max_rates: list[int] = []
    for (mode, forcing_rate, degree), value in sorted(defect.items()):
        if forcing_rate <= 0:
            raise TailAllowanceError("the direct D0 replay requires positive source rates")
        magnitude = _magnitude_ceiling(value)
        maximum_rate = max(_mode_squared(mode), forcing_rate)
        kernel_bound = min(T4, Fraction(1, maximum_rate))
        gamma_terms.append(magnitude * math.factorial(degree) / forcing_rate ** (degree + 1))
        positive_kernel_terms.append(magnitude * T4**degree * kernel_bound)
        degree_counts[degree] += 1
        forcing_rates.append(forcing_rate)
        kernel_max_rates.append(maximum_rate)
    return (
        _balanced_fraction_sum(gamma_terms),
        _balanced_fraction_sum(positive_kernel_terms),
        degree_counts,
        min(forcing_rates),
        max(forcing_rates),
        min(kernel_max_rates),
        max(kernel_max_rates),
    )


def _raw_d0_ledger(
    formula: D0Formula,
    value: ExactRational,
    ceiling: PositiveInteger,
) -> RawD0BoundLedger:
    if not ceiling - 1 <= value < ceiling:
        raise TailAllowanceError(f"the {formula} strict integer ceiling is not minimal")
    numerator_digits, denominator_digits = _fraction_digits(value)
    return RawD0BoundLedger(
        formula=formula,
        fraction_digest=_fraction_digest(value),
        numerator_digits=numerator_digits,
        denominator_digits=denominator_digits,
        strict_integer_ceiling=ceiling,
        ceiling_is_minimal=True,
    )


def _coefficient_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        Fraction(),
    )


def _energy_annulus_ledger(
    launch: ExactGaussianFourierField,
    groups: RateGroups,
    center: ExactSymbolicHeatField,
    b145_prefix: SecondEndpointLedger,
) -> EnergyAnnulusLedger:
    launch_square = sum((_coefficient_square(value) for value in launch.values()), Fraction())
    if not LAUNCH_L2_LOWER**2 < launch_square < LAUNCH_L2_UPPER**2:
        raise TailAllowanceError("the exact launch L2 bracket drifted")

    d1_mode_caps: defaultdict[FourierMode, ExactRational] = defaultdict(Fraction)
    for (mode, input_rate), value in groups.items():
        d1_mode_caps[mode] += _magnitude_ceiling(value) / max(
            _mode_squared(mode),
            input_rate,
        )
    d1_payload = [
        [list(mode), value.numerator, value.denominator]
        for mode, value in sorted(d1_mode_caps.items())
    ]
    d1_square = sum((value * value for value in d1_mode_caps.values()), Fraction())
    if not D1_L2_LOWER**2 < d1_square < D1_L2_UPPER**2:
        raise TailAllowanceError("the exact D1 L2 bracket drifted")

    cap = _upward_sqrt(launch_square / 2)
    predecessor = Fraction(ENERGY_COEFFICIENT_GRID_NUMERATOR - 1, SQRT_DENOMINATOR)
    if cap != ENERGY_COEFFICIENT_CAP:
        raise TailAllowanceError("the Hermitian-pair coefficient cap drifted")
    if not predecessor * predecessor < launch_square / 2 <= cap * cap:
        raise TailAllowanceError("the rational Hermitian square-root bracket failed")
    negative_target_mode = _negate_mode(TARGET_MODE)
    if (0, 0, 0) in launch:
        raise TailAllowanceError("the exact launch acquired a mean mode")
    if not all(
        launch.get(_negate_mode(mode)) == _vector_conjugate(value) for mode, value in launch.items()
    ):
        raise TailAllowanceError("the exact launch lost Hermitian symmetry")
    if TARGET_MODE in launch or negative_target_mode in launch:
        raise TailAllowanceError("the exact launch acquired a critical target sign")
    if any(mode in (TARGET_MODE, negative_target_mode) for mode, _, _ in center):
        raise TailAllowanceError("the reconstructed center acquired a critical target sign")

    mode_norm_predecessor = DYNAMIC_MODE_NORM_UPPER - Fraction(1, 2_500_000)
    target_rate = _mode_squared(TARGET_MODE)
    if not mode_norm_predecessor**2 < target_rate < DYNAMIC_MODE_NORM_UPPER**2:
        raise TailAllowanceError("the dynamic mode-norm grid bracket failed")
    if not (2 * ENERGY_COEFFICIENT_CAP / (TARGET_MODE_NORM_LOWER * launch_square) < T4):
        raise TailAllowanceError("the static-cap terminal ramp does not fit inside T4")
    dynamic_integral_lower = sum(
        (
            DYNAMIC_ENERGY_COEFFICIENT_CAP ** (2 * index + 1)
            / ((2 * index + 1) * DYNAMIC_MODE_NORM_UPPER * launch_square**index)
            for index in range(1, DYNAMIC_SERIES_TERM_COUNT + 1)
        ),
        Fraction(),
    )
    dynamic_gap = (
        2 * (1 + 2 * T4) * DYNAMIC_ENERGY_COEFFICIENT_CAP**2
        + 4 * (target_rate - 1) * dynamic_integral_lower
        - launch_square
    )
    if dynamic_gap <= 0:
        raise TailAllowanceError("the weighted-energy dynamic-cap sign is not positive")

    b145_prefix_digest = _canonical_digest(
        [[str(lower), str(upper)] for lower, upper in (b145_prefix.magnitude,)]
    )
    annulus_digest = _canonical_digest(
        [[str(lower), str(upper)] for lower, upper in (AGGREGATE_OMITTED_RESPONSE_ANNULUS,)]
    )
    return EnergyAnnulusLedger(
        launch_l2_square_digest=_fraction_digest(launch_square),
        launch_l2_strict_lower=LAUNCH_L2_LOWER,
        launch_l2_strict_upper=LAUNCH_L2_UPPER,
        d1_mode_count=len(d1_mode_caps),
        d1_per_mode_ledger_digest=hashlib.sha256(
            json.dumps(d1_payload, separators=(",", ":"), sort_keys=False).encode()
        ).hexdigest(),
        d1_l2_square_digest=_fraction_digest(d1_square),
        d1_l2_strict_lower=D1_L2_LOWER,
        d1_l2_strict_upper=D1_L2_UPPER,
        center_l2_triangle_cap=CENTER_L2_TRIANGLE_CAP,
        target_mode=TARGET_MODE,
        target_rate=_mode_squared(TARGET_MODE),
        initial_target_coefficient_is_zero=True,
        reconstructed_center_has_target_mode=False,
        launch_is_mean_zero=True,
        launch_is_hermitian=True,
        both_target_signs_absent_from_launch=True,
        both_target_signs_absent_from_center=True,
        minimum_nonzero_lattice_rate=1,
        hermitian_energy_coefficient_cap=cap,
        hermitian_energy_coefficient_cap_digest=_fraction_digest(cap),
        square_root_grid_denominator=SQRT_DENOMINATOR,
        square_root_grid_numerator=ENERGY_COEFFICIENT_GRID_NUMERATOR,
        upper_grid_point_squares_above_launch_pair_energy=True,
        predecessor_grid_point_squares_below_launch_pair_energy=True,
        dynamic_mode_norm_upper=DYNAMIC_MODE_NORM_UPPER,
        dynamic_mode_norm_upper_is_minimal_on_grid=True,
        terminal_ramp_fits_inside_horizon=True,
        dynamic_energy_coefficient_cap=DYNAMIC_ENERGY_COEFFICIENT_CAP,
        dynamic_energy_coefficient_cap_digest=_fraction_digest(DYNAMIC_ENERGY_COEFFICIENT_CAP),
        dynamic_hermitian_pair_cap=2 * DYNAMIC_ENERGY_COEFFICIENT_CAP**2,
        dynamic_hermitian_pair_cap_digest=_fraction_digest(2 * DYNAMIC_ENERGY_COEFFICIENT_CAP**2),
        dynamic_series_term_count=DYNAMIC_SERIES_TERM_COUNT,
        dynamic_weighted_energy_gap_digest=_fraction_digest(dynamic_gap),
        dynamic_weighted_energy_gap_is_positive=True,
        dynamic_gap_function_is_strictly_increasing=True,
        dynamic_cap_is_strictly_sharper_than_static_cap=True,
        fixed_mode_forcing_bound="|Q_k|<=sqrt(lambda)*(S-r^2)",
        backward_integral_series="sum(n=1..20,R^(2n+1)/((2n+1)*Kplus*S^n))",
        b145_prefix_magnitude=b145_prefix.magnitude,
        b145_prefix_magnitude_digest=b145_prefix_digest,
        aggregate_omitted_response_annulus=AGGREGATE_OMITTED_RESPONSE_ANNULUS,
        aggregate_omitted_response_annulus_digest=annulus_digest,
        global_leray_hopf_weak_solution_exists=True,
        energy_inequality_controls_every_such_solution=True,
        reality_supplies_the_opposite_target_coefficient=True,
        fixed_mode_quadratic_forcing_is_time_integrable=True,
        coefficientwise_weak_to_duhamel_lemma_applies=True,
        finite_center_substitutions_are_legitimate=True,
        omitted_response_identity="h2=L^3w+(I+L+L^2)N(w)",
        annulus_applies_to_every_energy_inequality_solution=True,
    )


def _signed_transverse_portal_ledger(
    b145_prefix: SecondEndpointLedger,
) -> SignedTransversePortalLedger:
    prefix_imaginary_x = b145_prefix.component_intervals[1]
    signed_payload = [
        list(TARGET_MODE),
        b145_prefix.component_interval_digest,
        [str(endpoint) for endpoint in prefix_imaginary_x],
        _fraction_text(TRANSVERSALITY_Y_OVER_X),
        _fraction_text(DYNAMIC_ENERGY_COEFFICIENT_CAP),
        _fraction_text(DYNAMIC_TRANSVERSE_X_GRID_STEP),
        _fraction_text(DYNAMIC_TRANSVERSE_X_CAP),
        _fraction_text(SIGNED_OMITTED_IMAGINARY_X_LOWER),
        _fraction_text(SIGNED_OMITTED_IMAGINARY_Y_LOWER),
    ]
    return SignedTransversePortalLedger(
        target_mode=TARGET_MODE,
        b145_prefix_component_interval_digest=b145_prefix.component_interval_digest,
        b145_prefix_imaginary_x=prefix_imaginary_x,
        transversality_y_over_x=TRANSVERSALITY_Y_OVER_X,
        dynamic_vector_cap=DYNAMIC_ENERGY_COEFFICIENT_CAP,
        transverse_x_grid_step=DYNAMIC_TRANSVERSE_X_GRID_STEP,
        dynamic_transverse_x_cap=DYNAMIC_TRANSVERSE_X_CAP,
        dynamic_transverse_x_cap_digest=_fraction_digest(DYNAMIC_TRANSVERSE_X_CAP),
        cap_is_minimal_strict_grid_point=True,
        omitted_imaginary_x_strict_lower=SIGNED_OMITTED_IMAGINARY_X_LOWER,
        omitted_imaginary_y_strict_lower=SIGNED_OMITTED_IMAGINARY_Y_LOWER,
        signed_halfspace_digest=_canonical_digest(signed_payload),
        signed_halfspaces_apply_to_every_leray_hopf_solution=True,
        radial_annulus_is_energy_support_optimal=True,
        b106_endpoint_box_follows=False,
    )


def _materialization_and_nonlinear_ledger() -> MaterializationAndNonlinearLedger:
    horizontal_sites = 1 + 2 * FULL_DIAMOND_RADIUS * (FULL_DIAMOND_RADIUS + 1)
    vertical_grades = 2 * MINIMUM_VERTICAL_CUTOFF + 1
    scalar_sites = horizontal_sites * vertical_grades
    binary64_bytes = 8 * scalar_sites
    return MaterializationAndNonlinearLedger(
        center_wiener_ceiling=CENTER_WIENER_CAP,
        diagonal_tail_numerator_factor=2,
        horizontal_coercivity=HORIZONTAL_COERCIVITY,
        minimum_horizontal_cutoff=MINIMUM_HORIZONTAL_CUTOFF,
        minimum_vertical_cutoff=MINIMUM_VERTICAL_CUTOFF,
        horizontal_cutoff_predecessor_fails_strict_gate=True,
        vertical_cutoff_predecessor_fails_strict_gate=True,
        full_horizontal_diamond_radius=MINIMUM_HORIZONTAL_CUTOFF // 10,
        horizontal_diamond_site_count=horizontal_sites,
        vertical_grade_count=vertical_grades,
        rectangular_scalar_site_count=scalar_sites,
        binary64_byte_count=binary64_bytes,
        reference_memory_bytes=REFERENCE_MEMORY_BYTES,
        byte_to_reference_memory_ratio=Fraction(binary64_bytes, REFERENCE_MEMORY_BYTES),
        target_mode_norm_integer_lower=TARGET_MODE_NORM_LOWER,
        correction_l2_triangle_cap=CORRECTION_L2_TRIANGLE_CAP,
        raw_nonlinear_coefficient_cap=Fraction(
            CORRECTION_L2_TRIANGLE_CAP**2,
            TARGET_MODE_NORM_LOWER,
        ),
        conservative_sufficient_radius=CONSERVATIVE_SUFFICIENT_RADIUS,
        exact_mode_sufficient_radius=EXACT_MODE_SUFFICIENT_RADIUS,
        radius_conditions_are_sufficient_not_necessary=True,
        nonlinear_response_bound_promoted=False,
    )


def _validate_frozen_input_digests(
    launch: ExactGaussianFourierField,
    defect: ExactSymbolicHeatField,
) -> None:
    if len(launch) != EXPECTED_LAUNCH_SUPPORT_COUNT or _field_digest(launch) != (
        EXPECTED_LAUNCH_DIGEST
    ):
        raise TailAllowanceError("the exact B56 launch input drifted")
    if len(defect) != B144_DEFECT_ROW_COUNT or _row_digest(defect) != B144_DEFECT_DIGEST:
        raise TailAllowanceError("the complete exact B116 defect input drifted")


def build_b146_tail_allowance_certificate(
    launch: ExactGaussianFourierField,
    defect: ExactSymbolicHeatField,
    b145_certificate: B145SecondFeedbackCertificate,
) -> B146TailAllowanceCertificate:
    _validate_frozen_input_digests(launch, defect)
    validated_b145 = B145SecondFeedbackCertificate.model_validate_json(
        b145_certificate.model_dump_json(),
        strict=True,
    )
    if validated_b145.mathematical_digest != B145_MATHEMATICAL_DIGEST:
        raise TailAllowanceError("the public B145 predecessor replay drifted")
    b145_prefix = validated_b145.ledger.depth_two_prefix
    groups = _active_rate_groups(launch)
    if len(groups) != EXPECTED_RATE_GROUP_COUNT or _rate_group_digest(groups) != (
        EXPECTED_RATE_GROUP_DIGEST
    ):
        raise TailAllowanceError("the exact 630 B96 rate groups drifted")
    _, _, center = _symbolic_center(launch, groups)
    if len(center) != B144_CENTER_ROW_COUNT or _row_digest(center) != B144_CENTER_DIGEST:
        raise TailAllowanceError("the reconstructed exact B96 center drifted")

    word_sets = _word_sets(launch)
    center_word_radius = _maximum_word_radius(
        frozenset(mode for mode, _, _ in center),
        word_sets,
    )
    defect_word_radius = _maximum_word_radius(
        frozenset(mode for mode, _, _ in defect),
        word_sets,
    )
    if (center_word_radius, defect_word_radius) != (
        EXPECTED_CENTER_WORD_RADIUS,
        EXPECTED_DEFECT_WORD_RADIUS,
    ):
        raise TailAllowanceError("the reconstructed center or source word radius drifted")
    target_a, target_b, _ = _gamma_coordinate(TARGET_MODE)
    target_coordinate = (target_a, target_b)
    target_word_radius = _maximum_word_radius(frozenset({TARGET_MODE}), word_sets)
    if target_word_radius != EXPECTED_CENTER_WORD_RADIUS:
        raise TailAllowanceError("the target shortest word radius drifted")
    generators = sorted(word_sets[1])
    ordered_witnesses: tuple[OrderedGammaWitness, ...] = tuple(
        (left, right)
        for left in generators
        for right in generators
        if (left[0] + right[0], left[1] + right[1]) == target_coordinate
    )
    normalized_witnesses = sorted({tuple(sorted(witness)) for witness in ordered_witnesses})
    if len(normalized_witnesses) != 1:
        raise TailAllowanceError("the target unordered Gamma witness is not unique")
    normalized_witness = normalized_witnesses[0]
    physical_witness = (
        _physical_mode_from_gamma(normalized_witness[0]),
        _physical_mode_from_gamma(normalized_witness[1]),
    )
    witness_payload = [[list(left), list(right)] for left, right in ordered_witnesses]

    center_wiener_bound = _center_wiener_bound(launch, groups)
    if not CENTER_WIENER_CAP - 1 <= center_wiener_bound < CENTER_WIENER_CAP:
        raise TailAllowanceError("the exact center Wiener ceiling is not minimal")
    minimum_group_max_rate = min(max(_mode_squared(mode), rate) for mode, rate in groups)
    if minimum_group_max_rate <= 1 / T4:
        raise TailAllowanceError("a center rate group did not select the rate kernel branch")

    (
        gamma_d0,
        positive_kernel_d0,
        degree_counts,
        minimum_defect_rate,
        maximum_defect_rate,
        minimum_kernel_max_rate,
        maximum_kernel_max_rate,
    ) = _raw_source_bounds(defect)
    if minimum_kernel_max_rate <= 1 / T4:
        raise TailAllowanceError("a defect row did not select the positive rate-kernel branch")
    gamma_ledger = _raw_d0_ledger("gamma_integral", gamma_d0, GAMMA_D0_CEILING)
    positive_kernel_ledger = _raw_d0_ledger(
        "positive_kernel",
        positive_kernel_d0,
        POSITIVE_KERNEL_D0_CEILING,
    )

    predecessor = build_b144_first_feedback_certificate(center, defect)
    if predecessor.mathematical_digest != B144_MATHEMATICAL_DIGEST:
        raise TailAllowanceError("the public B144 predecessor replay drifted")

    center_wiener_numerator_digits, center_wiener_denominator_digits = _fraction_digits(
        center_wiener_bound
    )
    ledger = B146TailAllowanceLedger(
        sign_convention=SIGN_CONVENTION,
        horizon=T4,
        sources=SourceReplayLedger(
            launch_support_count=len(launch),
            launch_digest=_field_digest(launch),
            rate_group_count=len(groups),
            rate_group_digest=_rate_group_digest(groups),
            d1_mode_count=len({mode for mode, _ in groups}),
            center_row_count=len(center),
            center_digest=_row_digest(center),
            defect_row_count=len(defect),
            defect_digest=_row_digest(defect),
            center_maximum_word_radius=center_word_radius,
            defect_maximum_word_radius=defect_word_radius,
            target_gamma_coordinate=target_coordinate,
            target_shortest_word_radius=2,
            target_ordered_gamma_witnesses=ordered_witnesses,
            target_unordered_witness_count=1,
            target_word_witness_digest=_canonical_digest(witness_payload),
            target_unique_unordered_physical_witness=physical_witness,
            b144_mathematical_digest=predecessor.mathematical_digest,
            b145_mathematical_digest=validated_b145.mathematical_digest,
            b144_predecessor_reconstructed=True,
            b145_predecessor_reconstructed=True,
        ),
        half_kernel=HalfKernelNormalizationLedger(
            horizon=T4,
            center_wiener_fraction_digest=_fraction_digest(center_wiener_bound),
            center_wiener_numerator_digits=center_wiener_numerator_digits,
            center_wiener_denominator_digits=center_wiener_denominator_digits,
            center_wiener_integer_ceiling=CENTER_WIENER_CAP,
            minimum_group_max_rate=minimum_group_max_rate,
            every_group_max_rate_exceeds_inverse_horizon=True,
            linearization_factor=2,
            heat_half_kernel="(2*e*t)^(-1/2)",
            ordered_simplex_denominator="Gamma(n/2+1)",
            pi_upper=PI_UPPER,
            e_lower=E_LOWER,
            qbar_squared=Fraction(44, 19) * CENTER_WIENER_CAP**2 * T4,
            qbar_integer_ceiling=QBAR_INTEGER_CEILING,
            zero_power_is_equality=True,
            strict_q_power_comparison_minimum_power=1,
            omitted_linear_tail_start=LINEAR_TAIL_START,
        ),
        linear_tail=LinearTailLedger(
            source_row_count=len(defect),
            degree_counts=tuple(sorted(degree_counts.items())),
            minimum_forcing_rate=minimum_defect_rate,
            maximum_forcing_rate=maximum_defect_rate,
            minimum_kernel_max_rate=minimum_kernel_max_rate,
            maximum_kernel_max_rate=maximum_kernel_max_rate,
            every_source_rate_is_positive=True,
            positive_kernel_uses_minimum_time_or_rate_bound=True,
            every_positive_kernel_rate_branch_is_selected=True,
            gamma_integral_bound=gamma_ledger,
            positive_kernel_bound=positive_kernel_ledger,
            selected_d0_ceiling=POSITIVE_KERNEL_D0_CEILING,
            selected_bound="positive_kernel",
            omitted_tail_start=LINEAR_TAIL_START,
            upper_prefactor=2 * POSITIVE_KERNEL_D0_CEILING,
            exponential_power=QBAR_INTEGER_CEILING**2,
            upper_expression="2*4813321773*exp(9776^2)",
            linear_volterra_series_converges_in_operator_norm=True,
            complete_omitted_linear_tail_is_finite=True,
        ),
        energy_annulus=_energy_annulus_ledger(launch, groups, center, b145_prefix),
        signed_transverse_portal=_signed_transverse_portal_ledger(b145_prefix),
        materialization_and_nonlinear=_materialization_and_nonlinear_ledger(),
        truth_boundary=TailAllowanceTruthBoundary(
            complete_linear_volterra_series_converges=True,
            omitted_linear_tail_is_finite=True,
            aggregate_energy_annulus_proved_for_every_leray_hopf_solution=True,
            signed_aggregate_halfspace_proved_for_every_leray_hopf_solution=True,
            signed_aggregate_response_direction_determined=False,
            b106_endpoint_box_proved=False,
            strong_solution_through_t4_proved=False,
            mild_solution_uniqueness_through_t4_proved=False,
            b106_path_membership_through_t4_proved=False,
            b95_entry_proved=False,
            continuation_proved=False,
            global_smoothness_proved=False,
            arbitrary_data_regularity_proved=False,
            clay_solution_proved=False,
        ),
    )
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B146TailAllowanceCertificate(
        schema_version=SCHEMA_VERSION,
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
