from __future__ import annotations

from fractions import Fraction
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

type ExactScalar = Fraction
type HarmonicIndex = int
type ConvolutionWeights = tuple[ExactScalar, ExactScalar]
type DeltaExponent = Fraction


class B228Model(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, extra="forbid", frozen=True)


class SimpleZeroCoefficientJets(B228Model):
    w_prime: ExactScalar
    w_second: ExactScalar
    q: ExactScalar
    q_prime: ExactScalar
    q_second: ExactScalar
    eta_five_forcing: ExactScalar
    beta: ExactScalar
    spectral_shift: ExactScalar

    @model_validator(mode="after")
    def simple_transverse_zero(self) -> Self:
        if self.w_prime == 0 or self.q == 0:
            raise ValueError("B228 trace reduction requires W' and q to be nonzero")
        return self


class StreamwiseStateTrace(B228Model):
    h4: ExactScalar
    h5: ExactScalar


class ReducedStateJets(B228Model):
    h4_prime: ExactScalar
    h5_prime: ExactScalar
    h5_second: ExactScalar
    h5_second_h4_coefficient: ExactScalar
    h5_second_h5_coefficient: ExactScalar


class TraceClassification(B228Model):
    h4_coefficient: ExactScalar
    h5_coefficient: ExactScalar
    forcing: ExactScalar
    residual: ExactScalar

    @property
    def has_point_solution(self) -> bool:
        return self.h4_coefficient != 0 or self.h5_coefficient != 0 or self.forcing == 0


class EllipticFourierDatum(B228Model):
    vertical_frequency: HarmonicIndex
    beta: ExactScalar
    h2: ExactScalar
    spectral_shift: ExactScalar
    q3_derivative_coefficient: ExactScalar

    @model_validator(mode="after")
    def invertible_beta_channel(self) -> Self:
        multiplier = self.vertical_frequency**2 + self.spectral_shift
        if self.beta == 0 or multiplier == 0:
            raise ValueError("B228 elliptic completion requires nonzero beta and multiplier")
        return self


class ProfileDerivativeGram(B228Model):
    phase_derivative_norm_squared: ExactScalar
    weighted_derivative_norm_squared: ExactScalar
    derivative_pairing: ExactScalar

    @model_validator(mode="after")
    def linearly_independent_profiles(self) -> Self:
        determinant = (
            self.phase_derivative_norm_squared * self.weighted_derivative_norm_squared
            - self.derivative_pairing**2
        )
        if (
            self.phase_derivative_norm_squared <= 0
            or self.weighted_derivative_norm_squared <= 0
            or determinant <= 0
        ):
            raise ValueError("B228 profile derivatives require a positive Gram determinant")
        return self


def convolution_weights(
    planar_frequency: HarmonicIndex,
    streamwise_frequency: HarmonicIndex,
) -> ConvolutionWeights:
    if planar_frequency == 0:
        raise ValueError("The planar input frequency must be nonzero")
    return Fraction(1), -Fraction(streamwise_frequency, planar_frequency)


def reduce_eta_three_six_traces(
    coefficients: SimpleZeroCoefficientJets,
    state: StreamwiseStateTrace,
) -> ReducedStateJets:
    p = coefficients.w_prime
    p2 = coefficients.w_second
    q = coefficients.q
    q1 = coefficients.q_prime
    q2 = coefficients.q_second
    h4 = state.h4
    h5 = state.h5

    h5_prime = (-4 * p * h4 - Fraction(5, 2) * q1 * h5) / q
    h4_prime = (2 * q1 * h4 + 5 * p * h5) / q
    h4_coefficient = 4 * (p * q1 - q * p2) / q**2
    h5_coefficient = (-25 * p**2 + Fraction(35, 4) * q1**2 - Fraction(5, 2) * q * q2) / q**2
    h5_second = h4_coefficient * h4 + h5_coefficient * h5
    return ReducedStateJets(
        h4_prime=h4_prime,
        h5_prime=h5_prime,
        h5_second=h5_second,
        h5_second_h4_coefficient=h4_coefficient,
        h5_second_h5_coefficient=h5_coefficient,
    )


