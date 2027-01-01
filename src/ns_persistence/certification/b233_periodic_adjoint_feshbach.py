from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227

type ExactScalar = Fraction
type ExactComplexScalar = tuple[ExactScalar, ExactScalar]
type LowFourierMode = tuple[int, int]

DELTA = Fraction(1, 100)
PLANAR_AMPLITUDE = DELTA**2
LOW_RESPONSE_AMPLITUDE = DELTA**3
BETA = DELTA**4
SPECTRAL_VALUE = Fraction(5, 2)
NEXT_LAPLACE_EIGENVALUE = Fraction(4)
HIGH_GAP = NEXT_LAPLACE_EIGENVALUE - SPECTRAL_VALUE
HIGH_INVERSE_FACTOR = 1 / HIGH_GAP
LOW_MODES: tuple[LowFourierMode, ...] = (
    (-1, 0),
    (0, -1),
    (0, 1),
    (1, 0),
    (-1, -1),
    (-1, 1),
    (1, -1),
    (1, 1),
)
LOW_COMPLEX_DIMENSION = 8
LOW_PHYSICAL_REAL_DIMENSION = 8
COSINE_BLOCK_REAL_DIMENSION = 5
SINE_BLOCK_REAL_DIMENSION = 3

EXAMPLE_CROSS_NORM = Fraction(3)
EXAMPLE_RESIDUAL_NORM = Fraction(1, 100)
EXAMPLE_BETA = Fraction(1, 10)
EXAMPLE_APPROXIMATE_SINGULAR_LOWER = Fraction(1, 2)

VERDICT: Literal["PERIODIC_ADJOINT_INFINITE_TO_FINITE_REDUCTION_CERTIFIED"] = (
    "PERIODIC_ADJOINT_INFINITE_TO_FINITE_REDUCTION_CERTIFIED"
)

LOGGER = logging.getLogger(__name__)


class FeshbachGateError(ArithmeticError):
    pass


class _B233Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class LowModeLedger(_B233Model):
    y_frequency: b227.SignedInteger
    z_frequency: b227.SignedInteger
    laplace_eigenvalue: b227.PositiveInteger

    @model_validator(mode="after")
    def eigenvalue_reconstructs(self: Self) -> Self:
        expected = self.y_frequency**2 + self.z_frequency**2
        if self.laplace_eigenvalue != expected:
            raise ValueError("the low-mode Laplace eigenvalue is inconsistent")
        if not 0 < expected < SPECTRAL_VALUE:
            raise ValueError("the mode is outside the strict low spectral space")
        return self


class CanonicalScalingLedger(_B233Model):
    delta: b227.ExactRational
    planar_amplitude: b227.ExactRational
    low_response_amplitude: b227.ExactRational
    beta: b227.ExactRational
    spectral_value: b227.ExactRational
    leading_advection_order: Literal["delta^2"]
    elliptic_order: Literal["delta^4"]
    beta_dominant_neumann_series_available: Literal[False]

    @model_validator(mode="after")
    def canonical_relations_hold(self: Self) -> Self:
        delta = self.delta.as_fraction()
        if delta != DELTA:
            raise ValueError("B233 requires the canonical positive delta=1/100")
        if self.planar_amplitude.as_fraction() != delta**2:
            raise ValueError("B233 requires the planar amplitude delta^2")
        if self.low_response_amplitude.as_fraction() != delta**3:
            raise ValueError("B233 requires the low response delta^3")
        if self.beta.as_fraction() != delta**4:
            raise ValueError("B233 requires beta=delta^4")
        if self.spectral_value.as_fraction() != SPECTRAL_VALUE:
            raise ValueError("B233 requires lambda=5/2")
        return self


