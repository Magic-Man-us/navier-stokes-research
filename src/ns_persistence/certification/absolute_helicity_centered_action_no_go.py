from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type Mode = tuple[int, int, int]
type ExactField = dict[Mode, ExactVector]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py",
    ),
    ("proof", "proofs/b199-absolute-helicity-centered-action-no-go.md"),
    ("research_record", "research/b199-absolute-helicity-centered-action-no-go.md"),
    ("evidence_readme", "research/runs/b199-absolute-helicity-centered-action-no-go/README.md"),
    (
        "certificate",
        "research/runs/b199-absolute-helicity-centered-action-no-go/b199-certificate.json",
    ),
    ("test", "tests/test_b199_absolute_helicity_centered_action_no_go.py"),
)

ENSTROPHY = Fraction(1_138)
DISSIPATION = Fraction(43_076)
THIRD_STOKES = Fraction(912_164)
STRETCHING = Fraction(81_216, 25)
NONLINEAR_PALINSTROPHY = Fraction(562_752, 5)
X = Fraction(10_769, 569)
BETA = Fraction(20_731, 979)
VARIANCE = Fraction(1_253_088, 557_051)
CENTERED_TRANSFER = Fraction(363_207_168, 153_189_025)
ABSOLUTE_HELICITY = Fraction(2_772, 5)
ABSOLUTE_HELICITY_PRODUCTION = Fraction(20_096, 25)
ABSOLUTE_HELICITY_DISSIPATION = Fraction(9_732)
TUNED_AMPLITUDE_OVER_VISCOSITY = Fraction(60_825, 2_512)
LOG_X_RATE_OVER_VISCOSITY = Fraction(50_902_024_032, 962_027_077)
CENTERED_ACTION = Fraction(33_748_603_978, 2_179_113_880_625)
FISHER_ACTION = Fraction(96_547_015_657_472, 2_004_282_940_625)
FISHER_OVER_X = Fraction(96_547_015_657_472, 37_933_432_315_625)
FOUR_E_CENTERED_ACTION = Fraction(269_988_831_824, 3_829_725_625)


class _B199Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B199Model):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class ParsevalLedger(_B199Model):
    torus: Literal["T3=(R/2piZ)^3"]
    fourier_series: Literal["u(x)=sum_k_u_k*exp(i*k_dot_x)"]
    normalized_inner_product: Literal["inner_0=(2pi)^-3*integral_T3"]
    repository_inner_product: Literal["inner_repo=integral_T3=(2pi)^3*inner_0"]
    certified_moment_normalization: Literal["all_exact_E_D_Q3_S_T_Aabs_Pabs_Qabs_use_inner_0"]
    centered_action_conversion: Literal["A_c_repo=A_c_normalized/(2pi)^3"]
    ratio_invariance: Literal["x_beta_V_C_and_I_N_over_x<=4E*A_c_are_normalization_independent"]


class FourierTriadLedger(_B199Model):
    positive_modes: Literal["p=(3,0,0)_q=(0,4,0)_r=(-3,-4,0)_p+q+r=0"]
    coefficients: Literal["u_p=(0,1+3i,3-3i)_u_q=(-3-i,0,3-i)_u_r=(-84/25+8i/5,63/25-6i/5,1)"]
    reality: Literal["u_-k=conjugate(u_k)"]
    divergence_free: Literal[True]
    planar_support: Literal["k3=0_for_every_active_mode"]
    nonlinear_term: Literal["N_k=P_k*sum_(a+b=k)[u_a_cross(i*b_cross_u_b)]"]
    nonlinear_pair_sum_mode_count: Literal[19]
    nonlinear_nonzero_output_mode_count: Literal[12]
    full_pair_sum_support_retained_for_norms: Literal[True]
    exact_convolution_reconstructed: Literal[True]
    globally_smooth_class: Literal[
        "2D3C_horizontal_velocity_solves_2D_NSE_and_vertical_component_is_passively_advected"
    ]


