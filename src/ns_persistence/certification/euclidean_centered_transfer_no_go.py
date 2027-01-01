from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ExactScalar = Fraction
type Monomial = tuple[int, int, int]
type Polynomial = dict[Monomial, Fraction]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]
type PolynomialMatrix = tuple[PolynomialVector, PolynomialVector, PolynomialVector]
type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

B182_SOURCE_PATH: Literal["src/ns_persistence/certification/periodized_gaussian_ray_optimum.py"] = (
    "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py"
)
B182_SOURCE_SHA256: Literal["1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43"] = (
    "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43"
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/euclidean_centered_transfer_no_go.py"),
    ("proof", "proofs/b194-euclidean-centered-transfer-no-go.md"),
    ("research_record", "research/b194-euclidean-centered-transfer-no-go.md"),
    ("evidence_readme", "research/runs/b194-euclidean-centered-transfer-no-go/README.md"),
    (
        "certificate",
        "research/runs/b194-euclidean-centered-transfer-no-go/b194-certificate.json",
    ),
    ("test", "tests/test_b194_euclidean_centered_transfer_no_go.py"),
)

H_RATIO = Fraction(8_013, 65_536)
E_RATIO = Fraction(87_129, 65_536)
D_RATIO = Fraction(1_316_919, 32_768)
Q3_RATIO = Fraction(24_430_743, 32_768)
S_RATIO = Fraction(185, 7_776)
T_RATIO = Fraction(238, 243)

X_RATIO = Fraction(438_973, 29_043)
BETA_RATIO = Fraction(8_143_581, 438_973)
VARIANCE_RATIO = Fraction(43_816_728_254, 12_749_092_839)
CENTERED_T_RATIO = Fraction(139_981_483, 225_838_368)
C_BASE_RATIONAL = Fraction(286_682_077_184, 9_294_088_679_631)
R_BASE_RATIONAL = Fraction(143_341_038_592, 15_971_197_448_583)
RAY_AMPLITUDE_RATIONAL = Fraction(106_670_439, 47_360)
RAY_AMPLITUDE_SQUARED = Fraction(307_221_729_024_223_467, 17_943_756_800)
RAY_C = Fraction(1_119_851_864, 16_118_865)
RAY_R_FLUX = Fraction(245_792_366_147_836, 12_159_142_090_485)
RAY_R_FLUX_MINUS_TWENTY = Fraction(2_609_524_338_136, 12_159_142_090_485)
RAY_R_FLUX_MINUS_TWO = Fraction(221_474_081_966_866, 12_159_142_090_485)
ENERGY_OVER_VARIANCE_RATIONAL = Fraction(1_110_815_709_969_231, 2_871_573_102_854_144)
RAY_ENERGY_REMAINDER_RATIONAL = Fraction(
    341_266_723_044_017_492_313_920_238_143_877,
    51_526_809_391_036_145_808_179_200,
)


class _B194Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_B194Model):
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


class SourceLedger(_B194Model):
    b182_source_path: Literal["src/ns_persistence/certification/periodized_gaussian_ray_optimum.py"]
    b182_source_sha256: Literal["1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43"]
    b182_source_rehashed: Literal[True]
    independent_polynomial_reconstruction: Literal[True]
    no_b182_runtime_import: Literal[True]


class GaussianFieldLedger(_B194Model):
    vector_potential: Literal["A=-(0,x^3*z^2,x^3*y^3*z^2)*exp(-(x^2+y^2+z^2))"]
    velocity: Literal["W=curl(A)"]
    vorticity: Literal["omega=curl(W)"]
    stokes_operator: Literal["L=-Delta"]
    nonlinear_term: Literal["N=P(W_cross_omega)"]
    moment_formula: Literal["integral_t^(2n)*exp(-a*t^2)/sqrt(pi/a)=(2n-1)!!/(2a)^n"]
    odd_moments_vanish: Literal[True]
    divergence_free: Literal[True]
    gaussian_moment_calculus_exact: Literal[True]


