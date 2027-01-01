from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type ExactVector = tuple[Fraction, Fraction, Fraction]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_EQUALITY_TAIL_DEPLETION_WITH_OPEN_RECURRENCE_ONLY"] = (
    "EXACT_EQUALITY_TAIL_DEPLETION_WITH_OPEN_RECURRENCE_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/equality_tail_depletion.py",
    ),
    ("proof", "proofs/b206-equality-tail-depletion.md"),
    ("research_record", "research/b206-equality-tail-depletion.md"),
    ("evidence_readme", "research/runs/b206-equality-tail-depletion/README.md"),
    (
        "certificate",
        "research/runs/b206-equality-tail-depletion/b206-certificate.json",
    ),
    ("test", "tests/test_b206_equality_tail_depletion.py"),
)

LOW_OUTPUT: ExactVector = (Fraction(1), Fraction(), Fraction())
LOW_FIRST_INPUT: ExactVector = (Fraction(1), Fraction(2), Fraction())
LOW_SECOND_INPUT: ExactVector = (Fraction(), Fraction(-2), Fraction())
LOW_FIRST_POLARIZATION: ExactVector = (Fraction(2), Fraction(-1), Fraction())
LOW_SECOND_POLARIZATION: ExactVector = (Fraction(1), Fraction(), Fraction(1))

HIGH_OUTPUT: ExactVector = (Fraction(), Fraction(4), Fraction())
HIGH_FIRST_INPUT: ExactVector = (Fraction(1), Fraction(), Fraction())
HIGH_SECOND_INPUT: ExactVector = (Fraction(-1), Fraction(4), Fraction())


class _B206Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B206Model):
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


class ExactVector3(_B206Model):
    first: ExactRational
    second: ExactRational
    third: ExactRational

    @classmethod
    def from_vector(cls, value: ExactVector) -> Self:
        return cls(
            first=ExactRational.from_fraction(value[0]),
            second=ExactRational.from_fraction(value[1]),
            third=ExactRational.from_fraction(value[2]),
        )

    def as_vector(self) -> ExactVector:
        return (
            self.first.as_fraction(),
            self.second.as_fraction(),
            self.third.as_fraction(),
        )


class SettingLedger(_B206Model):
    equation: Literal["u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    hypothesis: Literal[
        "nu>0_nonzero_smooth_mean_zero_NSE_on_the_standard_2pi_periodic_cubic_torus_"
        "on_an_open_B204_equality_interval_n=2nu*m"
    ]
    reverse_heat_data: Literal[
        "t0_fixed_v=u(t0)_A0=inner(v,v)_kappa_k=k_in_Z3_mu_k=abs(k)^2_"
        "a_r=c_T*sum_(mu_k=r)_abs(v_k)^2"
    ]
    parseval: Literal["inner(f,g)=c_T*sum_k_Re(conj(f_k)_dot_g_k)_with_c_T>0"]
    lowest_mode: Literal[
        "m_is_the_lowest_active_shell_and_k0_is_fixed_with_mu_k0=m_and_v_k0_nonzero"
    ]
    analytic_moment: Literal["there_exists_eta>0_with_M_eta=sum_r_exp(2eta*r)*a_r_finite"]


class LowOutputRateLedger(_B206Model):
    inherited_rate_identity: Literal[
        "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)=(2nu/A0)*v_k*sum_(s:mu_k+2s=sigma)_(mu_k-s)*a_s"
    ]
    active_shell: Literal["r>m_and_a_r>0"]
    selected_rate: Literal["sigma=m+2r"]
    exact_equation: Literal["sum_(p+q=k0,mu_p+mu_q=m+2r)_B_k0(v_p,v_q)=-(2nu/A0)*(r-m)*a_r*v_k0"]
    nonempty_consequence: Literal[
        "for_active_r_the_selected_pair_set_is_nonempty_because_the_right_side_is_nonzero"
    ]
    empty_rate_dispatch: Literal[
        "if_the_selected_pair_set_is_empty_then_the_rate_identity_forces_a_r=0"
    ]


class PairGeometryLedger(_B206Model):
    sum_and_dot: Literal["p+q=k0_and_mu_p+mu_q=m+2r_imply_p_dot_q=-r"]
    centered_sphere: Literal["abs(2p-k0)^2=m+4r"]
    shell_difference: Literal["abs(mu_p-mu_q)=abs((2p-k0)_dot_k0)<=sqrt(m*(m+4r))"]
    product_bound: Literal["mu_p*mu_q>=r^2"]
    band_bound: Literal[
        "min(mu_p,mu_q)>=(m+2r-sqrt(m*(m+4r)))/2_and_for_r>=2m_this_is_at_least_r/2"
    ]


class OrderedSymmetrizationLedger(_B206Model):
    ordered_term: Literal["B_k(v_p,v_q)=P_k(v_p_cross_(i*kappa_q_cross_v_q))"]
    exact_pair: Literal["B_k0(v_p,v_q)+B_k0(v_q,v_p)=-i*P_k0*((k0_dot_v_p)*v_q+(k0_dot_v_q)*v_p)"]
    pair_bound: Literal["norm(B_k0(v_p,v_q)+B_k0(v_q,v_p))<=2sqrt(m)*abs(v_p)*abs(v_q)"]
    ordered_sum_conversion: Literal["sum_ordered_B=(1/2)*sum_ordered_(B(p,q)+B(q,p))"]
    no_diagonal: Literal["p=q_is_impossible_because_p_dot_q=-r<0"]
    witness_storage: Literal[
        "exact_vector_witness_stores_real_pre_i_coefficients_and_actual_B_values_are_i_times_these_vectors"
    ]


