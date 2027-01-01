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
from ns_persistence.certification.fock_residual_obstruction import (
    _field_inside_invariant_gamma,
)
from ns_persistence.certification.reachable_fock_jet_boundary import (
    EXPECTED_MATHEMATICAL_DIGEST as B152_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.reachable_fock_jet_boundary import (
    B152ReachableFockJetBoundaryCertificate,
    MaterialJetReplay,
    _chain_mode,
    _core_support,
    _field_is_hermitian,
    _field_is_mean_zero,
    _field_is_transverse,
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

SCHEMA_VERSION: Literal["b153-jet-closed-heat-corrector-boundary-v1"] = (
    "b153-jet-closed-heat-corrector-boundary-v1"
)
OUTCOME: Literal["exact_jet_closed_heat_corrector_boundary"] = (
    "exact_jet_closed_heat_corrector_boundary"
)
EXPECTED_MATHEMATICAL_DIGEST = "134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e"

CHAIN_DEPTH: PositiveInteger = 5
LAUNCH_ENERGY_CAP: PositiveInteger = 868_277**2
YOUNG_SCALE_MULTIPLIER: PositiveInteger = 3_500

EXPECTED_F66_SUPPORT_DIGEST = "247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4"
EXPECTED_OMITTED_FIELD_DIGEST = "05e9cb8800ba025b2114eae349372d78de54a91122409db9043397ad24495353"
EXPECTED_OMITTED_SUPPORT_DIGEST = "ae19ce7ce435ab8c808cc3a0faab66f0cbf09854064e07e67df861388ecb5e38"
EXPECTED_OMITTED_RATE_DIGEST = "1559bc7d0f7f4143579038366dfac9060bfb49d02c5d04826e18a7a16bf0c9b9"
EXPECTED_GH2_DIGEST = "6f9ab899a63ac8cc72636ea950e82acf9e6bb20514ef5391b09cea9f0c0f667e"
EXPECTED_LH2_DIGEST = "0a406a74e9c1cd458bd711be3f5e305cb23172c6f44a4f3563ad45d3a396857e"
EXPECTED_FROZEN_SOURCE_SCALE_DIGEST = (
    "fee6e0c02ae698859649b2fa5d917e6bae527124caffbf73fcbcdfd7556aaab5"
)
EXPECTED_FROZEN_SCALE_RATIO_DIGEST = (
    "21869e1c1859466605707b801b066f13fc280b8857d59a8d3a4d23d83934f6a4"
)
EXPECTED_FROZEN_SCALE_MARGIN_DIGEST = (
    "a4e841eb9ae84456bfb0d350673b92d055c750513a5de6c46ad02dafa5e7a5fb"
)
EXPECTED_F1_SUPPORT_DIGEST = "81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb"
EXPECTED_F2_SUPPORT_DIGEST = "fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c"
EXPECTED_F3_SUPPORT_DIGEST = "87005d160c7d7cccae3bf5044a30a8614ec0b18281a48bfabf14fd19777a12cd"
EXPECTED_F1_AUGMENTED_DIGEST = "34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce"
EXPECTED_F2_AUGMENTED_DIGEST = "c8588d0dda668553a36e4d79559f228edd79bd42d49781281d5729f863e64264"
EXPECTED_F3_AUGMENTED_DIGEST = "0516c7dbde9b5d0c9d6ec6b322ecfabeb4d1e8cd79ddb78f9f1c9b7617955668"
EXPECTED_S1_FIELD_DIGEST = "073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef"
EXPECTED_S1_SUPPORT_DIGEST = "460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977"
EXPECTED_S1_RATE_DIGEST = "c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97"
EXPECTED_S1_L2_SQUARE_DIGEST = "8e59c336712d892b66d7eec381e9b711d2e45fe5c6ed37dd2e42fa405464a457"
EXPECTED_S1_H_MINUS_ONE_SQUARE_DIGEST = (
    "3713206ca5e83b3d5817ac76a42506d8ce99d39ff74e679feeff9af792126585"
)

type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type JetDepth = Annotated[int, Strict(), Field(ge=0, le=3)]
type DigitCount = Annotated[int, Strict(), Field(gt=0)]
type InvariantFlag = bool
type VerificationMessage = str
type FourierSupportSet = frozenset[FourierMode]
type SupportLabel = Literal["F66", "F1+", "F2+", "F3+"]


class JetClosedHeatCorrectorBoundaryError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B153SourceReplayLedger(_FrozenCertificateModel):
    b152_schema_version: Literal["b152-reachable-fock-jet-boundary-v1"]
    b152_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    predecessor_certificate_strictly_revalidated: Literal[True]
    launch_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_source(self: Self) -> Self:
        if (
            self.b152_schema_version,
            self.b152_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
        ) != (
            "b152-reachable-fock-jet-boundary-v1",
            B152_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
        ):
            raise ValueError("the attached B152 certificate or frozen launch drifted")
        return self


class FrozenLaunchYoungScaleDiagnostic(_FrozenCertificateModel):
    f66_support_count: PositiveInteger
    f66_support_digest: Sha256Digest
    launch_quadratic_support_count: PositiveInteger
    launch_quadratic_rows_inside_f66: PositiveInteger
    omitted_forcing_row_count: PositiveInteger
    omitted_forcing_field_digest: Sha256Digest
    omitted_forcing_support_digest: Sha256Digest
    omitted_rate_ledger_digest: Sha256Digest
    minimum_omitted_heat_rate: FourierHeatRate
    maximum_omitted_heat_rate: FourierHeatRate
    h_minus_one_forcing_square: ExactRational
    h_minus_one_forcing_square_digest: Sha256Digest
    h_minus_one_scale_lower_integer: PositiveInteger
    h_minus_one_scale_upper_integer: PositiveInteger
    l2_forcing_square: ExactRational
    l2_forcing_square_digest: Sha256Digest
    l2_scale_lower_integer: PositiveInteger
    l2_scale_upper_integer: PositiveInteger
    frozen_horizon_source_scale: ExactRational
    frozen_horizon_source_scale_digest: Sha256Digest
    launch_energy_cap: PositiveInteger
    frozen_scale_ratio: ExactRational
    frozen_scale_ratio_digest: Sha256Digest
    scale_multiplier: PositiveInteger
    frozen_scale_margin: ExactRational
    frozen_scale_margin_digest: Sha256Digest
    frozen_scale_strictly_exceeds_multiplier: Literal[True]
    actual_tail_amplitude_onset: Literal["h=t*P_perp*Q(U0,U0)+O(t^2)"]
    actual_tail_energy_onset: Literal["eta=L_H(U0)^2*t^2+O(t^3)"]
    actual_tail_energy_and_first_derivative_vanish_at_launch: Literal[True]
    pointwise_young_comparison_energy_onset: Literal["O(t)"]
    structural_launch_time_order_is_lost: Literal[True]
    truth_effect: Literal["none"]
    time_integral_lower_bound_proved: Literal[False]
    every_f66_young_tube_rejected: Literal[False]
    constructed_directed_envelope_gate_open: Literal[True]

    @model_validator(mode="after")
    def reconstructs_diagnostic(self: Self) -> Self:
        observed = (
            self.f66_support_count,
            self.f66_support_digest,
            self.launch_quadratic_support_count,
            self.launch_quadratic_rows_inside_f66,
            self.omitted_forcing_row_count,
            self.omitted_forcing_field_digest,
            self.omitted_forcing_support_digest,
            self.omitted_rate_ledger_digest,
            self.minimum_omitted_heat_rate,
            self.maximum_omitted_heat_rate,
            self.h_minus_one_forcing_square_digest,
            self.l2_forcing_square_digest,
            self.frozen_horizon_source_scale_digest,
            self.launch_energy_cap,
            self.frozen_scale_ratio_digest,
            self.scale_multiplier,
            self.frozen_scale_margin_digest,
        )
        expected = (
            66,
            EXPECTED_F66_SUPPORT_DIGEST,
            622,
            8,
            614,
            EXPECTED_OMITTED_FIELD_DIGEST,
            EXPECTED_OMITTED_SUPPORT_DIGEST,
            EXPECTED_OMITTED_RATE_DIGEST,
            15_223_013,
            2_431_226_564,
            EXPECTED_GH2_DIGEST,
            EXPECTED_LH2_DIGEST,
            EXPECTED_FROZEN_SOURCE_SCALE_DIGEST,
            LAUNCH_ENERGY_CAP,
            EXPECTED_FROZEN_SCALE_RATIO_DIGEST,
            YOUNG_SCALE_MULTIPLIER,
            EXPECTED_FROZEN_SCALE_MARGIN_DIGEST,
        )
        if observed != expected:
            raise ValueError("the exact frozen-launch forcing census drifted")
        rational_evidence = (
            (
                self.h_minus_one_forcing_square,
                self.h_minus_one_forcing_square_digest,
            ),
            (self.l2_forcing_square, self.l2_forcing_square_digest),
            (
                self.frozen_horizon_source_scale,
                self.frozen_horizon_source_scale_digest,
            ),
            (self.frozen_scale_ratio, self.frozen_scale_ratio_digest),
            (self.frozen_scale_margin, self.frozen_scale_margin_digest),
        )
        if any(_rational_digest(value) != digest for value, digest in rational_evidence):
            raise ValueError("a frozen-launch rational detached from its digest")
        if not (
            self.h_minus_one_scale_lower_integer
            < self.h_minus_one_forcing_square
            < self.h_minus_one_scale_upper_integer
        ):
            raise ValueError("the H^-1 launch-forcing scale enclosure drifted")
        if not (self.l2_scale_lower_integer < self.l2_forcing_square < self.l2_scale_upper_integer):
            raise ValueError("the L2 launch-forcing scale enclosure drifted")
        if (
            self.frozen_horizon_source_scale
            != Fraction(1, 2_500_000) * self.h_minus_one_forcing_square
            or self.frozen_scale_ratio != self.frozen_horizon_source_scale / self.launch_energy_cap
            or self.frozen_scale_margin
            != self.frozen_horizon_source_scale - self.scale_multiplier * self.launch_energy_cap
            or self.frozen_scale_margin <= 0
        ):
            raise ValueError("the frozen-launch scale diagnostic arithmetic drifted")
        return self


class JetClosedSupportLedger(_FrozenCertificateModel):
    chain_support_count: PositiveInteger
    f1_support_count: PositiveInteger
    f1_support_digest: Sha256Digest
    f2_support_count: PositiveInteger
    f2_support_digest: Sha256Digest
    f3_support_count: PositiveInteger
    f3_support_digest: Sha256Digest
    f1_chain_overlap_count: NonnegativeCount
    f1_augmented_support_count: PositiveInteger
    f1_augmented_support_digest: Sha256Digest
    f2_chain_overlap_count: NonnegativeCount
    f2_augmented_support_count: PositiveInteger
    f2_augmented_support_digest: Sha256Digest
    f3_chain_overlap_count: NonnegativeCount
    f3_augmented_support_count: PositiveInteger
    f3_augmented_support_digest: Sha256Digest
    pure_f1_first_tail_row_count: PositiveInteger
    f1_augmented_first_tail_row_count: PositiveInteger
    pure_f2_first_tail_row_count: PositiveInteger
    f2_augmented_first_tail_row_count: PositiveInteger
    f3_first_tail_row_count_replayed: Literal[False]
    all_replayed_jets_are_mean_zero: Literal[True]
    all_replayed_jets_are_hermitian: Literal[True]
    all_replayed_jets_are_transverse: Literal[True]
    all_replayed_jets_are_gamma_supported: Literal[True]

    @model_validator(mode="after")
    def reconstructs_supports(self: Self) -> Self:
        observed = (
            self.chain_support_count,
            self.f1_support_count,
            self.f1_support_digest,
            self.f2_support_count,
            self.f2_support_digest,
            self.f3_support_count,
            self.f3_support_digest,
            self.f1_chain_overlap_count,
            self.f1_augmented_support_count,
            self.f1_augmented_support_digest,
            self.f2_chain_overlap_count,
            self.f2_augmented_support_count,
            self.f2_augmented_support_digest,
            self.f3_chain_overlap_count,
            self.f3_augmented_support_count,
            self.f3_augmented_support_digest,
            self.pure_f1_first_tail_row_count,
            self.f1_augmented_first_tail_row_count,
            self.pure_f2_first_tail_row_count,
            self.f2_augmented_first_tail_row_count,
        )
        expected = (
            22,
            658,
            EXPECTED_F1_SUPPORT_DIGEST,
            7_478,
            EXPECTED_F2_SUPPORT_DIGEST,
            58_142,
            EXPECTED_F3_SUPPORT_DIGEST,
            0,
            680,
            EXPECTED_F1_AUGMENTED_DIGEST,
            10,
            7_490,
            EXPECTED_F2_AUGMENTED_DIGEST,
            18,
            58_146,
            EXPECTED_F3_AUGMENTED_DIGEST,
            6_820,
            6_810,
            50_664,
            50_656,
        )
        if observed != expected:
            raise ValueError("the exact jet-closed support ledger drifted")
        return self


class DelayedOnsetDepthRow(_FrozenCertificateModel):
    retained_jet_depth: JetDepth
    finite_support_label: Literal["F66", "F1+", "F2+", "F3+"]
    omitted_forcing_time_order: JetDepth
    omitted_amplitude_time_order: PositiveInteger
    omitted_energy_time_order: PositiveInteger
    pointwise_young_energy_time_order: PositiveInteger
    young_comparison_loses_one_time_power: Literal[True]

    @model_validator(mode="after")
    def reconstructs_depth(self: Self) -> Self:
        if (
            self.omitted_forcing_time_order != self.retained_jet_depth
            or self.omitted_amplitude_time_order != self.retained_jet_depth + 1
            or self.omitted_energy_time_order != 2 * self.retained_jet_depth + 2
            or self.pointwise_young_energy_time_order != 2 * self.retained_jet_depth + 1
        ):
            raise ValueError("the delayed-onset time powers drifted")
        return self


class DelayedOnsetLedger(_FrozenCertificateModel):
    material_derivative_identity: Literal["partial_t^j Q(u,u)(0)=J_(j+1)+Lambda*J_j"]
    projected_derivatives_vanish_below_depth: Literal["P_m_perp*partial_t^j Q(u,u)(0)=0 for 0<=j<m"]
    first_projected_derivative: Literal["P_m_perp*partial_t^m Q(u,u)(0)=P_m_perp*J_(m+1)"]
    full_solution_forcing_onset: Literal["P_m_perp*Q(u,u)=t^m/m!*P_m_perp*J_(m+1)+O(t^(m+1))"]
    full_solution_tail_onset: Literal["P_m_perp*u=t^(m+1)/(m+1)!*P_m_perp*J_(m+1)+O(t^(m+2))"]
    depth_rows: tuple[
        DelayedOnsetDepthRow,
        DelayedOnsetDepthRow,
        DelayedOnsetDepthRow,
        DelayedOnsetDepthRow,
    ]
    center_definition: Literal["z=P_m*u"]
    full_and_center_forcing_derivatives_agree_through_depth_at_launch: Literal[True]
    qzz_has_same_launch_expansion_through_first_omitted_order: Literal[True]
    qzz_equals_quu_on_positive_time_interval: Literal[False]
    directed_remainder_enclosure_through_t4_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_rows(self: Self) -> Self:
        observed = tuple(
            (row.retained_jet_depth, row.finite_support_label) for row in self.depth_rows
        )
        if observed != ((0, "F66"), (1, "F1+"), (2, "F2+"), (3, "F3+")):
            raise ValueError("the delayed-onset support depths drifted")
        return self


class BvAmplitudeInequalityLedger(_FrozenCertificateModel):
    solution_class: Literal["Leray-Hopf weak solution"]
    representative: Literal["strong-energy-inequality representative"]
    center_definition: Literal["z=P*u"]
    tail_definition: Literal["h=(I-P)*u"]
    tail_energy_definition: Literal["eta=||h||_2^2"]
    tail_amplitude_definition: Literal["r=sqrt(eta)"]
    eta_has_bounded_variation_representative: Literal[True]
    finite_mode_energy_is_absolutely_continuous: Literal[True]
    cp_domain: Literal["real Hermitian transverse h in P_perp with ||h||_2=1"]
    cp_definition: Literal["C_P(z)=sup_h [h,Q(z,h)+Q(h,z)]_R"]
    fp_definition: Literal["F_P(z)=||P_perp*Q(z,z)||_2"]
    measure_tail_energy_inequality: Literal["0.5*Deta+D_H*dt<=C_P(z)*eta*dt+r*F_P(z)*dt"]
    singular_derivative_part_is_nonpositive: Literal[True]
    regularization: Literal["r_epsilon=sqrt(eta+epsilon^2)"]
    bv_chain_rule_applied: Literal[True]
    epsilon_limit_taken_down_to_zero: Literal[True]
    amplitude_measure_inequality: Literal["Dr<=[C_P(z)_+*r+F_P(z)]dt"]
    initial_tail_amplitude_is_zero: Literal[True]
    duhamel_inequality: Literal[
        "r(t)<=integral_0^t exp(integral_s^t C_P(z(tau))_+dtau)*F_P(z(s))ds"
    ]
    locally_bounded_km_condition: Literal["F_P(z(t))<=K_m(t)*t^m with K_m locally bounded"]
    directed_forcing_bound_retains_delayed_onset: Literal[True]
    cp_directed_tube_bound_proved: Literal[False]
    fp_directed_tube_bound_proved: Literal[False]


class HeatCorrectorLedger(_FrozenCertificateModel):
    dynamic_core_label: Literal["F1+"]
    dynamic_core_support_count: PositiveInteger
    dynamic_core_support_digest: Sha256Digest
    omitted_jet_definition: Literal["S1=P_(F1+ perp)*J2"]
    omitted_jet_row_count: PositiveInteger
    omitted_jet_field_digest: Sha256Digest
    omitted_jet_support_digest: Sha256Digest
    omitted_jet_rate_ledger_digest: Sha256Digest
    minimum_omitted_jet_heat_rate: FourierHeatRate
    maximum_omitted_jet_heat_rate: FourierHeatRate
    distinct_omitted_jet_heat_rate_count: PositiveInteger
    omitted_jet_l2_square: ExactRational
    omitted_jet_l2_square_digest: Sha256Digest
    omitted_jet_l2_numerator_digits: DigitCount
    omitted_jet_l2_denominator_digits: DigitCount
    omitted_jet_h_minus_one_square: ExactRational
    omitted_jet_h_minus_one_square_digest: Sha256Digest
    omitted_jet_h_minus_one_numerator_digits: DigitCount
    omitted_jet_h_minus_one_denominator_digits: DigitCount
    corrector_equation: Literal["partial_t Y1+Lambda*Y1=t*S1; Y1(0)=0"]
    modewise_formula: Literal["Y1_k=S1_k*(|k|^2*t-1+exp(-|k|^2*t))/|k|^4"]
    exact_modewise_formula_owned_for_every_omitted_row: Literal[True]
    decomposition: Literal["h=Y1+rho"]
    remainder_equation: Literal[
        "(partial_t+Lambda)rho=P_perp*Q(z,z)-t*S1+P_perp*(Q(z,Y1)+Q(Y1,z)+Q(Y1,Y1)+Q(z,rho)+Q(rho,z)+Q(Y1,rho)+Q(rho,Y1)+Q(rho,rho))"
    ]
    remainder_initial_jet: Literal["rho(0)=rho'(0)=rho''(0)=0"]
    qzz_launch_value_vanishes: Literal[True]
    qzz_first_derivative_equals_s1: Literal[True]
    source_subtraction_delays_launch_remainder_one_order: Literal[True]
    quantitative_feasibility_proved: Literal[False]
    interval_remainder_bound_proved: Literal[False]
    directed_exponential_enclosure_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_corrector(self: Self) -> Self:
        observed = (
            self.dynamic_core_support_count,
            self.dynamic_core_support_digest,
            self.omitted_jet_row_count,
            self.omitted_jet_field_digest,
            self.omitted_jet_support_digest,
            self.omitted_jet_rate_ledger_digest,
            self.minimum_omitted_jet_heat_rate,
            self.maximum_omitted_jet_heat_rate,
            self.distinct_omitted_jet_heat_rate_count,
            self.omitted_jet_l2_square_digest,
            self.omitted_jet_l2_numerator_digits,
            self.omitted_jet_l2_denominator_digits,
            self.omitted_jet_h_minus_one_square_digest,
            self.omitted_jet_h_minus_one_numerator_digits,
            self.omitted_jet_h_minus_one_denominator_digits,
        )
        expected = (
            680,
            EXPECTED_F1_AUGMENTED_DIGEST,
            6_810,
            EXPECTED_S1_FIELD_DIGEST,
            EXPECTED_S1_SUPPORT_DIGEST,
            EXPECTED_S1_RATE_DIGEST,
            248_261,
            5_019_881_364,
            1_803,
            EXPECTED_S1_L2_SQUARE_DIGEST,
            2_765,
            2_717,
            EXPECTED_S1_H_MINUS_ONE_SQUARE_DIGEST,
            6_702,
            6_662,
        )
        if observed != expected:
            raise ValueError("the exact 6810-row heat-corrector ledger drifted")
        if (
            _rational_digest(self.omitted_jet_l2_square) != self.omitted_jet_l2_square_digest
            or len(str(self.omitted_jet_l2_square.numerator))
            != self.omitted_jet_l2_numerator_digits
            or len(str(self.omitted_jet_l2_square.denominator))
            != self.omitted_jet_l2_denominator_digits
            or _rational_digest(self.omitted_jet_h_minus_one_square)
            != self.omitted_jet_h_minus_one_square_digest
            or len(str(self.omitted_jet_h_minus_one_square.numerator))
            != self.omitted_jet_h_minus_one_numerator_digits
            or len(str(self.omitted_jet_h_minus_one_square.denominator))
            != self.omitted_jet_h_minus_one_denominator_digits
        ):
            raise ValueError("a heat-corrector rational detached from its exact metadata")
        return self


class B153TruthLedger(_FrozenCertificateModel):
    exact_f66_omitted_forcing_census_replayed: Literal[True]
    frozen_launch_young_scale_diagnostic_replayed: Literal[True]
    frozen_launch_diagnostic_has_no_tube_truth_effect: Literal[True]
    exact_jet_closed_supports_through_order_three_replayed: Literal[True]
    delayed_onset_identity_proved: Literal[True]
    bv_amplitude_inequality_proved: Literal[True]
    exact_6810_row_heat_corrector_replayed: Literal[True]
    f66_time_resolved_young_tube_rejected: Literal[False]
    constructed_directed_young_envelope_proved: Literal[False]
    directed_center_tube_proved: Literal[False]
    heat_corrector_quantitative_feasibility_proved: Literal[False]
    heat_corrector_remainder_tube_proved: Literal[False]
    complete_interval_residual_budget_proved: Literal[False]
    action_gate_proved: Literal[False]
    endpoint_target_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    lifespan_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B153JetClosedHeatCorrectorBoundaryLedger(_FrozenCertificateModel):
    source: B153SourceReplayLedger
    frozen_launch: FrozenLaunchYoungScaleDiagnostic
    supports: JetClosedSupportLedger
    delayed_onset: DelayedOnsetLedger
    amplitude: BvAmplitudeInequalityLedger
    corrector: HeatCorrectorLedger
    truth: B153TruthLedger

    @model_validator(mode="after")
    def reconstructs_boundary(self: Self) -> Self:
        if (
            self.frozen_launch.f66_support_digest != EXPECTED_F66_SUPPORT_DIGEST
            or self.supports.f1_augmented_support_digest
            != self.corrector.dynamic_core_support_digest
            or self.supports.f1_augmented_first_tail_row_count
            != self.corrector.omitted_jet_row_count
        ):
            raise ValueError("the exact B153 ledgers detached from one another")
        if (
            self.frozen_launch.truth_effect != "none"
            or self.frozen_launch.time_integral_lower_bound_proved
            or self.truth.f66_time_resolved_young_tube_rejected
        ):
            raise ValueError("the frozen point diagnostic was promoted into a tube theorem")
        return self


class B153JetClosedHeatCorrectorBoundaryCertificate(_FrozenCertificateModel):
    schema_version: Literal["b153-jet-closed-heat-corrector-boundary-v1"]
    outcome: Literal["exact_jet_closed_heat_corrector_boundary"]
    ledger: B153JetClosedHeatCorrectorBoundaryLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = _mathematical_digest(self.ledger)
        if self.mathematical_digest != observed:
            raise ValueError("the B153 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B153 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


def _verified(value: InvariantFlag, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise JetClosedHeatCorrectorBoundaryError(message)
    return True


def _support_digest(support: FourierSupportSet) -> Sha256Digest:
    return _canonical_digest([list(mode) for mode in sorted(support)])


def _rational_digest(value: ExactRational) -> Sha256Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _rate_ledger_digest(field: ExactGaussianFourierField) -> Sha256Digest:
    return _canonical_digest([[list(mode), _mode_squared(mode)] for mode in sorted(field)])


def _vector_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        start=Fraction(0),
    )


def _field_square(field: ExactGaussianFourierField) -> ExactRational:
    return sum((_vector_square(value) for value in field.values()), start=Fraction(0))


def _field_h_minus_one_square(field: ExactGaussianFourierField) -> ExactRational:
    return sum(
        (_vector_square(value) / _mode_squared(mode) for mode, value in field.items()),
        start=Fraction(0),
    )


def _chain_support() -> FourierSupportSet:
    positive = {_chain_mode(index) for index in range(-CHAIN_DEPTH, CHAIN_DEPTH + 1)}
    return frozenset(positive | {_negative_mode(mode) for mode in positive})


def _jet_supports(
    replay: MaterialJetReplay,
) -> tuple[
    FourierSupportSet,
    FourierSupportSet,
    FourierSupportSet,
]:
    _, jet1, jet2, jet3, launch = replay
    f1 = frozenset(set(launch) | set(jet1))
    f2 = frozenset(set(f1) | set(jet2))
    f3 = frozenset(set(f2) | set(jet3))
    return f1, f2, f3


def _outside(
    field: ExactGaussianFourierField,
    support: FourierSupportSet,
) -> ExactGaussianFourierField:
    return {mode: value for mode, value in field.items() if mode not in support}


def _validated_source(
    b152_certificate: B152ReachableFockJetBoundaryCertificate,
    launch: ExactGaussianFourierField,
) -> tuple[B153SourceReplayLedger, ExactGaussianFourierField]:
    validated_predecessor = B152ReachableFockJetBoundaryCertificate.model_validate_json(
        b152_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    launch_digest = _field_digest(validated_launch)
    if (
        validated_predecessor.mathematical_digest != B152_MATHEMATICAL_DIGEST
        or len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or launch_digest != EXPECTED_LAUNCH_DIGEST
        or validated_predecessor.ledger.source.launch_support_count != len(validated_launch)
        or validated_predecessor.ledger.source.launch_digest != launch_digest
    ):
        raise JetClosedHeatCorrectorBoundaryError("the supplied B152/B56 source pair drifted")
    source = B153SourceReplayLedger(
        b152_schema_version=validated_predecessor.schema_version,
        b152_mathematical_digest=validated_predecessor.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=launch_digest,
        predecessor_certificate_strictly_revalidated=True,
        launch_strictly_revalidated=True,
    )
    return source, validated_launch


def _build_frozen_launch_diagnostic(
    replay: MaterialJetReplay,
    f66: FourierSupportSet,
) -> FrozenLaunchYoungScaleDiagnostic:
    q0 = replay[0]
    omitted = _outside(q0, f66)
    gh2 = _field_h_minus_one_square(omitted)
    lh2 = _field_square(omitted)
    frozen_scale = Fraction(1, 2_500_000) * gh2
    ratio = frozen_scale / LAUNCH_ENERGY_CAP
    margin = frozen_scale - YOUNG_SCALE_MULTIPLIER * LAUNCH_ENERGY_CAP
    return FrozenLaunchYoungScaleDiagnostic(
        f66_support_count=len(f66),
        f66_support_digest=_support_digest(f66),
        launch_quadratic_support_count=len(q0),
        launch_quadratic_rows_inside_f66=len(q0) - len(omitted),
        omitted_forcing_row_count=len(omitted),
        omitted_forcing_field_digest=_field_digest(omitted),
        omitted_forcing_support_digest=_support_digest(frozenset(omitted)),
        omitted_rate_ledger_digest=_rate_ledger_digest(omitted),
        minimum_omitted_heat_rate=min(_mode_squared(mode) for mode in omitted),
        maximum_omitted_heat_rate=max(_mode_squared(mode) for mode in omitted),
        h_minus_one_forcing_square=gh2,
        h_minus_one_forcing_square_digest=_rational_digest(gh2),
        h_minus_one_scale_lower_integer=6_679_367_744_153_563_000_000,
        h_minus_one_scale_upper_integer=6_679_367_744_153_565_000_000,
        l2_forcing_square=lh2,
        l2_forcing_square_digest=_rational_digest(lh2),
        l2_scale_lower_integer=675_228_896_278_032_300_000_000_000_000,
        l2_scale_upper_integer=675_228_896_278_032_500_000_000_000_000,
        frozen_horizon_source_scale=frozen_scale,
        frozen_horizon_source_scale_digest=_rational_digest(frozen_scale),
        launch_energy_cap=LAUNCH_ENERGY_CAP,
        frozen_scale_ratio=ratio,
        frozen_scale_ratio_digest=_rational_digest(ratio),
        scale_multiplier=YOUNG_SCALE_MULTIPLIER,
        frozen_scale_margin=margin,
        frozen_scale_margin_digest=_rational_digest(margin),
        frozen_scale_strictly_exceeds_multiplier=_verified(
            margin > 0,
            "the frozen launch scale no longer exceeds the diagnostic multiplier",
        ),
        actual_tail_amplitude_onset="h=t*P_perp*Q(U0,U0)+O(t^2)",
        actual_tail_energy_onset="eta=L_H(U0)^2*t^2+O(t^3)",
        actual_tail_energy_and_first_derivative_vanish_at_launch=True,
        pointwise_young_comparison_energy_onset="O(t)",
        structural_launch_time_order_is_lost=True,
        truth_effect="none",
        time_integral_lower_bound_proved=False,
        every_f66_young_tube_rejected=False,
        constructed_directed_envelope_gate_open=True,
    )


def _build_support_ledger(
    replay: MaterialJetReplay,
    supports: tuple[FourierSupportSet, FourierSupportSet, FourierSupportSet],
    chain: FourierSupportSet,
) -> JetClosedSupportLedger:
    _, jet1, jet2, jet3, launch = replay
    f1, f2, f3 = supports
    f1_augmented = frozenset(set(f1) | set(chain))
    f2_augmented = frozenset(set(f2) | set(chain))
    f3_augmented = frozenset(set(f3) | set(chain))
    fields = (launch, jet1, jet2, jet3)
    return JetClosedSupportLedger(
        chain_support_count=len(chain),
        f1_support_count=len(f1),
        f1_support_digest=_support_digest(f1),
        f2_support_count=len(f2),
        f2_support_digest=_support_digest(f2),
        f3_support_count=len(f3),
        f3_support_digest=_support_digest(f3),
        f1_chain_overlap_count=len(set(f1) & set(chain)),
        f1_augmented_support_count=len(f1_augmented),
        f1_augmented_support_digest=_support_digest(f1_augmented),
        f2_chain_overlap_count=len(set(f2) & set(chain)),
        f2_augmented_support_count=len(f2_augmented),
        f2_augmented_support_digest=_support_digest(f2_augmented),
        f3_chain_overlap_count=len(set(f3) & set(chain)),
        f3_augmented_support_count=len(f3_augmented),
        f3_augmented_support_digest=_support_digest(f3_augmented),
        pure_f1_first_tail_row_count=len(_outside(jet2, f1)),
        f1_augmented_first_tail_row_count=len(_outside(jet2, f1_augmented)),
        pure_f2_first_tail_row_count=len(_outside(jet3, f2)),
        f2_augmented_first_tail_row_count=len(_outside(jet3, f2_augmented)),
        f3_first_tail_row_count_replayed=False,
        all_replayed_jets_are_mean_zero=_verified(
            all(_field_is_mean_zero(field) for field in fields),
            "a replayed B153 jet acquired a mean mode",
        ),
        all_replayed_jets_are_hermitian=_verified(
            all(_field_is_hermitian(field) for field in fields),
            "a replayed B153 jet lost Hermitian symmetry",
        ),
        all_replayed_jets_are_transverse=_verified(
            all(_field_is_transverse(field) for field in fields),
            "a replayed B153 jet lost transversality",
        ),
        all_replayed_jets_are_gamma_supported=_verified(
            all(_field_inside_invariant_gamma(field) for field in fields),
            "a replayed B153 jet left the invariant Gamma lattice",
        ),
    )


def _delayed_onset_depth_row(
    depth: JetDepth,
    label: SupportLabel,
) -> DelayedOnsetDepthRow:
    return DelayedOnsetDepthRow(
        retained_jet_depth=depth,
        finite_support_label=label,
        omitted_forcing_time_order=depth,
        omitted_amplitude_time_order=depth + 1,
        omitted_energy_time_order=2 * depth + 2,
        pointwise_young_energy_time_order=2 * depth + 1,
        young_comparison_loses_one_time_power=True,
    )


def _build_delayed_onset_ledger() -> DelayedOnsetLedger:
    rows = (
        _delayed_onset_depth_row(0, "F66"),
        _delayed_onset_depth_row(1, "F1+"),
        _delayed_onset_depth_row(2, "F2+"),
        _delayed_onset_depth_row(3, "F3+"),
    )
    return DelayedOnsetLedger(
        material_derivative_identity="partial_t^j Q(u,u)(0)=J_(j+1)+Lambda*J_j",
        projected_derivatives_vanish_below_depth=("P_m_perp*partial_t^j Q(u,u)(0)=0 for 0<=j<m"),
        first_projected_derivative=("P_m_perp*partial_t^m Q(u,u)(0)=P_m_perp*J_(m+1)"),
        full_solution_forcing_onset=("P_m_perp*Q(u,u)=t^m/m!*P_m_perp*J_(m+1)+O(t^(m+1))"),
        full_solution_tail_onset=("P_m_perp*u=t^(m+1)/(m+1)!*P_m_perp*J_(m+1)+O(t^(m+2))"),
        depth_rows=rows,
        center_definition="z=P_m*u",
        full_and_center_forcing_derivatives_agree_through_depth_at_launch=True,
        qzz_has_same_launch_expansion_through_first_omitted_order=True,
        qzz_equals_quu_on_positive_time_interval=False,
        directed_remainder_enclosure_through_t4_proved=False,
    )


def _build_amplitude_ledger() -> BvAmplitudeInequalityLedger:
    return BvAmplitudeInequalityLedger(
        solution_class="Leray-Hopf weak solution",
        representative="strong-energy-inequality representative",
        center_definition="z=P*u",
        tail_definition="h=(I-P)*u",
        tail_energy_definition="eta=||h||_2^2",
        tail_amplitude_definition="r=sqrt(eta)",
        eta_has_bounded_variation_representative=True,
        finite_mode_energy_is_absolutely_continuous=True,
        cp_domain="real Hermitian transverse h in P_perp with ||h||_2=1",
        cp_definition="C_P(z)=sup_h [h,Q(z,h)+Q(h,z)]_R",
        fp_definition="F_P(z)=||P_perp*Q(z,z)||_2",
        measure_tail_energy_inequality=("0.5*Deta+D_H*dt<=C_P(z)*eta*dt+r*F_P(z)*dt"),
        singular_derivative_part_is_nonpositive=True,
        regularization="r_epsilon=sqrt(eta+epsilon^2)",
        bv_chain_rule_applied=True,
        epsilon_limit_taken_down_to_zero=True,
        amplitude_measure_inequality="Dr<=[C_P(z)_+*r+F_P(z)]dt",
        initial_tail_amplitude_is_zero=True,
        duhamel_inequality=("r(t)<=integral_0^t exp(integral_s^t C_P(z(tau))_+dtau)*F_P(z(s))ds"),
        locally_bounded_km_condition=("F_P(z(t))<=K_m(t)*t^m with K_m locally bounded"),
        directed_forcing_bound_retains_delayed_onset=True,
        cp_directed_tube_bound_proved=False,
        fp_directed_tube_bound_proved=False,
    )


def _build_corrector_ledger(
    jet2: ExactGaussianFourierField,
    f1_augmented: FourierSupportSet,
) -> HeatCorrectorLedger:
    s1 = _outside(jet2, f1_augmented)
    rates = {_mode_squared(mode) for mode in s1}
    l2_square = _field_square(s1)
    h_minus_one_square = _field_h_minus_one_square(s1)
    return HeatCorrectorLedger(
        dynamic_core_label="F1+",
        dynamic_core_support_count=len(f1_augmented),
        dynamic_core_support_digest=_support_digest(f1_augmented),
        omitted_jet_definition="S1=P_(F1+ perp)*J2",
        omitted_jet_row_count=len(s1),
        omitted_jet_field_digest=_field_digest(s1),
        omitted_jet_support_digest=_support_digest(frozenset(s1)),
        omitted_jet_rate_ledger_digest=_rate_ledger_digest(s1),
        minimum_omitted_jet_heat_rate=min(rates),
        maximum_omitted_jet_heat_rate=max(rates),
        distinct_omitted_jet_heat_rate_count=len(rates),
        omitted_jet_l2_square=l2_square,
        omitted_jet_l2_square_digest=_rational_digest(l2_square),
        omitted_jet_l2_numerator_digits=len(str(l2_square.numerator)),
        omitted_jet_l2_denominator_digits=len(str(l2_square.denominator)),
        omitted_jet_h_minus_one_square=h_minus_one_square,
        omitted_jet_h_minus_one_square_digest=_rational_digest(h_minus_one_square),
        omitted_jet_h_minus_one_numerator_digits=len(str(h_minus_one_square.numerator)),
        omitted_jet_h_minus_one_denominator_digits=len(str(h_minus_one_square.denominator)),
        corrector_equation="partial_t Y1+Lambda*Y1=t*S1; Y1(0)=0",
        modewise_formula=("Y1_k=S1_k*(|k|^2*t-1+exp(-|k|^2*t))/|k|^4"),
        exact_modewise_formula_owned_for_every_omitted_row=True,
        decomposition="h=Y1+rho",
        remainder_equation=(
            "(partial_t+Lambda)rho=P_perp*Q(z,z)-t*S1+P_perp*(Q(z,Y1)+Q(Y1,z)+Q(Y1,Y1)+Q(z,rho)+Q(rho,z)+Q(Y1,rho)+Q(rho,Y1)+Q(rho,rho))"
        ),
        remainder_initial_jet="rho(0)=rho'(0)=rho''(0)=0",
        qzz_launch_value_vanishes=True,
        qzz_first_derivative_equals_s1=True,
        source_subtraction_delays_launch_remainder_one_order=True,
        quantitative_feasibility_proved=False,
        interval_remainder_bound_proved=False,
        directed_exponential_enclosure_proved=False,
    )


def _build_truth_ledger() -> B153TruthLedger:
    return B153TruthLedger(
        exact_f66_omitted_forcing_census_replayed=True,
        frozen_launch_young_scale_diagnostic_replayed=True,
        frozen_launch_diagnostic_has_no_tube_truth_effect=True,
        exact_jet_closed_supports_through_order_three_replayed=True,
        delayed_onset_identity_proved=True,
        bv_amplitude_inequality_proved=True,
        exact_6810_row_heat_corrector_replayed=True,
        f66_time_resolved_young_tube_rejected=False,
        constructed_directed_young_envelope_proved=False,
        directed_center_tube_proved=False,
        heat_corrector_quantitative_feasibility_proved=False,
        heat_corrector_remainder_tube_proved=False,
        complete_interval_residual_budget_proved=False,
        action_gate_proved=False,
        endpoint_target_bound_proved=False,
        b106_entry_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        lifespan_through_t4_proved=False,
        b95_entry_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )


def _mathematical_digest(
    ledger: B153JetClosedHeatCorrectorBoundaryLedger,
) -> Sha256Digest:
    return _canonical_digest([SCHEMA_VERSION, OUTCOME, ledger.model_dump(mode="json")])


def build_b153_jet_closed_heat_corrector_boundary_certificate(
    b152_certificate: B152ReachableFockJetBoundaryCertificate,
    launch: ExactGaussianFourierField,
) -> B153JetClosedHeatCorrectorBoundaryCertificate:
    source, validated_launch = _validated_source(b152_certificate, launch)
    replay = _material_jets(validated_launch)
    f66 = _core_support(validated_launch)
    supports = _jet_supports(replay)
    chain = _chain_support()
    f1_augmented = frozenset(set(supports[0]) | set(chain))
    ledger = B153JetClosedHeatCorrectorBoundaryLedger(
        source=source,
        frozen_launch=_build_frozen_launch_diagnostic(replay, f66),
        supports=_build_support_ledger(replay, supports, chain),
        delayed_onset=_build_delayed_onset_ledger(),
        amplitude=_build_amplitude_ledger(),
        corrector=_build_corrector_ledger(replay[2], f1_augmented),
        truth=_build_truth_ledger(),
    )
    return B153JetClosedHeatCorrectorBoundaryCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=_mathematical_digest(ledger),
    )
