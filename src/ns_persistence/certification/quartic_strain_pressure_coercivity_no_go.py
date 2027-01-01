from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactMatrix = tuple[tuple[GaussianRational, ...], ...]
type Mode = tuple[int, int, int]
type ScalarField = dict[Mode, GaussianRational]
type VectorField = dict[Mode, ExactVector]
type MatrixField = dict[Mode, ExactMatrix]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

ZERO: GaussianRational = (Fraction(), Fraction())
ONE: GaussianRational = (Fraction(1), Fraction())
MINUS_ONE: GaussianRational = (Fraction(-1), Fraction())
IMAGINARY_ONE: GaussianRational = (Fraction(), Fraction(1))
MINUS_IMAGINARY_ONE: GaussianRational = (Fraction(), Fraction(-1))

POSITIVE_MODES: tuple[Mode, ...] = (
    (1, 0, 0),
    (0, 1, 0),
    (0, 0, 1),
    (1, 1, 0),
    (1, 0, 1),
)
POSITIVE_COEFFICIENTS: tuple[ExactVector, ...] = (
    (ZERO, MINUS_ONE, MINUS_ONE),
    (MINUS_ONE, ZERO, MINUS_ONE),
    (MINUS_ONE, MINUS_ONE, ZERO),
    (MINUS_ONE, ONE, MINUS_ONE),
    (MINUS_IMAGINARY_ONE, MINUS_IMAGINARY_ONE, IMAGINARY_ONE),
)
FIRST_TRIAD: tuple[Mode, Mode, Mode] = ((1, 0, 0), (0, 1, 0), (-1, -1, 0))
SECOND_TRIAD: tuple[Mode, Mode, Mode] = ((1, 0, 0), (0, 0, 1), (-1, 0, -1))
FIRST_INTERACTION_EULER_RHS: ExactVector = (
    ZERO,
    ZERO,
    (Fraction(), Fraction(-2)),
)
SECOND_INTERACTION_EULER_RHS: ExactVector = (
    ZERO,
    (Fraction(), Fraction(-2)),
    ZERO,
)
N4_OVER_VOLUME = Fraction(2038, 15)
D4_OVER_VOLUME = Fraction(774)
COERCIVITY_THRESHOLD_RATIO = Fraction(5805, 1019)
MATHEMATICAL_SECTION_NAMES = (
    "support",
    "identity",
    "scaling",
    "no_go",
    "tao_filter",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/quartic_strain_pressure_coercivity_no_go.py",
    ),
    ("proof", "proofs/quartic-strain-pressure-coercivity-no-go.md"),
    ("research_record", "research/quartic-strain-pressure-coercivity-no-go.md"),
    ("evidence_readme", "research/runs/quartic-strain-pressure-coercivity-no-go/README.md"),
    (
        "certificate",
        "research/runs/quartic-strain-pressure-coercivity-no-go/"
        "quartic-strain-pressure-coercivity-no-go.json",
    ),
    ("test", "tests/test_quartic_strain_pressure_coercivity_no_go.py"),
)


class _QuarticModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_QuarticModel):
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


class GaussianRationalValue(_QuarticModel):
    real: ExactRational
    imaginary: ExactRational

    @classmethod
    def from_gaussian(cls, value: GaussianRational) -> Self:
        return cls(
            real=ExactRational.from_fraction(value[0]),
            imaginary=ExactRational.from_fraction(value[1]),
        )


class FourierCoefficient(_QuarticModel):
    mode: tuple[SignedInteger, SignedInteger, SignedInteger]
    coefficient: tuple[GaussianRationalValue, GaussianRationalValue, GaussianRationalValue]