class LatticeCountLedger(_B206Model):
    injection: Literal["p_maps_injectively_to_z=2p-k0_with_abs(z)^2=m+4r_and_a_fixed_parity_class"]
    exact_count_bound: Literal["n_r<=r_3(m+4r)"]
    two_square_formula: Literal["r_2(n)<=4*d(n)_for_n>=1_and_r_2(0)=1"]
    divisor_bound: Literal["for_every_epsilon>0_there_is_C_epsilon_with_d(n)<=C_epsilon*n^epsilon"]
    slice_argument: Literal["r_3(n)=sum_(abs(z3)<=sqrt(n))_r_2(n-z3^2)=O_epsilon(n^(1/2+epsilon))"]
    conclusion: Literal["n_r=O_epsilon(r^(1/2+epsilon))_for_fixed_m"]


class SelectedPairRecurrenceLedger(_B206Model):
    shell_coefficient_bound: Literal["abs(v_p)*abs(v_q)<=sqrt(a_mu_p*a_mu_q)/c_T"]
    ordered_count_bound: Literal[
        "max_selected_sqrt(a_mu_p*a_mu_q)>=(2nu*c_T*abs(v_k0)/(A0*sqrt(m)))*(r-m)*a_r/n_r"
    ]
    r3_count_bound: Literal[
        "max_selected_sqrt(a_mu_p*a_mu_q)>=(2nu*c_T*abs(v_k0)/(A0*sqrt(m)))*(r-m)*a_r/r_3(m+4r)"
    ]
    safe_weaker_bound: Literal["the_same_r3_bound_with_nu_in_place_of_2nu_is_valid_but_not_sharp"]
    constants: Literal[
        "constants_depend_on_the_fixed_trajectory_k0_m_v_k0_A0_nu_c_T_eta_epsilon_and_iteration_order"
    ]
    uniform_constant_claimed: Literal[False]


class WeightedTailBootstrapLedger(_B206Model):
    base_bound: Literal["a_s<=M_eta*exp(-2eta*s)"]
    induction_hypothesis: Literal["a_s<=C_beta*s^(-beta)*exp(-2eta*s)_for_all_active_s>=R_beta"]
    selected_product: Literal["sqrt(a_mu_p*a_mu_q)<=C_beta*r^(-beta)*exp(-eta*m)*exp(-2eta*r)"]
    threshold_closure: Literal[
        "r>=max(2m,2R_beta)_implies_both_selected_shells_are_at_least_R_beta"
    ]
    one_step: Literal["for_every_epsilon_in_(0,1/2)_beta_improves_to_beta+1/2-epsilon"]
    finite_iteration: Literal["fix_epsilon=1/4_then_4N_iterations_from_beta=0_give_beta=N"]
    conclusion: Literal[
        "for_every_N>=0_there_are_C_N_and_R_N_with_a_r<=C_N*r^(-N)*exp(-2eta*r)_for_r>=R_N"
    ]
    same_eta_retained: Literal[True]


class ScalarBoundaryLedger(_B206Model):
    sequence: Literal[
        "a_r=exp(-2eta*r-sqrt(r))_on_admissible_Stokes_shells_and_zero_off_spectrum_h_r=0"
    ]
    terminal_moment: Literal[
        "sum_(r_in_Lambda)_exp(2eta*r)*a_r<=sum_(r>=1)_exp(-sqrt(r))_is_finite"
    ]
    terminal_decay: Literal[
        "for_every_N_and_r_in_Lambda_r^N*exp(2eta*r)*a_r=r^N*exp(-sqrt(r))_is_bounded"
    ]
    helicity: Literal["h_r=0_equals_c*a_r_with_c=0"]
    selected_ratio_bound: Literal["for_selected_shells_s_t_sqrt(a_s*a_t)/a_r<=exp(-eta*m)"]
    recurrence_requirement: Literal[
        "the_selected_pair_recurrence_requires_the_ratio_to_grow_at_least_like_r^(1/2-epsilon)"
    ]
    violates_recurrence: Literal[True]
    compatible_with_full_rate_identity: Literal[False]
    conclusion: Literal[
        "terminal_decay_and_helicity_alone_do_not_force_finite_support_but_the_full_recurrence_remains_open"
    ]


class HighOutputLedger(_B206Model):
    setting: Literal["k_is_active_rho=mu_k>m_and_sigma=rho+2m"]
    exact_equation: Literal["sum_(p+q=k,mu_p+mu_q=rho+2m)_B_k(v_p,v_q)=(2nu/A0)*(rho-m)*a_m*v_k"]
    geometry: Literal["p_dot_q=-m_abs(2p-k)^2=rho+4m_and_pair_count<=r_3(rho+4m)"]
    symmetrization: Literal["the_pair_bound_retains_2sqrt(rho)*abs(v_p)*abs(v_q)"]
    asymptotic_loss: Literal[
        "sqrt(rho)*r_3(rho+4m)=O_epsilon(rho^(1+epsilon))_cancels_the_rho-m_gain"
    ]
    band_failure: Literal[
        "the_shell_difference_bound_is_order_rho_and_does_not_force_both_inputs_into_a_high_shell_band"
    ]
    conclusion: Literal["this_direct_high_output_copy_gives_no_additional_inverse_power"]