def classify_eta_five_trace(
    coefficients: SimpleZeroCoefficientJets,
    state: StreamwiseStateTrace,
) -> TraceClassification:
    reduced = reduce_eta_three_six_traces(coefficients, state)
    h4_coefficient = -4 * coefficients.w_prime - (
        coefficients.beta * reduced.h5_second_h4_coefficient
    )
    h5_coefficient = coefficients.beta * (
        coefficients.spectral_shift - reduced.h5_second_h5_coefficient
    )
    residual = h4_coefficient * state.h4 + h5_coefficient * state.h5 - coefficients.eta_five_forcing
    return TraceClassification(
        h4_coefficient=h4_coefficient,
        h5_coefficient=h5_coefficient,
        forcing=coefficients.eta_five_forcing,
        residual=residual,
    )


def direct_eta_five_trace_residual(
    coefficients: SimpleZeroCoefficientJets,
    state: StreamwiseStateTrace,
) -> ExactScalar:
    reduced = reduce_eta_three_six_traces(coefficients, state)
    elliptic_trace = -reduced.h5_second + coefficients.spectral_shift * state.h5
    return (
        -4 * coefficients.w_prime * state.h4
        - coefficients.eta_five_forcing
        + coefficients.beta * elliptic_trace
    )


def beta_elliptic_completion_coefficient(datum: EllipticFourierDatum) -> ExactScalar:
    multiplier = datum.vertical_frequency**2 + datum.spectral_shift
    return 2 * datum.h2 * datum.q3_derivative_coefficient / (3 * datum.beta * multiplier)


def beta_elliptic_completion_residual(datum: EllipticFourierDatum) -> ExactScalar:
    coefficient = beta_elliptic_completion_coefficient(datum)
    multiplier = datum.vertical_frequency**2 + datum.spectral_shift
    return (
        datum.beta * multiplier * coefficient
        - Fraction(2, 3) * datum.h2 * datum.q3_derivative_coefficient
    )


def profile_ray_lower_bound_squared(gram: ProfileDerivativeGram) -> ExactScalar:
    if gram.derivative_pairing <= 0:
        return gram.phase_derivative_norm_squared
    return (
        gram.phase_derivative_norm_squared
        - gram.derivative_pairing**2 / gram.weighted_derivative_norm_squared
    )


def physical_log_coefficient_exponent(
    h2_exponent: DeltaExponent,
    low_response_exponent: DeltaExponent,
    planar_amplitude_exponent: DeltaExponent,
) -> DeltaExponent:
    return h2_exponent + 2 * low_response_exponent - 2 * planar_amplitude_exponent


def normalized_resonance_coefficients(
    h2: ExactScalar,
    low_response_amplitude: ExactScalar,
    planar_amplitude: ExactScalar,
    normalized_fourth_derivative: ExactScalar,
) -> tuple[ExactScalar, ExactScalar]:
    if planar_amplitude == 0:
        raise ValueError("B228 normalized resonance requires nonzero planar amplitude")
    normalized_r4 = (
        -(low_response_amplitude**2) * normalized_fourth_derivative / (12 * planar_amplitude**2)
    )
    log_coefficient = -Fraction(10, 3) * h2 * normalized_r4
    return normalized_r4, log_coefficient


def elliptic_cutoff_exponent(
    log_coefficient_exponent: DeltaExponent,
    beta_exponent: DeltaExponent,
    sobolev_index: DeltaExponent,
    transport_amplitude_exponent: DeltaExponent,
) -> DeltaExponent:
    return (
        log_coefficient_exponent
        + transport_amplitude_exponent
        + beta_exponent * (Fraction(5, 2) - sobolev_index) / 2
    )


