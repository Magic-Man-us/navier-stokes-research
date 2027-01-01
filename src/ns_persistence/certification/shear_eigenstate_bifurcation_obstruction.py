from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Final, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type ExactComplexScalar = tuple[Fraction, Fraction]
type ExactComplexVector = tuple[ExactComplexScalar, ExactComplexScalar, ExactComplexScalar]
type ExactMode = tuple[int, int, int]
type ExactFieldEntry = tuple[ExactMode, ExactComplexVector]
type ExactField = tuple[ExactFieldEntry, ...]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]
JSON_INDENT: Final[int] = 2

VERDICT: Literal["EXACT_FIRST_ORDER_SHEAR_BIFURCATION_OBSTRUCTION_ONLY"] = (
    "EXACT_FIRST_ORDER_SHEAR_BIFURCATION_OBSTRUCTION_ONLY"
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_eigenstate_bifurcation_obstruction.py",
    ),
    ("proof", "proofs/b207-shear-eigenstate-bifurcation-obstruction.md"),
    ("research_record", "research/b207-shear-eigenstate-bifurcation-obstruction.md"),
    (
        "evidence_readme",
        "research/runs/b207-shear-eigenstate-bifurcation-obstruction/README.md",
    ),
    (
        "certificate",
        "research/runs/b207-shear-eigenstate-bifurcation-obstruction/b207-certificate.json",
    ),
    ("test", "tests/test_b207_shear_eigenstate_bifurcation_obstruction.py"),
)

ZERO_COMPLEX: ExactComplexScalar = (Fraction(), Fraction())
ZERO_VECTOR: ExactComplexVector = (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)


class _B207Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B207Model):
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


class ExactComplex(_B207Model):
    real: ExactRational
    imaginary: ExactRational

    @classmethod
    def from_scalar(cls, value: ExactComplexScalar) -> Self:
        return cls(
            real=ExactRational.from_fraction(value[0]),
            imaginary=ExactRational.from_fraction(value[1]),
        )

    def as_scalar(self) -> ExactComplexScalar:
        return self.real.as_fraction(), self.imaginary.as_fraction()


class ExactComplexVector3(_B207Model):
    first: ExactComplex
    second: ExactComplex
    third: ExactComplex

    @classmethod
    def from_vector(cls, value: ExactComplexVector) -> Self:
        return cls(
            first=ExactComplex.from_scalar(value[0]),
            second=ExactComplex.from_scalar(value[1]),
            third=ExactComplex.from_scalar(value[2]),
        )

    def as_vector(self) -> ExactComplexVector:
        return self.first.as_scalar(), self.second.as_scalar(), self.third.as_scalar()


class ExactMode3(_B207Model):
    first: SignedInteger
    second: SignedInteger
    third: SignedInteger

    @classmethod
    def from_mode(cls, value: ExactMode) -> Self:
        return cls(first=value[0], second=value[1], third=value[2])

    def as_mode(self) -> ExactMode:
        return self.first, self.second, self.third


class FourierCoefficient(_B207Model):
    mode: ExactMode3
    value: ExactComplexVector3

    @classmethod
    def from_entry(cls, entry: ExactFieldEntry) -> Self:
        return cls(
            mode=ExactMode3.from_mode(entry[0]),
            value=ExactComplexVector3.from_vector(entry[1]),
        )

    def as_entry(self) -> ExactFieldEntry:
        return self.mode.as_mode(), self.value.as_vector()


class SettingLedger(_B207Model):
    equation: Literal[
        "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_L=-Delta_"
        "lambda(v)=E/H=inner(v,Lv)/inner(v,v)"
    ]
    domain: Literal["standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields"]
    base_shear: Literal["v0=f(z)*e1_with_real_smooth_mean_zero_nonzero_multishell_f_and_N(v0)=0"]
    horizontal_projection: Literal[
        "Pi0_is_average_over_x_y_equivalently_projection_to_horizontal_wavevector_zero"
    ]


class LinearizationLedger(_B207Model):
    derivative: Literal["DN(v0)h=-P*(f*partial_x(h)+h_3*f_prime*e1)"]
    horizontal_preservation: Literal[
        "multiplication_by_f_or_f_prime_and_Leray_projection_preserve_horizontal_wavevector"
    ]
    zero_block_structure: Literal[
        "Pi0_h_is_mean_zero_divergence_free_so_its_vertical_component_is_zero_"
        "and_Pi0_h_is_a_horizontal_shear_depending_only_on_z"
    ]
    exact_projection: Literal["Pi0*DN(v0)h=0_for_every_mean_zero_divergence_free_h"]
    full_pde_not_galerkin: Literal[True]