class OperatorLedger(_B233Model):
    ambient_space: Literal["complex_L2_mean_zero_on_the_normalized_two_torus"]
    real_physical_subspace: Literal["fixed_points_of_Fourier_conjugation"]
    domain: Literal["H2_intersect_L2_mean_zero"]
    theorem_hypothesis_status: Literal[
        "assumed_hypotheses_for_the_abstract_operator_theorem_not_verified_current_profile_data"
    ]
    assumed_coefficient_hypotheses: Literal["q_is_real_C_infinity_periodic_and_divergence_free"]
    divergence_free_hypothesis: Literal["partial_y_V+partial_z_Q=0"]
    assumed_reflection_block_hypothesis: Literal[
        "the_B225_profile_has_Q_-p=Q_p_real_so_Q_is_y_even_and_V_is_y_odd"
    ]
    reflection_block_conclusion: Literal["L_beta_preserves_the_cosine_even_y_and_sine_odd_y_blocks"]
    transport: Literal["A_q=V*partial_y+Q*partial_z"]
    diffusion_shift: Literal["D=-Delta-lambda"]
    forward_operator: Literal["P_beta=A_q+beta*D"]
    adjoint_operator: Literal["L_beta=-A_q+beta*D"]
    forward_source: Literal["F_ext=-fprime*Q-P_beta*H_seed"]
    forward_solvability_condition: Literal[
        "P_beta*H=F_ext_solvable_implies_every_psi_in_kernel_L_beta_has_inner_product(psi,F_ext)=0"
    ]
    fredholm_statement: Literal[
        "for_beta_nonzero_and_smooth_q_L_beta_is_closed_elliptic_compact_resolvent_and_index_zero"
    ]


class ProjectedCoercivityLedger(_B233Model):
    projection: Literal["P_spans_exactly_the_modes_0<|k|^2<5/2"]
    low_modes: tuple[
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
        LowModeLedger,
    ]
    low_complex_dimension: b227.PositiveInteger
    low_physical_real_dimension: b227.PositiveInteger
    cosine_block_real_dimension: b227.PositiveInteger
    sine_block_real_dimension: b227.PositiveInteger
    cosine_block_includes_y_mean_shell: Literal[True]
    next_laplace_eigenvalue: b227.ExactRational
    high_gap: b227.ExactRational
    compressed_tail_accretivity: Literal["real_inner(u,Bu)>=beta*(3/2)*||u||2"]
    compressed_tail_inverse_bound: Literal["||B^-1||<=2/(3*beta)"]
    inverse_factor_before_beta: b227.ExactRational

    @model_validator(mode="after")
    def census_and_gap_reconstruct(self: Self) -> Self:
        observed_modes = tuple((mode.y_frequency, mode.z_frequency) for mode in self.low_modes)
        if observed_modes != LOW_MODES:
            raise ValueError("the B233 low Fourier census drifted")
        expected_dimensions = (
            LOW_COMPLEX_DIMENSION,
            LOW_PHYSICAL_REAL_DIMENSION,
            COSINE_BLOCK_REAL_DIMENSION,
            SINE_BLOCK_REAL_DIMENSION,
        )
        observed_dimensions = (
            self.low_complex_dimension,
            self.low_physical_real_dimension,
            self.cosine_block_real_dimension,
            self.sine_block_real_dimension,
        )
        if observed_dimensions != expected_dimensions:
            raise ValueError("the B233 low-space dimension split drifted")
        next_eigenvalue = self.next_laplace_eigenvalue.as_fraction()
        if next_eigenvalue != NEXT_LAPLACE_EIGENVALUE:
            raise ValueError("the next Laplace eigenvalue drifted")
        if self.high_gap.as_fraction() != next_eigenvalue - SPECTRAL_VALUE:
            raise ValueError("the compressed-tail spectral gap drifted")
        if self.inverse_factor_before_beta.as_fraction() != 1 / self.high_gap.as_fraction():
            raise ValueError("the compressed-tail inverse factor drifted")
        return self