class CenteredMomentLedger(_B199Model):
    enstrophy: ExactRational
    dissipation: ExactRational
    third_stokes: ExactRational
    stretching: ExactRational
    nonlinear_palinstrophy: ExactRational
    x: ExactRational
    beta: ExactRational
    variance: ExactRational
    centered_transfer: ExactRational

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        observed = tuple(
            item.as_fraction()
            for item in (
                self.enstrophy,
                self.dissipation,
                self.third_stokes,
                self.stretching,
                self.nonlinear_palinstrophy,
                self.x,
                self.beta,
                self.variance,
                self.centered_transfer,
            )
        )
        expected = (*exact_centered_values(), X, BETA, VARIANCE, CENTERED_TRANSFER)
        if observed != expected:
            raise ValueError("B199 centered moments drifted")
        _validate_exact_constants()
        return self


class AbsoluteHelicityNoGoLedger(_B199Model):
    functional: Literal["A_abs(u)=inner_0(u,L^(1/2)u)=sum_k_abs(k)*abs(u_k)^2"]
    base_value: ExactRational
    nonlinear_production: ExactRational
    viscous_dissipation_coefficient: ExactRational
    amplitude_family: Literal["initial_data=a*U"]
    derivative: Literal["dA_abs/dt=a^2*(a*P_abs-2*nu*Q_abs)"]
    tuned_amplitude_over_viscosity: ExactRational
    tuned_derivative: Literal["dA_abs/dt_at_t0=0"]
    log_x_rate_over_viscosity: ExactRational
    strict_log_x_growth: Literal[True]
    local_endpoint_no_go: Literal[
        "for_every_finite_K_log_x_growth_cannot_be_charged_to_K*abs(A_abs(t)-A_abs(0))_"
        "on_all_sufficiently_short_intervals_of_this_trajectory"
    ]
    local_total_variation_no_go: Literal[
        "for_every_finite_K_log_x_growth_cannot_be_charged_to_K*Var_[0,t](A_abs)_"
        "on_all_sufficiently_short_intervals_of_this_trajectory"
    ]
    taylor_orders: Literal[
        "log(x(t)/x(0))=c*t+O(t^2)_endpoint_A_abs_change=O(t^2)_Var_A_abs=O(t^2)"
    ]
    scope: Literal["local_obstruction_on_one_globally_smooth_2D3C_trajectory"]

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        observed = (
            self.base_value.as_fraction(),
            self.nonlinear_production.as_fraction(),
            self.viscous_dissipation_coefficient.as_fraction(),
            self.tuned_amplitude_over_viscosity.as_fraction(),
            self.log_x_rate_over_viscosity.as_fraction(),
        )
        expected = (
            ABSOLUTE_HELICITY,
            ABSOLUTE_HELICITY_PRODUCTION,
            ABSOLUTE_HELICITY_DISSIPATION,
            TUNED_AMPLITUDE_OVER_VISCOSITY,
            LOG_X_RATE_OVER_VISCOSITY,
        )
        if observed != expected:
            raise ValueError("B199 absolute-helicity ledger drifted")
        return self


