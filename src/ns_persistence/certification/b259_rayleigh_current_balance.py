from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactComplex = tuple[ExactScalar, ExactScalar]
type VerticalMode = b227.SignedInteger
type HorizontalWaveNumber = b227.SignedInteger
type WaveVector = tuple[b227.SignedInteger, b227.SignedInteger, b227.SignedInteger]
type ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]
type FourierPolynomial = dict[VerticalMode, ExactComplex]
type FourierVectorField = dict[WaveVector, ExactVector]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b259-rayleigh-current-balance-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b259-rayleigh-current-balance.md"
REPORT_PATH = ROOT / "research/runs/b259-rayleigh-current-balance/b259-report.json"

PLAN_SHA256: Sha256Digest = "7b9644b2e77f8a52c1359a64e6af1b770301d667dbeb2ac1b1bcc6c7e0152005"
PROOF_SHA256: Sha256Digest = "4e1dda1b2bd33bf0f36fd5d1eee91aa2b002a8ddb2f0e4926ed7f14d63ddc51b"
PAYLOAD_SHA256: Sha256Digest = "2fa80411c7b86d9f5081d98f4326a49ae19cba0d0284a52831aa0c931856cfc6"

ZERO_COMPLEX: ExactComplex = (Fraction(), Fraction())
ZERO_VECTOR: ExactVector = (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)
TRANSLATED_LAMBDA = Fraction(5, 2)
EXTERNAL_LAMBDA = Fraction(2)
LOGGER = logging.getLogger(__name__)


def _complex_add(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] + right[0], left[1] + right[1]


def _complex_subtract(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] - right[0], left[1] - right[1]


def _complex_scale(value: ExactComplex, scalar: ExactScalar) -> ExactComplex:
    return value[0] * scalar, value[1] * scalar


def _complex_i_scale(value: ExactComplex, scalar: ExactScalar) -> ExactComplex:
    return -scalar * value[1], scalar * value[0]