class FeshbachReductionLedger(_B233Model):
    block_definitions: Literal["K=Q*A_q*P_and_B=Q*L_beta*Q=beta*D_Q-Q*A_q*Q_with_P*A_q*Q=-K^star"]
    exact_feshbach_operator: Literal["F=beta*D_P-P*A_q*P-P*A_q*Q*B^-1*Q*A_q*P"]
    exact_kernel_equivalence: Literal["kernel_L_beta_is_isomorphic_to_kernel_F"]
    exact_invertibility_equivalence: Literal["L_beta_is_invertible_if_and_only_if_F_is_invertible"]
    galerkin_response: Literal["Y_N_is_a_finite_rank_approximation_to_B^-1*K"]
    operator_residual: Literal["E_N=K-B*Y_N"]
    approximate_feshbach_operator: Literal["F_N=beta*D_P-P*A_q*P-P*A_q*Q*Y_N"]
    response_error_bound: Literal["||B^-1*K-Y_N||<=||E_N||/(beta*gamma)"]
    feshbach_defect_bound: Literal["||F-F_N||<=||K||*||E_N||/(beta*gamma)"]
    strict_gate: Literal[
        "sigma_min_lower(F_N)>||K||*||E_N||/(beta*gamma)_implies_full_invertibility"
    ]
    crude_gate: Literal["sigma_min(P*L_beta*P)>||D_Q^-1/2*Q*L_beta*P||^2/beta_is_sufficient_only"]
    finite_determinant_alone_is_a_certificate: Literal[False]


class FeshbachGateExample(_B233Model):
    role: Literal["exact_arithmetic_demonstrator_not_a_current_profile_computation"]
    cross_norm_upper: b227.ExactRational
    residual_norm_upper: b227.ExactRational
    beta_lower: b227.ExactRational
    high_gap_lower: b227.ExactRational
    approximate_singular_value_lower: b227.ExactRational
    feshbach_defect_upper: b227.ExactRational
    certified_exact_singular_value_lower: b227.ExactRational

    @model_validator(mode="after")
    def gate_reconstructs(self: Self) -> Self:
        cross_norm = self.cross_norm_upper.as_fraction()
        residual_norm = self.residual_norm_upper.as_fraction()
        beta = self.beta_lower.as_fraction()
        high_gap = self.high_gap_lower.as_fraction()
        approximate_lower = self.approximate_singular_value_lower.as_fraction()
        expected_defect = feshbach_defect_upper_bound(
            cross_norm,
            residual_norm,
            beta,
            high_gap,
        )
        if self.feshbach_defect_upper.as_fraction() != expected_defect:
            raise ValueError("the demonstrator Feshbach defect drifted")
        expected_lower = certified_feshbach_lower_bound(
            approximate_lower,
            cross_norm,
            residual_norm,
            beta,
            high_gap,
        )
        if self.certified_exact_singular_value_lower.as_fraction() != expected_lower:
            raise ValueError("the demonstrator Feshbach margin drifted")
        return self


class TruthBoundary(_B233Model):
    adjoint_sign_and_domain_proved: Literal[True]
    exact_low_mode_census_proved: Literal[True]
    compressed_infinite_tail_inverse_proved: Literal[True]
    exact_feshbach_equivalence_proved: Literal[True]
    rigorous_galerkin_residual_gate_proved: Literal[True]
    current_profile_operator_hypotheses_verified: Literal[False]
    explicit_smooth_finite_width_profile_selected: Literal[False]
    current_profile_fourier_tail_enclosed: Literal[False]
    current_profile_feshbach_matrix_enclosed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    planar_equations_closed: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B233Mathematics(_B233Model):
    scaling: CanonicalScalingLedger
    operator: OperatorLedger
    coercivity: ProjectedCoercivityLedger
    feshbach: FeshbachReductionLedger
    gate_example: FeshbachGateExample
    truth: TruthBoundary


class B233PeriodicAdjointFeshbachCertificate(_B233Model):
    schema_version: Literal["b233-periodic-adjoint-feshbach-v1"]
    verdict: Literal["PERIODIC_ADJOINT_INFINITE_TO_FINITE_REDUCTION_CERTIFIED"]
    mathematics: B233Mathematics
    mathematical_sha256: b227.Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.mathematics.model_dump_json().encode()).hexdigest()
        if observed != self.mathematical_sha256:
            raise ValueError("the B233 mathematical digest does not reconstruct")
        return self


