from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_FINITE_SUPPORT_EQUALITY_INTERVAL_RIGIDITY_ONLY"] = (
    "EXACT_FINITE_SUPPORT_EQUALITY_INTERVAL_RIGIDITY_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py",
    ),
    ("proof", "proofs/b204-finite-support-equality-interval-rigidity.md"),
    ("research_record", "research/b204-finite-support-equality-interval-rigidity.md"),
    (
        "evidence_readme",
        "research/runs/b204-finite-support-equality-interval-rigidity/README.md",
    ),
    (
        "certificate",
        "research/runs/b204-finite-support-equality-interval-rigidity/b204-certificate.json",
    ),
    ("test", "tests/test_b204_finite_support_equality_interval_rigidity.py"),
)

WITNESS_LOW_SHELL = Fraction(1)
WITNESS_HIGH_SHELL = Fraction(4)
WITNESS_LOW_MASS = Fraction(4)
WITNESS_HIGH_MASS = Fraction(2)
WITNESS_VISCOSITY = Fraction(1, 2)

FORBIDDEN_LOW_SHELL = Fraction(1)
FORBIDDEN_HIGH_SHELL = Fraction(4)
FORBIDDEN_LOW_MASS = Fraction(3)
FORBIDDEN_HIGH_MASS = Fraction(2)
FORBIDDEN_VISCOSITY = Fraction(1, 2)


class _B204Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B204Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class SettingLedger(_B204Model):
    equation: Literal["u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    domain: Literal[
        "smooth_mean_zero_periodic_divergence_free_NSE_on_a_nonempty_open_time_interval"
    ]
    viscosity: Literal["nu>0"]
    pairing: Literal["physical_L2_pairing_with_Fourier_Parseval_factor_c_T>0"]
    moments: Literal["H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_S=inner(Lu,N)"]
    centered_objects: Literal["x=D/(2E)_lambda=E/H_alpha=S/(2E)_n=N-alpha*u_m=Lu-x*u"]
    equality_hypothesis: Literal["n=2nu*m_at_every_time_in_the_open_interval"]
    nonzero_branch: Literal["mean_zero_and_u_nonzero_imply_H>0_and_E>0"]


class EqualityReductionLedger(_B204Model):
    euler_energy_orthogonality: Literal["inner(u,N)=0"]
    alpha_identity: Literal["alpha=2nu*(x-lambda)"]
    nonlinear_reduction: Literal["N=2nu*(L-lambda)*u"]
    evolution_reduction: Literal["u_t=nu*(L-2lambda)*u"]
    mode_equation: Literal["d_u_k/dt=nu*(mu_k-2lambda)*u_k"]
    support_consequence: Literal[
        "every_Fourier_zero_stays_zero_and_every_nonzero_mode_keeps_its_complex_direction"
    ]


class ReverseHeatLedger(_B204Model):
    base_time: Literal["t0_is_any_time_in_the_equality_interval_tau=t-t0_v=u(t0)"]
    reverse_heat_field: Literal["w(tau)=exp(nu*L*tau)*v"]
    quadratic_moments: Literal["A=inner(w,w)_B=inner(w,Lw)_A0=inner(v,v)"]
    common_factor: Literal["gamma=A0/A"]
    representation: Literal["u(t)=(A0/A(tau))*exp(nu*L*tau)*v"]
    spectral_centroid: Literal["lambda=B/A"]
    differential_check: Literal["A_prime=2nu*B_and_gamma_prime/gamma=-2nu*lambda"]
    support_is_fixed: Literal[True]