class FisherCenteredActionLedger(_B199Model):
    probability: Literal["p_k=lambda_k*abs(u_k)^2/(2E)"]
    centered_nonlinearity: Literal["n=N-S*u/(2E)"]
    tangent_current: Literal["j_k=lambda_k*Re(conjugate(u_k)_dot_n_k)/E"]
    fisher_action: Literal["I_N=sum_(p_k>0)_j_k^2/p_k"]
    identities: Literal["sum_j=0_sum_lambda*j=x*C_sum_(lambda-x)^2*p=x*V"]
    cauchy_bound: Literal["(x*C)^2<=x*V*I_N"]
    centered_action: Literal["A_c=inner_0(n,Ln)/(D*E)"]
    centered_action_value_for_u: ExactRational
    fisher_action_value_for_u: ExactRational
    fisher_over_x_value_for_u: ExactRational
    four_e_centered_action_value_for_u: ExactRational
    pointwise_comparison: Literal["I_N/x<=4*E*A_c"]
    example_comparison_strict: Literal[True]
    normalization_consistent: Literal[True]

    @model_validator(mode="after")
    def exact_action(self) -> Self:
        if self.centered_action_value_for_u.as_fraction() != CENTERED_ACTION:
            raise ValueError("B199 centered action drifted")
        if exact_centered_action() != CENTERED_ACTION:
            raise ValueError("B199 reconstructed centered action drifted")
        observed = (
            self.fisher_action_value_for_u.as_fraction(),
            self.fisher_over_x_value_for_u.as_fraction(),
            self.four_e_centered_action_value_for_u.as_fraction(),
        )
        if observed != (FISHER_ACTION, FISHER_OVER_X, FOUR_E_CENTERED_ACTION):
            raise ValueError("B199 Fisher comparison values drifted")
        if exact_fisher_action() != FISHER_ACTION:
            raise ValueError("B199 reconstructed Fisher action drifted")
        if FISHER_OVER_X != FISHER_ACTION / X:
            raise ValueError("B199 Fisher-over-x identity drifted")
        if FOUR_E_CENTERED_ACTION != 4 * ENSTROPHY * CENTERED_ACTION:
            raise ValueError("B199 centered-action comparison side drifted")
        if not FISHER_OVER_X < FOUR_E_CENTERED_ACTION:
            raise ValueError("B199 example Fisher comparison lost strictness")
        return self


class DoublingTollLedger(_B199Model):
    evolution_identity: Literal["d_log_x/dt=C-2*nu*V"]
    upward_episode: Literal["x(t1)=2*x(t0)_and_x(t)>0_on_[t0,t1]"]
    episode_variables: Literal["Y=nu*integral_V_dt_Z=nu^-1*integral_(I_N/x)_dt"]
    time_cauchy: Literal["log(2)+2Y<=sqrt(Y*Z)"]
    fisher_toll: Literal["Z>=8*log(2)"]
    centered_action_toll: Literal["nu^-1*integral_E*A_c_dt>=2*log(2)"]
    disjoint_episode_toll: Literal[
        "N_disjoint_upward_doublings_cost_nu^-1*integral_E*A_c_dt>=2*N*log(2)"
    ]
    critical_scaling: Literal[
        "under_u_lambda=lambda*u(lambda*x,lambda^2*t)_E_scales_lambda^4_"
        "A_c_scales_lambda^-2_dt_scales_lambda^-2_so_the_toll_is_invariant"
    ]
    missing_upper_bound: Literal[
        "no_bound_on_cumulative_centered_action_over_selected_doubling_episodes_is_certified"
    ]


class TruthBoundary(_B199Model):
    exact_triad_arithmetic_certified: Literal[True]
    local_absolute_helicity_endpoint_no_go_certified: Literal[True]
    local_absolute_helicity_variation_no_go_certified: Literal[True]
    fisher_centered_action_comparison_certified: Literal[True]
    per_doubling_lower_toll_certified: Literal[True]
    cumulative_centered_action_upper_bound_certified: Literal[False]
    b195_trajectory_doubling_certified: Literal[False]
    all_data_continuation_certified: Literal[False]
    global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["EXACT_ABSOLUTE_HELICITY_LOCAL_NO_GO_AND_CENTERED_ACTION_LOWER_TOLL_ONLY"]


class MathematicalPayload(_B199Model):
    parseval: ParsevalLedger
    triad: FourierTriadLedger
    moments: CenteredMomentLedger
    absolute_helicity: AbsoluteHelicityNoGoLedger
    fisher_action: FisherCenteredActionLedger
    doubling_toll: DoublingTollLedger
    truth: TruthBoundary


