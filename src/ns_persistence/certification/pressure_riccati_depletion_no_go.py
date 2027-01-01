from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import quartic_strain_pressure_coercivity_no_go as quartic

type ExactScalar = Fraction
type GaussianRational = tuple[ExactScalar, ExactScalar]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactMatrix = tuple[tuple[GaussianRational, ...], ...]
type Mode = tuple[int, int, int]
type ScalarField = dict[Mode, GaussianRational]
type VectorField = dict[Mode, ExactVector]
type MatrixField = dict[Mode, ExactMatrix]
type DiagnosticLabel = str
type EvidenceRole = Literal[
    "python_source",
    "witness_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

ZERO: GaussianRational = (Fraction(), Fraction())
QUARTIC_WITNESS_MATHEMATICAL_SHA256 = (
    "5c592ea369fbcc383507f5109140e3a312ae6e15c232a0fdb2cfb4a55ce733bf"
)
E_OVER_VOLUME = Fraction(18)
PALINSTROPHY_OVER_VOLUME = Fraction(60)
STRETCHING_OVER_VOLUME = Fraction(4)
EULER_STRETCHING_DERIVATIVE_OVER_VOLUME = Fraction(536, 3)
LAPLACIAN_STRETCHING_DERIVATIVE_OVER_VOLUME = Fraction(-16)
RICCATI_ASYMPTOTIC_FACTOR = Fraction(201)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "invariants",
    "identity",
    "positive_ray",
    "negative_ray",
    "no_go",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_depletion_no_go.py",
    ),
    (
        "witness_source",
        "src/ns_persistence/certification/quartic_strain_pressure_coercivity_no_go.py",
    ),
    ("proof", "proofs/pressure-riccati-depletion-no-go.md"),
    ("research_record", "research/pressure-riccati-depletion-no-go.md"),
    ("evidence_readme", "research/runs/pressure-riccati-depletion-no-go/README.md"),
    (
        "certificate",
        "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json",
    ),
    ("test", "tests/test_pressure_riccati_depletion_no_go.py"),
)


class _RiccatiModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_RiccatiModel):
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


class SourceWitnessCertificate(_RiccatiModel):
    source_schema: Literal["quartic-strain-pressure-coercivity-no-go-v1"]
    source_mathematical_sha256: Sha256Digest
    smooth_trigonometric_polynomial: Literal[True]
    real: Literal[True]
    mean_zero: Literal[True]
    divergence_free: Literal[True]
    conjugate_pair_interaction_graph_connected: Literal[True]
    lattice_rank: Literal[3]
    determinant_witness: Literal[1]

    @model_validator(mode="after")
    def exact_source(self) -> Self:
        source = quartic.build_quartic_strain_pressure_coercivity_no_go()
        if self.source_mathematical_sha256 != QUARTIC_WITNESS_MATHEMATICAL_SHA256:
            raise ValueError("pressure Riccati source hash drifted")
        if source.mathematical_sha256 != self.source_mathematical_sha256:
            raise ValueError("quartic witness mathematical source changed")
        if not (
            source.support.smooth_trigonometric_polynomial
            and source.support.real
            and source.support.mean_zero
            and source.support.divergence_free
            and source.support.conjugate_pair_interaction_graph_connected
            and source.support.lattice_rank == 3
            and source.support.determinant_witness == 1
        ):
            raise ValueError("quartic witness structure changed")
        return self


class RiccatiInvariantCertificate(_RiccatiModel):
    normalization: Literal["every_displayed_integral_is_divided_by_volume_(2pi)^3"]
    enstrophy: ExactRational
    palinstrophy: ExactRational
    stretching: ExactRational
    euler_stretching_derivative: ExactRational
    laplacian_stretching_derivative: ExactRational
    euler_directional_terms: tuple[ExactRational, ExactRational, ExactRational]
    pressure_strain_square_term: ExactRational
    pressure_hessian_term: ExactRational
    laplacian_directional_terms: tuple[ExactRational, ExactRational, ExactRational]
    viscous_laplacian_vorticity_term: ExactRational
    viscous_laplacian_strain_term: ExactRational
    euler_enstrophy_derivative: ExactRational
    laplacian_enstrophy_derivative: ExactRational
    directional_and_material_routes_agree: Literal[True]

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        values = _exact_base_values()
        observed = (
            self.enstrophy.as_fraction(),
            self.palinstrophy.as_fraction(),
            self.stretching.as_fraction(),
            self.euler_stretching_derivative.as_fraction(),
            self.laplacian_stretching_derivative.as_fraction(),
            tuple(value.as_fraction() for value in self.euler_directional_terms),
            self.pressure_strain_square_term.as_fraction(),
            self.pressure_hessian_term.as_fraction(),
            tuple(value.as_fraction() for value in self.laplacian_directional_terms),
            self.viscous_laplacian_vorticity_term.as_fraction(),
            self.viscous_laplacian_strain_term.as_fraction(),
            self.euler_enstrophy_derivative.as_fraction(),
            self.laplacian_enstrophy_derivative.as_fraction(),
        )
        if observed != values:
            raise ValueError("pressure Riccati exact invariants drifted")
        return self