class SupportCertificate(_QuarticModel):
    positive_coefficients: tuple[
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
        FourierCoefficient,
    ]
    negative_modes_are_conjugates: Literal[True]
    smooth_trigonometric_polynomial: Literal[True]
    real: Literal[True]
    mean_zero: Literal[True]
    divergence_free: Literal[True]
    conjugate_pair_interaction_graph_connected: Literal[True]
    positive_mode_count: Literal[5]
    signed_mode_count: Literal[10]
    lattice_rank: Literal[3]
    determinant_witness: Literal[1]
    first_triad: tuple[Mode, Mode, Mode]
    second_triad: tuple[Mode, Mode, Mode]
    shared_mode: Mode
    first_projected_euler_interaction: Literal["Euler_RHS_hat(1,1,0)=(0,0,-2i)"]
    second_projected_euler_interaction: Literal["Euler_RHS_hat(1,0,1)=(0,-2i,0)"]

    @model_validator(mode="after")
    def exact_support(self) -> Self:
        observed = tuple(
            (
                coefficient.mode,
                tuple(
                    (component.real.as_fraction(), component.imaginary.as_fraction())
                    for component in coefficient.coefficient
                ),
            )
            for coefficient in self.positive_coefficients
        )
        if observed != tuple(zip(POSITIVE_MODES, POSITIVE_COEFFICIENTS, strict=True)):
            raise ValueError("quartic support coefficients drifted")
        if (self.first_triad, self.second_triad, self.shared_mode) != (
            FIRST_TRIAD,
            SECOND_TRIAD,
            (1, 0, 0),
        ):
            raise ValueError("quartic support connectivity witness drifted")
        if not _conjugate_pair_interaction_graph_connected():
            raise ValueError("quartic conjugate-pair interaction graph disconnected")
        field = _base_field()
        _validate_field_structure(field)
        euler_rhs = _euler_rhs(field)
        if (
            euler_rhs.get((1, 1, 0)),
            euler_rhs.get((1, 0, 1)),
        ) != (FIRST_INTERACTION_EULER_RHS, SECOND_INTERACTION_EULER_RHS):
            raise ValueError("quartic projected Euler interaction witness drifted")
        return self


class QuarticIdentityCertificate(_QuarticModel):
    torus: Literal["T3=(R/2piZ)^3"]
    fourier_convention: Literal["u(x)=sum_k_u_hat(k)*exp(i*k_dot_x)"]
    functional: Literal["F4(u)=1/4*integral_T3_abs(S)^4"]
    strain_equation: Literal["D_t_S=-(S^2+Omega^2)-Hessian(p)+nu*Laplacian(S)"]
    pressure_poisson: Literal["Laplacian(p)=-trace((gradient_u)^2)"]
    pressure_decomposition: Literal["Hessian(p)=Hessian_dev(p)+(Laplacian(p)/3)*I"]
    exact_identity: Literal["dF4/dt=N4-nu*D4"]
    n4_definition: Literal["N4=-integral_abs(S)^2*S:(S^2+Omega^2+Hessian_dev(p))"]
    n4_scope: Literal[
        "N4_is_total_Euler_strain_production_including_S2_Omega2_and_Hessian_dev_pressure_"
        "not_the_pressure_contribution_alone"
    ]
    d4_definition: Literal["D4=integral_[abs(S)^2*abs(gradient_S)^2+2*sum_j(S:partial_j_S)^2]"]
    n4_over_volume: ExactRational
    d4_over_volume: ExactRational
    pressure_source_zero_mode: ExactRational
    pressure_hessian_trace_maximum: ExactRational
    direct_euler_f4_derivative_over_volume: ExactRational
    direct_laplacian_f4_derivative_over_volume: ExactRational
    diffusion_nonnegative: Literal[True]
    exact_f4_identity_certified: Literal[True]
    euler_route_matches_pressure_route: Literal[True]
    laplacian_route_matches_diffusion_route: Literal[True]

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        field = _base_field()
        pressure_values = _pressure_hessian_route(field)
        direct_euler = _direct_euler_f4_derivative(field)
        direct_laplacian = _direct_laplacian_f4_derivative(field)
        observed = (
            self.n4_over_volume.as_fraction(),
            self.d4_over_volume.as_fraction(),
            self.pressure_source_zero_mode.as_fraction(),
            self.pressure_hessian_trace_maximum.as_fraction(),
            self.direct_euler_f4_derivative_over_volume.as_fraction(),
            self.direct_laplacian_f4_derivative_over_volume.as_fraction(),
        )
        expected = (*pressure_values, direct_euler, direct_laplacian)
        if observed != expected or expected != (
            N4_OVER_VOLUME,
            D4_OVER_VOLUME,
            Fraction(),
            Fraction(),
            N4_OVER_VOLUME,
            -D4_OVER_VOLUME,
        ):
            raise ValueError("quartic identity values drifted")
        return self