class MultishellLedger(_B207Model):
    rayleigh_quotient: Literal["lambda0=sum_n_n^2*abs(f_n)^2/sum_n_abs(f_n)^2"]
    defect_coefficients: Literal["(g0)_n=(n^2-lambda0)*f_n*e1"]
    nonzero_equivalence: Literal[
        "g0=(L-lambda0)*v0_is_zero_iff_every_active_vertical_mode_lies_on_one_Stokes_shell"
    ]
    multishell_consequence: Literal["multishell_f_implies_g0_nonzero"]
    parseval_factor_cancels: Literal[True]


class DerivativeRangeLedger(_B207Model):
    full_derivative: Literal["DF_(v0,0)[h,b]=DN(v0)h-b*g0"]
    missing_parameter_direction: Literal["g0_is_not_in_Range(DN(v0))"]
    branch_tangent: Literal[
        "every_C1_solution_curve_v(epsilon),beta(epsilon)_through_(v0,0)_has_beta_prime(0)=0"
    ]
    horizontal_zero_range: Literal["Pi0*Range(DF_(v0,0))=span(g0)_while_Pi0*Range(DN(v0))={0}"]
    infinite_cokernel: Literal[
        "even_in_the_natural_v0_orthogonal_codomain_all_mean_zero_psi(z)*e2_"
        "give_horizontal_zero_directions_beyond_span(g0)"
    ]
    derivative_surjective: Literal[False]
    standard_implicit_function_transversality_certified: Literal[False]


class LocalQuadraticLedger(_B207Model):
    regularity: Literal[
        "fix_s>3/2_take_v0_in_H^(s+2)_sigma_and_F_from_a_nonzero_H^(s+2)_sigma_"
        "neighborhood_to_H^s_sigma"
    ]
    decomposition: Literal["w=v-v0_w_perp=(I-Pi0)*w"]
    exact_projection: Literal[
        "Pi0*N(v0+w)=Pi0*N(w)=Pi0*N(w_perp)_because_all_cross_terms_keep_nonzero_horizontal_wavevector"
    ]
    normalized_functional: Literal["ell(y)=inner(Pi0*y,g0)/norm(g0)^2_has_ell(g0)=1"]
    local_denominator: Literal[
        "by_continuity_shrink_the_neighborhood_so_abs(ell((L-lambda(v))*v))>=1/2"
    ]
    bilinear_bound: Literal["there_is_C_s_v0_with_abs(ell(N(q)))<=C_s_v0*norm(q,H^(s+2))^2"]
    conclusion: Literal[
        "every_exact_nearby_eigenstate_satisfies_abs(beta)<=2*C_s_v0*norm(w_perp,H^(s+2))^2"
    ]
    no_uniform_constant_claimed: Literal[True]


class SecondOrderLedger(_B207Model):
    expansions: Literal["v=v0+epsilon*h+epsilon^2*k+o(epsilon^2)_beta=b*epsilon^2+o(epsilon^2)"]
    first_order_gate: Literal["DN(v0)h=0"]
    full_second_order_gate: Literal["DN(v0)k+N(h)=b*g0"]
    projected_gate: Literal["Pi0*N(h)=b*g0"]
    necessary_not_sufficient: Literal[True]


class FourierGateLedger(_B207Model):
    vertical_output: Literal["K_n=(0,0,n)_with_n_nonzero"]
    exact_ordered_formula: Literal["(Pi0*N(h))_(K_n)=-i*n*sum_(p+q=K_n)_(h_p)_3*(h_q)_horizontal"]
    opposite_horizontal_pairs: Literal[
        "every_contributing_pair_has_opposite_horizontal_wavevectors"
    ]
    component_gate: Literal[
        "-i*n*sum_(a,j)_(h_(a,j))_3*(h_(-a,n-j))_horizontal=b*(n^2-lambda0)*f_n*e1"
    ]
    absent_and_transverse_outputs: Literal[
        "the_e2_component_and_every_vertical_output_absent_from_g0_must_cancel"
    ]
    parseval_or_volume_factor: Literal["none_in_the_Fourier_coefficient_identity"]


class RayleighKernelLedger(_B207Model):
    horizontal_block: Literal[
        "for_horizontal_mode_(xi,eta)_with_xi_nonzero_write_kappa^2=xi^2+eta^2"
    ]
    necessary_equation: Literal[
        "the_vertical_component_W_of_DN(v0)h=0_satisfies_"
        "f*(W_second-kappa^2*W)-f_second*W=0_periodically"
    ]
    zero_streamwise_boundary: Literal[
        "the_xi=0_block_is_separate_and_is_not_claimed_to_obey_this_Rayleigh_equation"
    ]
    next_gate: Literal[
        "find_a_nonhorizontal_h_in_kernel(DN(v0))_then_solve_the_projected_and_"
        "complement_second_order_range_equations"
    ]