class B233Summary(_B233Model):
    schema_version: Literal["b233-periodic-adjoint-feshbach-summary-v1"]
    verdict: Literal["PERIODIC_ADJOINT_INFINITE_TO_FINITE_REDUCTION_CERTIFIED"]
    mathematical_sha256: b227.Sha256Digest
    scope: Literal["abstract_periodic_adjoint_reduction_without_current_profile_decision"]
    current_adjoint_kernel_decided: Literal[False]
    clay_problem_solved: Literal[False]


def _exact(value: ExactScalar) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(value)


def high_block_inverse_bound(beta: ExactScalar, high_gap: ExactScalar) -> ExactScalar:
    if beta <= 0:
        raise FeshbachGateError("beta must be strictly positive")
    if high_gap <= 0:
        raise FeshbachGateError("the high spectral gap must be strictly positive")
    return 1 / (beta * high_gap)


def adjoint_advection_fourier_entry(
    input_y_frequency: b227.SignedInteger,
    input_z_frequency: b227.SignedInteger,
    planar_y_shift: b227.SignedInteger,
    planar_z_shift: b227.SignedInteger,
    vertical_coefficient: ExactComplexScalar,
) -> ExactComplexScalar:
    if planar_y_shift == 0:
        raise ValueError("the displayed incompressible planar block requires a nonzero y shift")
    transport_multiplier = input_z_frequency - Fraction(
        input_y_frequency * planar_z_shift,
        planar_y_shift,
    )
    return (
        transport_multiplier * vertical_coefficient[1],
        -transport_multiplier * vertical_coefficient[0],
    )


def feshbach_defect_upper_bound(
    cross_norm_upper: ExactScalar,
    residual_norm_upper: ExactScalar,
    beta_lower: ExactScalar,
    high_gap_lower: ExactScalar,
) -> ExactScalar:
    if cross_norm_upper < 0 or residual_norm_upper < 0:
        raise FeshbachGateError("operator norm bounds must be nonnegative")
    return (
        cross_norm_upper
        * residual_norm_upper
        * high_block_inverse_bound(beta_lower, high_gap_lower)
    )


def certified_feshbach_lower_bound(
    approximate_singular_value_lower: ExactScalar,
    cross_norm_upper: ExactScalar,
    residual_norm_upper: ExactScalar,
    beta_lower: ExactScalar,
    high_gap_lower: ExactScalar,
) -> ExactScalar:
    if approximate_singular_value_lower <= 0:
        raise FeshbachGateError("the approximate singular-value lower bound must be positive")
    defect = feshbach_defect_upper_bound(
        cross_norm_upper,
        residual_norm_upper,
        beta_lower,
        high_gap_lower,
    )
    lower_bound = approximate_singular_value_lower - defect
    if lower_bound <= 0:
        raise FeshbachGateError("the strict infinite-dimensional Feshbach gate did not close")
    return lower_bound


def _low_mode_ledger(mode: LowFourierMode) -> LowModeLedger:
    y_frequency, z_frequency = mode
    return LowModeLedger(
        y_frequency=y_frequency,
        z_frequency=z_frequency,
        laplace_eigenvalue=y_frequency**2 + z_frequency**2,
    )


def _low_mode_census() -> tuple[
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
    LowModeLedger,
]:
    return (
        _low_mode_ledger(LOW_MODES[0]),
        _low_mode_ledger(LOW_MODES[1]),
        _low_mode_ledger(LOW_MODES[2]),
        _low_mode_ledger(LOW_MODES[3]),
        _low_mode_ledger(LOW_MODES[4]),
        _low_mode_ledger(LOW_MODES[5]),
        _low_mode_ledger(LOW_MODES[6]),
        _low_mode_ledger(LOW_MODES[7]),
    )


def _mathematical_digest(mathematics: B233Mathematics) -> b227.Sha256Digest:
    return hashlib.sha256(mathematics.model_dump_json().encode()).hexdigest()