class B199AbsoluteHelicityCenteredActionCertificate(MathematicalPayload):
    schema_version: Literal["b199-absolute-helicity-centered-action-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B199 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B199Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B199EvidenceSummary(_B199Model):
    schema_version: Literal["b199-absolute-helicity-centered-action-no-go-summary-v1"]
    scope: Literal["absolute_helicity_local_no_go_and_centered_action_lower_toll_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal[
        "A_abs_endpoint_and_variation_are_locally_blind_while_I_N_over_x_is_bounded_by_"
        "4E_A_c_and_each_upward_x_doubling_costs_at_least_2log2_of_integrated_E_A_c_over_nu"
    ]
    next_gate: Literal[
        "upper_bound_cumulative_centered_action_over_selected_disjoint_x_doubling_episodes"
    ]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B199 summary artifact roles or paths drifted")
        return self


class B199Paths(_B199Model):
    root: Path


def _gadd(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] + right[0], left[1] + right[1]


def _gmul(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] * right[0] - left[1] * right[1], left[0] * right[1] + left[1] * right[0]


def _gscale(value: GaussianRational, scalar: Fraction) -> GaussianRational:
    return scalar * value[0], scalar * value[1]


def _gconjugate(value: GaussianRational) -> GaussianRational:
    return value[0], -value[1]


def _vadd(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gadd(left[0], right[0]),
        _gadd(left[1], right[1]),
        _gadd(left[2], right[2]),
    )


def _vscale(value: ExactVector, scalar: Fraction) -> ExactVector:
    return _gscale(value[0], scalar), _gscale(value[1], scalar), _gscale(value[2], scalar)


def _cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _gadd(_gmul(left[1], right[2]), _gscale(_gmul(left[2], right[1]), Fraction(-1))),
        _gadd(_gmul(left[2], right[0]), _gscale(_gmul(left[0], right[2]), Fraction(-1))),
        _gadd(_gmul(left[0], right[1]), _gscale(_gmul(left[1], right[0]), Fraction(-1))),
    )


def _real_conjugate_dot(left: ExactVector, right: ExactVector) -> Fraction:
    return sum(
        (_gmul(_gconjugate(a), b)[0] for a, b in zip(left, right, strict=True)),
        start=Fraction(),
    )


def _mode_dot(mode: Mode, vector: ExactVector) -> GaussianRational:
    result = (Fraction(), Fraction())
    for component, value in zip(mode, vector, strict=True):
        result = _gadd(result, _gscale(value, Fraction(component)))
    return result


def _mode_norm_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def _curl_mode(mode: Mode, vector: ExactVector) -> ExactVector:
    cross = _cross(
        (
            (Fraction(mode[0]), Fraction()),
            (Fraction(mode[1]), Fraction()),
            (Fraction(mode[2]), Fraction()),
        ),
        vector,
    )
    imaginary_unit = (Fraction(), Fraction(1))
    return (
        _gmul(imaginary_unit, cross[0]),
        _gmul(imaginary_unit, cross[1]),
        _gmul(imaginary_unit, cross[2]),
    )


def _project(mode: Mode, vector: ExactVector) -> ExactVector:
    norm_squared = _mode_norm_squared(mode)
    if norm_squared == 0:
        return vector
    coefficient = _mode_dot(mode, vector)
    correction = tuple(
        _gscale(coefficient, Fraction(component, norm_squared)) for component in mode
    )
    return _vadd(vector, _vscale((correction[0], correction[1], correction[2]), Fraction(-1)))


def exact_triad() -> ExactField:
    positive: ExactField = {
        (3, 0, 0): (
            (Fraction(), Fraction()),
            (Fraction(1), Fraction(3)),
            (Fraction(3), Fraction(-3)),
        ),
        (0, 4, 0): (
            (Fraction(-3), Fraction(-1)),
            (Fraction(), Fraction()),
            (Fraction(3), Fraction(-1)),
        ),
        (-3, -4, 0): (
            (Fraction(-84, 25), Fraction(8, 5)),
            (Fraction(63, 25), Fraction(-6, 5)),
            (Fraction(1), Fraction()),
        ),
    }
    result = dict(positive)
    for mode, vector in positive.items():
        opposite = (-mode[0], -mode[1], -mode[2])
        result[opposite] = (
            _gconjugate(vector[0]),
            _gconjugate(vector[1]),
            _gconjugate(vector[2]),
        )
    return result


