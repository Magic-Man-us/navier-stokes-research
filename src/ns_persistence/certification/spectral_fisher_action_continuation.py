from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]
type ScalingQuantity = Literal[
    "H",
    "E",
    "D",
    "Q3",
    "S",
    "T",
    "x",
    "V",
    "C",
    "j",
    "I_N",
    "dt",
    "log_q",
    "A",
    "Fisher_action",
    "kinetic_budget",
]
type ScalingFactor = Literal[
    "nu^2*Lambda^-1",
    "nu^2*Lambda",
    "nu^2*Lambda^3",
    "nu^2*Lambda^5",
    "nu^3*Lambda^3",
    "nu^3*Lambda^5",
    "Lambda^2",
    "nu*Lambda^2",
    "nu^2*Lambda^4",
    "(nu*Lambda^2)^-1",
    "1",
    "Lambda^-1",
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
ArtifactIndex = Annotated[int, Strict(), Field(ge=0, le=5)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY"] = (
    "EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY"
)
TOLL_COEFFICIENT = Fraction(8)
RAW_SAMPLE_TORUS_VOLUME = Fraction(7, 3)
RAW_SAMPLE_ENSTROPHY = Fraction(7)
RAW_SAMPLE_DISSIPATION = Fraction(35)
RAW_SAMPLE_STRETCHING = Fraction()
RAW_SAMPLE_TRANSFER = Fraction(21, 10)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/spectral_fisher_action_continuation.py",
    ),
    ("proof", "proofs/b198-spectral-fisher-action-continuation.md"),
    ("research_record", "research/b198-spectral-fisher-action-continuation.md"),
    (
        "evidence_readme",
        "research/runs/b198-spectral-fisher-action-continuation/README.md",
    ),
    (
        "certificate",
        "research/runs/b198-spectral-fisher-action-continuation/b198-certificate.json",
    ),
    ("test", "tests/test_b198_spectral_fisher_action_continuation.py"),
)

EXPECTED_SCALING_ROWS: tuple[tuple[ScalingQuantity, ScalingFactor], ...] = (
    ("H", "nu^2*Lambda^-1"),
    ("E", "nu^2*Lambda"),
    ("D", "nu^2*Lambda^3"),
    ("Q3", "nu^2*Lambda^5"),
    ("S", "nu^3*Lambda^3"),
    ("T", "nu^3*Lambda^5"),
    ("x", "Lambda^2"),
    ("V", "Lambda^2"),
    ("C", "nu*Lambda^2"),
    ("j", "nu*Lambda^2"),
    ("I_N", "nu^2*Lambda^4"),
    ("dt", "(nu*Lambda^2)^-1"),
    ("log_q", "1"),
    ("A", "1"),
    ("Fisher_action", "1"),
    ("kinetic_budget", "Lambda^-1"),
)


