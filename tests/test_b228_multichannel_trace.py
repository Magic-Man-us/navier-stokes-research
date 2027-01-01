from __future__ import annotations

from fractions import Fraction

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b228_multichannel_trace as b228


def test_convolution_ledger_is_exact() -> None:
    assert b228.convolution_weights(1, 4) == (Fraction(1), Fraction(-4))
    assert b228.convolution_weights(-1, 4) == (Fraction(1), Fraction(4))
    assert b228.convolution_weights(2, 5) == (Fraction(1), Fraction(-5, 2))
    assert b228.convolution_weights(-2, 5) == (Fraction(1), Fraction(5, 2))
    assert b228.convolution_weights(1, 5) == (Fraction(1), Fraction(-5))
    assert b228.convolution_weights(2, 4) == (Fraction(1), Fraction(-2))
    assert b228.convolution_weights(3, 2) == (Fraction(1), Fraction(-2, 3))


def test_reduced_jets_annihilate_eta_three_eta_six_and_eta_three_derivative() -> None:
    coefficients = b228.SimpleZeroCoefficientJets(
        w_prime=Fraction(3, 2),
        w_second=Fraction(-5, 3),
        q=Fraction(7, 4),
        q_prime=Fraction(-2, 5),
        q_second=Fraction(11, 6),
        eta_five_forcing=Fraction(-13, 7),
        beta=Fraction(3, 17),
        spectral_shift=Fraction(45, 2),
    )
    state = b228.StreamwiseStateTrace(h4=Fraction(5, 9), h5=Fraction(-4, 11))
    reduced = b228.reduce_eta_three_six_traces(coefficients, state)

    eta_three = (
        4 * coefficients.w_prime * state.h4
        + coefficients.q * reduced.h5_prime
        + Fraction(5, 2) * coefficients.q_prime * state.h5
    )
    eta_six = (
        coefficients.q * reduced.h4_prime
        - 2 * coefficients.q_prime * state.h4
        - 5 * coefficients.w_prime * state.h5
    )
    eta_three_derivative = (
        5 * coefficients.w_prime * reduced.h4_prime
        + 4 * coefficients.w_second * state.h4
        + Fraction(7, 2) * coefficients.q_prime * reduced.h5_prime
        + coefficients.q * reduced.h5_second
        + Fraction(5, 2) * coefficients.q_second * state.h5
    )

    assert eta_three == 0
    assert eta_six == 0
    assert eta_three_derivative == 0


def test_reduced_trace_equals_direct_eta_five_equation() -> None:
    coefficients = b228.SimpleZeroCoefficientJets(
        w_prime=Fraction(-9, 5),
        w_second=Fraction(7, 8),
        q=Fraction(-11, 6),
        q_prime=Fraction(13, 10),
        q_second=Fraction(-3, 7),
        eta_five_forcing=Fraction(8, 9),
        beta=Fraction(-5, 19),
        spectral_shift=Fraction(67, 3),
    )
    state = b228.StreamwiseStateTrace(h4=Fraction(-7, 12), h5=Fraction(2, 13))

    assert b228.classify_eta_five_trace(
        coefficients, state
    ).residual == b228.direct_eta_five_trace_residual(coefficients, state)


def test_beta_completion_cancels_every_exact_fourier_coefficient() -> None:
    for vertical_frequency in (0, 1, 7, 31):
        datum = b228.EllipticFourierDatum(
            vertical_frequency=vertical_frequency,
            beta=Fraction(2, 9),
            h2=Fraction(7, 5),
            spectral_shift=Fraction(45, 2),
            q3_derivative_coefficient=Fraction(-4, 3),
        )
        assert b228.beta_elliptic_completion_residual(datum) == 0


def test_fixed_profile_ray_has_an_exact_positive_lower_bound() -> None:
    positive_pairing = b228.ProfileDerivativeGram(
        phase_derivative_norm_squared=Fraction(5),
        weighted_derivative_norm_squared=Fraction(7),
        derivative_pairing=Fraction(3),
    )
    negative_pairing = b228.ProfileDerivativeGram(
        phase_derivative_norm_squared=Fraction(5),
        weighted_derivative_norm_squared=Fraction(7),
        derivative_pairing=Fraction(-3),
    )

    assert b228.profile_ray_lower_bound_squared(positive_pairing) == Fraction(26, 7)
    assert b228.profile_ray_lower_bound_squared(negative_pairing) == 5