def exact_nonlinearity(field: ExactField) -> ExactField:
    zero: ExactVector = (
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
    )
    convolutions: ExactField = {}
    for left_mode, left_vector in field.items():
        for right_mode, right_vector in field.items():
            output_mode = tuple(
                left_component + right_component
                for left_component, right_component in zip(left_mode, right_mode, strict=True)
            )
            exact_output_mode = (output_mode[0], output_mode[1], output_mode[2])
            contribution = _cross(left_vector, _curl_mode(right_mode, right_vector))
            convolutions[exact_output_mode] = _vadd(
                convolutions.get(exact_output_mode, zero), contribution
            )
    return {mode: _project(mode, vector) for mode, vector in convolutions.items()}


def _weighted_inner(left: ExactField, right: ExactField, power: int) -> Fraction:
    result = Fraction()
    for mode, left_vector in left.items():
        right_vector = right.get(mode)
        if right_vector is None:
            continue
        result += Fraction(_mode_norm_squared(mode) ** power) * _real_conjugate_dot(
            left_vector, right_vector
        )
    return result


def exact_centered_values() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    field = exact_triad()
    nonlinear = exact_nonlinearity(field)
    enstrophy = _weighted_inner(field, field, 1) / 2
    dissipation = _weighted_inner(field, field, 2)
    third_stokes = _weighted_inner(field, field, 3)
    stretching = _weighted_inner(field, nonlinear, 1)
    nonlinear_palinstrophy = _weighted_inner(field, nonlinear, 2)
    return enstrophy, dissipation, third_stokes, stretching, nonlinear_palinstrophy


def exact_absolute_helicity_values() -> tuple[Fraction, Fraction, Fraction]:
    field = exact_triad()
    nonlinear = exact_nonlinearity(field)
    absolute_helicity = Fraction()
    production = Fraction()
    dissipation = Fraction()
    for mode, vector in field.items():
        root = isqrt(_mode_norm_squared(mode))
        if root * root != _mode_norm_squared(mode):
            raise ValueError("B199 shell length must be integral")
        absolute_helicity += root * _real_conjugate_dot(vector, vector)
        production += 2 * root * _real_conjugate_dot(vector, nonlinear[mode])
        dissipation += root * _mode_norm_squared(mode) * _real_conjugate_dot(vector, vector)
    return absolute_helicity, production, dissipation


def exact_centered_action() -> Fraction:
    field = exact_triad()
    nonlinear = exact_nonlinearity(field)
    coefficient = STRETCHING / (2 * ENSTROPHY)
    zero: ExactVector = (
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
        (Fraction(), Fraction()),
    )
    centered = dict(nonlinear)
    for mode, vector in field.items():
        centered[mode] = _vadd(centered.get(mode, zero), _vscale(vector, -coefficient))
    return _weighted_inner(centered, centered, 1) / (DISSIPATION * ENSTROPHY)


def exact_fisher_action() -> Fraction:
    field = exact_triad()
    nonlinear = exact_nonlinearity(field)
    coefficient = STRETCHING / (2 * ENSTROPHY)
    result = Fraction()
    for mode, vector in field.items():
        centered = _vadd(nonlinear[mode], _vscale(vector, -coefficient))
        eigenvalue = _mode_norm_squared(mode)
        mode_mass = _real_conjugate_dot(vector, vector)
        probability = Fraction(eigenvalue) * mode_mass / (2 * ENSTROPHY)
        current = Fraction(eigenvalue) * _real_conjugate_dot(vector, centered) / ENSTROPHY
        result += current**2 / probability
    return result