def build_b233_periodic_adjoint_feshbach_certificate() -> B233PeriodicAdjointFeshbachCertificate:
    example_defect = feshbach_defect_upper_bound(
        EXAMPLE_CROSS_NORM,
        EXAMPLE_RESIDUAL_NORM,
        EXAMPLE_BETA,
        HIGH_GAP,
    )
    example_lower = certified_feshbach_lower_bound(
        EXAMPLE_APPROXIMATE_SINGULAR_LOWER,
        EXAMPLE_CROSS_NORM,
        EXAMPLE_RESIDUAL_NORM,
        EXAMPLE_BETA,
        HIGH_GAP,
    )
    mathematics = B233Mathematics(
        scaling=CanonicalScalingLedger(
            delta=_exact(DELTA),
            planar_amplitude=_exact(PLANAR_AMPLITUDE),
            low_response_amplitude=_exact(LOW_RESPONSE_AMPLITUDE),
            beta=_exact(BETA),
            spectral_value=_exact(SPECTRAL_VALUE),
            leading_advection_order="delta^2",
            elliptic_order="delta^4",
            beta_dominant_neumann_series_available=False,
        ),
        operator=OperatorLedger(
            ambient_space="complex_L2_mean_zero_on_the_normalized_two_torus",
            real_physical_subspace="fixed_points_of_Fourier_conjugation",
            domain="H2_intersect_L2_mean_zero",
            theorem_hypothesis_status=(
                "assumed_hypotheses_for_the_abstract_operator_theorem_not_verified_current_profile_data"
            ),
            assumed_coefficient_hypotheses=("q_is_real_C_infinity_periodic_and_divergence_free"),
            divergence_free_hypothesis="partial_y_V+partial_z_Q=0",
            assumed_reflection_block_hypothesis=(
                "the_B225_profile_has_Q_-p=Q_p_real_so_Q_is_y_even_and_V_is_y_odd"
            ),
            reflection_block_conclusion=(
                "L_beta_preserves_the_cosine_even_y_and_sine_odd_y_blocks"
            ),
            transport="A_q=V*partial_y+Q*partial_z",
            diffusion_shift="D=-Delta-lambda",
            forward_operator="P_beta=A_q+beta*D",
            adjoint_operator="L_beta=-A_q+beta*D",
            forward_source="F_ext=-fprime*Q-P_beta*H_seed",
            forward_solvability_condition=(
                "P_beta*H=F_ext_solvable_implies_every_psi_in_kernel_L_beta_has_inner_product(psi,F_ext)=0"
            ),
            fredholm_statement=(
                "for_beta_nonzero_and_smooth_q_L_beta_is_closed_elliptic_compact_resolvent_and_index_zero"
            ),
        ),
        coercivity=ProjectedCoercivityLedger(
            projection="P_spans_exactly_the_modes_0<|k|^2<5/2",
            low_modes=_low_mode_census(),
            low_complex_dimension=LOW_COMPLEX_DIMENSION,
            low_physical_real_dimension=LOW_PHYSICAL_REAL_DIMENSION,
            cosine_block_real_dimension=COSINE_BLOCK_REAL_DIMENSION,
            sine_block_real_dimension=SINE_BLOCK_REAL_DIMENSION,
            cosine_block_includes_y_mean_shell=True,
            next_laplace_eigenvalue=_exact(NEXT_LAPLACE_EIGENVALUE),
            high_gap=_exact(HIGH_GAP),
            compressed_tail_accretivity="real_inner(u,Bu)>=beta*(3/2)*||u||2",
            compressed_tail_inverse_bound="||B^-1||<=2/(3*beta)",
            inverse_factor_before_beta=_exact(HIGH_INVERSE_FACTOR),
        ),
        feshbach=FeshbachReductionLedger(
            block_definitions=("K=Q*A_q*P_and_B=Q*L_beta*Q=beta*D_Q-Q*A_q*Q_with_P*A_q*Q=-K^star"),
            exact_feshbach_operator=("F=beta*D_P-P*A_q*P-P*A_q*Q*B^-1*Q*A_q*P"),
            exact_kernel_equivalence="kernel_L_beta_is_isomorphic_to_kernel_F",
            exact_invertibility_equivalence="L_beta_is_invertible_if_and_only_if_F_is_invertible",
            galerkin_response="Y_N_is_a_finite_rank_approximation_to_B^-1*K",
            operator_residual="E_N=K-B*Y_N",
            approximate_feshbach_operator="F_N=beta*D_P-P*A_q*P-P*A_q*Q*Y_N",
            response_error_bound="||B^-1*K-Y_N||<=||E_N||/(beta*gamma)",
            feshbach_defect_bound="||F-F_N||<=||K||*||E_N||/(beta*gamma)",
            strict_gate=(
                "sigma_min_lower(F_N)>||K||*||E_N||/(beta*gamma)_implies_full_invertibility"
            ),
            crude_gate=("sigma_min(P*L_beta*P)>||D_Q^-1/2*Q*L_beta*P||^2/beta_is_sufficient_only"),
            finite_determinant_alone_is_a_certificate=False,
        ),
        gate_example=FeshbachGateExample(
            role="exact_arithmetic_demonstrator_not_a_current_profile_computation",
            cross_norm_upper=_exact(EXAMPLE_CROSS_NORM),
            residual_norm_upper=_exact(EXAMPLE_RESIDUAL_NORM),
            beta_lower=_exact(EXAMPLE_BETA),
            high_gap_lower=_exact(HIGH_GAP),
            approximate_singular_value_lower=_exact(EXAMPLE_APPROXIMATE_SINGULAR_LOWER),
            feshbach_defect_upper=_exact(example_defect),
            certified_exact_singular_value_lower=_exact(example_lower),
        ),
        truth=TruthBoundary(
            adjoint_sign_and_domain_proved=True,
            exact_low_mode_census_proved=True,
            compressed_infinite_tail_inverse_proved=True,
            exact_feshbach_equivalence_proved=True,
            rigorous_galerkin_residual_gate_proved=True,
            current_profile_operator_hypotheses_verified=False,
            explicit_smooth_finite_width_profile_selected=False,
            current_profile_fourier_tail_enclosed=False,
            current_profile_feshbach_matrix_enclosed=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            planar_equations_closed=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B233PeriodicAdjointFeshbachCertificate(
        schema_version="b233-periodic-adjoint-feshbach-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=_mathematical_digest(mathematics),
    )


def build_b233_summary(
    certificate: B233PeriodicAdjointFeshbachCertificate,
) -> B233Summary:
    return B233Summary(
        schema_version="b233-periodic-adjoint-feshbach-summary-v1",
        verdict=certificate.verdict,
        mathematical_sha256=certificate.mathematical_sha256,
        scope="abstract_periodic_adjoint_reduction_without_current_profile_decision",
        current_adjoint_kernel_decided=False,
        clay_problem_solved=False,
    )


def write_b233_outputs(certificate_output: Path, summary_output: Path) -> None:
    certificate = build_b233_periodic_adjoint_feshbach_certificate()
    summary = build_b233_summary(certificate)
    certificate_output.parent.mkdir(parents=True, exist_ok=True)
    summary_output.parent.mkdir(parents=True, exist_ok=True)
    certificate_output.write_text(certificate.model_dump_json(indent=2) + "\n", encoding="utf-8")
    summary_output.write_text(summary.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info(
        "wrote B233 certificate=%s summary=%s digest=%s",
        certificate_output,
        summary_output,
        certificate.mathematical_sha256,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the exact B233 periodic-adjoint Feshbach certificate."
    )
    parser.add_argument("certificate_output", type=Path)
    parser.add_argument("summary_output", type=Path)
    arguments = parser.parse_args()
    write_b233_outputs(arguments.certificate_output, arguments.summary_output)


if __name__ == "__main__":
    main()