class FullConvolutionLedger(_B204Model):
    fourier_series: Literal[
        "v=sum_k_v_k_exp(i*kappa_k*x)_mu_k=abs(kappa_k)^2_a_r=c_T*sum_(mu_k=r)_abs(v_k)^2"
    ]
    ordered_bilinear_term: Literal["B_k(v_p,v_q)=P_k(v_p_cross_(i*kappa_q_cross_v_q))"]
    exact_field_identity: Literal["N(w)=(2nu/A0)*(A*Lw-B*w)"]
    rate_identity: Literal[
        "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)=(2nu/A0)*v_k*sum_(r:mu_k+2r=sigma)_(mu_k-r)*a_r"
    ]
    absent_outputs: Literal[
        "the_same_rate_identity_holds_when_v_k=0_and_then_every_right_side_rate_is_zero"
    ]
    no_galerkin_truncation: Literal[True]
    infinite_support_justification: Literal[
        "the_open_interval_reverse_heat_representation_gives_a_positive_exponential_"
        "spectral_moment_and_ratewise_uniqueness_on_smaller_subintervals"
    ]


class FiniteSupportRigidityLedger(_B204Model):
    shell_extrema: Literal["m=min_occupied_mu_M=max_occupied_mu_and_mean_zero_implies_m>0"]
    lowest_output: Literal["choose_k0_with_mu_k0=m_and_v_k0_nonzero"]
    forbidden_rate: Literal["sigma_star=m+2M"]
    left_side_ceiling: Literal[
        "every_occupied_input_pair_has_mu_p+mu_q<=2M<m+2M_so_the_left_coefficient_is_zero"
    ]
    right_side_coefficient: Literal[
        "the_right_coefficient_is_(2nu/A0)*(m-M)*a_M*v_k0_and_is_nonzero_if_m<M"
    ]
    contradiction: Literal["finite_support_and_m<M_contradicts_the_exact_full_convolution_identity"]
    conclusion: Literal[
        "finite_support_equality_interval_implies_one_Stokes_shell_and_equality_then_forces_N=0"
    ]
    trajectory: Literal["u(t)=exp(-nu*M*(t-t0))*u(t0)"]
    arbitrary_single_shell_fields_have_zero_nonlinearity: Literal[False]


class EqualityAlgebraWitnessLedger(_B204Model):
    interpretation: Literal[
        "rational_two_shell_pointwise_witness_for_reduction_and_reverse_heat_derivatives_not_an_NSE_equality_interval"
    ]
    low_shell: ExactRational
    high_shell: ExactRational
    low_shell_squared_norm: ExactRational
    high_shell_squared_norm: ExactRational
    kinetic_energy: ExactRational
    enstrophy: ExactRational
    dissipation: ExactRational
    viscosity: ExactRational
    lambda_value: ExactRational
    x: ExactRational
    alpha: ExactRational
    stretching: ExactRational
    energy_pairing_with_nonlinearity: ExactRational
    low_nonlinearity_multiplier: ExactRational
    high_nonlinearity_multiplier: ExactRational
    low_centered_multiplier: ExactRational
    high_centered_multiplier: ExactRational
    low_m_multiplier: ExactRational
    high_m_multiplier: ExactRational
    a0: ExactRational
    b0: ExactRational
    a_prime_at_zero: ExactRational
    gamma_prime_at_zero: ExactRational
    low_mode_time_rate: ExactRational
    high_mode_time_rate: ExactRational

    @model_validator(mode="after")
    def reconstructs_exact_witness(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.low_shell,
                self.high_shell,
                self.low_shell_squared_norm,
                self.high_shell_squared_norm,
                self.kinetic_energy,
                self.enstrophy,
                self.dissipation,
                self.viscosity,
                self.lambda_value,
                self.x,
                self.alpha,
                self.stretching,
                self.energy_pairing_with_nonlinearity,
                self.low_nonlinearity_multiplier,
                self.high_nonlinearity_multiplier,
                self.low_centered_multiplier,
                self.high_centered_multiplier,
                self.low_m_multiplier,
                self.high_m_multiplier,
                self.a0,
                self.b0,
                self.a_prime_at_zero,
                self.gamma_prime_at_zero,
                self.low_mode_time_rate,
                self.high_mode_time_rate,
            )
        )
        if observed != exact_equality_algebra_witness():
            raise ValueError("B204 equality algebra witness drifted")
        _validate_equality_algebra_witness()
        return self