def _validate_exact_constants() -> None:
    nonlinear = exact_nonlinearity(exact_triad())
    nonzero_outputs = sum(
        any(component != (Fraction(), Fraction()) for component in vector)
        for vector in nonlinear.values()
    )
    if len(nonlinear) != 19 or nonzero_outputs != 12:
        raise ValueError("B199 full nonlinear pair-sum support drifted")
    if exact_centered_values() != (
        ENSTROPHY,
        DISSIPATION,
        THIRD_STOKES,
        STRETCHING,
        NONLINEAR_PALINSTROPHY,
    ):
        raise ValueError("B199 exact triad reconstruction drifted")
    if X != DISSIPATION / (2 * ENSTROPHY):
        raise ValueError("B199 x drifted")
    if BETA != THIRD_STOKES / DISSIPATION:
        raise ValueError("B199 beta drifted")
    if VARIANCE != BETA - X or VARIANCE <= 0:
        raise ValueError("B199 variance drifted")
    expected_transfer = 2 * (NONLINEAR_PALINSTROPHY - X * STRETCHING) / DISSIPATION
    if CENTERED_TRANSFER != expected_transfer:
        raise ValueError("B199 centered transfer drifted")
    if exact_absolute_helicity_values() != (
        ABSOLUTE_HELICITY,
        ABSOLUTE_HELICITY_PRODUCTION,
        ABSOLUTE_HELICITY_DISSIPATION,
    ):
        raise ValueError("B199 absolute-helicity reconstruction drifted")
    tuned = 2 * ABSOLUTE_HELICITY_DISSIPATION / ABSOLUTE_HELICITY_PRODUCTION
    if TUNED_AMPLITUDE_OVER_VISCOSITY != tuned:
        raise ValueError("B199 tuned amplitude drifted")
    rate = TUNED_AMPLITUDE_OVER_VISCOSITY * CENTERED_TRANSFER - 2 * VARIANCE
    if LOG_X_RATE_OVER_VISCOSITY != rate or rate <= 0:
        raise ValueError("B199 positive log-x rate drifted")
    if exact_centered_action() != CENTERED_ACTION:
        raise ValueError("B199 centered action drifted")
    if exact_fisher_action() != FISHER_ACTION:
        raise ValueError("B199 Fisher action drifted")


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _parseval() -> ParsevalLedger:
    return ParsevalLedger(
        torus="T3=(R/2piZ)^3",
        fourier_series="u(x)=sum_k_u_k*exp(i*k_dot_x)",
        normalized_inner_product="inner_0=(2pi)^-3*integral_T3",
        repository_inner_product="inner_repo=integral_T3=(2pi)^3*inner_0",
        certified_moment_normalization="all_exact_E_D_Q3_S_T_Aabs_Pabs_Qabs_use_inner_0",
        centered_action_conversion="A_c_repo=A_c_normalized/(2pi)^3",
        ratio_invariance="x_beta_V_C_and_I_N_over_x<=4E*A_c_are_normalization_independent",
    )


def _triad() -> FourierTriadLedger:
    field = exact_triad()
    if any(_mode_dot(mode, vector) != (Fraction(), Fraction()) for mode, vector in field.items()):
        raise ValueError("B199 divergence-free identity drifted")
    _validate_exact_constants()
    return FourierTriadLedger(
        positive_modes="p=(3,0,0)_q=(0,4,0)_r=(-3,-4,0)_p+q+r=0",
        coefficients=("u_p=(0,1+3i,3-3i)_u_q=(-3-i,0,3-i)_u_r=(-84/25+8i/5,63/25-6i/5,1)"),
        reality="u_-k=conjugate(u_k)",
        divergence_free=True,
        planar_support="k3=0_for_every_active_mode",
        nonlinear_term="N_k=P_k*sum_(a+b=k)[u_a_cross(i*b_cross_u_b)]",
        nonlinear_pair_sum_mode_count=19,
        nonlinear_nonzero_output_mode_count=12,
        full_pair_sum_support_retained_for_norms=True,
        exact_convolution_reconstructed=True,
        globally_smooth_class=(
            "2D3C_horizontal_velocity_solves_2D_NSE_and_vertical_component_is_passively_advected"
        ),
    )