class ScalingCertificate(_QuarticModel):
    amplitude_family: Literal["v_a=a*v_for_a>0"]
    n4_scaling: Literal["N4(v_a)=a^5*N4(v)"]
    d4_scaling: Literal["D4(v_a)=a^4*D4(v)"]
    n4_is_odd: Literal[True]
    d4_is_even: Literal[True]
    n4_amplitude_degree: Literal[5]
    d4_amplitude_degree: Literal[4]
    negated_n4_over_volume: ExactRational
    negated_d4_over_volume: ExactRational
    doubled_n4_over_volume: ExactRational
    doubled_d4_over_volume: ExactRational

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        negated = _pressure_hessian_route(_scale_vector_field(_base_field(), Fraction(-1)))[:2]
        doubled = _pressure_hessian_route(_scale_vector_field(_base_field(), Fraction(2)))[:2]
        observed = (
            self.negated_n4_over_volume.as_fraction(),
            self.negated_d4_over_volume.as_fraction(),
            self.doubled_n4_over_volume.as_fraction(),
            self.doubled_d4_over_volume.as_fraction(),
        )
        expected = (-N4_OVER_VOLUME, D4_OVER_VOLUME, 32 * N4_OVER_VOLUME, 16 * D4_OVER_VOLUME)
        if observed != expected or (*negated, *doubled) != expected:
            raise ValueError("quartic parity or amplitude scaling drifted")
        return self


class CoercivityNoGoCertificate(_QuarticModel):
    threshold_ratio: ExactRational
    universal_statement: Literal[
        "for_every_finite_C>=0_and_nu>0_every_a>C*nu*5805/1019_violates_N4(a*v)<=C*nu*D4(a*v)"
    ]
    initial_growth_statement: Literal[
        "for_every_a>nu*5805/1019_the_local_smooth_NS_solution_u_a_with_u_a(0)=a*v_has_"
        "dF4(u_a(t))/dt_at_t0=N4(a*v)-nu*D4(a*v)>0"
    ]
    refuted_route: Literal[
        "universal_instantaneous_quartic_dissipation_domination_and_F4_global_Lyapunov_route"
    ]

    @model_validator(mode="after")
    def exact_threshold(self) -> Self:
        if self.threshold_ratio.as_fraction() != D4_OVER_VOLUME / N4_OVER_VOLUME:
            raise ValueError("quartic coercivity threshold drifted")
        return self


class TaoOracleCertificate(_QuarticModel):
    true_ns_input: Literal["local_material_strain_equation_plus_the_exact_pressure_Poisson_source"]
    averaged_equation_result: Literal[
        "the_identity_is_not_asserted_for_Tao_averaged_Euler_bilinear_operators"
    ]
    negative_oracle_boundary: Literal[
        "no_absolute_value_or_operator_norm_pressure_replacement_is_certified_here"
    ]
    surviving_target: Literal["trajectory-dependent_signed_pressure-alignment_estimate"]


class TruthBoundary(_QuarticModel):
    exact_sparse_fourier_convolution_certified: Literal[True]
    full_continuum_identity_at_the_initial_field_certified: Literal[True]
    universal_instantaneous_n4_coercivity_refuted: Literal[True]
    f4_global_lyapunov_route_refuted: Literal[True]
    all_pressure_hessian_depletion_refuted: Literal[False]
    trajectory_dependent_pressure_alignment_refuted: Literal[False]
    global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["EXACT_INSTANTANEOUS_QUARTIC_COERCIVITY_NO_GO_ONLY"]


class QuarticStrainPressureMathematicalPayload(_QuarticModel):
    support: SupportCertificate
    identity: QuarticIdentityCertificate
    scaling: ScalingCertificate
    no_go: CoercivityNoGoCertificate
    tao_filter: TaoOracleCertificate
    truth_boundary: TruthBoundary