class ScalingLedger(_B207Model):
    amplitude: Literal[
        "for_c>0_lambda(c*v)=lambda(v)_N(c*v)=c^2*N(v)_m(c*v)=c*m(v)_"
        "and_F(c*v,c*beta)=c^2*F(v,beta)"
    ]
    equality_interval: Literal["B204_equality_interval_requires_beta=2nu"]
    branch_viscosity: Literal[
        "beta=b*epsilon^2+o(epsilon^2)_with_b_positive_implies_nu=(b/2)*epsilon^2+o(epsilon^2)"
    ]
    b205_boundary: Literal[
        "B205_lower_viscosity_saturation_is_compatible_with_beta_tending_to_zero_"
        "but_is_not_evidence_for_a_branch"
    ]
    b205_slice_difference: Literal[
        "B205_fixed_shell_2_mass_slice_does_not_contain_the_coordinate_shear_"
        "whose_vertical_shells_are_perfect_squares"
    ]


class SingleShellExceptionLedger(_B207Model):
    statement: Literal["if_f_is_single_shell_then_g0=0_and_F(v0,beta)=0_for_every_beta"]
    multishell_hypothesis_essential: Literal[True]


class ExactWitnessLedger(_B207Model):
    interpretation: Literal[
        "one_common_exact_two_shell_shear_and_quadratic_forcing_witness_"
        "whose_perturbation_is_certified_not_to_be_a_kernel_tangent"
    ]
    base_field: tuple[
        FourierCoefficient, FourierCoefficient, FourierCoefficient, FourierCoefficient
    ]
    perturbation_field: tuple[
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
    ]
    defect_field: tuple[
        FourierCoefficient, FourierCoefficient, FourierCoefficient, FourierCoefficient
    ]
    quadratic_horizontal_zero_field: tuple[
        FourierCoefficient, FourierCoefficient, FourierCoefficient, FourierCoefficient
    ]
    nonkernel_output: FourierCoefficient
    raw_mass: ExactRational
    raw_stokes_mass: ExactRational
    lambda0: ExactRational
    first_physical_defect_amplitude: ExactRational
    second_physical_defect_amplitude: ExactRational
    base_divergence_free: Literal[True]
    perturbation_divergence_free: Literal[True]
    hermitian: Literal[True]
    forcing_matches_defect: Literal[True]
    perturbation_is_linearized_kernel_tangent: Literal[False]

    @model_validator(mode="after")
    def reconstructs_exact_witness(self) -> Self:
        base = tuple(item.as_entry() for item in self.base_field)
        perturbation = tuple(item.as_entry() for item in self.perturbation_field)
        defect = tuple(item.as_entry() for item in self.defect_field)
        forcing = tuple(item.as_entry() for item in self.quadratic_horizontal_zero_field)
        if base != exact_base_field():
            raise ValueError("B207 base shear witness drifted")
        if perturbation != exact_perturbation_field():
            raise ValueError("B207 perturbation witness drifted")
        if defect != exact_defect_field():
            raise ValueError("B207 defect witness drifted")
        if forcing != exact_quadratic_horizontal_zero_field():
            raise ValueError("B207 quadratic forcing witness drifted")
        if self.nonkernel_output.as_entry() != exact_nonkernel_output():
            raise ValueError("B207 nonkernel output witness drifted")
        values = (
            self.raw_mass.as_fraction(),
            self.raw_stokes_mass.as_fraction(),
            self.lambda0.as_fraction(),
            self.first_physical_defect_amplitude.as_fraction(),
            self.second_physical_defect_amplitude.as_fraction(),
        )
        if values != exact_witness_scalar_values():
            raise ValueError("B207 scalar witness drifted")
        _validate_exact_witness()
        return self


class TruthBoundary(_B207Model):
    exact_full_pde_linearization_certified: Literal[True]
    exact_horizontal_projection_obstruction_certified: Literal[True]
    beta_prime_zero_for_c1_branches_certified: Literal[True]
    local_quadratic_beta_bound_certified: Literal[True]
    exact_second_order_gate_certified: Literal[True]
    exact_quadratic_forcing_witness_certified: Literal[True]
    forcing_witness_is_branch_tangent: Literal[False]
    derivative_surjectivity_certified: Literal[False]
    nonzero_beta_branch_excluded: Literal[False]
    uniform_residual_gap_certified: Literal[False]
    b205_boundary_is_branch_evidence: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B207MathematicalPayload(_B207Model):
    setting: SettingLedger
    linearization: LinearizationLedger
    multishell: MultishellLedger
    derivative_range: DerivativeRangeLedger
    local_quadratic: LocalQuadraticLedger
    second_order: SecondOrderLedger
    fourier_gate: FourierGateLedger
    rayleigh_kernel: RayleighKernelLedger
    scaling: ScalingLedger
    single_shell_exception: SingleShellExceptionLedger
    witness: ExactWitnessLedger
    truth: TruthBoundary