def _moments() -> CenteredMomentLedger:
    values = exact_centered_values()
    return CenteredMomentLedger(
        enstrophy=ExactRational.from_fraction(values[0]),
        dissipation=ExactRational.from_fraction(values[1]),
        third_stokes=ExactRational.from_fraction(values[2]),
        stretching=ExactRational.from_fraction(values[3]),
        nonlinear_palinstrophy=ExactRational.from_fraction(values[4]),
        x=ExactRational.from_fraction(X),
        beta=ExactRational.from_fraction(BETA),
        variance=ExactRational.from_fraction(VARIANCE),
        centered_transfer=ExactRational.from_fraction(CENTERED_TRANSFER),
    )


def _absolute_helicity() -> AbsoluteHelicityNoGoLedger:
    values = exact_absolute_helicity_values()
    return AbsoluteHelicityNoGoLedger(
        functional="A_abs(u)=inner_0(u,L^(1/2)u)=sum_k_abs(k)*abs(u_k)^2",
        base_value=ExactRational.from_fraction(values[0]),
        nonlinear_production=ExactRational.from_fraction(values[1]),
        viscous_dissipation_coefficient=ExactRational.from_fraction(values[2]),
        amplitude_family="initial_data=a*U",
        derivative="dA_abs/dt=a^2*(a*P_abs-2*nu*Q_abs)",
        tuned_amplitude_over_viscosity=ExactRational.from_fraction(TUNED_AMPLITUDE_OVER_VISCOSITY),
        tuned_derivative="dA_abs/dt_at_t0=0",
        log_x_rate_over_viscosity=ExactRational.from_fraction(LOG_X_RATE_OVER_VISCOSITY),
        strict_log_x_growth=True,
        local_endpoint_no_go=(
            "for_every_finite_K_log_x_growth_cannot_be_charged_to_K*abs(A_abs(t)-A_abs(0))_"
            "on_all_sufficiently_short_intervals_of_this_trajectory"
        ),
        local_total_variation_no_go=(
            "for_every_finite_K_log_x_growth_cannot_be_charged_to_K*Var_[0,t](A_abs)_"
            "on_all_sufficiently_short_intervals_of_this_trajectory"
        ),
        taylor_orders=("log(x(t)/x(0))=c*t+O(t^2)_endpoint_A_abs_change=O(t^2)_Var_A_abs=O(t^2)"),
        scope="local_obstruction_on_one_globally_smooth_2D3C_trajectory",
    )


def _fisher_action() -> FisherCenteredActionLedger:
    return FisherCenteredActionLedger(
        probability="p_k=lambda_k*abs(u_k)^2/(2E)",
        centered_nonlinearity="n=N-S*u/(2E)",
        tangent_current="j_k=lambda_k*Re(conjugate(u_k)_dot_n_k)/E",
        fisher_action="I_N=sum_(p_k>0)_j_k^2/p_k",
        identities="sum_j=0_sum_lambda*j=x*C_sum_(lambda-x)^2*p=x*V",
        cauchy_bound="(x*C)^2<=x*V*I_N",
        centered_action="A_c=inner_0(n,Ln)/(D*E)",
        centered_action_value_for_u=ExactRational.from_fraction(CENTERED_ACTION),
        fisher_action_value_for_u=ExactRational.from_fraction(FISHER_ACTION),
        fisher_over_x_value_for_u=ExactRational.from_fraction(FISHER_OVER_X),
        four_e_centered_action_value_for_u=ExactRational.from_fraction(FOUR_E_CENTERED_ACTION),
        pointwise_comparison="I_N/x<=4*E*A_c",
        example_comparison_strict=True,
        normalization_consistent=True,
    )