def test_normalized_resonance_sign_and_orientation_free_coefficient_are_exact() -> None:
    normalized_r4, log_coefficient = b228.normalized_resonance_coefficients(
        h2=Fraction(3, 5),
        low_response_amplitude=Fraction(7, 11),
        planar_amplitude=Fraction(2, 9),
        normalized_fourth_derivative=Fraction(-13, 4),
    )

    assert normalized_r4 == Fraction(17199, 7744)
    assert log_coefficient == Fraction(-17199, 3872)
    assert log_coefficient == -Fraction(10, 3) * Fraction(3, 5) * normalized_r4


@pytest.mark.parametrize(
    ("sobolev_index", "expected_exponent"),
    (
        (Fraction(7, 4), Fraction(3)),
        (Fraction(5, 2), Fraction(3)),
        (Fraction(11, 4), Fraction(5, 2)),
        (Fraction(3), Fraction(2)),
    ),
)
def test_quartic_cutoff_ledger_is_exact(
    sobolev_index: Fraction,
    expected_exponent: Fraction,
) -> None:
    log_coefficient_exponent = b228.physical_log_coefficient_exponent(
        Fraction(1),
        Fraction(3),
        Fraction(2),
    )

    assert log_coefficient_exponent == 3
    assert (
        b228.joint_regularization_exponent(
            log_coefficient_exponent,
            Fraction(4),
            sobolev_index,
            Fraction(2),
        )
        == expected_exponent
    )


@pytest.mark.parametrize(
    ("sobolev_index", "expected_h5_exponent"),
    (
        (Fraction(7, 4), Fraction(13, 2)),
        (Fraction(5, 2), Fraction(5)),
        (Fraction(11, 4), Fraction(9, 2)),
        (Fraction(3), Fraction(4)),
    ),
)
def test_original_eta_five_defect_carries_the_planar_amplitude(
    sobolev_index: Fraction,
    expected_h5_exponent: Fraction,
) -> None:
    assert (
        b228.elliptic_cutoff_exponent(
            Fraction(3),
            Fraction(4),
            sobolev_index,
            Fraction(2),
        )
        == expected_h5_exponent
    )


def test_trace_classification_detects_the_only_pointwise_failure() -> None:
    coefficients = b228.SimpleZeroCoefficientJets(
        w_prime=Fraction(1),
        w_second=Fraction(0),
        q=Fraction(1),
        q_prime=Fraction(1),
        q_second=Fraction(0),
        eta_five_forcing=Fraction(1),
        beta=Fraction(-1),
        spectral_shift=Fraction(-65, 4),
    )
    classification = b228.classify_eta_five_trace(
        coefficients,
        b228.StreamwiseStateTrace(h4=Fraction(0), h5=Fraction(0)),
    )

    assert classification.h4_coefficient == 0
    assert classification.h5_coefficient == 0
    assert not classification.has_point_solution


def test_simple_zero_and_elliptic_boundaries_are_validated() -> None:
    with pytest.raises(ValidationError, match="W' and q"):
        b228.SimpleZeroCoefficientJets(
            w_prime=Fraction(0),
            w_second=Fraction(0),
            q=Fraction(1),
            q_prime=Fraction(0),
            q_second=Fraction(0),
            eta_five_forcing=Fraction(0),
            beta=Fraction(1),
            spectral_shift=Fraction(1),
        )
    with pytest.raises(ValidationError, match="nonzero beta"):
        b228.EllipticFourierDatum(
            vertical_frequency=1,
            beta=Fraction(0),
            h2=Fraction(1),
            spectral_shift=Fraction(1),
            q3_derivative_coefficient=Fraction(1),
        )
    with pytest.raises(ValidationError, match="positive Gram determinant"):
        b228.ProfileDerivativeGram(
            phase_derivative_norm_squared=Fraction(1),
            weighted_derivative_norm_squared=Fraction(4),
            derivative_pairing=Fraction(2),
        )


def test_exact_fixture_checks() -> None:
    assert b228.exact_fixture_checks()
