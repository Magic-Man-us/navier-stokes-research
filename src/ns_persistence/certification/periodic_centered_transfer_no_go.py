from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import factorial
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type Monomial = tuple[int, int, int]
type Polynomial = dict[Monomial, Fraction]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]
type PolynomialMatrix = tuple[PolynomialVector, PolynomialVector, PolynomialVector]
type DependencyRole = Literal[
    "b182_python_source",
    "b182_proof",
    "b182_certificate",
    "b182_summary",
    "b194_python_source",
    "b194_proof",
    "b194_certificate",
    "b194_summary",
]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]
type InventoryRole = Literal["W", "omega", "LW", "curl_LW", "grad_LW", "L2W", "W_cross_omega"]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B182_COMMIT: Literal["f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"] = (
    "f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"
)
SEALED_B194_COMMIT: Literal["0ed7475aa627dbfd7b9080777b2b9ba848d64aa1"] = (
    "0ed7475aa627dbfd7b9080777b2b9ba848d64aa1"
)
LAMBDA_ZERO: Literal[10_000_000] = 10_000_000
EXPANSION_ORDER: Literal[40] = 40
RELATIVE_LOWER = Fraction(99, 100)
RELATIVE_UPPER = Fraction(101, 100)

E_RATIO = Fraction(87_129, 65_536)
D_RATIO = Fraction(1_316_919, 32_768)
S_RATIO = Fraction(185, 7_776)
Q3_RATIO = Fraction(24_430_743, 32_768)
T_RATIO = Fraction(238, 243)

A_MINUS = Fraction(1_339_474_512_883, 849_346_560_000)
B_MINUS = Fraction(1_585_659_760_766_343, 5_368_709_120_000)
B_PLUS = Fraction(2_358_240_132_647_943, 5_368_709_120_000)
R_FLUX_LOWER = Fraction(25_871_698_395_126_722_996, 1_631_989_514_019_511_665)
R_FLUX_LOWER_MINUS_FIFTEEN = Fraction(1_391_855_684_834_048_021, 1_631_989_514_019_511_665)
R_FLUX_LOWER_MINUS_TWO = Fraction(22_607_719_367_087_699_666, 1_631_989_514_019_511_665)
ENERGY_REMAINDER_UPPER = Fraction(
    132_842_502_105_168_758_926_714_694_229_259_295_103_051,
    5_013_905_760_267_986_229_298_273_976_320_000,
)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b182_python_source",
        "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
        "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43",
    ),
    (
        "b182_proof",
        "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md",
        "fb99042e6b1514ecf196fdefddd5f45ffcf7e0738642027a35b981ec5c82f01b",
    ),
    (
        "b182_certificate",
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/"
        "b182-one-peak-periodized-gaussian-ray-optimum.json",
        "566e7cbeb66930dc44f5ef07289470e8416c4f79ffd1071102b2378fb39aedef",
    ),
    (
        "b182_summary",
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-summary.json",
        "6ab3c0725dec0093e27155e8bb03eea8f392a5667e351f80d586b557948cdcdf",
    ),
    (
        "b194_python_source",
        "src/ns_persistence/certification/euclidean_centered_transfer_no_go.py",
        "5baa15ec7b5db810e6037e41021e8f2a08a29a071c1af0c96a7e4ecef91d1448",
    ),
    (
        "b194_proof",
        "proofs/b194-euclidean-centered-transfer-no-go.md",
        "0afa356ed9b6a398c5c5fa5d5a18aee56dc56fb6fb4093e5aee25fe15df3aa76",
    ),
    (
        "b194_certificate",
        "research/runs/b194-euclidean-centered-transfer-no-go/b194-certificate.json",
        "06c201060ccc1c2417c7bd9dfb6e824dba2c8b4b2a277313b26c4fff656a137c",
    ),
    (
        "b194_summary",
        "research/runs/b194-euclidean-centered-transfer-no-go/b194-summary.json",
        "b39b71adec0e198bab8d0173530a3e42f5c35eff53a4cb8329b7128b2ebf8ffa",
    ),
)

EXPECTED_INVENTORY: tuple[tuple[InventoryRole, int, int], ...] = (
    ("W", 19, 9),
    ("omega", 146, 10),
    ("LW", 1_046, 11),
    ("curl_LW", 8_444, 12),
    ("grad_LW", 13_412, 12),
    ("L2W", 61_468, 13),
    ("W_cross_omega", 1_660, 19),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/periodic_centered_transfer_no_go.py",
    ),
    ("proof", "proofs/b195-periodic-centered-transfer-no-go.md"),
    ("research_record", "research/b195-periodic-centered-transfer-no-go.md"),
    ("evidence_readme", "research/runs/b195-periodic-centered-transfer-no-go/README.md"),
    (
        "certificate",
        "research/runs/b195-periodic-centered-transfer-no-go/b195-certificate.json",
    ),
    ("test", "tests/test_b195_periodic_centered_transfer_no_go.py"),
)