def _doubling_toll() -> DoublingTollLedger:
    return DoublingTollLedger(
        evolution_identity="d_log_x/dt=C-2*nu*V",
        upward_episode="x(t1)=2*x(t0)_and_x(t)>0_on_[t0,t1]",
        episode_variables="Y=nu*integral_V_dt_Z=nu^-1*integral_(I_N/x)_dt",
        time_cauchy="log(2)+2Y<=sqrt(Y*Z)",
        fisher_toll="Z>=8*log(2)",
        centered_action_toll="nu^-1*integral_E*A_c_dt>=2*log(2)",
        disjoint_episode_toll=(
            "N_disjoint_upward_doublings_cost_nu^-1*integral_E*A_c_dt>=2*N*log(2)"
        ),
        critical_scaling=(
            "under_u_lambda=lambda*u(lambda*x,lambda^2*t)_E_scales_lambda^4_"
            "A_c_scales_lambda^-2_dt_scales_lambda^-2_so_the_toll_is_invariant"
        ),
        missing_upper_bound=(
            "no_bound_on_cumulative_centered_action_over_selected_doubling_episodes_is_certified"
        ),
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_triad_arithmetic_certified=True,
        local_absolute_helicity_endpoint_no_go_certified=True,
        local_absolute_helicity_variation_no_go_certified=True,
        fisher_centered_action_comparison_certified=True,
        per_doubling_lower_toll_certified=True,
        cumulative_centered_action_upper_bound_certified=False,
        b195_trajectory_doubling_certified=False,
        all_data_continuation_certified=False,
        global_regularity_certified=False,
        clay_problem_solved=False,
        novelty_claimed=False,
        verdict="EXACT_ABSOLUTE_HELICITY_LOCAL_NO_GO_AND_CENTERED_ACTION_LOWER_TOLL_ONLY",
    )


def build_b199_absolute_helicity_centered_action_no_go() -> (
    B199AbsoluteHelicityCenteredActionCertificate
):
    payload = MathematicalPayload(
        parseval=_parseval(),
        triad=_triad(),
        moments=_moments(),
        absolute_helicity=_absolute_helicity(),
        fisher_action=_fisher_action(),
        doubling_toll=_doubling_toll(),
        truth=_truth(),
    )
    return B199AbsoluteHelicityCenteredActionCertificate(
        schema_version="b199-absolute-helicity-centered-action-no-go-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b199_summary(
    root: Path, evidence_paths: tuple[Path, Path, Path, Path, Path, Path]
) -> B199EvidenceSummary:
    certificate = B199AbsoluteHelicityCenteredActionCertificate.model_validate_json(
        evidence_paths[-2].read_text(), strict=True
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "research_record",
        "evidence_readme",
        "certificate",
        "test",
    )
    artifacts = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, evidence_paths, strict=True)
    )
    return B199EvidenceSummary(
        schema_version="b199-absolute-helicity-centered-action-no-go-summary-v1",
        scope="absolute_helicity_local_no_go_and_centered_action_lower_toll_only",
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
        mathematical_sha256=certificate.mathematical_sha256,
        conclusion=(
            "A_abs_endpoint_and_variation_are_locally_blind_while_I_N_over_x_is_bounded_by_"
            "4E_A_c_and_each_upward_x_doubling_costs_at_least_2log2_of_integrated_E_A_c_over_nu"
        ),
        next_gate=(
            "upper_bound_cumulative_centered_action_over_selected_disjoint_x_doubling_episodes"
        ),
        truth_boundary=certificate.truth,
    )


def verify_b199_summary(paths: B199Paths, summary_path: Path) -> B199EvidenceSummary:
    summary = B199EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B199 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B199 summary artifact digest mismatch: {artifact.role}")
    certificate = B199AbsoluteHelicityCenteredActionCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B199 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B199 summary truth boundary mismatch")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("research", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b199_absolute_helicity_centered_action_no_go()
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b199_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b199_absolute_helicity_centered_action_no_go.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b199_summary(B199Paths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
