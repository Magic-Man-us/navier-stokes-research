from __future__ import annotations

from fractions import Fraction
from functools import cache
from itertools import pairwise
from math import factorial
from pathlib import Path
from typing import Annotated

import pytest
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field

type Rational = Fraction
type PositiveInteger = Annotated[int, Field(ge=5)]
type TaylorOrder = Annotated[int, Field(ge=0, le=4)]
type ExactField = exact.ExactField
type FieldSeries = tuple[ExactField, ...]
type ScalarSeries = tuple[Rational, ...]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "oriented-log-variation-fast-layer-frontier.md"
)
TAYLOR_ORDER = 4
JET_ORDER = 3
EXPECTED_SUPPORT_SIZES = (10, 38, 130, 358, 812)
EXPECTED_LAYER_JETS = (
    Fraction(-84, 331),
    Fraction(27384, 109561),
    Fraction(273840, 36264691),
)


class PhysicalScalarSeries(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    enstrophy: ScalarSeries
    palinstrophy: ScalarSeries
    stretching: ScalarSeries
    kinetic_gap: ScalarSeries


def _nonlinear_series_coefficient(
    coefficients: FieldSeries,
    order: int,
) -> ExactField:
    result: ExactField = {}
    for left_index in range(order + 1):
        right_index = order - left_index
        result = moving._add(
            result,
            _bilinear(coefficients[left_index], coefficients[right_index]),
        )
    return result


def _bilinear(left: ExactField, right: ExactField) -> ExactField:
    return exact._project_field(exact._cross_convolution(left, exact._field_curl(right)))


@cache
def _trajectory_series(index: PositiveInteger, maximum_order: TaylorOrder) -> FieldSeries:
    coefficients = [jet._mixed_raw_field(index)]
    for order in range(maximum_order):
        nonlinear = _nonlinear_series_coefficient(tuple(coefficients), order)
        next_coefficient = moving._scale(
            moving._add(
                nonlinear,
                moving._scale(moving._lambda(coefficients[order]), Fraction(-1)),
            ),
            Fraction(1, order + 1),
        )
        coefficients.append(next_coefficient)
    return tuple(coefficients)


def _enstrophy_series(left: FieldSeries, right: FieldSeries) -> ScalarSeries:
    return tuple(
        sum(
            (
                moving._inner(left[left_index], right[order - left_index])
                for left_index in range(order + 1)
            ),
            start=Fraction(),
        )
        for order in range(JET_ORDER + 1)
    )


def _l2_series(left: FieldSeries, right: FieldSeries) -> ScalarSeries:
    return tuple(
        sum(
            (
                jet._l2_inner(left[left_index], right[order - left_index])
                for left_index in range(order + 1)
            ),
            start=Fraction(),
        )
        for order in range(JET_ORDER + 1)
    )


def _series_multiply(left: ScalarSeries, right: ScalarSeries) -> ScalarSeries:
    return tuple(
        sum(
            (left[left_index] * right[order - left_index] for left_index in range(order + 1)),
            start=Fraction(),
        )
        for order in range(JET_ORDER + 1)
    )


def _series_inverse(series: ScalarSeries) -> ScalarSeries:
    inverse = [1 / series[0]]
    for order in range(1, JET_ORDER + 1):
        inverse.append(
            -sum(
                (series[index] * inverse[order - index] for index in range(1, order + 1)),
                start=Fraction(),
            )
            / series[0]
        )
    return tuple(inverse)


def _series_quotient(numerator: ScalarSeries, denominator: ScalarSeries) -> ScalarSeries:
    return _series_multiply(numerator, _series_inverse(denominator))


def _series_subtract(left: ScalarSeries, right: ScalarSeries) -> ScalarSeries:
    return tuple(left[index] - right[index] for index in range(JET_ORDER + 1))


def _series_scale(series: ScalarSeries, factor: Rational) -> ScalarSeries:
    return tuple(factor * coefficient for coefficient in series)


def _log_derivatives(series: ScalarSeries) -> tuple[Rational, ...]:
    logarithmic_derivative: list[Rational] = []
    for order in range(JET_ORDER):
        correction = sum(
            (
                series[index] * logarithmic_derivative[order - index]
                for index in range(1, order + 1)
            ),
            start=Fraction(),
        )
        logarithmic_derivative.append(((order + 1) * series[order + 1] - correction) / series[0])
    return tuple(
        Fraction(factorial(order)) * coefficient
        for order, coefficient in enumerate(logarithmic_derivative)
    )


@cache
def _physical_scalar_series(index: PositiveInteger) -> PhysicalScalarSeries:
    trajectory = _trajectory_series(index, JET_ORDER)
    nonlinear = tuple(
        _nonlinear_series_coefficient(trajectory, order) for order in range(JET_ORDER + 1)
    )
    lambda_trajectory = tuple(moving._lambda(field) for field in trajectory)
    low_trajectory = tuple(jet._fixed_low(field) for field in trajectory)
    low_nonlinear = tuple(jet._fixed_low(field) for field in nonlinear)

    enstrophy = _enstrophy_series(trajectory, trajectory)
    palinstrophy = _enstrophy_series(trajectory, lambda_trajectory)
    stretching = _enstrophy_series(trajectory, nonlinear)
    kinetic_energy = _series_scale(_l2_series(low_trajectory, low_trajectory), Fraction(1, 2))
    low_flux = _l2_series(low_trajectory, low_nonlinear)
    kinetic_gap = _series_subtract(
        _series_scale(_series_quotient(kinetic_energy, enstrophy), Fraction(2)),
        _series_quotient(low_flux, stretching),
    )

    return PhysicalScalarSeries(
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        stretching=stretching,
        kinetic_gap=kinetic_gap,
    )


@cache
def _centered_logarithmic_jets(index: PositiveInteger) -> tuple[Rational, ...]:
    scalars = _physical_scalar_series(index)
    logarithmic_terms = (
        _log_derivatives(scalars.stretching),
        _series_scale(_log_derivatives(scalars.palinstrophy), Fraction(1, 4)),
        _series_scale(_log_derivatives(scalars.enstrophy), Fraction(-5, 4)),
        _log_derivatives(scalars.kinetic_gap),
    )
    return tuple(
        sum((term[order] for term in logarithmic_terms), start=Fraction())
        for order in range(JET_ORDER)
    )


def _heat_layer_jets() -> tuple[Rational, ...]:
    exponential = tuple(
        Fraction(168 * (-2) ** order, factorial(order)) for order in range(JET_ORDER + 1)
    )
    profile = (Fraction(163) + exponential[0], *exponential[1:])
    return _series_scale(_log_derivatives(profile), Fraction(1, 4))


def _ordinary_derivatives(series: ScalarSeries) -> tuple[Rational, ...]:
    return tuple(Fraction(factorial(order)) * series[order] for order in range(1, JET_ORDER + 1))


def _triangular_bump_integral(amplitude: Rational) -> Rational:
    halfwidth = amplitude**-4
    width = amplitude**-8
    baseline = amplitude**-4
    return 2 * (halfwidth - width) * baseline**2 + Fraction(2, 3) * width * (
        amplitude**2 + amplitude * baseline + baseline**2
    )


def test_positive_variation_theorem_and_truth_boundary_are_explicit() -> None:
    proof = PROOF_PATH.read_text()
    assert "backward positive Jordan" in proof
    assert "exp(2V_0)/c_0" in proof
    assert "does not prove uniform convergence" in proof
    assert "finite-jet information" in proof
    assert "Clay Millennium problem" in proof


def test_triangular_multilayer_defeats_signed_endpoint_variation() -> None:
    scaled_masses: list[Rational] = []
    reverse_holder_ratios: list[Rational] = []
    for exponent in range(2, 7):
        amplitude = Fraction(2**exponent)
        cutoff = amplitude**2
        mass = _triangular_bump_integral(amplitude)
        scaled_masses.append(cutoff**2 * mass)
        reverse_holder_ratios.append(amplitude**2 / (cutoff**2 * mass))
    assert all(left > right for left, right in pairwise(scaled_masses))
    assert all(left < right for left, right in pairwise(reverse_holder_ratios))


def test_heat_layer_has_the_three_exact_candidate_jets() -> None:
    assert _heat_layer_jets() == EXPECTED_LAYER_JETS


def test_direct_bilinear_oracle_matches_quadratic_polarization() -> None:
    left = exact._witness_field()
    right = jet._high_wave(7)
    direct_cross_term = moving._add(_bilinear(left, right), _bilinear(right, left))
    polarized_cross_term = moving._add(
        exact._nonlinear(moving._add(left, right)),
        moving._scale(exact._nonlinear(left), Fraction(-1)),
        moving._scale(exact._nonlinear(right), Fraction(-1)),
    )
    assert direct_cross_term == polarized_cross_term


@pytest.mark.parametrize("index", [9, 12])
def test_fourier_taylor_support_sizes_are_resolution_independent(index: PositiveInteger) -> None:
    support_sizes = tuple(len(field) for field in _trajectory_series(index, TAYLOR_ORDER))
    assert support_sizes == EXPECTED_SUPPORT_SIZES


def test_exact_leading_ledger_is_in_the_asymptotic_regime() -> None:
    indices = (160, 240, 400)
    palinstrophy_targets = tuple(Fraction(672) * Fraction(-2) ** order for order in range(1, 4))
    palinstrophy_errors: list[tuple[Rational, ...]] = []
    centered_errors: list[tuple[Rational, ...]] = []
    lower_logarithmic_terms: list[tuple[Rational, ...]] = []

    for index in indices:
        scalars = _physical_scalar_series(index)
        palinstrophy_derivatives = _ordinary_derivatives(scalars.palinstrophy)
        palinstrophy_errors.append(
            tuple(
                abs(
                    palinstrophy_derivatives[order] / index ** (2 * (order + 1))
                    - palinstrophy_targets[order]
                )
                for order in range(JET_ORDER)
            )
        )
        centered_errors.append(
            tuple(
                abs(
                    _centered_logarithmic_jets(index)[order] / index ** (2 * (order + 1))
                    - EXPECTED_LAYER_JETS[order]
                )
                for order in range(JET_ORDER)
            )
        )
        lower_logarithmic_terms.append(
            tuple(
                abs(logarithmic_jet / index ** (2 * (order + 1)))
                for series in (scalars.enstrophy, scalars.stretching, scalars.kinetic_gap)
                for order, logarithmic_jet in enumerate(_log_derivatives(series))
            )
        )

    for order in range(JET_ORDER):
        assert all(left[order] > right[order] for left, right in pairwise(palinstrophy_errors))
        assert all(left[order] > right[order] for left, right in pairwise(centered_errors))
    assert max(palinstrophy_errors[-1]) < Fraction(1, 10)
    assert max(centered_errors[-1]) < Fraction(1, 400)
    assert max(lower_logarithmic_terms[-1]) < Fraction(1, 100)


def test_b34_first_jet_oracle_is_reproduced_exactly() -> None:
    for index in (5, 8, 13):
        assert (
            _centered_logarithmic_jets(index)[0]
            == jet._initial_jet_ledger(index).centered_logarithmic_rate
        )