class ForbiddenRateWitnessLedger(_B204Model):
    interpretation: Literal[
        "rational_shell_rate_witness_for_the_maximal_shell_contradiction_not_an_NSE_state"
    ]
    minimum_shell: ExactRational
    maximum_shell: ExactRational
    forbidden_rate: ExactRational
    maximum_input_pair_rate: ExactRational
    strict_rate_gap: ExactRational
    minimum_shell_mass: ExactRational
    maximum_shell_mass: ExactRational
    total_mass: ExactRational
    viscosity: ExactRational
    right_coefficient_multiplier: ExactRational
    lowest_output_coefficient_is_nonzero: Literal[True]
    left_coefficient_is_zero: Literal[True]

    @model_validator(mode="after")
    def reconstructs_forbidden_rate(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.minimum_shell,
                self.maximum_shell,
                self.forbidden_rate,
                self.maximum_input_pair_rate,
                self.strict_rate_gap,
                self.minimum_shell_mass,
                self.maximum_shell_mass,
                self.total_mass,
                self.viscosity,
                self.right_coefficient_multiplier,
            )
        )
        if observed != exact_forbidden_rate_witness():
            raise ValueError("B204 forbidden-rate witness drifted")
        _validate_forbidden_rate_witness()
        return self


class InfiniteSupportHelicityLedger(_B204Model):
    shell_helicity: Literal["h_r=c_T*sum_(mu_k=r)_Re(conj(v_k)_dot_(i*kappa_k_cross_v_k))"]
    euler_helicity_orthogonality: Literal["inner(curl_u,N)=0"]
    exponential_constraint: Literal[
        "sum_r_r*h_r*exp(2nu*r*tau)=lambda(tau)*sum_r_h_r*exp(2nu*r*tau)"
    ]
    ratio_identity: Literal["G=sum_r_h_r*exp(2nu*r*tau)_satisfies_(G/A)_prime=0"]
    shellwise_conclusion: Literal[
        "there_is_a_real_constant_c_such_that_h_r=c*a_r_on_every_occupied_shell"
    ]
    helical_sector_form: Literal["a_r_plus-a_r_minus=(c/sqrt(r))*(a_r_plus+a_r_minus)"]
    zero_total_helicity: Literal[
        "if_total_helicity_is_zero_then_every_occupied_shell_has_zero_net_helicity"
    ]
    blocker: Literal[
        "infinite_support_has_no_maximal_shell_and_high_nearly_opposite_modes_can_feed_a_fixed_"
        "low_output_at_each_rate_so_exponential_tail_regularity_alone_does_not_close_"
        "high_high_to_low_cancellations"
    ]
    next_gate: Literal[
        "solve_or_exclude_the_full_exponent_resolved_high_high_to_low_coefficient_ladder_"
        "with_the_shellwise_helicity_constraints"
    ]


class TruthBoundary(_B204Model):
    exact_equality_reduction_certified: Literal[True]
    exact_reverse_heat_representation_certified: Literal[True]
    full_ordered_convolution_identity_certified: Literal[True]
    absent_output_identity_certified: Literal[True]
    finite_support_rigidity_certified: Literal[True]
    equality_forces_single_shell_plus_zero_nonlinearity: Literal[True]
    arbitrary_single_shell_zero_nonlinearity_certified: Literal[False]
    infinite_support_shellwise_helicity_constraint_certified: Literal[True]
    infinite_support_rigidity_certified: Literal[False]
    uniform_residual_gap_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B204MathematicalPayload(_B204Model):
    setting: SettingLedger
    equality_reduction: EqualityReductionLedger
    reverse_heat: ReverseHeatLedger
    full_convolution: FullConvolutionLedger
    finite_support_rigidity: FiniteSupportRigidityLedger
    equality_algebra_witness: EqualityAlgebraWitnessLedger
    forbidden_rate_witness: ForbiddenRateWitnessLedger
    infinite_support_helicity: InfiniteSupportHelicityLedger
    truth: TruthBoundary


class B204FiniteSupportEqualityIntervalRigidityCertificate(_B204Model):
    schema_version: Literal["b204-finite-support-equality-interval-rigidity-v1"]
    verdict: Literal["EXACT_FINITE_SUPPORT_EQUALITY_INTERVAL_RIGIDITY_ONLY"]
    mathematics: B204MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B204 mathematical digest drifted")
        return self