class RiccatiIdentityCertificate(_RiccatiModel):
    enstrophy_definition: Literal["E=(1/2)*integral_abs(omega)^2"]
    stretching_definition: Literal["R=integral_omega_transpose*S*omega"]
    palinstrophy_definition: Literal["P=integral_abs(gradient_omega)^2"]
    logarithmic_stretching: Literal["r=R/E"]
    enstrophy_identity: Literal["E_prime=R-nu*P"]
    pressure_term: Literal["Q_p=integral_omega_transpose*(S^2-Hessian(p))*omega"]
    viscous_term: Literal[
        "Q_nu=2*integral_Delta(omega)_dot_S*omega+integral_omega_transpose*Delta(S)*omega"
    ]
    riccati_identity: Literal["r_prime=[(Q_p+nu*Q_nu)/E+nu*r*P/E]-r^2"]
    true_ns_material_identity_certified: Literal[True]


class PositiveRayCertificate(_RiccatiModel):
    domain: Literal["u=A*v_with_A>0"]
    r_formula: Literal["r=2*A/9"]
    qcal_formula: Literal["Qcal_nu=(268/27)*A^2-(4/27)*nu*A"]
    quotient_formula: Literal["Qcal_nu/r^2=201-3*nu/A"]
    asymptotic_factor: ExactRational
    dangerous_region: Literal["r>0"]

    @model_validator(mode="after")
    def exact_factor(self) -> Self:
        if self.asymptotic_factor.as_fraction() != RICCATI_ASYMPTOTIC_FACTOR:
            raise ValueError("positive-ray Riccati factor drifted")
        return self


class NegativeRayCertificate(_RiccatiModel):
    domain: Literal["u=-A*v_with_A>0"]
    r_formula: Literal["r=-2*A/9"]
    r_positive_part_squared: Literal["r_+^2=0"]
    qcal_formula: Literal["Qcal_nu=(268/27)*A^2+(4/27)*nu*A"]
    unbounded_positive_correction: Literal[True]


class RiccatiNoGoCertificate(_RiccatiModel):
    candidate_bound: Literal["Qcal_nu(u)<=theta*r_+(u)^2+C0*nu^2*lambda1^2"]
    literal_all_state_result: Literal[
        "for_every_finite_theta_and_C0>=0_and_nu_lambda1>0_the_negative_ray_violates_the_bound_"
        "at_all_sufficiently_large_A"
    ]
    dangerous_region_result: Literal[
        "for_every_theta<201_and_finite_C0>=0_and_nu_lambda1>0_the_positive_ray_violates_the_"
        "bound_at_all_sufficiently_large_A"
    ]
    positive_ray_threshold_is_asymptotically_sharp_on_this_ray: Literal[True]
    required_regularity_coefficient_theta_less_than_one_is_refuted: Literal[True]


class TruthBoundary(_RiccatiModel):
    exact_sparse_fourier_convolution_certified: Literal[True]
    true_three_dimensional_periodic_state: Literal[True]
    literal_all_state_instantaneous_candidate_refuted: Literal[True]
    positive_r_instantaneous_candidate_refuted_below_201: Literal[True]
    every_pressure_hessian_estimate_refuted: Literal[False]
    trajectory_dependent_corrector_refuted: Literal[False]
    time_integrated_depletion_refuted: Literal[False]
    global_regularity_certified: Literal[False]
    finite_time_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["EXACT_INSTANTANEOUS_PRESSURE_RICCATI_NO_GO_ONLY"]