class _B198Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B198Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class SettingLedger(_B198Model):
    equation: Literal["u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    domain: Literal["smooth_mean_zero_divergence_free_unforced_3D_periodic_NSE"]
    kinetic_energy: Literal["H=(1/2)*norm_u_2^2"]
    enstrophy: Literal["E=(1/2)*norm_curl_u_2^2=(1/2)*inner(u,L*u)"]
    palinstrophy: Literal["D=norm_Lu_2^2"]
    third_stokes_moment: Literal["Q3=inner(Lu,L2u)"]
    nonlinear_moments: Literal["S=inner(Lu,N)_and_T=inner(L2u,N)"]
    balances: Literal["H_prime=-2*nu*E_E_prime=S-nu*D_D_prime=2*T-2*nu*Q3"]
    nonzero_state_variables: Literal["x=D/(2*E)_and_V=Q3/D-x"]
    pairing_normalization: Literal[
        "physical_L2_pairing_with_raw_Fourier_coefficients_and_c_T=volume(T)"
    ]


class SpectralCurrentLedger(_B198Model):
    raw_fourier_coefficient_convention: Literal["hat_f=(1/c_T)*integral_T_f*exp(-ikx)"]
    parseval: Literal["norm_f_2^2=c_T*sum_k_abs(hat_f_k)^2"]
    probability: Literal["p_k=c_T*abs(omega_hat_k)^2/(2*E)_sum_p_k=1"]
    centroid: Literal["x=sum_k_lambda_k*p_k_with_lambda_k=abs(k)^2"]
    variance: Literal["x*V=sum_k_(lambda_k-x)^2*p_k"]
    centered_current: Literal["j_k=c_T*Re(conj(omega_hat_k)*xi_hat_k)/E-(S/E)*p_k_with_xi=curl_N"]
    current_equation: Literal["p_k_prime=-2*nu*(lambda_k-x)*p_k+j_k"]
    cancellations: Literal["sum_k_j_k=0_and_sum_k_lambda_k*j_k=x*C"]
    transfer: Literal["C=2*T/D-S/E"]
    log_centroid_identity: Literal["d_log_x/dt=C-2*nu*V"]
    sample_lambdas: Literal["1,4"]
    sample_probabilities: Literal["1/2,1/2"]
    sample_currents: Literal["-1/10,1/10"]
    sample_raw_vorticity_weights: Literal["3,3"]
    sample_raw_nonlinear_products: Literal["-3/10,3/10"]
    sample_torus_volume: ExactRational
    sample_enstrophy: ExactRational
    sample_dissipation: ExactRational
    sample_stretching: ExactRational
    sample_transfer: ExactRational
    sample_x: ExactRational
    sample_v: ExactRational
    sample_c: ExactRational
    sample_fisher: ExactRational

    @model_validator(mode="after")
    def exact_sample(self) -> Self:
        torus_volume = self.sample_torus_volume.as_fraction()
        lambdas = (Fraction(1), Fraction(4))
        raw_weights = (Fraction(3), Fraction(3))
        raw_products = (Fraction(-3, 10), Fraction(3, 10))
        enstrophy = torus_volume * sum(raw_weights, Fraction()) / 2
        dissipation = torus_volume * sum(
            (eigenvalue * weight for eigenvalue, weight in zip(lambdas, raw_weights, strict=True)),
            Fraction(),
        )
        stretching = torus_volume * sum(raw_products, Fraction())
        transfer = torus_volume * sum(
            (
                eigenvalue * product
                for eigenvalue, product in zip(lambdas, raw_products, strict=True)
            ),
            Fraction(),
        )
        probabilities = tuple(torus_volume * weight / (2 * enstrophy) for weight in raw_weights)
        currents = tuple(
            torus_volume * product / enstrophy - stretching * probability / enstrophy
            for product, probability in zip(raw_products, probabilities, strict=True)
        )
        x = dissipation / (2 * enstrophy)
        variance = sum(
            (
                (eigenvalue - x) ** 2 * probability
                for eigenvalue, probability in zip(lambdas, probabilities, strict=True)
            ),
            Fraction(),
        )
        v = variance / x
        c = 2 * transfer / dissipation - stretching / enstrophy
        fisher = sum(
            (
                current**2 / probability
                for probability, current in zip(probabilities, currents, strict=True)
            ),
            Fraction(),
        )
        observed = (
            torus_volume,
            self.sample_enstrophy.as_fraction(),
            self.sample_dissipation.as_fraction(),
            self.sample_stretching.as_fraction(),
            self.sample_transfer.as_fraction(),
            self.sample_x.as_fraction(),
            self.sample_v.as_fraction(),
            self.sample_c.as_fraction(),
            self.sample_fisher.as_fraction(),
        )
        expected = (
            RAW_SAMPLE_TORUS_VOLUME,
            RAW_SAMPLE_ENSTROPHY,
            RAW_SAMPLE_DISSIPATION,
            RAW_SAMPLE_STRETCHING,
            RAW_SAMPLE_TRANSFER,
            Fraction(5, 2),
            Fraction(9, 10),
            Fraction(3, 25),
            Fraction(1, 25),
        )
        if observed != expected:
            raise ValueError("B198 exact spectral-current sample drifted")
        if sum(probabilities, Fraction()) != 1 or sum(currents, Fraction()) != 0:
            raise ValueError("B198 raw-volume probability or current normalization failed")
        current_moment = sum(
            (eigenvalue * current for eigenvalue, current in zip(lambdas, currents, strict=True)),
            Fraction(),
        )
        if current_moment != x * c:
            raise ValueError("B198 raw-volume current moment failed")
        if c**2 != v / x * fisher:
            raise ValueError("B198 weighted Cauchy equality sample failed")
        return self


class FisherConventionLedger(_B198Model):
    definition: Literal["I_N=sum_k_phi(p_k,j_k)"]
    positive_probability: Literal["phi(p,j)=j^2/p_if_p>0"]
    zero_probability_zero_current: Literal["phi(0,0)=0"]
    zero_probability_nonzero_current: Literal["phi(0,j)=infinity_if_j!=0"]
    actual_solution_zero_mode_rule: Literal["omega_hat_k=0_implies_its_centered_current_j_k=0"]
    extended_integral_convention: Literal[
        "Fisher_action_is_the_extended_nonnegative_Lebesgue_integral_and_may_equal_infinity"
    ]
    weighted_cauchy: Literal["C^2<=(V/x)*I_N"]
    infinite_fisher_case: Literal["the_weighted_Cauchy_and_episode_toll_are_then_trivial"]


class EpisodeTollLedger(_B198Model):
    episode: Literal["any_interval_[a,b]_with_x(b)=q*x(a)_and_q>1_no_monotonicity_assumed"]
    log_ratio: Literal["ell=log(q)>0"]
    variance_action: Literal["A=nu*integral_a^b_V_dt"]
    fisher_action: Literal["Fisher=(1/nu)*integral_a^b_I_N/x_dt"]
    exact_identity: Literal["ell+2*A=integral_a^b_C_dt"]
    integral_cauchy: Literal["(ell+2*A)^2<=A*Fisher"]
    positive_action_lower: Literal["Fisher>=ell^2/A+4*ell+4*A>=8*ell"]
    minimizing_action: Literal["A=ell/2"]
    toll_coefficient: ExactRational
    zero_action_finite_fisher: Literal[
        "A=0_and_finite_Fisher_force_V=0_and_C=0_almost_everywhere_hence_ell=0"
    ]
    zero_action_growing_episode: Literal["A=0_and_ell>0_force_Fisher=infinity"]

    @model_validator(mode="after")
    def exact_toll(self) -> Self:
        if self.toll_coefficient.as_fraction() != TOLL_COEFFICIENT:
            raise ValueError("B198 Fisher toll coefficient drifted")
        ell = Fraction(3, 7)
        action = ell / 2
        if episode_action_lower(ell, action) != TOLL_COEFFICIENT * ell:
            raise ValueError("B198 exact Fisher toll minimizer failed")
        return self


class DirectEndpointLedger(_B198Model):
    cumulative_action: Literal["Fisher_t=(1/nu)*integral_0^t_I_N/x_ds"]
    growing_case: Literal["x(t)>x(0)_apply_the_episode_toll_directly_on_[0,t]_with_q=x(t)/x(0)"]
    nongrowing_case: Literal["x(t)<=x(0)_is_immediate"]
    exact_bound: Literal["x(t)<=x(0)*exp(Fisher_t/8)"]
    factor_two_present: Literal[False]
    first_crossing_or_dyadic_partition_needed: Literal[False]
    finite_total_action_consequence: Literal["sup_t_x(t)<=x(0)*exp(Fisher_total/8)"]


class ContinuationLedger(_B198Model):
    zero_solution_dispatch: Literal[
        "if_E_reaches_zero_at_any_time_then_mean_zero_Poincare_gives_u=0_and_forward_uniqueness_continues_the_zero_solution"
    ]
    fourier_cauchy: Literal["(2*E)^2<=2*H*D"]
    centroid_consequence: Literal["E<=H*x<=H(0)*x"]
    h1_control: Literal["bounded_x_controls_H_and_E_and_therefore_the_periodic_H1_norm"]
    continuation_premise: Literal[
        "standard_periodic_strong_solution_blowup_alternative_bounded_H1_on_a_finite_maximal_interval_implies_continuation"
    ]
    conditional_hypothesis: Literal[
        "on_a_finite_maximal_smooth_interval_[0,Tstar)_the_extended_(1/nu)*integral_0^Tstar_I_N/x_dt_is_finite"
    ]
    conditional_conclusion: Literal[
        "the_interval_was_not_maximal_and_the_strong_solution_continues_past_Tstar"
    ]
    all_data_finiteness_proved: Literal[False]


class ScalingRow(_B198Model):
    quantity: ScalingQuantity
    factor: ScalingFactor


class ScalingLedger(_B198Model):
    map: Literal[
        "u_(nu,Lambda)(t,x)=nu*Lambda*v(nu*Lambda^2*t,Lambda*x)_from_T_2pi_to_T_(2pi/Lambda)"
    ]
    rows: tuple[ScalingRow, ...]
    torus_volume_scaling: Literal["c_T_scales_as_Lambda^-3"]
    raw_modal_scaling: Literal["omega_hat_scales_as_nu*Lambda^2_and_xi_hat_scales_as_nu^2*Lambda^4"]
    normalized_current_scaling: Literal[
        "c_T_factors_make_p_k_invariant_and_j_k_scale_as_nu*Lambda^2"
    ]
    invariant_episode_quantities: Literal["log_q_A_and_Fisher_action"]
    fixed_torus_replication_claimed: Literal[False]

    @model_validator(mode="after")
    def exact_scaling_table(self) -> Self:
        observed = tuple((row.quantity, row.factor) for row in self.rows)
        if observed != EXPECTED_SCALING_ROWS:
            raise ValueError("B198 exact scaling table drifted")
        return self


class KineticBudgetNoGoLedger(_B198Model):
    kinetic_identity: Literal["Delta_H/(2*nu^2)=integral_a^b_E/nu_dt"]
    scaled_budget: Literal["scaled_kinetic_budget=Lambda^-1*seed_kinetic_budget"]
    candidate_episode_bound: Literal[
        "log(q)+epsilon*A<=C1*Delta_H/(2*nu^2)_with_C1_finite_epsilon_in_(0,2)"
    ]
    exact_no_go: Literal[
        "for_any_realized_fixed_q_seed_episode_and_fixed_finite_C1>=0_epsilon_in_(0,2)_the_candidate_bound_fails_for_all_sufficiently_large_Lambda"
    ]
    reason: Literal["the_positive_left_side_is_scale_invariant_while_the_right_side_is_Lambda^-1"]
    realized_seed_episode_assumed: Literal[True]
    fixed_torus_or_trajectory_conclusion: Literal[False]


class TruthBoundary(_B198Model):
    exact_spectral_current_identities: Literal[True]
    exact_fisher_episode_toll: Literal[True]
    exact_direct_endpoint_bound: Literal[True]
    conditional_h1_continuation: Literal[True]
    fisher_action_finite_for_all_smooth_data: Literal[False]
    b195_or_b196_trajectory_constructed: Literal[False]
    all_data_global_continuation_proved: Literal[False]
    finite_time_blowup_proved_or_excluded_unconditionally: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B198MathematicalPayload(_B198Model):
    setting: SettingLedger
    spectral_current: SpectralCurrentLedger
    fisher_convention: FisherConventionLedger
    episode_toll: EpisodeTollLedger
    direct_endpoint: DirectEndpointLedger
    continuation: ContinuationLedger
    scaling: ScalingLedger
    kinetic_budget_no_go: KineticBudgetNoGoLedger
    truth: TruthBoundary


class B198SpectralFisherActionCertificate(_B198Model):
    schema_version: Literal["b198-spectral-fisher-action-continuation-v2"]
    verdict: Literal["EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY"]
    mathematics: B198MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_mathematical_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B198 mathematical digest drifted")
        return self


class EvidenceArtifact(_B198Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B198EvidenceSummary(_B198Model):
    schema_version: Literal["b198-spectral-fisher-action-summary-v2"]
    verdict: Literal["EXACT_CONDITIONAL_SPECTRAL_FISHER_ACTION_CONTINUATION_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]

    @model_validator(mode="after")
    def exact_artifact_closure(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B198 evidence artifact roles or paths drifted")
        return self


def extended_fisher_term(probability: ExactScalar, current: ExactScalar) -> ExactScalar | None:
    if probability < 0:
        raise ValueError("probability must be nonnegative")
    if probability == 0:
        return Fraction() if current == 0 else None
    return current**2 / probability


def episode_action_lower(
    log_ratio: ExactScalar, variance_action: ExactScalar
) -> ExactScalar | None:
    if log_ratio <= 0:
        raise ValueError("log_ratio must be positive")
    if variance_action < 0:
        raise ValueError("variance_action must be nonnegative")
    if variance_action == 0:
        return None
    return (log_ratio + 2 * variance_action) ** 2 / variance_action


def mathematical_digest(payload: B198MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _rational(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def build_b198_spectral_fisher_action_continuation() -> B198SpectralFisherActionCertificate:
    mathematics = B198MathematicalPayload(
        setting=SettingLedger(
            equation="u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)",
            domain="smooth_mean_zero_divergence_free_unforced_3D_periodic_NSE",
            kinetic_energy="H=(1/2)*norm_u_2^2",
            enstrophy="E=(1/2)*norm_curl_u_2^2=(1/2)*inner(u,L*u)",
            palinstrophy="D=norm_Lu_2^2",
            third_stokes_moment="Q3=inner(Lu,L2u)",
            nonlinear_moments="S=inner(Lu,N)_and_T=inner(L2u,N)",
            balances="H_prime=-2*nu*E_E_prime=S-nu*D_D_prime=2*T-2*nu*Q3",
            nonzero_state_variables="x=D/(2*E)_and_V=Q3/D-x",
            pairing_normalization=(
                "physical_L2_pairing_with_raw_Fourier_coefficients_and_c_T=volume(T)"
            ),
        ),
        spectral_current=SpectralCurrentLedger(
            raw_fourier_coefficient_convention="hat_f=(1/c_T)*integral_T_f*exp(-ikx)",
            parseval="norm_f_2^2=c_T*sum_k_abs(hat_f_k)^2",
            probability="p_k=c_T*abs(omega_hat_k)^2/(2*E)_sum_p_k=1",
            centroid="x=sum_k_lambda_k*p_k_with_lambda_k=abs(k)^2",
            variance="x*V=sum_k_(lambda_k-x)^2*p_k",
            centered_current=("j_k=c_T*Re(conj(omega_hat_k)*xi_hat_k)/E-(S/E)*p_k_with_xi=curl_N"),
            current_equation="p_k_prime=-2*nu*(lambda_k-x)*p_k+j_k",
            cancellations="sum_k_j_k=0_and_sum_k_lambda_k*j_k=x*C",
            transfer="C=2*T/D-S/E",
            log_centroid_identity="d_log_x/dt=C-2*nu*V",
            sample_lambdas="1,4",
            sample_probabilities="1/2,1/2",
            sample_currents="-1/10,1/10",
            sample_raw_vorticity_weights="3,3",
            sample_raw_nonlinear_products="-3/10,3/10",
            sample_torus_volume=_rational(RAW_SAMPLE_TORUS_VOLUME),
            sample_enstrophy=_rational(RAW_SAMPLE_ENSTROPHY),
            sample_dissipation=_rational(RAW_SAMPLE_DISSIPATION),
            sample_stretching=_rational(RAW_SAMPLE_STRETCHING),
            sample_transfer=_rational(RAW_SAMPLE_TRANSFER),
            sample_x=_rational(Fraction(5, 2)),
            sample_v=_rational(Fraction(9, 10)),
            sample_c=_rational(Fraction(3, 25)),
            sample_fisher=_rational(Fraction(1, 25)),
        ),
        fisher_convention=FisherConventionLedger(
            definition="I_N=sum_k_phi(p_k,j_k)",
            positive_probability="phi(p,j)=j^2/p_if_p>0",
            zero_probability_zero_current="phi(0,0)=0",
            zero_probability_nonzero_current="phi(0,j)=infinity_if_j!=0",
            actual_solution_zero_mode_rule=("omega_hat_k=0_implies_its_centered_current_j_k=0"),
            extended_integral_convention=(
                "Fisher_action_is_the_extended_nonnegative_Lebesgue_integral_and_may_equal_infinity"
            ),
            weighted_cauchy="C^2<=(V/x)*I_N",
            infinite_fisher_case="the_weighted_Cauchy_and_episode_toll_are_then_trivial",
        ),
        episode_toll=EpisodeTollLedger(
            episode="any_interval_[a,b]_with_x(b)=q*x(a)_and_q>1_no_monotonicity_assumed",
            log_ratio="ell=log(q)>0",
            variance_action="A=nu*integral_a^b_V_dt",
            fisher_action="Fisher=(1/nu)*integral_a^b_I_N/x_dt",
            exact_identity="ell+2*A=integral_a^b_C_dt",
            integral_cauchy="(ell+2*A)^2<=A*Fisher",
            positive_action_lower="Fisher>=ell^2/A+4*ell+4*A>=8*ell",
            minimizing_action="A=ell/2",
            toll_coefficient=_rational(TOLL_COEFFICIENT),
            zero_action_finite_fisher=(
                "A=0_and_finite_Fisher_force_V=0_and_C=0_almost_everywhere_hence_ell=0"
            ),
            zero_action_growing_episode="A=0_and_ell>0_force_Fisher=infinity",
        ),
        direct_endpoint=DirectEndpointLedger(
            cumulative_action="Fisher_t=(1/nu)*integral_0^t_I_N/x_ds",
            growing_case=("x(t)>x(0)_apply_the_episode_toll_directly_on_[0,t]_with_q=x(t)/x(0)"),
            nongrowing_case="x(t)<=x(0)_is_immediate",
            exact_bound="x(t)<=x(0)*exp(Fisher_t/8)",
            factor_two_present=False,
            first_crossing_or_dyadic_partition_needed=False,
            finite_total_action_consequence="sup_t_x(t)<=x(0)*exp(Fisher_total/8)",
        ),
        continuation=ContinuationLedger(
            zero_solution_dispatch=(
                "if_E_reaches_zero_at_any_time_then_mean_zero_Poincare_gives_u=0_and_forward_uniqueness_continues_the_zero_solution"
            ),
            fourier_cauchy="(2*E)^2<=2*H*D",
            centroid_consequence="E<=H*x<=H(0)*x",
            h1_control="bounded_x_controls_H_and_E_and_therefore_the_periodic_H1_norm",
            continuation_premise=(
                "standard_periodic_strong_solution_blowup_alternative_bounded_H1_on_a_finite_maximal_interval_implies_continuation"
            ),
            conditional_hypothesis=(
                "on_a_finite_maximal_smooth_interval_[0,Tstar)_the_extended_(1/nu)*integral_0^Tstar_I_N/x_dt_is_finite"
            ),
            conditional_conclusion=(
                "the_interval_was_not_maximal_and_the_strong_solution_continues_past_Tstar"
            ),
            all_data_finiteness_proved=False,
        ),
        scaling=ScalingLedger(
            map=(
                "u_(nu,Lambda)(t,x)=nu*Lambda*v(nu*Lambda^2*t,Lambda*x)_from_T_2pi_to_T_(2pi/Lambda)"
            ),
            rows=tuple(
                ScalingRow(quantity=quantity, factor=factor)
                for quantity, factor in EXPECTED_SCALING_ROWS
            ),
            torus_volume_scaling="c_T_scales_as_Lambda^-3",
            raw_modal_scaling=(
                "omega_hat_scales_as_nu*Lambda^2_and_xi_hat_scales_as_nu^2*Lambda^4"
            ),
            normalized_current_scaling=(
                "c_T_factors_make_p_k_invariant_and_j_k_scale_as_nu*Lambda^2"
            ),
            invariant_episode_quantities="log_q_A_and_Fisher_action",
            fixed_torus_replication_claimed=False,
        ),
        kinetic_budget_no_go=KineticBudgetNoGoLedger(
            kinetic_identity="Delta_H/(2*nu^2)=integral_a^b_E/nu_dt",
            scaled_budget="scaled_kinetic_budget=Lambda^-1*seed_kinetic_budget",
            candidate_episode_bound=(
                "log(q)+epsilon*A<=C1*Delta_H/(2*nu^2)_with_C1_finite_epsilon_in_(0,2)"
            ),
            exact_no_go=(
                "for_any_realized_fixed_q_seed_episode_and_fixed_finite_C1>=0_epsilon_in_(0,2)_the_candidate_bound_fails_for_all_sufficiently_large_Lambda"
            ),
            reason=("the_positive_left_side_is_scale_invariant_while_the_right_side_is_Lambda^-1"),
            realized_seed_episode_assumed=True,
            fixed_torus_or_trajectory_conclusion=False,
        ),
        truth=TruthBoundary(
            exact_spectral_current_identities=True,
            exact_fisher_episode_toll=True,
            exact_direct_endpoint_bound=True,
            conditional_h1_continuation=True,
            fisher_action_finite_for_all_smooth_data=False,
            b195_or_b196_trajectory_constructed=False,
            all_data_global_continuation_proved=False,
            finite_time_blowup_proved_or_excluded_unconditionally=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B198SpectralFisherActionCertificate(
        schema_version="b198-spectral-fisher-action-continuation-v2",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_b198_summary(root: Path) -> B198EvidenceSummary:
    def artifact(index: ArtifactIndex) -> EvidenceArtifact:
        role, path = EXPECTED_EVIDENCE_ARTIFACTS[index]
        return EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))

    artifacts = (
        artifact(0),
        artifact(1),
        artifact(2),
        artifact(3),
        artifact(4),
        artifact(5),
    )
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate = B198SpectralFisherActionCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    return B198EvidenceSummary(
        schema_version="b198-spectral-fisher-action-summary-v2",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=artifacts,
    )


def verify_b198_summary(root: Path, summary_path: Path) -> B198EvidenceSummary:
    summary = B198EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B198 artifact digest mismatch: {artifact.role}")
    certificate_artifact = summary.artifacts[4]
    certificate = B198SpectralFisherActionCertificate.model_validate_json(
        (root / certificate_artifact.path).read_text(), strict=True
    )
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B198 summary mathematical digest mismatch")
    return summary


def _write_model(path: Path, model: _B198Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(model.model_dump_json(indent=2) + "\n")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build = subparsers.add_parser("build")
    build.add_argument("root", type=Path)
    build.add_argument("output", type=Path)
    summary = subparsers.add_parser("summary")
    summary.add_argument("root", type=Path)
    summary.add_argument("output", type=Path)
    verify = subparsers.add_parser("verify")
    verify.add_argument("root", type=Path)
    verify.add_argument("summary", type=Path)
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    if args.command == "build":
        _write_model(args.output, build_b198_spectral_fisher_action_continuation())
    elif args.command == "summary":
        _write_model(args.output, build_b198_summary(args.root))
    else:
        verify_b198_summary(args.root, args.summary)


if __name__ == "__main__":
    main()