class PairGeometryWitnessLedger(_B206Model):
    interpretation: Literal[
        "independent_rational_pair_and_symmetrization_witness_not_one_common_NSE_datum"
    ]
    output: ExactVector3
    first_input: ExactVector3
    second_input: ExactVector3
    centered_vector: ExactVector3
    first_polarization: ExactVector3
    second_polarization: ExactVector3
    first_ordered_projected: ExactVector3
    second_ordered_projected: ExactVector3
    symmetrized_projected: ExactVector3
    formula_projected: ExactVector3
    minimum_shell: ExactRational
    tail_shell: ExactRational
    first_shell: ExactRational
    second_shell: ExactRational
    selected_rate: ExactRational
    centered_norm_squared: ExactRational
    shell_difference: ExactRational
    difference_bound_squared: ExactRational
    input_dot_product: ExactRational
    shell_product: ExactRational
    tail_shell_squared: ExactRational
    symmetrized_norm_squared: ExactRational
    symmetrized_bound_squared: ExactRational

    @model_validator(mode="after")
    def reconstructs_pair_and_symmetrization(self) -> Self:
        vectors = tuple(
            value.as_vector()
            for value in (
                self.output,
                self.first_input,
                self.second_input,
                self.centered_vector,
                self.first_polarization,
                self.second_polarization,
                self.first_ordered_projected,
                self.second_ordered_projected,
                self.symmetrized_projected,
                self.formula_projected,
            )
        )
        if vectors != exact_low_pair_vectors():
            raise ValueError("B206 exact pair vectors drifted")
        values = tuple(
            value.as_fraction()
            for value in (
                self.minimum_shell,
                self.tail_shell,
                self.first_shell,
                self.second_shell,
                self.selected_rate,
                self.centered_norm_squared,
                self.shell_difference,
                self.difference_bound_squared,
                self.input_dot_product,
                self.shell_product,
                self.tail_shell_squared,
                self.symmetrized_norm_squared,
                self.symmetrized_bound_squared,
            )
        )
        if values != exact_low_pair_values():
            raise ValueError("B206 exact pair values drifted")
        _validate_low_pair_witness()
        return self


class LatticeWitnessLedger(_B206Model):
    interpretation: Literal["independent_integer_lattice_count_witness"]
    r3_at_17: PositiveInteger
    parity_selected_at_17: PositiveInteger
    r3_at_20: PositiveInteger
    r2_at_17: PositiveInteger
    r2_at_16: PositiveInteger
    r2_at_13: PositiveInteger
    r2_at_8: PositiveInteger
    r2_at_1: PositiveInteger
    sliced_r3_at_17: PositiveInteger

    @model_validator(mode="after")
    def reconstructs_lattice_counts(self) -> Self:
        observed = (
            self.r3_at_17,
            self.parity_selected_at_17,
            self.r3_at_20,
            self.r2_at_17,
            self.r2_at_16,
            self.r2_at_13,
            self.r2_at_8,
            self.r2_at_1,
            self.sliced_r3_at_17,
        )
        if observed != exact_lattice_count_witness():
            raise ValueError("B206 lattice-count witness drifted")
        _validate_lattice_count_witness()
        return self


class RecurrenceWitnessLedger(_B206Model):
    interpretation: Literal[
        "independent_rational_constant_witness_using_the_coarse_r3_bound_not_the_actual_pair_count"
    ]
    viscosity: ExactRational
    parseval_factor: ExactRational
    total_mass: ExactRational
    lowest_coefficient_norm: ExactRational
    tail_shell: ExactRational
    minimum_shell: ExactRational
    tail_mass: ExactRational
    coarse_r3_count: ExactRational
    two_nu_r3_lower_bound: ExactRational
    nu_r3_lower_bound: ExactRational

    @model_validator(mode="after")
    def reconstructs_recurrence_constants(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.viscosity,
                self.parseval_factor,
                self.total_mass,
                self.lowest_coefficient_norm,
                self.tail_shell,
                self.minimum_shell,
                self.tail_mass,
                self.coarse_r3_count,
                self.two_nu_r3_lower_bound,
                self.nu_r3_lower_bound,
            )
        )
        if observed != exact_recurrence_witness():
            raise ValueError("B206 recurrence witness drifted")
        _validate_recurrence_witness()
        return self


class IterationWitnessLedger(_B206Model):
    interpretation: Literal["independent_exact_exponent_iteration_witness"]
    gain_per_step: ExactRational
    target_power: ExactRational
    steps: ExactRational
    achieved_power: ExactRational

    @model_validator(mode="after")
    def reconstructs_iteration(self) -> Self:
        observed = tuple(
            value.as_fraction()
            for value in (
                self.gain_per_step,
                self.target_power,
                self.steps,
                self.achieved_power,
            )
        )
        if observed != exact_iteration_witness():
            raise ValueError("B206 iteration witness drifted")
        _validate_iteration_witness()
        return self