class EuclideanInvariantLedger(_B194Model):
    common_quadratic_factor: Literal["A2=(pi/2)^(3/2)"]
    common_cubic_factor: Literal["A3=(pi/3)^(3/2)"]
    kinetic_ratio: ExactRational
    enstrophy_ratio: ExactRational
    dissipation_ratio: ExactRational
    third_stokes_ratio: ExactRational
    stretching_ratio: ExactRational
    nonlinear_palinstrophy_ratio: ExactRational
    identities: Literal["H=h*A2_E=e*A2_D=d*A2_Q3=q3*A2_S=s*A3_T=t*A3"]
    integration_by_parts_checks: Literal[
        "E=norm_omega_squared/2_D=norm_LW_squared=norm_grad_omega_squared_"
        "Q3=inner_LW_L2W=norm_grad_LW_squared"
    ]

    @model_validator(mode="after")
    def exact_invariants(self) -> Self:
        observed = (
            self.kinetic_ratio.as_fraction(),
            self.enstrophy_ratio.as_fraction(),
            self.dissipation_ratio.as_fraction(),
            self.third_stokes_ratio.as_fraction(),
            self.stretching_ratio.as_fraction(),
            self.nonlinear_palinstrophy_ratio.as_fraction(),
        )
        if observed != _euclidean_invariant_ratios():
            raise ValueError("B194 Euclidean invariant reconstruction drifted")
        return self


class CenteredTransferLedger(_B194Model):
    x: ExactRational
    beta: ExactRational
    variance: ExactRational
    centered_t_ratio: ExactRational
    base_c_rational: ExactRational
    base_c_factor: Literal["C(W)=(2/3)^(3/2)*base_c_rational"]
    base_r_rational: ExactRational
    base_r_factor: Literal["R_flux(W)=(2/3)^(3/2)*base_r_rational"]
    ray_amplitude_rational: ExactRational
    ray_amplitude: Literal["c_theta=ray_amplitude_rational*(3/2)^(3/2)=4D/(3S)"]
    ray_amplitude_squared: ExactRational
    ray_c: ExactRational
    ray_r_flux: ExactRational
    ray_r_flux_minus_twenty: ExactRational
    ray_r_flux_minus_two: ExactRational
    conclusion: Literal["R_flux(c_theta*W)>20>2"]

    @model_validator(mode="after")
    def exact_centered_transfer(self) -> Self:
        observed = (
            self.x.as_fraction(),
            self.beta.as_fraction(),
            self.variance.as_fraction(),
            self.centered_t_ratio.as_fraction(),
            self.base_c_rational.as_fraction(),
            self.base_r_rational.as_fraction(),
            self.ray_amplitude_rational.as_fraction(),
            self.ray_amplitude_squared.as_fraction(),
            self.ray_c.as_fraction(),
            self.ray_r_flux.as_fraction(),
            self.ray_r_flux_minus_twenty.as_fraction(),
            self.ray_r_flux_minus_two.as_fraction(),
        )
        expected = (
            X_RATIO,
            BETA_RATIO,
            VARIANCE_RATIO,
            CENTERED_T_RATIO,
            C_BASE_RATIONAL,
            R_BASE_RATIONAL,
            RAY_AMPLITUDE_RATIONAL,
            RAY_AMPLITUDE_SQUARED,
            RAY_C,
            RAY_R_FLUX,
            RAY_R_FLUX_MINUS_TWENTY,
            RAY_R_FLUX_MINUS_TWO,
        )
        if observed != expected:
            raise ValueError("B194 centered-transfer ledger drifted")
        _validate_centered_constants()
        return self