class B207ShearEigenstateBifurcationCertificate(_B207Model):
    schema_version: Literal["b207-shear-eigenstate-bifurcation-obstruction-v1"]
    verdict: Literal["EXACT_FIRST_ORDER_SHEAR_BIFURCATION_OBSTRUCTION_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B207MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B207 mathematical digest drifted")
        return self


class EvidenceArtifact(_B207Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B207EvidenceSummary(_B207Model):
    schema_version: Literal["b207-shear-eigenstate-bifurcation-summary-v1"]
    verdict: Literal["EXACT_FIRST_ORDER_SHEAR_BIFURCATION_OBSTRUCTION_ONLY"]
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
            raise ValueError("B207 evidence artifact roles or paths drifted")
        return self


def _c_add(left: ExactComplexScalar, right: ExactComplexScalar) -> ExactComplexScalar:
    return left[0] + right[0], left[1] + right[1]


def _c_subtract(left: ExactComplexScalar, right: ExactComplexScalar) -> ExactComplexScalar:
    return left[0] - right[0], left[1] - right[1]


def _c_multiply(left: ExactComplexScalar, right: ExactComplexScalar) -> ExactComplexScalar:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _c_scale(value: ExactComplexScalar, scalar: Fraction) -> ExactComplexScalar:
    return scalar * value[0], scalar * value[1]


def _c_conjugate(value: ExactComplexScalar) -> ExactComplexScalar:
    return value[0], -value[1]


def _c_norm_squared(value: ExactComplexScalar) -> Fraction:
    return value[0] * value[0] + value[1] * value[1]


def _v_add(left: ExactComplexVector, right: ExactComplexVector) -> ExactComplexVector:
    return (
        _c_add(left[0], right[0]),
        _c_add(left[1], right[1]),
        _c_add(left[2], right[2]),
    )


def _v_subtract(left: ExactComplexVector, right: ExactComplexVector) -> ExactComplexVector:
    return (
        _c_subtract(left[0], right[0]),
        _c_subtract(left[1], right[1]),
        _c_subtract(left[2], right[2]),
    )


def _v_scale(value: ExactComplexVector, scalar: ExactComplexScalar) -> ExactComplexVector:
    return (
        _c_multiply(scalar, value[0]),
        _c_multiply(scalar, value[1]),
        _c_multiply(scalar, value[2]),
    )


def _v_rational_scale(value: ExactComplexVector, scalar: Fraction) -> ExactComplexVector:
    return _c_scale(value[0], scalar), _c_scale(value[1], scalar), _c_scale(value[2], scalar)


def _v_conjugate(value: ExactComplexVector) -> ExactComplexVector:
    return _c_conjugate(value[0]), _c_conjugate(value[1]), _c_conjugate(value[2])


def _v_cross(left: ExactComplexVector, right: ExactComplexVector) -> ExactComplexVector:
    return (
        _c_subtract(_c_multiply(left[1], right[2]), _c_multiply(left[2], right[1])),
        _c_subtract(_c_multiply(left[2], right[0]), _c_multiply(left[0], right[2])),
        _c_subtract(_c_multiply(left[0], right[1]), _c_multiply(left[1], right[0])),
    )


def _mode_add(left: ExactMode, right: ExactMode) -> ExactMode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_negate(value: ExactMode) -> ExactMode:
    return -value[0], -value[1], -value[2]


def _mode_norm_squared(value: ExactMode) -> int:
    return value[0] * value[0] + value[1] * value[1] + value[2] * value[2]


def _mode_dot_vector(mode: ExactMode, value: ExactComplexVector) -> ExactComplexScalar:
    result = ZERO_COMPLEX
    for component, coefficient in zip(mode, value, strict=True):
        result = _c_add(result, _c_scale(coefficient, Fraction(component)))
    return result


def _project(output: ExactMode, value: ExactComplexVector) -> ExactComplexVector:
    norm_squared = _mode_norm_squared(output)
    if norm_squared == 0:
        return value
    multiplier = _c_scale(_mode_dot_vector(output, value), Fraction(1, norm_squared))
    longitudinal = (
        _c_scale(multiplier, Fraction(output[0])),
        _c_scale(multiplier, Fraction(output[1])),
        _c_scale(multiplier, Fraction(output[2])),
    )
    return _v_subtract(value, longitudinal)


def _projected_bilinear(
    output: ExactMode,
    left: ExactComplexVector,
    right_mode: ExactMode,
    right: ExactComplexVector,
) -> ExactComplexVector:
    right_wave: ExactComplexVector = (
        (Fraction(right_mode[0]), Fraction()),
        (Fraction(right_mode[1]), Fraction()),
        (Fraction(right_mode[2]), Fraction()),
    )
    right_curl = _v_scale(
        _v_cross(right_wave, right),
        (Fraction(), Fraction(1)),
    )
    return _project(output, _v_cross(left, right_curl))


def _field_coefficient(field: ExactField, mode: ExactMode) -> ExactComplexVector:
    for candidate, value in field:
        if candidate == mode:
            return value
    return ZERO_VECTOR


def _quadratic_coefficient(field: ExactField, output: ExactMode) -> ExactComplexVector:
    result = ZERO_VECTOR
    for left_mode, left in field:
        for right_mode, right in field:
            if _mode_add(left_mode, right_mode) == output:
                result = _v_add(
                    result,
                    _projected_bilinear(output, left, right_mode, right),
                )
    return result


def _linearized_coefficient(
    base: ExactField, perturbation: ExactField, output: ExactMode
) -> ExactComplexVector:
    result = ZERO_VECTOR
    for base_mode, base_value in base:
        for perturbation_mode, perturbation_value in perturbation:
            if _mode_add(base_mode, perturbation_mode) == output:
                result = _v_add(
                    result,
                    _projected_bilinear(
                        output,
                        base_value,
                        perturbation_mode,
                        perturbation_value,
                    ),
                )
                result = _v_add(
                    result,
                    _projected_bilinear(
                        output,
                        perturbation_value,
                        base_mode,
                        base_value,
                    ),
                )
    return result


def _real_vector(first: Fraction, second: Fraction, third: Fraction) -> ExactComplexVector:
    return (first, Fraction()), (second, Fraction()), (third, Fraction())


def _imaginary_vector(first: Fraction, second: Fraction, third: Fraction) -> ExactComplexVector:
    return (Fraction(), first), (Fraction(), second), (Fraction(), third)


def exact_base_field() -> ExactField:
    coefficient = _real_vector(Fraction(1, 2), Fraction(), Fraction())
    return (
        ((0, 0, -2), coefficient),
        ((0, 0, -1), coefficient),
        ((0, 0, 1), coefficient),
        ((0, 0, 2), coefficient),
    )


def exact_perturbation_field() -> ExactField:
    return (
        ((-2, 0, 0), _real_vector(Fraction(), Fraction(), Fraction(1))),
        ((-2, 0, 2), _imaginary_vector(Fraction(3, 8), Fraction(), Fraction(3, 8))),
        ((-1, 0, 0), _real_vector(Fraction(), Fraction(), Fraction(1))),
        ((-1, 0, 1), _imaginary_vector(Fraction(-3, 4), Fraction(), Fraction(-3, 4))),
        ((1, 0, -1), _imaginary_vector(Fraction(3, 4), Fraction(), Fraction(3, 4))),
        ((1, 0, 0), _real_vector(Fraction(), Fraction(), Fraction(1))),
        ((2, 0, -2), _imaginary_vector(Fraction(-3, 8), Fraction(), Fraction(-3, 8))),
        ((2, 0, 0), _real_vector(Fraction(), Fraction(), Fraction(1))),
    )


def exact_base_witness_values() -> tuple[Fraction, Fraction, Fraction]:
    base = exact_base_field()
    raw_mass = sum(
        (_c_norm_squared(component) for _, value in base for component in value),
        Fraction(),
    )
    raw_stokes_mass = sum(
        (
            Fraction(_mode_norm_squared(mode)) * _c_norm_squared(component)
            for mode, value in base
            for component in value
        ),
        Fraction(),
    )
    return raw_mass, raw_stokes_mass, raw_stokes_mass / raw_mass


def exact_defect_field() -> ExactField:
    _, _, lambda0 = exact_base_witness_values()
    return tuple(
        (mode, _v_rational_scale(value, Fraction(_mode_norm_squared(mode)) - lambda0))
        for mode, value in exact_base_field()
    )


def exact_quadratic_horizontal_zero_field() -> ExactField:
    perturbation = exact_perturbation_field()
    outputs = ((0, 0, -2), (0, 0, -1), (0, 0, 1), (0, 0, 2))
    return tuple((mode, _quadratic_coefficient(perturbation, mode)) for mode in outputs)


def exact_nonkernel_output() -> ExactFieldEntry:
    mode = (1, 0, 2)
    return mode, _linearized_coefficient(exact_base_field(), exact_perturbation_field(), mode)


def exact_witness_scalar_values() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    raw_mass, raw_stokes_mass, lambda0 = exact_base_witness_values()
    return raw_mass, raw_stokes_mass, lambda0, Fraction(-3, 2), Fraction(3, 2)


def _is_divergence_free(field: ExactField) -> bool:
    return all(_mode_dot_vector(mode, value) == ZERO_COMPLEX for mode, value in field)


def _is_hermitian(field: ExactField) -> bool:
    return all(
        _field_coefficient(field, _mode_negate(mode)) == _v_conjugate(value)
        for mode, value in field
    )


def _all_nonzero_horizontal_outputs(field: ExactField) -> ExactField:
    candidate_modes = {
        _mode_add(left_mode, right_mode)
        for left_mode, _ in field
        for right_mode, _ in field
        if left_mode[0] + right_mode[0] == 0 and left_mode[1] + right_mode[1] == 0
    }
    return tuple(
        (mode, coefficient)
        for mode in sorted(candidate_modes)
        if (coefficient := _quadratic_coefficient(field, mode)) != ZERO_VECTOR
    )


def _validate_exact_witness() -> None:
    base = exact_base_field()
    perturbation = exact_perturbation_field()
    defect = exact_defect_field()
    forcing = exact_quadratic_horizontal_zero_field()
    if exact_base_witness_values() != (Fraction(1), Fraction(5, 2), Fraction(5, 2)):
        raise ValueError("B207 base Rayleigh quotient failed")
    if not _is_divergence_free(base) or not _is_divergence_free(perturbation):
        raise ValueError("B207 divergence-free witness failed")
    if not _is_hermitian(base) or not _is_hermitian(perturbation):
        raise ValueError("B207 Hermitian witness failed")
    if forcing != defect or _all_nonzero_horizontal_outputs(perturbation) != defect:
        raise ValueError("B207 exact quadratic horizontal projection failed")
    if exact_nonkernel_output() != (
        (1, 0, 2),
        _imaginary_vector(Fraction(-3, 5), Fraction(), Fraction(3, 10)),
    ):
        raise ValueError("B207 nonkernel tangent exclusion failed")


def mathematical_digest(payload: B207MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _witness() -> ExactWitnessLedger:
    base = exact_base_field()
    perturbation = exact_perturbation_field()
    defect = exact_defect_field()
    forcing = exact_quadratic_horizontal_zero_field()
    nonkernel = exact_nonkernel_output()
    values = exact_witness_scalar_values()
    return ExactWitnessLedger(
        interpretation=(
            "one_common_exact_two_shell_shear_and_quadratic_forcing_witness_"
            "whose_perturbation_is_certified_not_to_be_a_kernel_tangent"
        ),
        base_field=(
            FourierCoefficient.from_entry(base[0]),
            FourierCoefficient.from_entry(base[1]),
            FourierCoefficient.from_entry(base[2]),
            FourierCoefficient.from_entry(base[3]),
        ),
        perturbation_field=(
            FourierCoefficient.from_entry(perturbation[0]),
            FourierCoefficient.from_entry(perturbation[1]),
            FourierCoefficient.from_entry(perturbation[2]),
            FourierCoefficient.from_entry(perturbation[3]),
            FourierCoefficient.from_entry(perturbation[4]),
            FourierCoefficient.from_entry(perturbation[5]),
            FourierCoefficient.from_entry(perturbation[6]),
            FourierCoefficient.from_entry(perturbation[7]),
        ),
        defect_field=(
            FourierCoefficient.from_entry(defect[0]),
            FourierCoefficient.from_entry(defect[1]),
            FourierCoefficient.from_entry(defect[2]),
            FourierCoefficient.from_entry(defect[3]),
        ),
        quadratic_horizontal_zero_field=(
            FourierCoefficient.from_entry(forcing[0]),
            FourierCoefficient.from_entry(forcing[1]),
            FourierCoefficient.from_entry(forcing[2]),
            FourierCoefficient.from_entry(forcing[3]),
        ),
        nonkernel_output=FourierCoefficient.from_entry(nonkernel),
        raw_mass=ExactRational.from_fraction(values[0]),
        raw_stokes_mass=ExactRational.from_fraction(values[1]),
        lambda0=ExactRational.from_fraction(values[2]),
        first_physical_defect_amplitude=ExactRational.from_fraction(values[3]),
        second_physical_defect_amplitude=ExactRational.from_fraction(values[4]),
        base_divergence_free=True,
        perturbation_divergence_free=True,
        hermitian=True,
        forcing_matches_defect=True,
        perturbation_is_linearized_kernel_tangent=False,
    )


def build_b207_shear_eigenstate_bifurcation_obstruction() -> (
    B207ShearEigenstateBifurcationCertificate
):
    mathematics = B207MathematicalPayload(
        setting=SettingLedger(
            equation=(
                "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_"
                "L=-Delta_lambda(v)=E/H=inner(v,Lv)/inner(v,v)"
            ),
            domain=("standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields"),
            base_shear=("v0=f(z)*e1_with_real_smooth_mean_zero_nonzero_multishell_f_and_N(v0)=0"),
            horizontal_projection=(
                "Pi0_is_average_over_x_y_equivalently_projection_to_horizontal_wavevector_zero"
            ),
        ),
        linearization=LinearizationLedger(
            derivative="DN(v0)h=-P*(f*partial_x(h)+h_3*f_prime*e1)",
            horizontal_preservation=(
                "multiplication_by_f_or_f_prime_and_Leray_projection_preserve_horizontal_wavevector"
            ),
            zero_block_structure=(
                "Pi0_h_is_mean_zero_divergence_free_so_its_vertical_component_is_zero_"
                "and_Pi0_h_is_a_horizontal_shear_depending_only_on_z"
            ),
            exact_projection=("Pi0*DN(v0)h=0_for_every_mean_zero_divergence_free_h"),
            full_pde_not_galerkin=True,
        ),
        multishell=MultishellLedger(
            rayleigh_quotient=("lambda0=sum_n_n^2*abs(f_n)^2/sum_n_abs(f_n)^2"),
            defect_coefficients="(g0)_n=(n^2-lambda0)*f_n*e1",
            nonzero_equivalence=(
                "g0=(L-lambda0)*v0_is_zero_iff_every_active_vertical_mode_lies_on_one_Stokes_shell"
            ),
            multishell_consequence="multishell_f_implies_g0_nonzero",
            parseval_factor_cancels=True,
        ),
        derivative_range=DerivativeRangeLedger(
            full_derivative="DF_(v0,0)[h,b]=DN(v0)h-b*g0",
            missing_parameter_direction="g0_is_not_in_Range(DN(v0))",
            branch_tangent=(
                "every_C1_solution_curve_v(epsilon),beta(epsilon)_through_"
                "(v0,0)_has_beta_prime(0)=0"
            ),
            horizontal_zero_range=("Pi0*Range(DF_(v0,0))=span(g0)_while_Pi0*Range(DN(v0))={0}"),
            infinite_cokernel=(
                "even_in_the_natural_v0_orthogonal_codomain_all_mean_zero_psi(z)*e2_"
                "give_horizontal_zero_directions_beyond_span(g0)"
            ),
            derivative_surjective=False,
            standard_implicit_function_transversality_certified=False,
        ),
        local_quadratic=LocalQuadraticLedger(
            regularity=(
                "fix_s>3/2_take_v0_in_H^(s+2)_sigma_and_F_from_a_nonzero_"
                "H^(s+2)_sigma_neighborhood_to_H^s_sigma"
            ),
            decomposition="w=v-v0_w_perp=(I-Pi0)*w",
            exact_projection=(
                "Pi0*N(v0+w)=Pi0*N(w)=Pi0*N(w_perp)_because_all_cross_terms_"
                "keep_nonzero_horizontal_wavevector"
            ),
            normalized_functional=("ell(y)=inner(Pi0*y,g0)/norm(g0)^2_has_ell(g0)=1"),
            local_denominator=(
                "by_continuity_shrink_the_neighborhood_so_abs(ell((L-lambda(v))*v))>=1/2"
            ),
            bilinear_bound=("there_is_C_s_v0_with_abs(ell(N(q)))<=C_s_v0*norm(q,H^(s+2))^2"),
            conclusion=(
                "every_exact_nearby_eigenstate_satisfies_abs(beta)<=2*C_s_v0*norm(w_perp,H^(s+2))^2"
            ),
            no_uniform_constant_claimed=True,
        ),
        second_order=SecondOrderLedger(
            expansions=("v=v0+epsilon*h+epsilon^2*k+o(epsilon^2)_beta=b*epsilon^2+o(epsilon^2)"),
            first_order_gate="DN(v0)h=0",
            full_second_order_gate="DN(v0)k+N(h)=b*g0",
            projected_gate="Pi0*N(h)=b*g0",
            necessary_not_sufficient=True,
        ),
        fourier_gate=FourierGateLedger(
            vertical_output="K_n=(0,0,n)_with_n_nonzero",
            exact_ordered_formula=("(Pi0*N(h))_(K_n)=-i*n*sum_(p+q=K_n)_(h_p)_3*(h_q)_horizontal"),
            opposite_horizontal_pairs=(
                "every_contributing_pair_has_opposite_horizontal_wavevectors"
            ),
            component_gate=(
                "-i*n*sum_(a,j)_(h_(a,j))_3*(h_(-a,n-j))_horizontal=b*(n^2-lambda0)*f_n*e1"
            ),
            absent_and_transverse_outputs=(
                "the_e2_component_and_every_vertical_output_absent_from_g0_must_cancel"
            ),
            parseval_or_volume_factor="none_in_the_Fourier_coefficient_identity",
        ),
        rayleigh_kernel=RayleighKernelLedger(
            horizontal_block=(
                "for_horizontal_mode_(xi,eta)_with_xi_nonzero_write_kappa^2=xi^2+eta^2"
            ),
            necessary_equation=(
                "the_vertical_component_W_of_DN(v0)h=0_satisfies_"
                "f*(W_second-kappa^2*W)-f_second*W=0_periodically"
            ),
            zero_streamwise_boundary=(
                "the_xi=0_block_is_separate_and_is_not_claimed_to_obey_this_Rayleigh_equation"
            ),
            next_gate=(
                "find_a_nonhorizontal_h_in_kernel(DN(v0))_then_solve_the_projected_"
                "and_complement_second_order_range_equations"
            ),
        ),
        scaling=ScalingLedger(
            amplitude=(
                "for_c>0_lambda(c*v)=lambda(v)_N(c*v)=c^2*N(v)_m(c*v)=c*m(v)_"
                "and_F(c*v,c*beta)=c^2*F(v,beta)"
            ),
            equality_interval="B204_equality_interval_requires_beta=2nu",
            branch_viscosity=(
                "beta=b*epsilon^2+o(epsilon^2)_with_b_positive_implies_"
                "nu=(b/2)*epsilon^2+o(epsilon^2)"
            ),
            b205_boundary=(
                "B205_lower_viscosity_saturation_is_compatible_with_beta_tending_to_zero_"
                "but_is_not_evidence_for_a_branch"
            ),
            b205_slice_difference=(
                "B205_fixed_shell_2_mass_slice_does_not_contain_the_coordinate_shear_"
                "whose_vertical_shells_are_perfect_squares"
            ),
        ),
        single_shell_exception=SingleShellExceptionLedger(
            statement=("if_f_is_single_shell_then_g0=0_and_F(v0,beta)=0_for_every_beta"),
            multishell_hypothesis_essential=True,
        ),
        witness=_witness(),
        truth=TruthBoundary(
            exact_full_pde_linearization_certified=True,
            exact_horizontal_projection_obstruction_certified=True,
            beta_prime_zero_for_c1_branches_certified=True,
            local_quadratic_beta_bound_certified=True,
            exact_second_order_gate_certified=True,
            exact_quadratic_forcing_witness_certified=True,
            forcing_witness_is_branch_tangent=False,
            derivative_surjectivity_certified=False,
            nonzero_beta_branch_excluded=False,
            uniform_residual_gap_certified=False,
            b205_boundary_is_branch_evidence=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B207ShearEigenstateBifurcationCertificate(
        schema_version="b207-shear-eigenstate-bifurcation-obstruction-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(Path(__file__).resolve()),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _model_bytes(model: _B207Model) -> bytes:
    return (model.model_dump_json(indent=JSON_INDENT) + "\n").encode()


def _expected_artifact(root: Path, role: EvidenceRole, relative_path: str) -> EvidenceArtifact:
    path = root / relative_path
    if not path.is_file():
        raise ValueError(f"artifact missing: {role}")
    return EvidenceArtifact(role=role, path=relative_path, sha256=_sha256(path))


def _artifact_digest(root: Path, artifact: EvidenceArtifact) -> Sha256Digest:
    return _expected_artifact(root, artifact.role, artifact.path).sha256


def _canonical_certificate(root: Path) -> B207ShearEigenstateBifurcationCertificate:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    if not certificate_path.is_file():
        raise ValueError("artifact missing: certificate")
    certificate_bytes = certificate_path.read_bytes()
    certificate = B207ShearEigenstateBifurcationCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical = build_b207_shear_eigenstate_bifurcation_obstruction()
    if certificate != canonical:
        raise ValueError("B207 certificate does not match the canonical source build")
    if certificate_bytes != _model_bytes(canonical):
        raise ValueError("B207 certificate bytes do not match the canonical source build")
    return canonical


def build_b207_summary(root: Path) -> B207EvidenceSummary:
    certificate = _canonical_certificate(root)
    artifacts = tuple(
        _expected_artifact(root, role, path) for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B207EvidenceSummary(
        schema_version="b207-shear-eigenstate-bifurcation-summary-v1",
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


def verify_b207_summary(root: Path, summary_path: Path) -> B207EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B207EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        observed = _artifact_digest(root, artifact)
        if observed != artifact.sha256:
            raise ValueError(f"artifact digest mismatch: {artifact.role}")
    certificate = _canonical_certificate(root)
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B207 summary mathematical digest drifted")
    canonical_summary = build_b207_summary(root)
    if summary != canonical_summary:
        raise ValueError("B207 summary does not match the canonical source build")
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B207 summary bytes do not match the canonical source build")
    return summary


def _write_model(path: Path, model: _B207Model) -> None:
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B207 exact shear-bifurcation obstruction packet."
    )
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if arguments.command == "build":
        if len(arguments.paths) != 1:
            parser.error("build requires OUTPUT")
        _write_model(
            Path(arguments.paths[0]),
            build_b207_shear_eigenstate_bifurcation_obstruction(),
        )
        return
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and SUMMARY")
    root = Path(arguments.paths[0])
    summary_path = Path(arguments.paths[1])
    if arguments.command == "summary":
        _write_model(summary_path, build_b207_summary(root))
        return
    verify_b207_summary(root, summary_path)


if __name__ == "__main__":
    main()