class EvidenceArtifact(_B204Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B204EvidenceSummary(_B204Model):
    schema_version: Literal["b204-finite-support-equality-interval-rigidity-summary-v1"]
    verdict: Literal["EXACT_FINITE_SUPPORT_EQUALITY_INTERVAL_RIGIDITY_ONLY"]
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
    def artifact_closure(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B204 evidence artifact roles or paths drifted")
        return self


def _rational(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def exact_equality_algebra_witness() -> tuple[Fraction, ...]:
    low = WITNESS_LOW_SHELL
    high = WITNESS_HIGH_SHELL
    low_mass = WITNESS_LOW_MASS
    high_mass = WITNESS_HIGH_MASS
    viscosity = WITNESS_VISCOSITY
    kinetic_energy = (low_mass + high_mass) / 2
    enstrophy = (low * low_mass + high * high_mass) / 2
    dissipation = low**2 * low_mass + high**2 * high_mass
    lambda_value = enstrophy / kinetic_energy
    x = dissipation / (2 * enstrophy)
    alpha = 2 * viscosity * (x - lambda_value)
    stretching = 2 * enstrophy * alpha
    low_nonlinearity = 2 * viscosity * (low - lambda_value)
    high_nonlinearity = 2 * viscosity * (high - lambda_value)
    energy_orthogonality = low_mass * low_nonlinearity + high_mass * high_nonlinearity
    low_centered = low_nonlinearity - alpha
    high_centered = high_nonlinearity - alpha
    low_m = low - x
    high_m = high - x
    a0 = low_mass + high_mass
    b0 = low * low_mass + high * high_mass
    a_prime = 2 * viscosity * b0
    gamma_prime = -a_prime / a0
    low_time_rate = low_nonlinearity - viscosity * low
    high_time_rate = high_nonlinearity - viscosity * high
    return (
        low,
        high,
        low_mass,
        high_mass,
        kinetic_energy,
        enstrophy,
        dissipation,
        viscosity,
        lambda_value,
        x,
        alpha,
        stretching,
        energy_orthogonality,
        low_nonlinearity,
        high_nonlinearity,
        low_centered,
        high_centered,
        low_m,
        high_m,
        a0,
        b0,
        a_prime,
        gamma_prime,
        low_time_rate,
        high_time_rate,
    )


def _validate_equality_algebra_witness() -> None:
    values = exact_equality_algebra_witness()
    (
        low,
        high,
        low_mass,
        high_mass,
        _,
        _,
        _,
        viscosity,
        lambda_value,
        x,
        alpha,
        _,
        energy_orthogonality,
        low_nonlinearity,
        high_nonlinearity,
        low_centered,
        high_centered,
        low_m,
        high_m,
        a0,
        b0,
        a_prime,
        gamma_prime,
        low_time_rate,
        high_time_rate,
    ) = values
    if energy_orthogonality:
        raise ValueError("B204 witness Euler energy orthogonality failed")
    if alpha != 2 * viscosity * (x - lambda_value):
        raise ValueError("B204 witness alpha reduction failed")
    if (low_nonlinearity, high_nonlinearity) != (
        2 * viscosity * (low - lambda_value),
        2 * viscosity * (high - lambda_value),
    ):
        raise ValueError("B204 witness nonlinear reduction failed")
    if (low_centered, high_centered) != (2 * viscosity * low_m, 2 * viscosity * high_m):
        raise ValueError("B204 witness centered equality failed")
    if a0 != low_mass + high_mass or b0 != low * low_mass + high * high_mass:
        raise ValueError("B204 witness reverse-heat moments failed")
    if a_prime != 2 * viscosity * b0 or gamma_prime != -2 * viscosity * lambda_value:
        raise ValueError("B204 witness reverse-heat scalar derivative failed")
    if (low_time_rate, high_time_rate) != (
        gamma_prime + viscosity * low,
        gamma_prime + viscosity * high,
    ):
        raise ValueError("B204 witness reverse-heat mode derivative failed")


def exact_forbidden_rate_witness() -> tuple[Fraction, ...]:
    minimum = FORBIDDEN_LOW_SHELL
    maximum = FORBIDDEN_HIGH_SHELL
    forbidden_rate = minimum + 2 * maximum
    maximum_input_rate = 2 * maximum
    gap = forbidden_rate - maximum_input_rate
    total_mass = FORBIDDEN_LOW_MASS + FORBIDDEN_HIGH_MASS
    coefficient = 2 * FORBIDDEN_VISCOSITY * (minimum - maximum) * FORBIDDEN_HIGH_MASS / total_mass
    return (
        minimum,
        maximum,
        forbidden_rate,
        maximum_input_rate,
        gap,
        FORBIDDEN_LOW_MASS,
        FORBIDDEN_HIGH_MASS,
        total_mass,
        FORBIDDEN_VISCOSITY,
        coefficient,
    )


def _validate_forbidden_rate_witness() -> None:
    (
        minimum,
        maximum,
        forbidden_rate,
        input_ceiling,
        gap,
        _,
        high_mass,
        a0,
        viscosity,
        coefficient,
    ) = exact_forbidden_rate_witness()
    if not (minimum > 0 and maximum > minimum):
        raise ValueError("B204 forbidden-rate shell ordering failed")
    if forbidden_rate != minimum + 2 * maximum:
        raise ValueError("B204 forbidden rate reconstruction failed")
    if input_ceiling != 2 * maximum or gap != minimum or not input_ceiling < forbidden_rate:
        raise ValueError("B204 forbidden-rate strict separation failed")
    if coefficient != 2 * viscosity * (minimum - maximum) * high_mass / a0 or not coefficient < 0:
        raise ValueError("B204 forbidden-rate nonzero right coefficient failed")


def mathematical_digest(payload: B204MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _equality_algebra_witness() -> EqualityAlgebraWitnessLedger:
    values = exact_equality_algebra_witness()
    return EqualityAlgebraWitnessLedger(
        interpretation=(
            "rational_two_shell_pointwise_witness_for_reduction_and_reverse_heat_derivatives_"
            "not_an_NSE_equality_interval"
        ),
        low_shell=_rational(values[0]),
        high_shell=_rational(values[1]),
        low_shell_squared_norm=_rational(values[2]),
        high_shell_squared_norm=_rational(values[3]),
        kinetic_energy=_rational(values[4]),
        enstrophy=_rational(values[5]),
        dissipation=_rational(values[6]),
        viscosity=_rational(values[7]),
        lambda_value=_rational(values[8]),
        x=_rational(values[9]),
        alpha=_rational(values[10]),
        stretching=_rational(values[11]),
        energy_pairing_with_nonlinearity=_rational(values[12]),
        low_nonlinearity_multiplier=_rational(values[13]),
        high_nonlinearity_multiplier=_rational(values[14]),
        low_centered_multiplier=_rational(values[15]),
        high_centered_multiplier=_rational(values[16]),
        low_m_multiplier=_rational(values[17]),
        high_m_multiplier=_rational(values[18]),
        a0=_rational(values[19]),
        b0=_rational(values[20]),
        a_prime_at_zero=_rational(values[21]),
        gamma_prime_at_zero=_rational(values[22]),
        low_mode_time_rate=_rational(values[23]),
        high_mode_time_rate=_rational(values[24]),
    )


def _forbidden_rate_witness() -> ForbiddenRateWitnessLedger:
    values = exact_forbidden_rate_witness()
    return ForbiddenRateWitnessLedger(
        interpretation=(
            "rational_shell_rate_witness_for_the_maximal_shell_contradiction_not_an_NSE_state"
        ),
        minimum_shell=_rational(values[0]),
        maximum_shell=_rational(values[1]),
        forbidden_rate=_rational(values[2]),
        maximum_input_pair_rate=_rational(values[3]),
        strict_rate_gap=_rational(values[4]),
        minimum_shell_mass=_rational(values[5]),
        maximum_shell_mass=_rational(values[6]),
        total_mass=_rational(values[7]),
        viscosity=_rational(values[8]),
        right_coefficient_multiplier=_rational(values[9]),
        lowest_output_coefficient_is_nonzero=True,
        left_coefficient_is_zero=True,
    )


def build_b204_finite_support_equality_interval_rigidity() -> (
    B204FiniteSupportEqualityIntervalRigidityCertificate
):
    mathematics = B204MathematicalPayload(
        setting=SettingLedger(
            equation="u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)",
            domain=(
                "smooth_mean_zero_periodic_divergence_free_NSE_on_a_nonempty_open_time_interval"
            ),
            viscosity="nu>0",
            pairing="physical_L2_pairing_with_Fourier_Parseval_factor_c_T>0",
            moments="H=inner(u,u)/2_E=inner(u,Lu)/2_D=inner(Lu,Lu)_S=inner(Lu,N)",
            centered_objects="x=D/(2E)_lambda=E/H_alpha=S/(2E)_n=N-alpha*u_m=Lu-x*u",
            equality_hypothesis="n=2nu*m_at_every_time_in_the_open_interval",
            nonzero_branch="mean_zero_and_u_nonzero_imply_H>0_and_E>0",
        ),
        equality_reduction=EqualityReductionLedger(
            euler_energy_orthogonality="inner(u,N)=0",
            alpha_identity="alpha=2nu*(x-lambda)",
            nonlinear_reduction="N=2nu*(L-lambda)*u",
            evolution_reduction="u_t=nu*(L-2lambda)*u",
            mode_equation="d_u_k/dt=nu*(mu_k-2lambda)*u_k",
            support_consequence=(
                "every_Fourier_zero_stays_zero_and_every_nonzero_mode_keeps_its_complex_direction"
            ),
        ),
        reverse_heat=ReverseHeatLedger(
            base_time="t0_is_any_time_in_the_equality_interval_tau=t-t0_v=u(t0)",
            reverse_heat_field="w(tau)=exp(nu*L*tau)*v",
            quadratic_moments="A=inner(w,w)_B=inner(w,Lw)_A0=inner(v,v)",
            common_factor="gamma=A0/A",
            representation="u(t)=(A0/A(tau))*exp(nu*L*tau)*v",
            spectral_centroid="lambda=B/A",
            differential_check="A_prime=2nu*B_and_gamma_prime/gamma=-2nu*lambda",
            support_is_fixed=True,
        ),
        full_convolution=FullConvolutionLedger(
            fourier_series=(
                "v=sum_k_v_k_exp(i*kappa_k*x)_mu_k=abs(kappa_k)^2_a_r=c_T*sum_(mu_k=r)_abs(v_k)^2"
            ),
            ordered_bilinear_term="B_k(v_p,v_q)=P_k(v_p_cross_(i*kappa_q_cross_v_q))",
            exact_field_identity="N(w)=(2nu/A0)*(A*Lw-B*w)",
            rate_identity=(
                "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)="
                "(2nu/A0)*v_k*sum_(r:mu_k+2r=sigma)_(mu_k-r)*a_r"
            ),
            absent_outputs=(
                "the_same_rate_identity_holds_when_v_k=0_and_then_every_right_side_rate_is_zero"
            ),
            no_galerkin_truncation=True,
            infinite_support_justification=(
                "the_open_interval_reverse_heat_representation_gives_a_positive_exponential_"
                "spectral_moment_and_ratewise_uniqueness_on_smaller_subintervals"
            ),
        ),
        finite_support_rigidity=FiniteSupportRigidityLedger(
            shell_extrema="m=min_occupied_mu_M=max_occupied_mu_and_mean_zero_implies_m>0",
            lowest_output="choose_k0_with_mu_k0=m_and_v_k0_nonzero",
            forbidden_rate="sigma_star=m+2M",
            left_side_ceiling=(
                "every_occupied_input_pair_has_mu_p+mu_q<=2M<m+2M_so_the_left_coefficient_is_zero"
            ),
            right_side_coefficient=(
                "the_right_coefficient_is_(2nu/A0)*(m-M)*a_M*v_k0_and_is_nonzero_if_m<M"
            ),
            contradiction=(
                "finite_support_and_m<M_contradicts_the_exact_full_convolution_identity"
            ),
            conclusion=(
                "finite_support_equality_interval_implies_one_Stokes_shell_"
                "and_equality_then_forces_N=0"
            ),
            trajectory="u(t)=exp(-nu*M*(t-t0))*u(t0)",
            arbitrary_single_shell_fields_have_zero_nonlinearity=False,
        ),
        equality_algebra_witness=_equality_algebra_witness(),
        forbidden_rate_witness=_forbidden_rate_witness(),
        infinite_support_helicity=InfiniteSupportHelicityLedger(
            shell_helicity=("h_r=c_T*sum_(mu_k=r)_Re(conj(v_k)_dot_(i*kappa_k_cross_v_k))"),
            euler_helicity_orthogonality="inner(curl_u,N)=0",
            exponential_constraint=(
                "sum_r_r*h_r*exp(2nu*r*tau)=lambda(tau)*sum_r_h_r*exp(2nu*r*tau)"
            ),
            ratio_identity="G=sum_r_h_r*exp(2nu*r*tau)_satisfies_(G/A)_prime=0",
            shellwise_conclusion=(
                "there_is_a_real_constant_c_such_that_h_r=c*a_r_on_every_occupied_shell"
            ),
            helical_sector_form=("a_r_plus-a_r_minus=(c/sqrt(r))*(a_r_plus+a_r_minus)"),
            zero_total_helicity=(
                "if_total_helicity_is_zero_then_every_occupied_shell_has_zero_net_helicity"
            ),
            blocker=(
                "infinite_support_has_no_maximal_shell_and_high_nearly_opposite_modes_can_feed_a_"
                "fixed_low_output_at_each_rate_so_exponential_tail_regularity_alone_does_not_"
                "close_high_high_to_low_cancellations"
            ),
            next_gate=(
                "solve_or_exclude_the_full_exponent_resolved_high_high_to_low_coefficient_ladder_"
                "with_the_shellwise_helicity_constraints"
            ),
        ),
        truth=TruthBoundary(
            exact_equality_reduction_certified=True,
            exact_reverse_heat_representation_certified=True,
            full_ordered_convolution_identity_certified=True,
            absent_output_identity_certified=True,
            finite_support_rigidity_certified=True,
            equality_forces_single_shell_plus_zero_nonlinearity=True,
            arbitrary_single_shell_zero_nonlinearity_certified=False,
            infinite_support_shellwise_helicity_constraint_certified=True,
            infinite_support_rigidity_certified=False,
            uniform_residual_gap_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B204FiniteSupportEqualityIntervalRigidityCertificate(
        schema_version="b204-finite-support-equality-interval-rigidity-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def build_b204_summary(root: Path) -> B204EvidenceSummary:
    certificate = build_b204_finite_support_equality_interval_rigidity()
    artifacts = tuple(
        EvidenceArtifact(
            role=role,
            path=path,
            sha256=hashlib.sha256((root / path).read_bytes()).hexdigest(),
        )
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B204EvidenceSummary(
        schema_version="b204-finite-support-equality-interval-rigidity-summary-v1",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
    )


def verify_b204_summary(root: Path, summary_path: Path) -> B204EvidenceSummary:
    summary = B204EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        observed = hashlib.sha256((root / artifact.path).read_bytes()).hexdigest()
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate = B204FiniteSupportEqualityIntervalRigidityCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B204 summary mathematical digest drifted")
    return summary


def _write_model(path: Path, model: _B204Model) -> None:
    path.write_text(model.model_dump_json(indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B204 exact rigidity certificate packet."
    )
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(
            Path(arguments.paths[0]),
            build_b204_finite_support_equality_interval_rigidity(),
        )
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b204_summary(root))
        return
    verify_b204_summary(root, summary_path)


if __name__ == "__main__":
    main()