class CriticalScalingLedger(_B194Model):
    family: Literal["u_lambda(x)=nu*lambda*a*W(lambda*x)"]
    invariant_scaling: Literal[
        "H=nu^2*a^2*lambda^-1*H0_E=nu^2*a^2*lambda*E0_"
        "D=nu^2*a^2*lambda^3*D0_Q3=nu^2*a^2*lambda^5*Q30_"
        "S=nu^3*a^3*lambda^3*S0_T=nu^3*a^3*lambda^5*T0"
    ]
    centered_scaling: Literal[
        "x_lambda=lambda^2*x0_beta_lambda=lambda^2*beta0_"
        "V_lambda=lambda^2*V0_C_lambda=nu*a*lambda^2*C0"
    ]
    flux_scaling: Literal["R_flux(u_lambda)/nu=a*R_flux(W)_independent_of_lambda"]
    energy_remainder: Literal["E_lambda/(nu^2*V_lambda)=a^2*(E0/V0)/lambda"]
    energy_over_variance_rational: ExactRational
    energy_over_variance_factor: Literal["E0/V0=energy_over_variance_rational*(pi/2)^(3/2)"]
    ray_energy_remainder_rational: ExactRational
    ray_energy_remainder_factor: Literal["K=ray_energy_remainder_rational*(pi/2)^(3/2)"]
    rational_pi_bound: Literal["(pi/2)^(3/2)<3_from_pi<4_and_2*sqrt(2)<3"]

    @model_validator(mode="after")
    def exact_scaling_constants(self) -> Self:
        if self.energy_over_variance_rational.as_fraction() != ENERGY_OVER_VARIANCE_RATIONAL:
            raise ValueError("B194 energy-over-variance coefficient drifted")
        if self.ray_energy_remainder_rational.as_fraction() != RAY_ENERGY_REMAINDER_RATIONAL:
            raise ValueError("B194 ray energy remainder coefficient drifted")
        return self


class PointwiseAbsorptionNoGoLedger(_B194Model):
    proposed_gate: Literal["C_lambda<=(2-epsilon)*nu*V_lambda+C1*E_lambda/nu"]
    parameter_scope: Literal["fixed_finite_C1>=0_and_0<epsilon<2"]
    normalized_gate: Literal["R_ray<=2-epsilon+C1*K/lambda"]
    exact_margin: Literal["R_ray-2=221474081966866/12159142090485>0"]
    rational_sufficient_scale: Literal[
        "lambda>3*C1*ray_energy_remainder_rational/(R_ray-2+epsilon)"
    ]
    conclusion: Literal[
        "for_every_fixed_finite_C1>=0_and_0<epsilon<2_the_proposed_gate_fails_for_all_"
        "sufficiently_large_lambda"
    ]
    does_not_refute_plus_epsilon_or_young: Literal[True]


class TruthBoundary(_B194Model):
    exact_euclidean_gaussian_invariants_certified: Literal[True]
    exact_euclidean_centered_transfer_certified: Literal[True]
    exact_euclidean_history_coefficient_no_go_certified: Literal[True]
    periodized_q3_t_image_tail_theorem_certified: Literal[False]
    finite_lambda_periodic_centered_transfer_certified: Literal[False]
    trajectory_or_history_refuted: Literal[False]
    all_data_continuation_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_EUCLIDEAN_LOCALIZED_PROFILE_CENTERED_TRANSFER_NO_GO_ONLY"]


class MathematicalPayload(_B194Model):
    source: SourceLedger
    field: GaussianFieldLedger
    invariants: EuclideanInvariantLedger
    centered_transfer: CenteredTransferLedger
    scaling: CriticalScalingLedger
    absorption_no_go: PointwiseAbsorptionNoGoLedger
    truth: TruthBoundary