class HighOutputWitnessLedger(_B206Model):
    interpretation: Literal["independent_integer_high_output_geometry_witness_not_an_NSE_state"]
    output: ExactVector3
    first_input: ExactVector3
    second_input: ExactVector3
    centered_vector: ExactVector3
    output_shell: ExactRational
    minimum_shell: ExactRational
    first_shell: ExactRational
    second_shell: ExactRational
    selected_rate: ExactRational
    input_dot_product: ExactRational
    centered_norm_squared: ExactRational
    r3_count: ExactRational
    symmetrization_factor_squared: ExactRational
    coefficient_to_count_ratio: ExactRational

    @model_validator(mode="after")
    def reconstructs_high_output(self) -> Self:
        vectors = tuple(
            value.as_vector()
            for value in (
                self.output,
                self.first_input,
                self.second_input,
                self.centered_vector,
            )
        )
        if vectors != exact_high_output_vectors():
            raise ValueError("B206 high-output vectors drifted")
        values = tuple(
            value.as_fraction()
            for value in (
                self.output_shell,
                self.minimum_shell,
                self.first_shell,
                self.second_shell,
                self.selected_rate,
                self.input_dot_product,
                self.centered_norm_squared,
                self.r3_count,
                self.symmetrization_factor_squared,
                self.coefficient_to_count_ratio,
            )
        )
        if values != exact_high_output_values():
            raise ValueError("B206 high-output values drifted")
        _validate_high_output_witness()
        return self


class TruthBoundary(_B206Model):
    exact_low_output_rate_equation_certified: Literal[True]
    exact_pair_geometry_certified: Literal[True]
    exact_ordered_symmetrization_certified: Literal[True]
    exact_lattice_count_bound_certified: Literal[True]
    exact_selected_pair_recurrence_certified: Literal[True]
    all_inverse_power_tail_depletion_certified: Literal[True]
    scalar_sequence_satisfies_terminal_conditions_only: Literal[True]
    scalar_sequence_satisfies_selected_recurrence: Literal[False]
    full_coupled_recurrence_forces_finite_support: Literal[False]
    infinite_support_rigidity_certified: Literal[False]
    uniform_constants_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B206MathematicalPayload(_B206Model):
    setting: SettingLedger
    low_output_rate: LowOutputRateLedger
    pair_geometry: PairGeometryLedger
    ordered_symmetrization: OrderedSymmetrizationLedger
    lattice_count: LatticeCountLedger
    selected_pair_recurrence: SelectedPairRecurrenceLedger
    weighted_tail_bootstrap: WeightedTailBootstrapLedger
    scalar_boundary: ScalarBoundaryLedger
    high_output: HighOutputLedger
    pair_witness: PairGeometryWitnessLedger
    lattice_witness: LatticeWitnessLedger
    recurrence_witness: RecurrenceWitnessLedger
    iteration_witness: IterationWitnessLedger
    high_output_witness: HighOutputWitnessLedger
    truth: TruthBoundary


class B206EqualityTailDepletionCertificate(_B206Model):
    schema_version: Literal["b206-equality-tail-depletion-v1"]
    verdict: Literal["EXACT_EQUALITY_TAIL_DEPLETION_WITH_OPEN_RECURRENCE_ONLY"]
    mathematics: B206MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B206 mathematical digest drifted")
        return self