class QuarticStrainPressureCoercivityNoGoCertificate(QuarticStrainPressureMathematicalPayload):
    schema_version: Literal["quartic-strain-pressure-coercivity-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = QuarticStrainPressureMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("quartic mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_QuarticModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class QuarticStrainPressureEvidenceSummary(_QuarticModel):
    schema_version: Literal["quartic-strain-pressure-coercivity-no-go-summary-v1"]
    scope: Literal["universal_instantaneous_quartic_coercivity_no_go_only"]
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
        "N4_over_volume_is_2038_over_15_D4_over_volume_is_774_and_amplitude_"
        "scaling_refutes_every_finite_universal_instantaneous_coercivity_coefficient"
    ]
    next_gate: Literal["trajectory-dependent_signed_pressure-alignment_estimate"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("quartic summary artifact roles or paths drifted")
        return self


def _gadd(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] + right[0], left[1] + right[1]


def _gneg(value: GaussianRational) -> GaussianRational:
    return -value[0], -value[1]


def _gmul(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gscale(value: GaussianRational, scalar: Fraction) -> GaussianRational:
    return scalar * value[0], scalar * value[1]


def _gconjugate(value: GaussianRational) -> GaussianRational:
    return value[0], -value[1]


def _gi(value: GaussianRational) -> GaussianRational:
    return -value[1], value[0]


def _mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _mode_norm_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def _vector_conjugate(vector: ExactVector) -> ExactVector:
    return cast(ExactVector, tuple(_gconjugate(component) for component in vector))


def _matrix_zero() -> ExactMatrix:
    return tuple(tuple(ZERO for _ in range(3)) for _ in range(3))


def _matrix_add(left: ExactMatrix, right: ExactMatrix) -> ExactMatrix:
    return tuple(
        tuple(_gadd(left[row][column], right[row][column]) for column in range(3))
        for row in range(3)
    )


def _matrix_scale(matrix: ExactMatrix, scalar: Fraction) -> ExactMatrix:
    return tuple(
        tuple(_gscale(matrix[row][column], scalar) for column in range(3)) for row in range(3)
    )


def _matrix_trace(matrix: ExactMatrix) -> GaussianRational:
    return _gadd(_gadd(matrix[0][0], matrix[1][1]), matrix[2][2])


def _field_add(target: ScalarField, mode: Mode, value: GaussianRational) -> None:
    updated = _gadd(target.get(mode, ZERO), value)
    if updated == ZERO:
        target.pop(mode, None)
    else:
        target[mode] = updated


def _matrix_field_add(target: MatrixField, mode: Mode, value: ExactMatrix) -> None:
    updated = _matrix_add(target.get(mode, _matrix_zero()), value)
    if all(component == ZERO for row in updated for component in row):
        target.pop(mode, None)
    else:
        target[mode] = updated


def _scalar_product(left: ScalarField, right: ScalarField) -> ScalarField:
    result: ScalarField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            _field_add(result, _mode_add(left_mode, right_mode), _gmul(left_value, right_value))
    return result


def _matrix_frobenius_product(left: MatrixField, right: MatrixField) -> ScalarField:
    result: ScalarField = {}
    for left_mode, left_matrix in left.items():
        for right_mode, right_matrix in right.items():
            value = ZERO
            for row in range(3):
                for column in range(3):
                    value = _gadd(
                        value,
                        _gmul(left_matrix[row][column], right_matrix[row][column]),
                    )
            _field_add(result, _mode_add(left_mode, right_mode), value)
    return result


def _matrix_product(left: MatrixField, right: MatrixField) -> MatrixField:
    result: MatrixField = {}
    for left_mode, left_matrix in left.items():
        for right_mode, right_matrix in right.items():
            product_rows: list[tuple[GaussianRational, ...]] = []
            for row in range(3):
                product_row: list[GaussianRational] = []
                for column in range(3):
                    value = ZERO
                    for inner in range(3):
                        value = _gadd(
                            value,
                            _gmul(left_matrix[row][inner], right_matrix[inner][column]),
                        )
                    product_row.append(value)
                product_rows.append(tuple(product_row))
            product = tuple(product_rows)
            _matrix_field_add(result, _mode_add(left_mode, right_mode), product)
    return result


def _base_field() -> VectorField:
    field: VectorField = {}
    for mode, coefficient in zip(POSITIVE_MODES, POSITIVE_COEFFICIENTS, strict=True):
        field[mode] = coefficient
        field[_mode_negate(mode)] = _vector_conjugate(coefficient)
    return field


def _scale_vector_field(field: VectorField, scalar: Fraction) -> VectorField:
    return {
        mode: cast(ExactVector, tuple(_gscale(component, scalar) for component in vector))
        for mode, vector in field.items()
    }


def _gradient(field: VectorField) -> MatrixField:
    return {
        mode: tuple(
            tuple(_gscale(_gi(vector[row]), Fraction(mode[column])) for column in range(3))
            for row in range(3)
        )
        for mode, vector in field.items()
    }


def _symmetric_and_skew(gradient: MatrixField) -> tuple[MatrixField, MatrixField]:
    symmetric: MatrixField = {}
    skew: MatrixField = {}
    for mode, matrix in gradient.items():
        symmetric[mode] = tuple(
            tuple(
                _gscale(_gadd(matrix[row][column], matrix[column][row]), Fraction(1, 2))
                for column in range(3)
            )
            for row in range(3)
        )
        skew[mode] = tuple(
            tuple(
                _gscale(_gadd(matrix[row][column], _gneg(matrix[column][row])), Fraction(1, 2))
                for column in range(3)
            )
            for row in range(3)
        )
    return symmetric, skew


def _partial_matrix_field(field: MatrixField, direction: int) -> MatrixField:
    return {
        mode: tuple(
            tuple(_gscale(_gi(value), Fraction(mode[direction])) for value in row) for row in matrix
        )
        for mode, matrix in field.items()
    }


def _laplacian_matrix_field(field: MatrixField) -> MatrixField:
    return {
        mode: _matrix_scale(matrix, Fraction(-_mode_norm_squared(mode)))
        for mode, matrix in field.items()
    }


def _pressure_source(gradient: MatrixField) -> ScalarField:
    source: ScalarField = {}
    for left_mode, left in gradient.items():
        for right_mode, right in gradient.items():
            trace_product = ZERO
            for row in range(3):
                for column in range(3):
                    trace_product = _gadd(
                        trace_product,
                        _gmul(left[row][column], right[column][row]),
                    )
            _field_add(source, _mode_add(left_mode, right_mode), _gneg(trace_product))
    return source


def _deviatoric_pressure_hessian(source: ScalarField) -> MatrixField:
    result: MatrixField = {}
    for mode, value in source.items():
        if mode == (0, 0, 0):
            continue
        norm_squared = Fraction(_mode_norm_squared(mode))
        result[mode] = tuple(
            tuple(
                _gscale(
                    value,
                    Fraction(mode[row] * mode[column], norm_squared)
                    - (Fraction(1, 3) if row == column else Fraction()),
                )
                for column in range(3)
            )
            for row in range(3)
        )
    return result


def _quartic_diffusion(strain: MatrixField) -> Fraction:
    strain_norm = _matrix_frobenius_product(strain, strain)
    gradient_norm: ScalarField = {}
    alignment_square: ScalarField = {}
    for direction in range(3):
        derivative = _partial_matrix_field(strain, direction)
        for mode, value in _matrix_frobenius_product(derivative, derivative).items():
            _field_add(gradient_norm, mode, value)
        alignment = _matrix_frobenius_product(strain, derivative)
        for mode, value in _scalar_product(alignment, alignment).items():
            _field_add(alignment_square, mode, value)
    first = _scalar_product(strain_norm, gradient_norm).get((0, 0, 0), ZERO)
    second = alignment_square.get((0, 0, 0), ZERO)
    result = _gadd(first, _gscale(second, Fraction(2)))
    if result[1] != 0:
        raise ValueError("quartic diffusion acquired an imaginary part")
    return result[0]


def _pressure_hessian_route(field: VectorField) -> tuple[Fraction, Fraction, Fraction, Fraction]:
    gradient = _gradient(field)
    strain, rotation = _symmetric_and_skew(gradient)
    source = _pressure_source(gradient)
    hessian_deviator = _deviatoric_pressure_hessian(source)
    quadratic = _matrix_product(strain, strain)
    for mode, value in _matrix_product(rotation, rotation).items():
        _matrix_field_add(quadratic, mode, value)
    for mode, value in hessian_deviator.items():
        _matrix_field_add(quadratic, mode, value)
    strain_norm = _matrix_frobenius_product(strain, strain)
    contraction = _matrix_frobenius_product(strain, quadratic)
    n4_value = _gneg(_scalar_product(strain_norm, contraction).get((0, 0, 0), ZERO))
    if n4_value[1] != 0:
        raise ValueError("quartic production acquired an imaginary part")
    pressure_zero = source.get((0, 0, 0), ZERO)
    traces = tuple(_matrix_trace(matrix) for matrix in hessian_deviator.values())
    trace_maximum = max((abs(value[0]) + abs(value[1]) for value in traces), default=Fraction())
    if any(value != ZERO for value in traces):
        raise ValueError("deviatoric pressure Hessian acquired a nonzero Gaussian trace")
    if pressure_zero[1] != 0:
        raise ValueError("pressure zero mode acquired an imaginary part")
    return n4_value[0], _quartic_diffusion(strain), pressure_zero[0], trace_maximum


def _convective_velocity(field: VectorField) -> VectorField:
    result: dict[Mode, list[GaussianRational]] = {}
    for left_mode, left in field.items():
        for right_mode, right in field.items():
            output_mode = _mode_add(left_mode, right_mode)
            output = result.setdefault(output_mode, [ZERO, ZERO, ZERO])
            directional_factor = ZERO
            for component in range(3):
                directional_factor = _gadd(
                    directional_factor,
                    _gscale(_gi(left[component]), Fraction(right_mode[component])),
                )
            for component in range(3):
                output[component] = _gadd(
                    output[component], _gmul(directional_factor, right[component])
                )
    return {
        mode: (values[0], values[1], values[2])
        for mode, values in result.items()
        if any(value != ZERO for value in values)
    }


def _euler_rhs(field: VectorField) -> VectorField:
    rhs: VectorField = {}
    for mode, convective in _convective_velocity(field).items():
        if mode == (0, 0, 0):
            projected = convective
        else:
            dot = ZERO
            for component in range(3):
                dot = _gadd(dot, _gscale(convective[component], Fraction(mode[component])))
            projected = cast(
                ExactVector,
                tuple(
                    _gadd(
                        convective[component],
                        _gscale(
                            dot,
                            Fraction(-mode[component], _mode_norm_squared(mode)),
                        ),
                    )
                    for component in range(3)
                ),
            )
        rhs[mode] = cast(ExactVector, tuple(_gneg(value) for value in projected))
    return rhs


def _f4_directional_derivative(field: VectorField, direction: VectorField) -> Fraction:
    strain, _ = _symmetric_and_skew(_gradient(field))
    strain_direction, _ = _symmetric_and_skew(_gradient(direction))
    strain_norm = _matrix_frobenius_product(strain, strain)
    contraction = _matrix_frobenius_product(strain, strain_direction)
    value = _scalar_product(strain_norm, contraction).get((0, 0, 0), ZERO)
    if value[1] != 0:
        raise ValueError("F4 directional derivative acquired an imaginary part")
    return value[0]


def _direct_euler_f4_derivative(field: VectorField) -> Fraction:
    return _f4_directional_derivative(field, _euler_rhs(field))


def _direct_laplacian_f4_derivative(field: VectorField) -> Fraction:
    direction: VectorField = {
        mode: cast(
            ExactVector,
            tuple(_gscale(component, Fraction(-_mode_norm_squared(mode))) for component in vector),
        )
        for mode, vector in field.items()
    }
    return _f4_directional_derivative(field, direction)


def _conjugate_pair_index(mode: Mode) -> int:
    for index, positive_mode in enumerate(POSITIVE_MODES):
        if mode in (positive_mode, _mode_negate(positive_mode)):
            return index
    raise ValueError("triad mode is absent from the certified conjugate pairs")


def _conjugate_pair_interaction_graph_connected() -> bool:
    adjacency = [set[int]() for _ in POSITIVE_MODES]
    for triad in (FIRST_TRIAD, SECOND_TRIAD):
        nodes = tuple(_conjugate_pair_index(mode) for mode in triad)
        for node in nodes:
            adjacency[node].update(other for other in nodes if other != node)
    visited = {0}
    frontier = [0]
    while frontier:
        node = frontier.pop()
        for neighbor in adjacency[node] - visited:
            visited.add(neighbor)
            frontier.append(neighbor)
    return len(visited) == len(POSITIVE_MODES)


def _validate_field_structure(field: VectorField) -> None:
    if (0, 0, 0) in field or len(field) != 10:
        raise ValueError("quartic field must have ten nonzero signed modes")
    for mode, coefficient in field.items():
        if field.get(_mode_negate(mode)) != _vector_conjugate(coefficient):
            raise ValueError("quartic field lost Hermitian reality")
        dot = ZERO
        for component in range(3):
            dot = _gadd(dot, _gscale(coefficient[component], Fraction(mode[component])))
        if dot != ZERO:
            raise ValueError("quartic field lost transversality")
    if tuple(sum(mode[index] for mode in FIRST_TRIAD) for index in range(3)) != (0, 0, 0):
        raise ValueError("first connectivity triad drifted")
    if tuple(sum(mode[index] for mode in SECOND_TRIAD) for index in range(3)) != (0, 0, 0):
        raise ValueError("second connectivity triad drifted")


def _fourier_coefficients() -> tuple[
    FourierCoefficient,
    FourierCoefficient,
    FourierCoefficient,
    FourierCoefficient,
    FourierCoefficient,
]:
    coefficients = tuple(
        FourierCoefficient(
            mode=mode,
            coefficient=cast(
                tuple[
                    GaussianRationalValue,
                    GaussianRationalValue,
                    GaussianRationalValue,
                ],
                tuple(GaussianRationalValue.from_gaussian(component) for component in coefficient),
            ),
        )
        for mode, coefficient in zip(POSITIVE_MODES, POSITIVE_COEFFICIENTS, strict=True)
    )
    return cast(
        tuple[
            FourierCoefficient,
            FourierCoefficient,
            FourierCoefficient,
            FourierCoefficient,
            FourierCoefficient,
        ],
        coefficients,
    )


def _build_mathematical_payload() -> QuarticStrainPressureMathematicalPayload:
    field = _base_field()
    _validate_field_structure(field)
    n4, d4, pressure_zero, trace_maximum = _pressure_hessian_route(field)
    direct_euler = _direct_euler_f4_derivative(field)
    direct_laplacian = _direct_laplacian_f4_derivative(field)
    negated = _pressure_hessian_route(_scale_vector_field(field, Fraction(-1)))
    doubled = _pressure_hessian_route(_scale_vector_field(field, Fraction(2)))
    return QuarticStrainPressureMathematicalPayload(
        support=SupportCertificate(
            positive_coefficients=_fourier_coefficients(),
            negative_modes_are_conjugates=True,
            smooth_trigonometric_polynomial=True,
            real=True,
            mean_zero=True,
            divergence_free=True,
            conjugate_pair_interaction_graph_connected=True,
            positive_mode_count=5,
            signed_mode_count=10,
            lattice_rank=3,
            determinant_witness=1,
            first_triad=FIRST_TRIAD,
            second_triad=SECOND_TRIAD,
            shared_mode=(1, 0, 0),
            first_projected_euler_interaction="Euler_RHS_hat(1,1,0)=(0,0,-2i)",
            second_projected_euler_interaction="Euler_RHS_hat(1,0,1)=(0,-2i,0)",
        ),
        identity=QuarticIdentityCertificate(
            torus="T3=(R/2piZ)^3",
            fourier_convention="u(x)=sum_k_u_hat(k)*exp(i*k_dot_x)",
            functional="F4(u)=1/4*integral_T3_abs(S)^4",
            strain_equation="D_t_S=-(S^2+Omega^2)-Hessian(p)+nu*Laplacian(S)",
            pressure_poisson="Laplacian(p)=-trace((gradient_u)^2)",
            pressure_decomposition="Hessian(p)=Hessian_dev(p)+(Laplacian(p)/3)*I",
            exact_identity="dF4/dt=N4-nu*D4",
            n4_definition=("N4=-integral_abs(S)^2*S:(S^2+Omega^2+Hessian_dev(p))"),
            n4_scope=(
                "N4_is_total_Euler_strain_production_including_S2_Omega2_and_Hessian_dev_"
                "pressure_not_the_pressure_contribution_alone"
            ),
            d4_definition=("D4=integral_[abs(S)^2*abs(gradient_S)^2+2*sum_j(S:partial_j_S)^2]"),
            n4_over_volume=ExactRational.from_fraction(n4),
            d4_over_volume=ExactRational.from_fraction(d4),
            pressure_source_zero_mode=ExactRational.from_fraction(pressure_zero),
            pressure_hessian_trace_maximum=ExactRational.from_fraction(trace_maximum),
            direct_euler_f4_derivative_over_volume=ExactRational.from_fraction(direct_euler),
            direct_laplacian_f4_derivative_over_volume=ExactRational.from_fraction(
                direct_laplacian
            ),
            diffusion_nonnegative=True,
            exact_f4_identity_certified=True,
            euler_route_matches_pressure_route=True,
            laplacian_route_matches_diffusion_route=True,
        ),
        scaling=ScalingCertificate(
            amplitude_family="v_a=a*v_for_a>0",
            n4_scaling="N4(v_a)=a^5*N4(v)",
            d4_scaling="D4(v_a)=a^4*D4(v)",
            n4_is_odd=True,
            d4_is_even=True,
            n4_amplitude_degree=5,
            d4_amplitude_degree=4,
            negated_n4_over_volume=ExactRational.from_fraction(negated[0]),
            negated_d4_over_volume=ExactRational.from_fraction(negated[1]),
            doubled_n4_over_volume=ExactRational.from_fraction(doubled[0]),
            doubled_d4_over_volume=ExactRational.from_fraction(doubled[1]),
        ),
        no_go=CoercivityNoGoCertificate(
            threshold_ratio=ExactRational.from_fraction(COERCIVITY_THRESHOLD_RATIO),
            universal_statement=(
                "for_every_finite_C>=0_and_nu>0_every_a>C*nu*5805/1019_violates_"
                "N4(a*v)<=C*nu*D4(a*v)"
            ),
            initial_growth_statement=(
                "for_every_a>nu*5805/1019_the_local_smooth_NS_solution_u_a_with_"
                "u_a(0)=a*v_has_dF4(u_a(t))/dt_at_t0=N4(a*v)-nu*D4(a*v)>0"
            ),
            refuted_route=(
                "universal_instantaneous_quartic_dissipation_domination_and_F4_global_"
                "Lyapunov_route"
            ),
        ),
        tao_filter=TaoOracleCertificate(
            true_ns_input="local_material_strain_equation_plus_the_exact_pressure_Poisson_source",
            averaged_equation_result=(
                "the_identity_is_not_asserted_for_Tao_averaged_Euler_bilinear_operators"
            ),
            negative_oracle_boundary=(
                "no_absolute_value_or_operator_norm_pressure_replacement_is_certified_here"
            ),
            surviving_target="trajectory-dependent_signed_pressure-alignment_estimate",
        ),
        truth_boundary=TruthBoundary(
            exact_sparse_fourier_convolution_certified=True,
            full_continuum_identity_at_the_initial_field_certified=True,
            universal_instantaneous_n4_coercivity_refuted=True,
            f4_global_lyapunov_route_refuted=True,
            all_pressure_hessian_depletion_refuted=False,
            trajectory_dependent_pressure_alignment_refuted=False,
            global_regularity_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="EXACT_INSTANTANEOUS_QUARTIC_COERCIVITY_NO_GO_ONLY",
        ),
    )


def mathematical_digest(payload: QuarticStrainPressureMathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_quartic_strain_pressure_coercivity_no_go() -> (
    QuarticStrainPressureCoercivityNoGoCertificate
):
    payload = _build_mathematical_payload()
    return QuarticStrainPressureCoercivityNoGoCertificate(
        **payload.model_dump(),
        schema_version="quartic-strain-pressure-coercivity-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def exact_scaled_quartic_values(amplitude: Fraction) -> tuple[Fraction, Fraction]:
    if amplitude <= 0:
        raise ValueError("amplitude must be positive")
    return amplitude**5 * N4_OVER_VOLUME, amplitude**4 * D4_OVER_VOLUME


def exact_f4_growth_rate_over_volume(amplitude: Fraction, viscosity: Fraction) -> Fraction:
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    n4, d4 = exact_scaled_quartic_values(amplitude)
    return n4 - viscosity * d4


def exact_violating_amplitude(coefficient: Fraction, viscosity: Fraction) -> Fraction:
    if coefficient < 0:
        raise ValueError("coefficient must be nonnegative")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    return coefficient * viscosity * COERCIVITY_THRESHOLD_RATIO + 1


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_quartic_strain_pressure_evidence_summary(
    root: Path,
) -> QuarticStrainPressureEvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    stored_certificate = QuarticStrainPressureCoercivityNoGoCertificate.model_validate_json(
        certificate_path.read_text()
    )
    if stored_certificate != build_quartic_strain_pressure_coercivity_no_go():
        raise ValueError("stored quartic certificate does not match the exact reconstruction")
    artifacts = cast(
        tuple[
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
        ],
        tuple(
            EvidenceArtifact(role=role, path=path, sha256=_sha256_path(root / path))
            for role, path in EXPECTED_EVIDENCE_ARTIFACTS
        ),
    )
    return QuarticStrainPressureEvidenceSummary(
        schema_version="quartic-strain-pressure-coercivity-no-go-summary-v1",
        scope="universal_instantaneous_quartic_coercivity_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "N4_over_volume_is_2038_over_15_D4_over_volume_is_774_and_amplitude_"
            "scaling_refutes_every_finite_universal_instantaneous_coercivity_coefficient"
        ),
        next_gate="trajectory-dependent_signed_pressure-alignment_estimate",
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_quartic_strain_pressure_evidence_summary(
    root: Path, summary_path: Path
) -> QuarticStrainPressureEvidenceSummary:
    stored = QuarticStrainPressureEvidenceSummary.model_validate_json(summary_path.read_text())
    rebuilt = build_quartic_strain_pressure_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("quartic evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_quartic_strain_pressure_coercivity_no_go().model_dump_json(indent=2) + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_quartic_strain_pressure_evidence_summary(root).model_dump_json(indent=2) + "\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("output", type=Path)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("root", type=Path)
    verify_parser.add_argument("summary", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        _write_certificate(arguments.output)
    elif arguments.command == "summary":
        _write_summary(arguments.root, arguments.output)
    else:
        verify_quartic_strain_pressure_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