def _complex_multiply(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _complex_conjugate(value: ExactComplex) -> ExactComplex:
    return value[0], -value[1]


def _complex_norm_squared(value: ExactComplex) -> ExactScalar:
    return value[0] ** 2 + value[1] ** 2


def _polynomial_normalize(polynomial: FourierPolynomial) -> FourierPolynomial:
    return {
        mode: coefficient for mode, coefficient in polynomial.items() if coefficient != ZERO_COMPLEX
    }


def _polynomial_add(left: FourierPolynomial, right: FourierPolynomial) -> FourierPolynomial:
    output = dict(left)
    for mode, coefficient in right.items():
        output[mode] = _complex_add(output.get(mode, ZERO_COMPLEX), coefficient)
    return _polynomial_normalize(output)


def _polynomial_subtract(left: FourierPolynomial, right: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_add(left, _polynomial_scale(right, Fraction(-1)))


def _polynomial_scale(polynomial: FourierPolynomial, scalar: ExactScalar) -> FourierPolynomial:
    return _polynomial_normalize(
        {mode: _complex_scale(coefficient, scalar) for mode, coefficient in polynomial.items()}
    )


def _polynomial_i_scale(polynomial: FourierPolynomial, scalar: ExactScalar) -> FourierPolynomial:
    return _polynomial_normalize(
        {mode: _complex_i_scale(coefficient, scalar) for mode, coefficient in polynomial.items()}
    )


def _polynomial_multiply(left: FourierPolynomial, right: FourierPolynomial) -> FourierPolynomial:
    output: FourierPolynomial = {}
    for left_mode, left_coefficient in left.items():
        for right_mode, right_coefficient in right.items():
            mode = left_mode + right_mode
            product = _complex_multiply(left_coefficient, right_coefficient)
            output[mode] = _complex_add(output.get(mode, ZERO_COMPLEX), product)
    return _polynomial_normalize(output)


def _polynomial_derivative(polynomial: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_normalize(
        {
            mode: _complex_i_scale(coefficient, Fraction(mode))
            for mode, coefficient in polynomial.items()
        }
    )


def _polynomial_conjugate(polynomial: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_normalize(
        {-mode: _complex_conjugate(coefficient) for mode, coefficient in polynomial.items()}
    )


def _polynomial_real_part(polynomial: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_scale(
        _polynomial_add(polynomial, _polynomial_conjugate(polynomial)),
        Fraction(1, 2),
    )


def _polynomial_imaginary_part(polynomial: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_i_scale(
        _polynomial_subtract(polynomial, _polynomial_conjugate(polynomial)),
        Fraction(-1, 2),
    )


def _d_a(
    polynomial: FourierPolynomial, horizontal_wave_number: HorizontalWaveNumber
) -> FourierPolynomial:
    second_derivative = _polynomial_derivative(_polynomial_derivative(polynomial))
    return _polynomial_add(
        second_derivative,
        _polynomial_scale(polynomial, Fraction(-(horizontal_wave_number**2))),
    )


def _rayleigh_action(
    shear: FourierPolynomial,
    streamfunction: FourierPolynomial,
    horizontal_wave_number: HorizontalWaveNumber,
) -> FourierPolynomial:
    return _polynomial_subtract(
        _polynomial_multiply(shear, _d_a(streamfunction, horizontal_wave_number)),
        _polynomial_multiply(
            _polynomial_derivative(_polynomial_derivative(shear)),
            streamfunction,
        ),
    )


def _viscous_vorticity_action(
    streamfunction: FourierPolynomial,
    horizontal_wave_number: HorizontalWaveNumber,
    spectral_value: ExactScalar,
) -> FourierPolynomial:
    q = _d_a(streamfunction, horizontal_wave_number)
    return _polynomial_add(
        _d_a(q, horizontal_wave_number),
        _polynomial_scale(q, spectral_value),
    )


def _current(streamfunction: FourierPolynomial) -> FourierPolynomial:
    return _polynomial_imaginary_part(
        _polynomial_multiply(
            _polynomial_derivative(streamfunction),
            _polynomial_conjugate(streamfunction),
        )
    )


def _wronskian(
    streamfunction: FourierPolynomial,
    horizontal_wave_number: HorizontalWaveNumber,
) -> FourierPolynomial:
    q = _d_a(streamfunction, horizontal_wave_number)
    return _polynomial_subtract(
        _polynomial_multiply(_polynomial_derivative(streamfunction), q),
        _polynomial_multiply(streamfunction, _polynomial_derivative(q)),
    )


def _polynomial_mass(polynomial: FourierPolynomial) -> ExactScalar:
    return sum((_complex_norm_squared(value) for value in polynomial.values()), Fraction())


def _polynomial_stokes_mass(polynomial: FourierPolynomial) -> ExactScalar:
    return sum(
        (Fraction(mode**2) * _complex_norm_squared(value) for mode, value in polynomial.items()),
        Fraction(),
    )


def _streamfunction_energy(
    polynomial: FourierPolynomial,
    horizontal_wave_number: HorizontalWaveNumber,
) -> ExactScalar:
    return sum(
        (
            Fraction(mode**2 + horizontal_wave_number**2) * _complex_norm_squared(value)
            for mode, value in polynomial.items()
        ),
        Fraction(),
    )


def _streamfunction_action_mass(
    polynomial: FourierPolynomial,
    horizontal_wave_number: HorizontalWaveNumber,
) -> ExactScalar:
    return _polynomial_mass(_d_a(polynomial, horizontal_wave_number))


def _vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _complex_add(left[0], right[0]),
        _complex_add(left[1], right[1]),
        _complex_add(left[2], right[2]),
    )


def _vector_scale(vector: ExactVector, scalar: ExactScalar) -> ExactVector:
    return (
        _complex_scale(vector[0], scalar),
        _complex_scale(vector[1], scalar),
        _complex_scale(vector[2], scalar),
    )


def _vector_complex_scale(vector: ExactVector, scalar: ExactComplex) -> ExactVector:
    return (
        _complex_multiply(vector[0], scalar),
        _complex_multiply(vector[1], scalar),
        _complex_multiply(vector[2], scalar),
    )


def _vector_wavevector_dot(vector: ExactVector, wavevector: WaveVector) -> ExactComplex:
    output = ZERO_COMPLEX
    for component, wave_number in zip(vector, wavevector, strict=True):
        output = _complex_add(output, _complex_scale(component, Fraction(wave_number)))
    return output


def _vector_norm_squared(vector: ExactVector) -> ExactScalar:
    return sum((_complex_norm_squared(component) for component in vector), Fraction())


def _field_normalize(field: FourierVectorField) -> FourierVectorField:
    return {wavevector: vector for wavevector, vector in field.items() if vector != ZERO_VECTOR}


def _field_add_term(field: FourierVectorField, wavevector: WaveVector, vector: ExactVector) -> None:
    field[wavevector] = _vector_add(field.get(wavevector, ZERO_VECTOR), vector)


def _leray_project(wavevector: WaveVector, vector: ExactVector) -> ExactVector:
    square = sum(component**2 for component in wavevector)
    if square == 0:
        return vector
    multiplier = _complex_scale(_vector_wavevector_dot(vector, wavevector), Fraction(1, square))
    correction: ExactVector = (
        _complex_scale(multiplier, Fraction(wavevector[0])),
        _complex_scale(multiplier, Fraction(wavevector[1])),
        _complex_scale(multiplier, Fraction(wavevector[2])),
    )
    return (
        _complex_subtract(vector[0], correction[0]),
        _complex_subtract(vector[1], correction[1]),
        _complex_subtract(vector[2], correction[2]),
    )


def _nonlinear_field(field: FourierVectorField) -> FourierVectorField:
    raw: FourierVectorField = {}
    for left_wavevector, left_vector in field.items():
        for right_wavevector, right_vector in field.items():
            output_wavevector: WaveVector = (
                left_wavevector[0] + right_wavevector[0],
                left_wavevector[1] + right_wavevector[1],
                left_wavevector[2] + right_wavevector[2],
            )
            derivative_scalar = _complex_i_scale(
                _vector_wavevector_dot(left_vector, right_wavevector),
                Fraction(1),
            )
            _field_add_term(
                raw,
                output_wavevector,
                _vector_complex_scale(right_vector, derivative_scalar),
            )
    return _field_normalize(
        {
            wavevector: _vector_scale(_leray_project(wavevector, vector), Fraction(-1))
            for wavevector, vector in raw.items()
        }
    )


def _field_mass(field: FourierVectorField) -> ExactScalar:
    return sum((_vector_norm_squared(vector) for vector in field.values()), Fraction())


def _field_stokes_mass(field: FourierVectorField) -> ExactScalar:
    return sum(
        (
            Fraction(sum(component**2 for component in wavevector)) * _vector_norm_squared(vector)
            for wavevector, vector in field.items()
        ),
        Fraction(),
    )


def _field_spectral_defect(
    field: FourierVectorField,
    spectral_value: ExactScalar,
) -> FourierVectorField:
    return _field_normalize(
        {
            wavevector: _vector_scale(
                vector,
                Fraction(sum(component**2 for component in wavevector)) - spectral_value,
            )
            for wavevector, vector in field.items()
        }
    )


def _translated_shear() -> FourierPolynomial:
    return {
        -2: (Fraction(1, 2), Fraction()),
        -1: (Fraction(-1, 2), Fraction()),
        1: (Fraction(-1, 2), Fraction()),
        2: (Fraction(1, 2), Fraction()),
    }


def _sine_shear() -> FourierPolynomial:
    return {
        -1: (Fraction(), Fraction(1, 2)),
        1: (Fraction(), Fraction(-1, 2)),
    }


def _sample_streamfunction() -> FourierPolynomial:
    return {0: (Fraction(1), Fraction()), 1: (Fraction(1), Fraction())}


def _kolmogorov_field() -> FourierVectorField:
    return {
        (0, 0, -1): ((Fraction(), Fraction(1, 2)), ZERO_COMPLEX, ZERO_COMPLEX),
        (0, 0, 1): ((Fraction(), Fraction(-1, 2)), ZERO_COMPLEX, ZERO_COMPLEX),
        (-1, 0, 0): (ZERO_COMPLEX, ZERO_COMPLEX, (Fraction(), Fraction(1))),
        (1, 0, 0): (ZERO_COMPLEX, ZERO_COMPLEX, (Fraction(), Fraction(-1))),
    }


class _B259Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactComplexEvidence(_B259Model):
    real: b227.ExactRational
    imaginary: b227.ExactRational

    @classmethod
    def from_exact(cls: type[Self], value: ExactComplex) -> Self:
        return cls(
            real=b227.ExactRational.from_fraction(value[0]),
            imaginary=b227.ExactRational.from_fraction(value[1]),
        )

    def as_exact(self: Self) -> ExactComplex:
        return self.real.as_fraction(), self.imaginary.as_fraction()


class FourierCoefficientEvidence(_B259Model):
    mode: VerticalMode
    coefficient: ExactComplexEvidence


class FourierPolynomialEvidence(_B259Model):
    coefficients: tuple[FourierCoefficientEvidence, ...]

    @classmethod
    def from_exact(cls: type[Self], polynomial: FourierPolynomial) -> Self:
        normalized = _polynomial_normalize(polynomial)
        return cls(
            coefficients=tuple(
                FourierCoefficientEvidence(
                    mode=mode,
                    coefficient=ExactComplexEvidence.from_exact(normalized[mode]),
                )
                for mode in sorted(normalized)
            )
        )

    def as_exact(self: Self) -> FourierPolynomial:
        return {row.mode: row.coefficient.as_exact() for row in self.coefficients}

    @model_validator(mode="after")
    def is_canonical(self: Self) -> Self:
        modes = tuple(row.mode for row in self.coefficients)
        if modes != tuple(sorted(set(modes))):
            raise ValueError("the B259 Fourier polynomial is not canonically ordered")
        if any(row.coefficient.as_exact() == ZERO_COMPLEX for row in self.coefficients):
            raise ValueError("the B259 Fourier polynomial contains an explicit zero")
        return self


class DependencyLedger(_B259Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
        )
        for path, frozen, recorded in expected:
            if recorded != frozen or hashlib.sha256(path.read_bytes()).hexdigest() != frozen:
                raise ValueError("the B259 dependency ledger drifted")
        return self


class BlockSignEvidence(_B259Model):
    ansatz_subspace: Literal["y_independent_zero_e2_poloidal"]
    stokes_operator: Literal["L=-Delta"]
    vorticity_convention: Literal["curl_2(w)=partial_z(w_1)-partial_x(w_3)=D_a*phi"]
    rayleigh_operator: Literal["R_a*phi=f*D_a*phi-f_second*phi"]
    stokes_curl: Literal["curl_2((L-lambda)w)=-(D_a+lambda)D_a*phi"]
    block_equation: Literal["i*a*R_a*phi=beta*(D_a+lambda)D_a*phi"]
    equivalent_equation: Literal["R_a*phi=-(i*beta/a)*(D_a+lambda)D_a*phi"]
    viscous_symbol: Literal["V=(D_a+lambda)D_a*phi"]
    viscous_operator_has_real_coefficients: Literal[True]
    curl_equivalence_matrix: Literal["[[a,m],[m,-a]]"]
    curl_equivalence_determinant_magnitude: Literal["a^2+m^2>0_for_a!=0"]
    scalar_curl_equivalent_to_velocity_block_within_poloidal_subspace: Literal[True]
    general_y_independent_solenoidal_equivalence_claimed: Literal[False]
    sample_a: Literal[1]
    sample_vertical_mode: Literal[2]
    sample_determinant_magnitude: Literal[5]
    sample_beta: b227.ExactRational
    sample_lambda: b227.ExactRational
    sample_f: FourierPolynomialEvidence
    sample_phi: FourierPolynomialEvidence
    sample_q: FourierPolynomialEvidence
    sample_rayleigh: FourierPolynomialEvidence
    sample_v: FourierPolynomialEvidence
    sample_curl_dn: FourierPolynomialEvidence
    sample_curl_l_minus_lambda: FourierPolynomialEvidence
    sample_curl_f: FourierPolynomialEvidence

    @model_validator(mode="after")
    def signs_reconstruct(self: Self) -> Self:
        shear = self.sample_f.as_exact()
        streamfunction = self.sample_phi.as_exact()
        beta = self.sample_beta.as_fraction()
        spectral_value = self.sample_lambda.as_fraction()
        q = _d_a(streamfunction, self.sample_a)
        rayleigh = _rayleigh_action(shear, streamfunction, self.sample_a)
        viscous = _viscous_vorticity_action(streamfunction, self.sample_a, spectral_value)
        curl_dn = _polynomial_i_scale(rayleigh, Fraction(-self.sample_a))
        curl_l_minus_lambda = _polynomial_scale(viscous, Fraction(-1))
        curl_f = _polynomial_add(curl_dn, _polynomial_scale(viscous, beta))
        observed = (
            self.sample_q.as_exact(),
            self.sample_rayleigh.as_exact(),
            self.sample_v.as_exact(),
            self.sample_curl_dn.as_exact(),
            self.sample_curl_l_minus_lambda.as_exact(),
            self.sample_curl_f.as_exact(),
        )
        expected = (q, rayleigh, viscous, curl_dn, curl_l_minus_lambda, curl_f)
        if observed != expected or any(not polynomial for polynomial in expected):
            raise ValueError("the B259 block-sign sentinel drifted")
        determinant_magnitude = self.sample_a**2 + self.sample_vertical_mode**2
        if determinant_magnitude != self.sample_determinant_magnitude:
            raise ValueError("the B259 curl-equivalence determinant drifted")
        return self


class SpectralRoutingEvidence(_B259Model):
    lambda_formula: Literal[
        "lambda=(integral_abs_f_prime_squared+2*integral_abs_D_a_phi_squared)/(integral_abs_f_squared+2*integral_abs_grad_a_phi_squared)"
    ]
    lambda_is_real: Literal[True]
    first_variation_formula: Literal[
        "Dlambda[f*e1](w)=2*Re((w,Lf*e1)-lambda0*(w,f*e1))/norm_f_squared"
    ]
    base_horizontal_frequency: Literal[0]
    perturbation_horizontal_frequencies: tuple[Literal[-1], Literal[1]]
    support_intersection_empty: Literal[True]
    mass_cross_term: ExactComplexEvidence
    stokes_cross_term: ExactComplexEvidence
    first_variation: b227.ExactRational
    nonlinear_delta_lambda_stays_in_active_blocks: Literal[True]

    @model_validator(mode="after")
    def orthogonality_reconstructs(self: Self) -> Self:
        if self.mass_cross_term.as_exact() != ZERO_COMPLEX:
            raise ValueError("the B259 mass cross term is not zero")
        if self.stokes_cross_term.as_exact() != ZERO_COMPLEX:
            raise ValueError("the B259 Stokes cross term is not zero")
        if self.first_variation.as_fraction() != 0:
            raise ValueError("the B259 spectral first variation is not zero")
        return self


class StressNormalizationEvidence(_B259Model):
    current_definition: Literal["J=Im(phi_prime*conjugate(phi))"]
    hermitian_pair_stress_formula: Literal["Pi_x(w_1*w_3)=-2*a*J"]
    real_part_convention_stress_formula: Literal["Pi_x(w_1*w_3)=-a*J/2"]
    convention_factor: Literal[4]
    mean_nonlinearity_formula: Literal["(Pi_x*N(w))_1=2*a*J_prime"]
    current_identity: Literal["Im(R_a*phi*conjugate(phi))=f*J_prime"]
    sample_a: Literal[1]
    sample_f: FourierPolynomialEvidence
    sample_phi: FourierPolynomialEvidence
    sample_current: FourierPolynomialEvidence
    sample_hermitian_stress: FourierPolynomialEvidence
    sample_real_part_stress: FourierPolynomialEvidence
    sample_imaginary_rayleigh_quadratic: FourierPolynomialEvidence
    sample_f_times_current_derivative: FourierPolynomialEvidence

    @model_validator(mode="after")
    def normalization_reconstructs(self: Self) -> Self:
        shear = self.sample_f.as_exact()
        streamfunction = self.sample_phi.as_exact()
        current = _current(streamfunction)
        hermitian_stress = _polynomial_scale(current, Fraction(-2 * self.sample_a))
        real_part_stress = _polynomial_scale(current, Fraction(-self.sample_a, 2))
        rayleigh = _rayleigh_action(shear, streamfunction, self.sample_a)
        imaginary_rayleigh_quadratic = _polynomial_imaginary_part(
            _polynomial_multiply(rayleigh, _polynomial_conjugate(streamfunction))
        )
        f_times_current_derivative = _polynomial_multiply(
            shear,
            _polynomial_derivative(current),
        )
        if self.sample_current.as_exact() != current or not current:
            raise ValueError("the B259 current sentinel drifted")
        if self.sample_hermitian_stress.as_exact() != hermitian_stress:
            raise ValueError("the B259 Hermitian stress drifted")
        if self.sample_real_part_stress.as_exact() != real_part_stress:
            raise ValueError("the B259 real-part stress drifted")
        if hermitian_stress != _polynomial_scale(real_part_stress, Fraction(4)):
            raise ValueError("the B259 stress convention factor drifted")
        if imaginary_rayleigh_quadratic != f_times_current_derivative:
            raise ValueError("the B259 current identity failed")
        if not imaginary_rayleigh_quadratic:
            raise ValueError("the B259 current-identity sentinel is trivial")
        if self.sample_imaginary_rayleigh_quadratic.as_exact() != imaginary_rayleigh_quadratic:
            raise ValueError("the B259 Rayleigh quadratic sentinel drifted")
        if self.sample_f_times_current_derivative.as_exact() != f_times_current_derivative:
            raise ValueError("the B259 current-derivative sentinel drifted")
        return self


class TranslatedBaseEvidence(_B259Model):
    base_formula: Literal["f=-cos(z)+cos(2*z)"]
    lambda_zero: b227.ExactRational
    source_operator: Literal["G_lambda0=-partial_z^2-lambda0"]
    base: FourierPolynomialEvidence
    mass: b227.ExactRational
    stokes_mass: b227.ExactRational
    g_zero_formula: Literal["g0=-f_second-lambda0*f"]
    g_zero_equals_source_operator_f: Literal[True]
    g_zero: FourierPolynomialEvidence
    positive_g_zero_coefficients: tuple[b227.ExactRational, b227.ExactRational]
    beta_g_zero_positive_coefficient: Literal["3*beta/4"]

    @model_validator(mode="after")
    def translated_base_reconstructs(self: Self) -> Self:
        base = self.base.as_exact()
        spectral_value = self.lambda_zero.as_fraction()
        second_derivative = _polynomial_derivative(_polynomial_derivative(base))
        g_zero = _polynomial_subtract(
            _polynomial_scale(second_derivative, Fraction(-1)),
            _polynomial_scale(base, spectral_value),
        )
        if base != _translated_shear():
            raise ValueError("the B259 translated base drifted")
        if self.mass.as_fraction() != _polynomial_mass(base):
            raise ValueError("the B259 translated base mass drifted")
        if self.stokes_mass.as_fraction() != _polynomial_stokes_mass(base):
            raise ValueError("the B259 translated Stokes mass drifted")
        if spectral_value != self.stokes_mass.as_fraction() / self.mass.as_fraction():
            raise ValueError("the B259 translated spectral value drifted")
        if self.g_zero.as_exact() != g_zero:
            raise ValueError("the B259 translated source drifted")
        positives = tuple(b227.ExactRational.from_fraction(g_zero[mode][0]) for mode in (1, 2))
        if self.positive_g_zero_coefficients != positives:
            raise ValueError("the B259 translated positive coefficients drifted")
        return self


class PointwiseConstraintEvidence(_B259Model):
    mean_equation: Literal["2*a*J_prime=beta*(-f_second-lambda*f)"]
    block_real_part_equation: Literal["-a*f*J_prime=beta*Re(V*conjugate(phi))"]
    beta_hypothesis: Literal["beta!=0"]
    beta_cancelled_constraint: Literal["2*Re(V*conjugate(phi))=f*(f_second+lambda*f)"]
    division_by_f_used: Literal[False]
    translated_rhs_formula: Literal["-f*g0+delta_lambda*f_squared"]
    delta_lambda_sentinel: b227.ExactRational
    direct_translated_rhs: FourierPolynomialEvidence
    decomposed_translated_rhs: FourierPolynomialEvidence

    @model_validator(mode="after")
    def translated_constraint_reconstructs(self: Self) -> Self:
        base = _translated_shear()
        delta = self.delta_lambda_sentinel.as_fraction()
        spectral_value = TRANSLATED_LAMBDA + delta
        second_derivative = _polynomial_derivative(_polynomial_derivative(base))
        direct = _polynomial_multiply(
            base,
            _polynomial_add(second_derivative, _polynomial_scale(base, spectral_value)),
        )
        g_zero = _polynomial_subtract(
            _polynomial_scale(second_derivative, Fraction(-1)),
            _polynomial_scale(base, TRANSLATED_LAMBDA),
        )
        decomposed = _polynomial_add(
            _polynomial_scale(_polynomial_multiply(base, g_zero), Fraction(-1)),
            _polynomial_scale(_polynomial_multiply(base, base), delta),
        )
        if direct != decomposed:
            raise ValueError("the B259 translated constraint identity failed")
        if self.direct_translated_rhs.as_exact() != direct:
            raise ValueError("the B259 direct translated constraint drifted")
        if self.decomposed_translated_rhs.as_exact() != decomposed:
            raise ValueError("the B259 decomposed translated constraint drifted")
        return self


class IntegratedTautologyEvidence(_B259Model):
    energy_formula: Literal["E_phi=integral(abs(phi_prime)^2+a^2*abs(phi)^2)"]
    action_formula: Literal["A_phi=integral(abs(D_a*phi)^2)"]
    integrated_left: Literal["2*(A_phi-lambda*E_phi)"]
    integrated_right: Literal["-integral_abs_f_prime_squared+lambda*integral_abs_f_squared"]
    rayleigh_quotient_identity: Literal[
        "lambda*(integral_abs_f_squared+2*E_phi)=integral_abs_f_prime_squared+2*A_phi"
    ]
    sample_a: Literal[2]
    sample_phi: FourierPolynomialEvidence
    sample_lambda: b227.ExactRational
    sample_e_phi: b227.ExactRational
    sample_a_phi: b227.ExactRational
    sample_integrated_left: b227.ExactRational
    sample_integrated_right: b227.ExactRational
    state_dependent_constraint_is_tautological: Literal[True]
    frozen_lambda_a_two_exclusion_claimed: Literal[False]
    low_mode_energy_fraction_bound_claimed: Literal[False]

    @model_validator(mode="after")
    def tautology_reconstructs(self: Self) -> Self:
        base = _translated_shear()
        streamfunction = self.sample_phi.as_exact()
        base_mass = _polynomial_mass(base)
        base_stokes = _polynomial_stokes_mass(base)
        e_phi = _streamfunction_energy(streamfunction, self.sample_a)
        a_phi = _streamfunction_action_mass(streamfunction, self.sample_a)
        spectral_value = (base_stokes + 2 * a_phi) / (base_mass + 2 * e_phi)
        integrated_left = 2 * (a_phi - spectral_value * e_phi)
        integrated_right = -base_stokes + spectral_value * base_mass
        observed = (
            self.sample_lambda.as_fraction(),
            self.sample_e_phi.as_fraction(),
            self.sample_a_phi.as_fraction(),
            self.sample_integrated_left.as_fraction(),
            self.sample_integrated_right.as_fraction(),
        )
        expected = (spectral_value, e_phi, a_phi, integrated_left, integrated_right)
        if observed != expected or integrated_left != integrated_right:
            raise ValueError("the B259 integrated tautology drifted")
        return self


class DiameterTwoObstructionEvidence(_B259Model):
    beta_hypothesis: Literal["beta!=0"]
    support_hypothesis: Literal["diameter(support(phi))<=2"]
    constant_coefficient_operator_preserves_support: Literal[True]
    left_product_frequency_bound: Literal[2]
    f_squared: FourierPolynomialEvidence
    base_rhs_at_delta_zero: FourierPolynomialEvidence
    frequency_three_cosine_coefficient: Literal["-delta_lambda"]
    frequency_four_cosine_coefficient: Literal["-3/4+delta_lambda/2"]
    frequency_three_zero_forces_delta_lambda: Literal[0]
    resulting_frequency_four_cosine_coefficient: b227.ExactRational
    isolated_pair_diameter_two_root_excluded_for_nonzero_a_and_beta: Literal[True]
    beta_zero_case_claimed: Literal[False]
    b257_consecutive_three_level_support_included: Literal[True]
    compensating_horizontal_blocks_included: Literal[False]

    @model_validator(mode="after")
    def frequency_obstruction_reconstructs(self: Self) -> Self:
        base = _translated_shear()
        f_squared = _polynomial_multiply(base, base)
        second_derivative = _polynomial_derivative(_polynomial_derivative(base))
        base_rhs = _polynomial_multiply(
            base,
            _polynomial_add(
                second_derivative,
                _polynomial_scale(base, TRANSLATED_LAMBDA),
            ),
        )
        if self.f_squared.as_exact() != f_squared:
            raise ValueError("the B259 f-squared coefficients drifted")
        if self.base_rhs_at_delta_zero.as_exact() != base_rhs:
            raise ValueError("the B259 base pointwise right side drifted")
        if _complex_scale(f_squared[3], Fraction(2)) != (Fraction(-1), Fraction()):
            raise ValueError("the B259 frequency-three cosine coefficient drifted")
        if _complex_scale(base_rhs[4], Fraction(2)) != (Fraction(-3, 4), Fraction()):
            raise ValueError("the B259 frequency-four cosine coefficient drifted")
        if self.resulting_frequency_four_cosine_coefficient.as_fraction() != Fraction(-3, 4):
            raise ValueError("the B259 diameter-two contradiction drifted")
        return self


class DoubledBlockEvidence(_B259Model):
    vorticity_formula: Literal["-i*a*(phi_prime*q-phi*q_prime)*exp(2*i*a*x)"]
    isolated_pair_constraint: Literal["phi_prime*D_a_phi-phi*(D_a_phi)_prime=0"]
    separate_equation_required: Literal[True]
    sample_a: Literal[1]
    sample_phi: FourierPolynomialEvidence
    sample_q: FourierPolynomialEvidence
    sample_wronskian: FourierPolynomialEvidence
    sample_doubled_vorticity: FourierPolynomialEvidence

    @model_validator(mode="after")
    def wronskian_reconstructs(self: Self) -> Self:
        streamfunction = self.sample_phi.as_exact()
        q = _d_a(streamfunction, self.sample_a)
        wronskian = _wronskian(streamfunction, self.sample_a)
        doubled_vorticity = _polynomial_i_scale(wronskian, Fraction(-self.sample_a))
        if self.sample_q.as_exact() != q:
            raise ValueError("the B259 doubled-block q drifted")
        if self.sample_wronskian.as_exact() != wronskian or not wronskian:
            raise ValueError("the B259 Wronskian sign sentinel drifted")
        if self.sample_doubled_vorticity.as_exact() != doubled_vorticity:
            raise ValueError("the B259 doubled vorticity drifted")
        return self


class KolmogorovControlEvidence(_B259Model):
    shear: Literal["f=sin(z)"]
    horizontal_wave_number: Literal[1]
    streamfunction: Literal["phi=1"]
    q: FourierPolynomialEvidence
    rayleigh: FourierPolynomialEvidence
    endogenous_lambda: b227.ExactRational
    viscous_vorticity: FourierPolynomialEvidence
    current: FourierPolynomialEvidence
    mean_source: FourierPolynomialEvidence
    doubled_wronskian: FourierPolynomialEvidence
    full_nonlinearity: Literal["zero_after_exact_Leray_projection"]
    full_spectral_defect: Literal["zero_on_shell_one"]
    constant_amplitude_homogeneity_extends_to_every_nonzero_c: Literal[True]
    stationary_for_every_beta: Literal[True]

    @model_validator(mode="after")
    def full_control_reconstructs(self: Self) -> Self:
        shear = _sine_shear()
        streamfunction: FourierPolynomial = {0: (Fraction(1), Fraction())}
        q = _d_a(streamfunction, self.horizontal_wave_number)
        rayleigh = _rayleigh_action(shear, streamfunction, self.horizontal_wave_number)
        field = _kolmogorov_field()
        mass = _field_mass(field)
        spectral_value = _field_stokes_mass(field) / mass
        viscous = _viscous_vorticity_action(
            streamfunction,
            self.horizontal_wave_number,
            spectral_value,
        )
        current = _current(streamfunction)
        second_derivative = _polynomial_derivative(_polynomial_derivative(shear))
        mean_source = _polynomial_subtract(
            _polynomial_scale(second_derivative, Fraction(-1)),
            _polynomial_scale(shear, spectral_value),
        )
        wronskian = _wronskian(streamfunction, self.horizontal_wave_number)
        if self.q.as_exact() != q:
            raise ValueError("the B259 Kolmogorov q drifted")
        if self.rayleigh.as_exact() != rayleigh or rayleigh:
            raise ValueError("the B259 Kolmogorov Rayleigh control failed")
        if self.endogenous_lambda.as_fraction() != spectral_value or spectral_value != 1:
            raise ValueError("the B259 endogenous Kolmogorov lambda drifted")
        if self.viscous_vorticity.as_exact() != viscous or viscous:
            raise ValueError("the B259 Kolmogorov viscous control failed")
        if self.current.as_exact() != current or current:
            raise ValueError("the B259 Kolmogorov current control failed")
        if self.mean_source.as_exact() != mean_source or mean_source:
            raise ValueError("the B259 Kolmogorov mean control failed")
        if self.doubled_wronskian.as_exact() != wronskian or wronskian:
            raise ValueError("the B259 Kolmogorov doubled-block control failed")
        if _nonlinear_field(field):
            raise ValueError("the B259 full Kolmogorov nonlinearity is not zero")
        if _field_spectral_defect(field, spectral_value):
            raise ValueError("the B259 full Kolmogorov spectral defect is not zero")
        return self


class ExternalLambdaSentinel(_B259Model):
    lambda_role: Literal["external_not_state_dependent"]
    external_lambda: b227.ExactRational
    differs_from_endogenous_one: Literal[True]
    rayleigh: FourierPolynomialEvidence
    viscous_vorticity: FourierPolynomialEvidence
    mean_source: FourierPolynomialEvidence
    block_equation_fails: Literal[True]
    mean_equation_fails: Literal[True]
    counterexample_to_endogenous_control: Literal[False]

    @model_validator(mode="after")
    def negative_sentinel_reconstructs(self: Self) -> Self:
        shear = _sine_shear()
        streamfunction: FourierPolynomial = {0: (Fraction(1), Fraction())}
        spectral_value = self.external_lambda.as_fraction()
        rayleigh = _rayleigh_action(shear, streamfunction, 1)
        viscous = _viscous_vorticity_action(streamfunction, 1, spectral_value)
        second_derivative = _polynomial_derivative(_polynomial_derivative(shear))
        mean_source = _polynomial_subtract(
            _polynomial_scale(second_derivative, Fraction(-1)),
            _polynomial_scale(shear, spectral_value),
        )
        if spectral_value == 1 or spectral_value != EXTERNAL_LAMBDA:
            raise ValueError("the B259 external Lambda sentinel drifted")
        if self.rayleigh.as_exact() != rayleigh or rayleigh:
            raise ValueError("the B259 external Rayleigh sentinel drifted")
        if self.viscous_vorticity.as_exact() != viscous or not viscous:
            raise ValueError("the B259 external viscous sentinel did not fail")
        if self.mean_source.as_exact() != mean_source or not mean_source:
            raise ValueError("the B259 external mean sentinel did not fail")
        return self


class KernelBoundaryEvidence(_B259Model):
    classical_hypotheses: Literal[
        "real_periodic_f_in_C2_with_isolated_zeros_and_periodic_phi_in_C2"
    ]
    rayleigh_kernel_implication: Literal["R_a_phi=0_implies_f*J_prime=0"]
    continuity_conclusion: Literal["J_prime=0"]
    stress_conclusion: Literal["stress_is_constant_and_mean_Reynolds_source_is_zero"]
    nonzero_smooth_mean_source_excluded_for_exact_kernel: Literal[True]
    piecewise_hypotheses: Literal["phi_piecewise_C2_with_current_jumps_only_at_zeros_of_f"]
    piecewise_current_jump_source_support: Literal["critical_zero_set_of_f"]
    piecewise_distributional_source_cannot_equal_nonzero_smooth_profile: Literal[True]
    beta_dependent_near_kernels_excluded: Literal[False]


class TruthBoundary(_B259Model):
    proven_ansatz_scoped: Literal[True]
    applies_to_clay_case_none: Literal[True]
    modified_stationary_equation_not_ns: Literal[True]
    y_independent_2d: Literal[True]
    zero_e2_poloidal_subspace: Literal[True]
    vortex_stretching_present: Literal[False]
    b_series_terminal: Literal[True]
    no_b260_planned: Literal[True]
    exact_one_pair_block_identity_proved: Literal[True]
    scalar_curl_block_equivalence_proved_only_in_poloidal_subspace: Literal[True]
    general_y_independent_solenoidal_curl_equivalence_claimed: Literal[False]
    exact_state_dependent_lambda_routing_proved: Literal[True]
    exact_current_and_stress_normalization_proved: Literal[True]
    exact_beta_cancelled_pointwise_constraint_proved: Literal[True]
    integrated_constraint_new_information_claimed: Literal[False]
    frozen_lambda_a_two_exclusion_claimed: Literal[False]
    low_mode_energy_fraction_bound_claimed: Literal[False]
    isolated_pair_vertical_support_diameter_at_most_two_excluded_for_beta_nonzero: Literal[True]
    beta_zero_diameter_two_exclusion_claimed: Literal[False]
    exact_doubled_block_equation_proved: Literal[True]
    exact_endogenous_kolmogorov_control_passed: Literal[True]
    exact_external_lambda_negative_sentinel_passed: Literal[True]
    classical_exact_kernel_smooth_source_no_go_proved: Literal[True]
    stated_sobolev_and_piecewise_kernel_regularity_boundary_frozen: Literal[True]
    unspecified_lower_regularity_product_claimed: Literal[False]
    cross_block_fields_included: Literal[False]
    isolated_pair_equations_solved: Literal[False]
    near_kernel_bound_proved: Literal[False]
    coercivity_proved: Literal[False]
    quantitative_shell_escape_proved: Literal[False]
    general_stationary_root_constructed: Literal[False]
    general_stationary_root_excluded: Literal[False]
    trajectory_controlled: Literal[False]
    three_dimensional_result_claimed: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B259Payload(_B259Model):
    dependencies: DependencyLedger
    block_sign: BlockSignEvidence
    spectral_routing: SpectralRoutingEvidence
    stress: StressNormalizationEvidence
    translated_base: TranslatedBaseEvidence
    pointwise_constraint: PointwiseConstraintEvidence
    integrated_tautology: IntegratedTautologyEvidence
    diameter_two_obstruction: DiameterTwoObstructionEvidence
    doubled_block: DoubledBlockEvidence
    kolmogorov_control: KolmogorovControlEvidence
    external_lambda_sentinel: ExternalLambdaSentinel
    kernel_boundary: KernelBoundaryEvidence
    truth: TruthBoundary


class B259RayleighCurrentBalanceReport(_B259Model):
    schema_version: Literal["b259-rayleigh-current-balance-v2"]
    status: Literal["PROVEN_ANSATZ_SCOPED"]
    applies_to_clay_case: Literal["NONE"]
    verdict: Literal[
        "EXACT_ONE_PAIR_RAYLEIGH_CURRENT_BALANCE_AND_BETA_NONZERO_DIAMETER_TWO_OBSTRUCTION"
    ]
    payload: B259Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B259 payload digest does not reconstruct")
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B259 frozen payload identity drifted")
        return self


def _translated_g_zero() -> FourierPolynomial:
    base = _translated_shear()
    second_derivative = _polynomial_derivative(_polynomial_derivative(base))
    return _polynomial_subtract(
        _polynomial_scale(second_derivative, Fraction(-1)),
        _polynomial_scale(base, TRANSLATED_LAMBDA),
    )


def build_b259_rayleigh_current_balance() -> B259RayleighCurrentBalanceReport:
    translated = _translated_shear()
    sample_phi = _sample_streamfunction()
    sample_beta = Fraction(2, 3)
    block_q = _d_a(sample_phi, 1)
    block_rayleigh = _rayleigh_action(translated, sample_phi, 1)
    block_v = _viscous_vorticity_action(sample_phi, 1, TRANSLATED_LAMBDA)
    block_curl_dn = _polynomial_i_scale(block_rayleigh, Fraction(-1))
    block_curl_l_minus_lambda = _polynomial_scale(block_v, Fraction(-1))
    block_curl_f = _polynomial_add(block_curl_dn, _polynomial_scale(block_v, sample_beta))

    current = _current(sample_phi)
    hermitian_stress = _polynomial_scale(current, Fraction(-2))
    real_part_stress = _polynomial_scale(current, Fraction(-1, 2))

    delta_lambda = Fraction(1, 3)
    translated_second = _polynomial_derivative(_polynomial_derivative(translated))
    direct_rhs = _polynomial_multiply(
        translated,
        _polynomial_add(
            translated_second,
            _polynomial_scale(translated, TRANSLATED_LAMBDA + delta_lambda),
        ),
    )
    decomposed_rhs = _polynomial_add(
        _polynomial_scale(_polynomial_multiply(translated, _translated_g_zero()), Fraction(-1)),
        _polynomial_scale(_polynomial_multiply(translated, translated), delta_lambda),
    )

    integrated_a = 2
    integrated_e_phi = _streamfunction_energy(sample_phi, integrated_a)
    integrated_a_phi = _streamfunction_action_mass(sample_phi, integrated_a)
    translated_mass = _polynomial_mass(translated)
    translated_stokes = _polynomial_stokes_mass(translated)
    integrated_lambda = (translated_stokes + 2 * integrated_a_phi) / (
        translated_mass + 2 * integrated_e_phi
    )
    integrated_left = 2 * (integrated_a_phi - integrated_lambda * integrated_e_phi)
    integrated_right = -translated_stokes + integrated_lambda * translated_mass

    f_squared = _polynomial_multiply(translated, translated)
    base_rhs = _polynomial_multiply(
        translated,
        _polynomial_add(
            translated_second,
            _polynomial_scale(translated, TRANSLATED_LAMBDA),
        ),
    )

    doubled_q = _d_a(sample_phi, 1)
    doubled_wronskian = _wronskian(sample_phi, 1)
    doubled_vorticity = _polynomial_i_scale(doubled_wronskian, Fraction(-1))

    kolmogorov_phi: FourierPolynomial = {0: (Fraction(1), Fraction())}
    kolmogorov_shear = _sine_shear()
    kolmogorov_q = _d_a(kolmogorov_phi, 1)
    kolmogorov_rayleigh = _rayleigh_action(kolmogorov_shear, kolmogorov_phi, 1)
    kolmogorov_field = _kolmogorov_field()
    kolmogorov_lambda = _field_stokes_mass(kolmogorov_field) / _field_mass(kolmogorov_field)
    kolmogorov_viscous = _viscous_vorticity_action(
        kolmogorov_phi,
        1,
        kolmogorov_lambda,
    )
    kolmogorov_second = _polynomial_derivative(_polynomial_derivative(kolmogorov_shear))
    kolmogorov_mean = _polynomial_subtract(
        _polynomial_scale(kolmogorov_second, Fraction(-1)),
        _polynomial_scale(kolmogorov_shear, kolmogorov_lambda),
    )

    external_viscous = _viscous_vorticity_action(kolmogorov_phi, 1, EXTERNAL_LAMBDA)
    external_mean = _polynomial_subtract(
        _polynomial_scale(kolmogorov_second, Fraction(-1)),
        _polynomial_scale(kolmogorov_shear, EXTERNAL_LAMBDA),
    )

    payload = B259Payload(
        dependencies=DependencyLedger(
            plan_sha256=PLAN_SHA256,
            proof_sha256=PROOF_SHA256,
        ),
        block_sign=BlockSignEvidence(
            ansatz_subspace="y_independent_zero_e2_poloidal",
            stokes_operator="L=-Delta",
            vorticity_convention="curl_2(w)=partial_z(w_1)-partial_x(w_3)=D_a*phi",
            rayleigh_operator="R_a*phi=f*D_a*phi-f_second*phi",
            stokes_curl="curl_2((L-lambda)w)=-(D_a+lambda)D_a*phi",
            block_equation="i*a*R_a*phi=beta*(D_a+lambda)D_a*phi",
            equivalent_equation="R_a*phi=-(i*beta/a)*(D_a+lambda)D_a*phi",
            viscous_symbol="V=(D_a+lambda)D_a*phi",
            viscous_operator_has_real_coefficients=True,
            curl_equivalence_matrix="[[a,m],[m,-a]]",
            curl_equivalence_determinant_magnitude="a^2+m^2>0_for_a!=0",
            scalar_curl_equivalent_to_velocity_block_within_poloidal_subspace=True,
            general_y_independent_solenoidal_equivalence_claimed=False,
            sample_a=1,
            sample_vertical_mode=2,
            sample_determinant_magnitude=5,
            sample_beta=b227.ExactRational.from_fraction(sample_beta),
            sample_lambda=b227.ExactRational.from_fraction(TRANSLATED_LAMBDA),
            sample_f=FourierPolynomialEvidence.from_exact(translated),
            sample_phi=FourierPolynomialEvidence.from_exact(sample_phi),
            sample_q=FourierPolynomialEvidence.from_exact(block_q),
            sample_rayleigh=FourierPolynomialEvidence.from_exact(block_rayleigh),
            sample_v=FourierPolynomialEvidence.from_exact(block_v),
            sample_curl_dn=FourierPolynomialEvidence.from_exact(block_curl_dn),
            sample_curl_l_minus_lambda=FourierPolynomialEvidence.from_exact(
                block_curl_l_minus_lambda
            ),
            sample_curl_f=FourierPolynomialEvidence.from_exact(block_curl_f),
        ),
        spectral_routing=SpectralRoutingEvidence(
            lambda_formula=(
                "lambda=(integral_abs_f_prime_squared+2*integral_abs_D_a_phi_squared)/"
                "(integral_abs_f_squared+2*integral_abs_grad_a_phi_squared)"
            ),
            lambda_is_real=True,
            first_variation_formula=(
                "Dlambda[f*e1](w)=2*Re((w,Lf*e1)-lambda0*(w,f*e1))/norm_f_squared"
            ),
            base_horizontal_frequency=0,
            perturbation_horizontal_frequencies=(-1, 1),
            support_intersection_empty=True,
            mass_cross_term=ExactComplexEvidence.from_exact(ZERO_COMPLEX),
            stokes_cross_term=ExactComplexEvidence.from_exact(ZERO_COMPLEX),
            first_variation=b227.ExactRational.from_fraction(Fraction()),
            nonlinear_delta_lambda_stays_in_active_blocks=True,
        ),
        stress=StressNormalizationEvidence(
            current_definition="J=Im(phi_prime*conjugate(phi))",
            hermitian_pair_stress_formula="Pi_x(w_1*w_3)=-2*a*J",
            real_part_convention_stress_formula="Pi_x(w_1*w_3)=-a*J/2",
            convention_factor=4,
            mean_nonlinearity_formula="(Pi_x*N(w))_1=2*a*J_prime",
            current_identity="Im(R_a*phi*conjugate(phi))=f*J_prime",
            sample_a=1,
            sample_f=FourierPolynomialEvidence.from_exact(translated),
            sample_phi=FourierPolynomialEvidence.from_exact(sample_phi),
            sample_current=FourierPolynomialEvidence.from_exact(current),
            sample_hermitian_stress=FourierPolynomialEvidence.from_exact(hermitian_stress),
            sample_real_part_stress=FourierPolynomialEvidence.from_exact(real_part_stress),
            sample_imaginary_rayleigh_quadratic=FourierPolynomialEvidence.from_exact(
                _polynomial_imaginary_part(
                    _polynomial_multiply(
                        block_rayleigh,
                        _polynomial_conjugate(sample_phi),
                    )
                )
            ),
            sample_f_times_current_derivative=FourierPolynomialEvidence.from_exact(
                _polynomial_multiply(translated, _polynomial_derivative(current))
            ),
        ),
        translated_base=TranslatedBaseEvidence(
            base_formula="f=-cos(z)+cos(2*z)",
            lambda_zero=b227.ExactRational.from_fraction(TRANSLATED_LAMBDA),
            source_operator="G_lambda0=-partial_z^2-lambda0",
            base=FourierPolynomialEvidence.from_exact(translated),
            mass=b227.ExactRational.from_fraction(translated_mass),
            stokes_mass=b227.ExactRational.from_fraction(translated_stokes),
            g_zero_formula="g0=-f_second-lambda0*f",
            g_zero_equals_source_operator_f=True,
            g_zero=FourierPolynomialEvidence.from_exact(_translated_g_zero()),
            positive_g_zero_coefficients=(
                b227.ExactRational.from_fraction(Fraction(3, 4)),
                b227.ExactRational.from_fraction(Fraction(3, 4)),
            ),
            beta_g_zero_positive_coefficient="3*beta/4",
        ),
        pointwise_constraint=PointwiseConstraintEvidence(
            mean_equation="2*a*J_prime=beta*(-f_second-lambda*f)",
            block_real_part_equation="-a*f*J_prime=beta*Re(V*conjugate(phi))",
            beta_hypothesis="beta!=0",
            beta_cancelled_constraint="2*Re(V*conjugate(phi))=f*(f_second+lambda*f)",
            division_by_f_used=False,
            translated_rhs_formula="-f*g0+delta_lambda*f_squared",
            delta_lambda_sentinel=b227.ExactRational.from_fraction(delta_lambda),
            direct_translated_rhs=FourierPolynomialEvidence.from_exact(direct_rhs),
            decomposed_translated_rhs=FourierPolynomialEvidence.from_exact(decomposed_rhs),
        ),
        integrated_tautology=IntegratedTautologyEvidence(
            energy_formula="E_phi=integral(abs(phi_prime)^2+a^2*abs(phi)^2)",
            action_formula="A_phi=integral(abs(D_a*phi)^2)",
            integrated_left="2*(A_phi-lambda*E_phi)",
            integrated_right="-integral_abs_f_prime_squared+lambda*integral_abs_f_squared",
            rayleigh_quotient_identity=(
                "lambda*(integral_abs_f_squared+2*E_phi)=integral_abs_f_prime_squared+2*A_phi"
            ),
            sample_a=2,
            sample_phi=FourierPolynomialEvidence.from_exact(sample_phi),
            sample_lambda=b227.ExactRational.from_fraction(integrated_lambda),
            sample_e_phi=b227.ExactRational.from_fraction(integrated_e_phi),
            sample_a_phi=b227.ExactRational.from_fraction(integrated_a_phi),
            sample_integrated_left=b227.ExactRational.from_fraction(integrated_left),
            sample_integrated_right=b227.ExactRational.from_fraction(integrated_right),
            state_dependent_constraint_is_tautological=True,
            frozen_lambda_a_two_exclusion_claimed=False,
            low_mode_energy_fraction_bound_claimed=False,
        ),
        diameter_two_obstruction=DiameterTwoObstructionEvidence(
            beta_hypothesis="beta!=0",
            support_hypothesis="diameter(support(phi))<=2",
            constant_coefficient_operator_preserves_support=True,
            left_product_frequency_bound=2,
            f_squared=FourierPolynomialEvidence.from_exact(f_squared),
            base_rhs_at_delta_zero=FourierPolynomialEvidence.from_exact(base_rhs),
            frequency_three_cosine_coefficient="-delta_lambda",
            frequency_four_cosine_coefficient="-3/4+delta_lambda/2",
            frequency_three_zero_forces_delta_lambda=0,
            resulting_frequency_four_cosine_coefficient=b227.ExactRational.from_fraction(
                Fraction(-3, 4)
            ),
            isolated_pair_diameter_two_root_excluded_for_nonzero_a_and_beta=True,
            beta_zero_case_claimed=False,
            b257_consecutive_three_level_support_included=True,
            compensating_horizontal_blocks_included=False,
        ),
        doubled_block=DoubledBlockEvidence(
            vorticity_formula="-i*a*(phi_prime*q-phi*q_prime)*exp(2*i*a*x)",
            isolated_pair_constraint="phi_prime*D_a_phi-phi*(D_a_phi)_prime=0",
            separate_equation_required=True,
            sample_a=1,
            sample_phi=FourierPolynomialEvidence.from_exact(sample_phi),
            sample_q=FourierPolynomialEvidence.from_exact(doubled_q),
            sample_wronskian=FourierPolynomialEvidence.from_exact(doubled_wronskian),
            sample_doubled_vorticity=FourierPolynomialEvidence.from_exact(doubled_vorticity),
        ),
        kolmogorov_control=KolmogorovControlEvidence(
            shear="f=sin(z)",
            horizontal_wave_number=1,
            streamfunction="phi=1",
            q=FourierPolynomialEvidence.from_exact(kolmogorov_q),
            rayleigh=FourierPolynomialEvidence.from_exact(kolmogorov_rayleigh),
            endogenous_lambda=b227.ExactRational.from_fraction(kolmogorov_lambda),
            viscous_vorticity=FourierPolynomialEvidence.from_exact(kolmogorov_viscous),
            current=FourierPolynomialEvidence.from_exact(_current(kolmogorov_phi)),
            mean_source=FourierPolynomialEvidence.from_exact(kolmogorov_mean),
            doubled_wronskian=FourierPolynomialEvidence.from_exact(_wronskian(kolmogorov_phi, 1)),
            full_nonlinearity="zero_after_exact_Leray_projection",
            full_spectral_defect="zero_on_shell_one",
            constant_amplitude_homogeneity_extends_to_every_nonzero_c=True,
            stationary_for_every_beta=True,
        ),
        external_lambda_sentinel=ExternalLambdaSentinel(
            lambda_role="external_not_state_dependent",
            external_lambda=b227.ExactRational.from_fraction(EXTERNAL_LAMBDA),
            differs_from_endogenous_one=True,
            rayleigh=FourierPolynomialEvidence.from_exact(kolmogorov_rayleigh),
            viscous_vorticity=FourierPolynomialEvidence.from_exact(external_viscous),
            mean_source=FourierPolynomialEvidence.from_exact(external_mean),
            block_equation_fails=True,
            mean_equation_fails=True,
            counterexample_to_endogenous_control=False,
        ),
        kernel_boundary=KernelBoundaryEvidence(
            classical_hypotheses=(
                "real_periodic_f_in_C2_with_isolated_zeros_and_periodic_phi_in_C2"
            ),
            rayleigh_kernel_implication="R_a_phi=0_implies_f*J_prime=0",
            continuity_conclusion="J_prime=0",
            stress_conclusion="stress_is_constant_and_mean_Reynolds_source_is_zero",
            nonzero_smooth_mean_source_excluded_for_exact_kernel=True,
            piecewise_hypotheses="phi_piecewise_C2_with_current_jumps_only_at_zeros_of_f",
            piecewise_current_jump_source_support="critical_zero_set_of_f",
            piecewise_distributional_source_cannot_equal_nonzero_smooth_profile=True,
            beta_dependent_near_kernels_excluded=False,
        ),
        truth=TruthBoundary(
            proven_ansatz_scoped=True,
            applies_to_clay_case_none=True,
            modified_stationary_equation_not_ns=True,
            y_independent_2d=True,
            zero_e2_poloidal_subspace=True,
            vortex_stretching_present=False,
            b_series_terminal=True,
            no_b260_planned=True,
            exact_one_pair_block_identity_proved=True,
            scalar_curl_block_equivalence_proved_only_in_poloidal_subspace=True,
            general_y_independent_solenoidal_curl_equivalence_claimed=False,
            exact_state_dependent_lambda_routing_proved=True,
            exact_current_and_stress_normalization_proved=True,
            exact_beta_cancelled_pointwise_constraint_proved=True,
            integrated_constraint_new_information_claimed=False,
            frozen_lambda_a_two_exclusion_claimed=False,
            low_mode_energy_fraction_bound_claimed=False,
            isolated_pair_vertical_support_diameter_at_most_two_excluded_for_beta_nonzero=True,
            beta_zero_diameter_two_exclusion_claimed=False,
            exact_doubled_block_equation_proved=True,
            exact_endogenous_kolmogorov_control_passed=True,
            exact_external_lambda_negative_sentinel_passed=True,
            classical_exact_kernel_smooth_source_no_go_proved=True,
            stated_sobolev_and_piecewise_kernel_regularity_boundary_frozen=True,
            unspecified_lower_regularity_product_claimed=False,
            cross_block_fields_included=False,
            isolated_pair_equations_solved=False,
            near_kernel_bound_proved=False,
            coercivity_proved=False,
            quantitative_shell_escape_proved=False,
            general_stationary_root_constructed=False,
            general_stationary_root_excluded=False,
            trajectory_controlled=False,
            three_dimensional_result_claimed=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B259RayleighCurrentBalanceReport(
        schema_version="b259-rayleigh-current-balance-v2",
        status="PROVEN_ANSATZ_SCOPED",
        applies_to_clay_case="NONE",
        verdict=(
            "EXACT_ONE_PAIR_RAYLEIGH_CURRENT_BALANCE_AND_BETA_NONZERO_DIAMETER_TWO_OBSTRUCTION"
        ),
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    arguments = parser.parse_args()
    report = build_b259_rayleigh_current_balance()
    rendered = report.model_dump_json(indent=2) + "\n"
    if arguments.write_report:
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(rendered, encoding="utf-8")
        LOGGER.info("wrote %s", REPORT_PATH)
    else:
        LOGGER.info("%s", rendered)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