class _B195Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B195Model):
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


class DependencyArtifact(_B195Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(_B195Model):
    sealed_b182_commit: Literal["f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"]
    sealed_b182_tag: Literal["breakthrough-182-kinetically-compatible-contact"]
    sealed_b194_commit: Literal["0ed7475aa627dbfd7b9080777b2b9ba848d64aa1"]
    sealed_b194_tag: Literal["breakthrough-194-euclidean-centered-transfer-no-go"]
    dependencies: tuple[DependencyArtifact, ...]
    every_dependency_byte_rehashed: Literal[True]
    independent_polynomial_reconstruction: Literal[True]
    no_b182_or_b194_runtime_import: Literal[True]

    @model_validator(mode="after")
    def exact_dependencies(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("B195 dependency closure drifted")
        return self


class PolynomialInventoryRow(_B195Model):
    role: InventoryRole
    coefficient_l1: PositiveInteger
    degree: PositiveInteger


class PolynomialInventoryLedger(_B195Model):
    gaussian_convention: Literal["field=P(x)*exp(-abs(x)^2)"]
    rows: tuple[PolynomialInventoryRow, ...]
    q3_square_field: Literal["curl_LW"]
    t_three_fields: Literal["L2W_W_omega"]
    collapsed_same_image_nonlinearity_not_used_for_t_tail: Literal[True]

    @model_validator(mode="after")
    def exact_inventory(self) -> Self:
        observed = tuple((row.role, row.coefficient_l1, row.degree) for row in self.rows)
        if observed != _polynomial_inventory():
            raise ValueError("B195 exact polynomial inventory drifted")
        return self


class EuclideanMomentLedger(_B195Model):
    quadratic_factor: Literal["A2=(pi/2)^(3/2)"]
    cubic_factor: Literal["A3=(pi/3)^(3/2)"]
    enstrophy_ratio: ExactRational
    dissipation_ratio: ExactRational
    stretching_ratio: ExactRational
    third_stokes_ratio: ExactRational
    nonlinear_palinstrophy_ratio: ExactRational
    q3_identity: Literal["Q30=inner(LW,L2W)=norm(curl(LW))_2_squared"]
    t_identity: Literal["T0=inner(L2W,P(W_cross_omega))=inner(L2W,W_cross_omega)"]
    t_projection_removed_because_l2w_is_divergence_free: Literal[True]

    @model_validator(mode="after")
    def exact_moments(self) -> Self:
        observed = (
            self.enstrophy_ratio.as_fraction(),
            self.dissipation_ratio.as_fraction(),
            self.stretching_ratio.as_fraction(),
            self.third_stokes_ratio.as_fraction(),
            self.nonlinear_palinstrophy_ratio.as_fraction(),
        )
        if observed != _euclidean_moment_ratios():
            raise ValueError("B195 Euclidean moment reconstruction drifted")
        return self


class TailLedger(_B195Model):
    lambda_zero: Literal[10_000_000]
    exponential_series_order: Literal[40]
    quadratic_unfolding: Literal["fix_m_sum_h=n-m_integral_curlLW(y)_dot_curlLW(y+2pi*Lambda*h)"]
    t_full_three_image_unfolding: Literal[
        "fix_m_sum_(p,q)=(n-m,l-m)_integral_L2W(y)_dot_"
        "(W(y+2pi*Lambda*p)_cross_omega(y+2pi*Lambda*q))"
    ]
    quadratic_penalty: Literal["exp(-18*Lambda^2*j^2)_shift_12*Lambda*j"]
    cubic_penalty: Literal["exp(-12*Lambda^2*j^2)_shift_24*Lambda*j"]
    quadratic_shell_count: Literal["at_most_26*j^2"]
    cubic_shell_count: Literal["at_most_729*j^6"]
    exponential_bound: Literal["exp(-X)<=40!/X^40"]
    inverse_power_bound: Literal["sum_j>=1_j^(-p)<=p/(p-1)"]
    q3_formula: Literal["26*8444^2*M(24,2)*(12*Lambda)^24*40!/(18*Lambda^2)^40*(54/53)/q3"]
    t_formula: Literal["729*61468*19*146*M(32,3)*(24*Lambda)^32*40!/(12*Lambda^2)^40*(42/41)/t"]
    enstrophy_relative_tail_upper: ExactRational
    dissipation_relative_tail_upper: ExactRational
    stretching_relative_tail_upper: ExactRational
    third_stokes_relative_tail_upper: ExactRational
    nonlinear_palinstrophy_relative_tail_upper: ExactRational
    every_tail_below_1e_minus_100_at_lambda_zero: Literal[True]
    uniform_for_every_lambda_at_least_lambda_zero: Literal[True]
    common_two_sided_enclosure: Literal["99/100*main<periodic_scaled_moment<101/100*main"]
    q3_tail_power: Literal["Lambda^-56"]
    t_tail_power: Literal["Lambda^-48"]

    @model_validator(mode="after")
    def exact_tails(self) -> Self:
        observed = (
            self.enstrophy_relative_tail_upper.as_fraction(),
            self.dissipation_relative_tail_upper.as_fraction(),
            self.stretching_relative_tail_upper.as_fraction(),
            self.third_stokes_relative_tail_upper.as_fraction(),
            self.nonlinear_palinstrophy_relative_tail_upper.as_fraction(),
        )
        expected = _relative_tails(LAMBDA_ZERO)
        if observed != expected:
            raise ValueError("B195 rational image-tail bounds drifted")
        if any(value >= Fraction(1, 10**100) for value in expected):
            raise ValueError("B195 image-tail 1e-100 gate failed")
        return self


class PeriodicCenteredTransferLedger(_B195Model):
    torus: Literal["T3=(R/(2*pi*Z))^3_with_physical_integral_pairing"]
    periodized_potential: Literal["A_Lambda=Lambda^-1/2*sum_m_A(Lambda*(x-x0+2*pi*m))"]
    periodized_velocity: Literal["V_Lambda=curl(A_Lambda)"]
    definitions: Literal[
        "E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_S=inner(Lu,N)_T=inner(L2u,N)"
    ]
    nonlinear_sign: Literal["N=P(u_cross_curl_u)"]
    centered_definitions: Literal["x=D/(2E)_beta=Q3/D_V=beta-x_C=2T/D-S/E_R_flux=C/V"]
    ray_amplitude: Literal["c_theta=4*nu*D/(3*S)"]
    viscosity_normalization: Literal["R_flux(c_theta*V_Lambda)/nu=8*D*A/(3*S*B)"]
    a_definition: Literal["A=2*E*T-D*S"]
    b_definition: Literal["B=2*E*Q3-D^2"]
    a_lower: ExactRational
    b_lower: ExactRational
    b_upper: ExactRational
    a_positive: Literal[True]
    b_positive: Literal[True]
    normalized_flux_lower: ExactRational
    lower_minus_fifteen: ExactRational
    lower_minus_two: ExactRational
    conclusion: Literal[
        "for_every_Lambda>=10000000_and_nu>0_R_flux(c_theta*V_Lambda)/nu>"
        "25871698395126722996/1631989514019511665>15>2"
    ]

    @model_validator(mode="after")
    def exact_centered_interval_chain(self) -> Self:
        observed = (
            self.a_lower.as_fraction(),
            self.b_lower.as_fraction(),
            self.b_upper.as_fraction(),
            self.normalized_flux_lower.as_fraction(),
            self.lower_minus_fifteen.as_fraction(),
            self.lower_minus_two.as_fraction(),
        )
        expected = _interval_constants()
        if observed != expected:
            raise ValueError("B195 centered interval chain drifted")
        return self


class PointwiseAbsorptionNoGoLedger(_B195Model):
    proposed_gate: Literal["C<=(2-epsilon)*nu*V+C1*E/nu"]
    parameter_scope: Literal["fixed_finite_C1>=0_and_0<epsilon<2"]
    ray_energy_remainder: Literal["E_star/(nu^2*V_star)<Kbar/Lambda"]
    rational_kbar: ExactRational
    kbar_derivation: Literal["Kbar=36*(101e/100)^2*(101d/100)^3/((99s/100)^2*B_minus)"]
    pi_bound_used: Literal["A2=(pi/2)^(3/2)<3_from_pi<4_and_2*sqrt(2)<3"]
    sufficient_scale: Literal["Lambda>max(10000000,C1*Kbar/(R_lower-2+epsilon))"]
    conclusion: Literal[
        "for_every_fixed_finite_C1>=0_and_0<epsilon<2_the_pointwise_gate_fails_on_"
        "all_sufficiently_concentrated_members_of_the_periodic_family"
    ]
    time_integrated_or_trajectory_estimate_not_refuted: Literal[True]

    @model_validator(mode="after")
    def exact_remainder(self) -> Self:
        if self.rational_kbar.as_fraction() != ENERGY_REMAINDER_UPPER:
            raise ValueError("B195 energy remainder upper bound drifted")
        return self


class TruthBoundary(_B195Model):
    exact_periodic_q3_and_t_image_tails_certified: Literal[True]
    exact_periodic_static_centered_flux_family_certified: Literal[True]
    exact_periodic_pointwise_absorption_no_go_certified: Literal[True]
    only_the_b182_periodized_gaussian_positive_ray_family_addressed: Literal[True]
    nse_trajectory_or_history_estimate_refuted: Literal[False]
    reachability_or_first_contact_certified: Literal[False]
    all_data_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_PERIODIC_CENTERED_TRANSFER_STATIC_FAMILY_NO_GO_ONLY"]


class MathematicalPayload(_B195Model):
    source: SourceLedger
    inventory: PolynomialInventoryLedger
    euclidean_moments: EuclideanMomentLedger
    image_tails: TailLedger
    periodic_centered_transfer: PeriodicCenteredTransferLedger
    pointwise_absorption_no_go: PointwiseAbsorptionNoGoLedger
    truth: TruthBoundary


class B195PeriodicCenteredTransferNoGoCertificate(MathematicalPayload):
    schema_version: Literal["b195-periodic-centered-transfer-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B195 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B195Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B195EvidenceSummary(_B195Model):
    schema_version: Literal["b195-periodic-centered-transfer-no-go-summary-v1"]
    scope: Literal["periodic_b182_gaussian_static_centered_transfer_family_only"]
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
        "R_flux/nu>25871698395126722996/1631989514019511665>15>2_and_no_fixed_"
        "finite_C1_absorbs_the_2_minus_epsilon_pointwise_gap"
    ]
    next_gate: Literal["seek_a_trajectory_only_or_time_integrated_signed_transfer_estimate"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B195 summary artifact roles or paths drifted")
        return self


class B195DependencyPaths(_B195Model):
    root: Path


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction()) + coefficient
        if not result[monomial]:
            del result[monomial]
    return result


def _polynomial_scale(polynomial: Polynomial, scalar: ExactScalar) -> Polynomial:
    return {key: scalar * value for key, value in polynomial.items() if scalar * value}


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial: Monomial = (
                left_monomial[0] + right_monomial[0],
                left_monomial[1] + right_monomial[1],
                left_monomial[2] + right_monomial[2],
            )
            result[monomial] = result.get(monomial, Fraction()) + (
                left_coefficient * right_coefficient
            )
    return {key: value for key, value in result.items() if value}


def _polynomial_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        power = monomial[axis]
        if not power:
            continue
        differentiated = [monomial[0], monomial[1], monomial[2]]
        differentiated[axis] -= 1
        key: Monomial = (differentiated[0], differentiated[1], differentiated[2])
        result[key] = coefficient * power
    return result


def _multiply_coordinate(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        shifted = [monomial[0], monomial[1], monomial[2]]
        shifted[axis] += 1
        key: Monomial = (shifted[0], shifted[1], shifted[2])
        result[key] = coefficient
    return result


def _gaussian_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    return _polynomial_add(
        _polynomial_derivative(polynomial, axis),
        _polynomial_scale(_multiply_coordinate(polynomial, axis), Fraction(-2)),
    )


def _curl(field: PolynomialVector) -> PolynomialVector:
    rows: list[Polynomial] = []
    for axis in range(3):
        positive = _gaussian_derivative(field[(axis + 2) % 3], (axis + 1) % 3)
        negative = _gaussian_derivative(field[(axis + 1) % 3], (axis + 2) % 3)
        rows.append(_polynomial_add(positive, _polynomial_scale(negative, Fraction(-1))))
    return rows[0], rows[1], rows[2]


def _gradient(field: PolynomialVector) -> PolynomialMatrix:
    return (
        (
            _gaussian_derivative(field[0], 0),
            _gaussian_derivative(field[1], 0),
            _gaussian_derivative(field[2], 0),
        ),
        (
            _gaussian_derivative(field[0], 1),
            _gaussian_derivative(field[1], 1),
            _gaussian_derivative(field[2], 1),
        ),
        (
            _gaussian_derivative(field[0], 2),
            _gaussian_derivative(field[1], 2),
            _gaussian_derivative(field[2], 2),
        ),
    )


def _stokes(field: PolynomialVector) -> PolynomialVector:
    rows: list[Polynomial] = []
    for component in field:
        negative_laplacian: Polynomial = {}
        for axis in range(3):
            second = _gaussian_derivative(_gaussian_derivative(component, axis), axis)
            negative_laplacian = _polynomial_add(
                negative_laplacian, _polynomial_scale(second, Fraction(-1))
            )
        rows.append(negative_laplacian)
    return rows[0], rows[1], rows[2]


def _cross(left: PolynomialVector, right: PolynomialVector) -> PolynomialVector:
    return (
        _polynomial_add(
            _polynomial_multiply(left[1], right[2]),
            _polynomial_scale(_polynomial_multiply(left[2], right[1]), Fraction(-1)),
        ),
        _polynomial_add(
            _polynomial_multiply(left[2], right[0]),
            _polynomial_scale(_polynomial_multiply(left[0], right[2]), Fraction(-1)),
        ),
        _polynomial_add(
            _polynomial_multiply(left[0], right[1]),
            _polynomial_scale(_polynomial_multiply(left[1], right[0]), Fraction(-1)),
        ),
    )


def _vector_l1(field: PolynomialVector) -> int:
    value = sum(abs(coefficient) for row in field for coefficient in row.values())
    if value.denominator != 1:
        raise ValueError("B195 vector coefficient norm is not integral")
    return value.numerator


def _matrix_l1(field: PolynomialMatrix) -> int:
    value = sum(
        abs(coefficient)
        for row in field
        for polynomial in row
        for coefficient in polynomial.values()
    )
    if value.denominator != 1:
        raise ValueError("B195 matrix coefficient norm is not integral")
    return value.numerator


def _vector_degree(field: PolynomialVector) -> int:
    return max(sum(monomial) for row in field for monomial in row)


def _matrix_degree(field: PolynomialMatrix) -> int:
    return max(sum(monomial) for row in field for polynomial in row for monomial in polynomial)


def _odd_double_factorial(maximum: int) -> int:
    result = 1
    for value in range(1, maximum + 1, 2):
        result *= value
    return result


def _normalized_even_gaussian_moment(power: int, gaussian_rate: int) -> Fraction:
    if power % 2:
        raise ValueError("B195 Gaussian moment requires an even power")
    return Fraction(_odd_double_factorial(power - 1), (2 * gaussian_rate) ** (power // 2))


def _integral_ratio(polynomial: Polynomial, gaussian_rate: int) -> Fraction:
    result = Fraction()
    for monomial, coefficient in polynomial.items():
        if any(power % 2 for power in monomial):
            continue
        moment = Fraction(1)
        for power in monomial:
            moment *= _normalized_even_gaussian_moment(power, gaussian_rate)
        result += coefficient * moment
    return result


def _dot_integral_ratio(
    left: PolynomialVector, right: PolynomialVector, gaussian_rate: int
) -> Fraction:
    return sum(
        (
            _integral_ratio(_polynomial_multiply(a, b), gaussian_rate)
            for a, b in zip(left, right, strict=True)
        ),
        start=Fraction(),
    )


def _explicit_fields() -> tuple[
    PolynomialVector,
    PolynomialVector,
    PolynomialVector,
    PolynomialVector,
    PolynomialVector,
    PolynomialMatrix,
    PolynomialVector,
]:
    potential: PolynomialVector = (
        {},
        {(3, 0, 2): Fraction(-1)},
        {(3, 3, 2): Fraction(-1)},
    )
    velocity = _curl(potential)
    vorticity = _curl(velocity)
    stokes_velocity = _stokes(velocity)
    stokes_squared_velocity = _stokes(stokes_velocity)
    curl_stokes_velocity = _curl(stokes_velocity)
    grad_stokes_velocity = _gradient(stokes_velocity)
    nonlinear = _cross(velocity, vorticity)
    return (
        velocity,
        vorticity,
        stokes_velocity,
        curl_stokes_velocity,
        stokes_squared_velocity,
        grad_stokes_velocity,
        nonlinear,
    )


def _polynomial_inventory() -> tuple[tuple[InventoryRole, int, int], ...]:
    velocity, vorticity, stokes, curl_stokes, stokes2, grad_stokes, nonlinear = _explicit_fields()
    return (
        ("W", _vector_l1(velocity), _vector_degree(velocity)),
        ("omega", _vector_l1(vorticity), _vector_degree(vorticity)),
        ("LW", _vector_l1(stokes), _vector_degree(stokes)),
        ("curl_LW", _vector_l1(curl_stokes), _vector_degree(curl_stokes)),
        ("grad_LW", _matrix_l1(grad_stokes), _matrix_degree(grad_stokes)),
        ("L2W", _vector_l1(stokes2), _vector_degree(stokes2)),
        ("W_cross_omega", _vector_l1(nonlinear), _vector_degree(nonlinear)),
    )


def _euclidean_moment_ratios() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    velocity, _, stokes, curl_stokes, stokes2, _, nonlinear = _explicit_fields()
    enstrophy = _dot_integral_ratio(velocity, stokes, 2) / 2
    dissipation = _dot_integral_ratio(stokes, stokes, 2)
    stretching = _dot_integral_ratio(stokes, nonlinear, 3)
    third_stokes = _dot_integral_ratio(stokes, stokes2, 2)
    nonlinear_palinstrophy = _dot_integral_ratio(stokes2, nonlinear, 3)
    if third_stokes != _dot_integral_ratio(curl_stokes, curl_stokes, 2):
        raise ValueError("B195 Q3 curl-square identity failed")
    expected = (E_RATIO, D_RATIO, S_RATIO, Q3_RATIO, T_RATIO)
    observed = (enstrophy, dissipation, stretching, third_stokes, nonlinear_palinstrophy)
    if observed != expected:
        raise ValueError("B195 exact Gaussian moments drifted")
    return observed


def _shifted_multiplier(degree: int, gaussian_rate: int) -> Fraction:
    moment = _normalized_even_gaussian_moment(degree, gaussian_rate)
    centered = Fraction(2 ** (degree - 1)) * (1 + Fraction(3**degree) * moment)
    return Fraction(2 ** (degree - 1)) * (centered + 1)


def _inverse_power_sum_upper(power: int) -> Fraction:
    if power <= 1:
        raise ValueError("B195 integral-test power must exceed one")
    return Fraction(power, power - 1)


def _quadratic_tail(
    coefficient_cap: int,
    polynomial_degree: int,
    euclidean_ratio: Fraction,
    concentration: int,
    *,
    half_moment: bool,
) -> Fraction:
    total_degree = 2 * polynomial_degree
    shell_power = total_degree + 2
    inverse_power = 2 * EXPANSION_ORDER - shell_power
    numerator = (
        Fraction(26)
        * coefficient_cap**2
        * _shifted_multiplier(total_degree, 2)
        * (12 * concentration) ** total_degree
        * Fraction(factorial(EXPANSION_ORDER), (18 * concentration**2) ** EXPANSION_ORDER)
        * _inverse_power_sum_upper(inverse_power)
    )
    denominator = 2 * euclidean_ratio if half_moment else euclidean_ratio
    result: Fraction = numerator / denominator
    return result


def _stretching_tail(concentration: int) -> Fraction:
    total_degree = 30
    inverse_power = 2 * EXPANSION_ORDER - (total_degree + 6)
    numerator = (
        Fraction(729)
        * 880**2
        * 1_320
        * _shifted_multiplier(total_degree, 3)
        * (24 * concentration) ** total_degree
        * Fraction(factorial(EXPANSION_ORDER), (12 * concentration**2) ** EXPANSION_ORDER)
        * _inverse_power_sum_upper(inverse_power)
    )
    result: Fraction = numerator / S_RATIO
    return result


def _t_tail(concentration: int) -> Fraction:
    total_degree = 32
    inverse_power = 2 * EXPANSION_ORDER - (total_degree + 6)
    numerator = (
        Fraction(729)
        * 61_468
        * 19
        * 146
        * _shifted_multiplier(total_degree, 3)
        * (24 * concentration) ** total_degree
        * Fraction(factorial(EXPANSION_ORDER), (12 * concentration**2) ** EXPANSION_ORDER)
        * _inverse_power_sum_upper(inverse_power)
    )
    result: Fraction = numerator / T_RATIO
    return result


def _relative_tails(concentration: int) -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction]:
    return (
        _quadratic_tail(880, 10, E_RATIO, concentration, half_moment=True),
        _quadratic_tail(31_680, 11, D_RATIO, concentration, half_moment=False),
        _stretching_tail(concentration),
        _quadratic_tail(8_444, 12, Q3_RATIO, concentration, half_moment=False),
        _t_tail(concentration),
    )


def _interval_constants() -> tuple[Fraction, Fraction, Fraction, Fraction, Fraction, Fraction]:
    a_minus = 2 * RELATIVE_LOWER * E_RATIO * RELATIVE_LOWER * T_RATIO - (
        RELATIVE_UPPER * D_RATIO * RELATIVE_UPPER * S_RATIO
    )
    b_minus = (
        2 * RELATIVE_LOWER * E_RATIO * RELATIVE_LOWER * Q3_RATIO - (RELATIVE_UPPER * D_RATIO) ** 2
    )
    b_plus = (
        2 * RELATIVE_UPPER * E_RATIO * RELATIVE_UPPER * Q3_RATIO - (RELATIVE_LOWER * D_RATIO) ** 2
    )
    lower = 8 * RELATIVE_LOWER * D_RATIO * a_minus / (3 * RELATIVE_UPPER * S_RATIO * b_plus)
    observed = (a_minus, b_minus, b_plus, lower, lower - 15, lower - 2)
    expected = (
        A_MINUS,
        B_MINUS,
        B_PLUS,
        R_FLUX_LOWER,
        R_FLUX_LOWER_MINUS_FIFTEEN,
        R_FLUX_LOWER_MINUS_TWO,
    )
    if observed != expected:
        raise ValueError("B195 exact interval arithmetic drifted")
    return observed


def rational_sufficient_concentration(c1: ExactScalar, epsilon: ExactScalar) -> ExactScalar:
    if c1 < 0:
        raise ValueError("C1 must be nonnegative")
    if not 0 < epsilon < 2:
        raise ValueError("epsilon must satisfy 0<epsilon<2")
    absorption_threshold = c1 * ENERGY_REMAINDER_UPPER / (R_FLUX_LOWER_MINUS_TWO + epsilon)
    return max(Fraction(LAMBDA_ZERO), absorption_threshold)


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _source(root: Path) -> SourceLedger:
    for _, path, expected_digest in EXPECTED_DEPENDENCIES:
        if sha256(root / path) != expected_digest:
            raise ValueError(f"B195 dependency byte drifted: {path}")
    return SourceLedger(
        sealed_b182_commit=SEALED_B182_COMMIT,
        sealed_b182_tag="breakthrough-182-kinetically-compatible-contact",
        sealed_b194_commit=SEALED_B194_COMMIT,
        sealed_b194_tag="breakthrough-194-euclidean-centered-transfer-no-go",
        dependencies=tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        ),
        every_dependency_byte_rehashed=True,
        independent_polynomial_reconstruction=True,
        no_b182_or_b194_runtime_import=True,
    )


def _inventory() -> PolynomialInventoryLedger:
    return PolynomialInventoryLedger(
        gaussian_convention="field=P(x)*exp(-abs(x)^2)",
        rows=tuple(
            PolynomialInventoryRow(role=role, coefficient_l1=coefficient_l1, degree=degree)
            for role, coefficient_l1, degree in EXPECTED_INVENTORY
        ),
        q3_square_field="curl_LW",
        t_three_fields="L2W_W_omega",
        collapsed_same_image_nonlinearity_not_used_for_t_tail=True,
    )


def _moments() -> EuclideanMomentLedger:
    e, d, s, q3, t = _euclidean_moment_ratios()
    return EuclideanMomentLedger(
        quadratic_factor="A2=(pi/2)^(3/2)",
        cubic_factor="A3=(pi/3)^(3/2)",
        enstrophy_ratio=ExactRational.from_fraction(e),
        dissipation_ratio=ExactRational.from_fraction(d),
        stretching_ratio=ExactRational.from_fraction(s),
        third_stokes_ratio=ExactRational.from_fraction(q3),
        nonlinear_palinstrophy_ratio=ExactRational.from_fraction(t),
        q3_identity="Q30=inner(LW,L2W)=norm(curl(LW))_2_squared",
        t_identity="T0=inner(L2W,P(W_cross_omega))=inner(L2W,W_cross_omega)",
        t_projection_removed_because_l2w_is_divergence_free=True,
    )


def _tails() -> TailLedger:
    e_tail, d_tail, s_tail, q3_tail, t_tail = _relative_tails(LAMBDA_ZERO)
    return TailLedger(
        lambda_zero=LAMBDA_ZERO,
        exponential_series_order=EXPANSION_ORDER,
        quadratic_unfolding=("fix_m_sum_h=n-m_integral_curlLW(y)_dot_curlLW(y+2pi*Lambda*h)"),
        t_full_three_image_unfolding=(
            "fix_m_sum_(p,q)=(n-m,l-m)_integral_L2W(y)_dot_"
            "(W(y+2pi*Lambda*p)_cross_omega(y+2pi*Lambda*q))"
        ),
        quadratic_penalty="exp(-18*Lambda^2*j^2)_shift_12*Lambda*j",
        cubic_penalty="exp(-12*Lambda^2*j^2)_shift_24*Lambda*j",
        quadratic_shell_count="at_most_26*j^2",
        cubic_shell_count="at_most_729*j^6",
        exponential_bound="exp(-X)<=40!/X^40",
        inverse_power_bound="sum_j>=1_j^(-p)<=p/(p-1)",
        q3_formula=("26*8444^2*M(24,2)*(12*Lambda)^24*40!/(18*Lambda^2)^40*(54/53)/q3"),
        t_formula=("729*61468*19*146*M(32,3)*(24*Lambda)^32*40!/(12*Lambda^2)^40*(42/41)/t"),
        enstrophy_relative_tail_upper=ExactRational.from_fraction(e_tail),
        dissipation_relative_tail_upper=ExactRational.from_fraction(d_tail),
        stretching_relative_tail_upper=ExactRational.from_fraction(s_tail),
        third_stokes_relative_tail_upper=ExactRational.from_fraction(q3_tail),
        nonlinear_palinstrophy_relative_tail_upper=ExactRational.from_fraction(t_tail),
        every_tail_below_1e_minus_100_at_lambda_zero=True,
        uniform_for_every_lambda_at_least_lambda_zero=True,
        common_two_sided_enclosure=("99/100*main<periodic_scaled_moment<101/100*main"),
        q3_tail_power="Lambda^-56",
        t_tail_power="Lambda^-48",
    )


def _periodic_centered_transfer() -> PeriodicCenteredTransferLedger:
    a_minus, b_minus, b_plus, lower, lower_15, lower_2 = _interval_constants()
    return PeriodicCenteredTransferLedger(
        torus="T3=(R/(2*pi*Z))^3_with_physical_integral_pairing",
        periodized_potential=("A_Lambda=Lambda^-1/2*sum_m_A(Lambda*(x-x0+2*pi*m))"),
        periodized_velocity="V_Lambda=curl(A_Lambda)",
        definitions=(
            "E=inner(u,Lu)/2_D=inner(Lu,Lu)_Q3=inner(Lu,L2u)_S=inner(Lu,N)_T=inner(L2u,N)"
        ),
        nonlinear_sign="N=P(u_cross_curl_u)",
        centered_definitions=("x=D/(2E)_beta=Q3/D_V=beta-x_C=2T/D-S/E_R_flux=C/V"),
        ray_amplitude="c_theta=4*nu*D/(3*S)",
        viscosity_normalization="R_flux(c_theta*V_Lambda)/nu=8*D*A/(3*S*B)",
        a_definition="A=2*E*T-D*S",
        b_definition="B=2*E*Q3-D^2",
        a_lower=ExactRational.from_fraction(a_minus),
        b_lower=ExactRational.from_fraction(b_minus),
        b_upper=ExactRational.from_fraction(b_plus),
        a_positive=True,
        b_positive=True,
        normalized_flux_lower=ExactRational.from_fraction(lower),
        lower_minus_fifteen=ExactRational.from_fraction(lower_15),
        lower_minus_two=ExactRational.from_fraction(lower_2),
        conclusion=(
            "for_every_Lambda>=10000000_and_nu>0_R_flux(c_theta*V_Lambda)/nu>"
            "25871698395126722996/1631989514019511665>15>2"
        ),
    )


def _absorption_no_go() -> PointwiseAbsorptionNoGoLedger:
    computed = (
        36
        * (RELATIVE_UPPER * E_RATIO) ** 2
        * (RELATIVE_UPPER * D_RATIO) ** 3
        / ((RELATIVE_LOWER * S_RATIO) ** 2 * B_MINUS)
    )
    if computed != ENERGY_REMAINDER_UPPER:
        raise ValueError("B195 coarse energy remainder arithmetic drifted")
    return PointwiseAbsorptionNoGoLedger(
        proposed_gate="C<=(2-epsilon)*nu*V+C1*E/nu",
        parameter_scope="fixed_finite_C1>=0_and_0<epsilon<2",
        ray_energy_remainder="E_star/(nu^2*V_star)<Kbar/Lambda",
        rational_kbar=ExactRational.from_fraction(computed),
        kbar_derivation=("Kbar=36*(101e/100)^2*(101d/100)^3/((99s/100)^2*B_minus)"),
        pi_bound_used="A2=(pi/2)^(3/2)<3_from_pi<4_and_2*sqrt(2)<3",
        sufficient_scale="Lambda>max(10000000,C1*Kbar/(R_lower-2+epsilon))",
        conclusion=(
            "for_every_fixed_finite_C1>=0_and_0<epsilon<2_the_pointwise_gate_fails_on_"
            "all_sufficiently_concentrated_members_of_the_periodic_family"
        ),
        time_integrated_or_trajectory_estimate_not_refuted=True,
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_periodic_q3_and_t_image_tails_certified=True,
        exact_periodic_static_centered_flux_family_certified=True,
        exact_periodic_pointwise_absorption_no_go_certified=True,
        only_the_b182_periodized_gaussian_positive_ray_family_addressed=True,
        nse_trajectory_or_history_estimate_refuted=False,
        reachability_or_first_contact_certified=False,
        all_data_continuation_certified=False,
        blowup_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_PERIODIC_CENTERED_TRANSFER_STATIC_FAMILY_NO_GO_ONLY",
    )


def build_b195_periodic_centered_transfer_no_go(
    paths: B195DependencyPaths,
) -> B195PeriodicCenteredTransferNoGoCertificate:
    payload = MathematicalPayload(
        source=_source(paths.root),
        inventory=_inventory(),
        euclidean_moments=_moments(),
        image_tails=_tails(),
        periodic_centered_transfer=_periodic_centered_transfer(),
        pointwise_absorption_no_go=_absorption_no_go(),
        truth=_truth(),
    )
    return B195PeriodicCenteredTransferNoGoCertificate(
        schema_version="b195-periodic-centered-transfer-no-go-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b195_summary(
    root: Path, evidence_paths: tuple[Path, Path, Path, Path, Path, Path]
) -> B195EvidenceSummary:
    certificate = B195PeriodicCenteredTransferNoGoCertificate.model_validate_json(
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
    return B195EvidenceSummary(
        schema_version="b195-periodic-centered-transfer-no-go-summary-v1",
        scope="periodic_b182_gaussian_static_centered_transfer_family_only",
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
            "R_flux/nu>25871698395126722996/1631989514019511665>15>2_and_no_fixed_"
            "finite_C1_absorbs_the_2_minus_epsilon_pointwise_gap"
        ),
        next_gate="seek_a_trajectory_only_or_time_integrated_signed_transfer_estimate",
        truth_boundary=certificate.truth,
    )


def verify_b195_summary(paths: B195DependencyPaths, summary_path: Path) -> B195EvidenceSummary:
    summary = B195EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B195 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B195 summary artifact digest mismatch: {artifact.role}")
    certificate = B195PeriodicCenteredTransferNoGoCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    _source(paths.root)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B195 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B195 summary truth boundary mismatch")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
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
        certificate = build_b195_periodic_centered_transfer_no_go(
            B195DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b195_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b195_periodic_centered_transfer_no_go.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b195_summary(B195DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