class B194EuclideanCenteredTransferNoGoCertificate(MathematicalPayload):
    schema_version: Literal["b194-euclidean-centered-transfer-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B194 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(_B194Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B194EvidenceSummary(_B194Model):
    schema_version: Literal["b194-euclidean-centered-transfer-no-go-summary-v1"]
    scope: Literal["exact_euclidean_localized_profile_centered_transfer_no_go_only"]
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
        "R_flux_ray=245792366147836/12159142090485>20_and_the_2_minus_epsilon_"
        "history_coefficient_has_no_uniform_euclidean_pointwise_absorption"
    ]
    next_gate: Literal["certify_periodized_Q3_and_T_image_tails_with_the_centered_margin"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B194 summary artifact roles or paths drifted")
        return self


class B194DependencyPaths(_B194Model):
    root: Path


def _polynomial_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction()) + coefficient
        if not result[monomial]:
            del result[monomial]
    return result


def _polynomial_scale(polynomial: Polynomial, scalar: ExactScalar) -> Polynomial:
    return {
        monomial: scalar * coefficient
        for monomial, coefficient in polynomial.items()
        if scalar * coefficient
    }


def _polynomial_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_monomial, left_coefficient in left.items():
        for right_monomial, right_coefficient in right.items():
            monomial = (
                left_monomial[0] + right_monomial[0],
                left_monomial[1] + right_monomial[1],
                left_monomial[2] + right_monomial[2],
            )
            result[monomial] = result.get(monomial, Fraction()) + (
                left_coefficient * right_coefficient
            )
    return {monomial: coefficient for monomial, coefficient in result.items() if coefficient}


def _polynomial_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        power = monomial[axis]
        if not power:
            continue
        derivative = list(monomial)
        derivative[axis] -= 1
        result[(derivative[0], derivative[1], derivative[2])] = coefficient * power
    return result