def joint_regularization_exponent(
    log_coefficient_exponent: DeltaExponent,
    beta_exponent: DeltaExponent,
    sobolev_index: DeltaExponent,
    transport_amplitude_exponent: DeltaExponent,
) -> DeltaExponent:
    h4_exponent = log_coefficient_exponent
    if sobolev_index > Fraction(5, 2):
        h4_exponent += beta_exponent * (Fraction(5, 2) - sobolev_index) / 2
    h5_exponent = elliptic_cutoff_exponent(
        log_coefficient_exponent,
        beta_exponent,
        sobolev_index,
        transport_amplitude_exponent,
    )
    return min(h4_exponent, h5_exponent)


def exact_fixture_checks() -> bool:
    fixtures = (
        (
            SimpleZeroCoefficientJets(
                w_prime=Fraction(3, 2),
                w_second=Fraction(-5, 3),
                q=Fraction(7, 4),
                q_prime=Fraction(-2, 5),
                q_second=Fraction(11, 6),
                eta_five_forcing=Fraction(-13, 7),
                beta=Fraction(3, 17),
                spectral_shift=Fraction(45, 2),
            ),
            StreamwiseStateTrace(h4=Fraction(5, 9), h5=Fraction(-4, 11)),
        ),
        (
            SimpleZeroCoefficientJets(
                w_prime=Fraction(-9, 5),
                w_second=Fraction(7, 8),
                q=Fraction(-11, 6),
                q_prime=Fraction(13, 10),
                q_second=Fraction(-3, 7),
                eta_five_forcing=Fraction(8, 9),
                beta=Fraction(-5, 19),
                spectral_shift=Fraction(67, 3),
            ),
            StreamwiseStateTrace(h4=Fraction(-7, 12), h5=Fraction(2, 13)),
        ),
    )
    trace_checks = all(
        classify_eta_five_trace(coefficients, state).residual
        == direct_eta_five_trace_residual(coefficients, state)
        for coefficients, state in fixtures
    )
    elliptic_checks = all(
        beta_elliptic_completion_residual(datum) == 0
        for datum in (
            EllipticFourierDatum(
                vertical_frequency=0,
                beta=Fraction(2, 9),
                h2=Fraction(7, 5),
                spectral_shift=Fraction(45, 2),
                q3_derivative_coefficient=Fraction(-4, 3),
            ),
            EllipticFourierDatum(
                vertical_frequency=17,
                beta=Fraction(-3, 8),
                h2=Fraction(5, 11),
                spectral_shift=Fraction(91, 4),
                q3_derivative_coefficient=Fraction(13, 6),
            ),
        )
    )
    gram_check = profile_ray_lower_bound_squared(
        ProfileDerivativeGram(
            phase_derivative_norm_squared=Fraction(5),
            weighted_derivative_norm_squared=Fraction(7),
            derivative_pairing=Fraction(3),
        )
    ) == Fraction(26, 7)
    scaling_checks = (
        physical_log_coefficient_exponent(Fraction(1), Fraction(3), Fraction(2)) == 3
        and normalized_resonance_coefficients(
            Fraction(3, 5),
            Fraction(7, 11),
            Fraction(2, 9),
            Fraction(-13, 4),
        )
        == (Fraction(17199, 7744), Fraction(-17199, 3872))
        and joint_regularization_exponent(Fraction(3), Fraction(4), Fraction(7, 4), Fraction(2))
        == 3
        and joint_regularization_exponent(Fraction(3), Fraction(4), Fraction(11, 4), Fraction(2))
        == Fraction(5, 2)
        and joint_regularization_exponent(Fraction(3), Fraction(4), Fraction(3), Fraction(2)) == 2
        and elliptic_cutoff_exponent(Fraction(3), Fraction(4), Fraction(3), Fraction(2)) == 4
    )
    return trace_checks and elliptic_checks and gram_check and scaling_checks