class PressureRiccatiMathematicalPayload(_RiccatiModel):
    source: SourceWitnessCertificate
    invariants: RiccatiInvariantCertificate
    identity: RiccatiIdentityCertificate
    positive_ray: PositiveRayCertificate
    negative_ray: NegativeRayCertificate
    no_go: RiccatiNoGoCertificate
    truth_boundary: TruthBoundary


class PressureRiccatiDepletionNoGoCertificate(PressureRiccatiMathematicalPayload):
    schema_version: Literal["pressure-riccati-depletion-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("pressure Riccati mathematical payload digest mismatch")
        return self


class PositiveRayValues(_RiccatiModel):
    amplitude: ExactRational
    viscosity: ExactRational
    r: ExactRational
    r_squared: ExactRational
    qcal_nu: ExactRational
    qcal_over_r_squared: ExactRational


class NegativeRayValues(_RiccatiModel):
    amplitude_magnitude: ExactRational
    viscosity: ExactRational
    r: ExactRational
    r_positive_part_squared: ExactRational
    qcal_nu: ExactRational


class EvidenceArtifact(_RiccatiModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiEvidenceSummary(_RiccatiModel):
    schema_version: Literal["pressure-riccati-depletion-no-go-summary-v1"]
    scope: Literal["instantaneous_pressure_riccati_depletion_no_go_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal[
        "the_literal_r_positive_part_bound_fails_for_every_finite_theta_and_its_positive_r_"
        "restriction_fails_for_every_theta_below_201"
    ]
    next_gate: Literal["trajectory-dependent_or_time-integrated_signed_pressure_corrector"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("pressure Riccati artifact roles or paths drifted")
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


def _gscale(value: GaussianRational, scalar: ExactScalar) -> GaussianRational:
    return scalar * value[0], scalar * value[1]


def _gconjugate(value: GaussianRational) -> GaussianRational:
    return value[0], -value[1]


def _gi(value: GaussianRational) -> GaussianRational:
    return -value[1], value[0]


def _mode_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _mode_negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _mode_norm_squared(mode: Mode) -> SignedInteger:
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


def _scalar_field_add(target: ScalarField, mode: Mode, value: GaussianRational) -> None:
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


def _base_field() -> VectorField:
    field: VectorField = {}
    for mode, coefficient in zip(
        quartic.POSITIVE_MODES, quartic.POSITIVE_COEFFICIENTS, strict=True
    ):
        field[mode] = coefficient
        field[_mode_negate(mode)] = _vector_conjugate(coefficient)
    _validate_field(field)
    return field


def _validate_field(field: VectorField) -> None:
    if len(field) != 10 or (0, 0, 0) in field:
        raise ValueError("pressure Riccati witness support drifted")
    for mode, coefficient in field.items():
        if field.get(_mode_negate(mode)) != _vector_conjugate(coefficient):
            raise ValueError("pressure Riccati witness lost Hermitian reality")
        dot = ZERO
        for index in range(3):
            dot = _gadd(dot, _gscale(coefficient[index], Fraction(mode[index])))
        if dot != ZERO:
            raise ValueError("pressure Riccati witness lost transversality")


def _gradient(field: VectorField) -> MatrixField:
    return {
        mode: tuple(
            tuple(_gscale(_gi(vector[row]), Fraction(mode[column])) for column in range(3))
            for row in range(3)
        )
        for mode, vector in field.items()
    }


def _strain(field: VectorField) -> MatrixField:
    return {
        mode: tuple(
            tuple(
                _gscale(
                    _gadd(
                        _gscale(_gi(vector[row]), Fraction(mode[column])),
                        _gscale(_gi(vector[column]), Fraction(mode[row])),
                    ),
                    Fraction(1, 2),
                )
                for column in range(3)
            )
            for row in range(3)
        )
        for mode, vector in field.items()
    }


def _curl(field: VectorField) -> VectorField:
    result: VectorField = {}
    for mode, vector in field.items():
        cross = (
            _gadd(
                _gscale(vector[2], Fraction(mode[1])),
                _gscale(vector[1], Fraction(-mode[2])),
            ),
            _gadd(
                _gscale(vector[0], Fraction(mode[2])),
                _gscale(vector[2], Fraction(-mode[0])),
            ),
            _gadd(
                _gscale(vector[1], Fraction(mode[0])),
                _gscale(vector[0], Fraction(-mode[1])),
            ),
        )
        result[mode] = cast(ExactVector, tuple(_gi(component) for component in cross))
    return result


def _laplacian_vector(field: VectorField) -> VectorField:
    return {
        mode: cast(
            ExactVector,
            tuple(_gscale(component, Fraction(-_mode_norm_squared(mode))) for component in vector),
        )
        for mode, vector in field.items()
    }


def _laplacian_matrix(field: MatrixField) -> MatrixField:
    return {
        mode: tuple(
            tuple(_gscale(component, Fraction(-_mode_norm_squared(mode))) for component in row)
            for row in matrix
        )
        for mode, matrix in field.items()
    }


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
    result: VectorField = {}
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
        result[mode] = cast(ExactVector, tuple(_gneg(component) for component in projected))
    return result


def _pressure_source(field: VectorField) -> ScalarField:
    gradient = _gradient(field)
    source: ScalarField = {}
    for left_mode, left in gradient.items():
        for right_mode, right in gradient.items():
            value = ZERO
            for row in range(3):
                for column in range(3):
                    value = _gadd(value, _gmul(left[row][column], right[column][row]))
            _scalar_field_add(source, _mode_add(left_mode, right_mode), _gneg(value))
    return source


def _pressure_hessian(field: VectorField) -> MatrixField:
    result: MatrixField = {}
    for mode, source in _pressure_source(field).items():
        if mode == (0, 0, 0):
            continue
        norm_squared = _mode_norm_squared(mode)
        result[mode] = tuple(
            tuple(
                _gscale(source, Fraction(mode[row] * mode[column], norm_squared))
                for column in range(3)
            )
            for row in range(3)
        )
    return result


def _matrix_product(left: MatrixField, right: MatrixField) -> MatrixField:
    result: MatrixField = {}
    for left_mode, left_matrix in left.items():
        for right_mode, right_matrix in right.items():
            rows: list[tuple[GaussianRational, ...]] = []
            for row in range(3):
                values: list[GaussianRational] = []
                for column in range(3):
                    value = ZERO
                    for inner in range(3):
                        value = _gadd(
                            value,
                            _gmul(left_matrix[row][inner], right_matrix[inner][column]),
                        )
                    values.append(value)
                rows.append(tuple(values))
            _matrix_field_add(result, _mode_add(left_mode, right_mode), tuple(rows))
    return result


def _zero_vector_dot(left: VectorField, right: VectorField) -> ExactScalar:
    value = ZERO
    for mode, left_vector in left.items():
        right_vector = right.get(_mode_negate(mode))
        if right_vector is None:
            continue
        for component in range(3):
            value = _gadd(value, _gmul(left_vector[component], right_vector[component]))
    return _real(value, "vector dot product")


def _zero_vector_matrix_vector(
    left: VectorField, matrix: MatrixField, right: VectorField
) -> ExactScalar:
    value = ZERO
    for left_mode, left_vector in left.items():
        for matrix_mode, matrix_value in matrix.items():
            right_mode = _mode_negate(_mode_add(left_mode, matrix_mode))
            right_vector = right.get(right_mode)
            if right_vector is None:
                continue
            for row in range(3):
                for column in range(3):
                    value = _gadd(
                        value,
                        _gmul(
                            _gmul(left_vector[row], matrix_value[row][column]),
                            right_vector[column],
                        ),
                    )
    return _real(value, "vector-matrix-vector contraction")


def _real(value: GaussianRational, label: DiagnosticLabel) -> ExactScalar:
    if value[1] != 0:
        raise ValueError(f"{label} acquired an imaginary part")
    return value[0]


def _stretching(field: VectorField) -> ExactScalar:
    omega = _curl(field)
    return _zero_vector_matrix_vector(omega, _strain(field), omega)


def _stretching_directional_terms(
    field: VectorField, direction: VectorField
) -> tuple[ExactScalar, ExactScalar, ExactScalar]:
    omega = _curl(field)
    omega_direction = _curl(direction)
    strain = _strain(field)
    strain_direction = _strain(direction)
    return (
        _zero_vector_matrix_vector(omega_direction, strain, omega),
        _zero_vector_matrix_vector(omega, strain_direction, omega),
        _zero_vector_matrix_vector(omega, strain, omega_direction),
    )


def _pressure_terms(field: VectorField) -> tuple[ExactScalar, ExactScalar]:
    omega = _curl(field)
    strain = _strain(field)
    return (
        _zero_vector_matrix_vector(omega, _matrix_product(strain, strain), omega),
        -_zero_vector_matrix_vector(omega, _pressure_hessian(field), omega),
    )


def _viscous_terms(field: VectorField) -> tuple[ExactScalar, ExactScalar]:
    omega = _curl(field)
    strain = _strain(field)
    return (
        2 * _zero_vector_matrix_vector(_laplacian_vector(omega), strain, omega),
        _zero_vector_matrix_vector(omega, _laplacian_matrix(strain), omega),
    )


def _exact_base_values() -> tuple[
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
    tuple[ExactScalar, ExactScalar, ExactScalar],
    ExactScalar,
    ExactScalar,
    tuple[ExactScalar, ExactScalar, ExactScalar],
    ExactScalar,
    ExactScalar,
    ExactScalar,
    ExactScalar,
]:
    field = _base_field()
    omega = _curl(field)
    euler = _euler_rhs(field)
    laplacian = _laplacian_vector(field)
    enstrophy = _zero_vector_dot(omega, omega) / 2
    palinstrophy = -_zero_vector_dot(omega, _laplacian_vector(omega))
    stretching = _stretching(field)
    euler_terms = _stretching_directional_terms(field, euler)
    laplacian_terms = _stretching_directional_terms(field, laplacian)
    pressure_terms = _pressure_terms(field)
    viscous_terms = _viscous_terms(field)
    values = (
        enstrophy,
        palinstrophy,
        stretching,
        sum(euler_terms, Fraction()),
        sum(laplacian_terms, Fraction()),
        euler_terms,
        pressure_terms[0],
        pressure_terms[1],
        laplacian_terms,
        viscous_terms[0],
        viscous_terms[1],
        _zero_vector_dot(omega, _curl(euler)),
        _zero_vector_dot(omega, _curl(laplacian)),
    )
    expected = (
        E_OVER_VOLUME,
        PALINSTROPHY_OVER_VOLUME,
        STRETCHING_OVER_VOLUME,
        EULER_STRETCHING_DERIVATIVE_OVER_VOLUME,
        LAPLACIAN_STRETCHING_DERIVATIVE_OVER_VOLUME,
        (Fraction(168), Fraction(-472, 3), Fraction(168)),
        Fraction(168),
        Fraction(32, 3),
        (Fraction(-8), Fraction(), Fraction(-8)),
        Fraction(-16),
        Fraction(),
        STRETCHING_OVER_VOLUME,
        -PALINSTROPHY_OVER_VOLUME,
    )
    if values != expected:
        raise ValueError("independent pressure Riccati reconstruction changed")
    return values


def _rational_tuple(values: tuple[ExactScalar, ...]) -> tuple[ExactRational, ...]:
    return tuple(ExactRational.from_fraction(value) for value in values)


def _build_mathematical_payload() -> PressureRiccatiMathematicalPayload:
    values = _exact_base_values()
    return PressureRiccatiMathematicalPayload(
        source=SourceWitnessCertificate(
            source_schema="quartic-strain-pressure-coercivity-no-go-v1",
            source_mathematical_sha256=QUARTIC_WITNESS_MATHEMATICAL_SHA256,
            smooth_trigonometric_polynomial=True,
            real=True,
            mean_zero=True,
            divergence_free=True,
            conjugate_pair_interaction_graph_connected=True,
            lattice_rank=3,
            determinant_witness=1,
        ),
        invariants=RiccatiInvariantCertificate(
            normalization="every_displayed_integral_is_divided_by_volume_(2pi)^3",
            enstrophy=ExactRational.from_fraction(values[0]),
            palinstrophy=ExactRational.from_fraction(values[1]),
            stretching=ExactRational.from_fraction(values[2]),
            euler_stretching_derivative=ExactRational.from_fraction(values[3]),
            laplacian_stretching_derivative=ExactRational.from_fraction(values[4]),
            euler_directional_terms=cast(
                tuple[ExactRational, ExactRational, ExactRational], _rational_tuple(values[5])
            ),
            pressure_strain_square_term=ExactRational.from_fraction(values[6]),
            pressure_hessian_term=ExactRational.from_fraction(values[7]),
            laplacian_directional_terms=cast(
                tuple[ExactRational, ExactRational, ExactRational], _rational_tuple(values[8])
            ),
            viscous_laplacian_vorticity_term=ExactRational.from_fraction(values[9]),
            viscous_laplacian_strain_term=ExactRational.from_fraction(values[10]),
            euler_enstrophy_derivative=ExactRational.from_fraction(values[11]),
            laplacian_enstrophy_derivative=ExactRational.from_fraction(values[12]),
            directional_and_material_routes_agree=True,
        ),
        identity=RiccatiIdentityCertificate(
            enstrophy_definition="E=(1/2)*integral_abs(omega)^2",
            stretching_definition="R=integral_omega_transpose*S*omega",
            palinstrophy_definition="P=integral_abs(gradient_omega)^2",
            logarithmic_stretching="r=R/E",
            enstrophy_identity="E_prime=R-nu*P",
            pressure_term="Q_p=integral_omega_transpose*(S^2-Hessian(p))*omega",
            viscous_term=(
                "Q_nu=2*integral_Delta(omega)_dot_S*omega+integral_omega_transpose*Delta(S)*omega"
            ),
            riccati_identity="r_prime=[(Q_p+nu*Q_nu)/E+nu*r*P/E]-r^2",
            true_ns_material_identity_certified=True,
        ),
        positive_ray=PositiveRayCertificate(
            domain="u=A*v_with_A>0",
            r_formula="r=2*A/9",
            qcal_formula="Qcal_nu=(268/27)*A^2-(4/27)*nu*A",
            quotient_formula="Qcal_nu/r^2=201-3*nu/A",
            asymptotic_factor=ExactRational.from_fraction(RICCATI_ASYMPTOTIC_FACTOR),
            dangerous_region="r>0",
        ),
        negative_ray=NegativeRayCertificate(
            domain="u=-A*v_with_A>0",
            r_formula="r=-2*A/9",
            r_positive_part_squared="r_+^2=0",
            qcal_formula="Qcal_nu=(268/27)*A^2+(4/27)*nu*A",
            unbounded_positive_correction=True,
        ),
        no_go=RiccatiNoGoCertificate(
            candidate_bound="Qcal_nu(u)<=theta*r_+(u)^2+C0*nu^2*lambda1^2",
            literal_all_state_result=(
                "for_every_finite_theta_and_C0>=0_and_nu_lambda1>0_the_negative_ray_"
                "violates_the_bound_at_all_sufficiently_large_A"
            ),
            dangerous_region_result=(
                "for_every_theta<201_and_finite_C0>=0_and_nu_lambda1>0_the_positive_ray_"
                "violates_the_bound_at_all_sufficiently_large_A"
            ),
            positive_ray_threshold_is_asymptotically_sharp_on_this_ray=True,
            required_regularity_coefficient_theta_less_than_one_is_refuted=True,
        ),
        truth_boundary=TruthBoundary(
            exact_sparse_fourier_convolution_certified=True,
            true_three_dimensional_periodic_state=True,
            literal_all_state_instantaneous_candidate_refuted=True,
            positive_r_instantaneous_candidate_refuted_below_201=True,
            every_pressure_hessian_estimate_refuted=False,
            trajectory_dependent_corrector_refuted=False,
            time_integrated_depletion_refuted=False,
            global_regularity_certified=False,
            finite_time_blowup_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="EXACT_INSTANTANEOUS_PRESSURE_RICCATI_NO_GO_ONLY",
        ),
    )


def mathematical_digest(payload: PressureRiccatiMathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_depletion_no_go() -> PressureRiccatiDepletionNoGoCertificate:
    payload = _build_mathematical_payload()
    return PressureRiccatiDepletionNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-depletion-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def exact_positive_ray_values(amplitude: ExactScalar, viscosity: ExactScalar) -> PositiveRayValues:
    if amplitude <= 0:
        raise ValueError("amplitude must be positive")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    r = Fraction(2, 9) * amplitude
    qcal = Fraction(268, 27) * amplitude**2 - Fraction(4, 27) * viscosity * amplitude
    return PositiveRayValues(
        amplitude=ExactRational.from_fraction(amplitude),
        viscosity=ExactRational.from_fraction(viscosity),
        r=ExactRational.from_fraction(r),
        r_squared=ExactRational.from_fraction(r**2),
        qcal_nu=ExactRational.from_fraction(qcal),
        qcal_over_r_squared=ExactRational.from_fraction(qcal / r**2),
    )


def exact_negative_ray_values(amplitude: ExactScalar, viscosity: ExactScalar) -> NegativeRayValues:
    if amplitude <= 0:
        raise ValueError("amplitude must be positive")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    return NegativeRayValues(
        amplitude_magnitude=ExactRational.from_fraction(amplitude),
        viscosity=ExactRational.from_fraction(viscosity),
        r=ExactRational.from_fraction(Fraction(-2, 9) * amplitude),
        r_positive_part_squared=ExactRational.from_fraction(Fraction()),
        qcal_nu=ExactRational.from_fraction(
            Fraction(268, 27) * amplitude**2 + Fraction(4, 27) * viscosity * amplitude
        ),
    )


def exact_positive_violating_amplitude(
    theta: ExactScalar,
    c0: ExactScalar,
    viscosity: ExactScalar,
    lambda1: ExactScalar,
) -> ExactScalar:
    delta = RICCATI_ASYMPTOTIC_FACTOR - theta
    if delta <= 0:
        raise ValueError("theta must be less than 201")
    _validate_bound_parameters(c0, viscosity, lambda1)
    return viscosity * (Fraction(1) + Fraction(6) / delta + Fraction(27, 4) * c0 * lambda1**2)


def exact_negative_violating_amplitude(
    c0: ExactScalar, viscosity: ExactScalar, lambda1: ExactScalar
) -> ExactScalar:
    _validate_bound_parameters(c0, viscosity, lambda1)
    return viscosity * (Fraction(1) + Fraction(27, 268) * c0 * lambda1**2)


def exact_candidate_margin(
    signed_amplitude: ExactScalar,
    viscosity: ExactScalar,
    theta: ExactScalar,
    c0: ExactScalar,
    lambda1: ExactScalar,
) -> ExactScalar:
    if signed_amplitude == 0:
        raise ValueError("signed amplitude must be nonzero")
    _validate_bound_parameters(c0, viscosity, lambda1)
    r = Fraction(2, 9) * signed_amplitude
    qcal = Fraction(268, 27) * signed_amplitude**2 - Fraction(4, 27) * viscosity * signed_amplitude
    return qcal - theta * max(r, Fraction()) ** 2 - c0 * viscosity**2 * lambda1**2


def _validate_bound_parameters(
    c0: ExactScalar, viscosity: ExactScalar, lambda1: ExactScalar
) -> None:
    if c0 < 0:
        raise ValueError("C0 must be nonnegative")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    if lambda1 <= 0:
        raise ValueError("lambda1 must be positive")


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_pressure_riccati_evidence_summary(root: Path) -> PressureRiccatiEvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[5][1]
    stored_certificate = PressureRiccatiDepletionNoGoCertificate.model_validate_json(
        certificate_path.read_text()
    )
    if stored_certificate != build_pressure_riccati_depletion_no_go():
        raise ValueError("stored pressure Riccati certificate does not match reconstruction")
    artifacts = cast(
        tuple[
            EvidenceArtifact,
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
    return PressureRiccatiEvidenceSummary(
        schema_version="pressure-riccati-depletion-no-go-summary-v1",
        scope="instantaneous_pressure_riccati_depletion_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "the_literal_r_positive_part_bound_fails_for_every_finite_theta_and_its_"
            "positive_r_restriction_fails_for_every_theta_below_201"
        ),
        next_gate="trajectory-dependent_or_time-integrated_signed_pressure_corrector",
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_evidence_summary(
    root: Path, summary_path: Path
) -> PressureRiccatiEvidenceSummary:
    stored = PressureRiccatiEvidenceSummary.model_validate_json(summary_path.read_text())
    rebuilt = build_pressure_riccati_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("pressure Riccati evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(build_pressure_riccati_depletion_no_go().model_dump_json(indent=2) + "\n")


def _write_summary(root: Path, output: Path) -> None:
    summary = build_pressure_riccati_evidence_summary(root)
    output.write_text(summary.model_dump_json(indent=2) + "\n")


def main() -> SignedInteger:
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
        verify_pressure_riccati_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