class EvidenceArtifact(_B206Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B206EvidenceSummary(_B206Model):
    schema_version: Literal["b206-equality-tail-depletion-summary-v1"]
    verdict: Literal["EXACT_EQUALITY_TAIL_DEPLETION_WITH_OPEN_RECURRENCE_ONLY"]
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
            raise ValueError("B206 evidence artifact roles or paths drifted")
        return self


def _rational(value: ExactScalar) -> ExactRational:
    return ExactRational.from_fraction(value)


def _dot(left: ExactVector, right: ExactVector) -> Fraction:
    return sum((first * second for first, second in zip(left, right, strict=True)), Fraction())


def _add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def _subtract(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        left[0] - right[0],
        left[1] - right[1],
        left[2] - right[2],
    )


def _scale(scale: Fraction, vector: ExactVector) -> ExactVector:
    return (scale * vector[0], scale * vector[1], scale * vector[2])


def _cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _project(vector: ExactVector, output: ExactVector) -> ExactVector:
    return _subtract(vector, _scale(_dot(vector, output) / _dot(output, output), output))


def exact_low_pair_vectors() -> tuple[ExactVector, ...]:
    centered = _subtract(_scale(Fraction(2), LOW_FIRST_INPUT), LOW_OUTPUT)
    first_ordered = _project(
        _cross(LOW_FIRST_POLARIZATION, _cross(LOW_SECOND_INPUT, LOW_SECOND_POLARIZATION)),
        LOW_OUTPUT,
    )
    second_ordered = _project(
        _cross(LOW_SECOND_POLARIZATION, _cross(LOW_FIRST_INPUT, LOW_FIRST_POLARIZATION)),
        LOW_OUTPUT,
    )
    symmetrized = _add(first_ordered, second_ordered)
    formula_inside = _add(
        _scale(_dot(LOW_OUTPUT, LOW_FIRST_POLARIZATION), LOW_SECOND_POLARIZATION),
        _scale(_dot(LOW_OUTPUT, LOW_SECOND_POLARIZATION), LOW_FIRST_POLARIZATION),
    )
    formula = _scale(Fraction(-1), _project(formula_inside, LOW_OUTPUT))
    return (
        LOW_OUTPUT,
        LOW_FIRST_INPUT,
        LOW_SECOND_INPUT,
        centered,
        LOW_FIRST_POLARIZATION,
        LOW_SECOND_POLARIZATION,
        first_ordered,
        second_ordered,
        symmetrized,
        formula,
    )


def exact_low_pair_values() -> tuple[Fraction, ...]:
    vectors = exact_low_pair_vectors()
    output, first_input, second_input, centered = vectors[:4]
    first_polarization, second_polarization = vectors[4:6]
    symmetrized = vectors[8]
    minimum = _dot(output, output)
    tail_shell = -_dot(first_input, second_input)
    first_shell = _dot(first_input, first_input)
    second_shell = _dot(second_input, second_input)
    return (
        minimum,
        tail_shell,
        first_shell,
        second_shell,
        minimum + 2 * tail_shell,
        _dot(centered, centered),
        abs(first_shell - second_shell),
        minimum * (minimum + 4 * tail_shell),
        _dot(first_input, second_input),
        first_shell * second_shell,
        tail_shell**2,
        _dot(symmetrized, symmetrized),
        4
        * minimum
        * _dot(first_polarization, first_polarization)
        * _dot(second_polarization, second_polarization),
    )


def _validate_low_pair_witness() -> None:
    vectors = exact_low_pair_vectors()
    output, first_input, second_input, centered = vectors[:4]
    first_polarization, second_polarization = vectors[4:6]
    first_ordered, second_ordered, symmetrized, formula = vectors[6:]
    values = exact_low_pair_values()
    if _add(first_input, second_input) != output:
        raise ValueError("B206 pair sum failed")
    if _dot(first_input, first_polarization) or _dot(second_input, second_polarization):
        raise ValueError("B206 divergence-free polarizations failed")
    if centered != _subtract(_scale(Fraction(2), first_input), output):
        raise ValueError("B206 centered lattice map failed")
    if symmetrized != _add(first_ordered, second_ordered) or symmetrized != formula:
        raise ValueError("B206 ordered symmetrization failed")
    if values[5] != values[0] + 4 * values[1] or values[8] != -values[1]:
        raise ValueError("B206 pair geometry failed")
    if values[6] ** 2 > values[7] or values[9] < values[10]:
        raise ValueError("B206 geometry inequalities failed")
    if values[11] > values[12]:
        raise ValueError("B206 symmetrized depletion bound failed")


def _r2_count(value: int) -> int:
    limit = isqrt(value)
    count = 0
    for first in range(-limit, limit + 1):
        remainder = value - first * first
        if remainder < 0:
            continue
        second = isqrt(remainder)
        if second * second == remainder:
            count += 1 if second == 0 else 2
    return count


def _r3_count(value: int) -> int:
    limit = isqrt(value)
    return sum(_r2_count(value - third * third) for third in range(-limit, limit + 1))


def _r3_parity_count(value: int, parity: tuple[int, int, int]) -> int:
    limit = isqrt(value)
    count = 0
    for first in range(-limit, limit + 1):
        for second in range(-limit, limit + 1):
            remainder = value - first * first - second * second
            if remainder < 0:
                continue
            third = isqrt(remainder)
            if third * third != remainder:
                continue
            for signed_third in {third, -third} if third else {0}:
                candidate = (first, second, signed_third)
                if all(
                    coordinate % 2 == expected % 2
                    for coordinate, expected in zip(candidate, parity, strict=True)
                ):
                    count += 1
    return count


def exact_lattice_count_witness() -> tuple[int, ...]:
    slice_counts = tuple(_r2_count(17 - third * third) for third in range(5))
    sliced_total = slice_counts[0] + 2 * sum(slice_counts[1:])
    return (
        _r3_count(17),
        _r3_parity_count(17, (1, 0, 0)),
        _r3_count(20),
        slice_counts[0],
        slice_counts[1],
        slice_counts[2],
        slice_counts[3],
        slice_counts[4],
        sliced_total,
    )


def _validate_lattice_count_witness() -> None:
    counts = exact_lattice_count_witness()
    if counts != (48, 16, 24, 8, 4, 8, 4, 4, 48):
        raise ValueError("B206 direct lattice counts failed")
    if counts[1] > counts[0] or counts[-1] != counts[0]:
        raise ValueError("B206 lattice injection or slicing failed")


def exact_recurrence_witness() -> tuple[Fraction, ...]:
    viscosity = Fraction(1, 2)
    parseval = Fraction(2)
    total_mass = Fraction(10)
    lowest_norm = Fraction(1)
    tail_shell = Fraction(4)
    minimum = Fraction(1)
    tail_mass = Fraction(5)
    count = Fraction(48)
    two_nu_bound = (
        2
        * viscosity
        * parseval
        * lowest_norm
        * (tail_shell - minimum)
        * tail_mass
        / (total_mass * count)
    )
    nu_bound = two_nu_bound / 2
    return (
        viscosity,
        parseval,
        total_mass,
        lowest_norm,
        tail_shell,
        minimum,
        tail_mass,
        count,
        two_nu_bound,
        nu_bound,
    )


def _validate_recurrence_witness() -> None:
    values = exact_recurrence_witness()
    if values[-2:] != (Fraction(1, 16), Fraction(1, 32)):
        raise ValueError("B206 selected-pair constants failed")
    if values[-2] != 2 * values[-1]:
        raise ValueError("B206 two-nu-to-nu factor failed")


def exact_iteration_witness() -> tuple[Fraction, ...]:
    epsilon = Fraction(1, 4)
    gain = Fraction(1, 2) - epsilon
    target = Fraction(3)
    steps = target / gain
    achieved = steps * gain
    return gain, target, steps, achieved


def _validate_iteration_witness() -> None:
    gain, target, steps, achieved = exact_iteration_witness()
    if gain <= 0 or steps.denominator != 1 or achieved != target:
        raise ValueError("B206 finite exponent iteration failed")


def exact_high_output_vectors() -> tuple[ExactVector, ...]:
    centered = _subtract(_scale(Fraction(2), HIGH_FIRST_INPUT), HIGH_OUTPUT)
    return HIGH_OUTPUT, HIGH_FIRST_INPUT, HIGH_SECOND_INPUT, centered


def exact_high_output_values() -> tuple[Fraction, ...]:
    output, first_input, second_input, centered = exact_high_output_vectors()
    output_shell = _dot(output, output)
    minimum = -_dot(first_input, second_input)
    first_shell = _dot(first_input, first_input)
    second_shell = _dot(second_input, second_input)
    count = Fraction(_r3_count(int(output_shell + 4 * minimum)))
    return (
        output_shell,
        minimum,
        first_shell,
        second_shell,
        output_shell + 2 * minimum,
        _dot(first_input, second_input),
        _dot(centered, centered),
        count,
        4 * output_shell,
        (output_shell - minimum) / (Fraction(isqrt(int(output_shell))) * count),
    )


def _validate_high_output_witness() -> None:
    vectors = exact_high_output_vectors()
    output, first_input, second_input, centered = vectors
    values = exact_high_output_values()
    if _add(first_input, second_input) != output:
        raise ValueError("B206 high-output pair sum failed")
    if centered != _subtract(_scale(Fraction(2), first_input), output):
        raise ValueError("B206 high-output centered vector failed")
    if values != (
        Fraction(16),
        Fraction(1),
        Fraction(1),
        Fraction(17),
        Fraction(18),
        Fraction(-1),
        Fraction(20),
        Fraction(24),
        Fraction(64),
        Fraction(5, 32),
    ):
        raise ValueError("B206 high-output geometry failed")


def mathematical_digest(payload: B206MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _pair_witness() -> PairGeometryWitnessLedger:
    vectors = exact_low_pair_vectors()
    values = exact_low_pair_values()
    return PairGeometryWitnessLedger(
        interpretation=(
            "independent_rational_pair_and_symmetrization_witness_not_one_common_NSE_datum"
        ),
        output=ExactVector3.from_vector(vectors[0]),
        first_input=ExactVector3.from_vector(vectors[1]),
        second_input=ExactVector3.from_vector(vectors[2]),
        centered_vector=ExactVector3.from_vector(vectors[3]),
        first_polarization=ExactVector3.from_vector(vectors[4]),
        second_polarization=ExactVector3.from_vector(vectors[5]),
        first_ordered_projected=ExactVector3.from_vector(vectors[6]),
        second_ordered_projected=ExactVector3.from_vector(vectors[7]),
        symmetrized_projected=ExactVector3.from_vector(vectors[8]),
        formula_projected=ExactVector3.from_vector(vectors[9]),
        minimum_shell=_rational(values[0]),
        tail_shell=_rational(values[1]),
        first_shell=_rational(values[2]),
        second_shell=_rational(values[3]),
        selected_rate=_rational(values[4]),
        centered_norm_squared=_rational(values[5]),
        shell_difference=_rational(values[6]),
        difference_bound_squared=_rational(values[7]),
        input_dot_product=_rational(values[8]),
        shell_product=_rational(values[9]),
        tail_shell_squared=_rational(values[10]),
        symmetrized_norm_squared=_rational(values[11]),
        symmetrized_bound_squared=_rational(values[12]),
    )


def _lattice_witness() -> LatticeWitnessLedger:
    values = exact_lattice_count_witness()
    return LatticeWitnessLedger(
        interpretation="independent_integer_lattice_count_witness",
        r3_at_17=values[0],
        parity_selected_at_17=values[1],
        r3_at_20=values[2],
        r2_at_17=values[3],
        r2_at_16=values[4],
        r2_at_13=values[5],
        r2_at_8=values[6],
        r2_at_1=values[7],
        sliced_r3_at_17=values[8],
    )


def _recurrence_witness() -> RecurrenceWitnessLedger:
    values = exact_recurrence_witness()
    return RecurrenceWitnessLedger(
        interpretation=(
            "independent_rational_constant_witness_using_the_coarse_r3_bound_"
            "not_the_actual_pair_count"
        ),
        viscosity=_rational(values[0]),
        parseval_factor=_rational(values[1]),
        total_mass=_rational(values[2]),
        lowest_coefficient_norm=_rational(values[3]),
        tail_shell=_rational(values[4]),
        minimum_shell=_rational(values[5]),
        tail_mass=_rational(values[6]),
        coarse_r3_count=_rational(values[7]),
        two_nu_r3_lower_bound=_rational(values[8]),
        nu_r3_lower_bound=_rational(values[9]),
    )


def _iteration_witness() -> IterationWitnessLedger:
    values = exact_iteration_witness()
    return IterationWitnessLedger(
        interpretation="independent_exact_exponent_iteration_witness",
        gain_per_step=_rational(values[0]),
        target_power=_rational(values[1]),
        steps=_rational(values[2]),
        achieved_power=_rational(values[3]),
    )


def _high_output_witness() -> HighOutputWitnessLedger:
    vectors = exact_high_output_vectors()
    values = exact_high_output_values()
    return HighOutputWitnessLedger(
        interpretation="independent_integer_high_output_geometry_witness_not_an_NSE_state",
        output=ExactVector3.from_vector(vectors[0]),
        first_input=ExactVector3.from_vector(vectors[1]),
        second_input=ExactVector3.from_vector(vectors[2]),
        centered_vector=ExactVector3.from_vector(vectors[3]),
        output_shell=_rational(values[0]),
        minimum_shell=_rational(values[1]),
        first_shell=_rational(values[2]),
        second_shell=_rational(values[3]),
        selected_rate=_rational(values[4]),
        input_dot_product=_rational(values[5]),
        centered_norm_squared=_rational(values[6]),
        r3_count=_rational(values[7]),
        symmetrization_factor_squared=_rational(values[8]),
        coefficient_to_count_ratio=_rational(values[9]),
    )


def build_b206_equality_tail_depletion() -> B206EqualityTailDepletionCertificate:
    mathematics = B206MathematicalPayload(
        setting=SettingLedger(
            equation="u_t+nu*L*u=N_with_L=-Delta_and_N=P(u_cross_curl_u)",
            hypothesis=(
                "nu>0_nonzero_smooth_mean_zero_NSE_on_the_standard_2pi_periodic_"
                "cubic_torus_on_an_open_B204_equality_interval_n=2nu*m"
            ),
            reverse_heat_data=(
                "t0_fixed_v=u(t0)_A0=inner(v,v)_kappa_k=k_in_Z3_mu_k=abs(k)^2_"
                "a_r=c_T*sum_(mu_k=r)_abs(v_k)^2"
            ),
            parseval="inner(f,g)=c_T*sum_k_Re(conj(f_k)_dot_g_k)_with_c_T>0",
            lowest_mode=(
                "m_is_the_lowest_active_shell_and_k0_is_fixed_with_mu_k0=m_and_v_k0_nonzero"
            ),
            analytic_moment=("there_exists_eta>0_with_M_eta=sum_r_exp(2eta*r)*a_r_finite"),
        ),
        low_output_rate=LowOutputRateLedger(
            inherited_rate_identity=(
                "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)="
                "(2nu/A0)*v_k*sum_(s:mu_k+2s=sigma)_(mu_k-s)*a_s"
            ),
            active_shell="r>m_and_a_r>0",
            selected_rate="sigma=m+2r",
            exact_equation=("sum_(p+q=k0,mu_p+mu_q=m+2r)_B_k0(v_p,v_q)=-(2nu/A0)*(r-m)*a_r*v_k0"),
            nonempty_consequence=(
                "for_active_r_the_selected_pair_set_is_nonempty_because_the_right_side_is_nonzero"
            ),
            empty_rate_dispatch=(
                "if_the_selected_pair_set_is_empty_then_the_rate_identity_forces_a_r=0"
            ),
        ),
        pair_geometry=PairGeometryLedger(
            sum_and_dot="p+q=k0_and_mu_p+mu_q=m+2r_imply_p_dot_q=-r",
            centered_sphere="abs(2p-k0)^2=m+4r",
            shell_difference=("abs(mu_p-mu_q)=abs((2p-k0)_dot_k0)<=sqrt(m*(m+4r))"),
            product_bound="mu_p*mu_q>=r^2",
            band_bound=(
                "min(mu_p,mu_q)>=(m+2r-sqrt(m*(m+4r)))/2_and_for_r>=2m_this_is_at_least_r/2"
            ),
        ),
        ordered_symmetrization=OrderedSymmetrizationLedger(
            ordered_term="B_k(v_p,v_q)=P_k(v_p_cross_(i*kappa_q_cross_v_q))",
            exact_pair=("B_k0(v_p,v_q)+B_k0(v_q,v_p)=-i*P_k0*((k0_dot_v_p)*v_q+(k0_dot_v_q)*v_p)"),
            pair_bound=("norm(B_k0(v_p,v_q)+B_k0(v_q,v_p))<=2sqrt(m)*abs(v_p)*abs(v_q)"),
            ordered_sum_conversion=("sum_ordered_B=(1/2)*sum_ordered_(B(p,q)+B(q,p))"),
            no_diagonal="p=q_is_impossible_because_p_dot_q=-r<0",
            witness_storage=(
                "exact_vector_witness_stores_real_pre_i_coefficients_"
                "and_actual_B_values_are_i_times_these_vectors"
            ),
        ),
        lattice_count=LatticeCountLedger(
            injection=("p_maps_injectively_to_z=2p-k0_with_abs(z)^2=m+4r_and_a_fixed_parity_class"),
            exact_count_bound="n_r<=r_3(m+4r)",
            two_square_formula="r_2(n)<=4*d(n)_for_n>=1_and_r_2(0)=1",
            divisor_bound=("for_every_epsilon>0_there_is_C_epsilon_with_d(n)<=C_epsilon*n^epsilon"),
            slice_argument=("r_3(n)=sum_(abs(z3)<=sqrt(n))_r_2(n-z3^2)=O_epsilon(n^(1/2+epsilon))"),
            conclusion="n_r=O_epsilon(r^(1/2+epsilon))_for_fixed_m",
        ),
        selected_pair_recurrence=SelectedPairRecurrenceLedger(
            shell_coefficient_bound="abs(v_p)*abs(v_q)<=sqrt(a_mu_p*a_mu_q)/c_T",
            ordered_count_bound=(
                "max_selected_sqrt(a_mu_p*a_mu_q)>=(2nu*c_T*abs(v_k0)/(A0*sqrt(m)))*(r-m)*a_r/n_r"
            ),
            r3_count_bound=(
                "max_selected_sqrt(a_mu_p*a_mu_q)>="
                "(2nu*c_T*abs(v_k0)/(A0*sqrt(m)))*"
                "(r-m)*a_r/r_3(m+4r)"
            ),
            safe_weaker_bound=("the_same_r3_bound_with_nu_in_place_of_2nu_is_valid_but_not_sharp"),
            constants=(
                "constants_depend_on_the_fixed_trajectory_k0_m_v_k0_A0_nu_c_T_eta_"
                "epsilon_and_iteration_order"
            ),
            uniform_constant_claimed=False,
        ),
        weighted_tail_bootstrap=WeightedTailBootstrapLedger(
            base_bound="a_s<=M_eta*exp(-2eta*s)",
            induction_hypothesis=("a_s<=C_beta*s^(-beta)*exp(-2eta*s)_for_all_active_s>=R_beta"),
            selected_product=("sqrt(a_mu_p*a_mu_q)<=C_beta*r^(-beta)*exp(-eta*m)*exp(-2eta*r)"),
            threshold_closure=(
                "r>=max(2m,2R_beta)_implies_both_selected_shells_are_at_least_R_beta"
            ),
            one_step=("for_every_epsilon_in_(0,1/2)_beta_improves_to_beta+1/2-epsilon"),
            finite_iteration="fix_epsilon=1/4_then_4N_iterations_from_beta=0_give_beta=N",
            conclusion=(
                "for_every_N>=0_there_are_C_N_and_R_N_with_a_r<=C_N*r^(-N)*exp(-2eta*r)_for_r>=R_N"
            ),
            same_eta_retained=True,
        ),
        scalar_boundary=ScalarBoundaryLedger(
            sequence=(
                "a_r=exp(-2eta*r-sqrt(r))_on_admissible_Stokes_shells_and_zero_off_spectrum_h_r=0"
            ),
            terminal_moment=(
                "sum_(r_in_Lambda)_exp(2eta*r)*a_r<=sum_(r>=1)_exp(-sqrt(r))_is_finite"
            ),
            terminal_decay=(
                "for_every_N_and_r_in_Lambda_r^N*exp(2eta*r)*a_r=r^N*exp(-sqrt(r))_is_bounded"
            ),
            helicity="h_r=0_equals_c*a_r_with_c=0",
            selected_ratio_bound=("for_selected_shells_s_t_sqrt(a_s*a_t)/a_r<=exp(-eta*m)"),
            recurrence_requirement=(
                "the_selected_pair_recurrence_requires_the_ratio_to_grow_"
                "at_least_like_r^(1/2-epsilon)"
            ),
            violates_recurrence=True,
            compatible_with_full_rate_identity=False,
            conclusion=(
                "terminal_decay_and_helicity_alone_do_not_force_finite_support_"
                "but_the_full_recurrence_remains_open"
            ),
        ),
        high_output=HighOutputLedger(
            setting="k_is_active_rho=mu_k>m_and_sigma=rho+2m",
            exact_equation=("sum_(p+q=k,mu_p+mu_q=rho+2m)_B_k(v_p,v_q)=(2nu/A0)*(rho-m)*a_m*v_k"),
            geometry=("p_dot_q=-m_abs(2p-k)^2=rho+4m_and_pair_count<=r_3(rho+4m)"),
            symmetrization=("the_pair_bound_retains_2sqrt(rho)*abs(v_p)*abs(v_q)"),
            asymptotic_loss=(
                "sqrt(rho)*r_3(rho+4m)=O_epsilon(rho^(1+epsilon))_cancels_the_rho-m_gain"
            ),
            band_failure=(
                "the_shell_difference_bound_is_order_rho_and_does_not_force_"
                "both_inputs_into_a_high_shell_band"
            ),
            conclusion="this_direct_high_output_copy_gives_no_additional_inverse_power",
        ),
        pair_witness=_pair_witness(),
        lattice_witness=_lattice_witness(),
        recurrence_witness=_recurrence_witness(),
        iteration_witness=_iteration_witness(),
        high_output_witness=_high_output_witness(),
        truth=TruthBoundary(
            exact_low_output_rate_equation_certified=True,
            exact_pair_geometry_certified=True,
            exact_ordered_symmetrization_certified=True,
            exact_lattice_count_bound_certified=True,
            exact_selected_pair_recurrence_certified=True,
            all_inverse_power_tail_depletion_certified=True,
            scalar_sequence_satisfies_terminal_conditions_only=True,
            scalar_sequence_satisfies_selected_recurrence=False,
            full_coupled_recurrence_forces_finite_support=False,
            infinite_support_rigidity_certified=False,
            uniform_constants_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B206EqualityTailDepletionCertificate(
        schema_version="b206-equality-tail-depletion-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def build_b206_summary(root: Path) -> B206EvidenceSummary:
    certificate = build_b206_equality_tail_depletion()
    artifacts = tuple(
        EvidenceArtifact(
            role=role,
            path=path,
            sha256=hashlib.sha256((root / path).read_bytes()).hexdigest(),
        )
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B206EvidenceSummary(
        schema_version="b206-equality-tail-depletion-summary-v1",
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


def verify_b206_summary(root: Path, summary_path: Path) -> B206EvidenceSummary:
    summary = B206EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        observed = hashlib.sha256((root / artifact.path).read_bytes()).hexdigest()
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate = B206EqualityTailDepletionCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B206 summary mathematical digest drifted")
    return summary


def _write_model(path: Path, model: _B206Model) -> None:
    path.write_text(model.model_dump_json(indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B206 exact tail-depletion packet.")
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(Path(arguments.paths[0]), build_b206_equality_tail_depletion())
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b206_summary(root))
        return
    verify_b206_summary(root, summary_path)


if __name__ == "__main__":
    main()