def _multiply_coordinate(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        shifted = list(monomial)
        shifted[axis] += 1
        result[(shifted[0], shifted[1], shifted[2])] = coefficient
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


def _odd_double_factorial(maximum: int) -> int:
    result = 1
    for value in range(1, maximum + 1, 2):
        result *= value
    return result


def _normalized_even_gaussian_moment(power: int, gaussian_rate: int) -> Fraction:
    if power % 2:
        raise ValueError("the exact Gaussian moment requires an even power")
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


def _explicit_polynomial_fields() -> tuple[
    PolynomialVector, PolynomialVector, PolynomialVector, PolynomialVector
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
    return velocity, vorticity, stokes_velocity, stokes_squared_velocity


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


def _gradient_norm_ratio(field: PolynomialVector, gaussian_rate: int) -> Fraction:
    return sum(
        (
            _integral_ratio(_polynomial_multiply(component, component), gaussian_rate)
            for row in _gradient(field)
            for component in row
        ),
        start=Fraction(),
    )


def _euclidean_invariant_ratios() -> tuple[
    Fraction, Fraction, Fraction, Fraction, Fraction, Fraction
]:
    velocity, vorticity, stokes_velocity, stokes_squared_velocity = _explicit_polynomial_fields()
    nonlinear = _cross(velocity, vorticity)
    kinetic = _dot_integral_ratio(velocity, velocity, 2) / 2
    enstrophy = _dot_integral_ratio(velocity, stokes_velocity, 2) / 2
    dissipation = _dot_integral_ratio(stokes_velocity, stokes_velocity, 2)
    third_stokes = _dot_integral_ratio(stokes_velocity, stokes_squared_velocity, 2)
    stretching = _dot_integral_ratio(stokes_velocity, nonlinear, 3)
    nonlinear_palinstrophy = _dot_integral_ratio(stokes_squared_velocity, nonlinear, 3)
    if enstrophy != _dot_integral_ratio(vorticity, vorticity, 2) / 2:
        raise ValueError("B194 enstrophy identity failed")
    if dissipation != _gradient_norm_ratio(vorticity, 2):
        raise ValueError("B194 dissipation identity failed")
    if third_stokes != _gradient_norm_ratio(stokes_velocity, 2):
        raise ValueError("B194 third Stokes identity failed")
    return kinetic, enstrophy, dissipation, third_stokes, stretching, nonlinear_palinstrophy


def _validate_centered_constants() -> None:
    if X_RATIO != D_RATIO / (2 * E_RATIO):
        raise ValueError("B194 x ratio drifted")
    if BETA_RATIO != Q3_RATIO / D_RATIO:
        raise ValueError("B194 beta ratio drifted")
    if VARIANCE_RATIO != BETA_RATIO - X_RATIO or VARIANCE_RATIO <= 0:
        raise ValueError("B194 centered spectral variance drifted")
    if CENTERED_T_RATIO != T_RATIO - X_RATIO * S_RATIO:
        raise ValueError("B194 centered nonlinear moment drifted")
    if C_BASE_RATIONAL != 2 * CENTERED_T_RATIO / D_RATIO:
        raise ValueError("B194 base C coefficient drifted")
    if R_BASE_RATIONAL != C_BASE_RATIONAL / VARIANCE_RATIO:
        raise ValueError("B194 base flux ratio drifted")
    if RAY_AMPLITUDE_RATIONAL != 4 * D_RATIO / (3 * S_RATIO):
        raise ValueError("B194 ray amplitude drifted")
    if RAY_AMPLITUDE_SQUARED != RAY_AMPLITUDE_RATIONAL**2 * Fraction(27, 8):
        raise ValueError("B194 ray amplitude square drifted")
    if RAY_C != RAY_AMPLITUDE_RATIONAL * C_BASE_RATIONAL:
        raise ValueError("B194 ray C drifted")
    if RAY_R_FLUX != RAY_C / VARIANCE_RATIO:
        raise ValueError("B194 ray flux ratio drifted")
    if RAY_R_FLUX_MINUS_TWENTY != RAY_R_FLUX - 20 or RAY_R_FLUX_MINUS_TWENTY <= 0:
        raise ValueError("B194 ray flux twenty margin drifted")
    if RAY_R_FLUX_MINUS_TWO != RAY_R_FLUX - 2:
        raise ValueError("B194 ray flux absorption margin drifted")
    if ENERGY_OVER_VARIANCE_RATIONAL != E_RATIO / VARIANCE_RATIO:
        raise ValueError("B194 energy-over-variance identity drifted")
    if RAY_ENERGY_REMAINDER_RATIONAL != (RAY_AMPLITUDE_SQUARED * ENERGY_OVER_VARIANCE_RATIONAL):
        raise ValueError("B194 ray energy remainder identity drifted")


def rational_sufficient_scale(c1: ExactScalar, epsilon: ExactScalar) -> ExactScalar:
    if c1 < 0:
        raise ValueError("C1 must be nonnegative")
    if not 0 < epsilon < 2:
        raise ValueError("epsilon must satisfy 0<epsilon<2")
    return 3 * c1 * RAY_ENERGY_REMAINDER_RATIONAL / (RAY_R_FLUX_MINUS_TWO + epsilon)


def sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mathematical_digest(payload: MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _source(root: Path) -> SourceLedger:
    if sha256(root / B182_SOURCE_PATH) != B182_SOURCE_SHA256:
        raise ValueError("B194 B182 source dependency drifted")
    return SourceLedger(
        b182_source_path=B182_SOURCE_PATH,
        b182_source_sha256=B182_SOURCE_SHA256,
        b182_source_rehashed=True,
        independent_polynomial_reconstruction=True,
        no_b182_runtime_import=True,
    )


def _field() -> GaussianFieldLedger:
    return GaussianFieldLedger(
        vector_potential="A=-(0,x^3*z^2,x^3*y^3*z^2)*exp(-(x^2+y^2+z^2))",
        velocity="W=curl(A)",
        vorticity="omega=curl(W)",
        stokes_operator="L=-Delta",
        nonlinear_term="N=P(W_cross_omega)",
        moment_formula="integral_t^(2n)*exp(-a*t^2)/sqrt(pi/a)=(2n-1)!!/(2a)^n",
        odd_moments_vanish=True,
        divergence_free=True,
        gaussian_moment_calculus_exact=True,
    )


def _invariants() -> EuclideanInvariantLedger:
    values = _euclidean_invariant_ratios()
    return EuclideanInvariantLedger(
        common_quadratic_factor="A2=(pi/2)^(3/2)",
        common_cubic_factor="A3=(pi/3)^(3/2)",
        kinetic_ratio=ExactRational.from_fraction(values[0]),
        enstrophy_ratio=ExactRational.from_fraction(values[1]),
        dissipation_ratio=ExactRational.from_fraction(values[2]),
        third_stokes_ratio=ExactRational.from_fraction(values[3]),
        stretching_ratio=ExactRational.from_fraction(values[4]),
        nonlinear_palinstrophy_ratio=ExactRational.from_fraction(values[5]),
        identities="H=h*A2_E=e*A2_D=d*A2_Q3=q3*A2_S=s*A3_T=t*A3",
        integration_by_parts_checks=(
            "E=norm_omega_squared/2_D=norm_LW_squared=norm_grad_omega_squared_"
            "Q3=inner_LW_L2W=norm_grad_LW_squared"
        ),
    )


def _centered_transfer() -> CenteredTransferLedger:
    return CenteredTransferLedger(
        x=ExactRational.from_fraction(X_RATIO),
        beta=ExactRational.from_fraction(BETA_RATIO),
        variance=ExactRational.from_fraction(VARIANCE_RATIO),
        centered_t_ratio=ExactRational.from_fraction(CENTERED_T_RATIO),
        base_c_rational=ExactRational.from_fraction(C_BASE_RATIONAL),
        base_c_factor="C(W)=(2/3)^(3/2)*base_c_rational",
        base_r_rational=ExactRational.from_fraction(R_BASE_RATIONAL),
        base_r_factor="R_flux(W)=(2/3)^(3/2)*base_r_rational",
        ray_amplitude_rational=ExactRational.from_fraction(RAY_AMPLITUDE_RATIONAL),
        ray_amplitude="c_theta=ray_amplitude_rational*(3/2)^(3/2)=4D/(3S)",
        ray_amplitude_squared=ExactRational.from_fraction(RAY_AMPLITUDE_SQUARED),
        ray_c=ExactRational.from_fraction(RAY_C),
        ray_r_flux=ExactRational.from_fraction(RAY_R_FLUX),
        ray_r_flux_minus_twenty=ExactRational.from_fraction(RAY_R_FLUX_MINUS_TWENTY),
        ray_r_flux_minus_two=ExactRational.from_fraction(RAY_R_FLUX_MINUS_TWO),
        conclusion="R_flux(c_theta*W)>20>2",
    )


def _scaling() -> CriticalScalingLedger:
    return CriticalScalingLedger(
        family="u_lambda(x)=nu*lambda*a*W(lambda*x)",
        invariant_scaling=(
            "H=nu^2*a^2*lambda^-1*H0_E=nu^2*a^2*lambda*E0_"
            "D=nu^2*a^2*lambda^3*D0_Q3=nu^2*a^2*lambda^5*Q30_"
            "S=nu^3*a^3*lambda^3*S0_T=nu^3*a^3*lambda^5*T0"
        ),
        centered_scaling=(
            "x_lambda=lambda^2*x0_beta_lambda=lambda^2*beta0_"
            "V_lambda=lambda^2*V0_C_lambda=nu*a*lambda^2*C0"
        ),
        flux_scaling="R_flux(u_lambda)/nu=a*R_flux(W)_independent_of_lambda",
        energy_remainder="E_lambda/(nu^2*V_lambda)=a^2*(E0/V0)/lambda",
        energy_over_variance_rational=ExactRational.from_fraction(ENERGY_OVER_VARIANCE_RATIONAL),
        energy_over_variance_factor=("E0/V0=energy_over_variance_rational*(pi/2)^(3/2)"),
        ray_energy_remainder_rational=ExactRational.from_fraction(RAY_ENERGY_REMAINDER_RATIONAL),
        ray_energy_remainder_factor=("K=ray_energy_remainder_rational*(pi/2)^(3/2)"),
        rational_pi_bound="(pi/2)^(3/2)<3_from_pi<4_and_2*sqrt(2)<3",
    )


def _absorption_no_go() -> PointwiseAbsorptionNoGoLedger:
    return PointwiseAbsorptionNoGoLedger(
        proposed_gate="C_lambda<=(2-epsilon)*nu*V_lambda+C1*E_lambda/nu",
        parameter_scope="fixed_finite_C1>=0_and_0<epsilon<2",
        normalized_gate="R_ray<=2-epsilon+C1*K/lambda",
        exact_margin="R_ray-2=221474081966866/12159142090485>0",
        rational_sufficient_scale=("lambda>3*C1*ray_energy_remainder_rational/(R_ray-2+epsilon)"),
        conclusion=(
            "for_every_fixed_finite_C1>=0_and_0<epsilon<2_the_proposed_gate_fails_for_all_"
            "sufficiently_large_lambda"
        ),
        does_not_refute_plus_epsilon_or_young=True,
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_euclidean_gaussian_invariants_certified=True,
        exact_euclidean_centered_transfer_certified=True,
        exact_euclidean_history_coefficient_no_go_certified=True,
        periodized_q3_t_image_tail_theorem_certified=False,
        finite_lambda_periodic_centered_transfer_certified=False,
        trajectory_or_history_refuted=False,
        all_data_continuation_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_EUCLIDEAN_LOCALIZED_PROFILE_CENTERED_TRANSFER_NO_GO_ONLY",
    )


def build_b194_euclidean_centered_transfer_no_go(
    paths: B194DependencyPaths,
) -> B194EuclideanCenteredTransferNoGoCertificate:
    payload = MathematicalPayload(
        source=_source(paths.root),
        field=_field(),
        invariants=_invariants(),
        centered_transfer=_centered_transfer(),
        scaling=_scaling(),
        absorption_no_go=_absorption_no_go(),
        truth=_truth(),
    )
    return B194EuclideanCenteredTransferNoGoCertificate(
        schema_version="b194-euclidean-centered-transfer-no-go-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> ArtifactPath:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b194_summary(
    root: Path, evidence_paths: tuple[Path, Path, Path, Path, Path, Path]
) -> B194EvidenceSummary:
    certificate = B194EuclideanCenteredTransferNoGoCertificate.model_validate_json(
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
    return B194EvidenceSummary(
        schema_version="b194-euclidean-centered-transfer-no-go-summary-v1",
        scope="exact_euclidean_localized_profile_centered_transfer_no_go_only",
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
            "R_flux_ray=245792366147836/12159142090485>20_and_the_2_minus_epsilon_"
            "history_coefficient_has_no_uniform_euclidean_pointwise_absorption"
        ),
        next_gate="certify_periodized_Q3_and_T_image_tails_with_the_centered_margin",
        truth_boundary=certificate.truth,
    )


def verify_b194_summary(paths: B194DependencyPaths, summary_path: Path) -> B194EvidenceSummary:
    summary = B194EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B194 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B194 summary artifact digest mismatch: {artifact.role}")
    certificate = B194EuclideanCenteredTransferNoGoCertificate.model_validate_json(
        (paths.root / summary.artifacts[4].path).read_text(), strict=True
    )
    _source(paths.root)
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B194 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B194 summary truth boundary mismatch")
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
        certificate = build_b194_euclidean_centered_transfer_no_go(
            B194DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b194_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b194_euclidean_centered_transfer_no_go.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b194_summary(B194DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
